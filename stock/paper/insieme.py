"""Paper a tavolino del conto insieme (prova 224, versione A; stock/insieme/PAPER_224.md). Solo calcoli e file: nessun ordine.

    python3 -m stock.paper.insieme      # in un processo suo (cambia la data di fine e le cartelle delle prove); rilanciabile ogni giorno

Motore e posizioni sono quelli della prova, importati: calcolo_224 (carica, conto, moltiplicatore), posizioni.posizioni, apertura_224 (taglia_D,
pesi56). A ogni giro si scrive uno «specchio» dei file che le prove leggono (base fino all'11/12/2026 + coda scaricata + 45 sedute future a prezzo
fermo, che servono solo al calendario) e si puntano lì le cartelle dei moduli. Base: stock/ricerca/dati/p224/, oppure la copia compressa
stock/insieme/base_224/base.tar.xz se manca.

File scritti: paper_insieme.csv (una riga per giorno e linea, mai riscritta) e insieme_posizioni.csv (posizioni di ogni strategia, congelate:
sul ricalcolo prevalgono). `quota` = obiettivo netto per fondo dopo il moltiplicatore e il tetto, DOPO l'ordine di chiusura di quel giorno.
`costi` = lordo - netto (spese, debito, prestito, meno gli interessi sui contanti)."""
from __future__ import annotations

import io
import math
import sys
import tarfile
import warnings
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from stock.paper import aggiorna as G
from stock.paper import ordine
from stock.ricerca import vault
from stock.ricerca import contanti as CT
from stock.insieme import calcolo_224 as K
from stock.insieme import posizioni as P
from stock.insieme import apertura_224 as A

PAPER = Path(__file__).resolve().parent
STOCK = PAPER.parent
DATI = STOCK / "ricerca" / "dati"
BASE = STOCK / "insieme" / "base_224" / "base.tar.xz"
LAVORO = DATI / "p224paper"
RIGHE, POSIZIONI = "paper_insieme.csv", "insieme_posizioni.csv"
PARTENZA = pd.Timestamp("2026-12-31")                 # ingresso alla chiusura
PRIMO = pd.Timestamp("2027-01-04")                    # primo rendimento
FINE_BASE = pd.Timestamp("2026-12-11")
DA_CODA = "2026-11-01"
FUTURE, FUTURE_MINIME = 45, 12
LINEE = {"224-insieme": K.q_A(), "224-parti-uguali": K.q_U()}
SPY_LINEA = "SPY-insieme"
COLONNE = ["data", "linea", "tipo", "quota", "lordo", "costi", "rendimento_netto", "valore"]
COL_POS = ["data", "strategia", "notte", "giorno", "chiusura", "m", "m_dopo", "m_u", "m_u_dopo", "giornali", "peso_56", "dix", "gex"]

# nome nello specchio -> file della base completa (p224 = righe originali + periodo chiuso)
PREZZI = ["SPY.csv", "QQQ.csv", "yahoo_QQQ.csv", "p28_yahoo_IEF.csv", "p28_yahoo_TLT.csv", "p61_yahoo_TLT.csv", "p61_yahoo_GLD.csv",
          "p61_yahoo_DBC.csv", "p61_yahoo_UUP.csv"]
SIMBOLO = {"SPY.csv": "SPY", "QQQ.csv": "QQQ", "yahoo_QQQ.csv": "QQQ", "p28_yahoo_IEF.csv": "IEF", "p28_yahoo_TLT.csv": "TLT",
           "p61_yahoo_TLT.csv": "TLT", "p61_yahoo_GLD.csv": "GLD", "p61_yahoo_DBC.csv": "DBC", "p61_yahoo_UUP.csv": "UUP",
           "p34_yahoo_VIX.csv": "VIX", "p34_yahoo_VIX3M.csv": "VIX3M", "p50_cboe_VIX9D.csv": "VIX9D"}
