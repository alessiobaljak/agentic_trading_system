"""Scarica da HistData (gratuito, pubblico) e tiene solo quello che serve. I dati stanno in forex/ricerca/dati/ (mai nel repository).

  python3 -m forex.ricerca.scarica minuti            prezzi a un minuto 2016-2024 (solo prezzo di vendita), un file per coppia e anno
  python3 -m forex.ricerca.scarica differenze        un mese a campione per anno dagli archivi tick (hanno anche il prezzo d'acquisto)
  python3 -m forex.ricerca.scarica chiuso NNN        2025-2026, solo se la prova NNN è aperta (forex/VAULT.md)

L'ora di HistData NON è quella che la fonte dichiara («New York senza ora legale»): vedi `ora_vera`. Qui si salva l'ora di Greenwich.
Il periodo chiuso non si scarica finché una prova non è aperta. Riprende da dove era arrivato; un anno che la fonte non ha si scrive in mancanti.txt."""
from __future__ import annotations
import http.cookiejar, io, re, sys, time, urllib.error, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca.coppie import TUTTE

DATI = Path(__file__).with_name("dati")
BASE = "https://www.histdata.com/download-free-forex-historical-data/?/ascii"
ANNI = range(2016, 2025)
# il mese a campione di ogni anno, scelto prima di scaricare: uno per stagione a rotazione, più marzo 2020 (mercato agitato)
MESI_CAMPIONE = {2016: 2, 2017: 5, 2018: 8, 2019: 11, 2020: 3, 2021: 6, 2022: 9, 2023: 4, 2024: 10}
PAUSA = 1.0


def _prendi(pagina: str, campi: dict) -> bytes | None:
    for giro in range(4):
        try:
            op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            op.addheaders = [("User-Agent", "Mozilla/5.0 (ricerca-forex)")]
            html = op.open(pagina, timeout=60).read().decode("utf-8", "replace")
            m = re.search(r'id="tk" value="([^"]+)"', html)
            if not m:
                return None                                            # la fonte non ha questo anno o mese
            r = urllib.request.Request("https://www.histdata.com/get.php", urllib.parse.urlencode({"tk": m[1], **campi}).encode(), {"Referer": pagina})
            b = op.open(r, timeout=180).read()
            time.sleep(PAUSA)
            return b if b[:2] == b"PK" else None
        except (urllib.error.URLError, OSError) as e:
            time.sleep(5 * 2 ** giro); errore = e
    raise RuntimeError(f"{pagina}: {errore}")


def _csv(b: bytes, nomi: list, sep: str) -> pd.DataFrame:
    z = zipfile.ZipFile(io.BytesIO(b)); f = next(n for n in z.namelist() if n.lower().endswith(".csv"))
    return pd.read_csv(io.BytesIO(z.read(f)), sep=sep, header=None, names=nomi, dtype={"t": str})


def ora_vera(t) -> pd.DatetimeIndex:
    """Dall'ora scritta da HistData all'ora di Greenwich. Misurato il 1° gennaio 2027 con l'apertura della domenica, la chiusura del venerdì e i dati
    americani delle 8:30: fino al 2018 la fonte segue l'ora legale di New York; dal 2019 è l'ora di Londra (con la sua ora legale) meno 5 ore."""
    t = pd.DatetimeIndex(t); v = np.asarray(t.year <= 2018)
    a = t.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT").tz_convert("UTC").tz_localize(None)
    b = (t + pd.Timedelta(hours=5)).tz_localize("Europe/London", ambiguous="NaT", nonexistent="NaT").tz_convert("UTC").tz_localize(None)
    return pd.DatetimeIndex(np.where(v, a.to_numpy(), b.to_numpy()))


def _manca(cosa: str) -> None:
    with open(DATI / "mancanti.txt", "a", encoding="utf-8") as f: f.write(cosa + "\n")


def _manca_gia(cosa: str) -> bool:
    f = DATI / "mancanti.txt"; return f.exists() and cosa in f.read_text(encoding="utf-8").splitlines()


