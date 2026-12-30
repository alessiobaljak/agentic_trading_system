"""Prova 224 (REGOLE_224.md, AMBIGUITA_224.md). Solo fino al 31/12/2024. A parti, ognuna sotto il minuto:
python3 -m stock.insieme.calcolo_224 parita | versioni | caso_terne | caso_scorri | caso_famiglie | senza | rapporto"""
from __future__ import annotations
import json
import math
import sys
import itertools
from pathlib import Path
import numpy as np
import pandas as pd

from stock.insieme import posizioni as P
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.giudizio import giudizio

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_224"
RIC = P.RIC
ST = P.STRUMENTI
UNDICI = ["20", "35", "50", "56", "60", "61", "88", "96", "116", "153", "VIX"]
FONDO = ["50", "56", "60", "61", "96", "116", "153", "VIX"]
TURNO = ["20", "35", "88"]
FAMIGLIE = {"freno": ["50", "56", "60", "96", "116", "VIX"], "sempre": ["61", "153"], "calendario": ["20", "88"], "rimbalzo": ["35"]}
SCARTO = np.array([0.0002, 0.0002, 0.0005, 0.0005, 0.0005, 0.0005, 0.0005])
SEC, FINRA, DEBITO, CORTO = 0.0000206, 0.000166, 0.0675, 0.03
INIZIO = pd.Timestamp("2016-05-02")
CAPITALE, TETTO, L176 = 10_000.0, 1.9, 0.5


def carica() -> dict:
    cal, ret, H = P.posizioni()
    cal_s = pd.Series(cal, index=cal)
    D = {"cal": cal, "gap": cal_s.diff().dt.days.fillna(1).to_numpy(float), "c": contanti_giornalieri(cal).to_numpy(float)}
    D["rn"] = np.column_stack([ret[s]["rn"].to_numpy() for s in ST])
    D["ri"] = np.column_stack([ret[s]["ri"].to_numpy() for s in ST])
    D["H"] = {k: (H[k][0][ST].to_numpy(float), H[k][1][ST].to_numpy(float)) for k in UNDICI}
    # prezzi non aggiustati (per le azioni intere e la tassa FINRA)
    files = {"SPY": "SPY.csv", "QQQ": "QQQ.csv", "IEF": "p28_yahoo_IEF.csv", "TLT": "p61_yahoo_TLT.csv", "GLD": "p61_yahoo_GLD.csv",
             "DBC": "p61_yahoo_DBC.csv", "UUP": "p61_yahoo_UUP.csv"}
    pr = []
    for s in ST:
        t = vault.taglia(pd.read_csv(RIC / "dati" / files[s], index_col=0, parse_dates=True))
        pr.append(t["Close"].reindex(cal).ffill().bfill().shift(1).bfill().to_numpy(float))
    D["prezzo"] = np.column_stack(pr)
    s176 = P.serie()["176"]
    D["s176"] = s176
    # notte della data t (chiusura) -> rendimento di t+1
    D["r176"] = s176.reindex(cal).shift(1).to_numpy(float)
    orig = pd.read_csv(RIC / "prova_176" / "risultati" / "serie_completo_sviluppo.csv", index_col=0, parse_dates=True)
    orig = vault.taglia(orig)["elenco completo, +1 pb per lato"]
    D["com176"] = (orig - s176).reindex(cal).shift(1).fillna(0.0).to_numpy(float)
    D["i0"] = int(cal.searchsorted(INIZIO))
    D["idx"] = cal[D["i0"]:]
    D["spy"] = pd.Series((1 + D["rn"][:, 0]) * (1 + D["ri"][:, 0]) - 1, index=cal).iloc[D["i0"]:]
    D["cc"] = pd.Series(D["c"], index=cal).iloc[D["i0"]:]
    D["fine_mese"] = [i for i in range(len(cal) - 2) if cal[i].month != cal[i + 1].month]
    return D


# ---------------------------------------------------------------- quote unite
def unisci(D, quote: dict):
    wn = sum(q * D["H"][k][0] for k, q in quote.items() if q)
    wd = sum(q * D["H"][k][1] for k, q in quote.items() if q)
    return wn, wd


def q_A(turno=TURNO):
    return {k: (1 / 3 if k in turno else 1 / 8) for k in UNDICI}


def q_B(fam=FAMIGLIE):
    return {k: 0.25 / len(v) for v in fam.values() for k in v}


def q_U():
    return {k: 1 / 11 for k in UNDICI}