INDICI = ["p34_yahoo_VIX.csv", "p34_yahoo_VIX3M.csv", "p50_cboe_VIX9D.csv"]
TASSI = {"p61_fred_DFF.csv": "DFF", "p61_fred_DTB3.csv": "DTB3"}
EPU, VIX56, SPY56 = "p56_fred_USEPUINDXD.csv", "p56_yahoo_VIX.csv", "SPY56.csv"
DIX, PESI = "DIX_raw.csv", "pesi_per_ordine.csv"
ORIGINI = {**{n: DATI / "p224" / n for n in PREZZI + list(TASSI) + INDICI}, EPU: DATI / "chiuso_gb_alias" / EPU,
           VIX56: DATI / "chiuso_gb_alias" / VIX56, SPY56: DATI / "chiuso_gb_alias" / "SPY.csv",
           DIX: STOCK / "ricerca" / "prova_116" / "dati" / DIX, PESI: A.PESI56}


# ------------------------------------------------------------------ base
def base_da_dati() -> dict:
    """I file interi -> solo le righe e le colonne che servono."""
    out = {}
    for n, f in ORIGINI.items():
        d = A._read_csv(f, index_col=0, parse_dates=True)
        if n != PESI:
            d = d[d.index <= FINE_BASE]
        if n in PREZZI or n == SPY56:
            d = d.loc["2007-01-03":, [c for c in d.columns if c != "Volume"]]
        elif n in INDICI or n == VIX56:
            d = d.loc["2007-01-03":, ["Close"]]
        elif n == DIX:
            d = d[["dix", "gex"]]
        out[n] = d
    return out


def salva_base(base: dict, f: Path = BASE) -> int:
    f.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(f, "w:xz", preset=9) as t:
        for n, d in base.items():
            b = d.to_csv(float_format=None if n == PESI else "%.10g", date_format="%Y-%m-%d", index_label="Date").encode()
            i = tarfile.TarInfo(n)
            i.size = len(b)
            t.addfile(i, io.BytesIO(b))
    return f.stat().st_size


def base_compressa(f: Path = BASE) -> dict:
    with tarfile.open(f, "r:xz") as t:
        return {m.name: A._read_csv(io.BytesIO(t.extractfile(m).read()), index_col=0, parse_dates=True) for m in t.getmembers()}


def carica_base() -> dict:
    if all(f.exists() for f in ORIGINI.values()):
        base = base_da_dati()
        if not BASE.exists():
            salva_base(base)
        return base
    return base_compressa()


# ------------------------------------------------------------------ coda scaricata
def scarica(adesso: datetime) -> tuple[dict, dict, list]:
    """Una fonte alla volta. Torna (coda per nome di fonte, errori, note)."""
    coda, errori, note = {}, {}, []

    def prendi(k, f):
        try:
            coda[k] = f()
        except Exception as e:                                   # noqa: BLE001
            errori[k] = repr(e)[:160]

    def yahoo(s):
        try:
            d = G._yahoo(s, DA_CODA) if s == "^VIX3M" else G.yahoo_intero(s, DA_CODA, adesso, note)
        except Exception as e:                                   # noqa: BLE001
            # il riempimento dei buchi (Alpaca) non è riuscito: si tiene Yahoo com'è; la riga si ferma al primo giorno mancante, niente inventato
            note.append(f"{s}: buco non riempito ({repr(e)[:60]})")
            d = G._yahoo(s, DA_CODA)
        d = d.dropna(subset=["Close", "Open", "AdjClose"])
        return d[G.giorni_chiusi(d.index, adesso)]

    for s in ("SPY", "QQQ", "IEF", "TLT", "GLD", "DBC", "UUP"):
        prendi(s, lambda s=s: yahoo(s))
    prendi("VIX", lambda: yahoo("^VIX"))
    prendi("VIX3M", lambda: yahoo("^VIX3M"))
    prendi("VIX9D", lambda: G._cboe("VIX9D").dropna().to_frame("Close"))
    try:
        dff, n = G.dff_con_riserva()
        coda["DFF"] = dff
        if n:
            note.append(n)
    except Exception as e:                                       # noqa: BLE001
        errori["DFF"] = str(e)[:160]
    prendi("DTB3", lambda: G._fred("DTB3"))
    prendi("EPU", G._fred_epu)
    prendi("DIX", G._dix)
    return coda, errori, note


