"""Il regista, area azioni: le posizioni giornaliere di ogni strategia del paper e del primo demo, strumento per strumento (solo fino al 31/12/2024).
wn[t] = quota tenuta dalla chiusura di t-1 all'apertura di t; wd[t] = dall'apertura alla chiusura di t. Nessun file scritto fuori da stock/insieme/."""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_217 import dati as D
from stock.ricerca.prova_034 import prova as P34
from stock.ricerca.prova_035 import prova as P35
from stock.ricerca.prova_056 import prova as P56
from stock.ricerca.prova_060 import prova as P60
from stock.ricerca.prova_061 import prova as P61
from stock.ricerca.prova_088 import prova as P88
from stock.ricerca.prova_096 import prova as P96
from stock.ricerca.prova_116 import prova as P116
from stock.ricerca.prova_153 import prova as P153

RIC = D.RIC
STRUMENTI = ["SPY", "QQQ", "IEF", "TLT", "GLD", "DBC", "UUP"]
COL34 = "B premio|R=10|positivo|lungo_o_fuori"


def prezzi() -> tuple[pd.DatetimeIndex, dict]:
    """Per ogni strumento: rn (chiusura t-1 -> apertura t) e ri (apertura -> chiusura), con dividendi."""
    spy = vault.taglia(pd.read_csv(RIC / "dati" / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    cal = spy.index
    tav = {"SPY": pd.DataFrame({"AdjOpen": spy["Open"] * spy["Adj Close"] / spy["Close"], "AdjClose": spy["Adj Close"]})}
    q = P35.carica_fondi()["QQQ"]
    tav["QQQ"] = q[["AdjOpen", "AdjClose"]]
    f61 = P61.carica()["fondi"]
    for s in ("TLT", "GLD", "DBC", "UUP"):
        tav[s] = f61[s][["AdjOpen", "AdjClose"]]
    ief = vault.taglia(pd.read_csv(RIC / "dati" / "p28_yahoo_IEF.csv", index_col=0, parse_dates=True))
    a = ief["AdjOpen"] if "AdjOpen" in ief else ief["Open"] * ief["AdjClose"] / ief["Close"]
    tav["IEF"] = pd.DataFrame({"AdjOpen": a, "AdjClose": ief["AdjClose"]})
    ret = {}
    for s, t in tav.items():
        t = vault.taglia(t).reindex(cal)
        prima = t["AdjClose"].ffill().shift(1)
        ret[s] = pd.DataFrame({"rn": t["AdjOpen"] / prima - 1, "ri": t["AdjClose"] / t["AdjOpen"] - 1}).fillna(0.0)
    return cal, ret


def _vuota(cal):
    return pd.DataFrame(0.0, index=cal, columns=STRUMENTI)


def _chiusura(cal, pos: dict):
    """Ordini in chiusura: pos[t] tenuta dalla chiusura di t-1 a quella di t."""
    w = _vuota(cal)
    for s, p in pos.items():
        w[s] = pd.Series(p).reindex(cal).fillna(0.0).to_numpy()
    return w, w.copy()


def _apertura(cal, pos: dict):
    """Ordini in apertura: pos[t] tenuta dall'apertura di t."""
    wd = _vuota(cal)
    for s, p in pos.items():
        wd[s] = pd.Series(p).reindex(cal).fillna(0.0).to_numpy()
    return wd.shift(1).fillna(0.0), wd


def posizioni() -> tuple[pd.DatetimeIndex, dict, dict]:
    cal, ret = prezzi()
    n = len(cal)
    H = {}
    # 20: vigilie di festa, dalla chiusura di v-5 a quella di v+5
    cal16 = cal[cal >= pd.Timestamp("2016-01-04")]          # come nella prova 20: calendario dal 2016, finestre sovrapposte saltate
    feste = pd.bdate_range(cal16[0], cal16[-1]).difference(cal16)
    base, ultima = n - len(cal16), -1
    p = np.zeros(n)
    for v in sorted({int(cal16.searchsorted(h, side="right") - 1) for h in feste}):
        e, x = v - 5, v + 5
        if e < 0 or x > len(cal16) - 1 or e < ultima:
            continue
        p[base + e + 1:base + x + 1] = 1.0
        ultima = x
    H["20"] = _chiusura(cal, {"SPY": pd.Series(p, index=cal)})
    # 35: IBS del QQQ sotto 0,1: dall'apertura di t+1 alla chiusura di t+2
    q = P35.carica_fondi()["QQQ"]
    x = P35.ibs(q["High"].to_numpy(float), q["Low"].to_numpy(float), q["Close"].to_numpy(float))
    wn, wd, fine = np.zeros(len(q)), np.zeros(len(q)), -1
    for t in range(len(q) - 1):
        if q.index[t] < P35.INIZIO_FONDI or not x[t] < 0.1 or fine > 2 * (t + 1):
            continue
        u = min(t + 2, len(q) - 1)
        wd[t + 1:u + 1] = 1.0
        wn[t + 2:u + 1] = 1.0
        fine = 2 * u + 1
    a, b = _vuota(cal), _vuota(cal)
    a["QQQ"] = pd.Series(wn, index=q.index).reindex(cal).fillna(0.0)
    b["QQQ"] = pd.Series(wd, index=q.index).reindex(cal).fillna(0.0)
    H["35"] = (a, b)
    # 50: segnale alla chiusura di t, ordine alla chiusura di t+1 (file salvato 0/diverso da 0 dopo)
    sc = __import__("stock.ricerca.prova_050.prova", fromlist=["x"])
    d50 = sc.carica()
    seg = sc.segnale(d50, {"segnale": "VIX9D/VIX"})
    H["50"] = _chiusura(cal, {"SPY": seg.shift(2)})
    # 56: pesi per ordine salvati, ordine alla chiusura
    w56 = pd.read_csv(RIC / "prova_056" / "risultati" / "pesi_per_ordine.csv", index_col=0, parse_dates=True)
    H["56"] = _chiusura(cal, {"SPY": w56.iloc[:, 3].reindex(cal).ffill().shift(1)})
    # 60: quota dall'apertura
    d = P60.carica()
    q60 = P60.conto(P60.VARIANTI[1], d["SPY"], d["DFF"], d["DTB3"])["E"]
    H["60"] = _apertura(cal, {"SPY": q60.reindex(cal).shift(-1).ffill()})
    # 61: SPY fisso piu' la gamba mensile (ordine all'apertura)
    d = P61.carica()
    p_new = P61.serie_variante(d, 1)[2]
    pos = {s: p_new[s] for s in p_new.columns}
    a, b = _apertura(cal, pos)
    da = cal >= pd.Timestamp(P61.INIZIO_GIUDIZIO)
    a.loc[da, "SPY"] = 1.0
    b.loc[da, "SPY"] = 1.0
    H["61"] = (a, b)
    # 88 e 153: finestre di fine mese sui titoli di Stato
    c88 = P88.carica()[0]
    p88 = pd.Series(P88.posizione(P88.finestre("V3", c88), len(c88)), index=c88)
    H["88"] = _chiusura(cal, {"IEF": p88})
    r153 = P153.finestre("V1", c88)
    p153 = pd.Series(P88.posizione(r153, len(c88)), index=c88)
    H["153"] = _chiusura(cal, {"SPY": pd.Series(1.0, index=cal), "IEF": p153})
    # 96: volatilita' a fine mese, ordine all'apertura, due giorni di fila
    sp = vault.taglia(pd.read_csv(RIC / "dati" / "SPY.csv", index_col=0, parse_dates=True))
    r = sp["Adj Close"].pct_change().to_numpy()
    sr = pd.Series(sp.index, index=sp.index)
    fm = sr.groupby([sp.index.year, sp.index.month]).max().values
    seg96 = {int(sp.index.get_loc(t)): P96.segnale_soglia(r, int(sp.index.get_loc(t))) for t in fm if pd.Timestamp(t) >= pd.Timestamp(P96.PRIMO_SEGNALE)}
    p96 = P96.posizioni(sp.index, seg96, P96.PESO["V4"])
    H["96"] = _apertura(cal, {"SPY": pd.Series(p96[:, 0], index=sp.index)})
    # 116: quota dall'apertura di t+2
    dix, spy_b = P116.carica_dix(), P116.carica_spy()
    s = P116.segnali(dix["dix"].to_numpy(float), dix["gex"].to_numpy(float))
    s.index = dix.index
    w116 = P116.sul_calendario(P116.bersagli(s)["V5"], spy_b.index).fillna(0.0)
    w116 = pd.Series(np.asarray(w116, float), index=spy_b.index)
    H["116"] = _apertura(cal, {"SPY": w116})
    # 34 (demo 1): premio della varianza, ordine alla chiusura di t+1
    d34 = P34.carica()
    v34 = {"famiglia": "B", "R": 10, "regola": "positivo", "lato": "lungo_o_fuori"}
    H["VIX"] = _chiusura(cal, {"SPY": P34.posizione(v34, P34.segnale(v34, d34))})
    return cal, ret, H


def serie() -> dict:
    """Le 13 serie nette salvate (13 e 176 con commissione e tasse: cartella p218 della ricerca)."""
    out = {}
    for k, (f, col, _, _) in D.SERIE.items():
        if k in ("13", "176"):
            out[k] = D.leggi(RIC / "dati" / "p218" / f"serie_{k}.csv", col)
        elif f.startswith("p217:"):
            out[k] = D.leggi(D.USCITA / f"serie_{k}.csv", col)
        else:
            out[k] = D.leggi(RIC / f, col)
    out["VIX"] = D.leggi(RIC / "prova_034" / "risultati" / "serie_nette.csv.gz", COL34)
    return out


def lordo(cal, ret, wn, wd) -> pd.Series:
    rn = sum(wn[s] * ret[s]["rn"] for s in STRUMENTI)
    ri = sum(wd[s] * ret[s]["ri"] for s in STRUMENTI)
    return (1 + rn) * (1 + ri) - 1