def moltiplicatore(D, wn, wd) -> np.ndarray:
    libro = (1 + (wn * D["rn"]).sum(1)) * (1 + (wd * D["ri"]).sum(1)) - 1
    spy = (1 + D["rn"][:, 0]) * (1 + D["ri"][:, 0]) - 1
    m = np.ones(len(libro))
    for d in D["fine_mese"]:
        if d - 63 < 0 or D["cal"][d] < pd.Timestamp("2016-04-01"):
            continue
        sb = libro[d - 63:d].std(ddof=1)
        m[d + 2:] = spy[d - 63:d].std(ddof=1) / sb if sb > 0 else 1.0
    return m


# ---------------------------------------------------------------- motore
def motore(D, wn, wd, m=None, tetto=TETTO, con176=False, doppie=False, dettagli=False):
    """wn/wd = quote prima di m (T x 7). Rende la serie del conto dal 2/5/2016."""
    T = len(D["cal"])
    k = 2.0 if doppie else 1.0
    if m is not None:
        wn, wd = wn * m[:, None], wd * m[:, None]
    q176 = np.zeros(T)
    if con176:
        q176 = np.where(np.isfinite(D["r176"]), L176, 0.0)
    r176 = np.nan_to_num(D["r176"])
    if tetto is not None:
        def taglia(w, occupato):
            g = np.abs(w).sum(1)
            lim = tetto - occupato
            f = np.where(g > lim, lim / np.maximum(g, 1e-12), 1.0)
            return w * f[:, None]
        wn, wd = taglia(wn, q176), taglia(wd, 0.0)
    scarto, sec, finra = SCARTO * k, SEC * k, FINRA * k
    rn, ri, pz, c, gap = D["rn"], D["ri"], D["prezzo"], D["c"], D["gap"]
    i0 = D["i0"]
    E_ = 1.0
    V = np.zeros(7)
    x = np.zeros(T - i0)
    d = {n: np.zeros(T - i0) for n in ("spese", "debito", "prestito", "interessi", "lorda_n", "lorda_g", "scambio")}
    piccoli, corti_min, tagli_int, corti_tot, margine, trade_list = 0, np.inf, 0, 0, 0, []
    morto = False

    def ordine(target_w, t, i):
        nonlocal E_, V, piccoli, corti_min, tagli_int, corti_tot
        tg = target_w * E_
        for j in np.flatnonzero(tg < 0):
            az = math.floor(-tg[j] * CAPITALE / pz[t, j])
            nuovo = -az * pz[t, j] / CAPITALE
            corti_tot += 1
            if abs(nuovo / tg[j] - 1) > 0.20:
                tagli_int += 1
            if az:
                corti_min = min(corti_min, az * pz[t, j])
            tg[j] = nuovo
        tr = tg - V
        a = np.abs(tr)
        vend = np.maximum(-tr, 0.0)
        cs = float((a * scarto).sum() + vend.sum() * sec + (vend / pz[t] * finra).sum())
        if dettagli:
            dol = a * CAPITALE
            trade_list.extend(dol[dol > 0.005].tolist())
        d["spese"][i] += cs / E_
        d["scambio"][i] += float(a.sum()) / E_
        E_ -= cs
        V = tg

    ordine(wn[i0], i0, 0)          # ingresso: chiusura del giorno prima del periodo
    iniz = 1.0
    for t in range(i0, T):
        i = t - i0
        base = iniz
        # notte
        E0 = E_
        lungo = float(V[V > 0].sum()) + q176[t] * E0 / 2
        corto = float(-V[V < 0].sum())
        ng = V * rn[t]
        E_ += float(ng.sum()) + q176[t] * E0 * r176[t]
        if doppie and q176[t] > 0:
            E_ -= q176[t] * E0 * (0.0002 + D["com176"][t])
        V = V + ng
        interesse = max(E0 - lungo, 0.0) * c[t]
        debito = max(lungo - E0, 0.0) * DEBITO / 360 * gap[t]
        prestito = corto * CORTO / 360 * gap[t]
        E_ += interesse - debito - prestito
        d["interessi"][i], d["debito"][i], d["prestito"][i] = interesse / E0, debito / E0, prestito / E0
        d["lorda_n"][i] = (float(np.abs(V).sum()) + q176[t] * E0) / max(E_, 1e-9)
        if E_ < 0.25 * V[V > 0].sum() + 0.30 * (-V[V < 0].sum()):
            margine += 1
        if E_ <= 0:
            x[i] = -1.0
            morto = True
            break
        ordine(wd[t], t, i)
        d["lorda_g"][i] = float(np.abs(V).sum()) / E_
        g = V * ri[t]
        E_ += float(g.sum())
        V = V + g
        if E_ <= 0:
            x[i] = -1.0
            morto = True
            break
        if t + 1 < T:
            ordine(wn[t + 1], t, i)
        x[i] = E_ / base - 1
        iniz = E_
    out = pd.Series(x, index=D["idx"])
    if not dettagli:
        return out
    tl = np.array(trade_list)
    info = {n: float(v.mean() * 252) for n, v in d.items() if n not in ("lorda_n", "lorda_g")}
    info |= {"lorda_media_notte": float(d["lorda_n"].mean()), "lorda_max_notte": float(d["lorda_n"].max()), "lorda_media_giorno": float(d["lorda_g"].mean()),
             "lorda_max_giorno": float(d["lorda_g"].max()), "scambi_sotto_1_dollaro": float((tl < 1).mean()), "scambio_mediano_dollari": float(np.median(tl)),
             "scambio_minimo_dollari": float(tl.min()), "corto_minimo_dollari": float(corti_min) if np.isfinite(corti_min) else None,
             "corti_arrotondati_oltre_20": tagli_int, "corti_ordini": corti_tot, "margine_non_basta": margine, "conto_a_zero": morto,
             "m_medio": float(m[i0:].mean()) if m is not None else 1.0, "m_max": float(m[i0:].max()) if m is not None else 1.0}
    return out, info