def prolunga(base: dict, coda: dict, errori: dict) -> dict:
    """Base + righe della coda dopo l'ultimo giorno della base. I prezzi corretti nuovi si riscalano sull'ultimo giorno comune."""
    files = {n: d.copy() for n, d in base.items()}
    for n, fonte in [*SIMBOLO.items(), (VIX56, "VIX"), (SPY56, "SPY")]:
        if fonte not in coda or n not in files:
            continue
        o, q = files[n], coda[fonte]
        u = o.index[-1]
        nuove = q[q.index > u]
        if not len(nuove):
            continue
        r = pd.DataFrame(index=nuove.index, columns=o.columns, dtype=float)
        for c in o.columns:
            r[c] = nuove["AdjClose" if c.replace(" ", "") == "AdjClose" else c]
        adj = [c for c in o.columns if c.replace(" ", "") == "AdjClose"]
        if n in PREZZI or n == SPY56:
            if u not in q.index or abs(float(q.loc[u, "Close"]) / float(o.loc[u, "Close"]) - 1) > 0.005:
                errori[fonte] = f"{n}: l'ultimo giorno della base ({u.date()}) manca o non coincide nella coda (frazionamento?)"
                coda.pop(fonte)
                continue
            for c in adj:
                r[c] = nuove["AdjClose"] * float(o.loc[u, c] / q.loc[u, "AdjClose"])
        files[n] = pd.concat([o, r])
    for n, k in TASSI.items():
        if k in coda:
            s = coda[k].dropna()
            files[n] = pd.concat([files[n], s[s.index > files[n].index[-1]].to_frame(files[n].columns[0])])
    if "EPU" in coda:                                            # l'indice «com'è oggi»: FRED lo rivede per circa un mese
        s = coda["EPU"].dropna()
        files[EPU] = s.to_frame("EPU").combine_first(files[EPU])
    if "DIX" in coda:
        d = coda["DIX"][["dix", "gex"]]
        files[DIX] = pd.concat([files[DIX], d[d.index > files[DIX].index[-1]]])
    return files


# ------------------------------------------------------------------ ultimo giorno
def _fino_al_primo_buco(idx: pd.DatetimeIndex) -> pd.Timestamp:
    """Ultima seduta presente senza buchi dopo la base (calendario pubblicato)."""
    ultimo = FINE_BASE
    for g in G.pubblicati(FINE_BASE + pd.Timedelta(days=1), idx.max() + pd.Timedelta(days=1)):
        if g not in idx:
            break
        ultimo = g
    return ultimo


def precedente(d: pd.Timestamp) -> pd.Timestamp:
    g = d - pd.Timedelta(days=1)
    while g.weekday() >= 5 or g.date() in G.FESTIVI:
        g -= pd.Timedelta(days=1)
    return g


def ultimo_giorno(files: dict, adesso: datetime) -> tuple[pd.Timestamp, dict]:
    """L'ultima seduta chiusa con tutte le fonti che servono a quel giorno, e fino a dove arriva ognuna."""
    fin = {SIMBOLO[n]: _fino_al_primo_buco(files[n].dropna().index) for n in PREZZI + INDICI}
    fin["DIX"] = _fino_al_primo_buco(files[DIX].dropna().index)
    fin["DTB3"] = pd.Timestamp(G.prossimo_giorno(files["p61_fred_DTB3.csv"].dropna().index[-1]))   # il conto di d usa il tasso della seduta prima
    d = min(fin.values())
    while not G.giorni_chiusi(pd.DatetimeIndex([d]), adesso)[0]:
        d = precedente(d)
    epu = files[EPU].dropna().index[-1]
    while G.chiude_settimana(d) and epu < d - pd.Timedelta(days=1):   # la 56 decide alla chiusura con l'indice del giorno prima
        fin["EPU"] = epu
        d = precedente(d)
    return d, fin


# ------------------------------------------------------------------ specchio e posizioni
def _scrivi(d: pd.DataFrame, f: Path):
    f.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(f, index_label="Date", date_format="%Y-%m-%d")


