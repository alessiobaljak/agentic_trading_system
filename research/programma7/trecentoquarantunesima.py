"""Prove 341 (gemello in BUSD o USDC) e 342 (contratto garantito in moneta): ordine in attesa sul contratto sottile, coperto sul fratello in USDT.

Regole: `TRECENTOQUARANTUNESIMA.md`, `TRECENTOQUARANTADUESIMA.md`. Il contratto gemello è il parametro `famiglia`: "gemelli" (341), "moneta" (342).
Uso: python3 -m research.programma7.trecentoquarantunesima <passo> [famiglia]
  passi: candele, funding, scambi, cancello (solo conteggi), calcolo (rendimenti: solo dopo il via della sessione principale).
Dati: solo file pubblici di data.binance.vision fino al 31 dicembre 2024, in `research/data/x341/` (il prezzo in npz, gli scambi solo per i minuti utili).
"""
from __future__ import annotations

import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "data" / "x341"
FILTRI = QUI / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json"
ELENCO = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
FILE = "https://data.binance.vision"


def minuto(d: str) -> int:
    return (date.fromisoformat(d) - date(1970, 1, 1)).days * 1440


G0, G1 = minuto("2020-12-01"), minuto("2025-01-01")          # griglia: dicembre 2020 solo per la mediana iniziale
INIZIO = minuto("2021-01-01")
N = G1 - G0
VARIANTI = {"A": 0.015, "B": 0.007, "C": 0.03}
QUOTA, CONTO, MAX_COPPIE, DURATA, VOLTE = 100.0, 1000.0, 10, 61, 5
MAKER, TAKER, SCARTO_SCADENZA = 0.0002, 0.0005, 0.002
GARANZIA = 10.0


def scarto(base: str) -> float:
    return 0.0001 if base in ("BTC", "ETH", "SOL") else 0.0002


# ------------------------------------------------------------------ scarico ------------------------------------------------------------------
def prendi(url: str, tentativi: int = 5):
    for i in range(tentativi):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if i == tentativi - 1:
                raise
        except Exception:  # noqa: BLE001
            if i == tentativi - 1:
                raise
        time.sleep(2 ** i)


def elenco(prefisso: str, cosa: str = "Prefix") -> list:
    out, segno = [], ""
    while True:
        t = prendi(f"{ELENCO}?delimiter=/&prefix={prefisso}&marker={segno}").decode()
        trovati = re.findall(rf"<{cosa}>([^<]+)</{cosa}>", t)
        if cosa == "Prefix":
            trovati = [x for x in trovati if x != prefisso]
        out += trovati
        if "<IsTruncated>true" not in t:
            return out
        segno = re.findall(r"<NextMarker>([^<]+)</NextMarker>", t)[0] if "<NextMarker>" in t else out[-1]


def leggi_zip(grezzo: bytes, colonne: list) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(grezzo)) as z:
        testo = z.read(z.namelist()[0])
    intestazione = 0 if testo[:1].isalpha() else None
    return pd.read_csv(io.BytesIO(testo), header=intestazione, usecols=colonne)


def coppie(famiglia: str) -> list:
    """(mercato del sottile, simbolo sottile, fratello, base, etichetta, primo mese, ultimo mese) dai soli nomi dell'archivio."""
    f = DATI / f"coppie_{famiglia}.json"
    if f.exists():
        return [tuple(x) for x in json.loads(f.read_text())]
    nomi = lambda m: [p.split("/")[-2] for p in elenco(f"data/futures/{m}/monthly/klines/")]
    um = nomi("um")
    usdt = {s for s in um if s.endswith("USDT")}
    out = []
    if famiglia == "gemelli":
        for s in um:
            for fine, primo in (("BUSD", "2020-12"), ("USDC", "2023-12")):
                if re.fullmatch(rf"[A-Z0-9]+{fine}", s) and s[:-4] + "USDT" in usdt:
                    out.append(("um", s, s[:-4] + "USDT", s[:-4], fine, primo, "2024-12"))
    else:
        for s in nomi("cm"):
            if s.endswith("USD_PERP") and s[:-8] + "USDT" in usdt:
                out.append(("cm", s, s[:-8] + "USDT", s[:-8], "moneta", "2020-12", "2024-12"))
    DATI.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out))
    return out


def _mese_candele(lavoro):
    mercato, s, mese = lavoro
    dest = DATI / "k" / mercato / s / f"{mese}.npz"
    grezzo = prendi(f"{FILE}/data/futures/{mercato}/monthly/klines/{s}/1m/{s}-1m-{mese}.zip")
    if grezzo is None:
        return 0
    d = leggi_zip(grezzo, [0, 1, 2, 3, 4, 5, 7, 8]).to_numpy(dtype=float)
    m = (d[:, 0] // 60000).astype(np.int64)
    assert m.max() < G1, (s, mese)
    q = d[:, 6] if mercato == "um" else d[:, 5]                  # um: valore in dollari; cm: numero di contratti
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.stem + ".tmp.npz")
    np.savez_compressed(tmp, m=m, o=d[:, 1], h=d[:, 2], l=d[:, 3], c=d[:, 4], q=q, n=d[:, 7].astype(np.int32))
    tmp.rename(dest)
    return 1


