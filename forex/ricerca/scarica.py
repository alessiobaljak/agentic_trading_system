"""Scarica da HistData (gratuito, pubblico) e tiene solo quello che serve. I dati stanno in forex/ricerca/dati/ (mai nel repository).

  python3 -m forex.ricerca.scarica minuti            prezzi a un minuto 2016-2024 (solo prezzo di vendita), un file per coppia e anno
  python3 -m forex.ricerca.scarica storia            2013-2015, solo per insegnare o dare storia a un segnale (niente spese misurate)
  python3 -m forex.ricerca.scarica differenze        i mesi a campione dagli archivi tick (hanno anche il prezzo d'acquisto); per la lira tutti i mesi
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
# I mesi a campione delle differenze, scelti prima di scaricarli: (anno, mese del campione) -> i mesi dell'anno per cui vale. Nel 2020 marzo (il panico) vale
# solo per marzo e aprile (revisione del 1° gennaio 2027). Quelli del 2025-2026 sono scritti adesso, prima di ogni apertura.
CAMPIONI = {(2016, 2): range(1, 13), (2017, 5): range(1, 13), (2018, 8): range(1, 13), (2019, 11): range(1, 13), (2020, 3): (3, 4), (2020, 8): (1, 2, *range(5, 13)),
            (2021, 6): range(1, 13), (2022, 9): range(1, 13), (2023, 4): range(1, 13), (2024, 10): range(1, 13)}
CAMPIONI_CHIUSI = {(2025, 2): (1, 2, 3), (2025, 4): (4, 5), (2025, 8): range(6, 13), (2026, 5): range(1, 8), (2026, 10): range(8, 11)}
MESE_PER_MESE = ("USDTRY", "EURTRY")      # la lira: la differenza cambia fino a sette volte da un mese all'altro, si misurano tutti i mesi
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


def _permesso(anno: int, prova: int | None) -> None:
    """Il 2025-2026 si scarica solo per una prova aperta: il controllo sta qui, così vale anche per chi chiama le funzioni da un programma."""
    from forex.ricerca.vault import FINE_SVILUPPO, PeriodoChiuso, aperta
    if anno > FINE_SVILUPPO.year and not (prova is not None and aperta(prova)):
        raise PeriodoChiuso(f"il {anno} è chiuso: si scarica solo per una prova aperta (forex/VAULT.md)")


def minuti(coppia: str, anno: int, mese: int | None = None, prova: int | None = None) -> None:
    _permesso(anno, prova); dove = "chiuso" if anno > 2024 else "minuti"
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


def differenze(coppia: str, anno: int, mese: int, prova: int | None = None) -> None:
    """Differenza fra acquisto e vendita, in frazione del prezzo, per giorno della settimana e ora di New York (con l'ora legale): media pesata sul tempo, mediana, 90° percentile."""
    _permesso(anno, prova); nome = f"{coppia}_{anno}{mese:02d}"; f = DATI / ("chiuso/differenze" if anno > 2024 else "differenze") / f"{nome}.csv"
    if f.exists() or _manca_gia(f"tick {nome}"): return
    f.parent.mkdir(parents=True, exist_ok=True)
    b = _prendi(f"{BASE}/tick-data-quotes/{coppia.lower()}/{anno}/{mese}",
                {"date": anno, "datemonth": f"{anno}{mese:02d}", "platform": "ASCII", "timeframe": "T", "fxpair": coppia})
    if b is None: _manca(f"tick {nome}"); return
    d = _csv(b, ["t", "bid", "ask", "v"], ",")
    t = ora_vera(pd.to_datetime(d["t"].str[:15], format="%Y%m%d %H%M%S"))
    d = pd.DataFrame({"s": ((d["ask"] - d["bid"]) / (d["ask"] + d["bid"]) * 2).to_numpy(), "neg": (d["ask"] < d["bid"]).to_numpy()}, index=t)
    d = d[d.index.notna()].sort_index()
    if anno <= 2009: d["s"] = d["s"].abs()                             # fino ad aprile 2009 la fonte scambia le due colonne (prova 42, 2 gennaio 2027)
    m = d["s"].groupby(d.index.floor("min")).median()                  # un valore al minuto: non pesa di più il minuto con tanti aggiornamenti
    ny = m.index.tz_localize("UTC").tz_convert("America/New_York")
    g = m.groupby([ny.dayofweek, ny.hour])
    out = pd.DataFrame({"minuti": g.size(), "media": g.mean(), "mediana": g.median(), "p90": g.quantile(0.9)}).rename_axis(["giorno", "ora"])
    out["prezzi_rovesciati"] = float(d["neg"].mean())
    out.to_csv(f, float_format="%.8f")


def mesi_da_misurare(chiusi: bool) -> list:
    """(coppia, anno, mese) di tutti gli archivi tick che servono alle differenze."""
    campioni, fine = (CAMPIONI_CHIUSI, (2026, 10)) if chiusi else (CAMPIONI, (2024, 12)); anni = range(2025, 2027) if chiusi else ANNI
    out = [(c, a, m) for a, m in campioni for c in TUTTE if c not in MESE_PER_MESE]
    return out + [(c, a, m) for c in MESE_PER_MESE for a in anni for m in range(1, 13) if (a, m) <= fine]


def controlla_ora(d: pd.DataFrame) -> None:
    """Si ferma se la fonte ha cambiato orologio (è già successo fra il 2018 e il 2019). d = i minuti di un anno com'escono da `minuti`, non ripuliti.
    Un prezzo di domenica prima delle 17:00 di New York o di venerdì dalle 17:00 in poi non può esistere: nelle settimane fra i due cambi d'ora un
    orologio sbagliato li crea. I buchi invece fanno solo aprire più tardi o chiudere prima, e non fermano niente."""
    ny = d.index.tz_localize("UTC").tz_convert("America/New_York"); g, h = ny.dayofweek, ny.hour
    fuori = pd.Index(ny[((g == 6) & (h < 17)) | ((g == 4) & (h >= 17)) | (g == 5)].date).value_counts()
    dom = pd.Series(h[g == 6], index=ny[g == 6].date).groupby(level=0).min()
    if (fuori >= 10).sum() >= 2 or dom.median() != 17: raise ValueError(f"orologio della fonte cambiato: {(fuori >= 10).sum()} giorni con prezzi a mercato chiuso, la domenica apre di solito alle {dom.median():.0f}")


def controlla_completo(coppie: list | None = None) -> None:
    """Si ferma se a una coppia manca un pezzo del periodo chiuso."""
    from forex.ricerca.dati import pulisci
    from forex.ricerca.vault import FINE_CHIUSO
    def giorni_di(c):
        f = sorted((DATI / "chiuso").glob(f"{c}_*.parquet")); d = pulisci(pd.concat([pd.read_parquet(x) for x in f])) if f else pd.DataFrame(index=pd.DatetimeIndex([]))
        g = (d.index + pd.Timedelta(hours=2)).normalize(); g = g[(g <= FINE_CHIUSO) & (g >= pd.Timestamp("2025-01-01"))]
        return pd.Series(1, index=g).groupby(level=0).size()
    attesi = pd.bdate_range("2025-01-01", FINE_CHIUSO); male = {}
    for c in coppie or TUTTE:
        n = giorni_di(c).reindex(attesi).fillna(0); vuoti = int((n < 60).sum())
        if vuoti > 15 or (n.iloc[-10:] < 60).all(): male[c] = vuoti
    if male: raise ValueError(f"periodo chiuso incompleto, giorni vuoti per coppia: {male}")


def chiuso(prova: int, solo: list | None = None) -> None:
    """Prezzi, tassi e differenze del 2025-2026 per una prova aperta, poi i controlli: orologio della fonte e niente pezzi mancanti. solo = le coppie che la prova usa."""
    from forex.ricerca import prepara_tabelle
    _permesso(2025, prova); coppie = solo or TUTTE
    def anno_2026(c):
        minuti(c, 2026, None, prova)
        if not (DATI / "chiuso" / f"{c}_2026.parquet").exists():                 # finché l'anno non è intero la fonte dà un file al mese
            for m in range(1, 11): minuti(c, 2026, m, prova)
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda c: minuti(c, 2025, None, prova), coppie)); list(ex.map(anno_2026, coppie)); list(ex.map(lambda l: differenze(*l, prova), [l for l in mesi_da_misurare(True) if l[0] in coppie]))
    for a in (2025, 2026): controlla_ora(pd.concat([pd.read_parquet(f) for f in sorted((DATI / "chiuso").glob(f"{'EURUSD' if 'EURUSD' in coppie else coppie[0]}_{a}*.parquet"))]))
    controlla_completo(coppie); prepara_tabelle.tassi(prova); prepara_tabelle.differenze(prova)


def main(a: list) -> None:
    DATI.mkdir(exist_ok=True)
    def sicuro(fn, *x):
        try: fn(*x)
        except Exception as e: print("ERRORE", fn.__name__, *x, repr(e)[:200], flush=True)      # noqa: BLE001  si riprova rilanciando
    if a[0] == "minuti": lavori = [(minuti, c, y) for y in reversed(ANNI) for c in TUTTE]
    elif a[0] == "storia": lavori = [(minuti, c, y) for y in (2015, 2014, 2013) for c in TUTTE]
    elif a[0] == "differenze": lavori = [(differenze, *l) for l in mesi_da_misurare(False)]
    elif a[0] == "chiuso": chiuso(int(a[1]), a[2:]); print("finito", a); return
    else: raise SystemExit(__doc__)
    with ThreadPoolExecutor(2) as ex: list(ex.map(lambda l: sicuro(*l), lavori))
    print("finito", a, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