def specchio(files: dict, L: pd.Timestamp, cartella: Path, congelati: pd.DataFrame | None = None) -> list:
    """Scrive i file che le prove leggono, tagliati a L, con le sedute future a prezzo fermo (solo calendario). Torna le sedute future."""
    futuri = G.futuri(L)
    if len(futuri) > FUTURE:                                     # fino alla fine di un mese: un mese monco in coda confonde le finestre della 88
        fine = futuri[FUTURE - 1]
        futuri = [g for g in futuri if (g.year, g.month) <= (fine.year, fine.month)]
    dati = cartella / "dati"
    idx = pd.DatetimeIndex(futuri)
    for n in PREZZI:
        d = files[n][files[n].index <= L]
        ferma = pd.DataFrame(index=idx, columns=d.columns, dtype=float)
        for c in d.columns:                                      # apertura = massimo = minimo = chiusura: nessun segnale dentro la giornata
            ferma[c] = float(d[c if c.replace(" ", "") == "AdjClose" else "Close"].iloc[-1])
        _scrivi(pd.concat([d, ferma]), dati / n)
    for n in INDICI + list(TASSI):
        _scrivi(files[n][files[n].index <= L], dati / n)
    g = dati / "chiuso_gb_alias"
    for n, nome in ((EPU, EPU), (VIX56, VIX56), (SPY56, "SPY.csv")):
        _scrivi(files[n][files[n].index <= L], g / nome)
    dix = files[DIX][files[DIX].index <= L].copy()
    if congelati is not None and len(congelati):
        for _, r in congelati[congelati.strategia == "116"].iterrows():
            t = pd.Timestamp(r["data"])
            if t in dix.index and np.isfinite(r["dix"]):
                dix.loc[t, ["dix", "gex"]] = [r["dix"], r["gex"]]
    coda = pd.DataFrame({c: float(dix[c].iloc[-1]) for c in dix.columns}, index=idx)    # la quota di d+1 e d+2 sta su righe non ancora uscite
    _scrivi(pd.concat([dix, coda]), dati / DIX)
    _scrivi(files[PESI], cartella / "ext" / PESI)               # i pesi salvati della 56; punta() ne fa quelli completi
    _scrivi(pd.DataFrame({"elenco completo, +1 pb per lato": [0.0]}, index=[pd.Timestamp("2024-12-31")]),
            cartella / "prova_176" / "risultati" / "serie_completo_sviluppo.csv")
    return futuri


def punta(cartella: Path, L: pd.Timestamp, futuri: list, congelati: pd.DataFrame | None = None) -> dict:
    """Le prove leggono dallo specchio. Torna il D di calcolo_224 su tutto il calendario (passato + future)."""
    dati = cartella / "dati"
    vault.FINE_SVILUPPO = futuri[-1]
    P.RIC = K.RIC = cartella
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for m in (P.P34, P.P35, P.P56, P.P60, P.P61, P.P88, P.P96, P.P116, sys.modules.get("stock.ricerca.prova_050.prova")):
            if m is None:
                continue
            m.DATI = dati
            for sotto in ("scarica", "sc"):
                if hasattr(getattr(m, sotto, None), "DATI"):
                    getattr(m, sotto).DATI = dati
    from stock.ricerca.prova_050 import prova as P50
    P50.DATI = P50.sc.DATI = dati
    P50.sc.INDICI = ["VIX9D"]
    P50.sc.putcall = lambda: pd.DataFrame({"P/C Ratio": [1.0]}, index=[pd.Timestamp("2024-01-02")])     # la regola della 50 non lo usa
    P.P61.scarica.CONFRONTO = []

    def fondi():
        q = A._read_csv(dati / "yahoo_QQQ.csv", index_col=0, parse_dates=True)
        q["AdjOpen"] = q["Open"] * q["AdjClose"] / q["Close"]
        return {"QQQ": q}

    P.P35.carica_fondi = fondi
    spy_cal = A._read_csv(dati / "SPY.csv", index_col=0, parse_dates=True)
    P.P116.carica_spy = lambda: spy_cal                          # di queste barre il conto usa solo le date

    def tassi():
        t = A._read_csv(dati / "p61_fred_DTB3.csv", index_col=0, parse_dates=True).iloc[:, 0]
        return pd.to_numeric(t, errors="coerce").dropna()

    CT._leggi = tassi
    P.serie = lambda: {"176": pd.Series(dtype=float, index=pd.DatetimeIndex([]))}       # la 176 non è nella versione A
    # la 56: decisioni fino a L, con il codice dell'apertura (apertura_224.pesi56)
    A.DATI, A.EXT = dati, cartella / "ext"
    A.PESI56 = cartella / "ext" / PESI
    A.FINE_DATI = pd.Timestamp(G.prossimo_giorno(L)) - pd.Timedelta(days=1)
    inizio, P.P56.INIZIO = P.P56.INIZIO, pd.Timestamp("2025-01-01")    # le decisioni fino al 2024 sono quelle salvate: si calcolano le nuove
    try:
        A.pesi56()
    finally:
        P.P56.INIZIO = inizio
    pesi = A._read_csv(A.EXT / "pesi_56.csv", index_col=0, parse_dates=True)
    if congelati is not None and len(congelati):
        for _, r in congelati[(congelati.strategia == "56") & congelati.peso_56.notna()].iterrows():
            t = pd.Timestamp(r["data"])
            if t <= L:
                pesi.loc[t, "4"] = r["peso_56"]
    _scrivi(pesi.sort_index(), cartella / "prova_056" / "risultati" / PESI)
    D = K.carica()
    D["pesi56"] = pesi["4"]
    return D