def _mesi_voluti(mercato: str, s: str, primo: str, ultimo: str) -> list:
    chiavi = elenco(f"data/futures/{mercato}/monthly/klines/{s}/1m/", "Key")
    return [k[-11:-4] for k in chiavi if k.endswith(".zip") and primo <= k[-11:-4] <= ultimo]


def scarica_candele(famiglia: str) -> None:
    voluti = {}
    with ThreadPoolExecutor(8) as ex:
        c = coppie(famiglia)
        for x, mesi in zip(c, ex.map(lambda x: _mesi_voluti(x[0], x[1], x[5], x[6]), c)):
            voluti.setdefault((x[0], x[1]), set()).update(mesi)
        fratelli = [("um", x[2], mesi) for x in c for mesi in [voluti[(x[0], x[1])]]]
        for mercato, s, mesi in fratelli:
            voluti.setdefault((mercato, s), set()).update(mesi)
        lavori = [(m, s, mese) for (m, s), mesi in sorted(voluti.items()) for mese in sorted(mesi)
                  if not (DATI / "k" / m / s / f"{mese}.npz").exists()]
        print(famiglia, "coppie", len(c), "file da scaricare", len(lavori), flush=True)
        fatti = 0
        for i, r in enumerate(ex.map(_mese_candele, lavori)):
            fatti += r
            if (i + 1) % 500 == 0:
                print(" ", i + 1, "di", len(lavori), flush=True)
    print("fatti", fatti, "mancanti (fratello senza il mese)", len(lavori) - fatti)


def scarica_funding(famiglia: str) -> None:
    simboli = sorted({(x[0], x[1]) for x in coppie(famiglia)} | {("um", x[2]) for x in coppie(famiglia)})

    def uno(x):
        mercato, s = x
        dest = DATI / "f" / mercato / f"{s}.csv"
        if dest.exists():
            return 1
        chiavi = [k for k in elenco(f"data/futures/{mercato}/monthly/fundingRate/{s}/", "Key") if k.endswith(".zip") and "2020-12" <= k[-11:-4] <= "2024-12"]
        pezzi = [leggi_zip(prendi(f"{FILE}/{k}"), [0, 1, 2]).set_axis(["ms", "ore", "tasso"], axis=1) for k in chiavi]
        dest.parent.mkdir(parents=True, exist_ok=True)
        (pd.concat(pezzi) if pezzi else pd.DataFrame(columns=["ms", "ore", "tasso"])).to_csv(dest, index=False)
        return int(bool(pezzi))

    with ThreadPoolExecutor(8) as ex:
        r = list(ex.map(uno, simboli))
    print("funding: simboli", len(simboli), "con dati", sum(r))


def funding_di(mercato: str, s: str):
    d = pd.read_csv(DATI / "f" / mercato / f"{s}.csv")
    assert not len(d) or (d["tasso"].abs().max() < 0.1 and d["ms"].min() > 1.5e12), (mercato, s, "colonne del funding non come attese")
    return (np.round(d["ms"].to_numpy(dtype=float) / 60000).astype(np.int64), d["tasso"].to_numpy(dtype=float)) if len(d) else (np.array([], np.int64), np.array([]))


def verifica_funding(famiglia: str) -> None:
    """Le colonne del funding, lette dal programma: nomi dell'intestazione di un file pubblico e controlli sui file scaricati (solo conteggi)."""
    for mercato, s in (("um", "BTCUSDT"), ("cm", "BTCUSD_PERP")):
        with zipfile.ZipFile(io.BytesIO(prendi(f"{FILE}/data/futures/{mercato}/monthly/fundingRate/{s}/{s}-fundingRate-2024-01.zip"))) as z:
            print("intestazione", mercato, z.read(z.namelist()[0]).split(b"\n")[0].decode().strip())
    simboli = sorted({(x[0], x[1]) for x in coppie(famiglia)} | {("um", x[2]) for x in coppie(famiglia)})
    righe, male, lontani, vuoti = 0, 0, 0.0, 0
    for mercato, s in simboli:
        d = pd.read_csv(DATI / "f" / mercato / f"{s}.csv")
        if not len(d):
            vuoti += 1
            continue
        righe += len(d)
        male += int((~d["ore"].isin([1, 2, 4, 8])).sum() + (d["tasso"].abs() > 0.05).sum() + (d["ms"] >= G1 * 60000).sum())
        lontani = max(lontani, float((np.abs(d["ms"] - np.round(d["ms"] / 3600000) * 3600000)).max()) / 1000)
    print("simboli", len(simboli), "senza funding", vuoti, "righe", righe, "righe fuori dalle attese", male, "distanza massima dall'ora (s)", lontani)


# ------------------------------------------------------------------ griglia e candidati -------------------------------------------------------
def griglia(mercato: str, s: str) -> dict:
    g = {k: np.full(N, np.nan) for k in "ohlcq"}
    g["n"] = np.zeros(N, np.int32)
    for f in sorted((DATI / "k" / mercato / s).glob("????-??.npz")):
        d = np.load(f)
        i = d["m"] - G0
        ok = (i >= 0) & (i < N)
        for k in "ohlcqn":
            g[k][i[ok]] = d[k][ok]
    return g