def conto(D, quote, con176=False, m=None, ritardo=False, **kw):
    wn, wd = unisci(D, quote)
    if m is None:
        m = moltiplicatore(D, wn, wd)
    elif m is False:
        m = None
    if ritardo:
        wn, wd = _rit(wn), _rit(wd)
        m = None if m is None else np.r_[1.0, m[:-1]]
    return motore(D, wn, wd, m=m, con176=con176, **kw)


def _rit(a):
    b = np.zeros_like(a)
    b[1:] = a[:-1]
    return b


def versione(D, nome, **kw):
    """A, B, U, e C / U176 (con la 176, m di A o di U)."""
    q = {"A": q_A(), "B": q_B(), "U": q_U(), "C": q_A(), "U176": q_U()}[nome]
    return conto(D, q, con176=nome in ("C", "U176"), **kw)


def sola(D, k, ell=1.0, ritardo=False, doppie=False):
    wn, wd = D["H"][k]
    if ritardo:
        wn, wd = _rit(wn), _rit(wd)
    return motore(D, wn * ell, wd * ell, tetto=None, doppie=doppie)


# ---------------------------------------------------------------- misure
def annuo(x):
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x):
    e = np.cumprod(1 + x.to_numpy(float))
    return float((e / np.maximum.accumulate(np.maximum(e, 1.0)) - 1).min())


def shc(x, c):
    return E.sharpe(x - c.reindex(x.index).fillna(0.0))


def per_anno(x):
    return {int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)}