def testo(w) -> str:
    return "|".join(f"{s}={v:.12g}" for s, v in zip(P.STRUMENTI, w) if abs(v) > 1e-12)


def vettore(t) -> np.ndarray:
    w = np.zeros(len(P.STRUMENTI))
    if isinstance(t, str) and t:
        for pezzo in t.split("|"):
            s, v = pezzo.split("=")
            w[P.STRUMENTI.index(s)] = float(v)
    return w


def applica_congelati(D: dict, congelati: pd.DataFrame, L: pd.Timestamp) -> list:
    """Le posizioni già scritte prevalgono sul ricalcolo. Torna le differenze trovate."""
    cal, diverse = D["cal"], []
    D["H"] = {k: (a.copy(), b.copy()) for k, (a, b) in D["H"].items()}
    for _, r in congelati.iterrows():
        t = pd.Timestamp(r["data"])
        if t > L:
            continue
        i = cal.get_loc(t)
        wn, wd = D["H"][r["strategia"]]
        for nome, arr, j in (("notte", wn, i), ("giorno", wd, i), ("chiusura", wn, i + 1)):
            v = vettore(r[nome])
            if np.abs(arr[j] - v).max() > 1e-6:
                diverse.append(f"{r['strategia']} {nome} {t.date()}")
            arr[j] = v
    return diverse


def moltiplicatori(D: dict, congelati: pd.DataFrame, L: pd.Timestamp) -> dict:
    out = {}
    for linea, q in LINEE.items():
        m = K.moltiplicatore(D, *K.unisci(D, q))
        col = "m" if linea == "224-insieme" else "m_u"
        for _, r in congelati.drop_duplicates("data").iterrows():
            t = pd.Timestamp(r["data"])
            if t <= L:
                i = D["cal"].get_loc(t)
                m[i], m[i + 1] = r[col], r[col + "_dopo"]
        out[linea] = m
    return out


def netta(D: dict, linea: str, m: np.ndarray, quale: int, i: int) -> np.ndarray:
    """Obiettivo netto per fondo (quale: 0 = notte, 1 = giorno) della riga i, dopo moltiplicatore e tetto."""
    w = sum(q * D["H"][k][quale][i] for k, q in LINEE[linea].items()) * m[i]
    g = np.abs(w).sum()
    return w * (K.TETTO / g) if g > K.TETTO else w


def quota(w) -> str:
    return "|".join(f"{s}={v:.4f}" for s, v in zip(P.STRUMENTI, w) if abs(v) >= 0.00005) or "0"


def serie_conto(D: dict, m: dict, fino: pd.Timestamp, primo: pd.Timestamp, paga_ultima: bool = True) -> dict:
    """Il motore di calcolo_224 da `primo` a `fino`. paga_ultima: l'ordine di chiusura dell'ultimo giorno è pagato (si aggiunge una riga, poi tolta)."""
    cal = D["cal"]
    j = cal.get_loc(fino)
    Dp = A.taglia_D(D, cal[j + 1] if paga_ultima else fino, primo)
    out = {}
    for linea, q in LINEE.items():
        out[linea] = K.conto(Dp, q, m=m[linea][:len(Dp["cal"])]).loc[:fino]
    out[SPY_LINEA] = Dp["spy"].loc[:fino]
    return out