class Coppia:
    """Due griglie allineate (indice = minuto dall'inizio della griglia). `taglia` = dollari di un contratto in moneta, None per i gemelli."""

    def __init__(self, nome, base, etichetta, g, f, filtro_g=None, filtro_f=None, taglia=None):
        self.nome, self.base, self.etichetta, self.g, self.f, self.taglia = nome, base, etichetta, g, f, taglia
        self.filtro_g, self.filtro_f = filtro_g or {}, filtro_f or {}
        self.fc = pd.Series(f["c"]).ffill().to_numpy()
        attivi = np.flatnonzero(g["n"] > 0)
        self.ultimo = int(attivi[-1]) if len(attivi) else -1
        dev = np.where((g["n"] > 0) & (f["n"] > 0), np.abs(g["c"] / f["c"] - 1), np.nan)
        med = pd.Series(dev).rolling(1440, min_periods=720).median().shift(1).to_numpy()
        self.R = np.full(len(g["o"]), np.nan)
        self.R[1:] = np.where(f["n"][:-1] > 0, f["c"][:-1], np.nan)
        self.ammessa = (med < 0.003) & np.isfinite(self.R)

    def livello(self, d, lato):
        return self.R * (1 - lato * d)

    def candidati(self, d: float, dal: int = 0):
        """Minuti in cui il livello può essere passato (dalle candele): [(minuto, lato)] con lato +1 = acquisto, -1 = vendita."""
        g = self.g
        base = self.ammessa & (g["n"] > 0)
        base[:dal] = False
        out = []
        for lato, estremo in ((1, g["l"]), (-1, g["h"])):
            L = self.livello(d, lato)
            with np.errstate(invalid="ignore"):
                ok = base & (lato * (g["o"] - L) > 0) & (lato * (L - estremo) > 0)
            if self.taglia is None:
                ok &= g["q"] >= VOLTE * 5.0
            else:
                ok &= g["q"] >= VOLTE * int(QUOTA // self.taglia)
            out += [(int(t), lato) for t in np.flatnonzero(ok)]
        return sorted(out)


class Scambi:
    """Scambi del contratto sottile nei soli minuti utili: minuto (indice di griglia) ordinato, prezzo, quantità (um) o contratti (cm)."""

    def __init__(self, minuti, prezzi, quantita, mancanti=()):
        o = np.argsort(minuti, kind="stable")
        self.m, self.p, self.q = np.asarray(minuti)[o], np.asarray(prezzi, float)[o], np.asarray(quantita, float)[o]
        self.mancanti = set(mancanti)                            # giorni (indice di griglia // 1440) senza file

    def oltre(self, t: int, livello: float, lato: int, contratti: bool) -> float:
        """Valore (um: dollari; cm: contratti) scambiato nel minuto a prezzi strettamente oltre il livello di un ordine con quel lato."""
        a, b = np.searchsorted(self.m, [t, t + 1])
        p, q = self.p[a:b], self.q[a:b]
        dentro = lato * (livello - p) > 0
        return float(q[dentro].sum() if contratti else (p[dentro] * q[dentro]).sum())


def giu(x: float, passo: float) -> float:
    return x if not passo else np.floor(x / passo + 1e-9) * passo


def quantita(c: Coppia, prezzo: float):
    """(quantità in moneta del sottile, quantità del fratello, contratti) per una gamba da 100 dollari; None se sotto un minimo."""
    pg = c.filtro_g.get("passo") or 0.0
    pf = c.filtro_f.get("passo_a_mercato") or 0.0
    ming, minf = c.filtro_g.get("valore_minimo", 5.0), c.filtro_f.get("valore_minimo", 5.0)
    if c.taglia is None:
        q = giu(QUOTA / prezzo, max(pg, pf))
        if q <= 0 or q * prezzo < max(ming, minf):
            return None
        return q, q, None
    n = int(QUOTA // c.taglia)
    q = n * c.taglia / prezzo
    qf = q if not pf else np.floor(q / pf + 0.5) * pf                 # al passo più vicino (chiuso prima del calcolo, 342 punto 2)
    if n < 1 or qf <= 0 or qf * prezzo < minf:
        return None
    return q, qf, n


def operazione(c: Coppia, sc: Scambi, t: int, lato: int, d: float, volte: int = VOLTE, ritardo: int = 0, al_livello: bool = False):
    """L'operazione che nasce nel minuto t se l'ordine di quel lato è riempito (senza guardare il tetto di coppie); None altrimenti.
    Restituisce prezzi, minuti e tipo d'uscita: nessun conto di guadagno qui."""
    g, f = c.g, c.f
    L = float(c.R[t] * (1 - lato * d))
    if not (c.ammessa[t] and g["n"][t] > 0 and lato * (g["o"][t] - L) > 0):
        return None
    qu = quantita(c, L)
    if qu is None:
        return None
    q, qf, ct = qu
    serve = volte * (ct if ct is not None else q * L)
    if sc.oltre(t, L, lato, ct is not None) < serve - 1e-9:
        return None
    cop = min(t + ritardo, len(g["o"]) - 1)
    op = {"coppia": c.nome, "moneta": c.base, "etichetta": c.etichetta, "t": t, "lato": lato, "q": q, "qf": qf, "contratti": ct, "pin": L,
          "f_in": float(c.fc[cop]), "insieme": bool(lato * (L - (f["l"] if lato == 1 else f["h"])[t]) > 0)}
    valore = lambda prezzo: ct if ct is not None else q * prezzo
    for m in range(cop + 1, t + DURATA):
        if m > c.ultimo:
            break
        X = float(c.fc[m - 1])
        if g["n"][m] == 0:
            continue
        if lato * (g["o"][m] - X) > 0:                             # il minuto apre già oltre il livello d'uscita
            if al_livello:
                return op | {"x": m, "tipo": "limite", "pout": X, "f_out": float(c.fc[m])}
            return op | {"x": m, "tipo": "apertura", "pout": float(g["o"][m]), "f_out": float(f["o"][m] if np.isfinite(f["o"][m]) else c.fc[m])}
        estremo = g["h"][m] if lato == 1 else g["l"][m]
        if lato * (estremo - X) > 0 and sc.oltre(m, X, -lato, ct is not None) >= valore(X) - 1e-9:
            return op | {"x": m, "tipo": "limite", "pout": X, "f_out": float(c.fc[m])}
    fine = t + DURATA
    if fine > c.ultimo or fine >= len(g["o"]):                    # gemello senza più dati: ultimo prezzo, fratello allo stesso istante
        u = max(c.ultimo, t)
        return op | {"x": u, "tipo": "fine_dati", "pout": float(g["c"][u]), "f_out": float(c.fc[u])}
    if g["n"][fine] > 0:
        p = float(g["o"][fine])
    else:
        a = fine - 1
        while g["n"][a] == 0:
            a -= 1
        p = float(g["c"][a])
    return op | {"x": fine, "tipo": "scadenza", "pout": p, "f_out": float(f["o"][fine] if np.isfinite(f["o"][fine]) else c.fc[fine - 1])}


def scegli(t, moneta, x) -> np.ndarray:
    """Righe già in ordine (minuto, acquisto prima, coppia): vero per quelle che entrano. Una posizione per moneta (rientra dal minuto dopo
    l'uscita); nessun ordine nuovo con 10 coppie aperte all'inizio del minuto; i riempimenti dello stesso minuto valgono tutti."""
    dentro = np.zeros(len(t), bool)
    aperte, t_ora, quante = {}, None, 0
    for i, (ti, mo, xi) in enumerate(zip(np.asarray(t).tolist(), list(moneta), np.asarray(x).tolist())):
        if ti != t_ora:
            aperte = {k: v for k, v in aperte.items() if v >= ti}
            t_ora, quante = ti, len(aperte)
        if quante >= MAX_COPPIE or mo in aperte:
            continue
        aperte[mo] = xi
        dentro[i] = True
    return dentro


def seleziona(candidate: list) -> list:
    ordinate = sorted(candidate, key=lambda o: (o["t"], -o["lato"], o["coppia"]))
    m = scegli([o["t"] for o in ordinate], [o["moneta"] for o in ordinate], [o["x"] for o in ordinate])
    return [o for o, s in zip(ordinate, m) if s]


def seleziona_tabella(d: pd.DataFrame) -> pd.DataFrame:
    if not len(d):
        return d
    d = d.sort_values(["t", "lato", "coppia"], ascending=[True, False, True], kind="stable")
    return d[scegli(d["t"].to_numpy(), d["moneta"].to_numpy(), d["x"].to_numpy())]


def conto(c: Coppia, op: dict, fund_g, fund_f, manca_moneta: float = 0.0005) -> dict:
    """Lordo, spese e funding in dollari di un'operazione. `fund_*` = (minuti dall'epoca ordinati, tassi). Un regolamento delle 00, 08 o 16
    che non c'è nel file si paga allo 0,05% a sfavore (contratto in moneta: `manca_moneta`)."""
    lato, q, qf, s = op["lato"], op["q"], op["qf"], scarto(c.base)
    nom = (lambda p: op["contratti"] * c.taglia) if c.taglia else (lambda p: q * p)
    lordo_g = lato * q * (op["pout"] - op["pin"])
    lordo_f = -lato * qf * (op["f_out"] - op["f_in"])
    uscita = {"limite": MAKER, "apertura": TAKER + s, "fine_dati": TAKER + s, "scadenza": TAKER + SCARTO_SCADENZA}[op["tipo"]]
    spese = nom(op["pin"]) * MAKER + nom(op["pout"]) * uscita + qf * (op["f_in"] + op["f_out"]) * (TAKER + s)
    a, b = G0 + op["t"], G0 + op["x"]
    fnd, presunti = 0.0, 0
    for (m, r), segno, q_gamba, e_gemello in ((fund_g, lato, q, True), (fund_f, -lato, qf, False)):
        in_moneta = bool(e_gemello and c.taglia)
        val = lambda T: op["contratti"] * c.taglia if in_moneta else q_gamba * float(c.fc[max(T - G0 - 1, 0)])
        i, j = np.searchsorted(m, [a, b], side="right")
        for k in range(i, j):
            fnd -= segno * r[k] * val(int(m[k]))
        primo = (a // 480 + 1) * 480
        if primo <= b:
            u, v = np.searchsorted(m, [primo - 5, b + 5])
            noti = {int(round(x / 60)) * 60 for x in m[u:v]}
            for T in range(primo, b + 1, 480):
                if T not in noti:
                    fnd -= (manca_moneta if in_moneta else 0.0005) * val(T)
                    presunti += 1
    h = slice(op["t"], op["x"] + 1)                                # conto ai prezzi peggiori: sottile al minimo (massimo se venduto), fratello in chiusura
    estremo = (c.g["l"] if lato == 1 else c.g["h"])[h]
    aperto = lato * q * (estremo - op["pin"]) - lato * qf * (c.fc[h] - op["f_in"])
    peggio = float(min(0.0, np.nanmin(aperto))) if np.isfinite(aperto).any() else 0.0
    return op | {"peggio": peggio, "lordo": lordo_g + lordo_f, "spese": spese, "funding": fnd, "netto": lordo_g + lordo_f - spese + fnd, "funding_presunti": presunti}


# ------------------------------------------------------------------ lavoro sui dati veri -------------------------------------------------------
def carica(x, filtri) -> Coppia:
    mercato, s, fratello, base, etichetta = x[:5]
    g, f = griglia(mercato, s), griglia("um", fratello)
    ff = filtri.get(fratello, {"valore_minimo": 5.0})
    fg = {} if mercato == "cm" else filtri.get(s, ff)
    c = Coppia(s, base, etichetta, g, f, fg, ff, (100.0 if base == "BTC" else 10.0) if mercato == "cm" else None)
    return c


def filtri_veri() -> dict:
    return json.loads(FILTRI.read_text())["vero"]


def dal_di(x) -> int:
    return (minuto("2024-01-01") if x[4] == "USDC" else INIZIO) - G0


def minuti_utili(x, filtri) -> np.ndarray:
    c = carica(x, filtri)
    t = sorted({t for d in VARIANTI.values() for t, _ in c.candidati(d, dal_di(x))})
    if not t:
        return np.array([], np.int64)
    m = np.unique(np.asarray(t)[:, None] + np.arange(DURATA + 1)[None, :])
    return m[m < N]


def _giorno(indice: int) -> str:
    return (date(1970, 1, 1) + timedelta(days=(G0 + indice * 1440) // 1440)).isoformat()


def scarica_scambi(famiglia: str) -> None:
    filtri, lavori = filtri_veri(), []
    for x in coppie(famiglia):
        m = minuti_utili(x, filtri)
        for g in np.unique(m // 1440):
            dest = DATI / "t" / x[0] / x[1] / f"{_giorno(int(g))}.npz"
            if not dest.exists():
                lavori.append((x[0], x[1], _giorno(int(g)), m[m // 1440 == g], dest))
    print(famiglia, "giorni di scambi da scaricare", len(lavori), flush=True)

    def uno(lav):
        mercato, s, giorno, m, dest = lav
        assert giorno <= "2024-12-31"
        grezzo = prendi(f"{FILE}/data/futures/{mercato}/daily/aggTrades/{s}/{s}-aggTrades-{giorno}.zip")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if grezzo is None:
            dest.with_suffix(".manca").touch()
            return 0
        d = leggi_zip(grezzo, [1, 2, 5]).to_numpy(dtype=float)
        i = (d[:, 2] // 60000).astype(np.int64) - G0
        ok = np.isin(i, m)
        tmp = dest.with_name(dest.stem + ".tmp.npz")
        np.savez_compressed(tmp, m=i[ok], p=d[ok, 0], q=d[ok, 1])
        tmp.rename(dest)
        return 1

    with ThreadPoolExecutor(8) as ex:
        fatti = 0
        for i, r in enumerate(ex.map(uno, lavori)):
            fatti += r
            if (i + 1) % 1000 == 0:
                print(" ", i + 1, "di", len(lavori), flush=True)
    print("scaricati", fatti, "senza file", len(lavori) - fatti)


def scambi_di(x) -> Scambi:
    m, p, q, manca = [], [], [], []
    cart = DATI / "t" / x[0] / x[1]
    for f in sorted(cart.glob("????-??-??.npz")):
        d = np.load(f)
        m.append(d["m"]); p.append(d["p"]); q.append(d["q"])
    for f in cart.glob("*.manca"):
        manca.append((minuto(f.stem) - G0) // 1440)
    unisci = lambda l, t: np.concatenate(l) if l else np.array([], t)
    return Scambi(unisci(m, np.int64), unisci(p, float), unisci(q, float), manca)


def quantita_garanzia(c: Coppia, prezzo: float) -> float:
    """342: 10 dollari della moneta, o il minimo del contratto in USDT se più alto; al passo per eccesso (per difetto l'ordine sarebbe rifiutato)."""
    soldi = max(GARANZIA, c.filtro_f.get("valore_minimo", 5.0))
    passo = c.filtro_f.get("passo_a_mercato") or 0.0
    return soldi / prezzo if not passo else float(np.ceil(soldi / prezzo / passo - 1e-9) * passo)


def operazioni(famiglia: str, casi: dict) -> tuple:
    """`casi` = {nome: (d, volte, ritardo, al_livello)}. Restituisce {nome: tabella dei riempimenti possibili}, le coppie e le note per coppia."""
    filtri = filtri_veri()
    pezzi, note, meta = {k: [] for k in casi}, {}, {}
    for x in coppie(famiglia):
        c = carica(x, filtri)
        sc = scambi_di(x)
        dal = dal_di(x)
        note[x[1]] = {"moneta": x[3], "minuti_ammessi": int(c.ammessa[dal:].sum()), "giorni_scambi_mancanti": len(sc.mancanti)}
        for nome, (d, volte, ritardo, al_livello) in casi.items():
            ops = []
            for t, lato in c.candidati(d, dal):
                op = operazione(c, sc, t, lato, d, volte, ritardo, al_livello)
                if op is not None:
                    ops.append(op)
            if ops:
                tab = pd.DataFrame(ops)
                tab["doppio"] = tab["t"].duplicated(keep=False)          # acquisto e vendita nello stesso minuto
                tab["fratello_fermo"] = c.f["n"][tab["x"].to_numpy()] == 0
                pezzi[nome].append(tab)
        meta[x[1]] = x
    return {k: pd.concat(v, ignore_index=True) if v else pd.DataFrame() for k, v in pezzi.items()}, meta, note


def anno_di(indice: int) -> int:
    return date.fromordinal(date(1970, 1, 1).toordinal() + (G0 + indice) // 1440).year


def cancello(famiglia: str) -> dict:
    """Solo conteggi: nessun prezzo, spesa o guadagno esce da qui."""
    from research.src.prove import registra
    cand, _, note = operazioni(famiglia, {v: (d, VOLTE, 0, False) for v, d in VARIANTI.items()})
    r = {"famiglia": famiglia, "coppie": len(note), "coppie_con_minuti_ammessi": sum(n["minuti_ammessi"] > 0 for n in note.values()),
         "giorni_scambi_mancanti": sum(n["giorni_scambi_mancanti"] for n in note.values()), "per_coppia": note, "varianti": {}}
    for v in VARIANTI:
        sc = seleziona_tabella(cand[v])
        anni = sc["t"].map(anno_di).value_counts().to_dict()
        r["varianti"][v] = {"come_scritto": {"entrate_per_anno": {str(a): int(anni.get(a, 0)) for a in range(2021, 2025)},
                                             "per_tipo": {k: int(n) for k, n in sc["etichetta"].value_counts().items()},
                                             "monete_con_entrate": int(sc["moneta"].nunique()), "acquisto_e_vendita_stesso_minuto": int(sc["doppio"].sum()),
                                             "giudicabile": all(anni.get(a, 0) >= 50 for a in range(2021, 2025))}}
    cart = QUI / f"risultati_{NOMI[famiglia]}"
    cart.mkdir(exist_ok=True)
    (cart / "cancello.json").write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
    for v, d in VARIANTI.items():
        e = r["varianti"][v]["come_scritto"]
        registra(NOMI[famiglia], f"{v}-cancello-definitivo", {"d": d, "volte": VOLTE, "famiglia": famiglia, "regole": "chiuse prima del calcolo"}, "1m",
                 sum(e["entrate_per_anno"].values()), {"entrate_per_anno": e["entrate_per_anno"]}, "solo conteggi (cancello)", "nessun rendimento calcolato")
        print(v, e["entrate_per_anno"], "monete", e["monete_con_entrate"], "giudicabile", e["giudicabile"], flush=True)
    print("coppie", r["coppie"], "ammesse", r["coppie_con_minuti_ammessi"], "giorni di scambi mancanti", r["giorni_scambi_mancanti"])
    return r


NOMI = {"gemelli": "trecentoquarantunesima", "moneta": "trecentoquarantaduesima"}


# ------------------------------------------------------------------ calcolo (solo dopo il via) ------------------------------------------------
def settimane(giorni_netto: pd.Series) -> pd.Series:
    """Serie per settimana (lunedì in giorni dall'epoca) dal 4 gennaio 2021 al 29 dicembre 2024, utile diviso 1.000."""
    primo, ultimo = minuto("2021-01-04") // 1440, minuto("2024-12-29") // 1440
    s = (giorni_netto.reindex(range(primo, ultimo + 1), fill_value=0.0) / CONTO)
    return s.groupby(primo + (s.index - primo) // 7 * 7).sum()


def garanzia_costi(famiglia: str, filtri) -> tuple:
    """342: la parte in moneta di ogni moneta, coperta: montaggio e smontaggio (pronti 0,1%, perpetuo a mercato) e funding della copertura.
    I costi fuori dalle settimane dell'esame si mettono nel primo o nell'ultimo giorno. Restituisce (serie per giorno, note, margine per giorno)."""
    primo, ultimo = minuto("2021-01-04") // 1440, minuto("2024-12-29") // 1440
    per_giorno, margine, note = {}, {}, {"costi": 0.0, "funding": 0.0, "funding_presunti": 0, "valore_iniziale": 0.0, "monete": 0}
    metti = lambda g, v: per_giorno.__setitem__(min(max(g, primo), ultimo), per_giorno.get(min(max(g, primo), ultimo), 0.0) + v)
    for x in coppie(famiglia):
        c = carica(x, filtri)
        i = np.flatnonzero((c.g["n"] > 0) & (c.f["n"] > 0))
        i = i[i >= dal_di(x)]
        if not len(i):
            continue
        a, b = int(i[0]), int(i[-1])
        q = quantita_garanzia(c, float(c.f["c"][a]))
        note["monete"] += 1
        note["valore_iniziale"] += q * float(c.f["c"][a])
        for g in range((G0 + a) // 1440, (G0 + b) // 1440 + 1):
            margine[g] = margine.get(g, 0.0) + q * float(c.f["c"][a]) * (1 + 1 / 20)
        for t in (a, b):
            costo = q * float(c.f["c"][t]) * (0.001 + TAKER + scarto(c.base))
            note["costi"] -= costo
            metti((G0 + t) // 1440, -costo)
        m, r = funding_di("um", x[2])
        noti = {int(round(v / 60)) * 60 for v in m}
        eventi = [(int(T), tasso) for T, tasso in zip(m, r) if G0 + a < T <= G0 + b]
        for T in range(((G0 + a) // 480 + 1) * 480, G0 + b + 1, 480):
            if T not in noti:
                eventi.append((T, -0.0005))                          # manca: la vendita di copertura paga
                note["funding_presunti"] += 1
        for T, tasso in eventi:
            v = tasso * q * float(c.fc[T - G0 - 1])
            note["funding"] += v
            metti(T // 1440, v)
    return pd.Series(per_giorno, dtype=float).sort_index(), note, margine


def venti_giorni(d: pd.DataFrame) -> pd.DataFrame:
    g = (G0 + d["t"]) // 1440
    return d[~g.isin(g.value_counts().head(20).index)]


def calcolo(famiglia: str) -> None:
    from research.programma6 import asticella
    from research.src import vault
    from research.src.prove import registra
    casi = {}
    for v, d in VARIANTI.items():
        casi |= {v: (d, VOLTE, 0, False), f"{v}-volte20": (d, 20, 0, False), f"{v}-ritardo": (d, VOLTE, 1, False), f"{v}-livello": (d, VOLTE, 0, True)}
    cand, meta, note = operazioni(famiglia, casi)
    scelte = {}
    for nome in list(cand):
        scelte[nome] = seleziona_tabella(cand.pop(nome))
    print("riempimenti scelti", {n: len(d) for n, d in scelte.items() if n in VARIANTI}, flush=True)
    filtri = filtri_veri()
    fatte: dict = {n: [] for n in scelte} | ({f"{v}-funding015": [] for v in VARIANTI} if famiglia == "moneta" else {})
    for s, x in meta.items():
        pezzi = {n: d[d["coppia"] == s] for n, d in scelte.items() if len(d)}
        if not any(len(p) for p in pezzi.values()):
            continue
        c, fg, ff = carica(x, filtri), funding_di(x[0], s), funding_di("um", x[2])
        for n, p in pezzi.items():
            if not len(p):
                continue
            righe = p.to_dict("records")
            fatte[n].append(pd.DataFrame([conto(c, o, fg, ff) for o in righe]))
            if famiglia == "moneta" and n in VARIANTI:
                fatte[f"{n}-funding015"].append(pd.DataFrame([conto(c, o, fg, ff, 0.0015) for o in righe]))
    libri = {n: pd.concat(v, ignore_index=True).sort_values(["t", "coppia"], kind="stable") if v else pd.DataFrame() for n, v in fatte.items()}
    for v in VARIANTI:                                                  # i risultati accanto, dallo stesso libro della versione
        d = libri[v]
        libri[f"{v}-senza_doppi"] = d[~d["doppio"]]
        libri[f"{v}-senza_20_giorni"] = venti_giorni(d)
        if famiglia == "moneta":
            libri[f"{v}-copertura_80_120"] = d[(d["qf"] / d["q"]).between(0.8, 1.2)]
    cart = QUI / f"risultati_{NOMI[famiglia]}"
    cart.mkdir(exist_ok=True)
    gar, nota_gar, margine_gar = garanzia_costi(famiglia, filtri) if famiglia == "moneta" else (pd.Series(dtype=float), {}, {})
    vive: dict = {}                                                     # monete con ordini o posizione, giorno per giorno
    for x in meta.values():
        c = carica(x, filtri)
        i = np.flatnonzero(c.ammessa)
        for g in np.unique((G0 + i[i >= dal_di(x)]) // 1440):
            vive.setdefault(int(g), set()).add(x[3])
    margine = max(len(m) * 2 * QUOTA / 20 + margine_gar.get(g, 0.0) for g, m in vive.items())
    ris, serie = {}, {}
    primo, ultimo = minuto("2021-01-04") // 1440, minuto("2024-12-29") // 1440
    for nome, d in libri.items():
        giorni = d.assign(g=(G0 + d["x"]) // 1440).groupby("g")["netto"].sum() if len(d) else pd.Series(dtype=float)
        giorni = giorni.add(gar, fill_value=0.0)
        serie[nome] = settimane(giorni)
        vault.controlla_serie(serie[nome], "settimane")
        dentro = d[((G0 + d["x"]) // 1440).between(primo, ultimo)] if len(d) else d
        ris[nome] = riassunto(dentro, giorni[(giorni.index >= primo) & (giorni.index <= ultimo)], serie[nome])
        if nome in VARIANTI:
            d.to_csv(cart / f"libro_{nome}.csv.gz", index=False, float_format="%.10g")
    pd.DataFrame(serie).to_csv(cart / "settimane.csv")
    numero = {"gemelli": "341", "moneta": "342"}[famiglia]
    nomi = {f"{numero} {v}": v for v in VARIANTI}
    es = asticella.esame({n: serie[v] for n, v in nomi.items()}, list(nomi))          # indice: il lunedì in giorni dall'epoca
    for n, v in nomi.items():
        ris[v]["esame"] = es["candidate"][n]["in_vigore"]                             # i numeri non ufficiali non si leggono
    generali = {"margine_massimo_leva_20": margine, "garanzia": nota_gar, "note_per_coppia": note}
    (cart / "risultati.json").write_text(json.dumps({"generali": generali, "casi": ris}, indent=1, ensure_ascii=False, default=float) + "\n")
    for nome, r in ris.items():
        v = nome.split("-")[0]
        esito = ("esame: " + r["esame"]["esito"]) if "esame" in r else "controllo accanto (non decide)"
        registra(NOMI[famiglia], nome, {"d": VARIANTI[v], "caso": nome, "famiglia": famiglia}, "1m", r["entrate"],
                 {k: x for k, x in r.items() if k != "anni"}, esito)
    for v in VARIANTI:
        e = ris[v]["esame"]
        print(v, "netto", round(ris[v]["netto"], 1), "anni", {a: round(x, 3) for a, x in ris[v]["rendimento_per_anno"].items()},
              "t", round(e["t"], 2), "p", round(e["probabilita"], 3), e["esito"], flush=True)
    print("margine massimo", round(margine), "garanzia", nota_gar)


def riassunto(d: pd.DataFrame, giorni: pd.Series, w: pd.Series) -> dict:
    curva = w.cumsum()
    anni = pd.to_datetime(w.index, unit="D").year
    r = {"entrate": len(d), "netto": float(w.sum() * CONTO), "rendimento_medio_annuo": float(w.mean() * 52),
         "rendimento_per_anno": {str(a): float(v) for a, v in w.groupby(anni).sum().items()},
         "discesa": float((curva.cummax().clip(lower=0) - curva).max()), "conto_minimo": float(CONTO * (1 + min(curva.min(), 0.0))),
         "sharpe_52": float(w.mean() / w.std() * np.sqrt(52)) if w.std() > 0 else 0.0,
         "senza_dieci_giorni_migliori": float(giorni.sort_values(ascending=False).iloc[10:].sum())}
    if not len(d):
        return r
    somma = lambda col: {str(k): float(v) for k, v in d.groupby(col)["netto"].sum().items()}
    quanti = lambda col: {str(k): int(v) for k, v in d[col].value_counts().items()}
    medio = lambda m: float(m.mean()) if len(m) else 0.0
    facoltativi = {k: int(d[k].sum()) for k in ("doppio", "fratello_fermo") if k in d}
    return r | {"lordo": float(d.lordo.sum()), "spese": float(d.spese.sum()), "funding": float(d.funding.sum()), "netto_medio": float(d.netto.mean()),
                "vinte": float((d.netto > 0).mean()), "vincita_media": medio(d.netto[d.netto > 0]), "perdita_media": medio(d.netto[d.netto <= 0]),
                "peggiori": [float(x) for x in d.netto.nsmallest(5)], "durata_media_minuti": float((d.x - d.t).mean()), "uscite": quanti("tipo"),
                "per_tipo": somma("etichetta"), "per_lato": somma("lato"), "per_insieme": somma("insieme"), "entrate_per_insieme": quanti("insieme"),
                "funding_presunti": int(d.funding_presunti.sum()), "coppie_insieme_massime": massimo_insieme(d),
                "lordo_massimo": massimo_insieme(d) * 2 * QUOTA, "peggiore_aperto": float(d.peggio.min()),
                "somma_peggiori_aperti": float(d.peggio.sum()), "anni": per_anno_solare(d)} | facoltativi


def per_anno_solare(d: pd.DataFrame) -> dict:
    a = d.assign(anno=[anno_di(t) for t in d.x.clip(upper=N - 1)], vinta=d.netto > 0, durata=d.x - d.t)
    g = a.groupby("anno")
    s = g[["netto", "lordo", "spese", "funding"]].sum()
    s["entrate"], s["vinte"], s["durata_media_minuti"] = g.size(), g.vinta.mean(), g.durata.mean()
    return {str(k): {c: float(v) for c, v in r.items()} for k, r in s.iterrows()}


def massimo_insieme(d: pd.DataFrame) -> int:
    ev = sorted([(t, 1) for t in d.t] + [(x + 1, -1) for x in d.x], key=lambda e: (e[0], e[1]))
    return int(np.max(np.cumsum([e[1] for e in ev])))


def main(famiglia: str | None = None) -> None:
    passo = sys.argv[1]
    fam = famiglia or (sys.argv[2] if len(sys.argv) > 2 else "gemelli")
    {"candele": scarica_candele, "funding": scarica_funding, "scambi": scarica_scambi, "cancello": cancello, "calcolo": calcolo,
     "verifica-funding": verifica_funding}[passo](fam)


if __name__ == "__main__":
    main()