# ---------------------------------------------------------------- parità
def parita(D):
    cal, rn, ri, c, gap = D["cal"], D["rn"], D["ri"], D["c"], D["gap"]
    S = P.serie()
    sec = SEC
    out = []
    for k in UNDICI:
        wn, wd = D["H"][k]
        salvata = S[k]
        pn, pd_ = wn[:, 0], wd[:, 0]
        nxt = np.r_[wn[1:, 0], wn[-1, 0]]          # posizione presa alla chiusura di t
        spy = (1 + rn[:, 0]) * (1 + ri[:, 0]) - 1
        if k in ("20", "50", "88", "VIX", "153"):   # ordini in chiusura: costo nel giorno dell'ordine
            j = {"88": 2}.get(k, 0)
            pos = wd[:, j]
            prox = np.r_[pos[1:], pos[-1]]
            r = (1 + rn[:, j]) * (1 + ri[:, j]) - 1
            dv = prox - pos
            lato = {"20": 0.0002, "50": 0.00015, "88": 0.0001, "VIX": 0.0001, "153": 0.0002}[k]
            x = pos * r - (lato * np.abs(dv) + sec * np.maximum(-dv, 0))
            if k == "88":
                x = np.where(pos == 1, r, c) - (lato * np.abs(dv) + sec * np.maximum(-dv, 0))
            if k == "153":
                b = wd[:, 2]
                db = np.r_[b[1:], b[-1]] - b
                rb = (1 + rn[:, 2]) * (1 + ri[:, 2]) - 1
                deb = np.r_[0.0, b[:-1]]
                x = pos * r + b * rb - lato * np.abs(db) - sec * np.maximum(-db, 0) - b * DEBITO / 360 * gap
        elif k == "35":
            a, b = wn[:, 1], wd[:, 1]
            r = np.where((a == 1) & (b == 1), (1 + rn[:, 1]) * (1 + ri[:, 1]) - 1, np.where(b == 1, ri[:, 1], 0.0))
            entra = (b == 1) & (a == 0)
            esce = (b == 1) & (np.r_[a[1:], 0.0] == 0)
            x = r - 0.0002 * entra - 0.0002 * esce
        elif k == "56":
            w = pn
            prox = nxt
            R = spy
            x = w * R
            cost = np.zeros(len(cal))
            ordini = pd.read_csv(RIC / "prova_056" / "risultati" / "pesi_per_ordine.csv", index_col=0, parse_dates=True).iloc[:, 3]
            pi, pw = None, 0.0
            for t, v in ordini.items():
                i = cal.get_loc(t)
                der = 0.0
                if pi is not None:
                    cr = float(np.prod(1 + spy[pi + 1:i + 1]) - 1)
                    der = pw * (1 + cr) / (1 + pw * cr)
                cost[i] = 0.0001 * abs(v - der) + sec * max(der - v, 0)
                pi, pw = i, float(v)
            x = x - cost
        elif k == "60":
            oo = np.r_[0.0, (1 + ri[:-1, 0]) * (1 + rn[1:, 0]) - 1]
            e = pn
            de = np.r_[e[0], np.diff(e)]
            dtb = c * 252
            x = e * oo + np.maximum(1 - e, 0) * dtb * gap / 365 - np.maximum(e - 1, 0) * DEBITO / 360 * gap - (0.0001 * np.abs(de) + sec * np.maximum(-de, 0))
            x = np.where(e > 0, x, 0.0)
        elif k == "61":
            old, new = wn.copy(), wd.copy()
            da = np.asarray(cal >= pd.Timestamp("2016-01-04"), float)
            old[:, 0] -= da
            new[:, 0] -= da
            contr = (old * rn + new * ri).sum(1)
            cost = 0.0005 * np.abs(new - old).sum(1) + np.maximum(old, 0).sum(1) * DEBITO / 360 * gap + np.maximum(-old, 0).sum(1) * 0.03 * gap / 365
            x = spy * da + contr - cost
        elif k == "96":
            liquidi = 1 - (wn[:, 0] + wd[:, 0]) / 2
            x = wn[:, 0] * rn[:, 0] + wd[:, 0] * ri[:, 0] + liquidi * c - np.abs(wd[:, 0] - wn[:, 0]) * 0.0006
        elif k == "116":
            E_, Pz = 1.0, 0.0
            x = np.zeros(len(cal))
            for t in range(len(cal)):
                E0 = E_
                E_ += Pz * rn[t, 0]
                Pz *= 1 + rn[t, 0]
                T_ = pd_[t] * E_
                tr = T_ - Pz
                E_ -= abs(tr) * 0.0002 + max(-tr, 0) * sec
                Pz = pd_[t] * E_
                E_ += max(0.0, E_ - max(Pz, 0)) * c[t]
                E_ += Pz * ri[t, 0]
                Pz *= 1 + ri[t, 0]
                E_ -= max((pd_[t - 1] if t else 0) - 1, 0) * E0 * DEBITO / 360 * gap[t]
                x[t] = E_ / E0 - 1
        g = pd.Series(x, index=cal).reindex(salvata.index)
        comune = g.index[(g.index >= "2016-02-01") & g.notna()]
        a, b = g.loc[comune], salvata.loc[comune]
        out.append({"strategia": k, "giorni": len(comune), "correlazione": float(np.corrcoef(a, b)[0, 1]), "annuo_rifatto": annuo(a), "annuo_salvato": annuo(b),
                    "scarto_punti": (annuo(a) - annuo(b)) * 100})
    t = pd.DataFrame(out)
    t["ok"] = (t.correlazione >= 0.998) & (t.scarto_punti.abs() <= 0.5)
    t.to_csv(RIS / "parita.csv", index=False)
    print(t.round(4).to_string(index=False))


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    cosa = sys.argv[1]
    if cosa == "parita":
        parita(carica())
    else:
        from stock.insieme import lettura_224
        lettura_224.esegui(cosa, carica())