# ------------------------------------------------------------------ un giro
def _leggi_csv(f: Path, colonne: list) -> pd.DataFrame:
    if not f.exists():
        return pd.DataFrame(columns=colonne)
    return A._read_csv(f, dtype={"strategia": str, "linea": str, "quota": str})


def controlla_date(righe: list) -> None:
    for r in righe:
        t = pd.Timestamp(r["data"])
        if (r["tipo"] == "giorno" and t < PRIMO) or (r["tipo"] == "partenza" and t != PARTENZA) or (r["tipo"] not in ("giorno", "partenza")):
            raise vault.PeriodoChiuso(f"riga {r['linea']} {r['tipo']} del {r['data']}: partenza il {PARTENZA.date()}, primo rendimento il {PRIMO.date()}")


def giro(base: dict, coda: dict, errori: dict, uscita: Path, lavoro: Path, adesso: datetime) -> dict:
    ordine.controlla({"224-insieme"}, prova={"224-insieme": 224})
    errori = dict(errori)
    files = prolunga(base, dict(coda), errori)
    L, fin = ultimo_giorno(files, adesso)
    info = {"ultimo": L, "fonti": fin, "errori": errori, "avvisi": [], "nuove": 0}
    congelati = _leggi_csv(uscita / POSIZIONI, COL_POS)
    futuri = specchio(files, L, lavoro, congelati)
    if len(futuri) < FUTURE_MINIME:
        info["avvisi"].append("calendario pubblicato quasi finito (FESTIVI in aggiorna.py): nessuna riga nuova")
        return info
    D = punta(lavoro, L, futuri, congelati)
    diverse = applica_congelati(D, congelati, L)
    if diverse:
        info["avvisi"].append(f"{len(diverse)} posizioni ricalcolate diverse dalle congelate (restano le congelate), prima: {diverse[0]}")
    m = moltiplicatori(D, congelati, L)
    cal = D["cal"]
    i = cal.get_loc(L)
    prossimo = cal[i + 1]
    info["prossimo"] = prossimo
    info["quota_prossimo"] = quota(netta(D, "224-insieme", m["224-insieme"], 1, i + 1))
    entrata = int(cal.searchsorted(PARTENZA, side="right"))       # le posizioni prese alla chiusura del 31/12 = la notte del 4/1
    info["quota_entrata"] = quota(netta(D, "224-insieme", m["224-insieme"], 0, entrata)) if L < PARTENZA else None
    if L < PARTENZA:
        return info
    nuove_pos = []
    gia = set(congelati["data"].astype(str)) if len(congelati) else set()
    for t in cal[(cal >= PARTENZA) & (cal <= L)]:
        if str(t.date()) in gia:
            continue
        j = cal.get_loc(t)
        for k in K.UNDICI:
            wn, wd = D["H"][k]
            r = {"data": str(t.date()), "strategia": k, "notte": testo(wn[j]), "giorno": testo(wd[j]), "chiusura": testo(wn[j + 1]),
                 "m": f"{m['224-insieme'][j]:.12g}", "m_dopo": f"{m['224-insieme'][j + 1]:.12g}", "m_u": f"{m['224-parti-uguali'][j]:.12g}",
                 "m_u_dopo": f"{m['224-parti-uguali'][j + 1]:.12g}", "giornali": "", "peso_56": "", "dix": "", "gex": ""}
            if k == "56" and t in D["pesi56"].index:
                r["peso_56"] = f"{D['pesi56'][t]:.12g}"
                g = files[EPU]["EPU"].get(t - pd.Timedelta(days=1), np.nan)
                r["giornali"] = f"{g:.12g}" if np.isfinite(g) else ""
            if k == "116" and t in files[DIX].index:
                r["dix"], r["gex"] = f"{files[DIX].loc[t, 'dix']:.12g}", f"{files[DIX].loc[t, 'gex']:.12g}"
            nuove_pos.append(r)
    vecchie = _leggi_csv(uscita / RIGHE, COLONNE)
    scritte = {(str(r.data), r.linea, r.tipo): r for r in vecchie.itertuples()}
    valore = {l: float(g["valore"].iloc[-1]) for l, g in vecchie.groupby("linea")} if len(vecchie) else {}
    quote = {l: quota(netta(D, l, m[l], 0, cal.get_loc(PARTENZA) + 1)) for l in LINEE}
    nuove = [{"data": str(PARTENZA.date()), "linea": l, "tipo": "partenza", "quota": quote.get(l, "SPY=1.0000"), "lordo": "", "costi": "",
              "rendimento_netto": "", "valore": "100.000000"} for l in [*LINEE, SPY_LINEA] if (str(PARTENZA.date()), l, "partenza") not in scritte]
    if L >= PRIMO:
        x = serie_conto(D, m, L, PARTENZA + pd.Timedelta(days=1))
        for t in x[SPY_LINEA].index:
            j = cal.get_loc(t)
            for l, s in x.items():
                v = float(s[t])
                k = (str(t.date()), l, "giorno")
                if k in scritte:
                    if abs(float(scritte[k].rendimento_netto) - v) > 1e-6:
                        info["avvisi"].append(f"{k[0]} {l}: scritto {float(scritte[k].rendimento_netto):.6f}, ricalcolato {v:.6f}")
                    continue
                if l == SPY_LINEA:
                    lordo, q = v, "SPY=1.0000"
                else:
                    lordo = float((1 + netta(D, l, m[l], 0, j) @ D["rn"][j]) * (1 + netta(D, l, m[l], 1, j) @ D["ri"][j]) - 1)
                    q = quota(netta(D, l, m[l], 0, j + 1))
                valore[l] = valore.get(l, 100.0) * (1 + v)
                nuove.append({"data": k[0], "linea": l, "tipo": "giorno", "quota": q, "lordo": f"{lordo:.8f}", "costi": f"{lordo - v:.8f}",
                              "rendimento_netto": f"{v:.8f}", "valore": f"{valore[l]:.6f}"})
    controlla_date(nuove)
    uscita.mkdir(parents=True, exist_ok=True)
    for nome, righe, colonne in ((POSIZIONI, nuove_pos, COL_POS), (RIGHE, nuove, COLONNE)):       # solo in coda: le righe scritte non si toccano
        if righe:
            f = uscita / nome
            pd.DataFrame(righe, columns=colonne).to_csv(f, mode="a", header=not f.exists(), index=False)
    info["nuove"] = len(nuove)
    info["valore"] = {l: float(g["valore"].iloc[-1]) for l, g in _leggi_csv(uscita / RIGHE, COLONNE).groupby("linea")}
    return info