def minuti(coppia: str, anno: int, mese: int | None = None, dove: str = "minuti") -> None:
    nome = f"{coppia}_{anno}" + (f"{mese:02d}" if mese else ""); f = DATI / dove / f"{nome}.parquet"
    if f.exists() or _manca_gia(f"minuti {nome}"): return
    f.parent.mkdir(parents=True, exist_ok=True)
    b = _prendi(f"{BASE}/1-minute-bar-quotes/{coppia.lower()}/{anno}" + (f"/{mese}" if mese else ""),
                {"date": anno, "datemonth": f"{anno}{mese:02d}" if mese else anno, "platform": "ASCII", "timeframe": "M1", "fxpair": coppia})
    if b is None: _manca(f"minuti {nome}"); return
    d = _csv(b, ["t", "o", "h", "l", "c", "v"], ";")
    d.index = ora_vera(pd.to_datetime(d.pop("t"), format="%Y%m%d %H%M%S")); d = d[d.index.notna()]
    d = d[~d.index.duplicated()]                                       # la fonte ripete un'ora uguale al cambio d'ora di ottobre
    d.drop(columns="v").astype(np.float32).sort_index().rename_axis("utc").to_parquet(f.with_suffix(".tmp"), compression="zstd")
    f.with_suffix(".tmp").rename(f)                                    # mai un file a metà


def differenze(coppia: str, anno: int) -> None:
    """Differenza fra acquisto e vendita, in frazione del prezzo, per giorno della settimana e ora di New York (con l'ora legale): media pesata sul tempo, mediana, 90° percentile."""
    mese = MESI_CAMPIONE[anno]; nome = f"{coppia}_{anno}{mese:02d}"; f = DATI / "differenze" / f"{nome}.csv"
    if f.exists() or _manca_gia(f"tick {nome}"): return
    f.parent.mkdir(parents=True, exist_ok=True)
    b = _prendi(f"{BASE}/tick-data-quotes/{coppia.lower()}/{anno}/{mese}",
                {"date": anno, "datemonth": f"{anno}{mese:02d}", "platform": "ASCII", "timeframe": "T", "fxpair": coppia})
    if b is None: _manca(f"tick {nome}"); return
    d = _csv(b, ["t", "bid", "ask", "v"], ",")
    t = ora_vera(pd.to_datetime(d["t"].str[:15], format="%Y%m%d %H%M%S"))
    d = pd.DataFrame({"s": ((d["ask"] - d["bid"]) / (d["ask"] + d["bid"]) * 2).to_numpy(), "neg": (d["ask"] < d["bid"]).to_numpy()}, index=t)
    d = d[d.index.notna()].sort_index()
    m = d["s"].groupby(d.index.floor("min")).median()                  # un valore al minuto: non pesa di più il minuto con tanti aggiornamenti
    ny = m.index.tz_localize("UTC").tz_convert("America/New_York")
    g = m.groupby([ny.dayofweek, ny.hour])
    out = pd.DataFrame({"minuti": g.size(), "media": g.mean(), "mediana": g.median(), "p90": g.quantile(0.9)}).rename_axis(["giorno", "ora"])
    out["prezzi_rovesciati"] = float(d["neg"].mean())
    out.to_csv(f, float_format="%.8f")


def main(a: list) -> None:
    DATI.mkdir(exist_ok=True)
    def sicuro(fn, *x):
        try: fn(*x)
        except Exception as e: print("ERRORE", fn.__name__, *x, repr(e)[:200], flush=True)      # noqa: BLE001  si riprova rilanciando
    if a[0] == "minuti": lavori = [(minuti, c, y) for y in reversed(ANNI) for c in TUTTE]
    elif a[0] == "differenze": lavori = [(differenze, c, y) for y in reversed(ANNI) for c in TUTTE]
    elif a[0] == "chiuso":
        from forex.ricerca.vault import PeriodoChiuso, aperta
        if not aperta(int(a[1])): raise PeriodoChiuso(f"la prova {a[1]} non è aperta (forex/VAULT.md)")
        lavori = [(minuti, c, 2025, None, "chiuso") for c in TUTTE] + [(minuti, c, 2026, None, "chiuso") for c in TUTTE]
    else: raise SystemExit(__doc__)
    with ThreadPoolExecutor(2) as ex: list(ex.map(lambda l: sicuro(*l), lavori))
    print("finito", a, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