def stampa(info: dict) -> None:
    print(f"224 conto insieme: ultimo giorno usato {info['ultimo'].date()}; righe nuove {info['nuove']}")
    if "valore" in info:
        print("  " + ", ".join(f"{l} {v * K.CAPITALE / 100:,.0f} $" for l, v in info["valore"].items()))
    else:
        print(f"  in attesa: ingresso alla chiusura del {PARTENZA.date()}, primo rendimento il {PRIMO.date()}; nessun rendimento scritto")
    if "quota_prossimo" in info:
        print(f"  posizioni del {info['prossimo'].date()} (in seduta): {info['quota_prossimo']}")
    if info.get("quota_entrata"):
        print(f"  entrerebbe il {PARTENZA.date()} in (provvisorio): {info['quota_entrata']}")
    fermo = {k: str(v.date()) for k, v in info["fonti"].items() if v < info["ultimo"] + pd.Timedelta(days=1) and v == min(info["fonti"].values())}
    print(f"  fonti più indietro: {fermo}")
    for k, v in info["errori"].items():
        print(f"  fonte {k} non arrivata: {v[:120]}")
    for a in info["avvisi"][:5]:
        print(f"  AVVISO: {a}")


def main() -> None:
    adesso = datetime.now(G.NY)
    base = carica_base()
    coda, errori, note = scarica(adesso)
    info = giro(base, coda, errori, PAPER, LAVORO / "specchio", adesso)
    stampa(info)
    for n in note[:3]:
        print(f"  nota: {n[:150]}")


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    main()
