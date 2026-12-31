"""Revisione dell'apertura 2025-2026 della prova 224: posizioni e conto riscritti da zero dal revisore.
Non importa niente di stock/insieme ne' delle singole prove. Legge i file grezzi del periodo chiuso (scaricati il 16-17/12/2026), non i file incollati di p224.
Uso come modulo (gli altri script di questa cartella) oppure:  python3 conto_mio.py"""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
import pandas as pd

RIC = Path("/home/user/agentic_trading_system/stock/ricerca")
DATI = RIC / "dati"
FILE = {"SPY": "chiuso_gb_alias/SPY.csv", "QQQ": "chiuso_g1_yahoo_QQQ.csv", "IEF": "chiuso_g1_yahoo_IEF.csv", "TLT": "p6c_yahoo_TLT.csv",
        "GLD": "p6c_yahoo_GLD.csv", "DBC": "p6c_yahoo_DBC.csv", "UUP": "p6c_yahoo_UUP.csv"}
ST = list(FILE)
NOMI = ["20", "35", "50", "56", "60", "61", "88", "96", "116", "153", "VIX"]
FONDO = ["50", "56", "60", "61", "96", "116", "153", "VIX"]
SCARTO = {"SPY": 2e-4, "QQQ": 2e-4, "IEF": 5e-4, "TLT": 5e-4, "GLD": 5e-4, "DBC": 5e-4, "UUP": 5e-4}
SEC, FINRA, DEBITO, CORTO, TETTO = 20.60e-6, 0.000166, 0.0675, 0.03, 1.9
INI, FIN = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-11-30")
MATTINA, NOTTE = 1, 0          # NOTTE: quota tenuta dalla chiusura di t-1 all'apertura di t; MATTINA: dall'apertura alla chiusura di t


def grezzo(nome):
    d = pd.read_csv(DATI / nome, index_col=0, parse_dates=True).sort_index()
    d.columns = [c.replace(" ", "").lower() for c in d.columns]
    return d


def dati():
    px = {s: grezzo(f) for s, f in FILE.items()}
    cal = px["SPY"].index
    ap, ch, gr = {}, {}, {}
    for s, d in px.items():
        d = d.reindex(cal)
        k = d["adjclose"] / d["close"]
        ap[s], ch[s], gr[s] = d["open"] * k, d["adjclose"], d["close"]
    tasso = lambda f: pd.to_numeric(pd.read_csv(DATI / f, index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()
    dtb3 = tasso("p6c_fred_DTB3.csv")
    c = dtb3.reindex(dtb3.index.union(cal)).ffill().shift(1).reindex(cal) / 100 / 252     # tasso della riga prima (come contanti.py)
    return {"cal": cal, "px": px, "ap": pd.DataFrame(ap), "ch": pd.DataFrame(ch), "gr": pd.DataFrame(gr), "c": c.fillna(0.0), "dtb3": dtb3,
            "vix": grezzo("chiuso_g1_yahoo_VIX.csv")["close"], "vix9d": grezzo("chiuso_gb_alias/p50_cboe_VIX9D.csv")["close"],
            "epu": grezzo("chiuso_gb_alias/p56_fred_USEPUINDXD.csv")["epu"],
            "dix": pd.read_csv(RIC / "prova_116/dati/DIX_raw.csv", index_col=0, parse_dates=True)}


# ---------------------------------------------------------------- posizioni, regola per regola
def dt_56(epu, cal, ritardo=1, epu_di=None):
    """{giorno d'ordine: DZ4}. ritardo = giorni di calendario fra l'ultimo dato e l'ordine (1 = regola della prova). epu_di(d) = serie com'era al giorno d."""
    out = {}
    base = np.log(epu.asfreq("D").rolling(5).mean())
    for f in pd.date_range("2016-01-08", cal[-1], freq="W-FRI"):
        g = cal[cal <= f][-1]
        le = base if epu_di is None else np.log(epu_di(g).asfreq("D").rolling(5).mean())
        def z(c):
            v = np.array([le.get(c - pd.Timedelta(days=7 * k), np.nan) for k in range(156)])
            return (v[0] - v.mean()) / v.std(ddof=1)
        d = g - pd.Timedelta(days=ritardo)
        out[g] = z(d) - z(d - pd.Timedelta(days=28))
    return pd.Series(out)


def posizioni(D, dz4=None):
    cal, ch, ap = D["cal"], D["ch"], D["ap"]
    n = len(cal)
    P = {k: {s: np.zeros((2, n)) for s in ST} for k in NOMI}
    r = ch["SPY"].pct_change().to_numpy()
    info = {}

    def chius(k, s, w):                      # posizione che cambia solo alla chiusura: la stessa di notte e di giorno
        P[k][s][:] = np.nan_to_num(w)

    def apert(k, s, w):                      # posizione che cambia solo all'apertura: di notte vale quella del giorno prima
        w = np.nan_to_num(w)
        P[k][s][MATTINA] = w
        P[k][s][NOTTE, 1:] = w[:-1]

    # 20
    c16 = np.flatnonzero(cal >= pd.Timestamp("2016-01-04"))
    feriali = pd.bdate_range("2016-01-04", cal[-1])
    chiusi = [d for d in feriali if d not in cal]
    w, libero, fin20 = np.zeros(n), -1, []
    for v in sorted({int(np.flatnonzero(cal < h)[-1]) for h in chiusi}):
        e, u = v - 5, v + 5
        if e < c16[0] or u >= n or e < libero:
            continue
        w[e + 1:u + 1] = 1
        libero = u
        fin20.append((cal[e], cal[v], cal[u]))
    info["20"] = fin20
    chius("20", "SPY", w)
    # 35
    q = D["px"]["QQQ"].reindex(cal)
    ibs = ((q["close"] - q["low"]) / (q["high"] - q["low"])).to_numpy()
    ultimo, ev35 = -1, []
    for t in np.flatnonzero(ibs < 0.1):
        if t <= ultimo - 1 or t + 1 >= n:    # comprato fino alla chiusura di `ultimo`: un segnale di quel giorno compra all'apertura dopo
            continue
        u = min(t + 2, n - 1)
        P["35"]["QQQ"][MATTINA, t + 1:u + 1] = 1
        P["35"]["QQQ"][NOTTE, t + 2:u + 1] = 1
        ultimo = u
        ev35.append((cal[t], cal[t + 1], cal[u]))
    info["35"] = ev35
    # 50
    v9, vx = D["vix9d"].reindex(cal), D["vix"].reindex(cal)
    info["vuoti_vix"] = [d.date().isoformat() for d in cal[(v9.isna() | vx.isna()) & (cal >= "2024-12-01")]]
    s = np.where(v9.ffill(limit=5) > vx.ffill(limit=5), 0.0, 1.0)
    chius("50", "SPY", np.r_[0, 0, s[:-2]])
    # 56
    dz = dt_56(D["epu"], cal) if dz4 is None else dz4
    info["56"] = dz
    ww = pd.Series(np.where(dz > 1, 0.0, 1.0), index=dz.index).reindex(cal).ffill().shift(1)
    chius("56", "SPY", ww.to_numpy())
    # 60
    vol = pd.Series(r).rolling(21).std().to_numpy() * math.sqrt(252)
    sett = cal.isocalendar()
    ult = np.r_[(sett["week"].to_numpy()[1:] != sett["week"].to_numpy()[:-1]) | (sett["year"].to_numpy()[1:] != sett["year"].to_numpy()[:-1]), True]
    w, att = np.full(n, np.nan), None
    for t in np.flatnonzero(ult & (cal >= pd.Timestamp("2016-01-04"))):
        nuova = min(max(0.15 / vol[t], 0.25), 1.5)
        if att is None or abs(nuova - att) >= 0.10 - 1e-12:
            att = nuova
        if t + 1 < n:
            w[t + 1] = att
    apert("60", "SPY", pd.Series(w).ffill().to_numpy())
    # 61
    fm = np.flatnonzero(np.r_[cal.month[1:] != cal.month[:-1], True])
    cl = ["TLT", "GLD", "DBC", "UUP"]
    A = ch[cl].copy()
    da07 = cal >= pd.Timestamp("2007-01-03")
    A = A[da07]
    sg = A.pct_change(fill_method=None).rolling(63).std() * math.sqrt(252)
    mom = A / A.shift(252) - 1
    cur, W = np.zeros(4), np.full((n, 4), np.nan)
    limita = lambda p: p * min(1.0, 1.5 / max(np.abs(p).sum(), 1e-12))
    for t in fm:
        sr, mr = sg.reindex([cal[t]]).to_numpy()[0], mom.reindex([cal[t]]).to_numpy()[0]
        if not (np.isfinite(sr).all() and np.isfinite(mr).all()):
            continue
        ob = limita(np.where(mr > 0, 1.0, -1.0) * np.minimum(0.04 / sr, 0.5))
        cambia = (np.sign(ob) != np.sign(cur)) | (np.abs(ob - cur) >= 0.10 - 1e-12)
        cur = limita(np.where(cambia, ob, cur))
        if t + 1 < n:
            W[t + 1] = cur
    W = pd.DataFrame(W).ffill().fillna(0.0).to_numpy()
    for j, s_ in enumerate(cl):
        apert("61", s_, W[:, j])
    P["61"]["SPY"][:] = 1.0
    # 88 e 153
    w, fin88 = np.zeros(n), []
    for t in fm:
        if t - 3 >= 0:
            w[t - 2:t + 1] = 1
            fin88.append((cal[t - 3], cal[t]))
    info["88"] = fin88
    chius("88", "IEF", w)
    chius("153", "IEF", w)
    P["153"]["SPY"][:] = 1.0
    # 96
    v21 = pd.Series(r).rolling(21).std().to_numpy()
    att, w = 0.0, np.full(n, np.nan)
    for t in fm:
        if cal[t] < pd.Timestamp("2015-12-01"):
            continue
        so = np.percentile(v21[t - 1000:t], 80)
        a, b = float(v21[t - 1] <= so), float(v21[t] <= so)
        if a == b:
            att = b
        if t + 1 < n:
            w[t + 1] = att
    apert("96", "SPY", pd.Series(w).ffill().to_numpy())
    # 116
    x = D["dix"]
    dx, gx = x["dix"].to_numpy(), x["gex"].to_numpy()
    quota = np.full(len(x), np.nan)
    for t in range(504, len(x)):
        bassa = gx[t] < np.percentile(gx[t - 504:t], 20)
        alta = dx[t] > np.percentile(dx[t - 504:t], 50)
        quota[t] = 0.5 if bassa else (1.25 if alta else 1.0)
    vale = pd.Series(np.r_[np.nan, np.nan, quota[:-2]], index=x.index)          # la riga t decide l'apertura della riga t+2
    apert("116", "SPY", vale.reindex(vale.index.union(cal)).ffill().reindex(cal).to_numpy())
    info["dix_date"] = x.index
    # VIX (34)
    rv = pd.Series(r).rolling(10).std().to_numpy() * math.sqrt(252) * 100
    premio = np.where(np.isfinite(rv) & vx.notna().to_numpy(), (vx.to_numpy() ** 2 - rv ** 2 > 0).astype(float), np.nan)
    chius("VIX", "SPY", np.r_[np.nan, np.nan, premio[:-2]])
    return P, info


# ---------------------------------------------------------------- conto in dollari
def unisci(P, q):
    n = P["20"]["SPY"].shape[1]
    W = np.zeros((2, n, len(ST)))
    for k, a in q.items():
        for j, s in enumerate(ST):
            W[:, :, j] += a * P[k][s]
    return W


def rend(D):
    ap, ch = D["ap"][ST].to_numpy(), D["ch"][ST].to_numpy()
    rn = np.vstack([np.zeros(len(ST)), ap[1:] / ch[:-1] - 1])
    ri = ch / ap - 1
    return np.nan_to_num(rn), np.nan_to_num(ri)


def moltiplicatore(D, W):
    rn, ri = rend(D)
    cal = D["cal"]
    libro = (1 + (W[NOTTE] * rn).sum(1)) * (1 + (W[MATTINA] * ri).sum(1)) - 1
    spy = (1 + rn[:, 0]) * (1 + ri[:, 0]) - 1
    m = np.ones(len(cal))
    for d in np.flatnonzero(np.r_[cal.month[1:] != cal.month[:-1], False]):
        if cal[d] >= pd.Timestamp("2016-04-01") and d + 2 < len(cal):
            m[d + 2:] = np.std(spy[d - 63:d], ddof=1) / np.std(libro[d - 63:d], ddof=1)
    return m


def conto(D, W, m=None, tetto=TETTO, ini=INI, fin=FIN, capitale=10_000.0, intere_lunghe=False, minimo=0.0, spese=1.0, debito=DEBITO, prestito=CORTO,
          contanti=1.0, regolamento=False, giornale=None, interi_corti=True, dividendi_persi=None, prezzo_ordine=None):
    """Conto in dollari e quote (grezze). Un ordine per strumento a ogni momento. Rende (serie, dettagli)."""
    cal, gr = D["cal"], D["gr"][ST].to_numpy()
    rn, ri = rend(D)
    if m is not None:
        W = W * m[None, :, None]
    if tetto:
        g = np.abs(W).sum(2, keepdims=True)
        W = W * np.where(g > tetto, tetto / np.maximum(g, 1e-15), 1.0)
    sc = np.array([SCARTO[s] for s in ST])
    a, b = int(np.flatnonzero(cal >= ini)[0]), int(np.flatnonzero(cal <= fin)[-1])
    E, pos = capitale, np.zeros(len(ST))
    saldo_prima = 0.0
    tot = dict(spese=0.0, debito=0.0, prestito=0.0, interessi=0.0)
    S, val, lev_n, lev_g, marg25, marg30, forzate = [], [], [], [], 0, 0, 0
    corti, corti20 = 0, 0

    def ordine(w, t, quando):
        nonlocal E, pos, corti, corti20
        ob = w * E
        pr = gr[t - 1]                            # prezzo non corretto del giorno prima, come nella prova
        for j in range(len(ST)):
            if ob[j] < 0:
                z = math.floor(-ob[j] / pr[j]) if interi_corti else -ob[j] / pr[j]
                corti += 1
                corti20 += abs(-z * pr[j] / ob[j] - 1) > 0.2
                ob[j] = -z * pr[j]
            elif intere_lunghe and ob[j] > 0:
                ob[j] = math.floor(ob[j] / pr[j]) * pr[j]
        d = ob - pos
        if minimo:
            d = np.where(np.abs(d) < minimo, 0.0, d)
            ob = pos + d
        v = np.maximum(-d, 0)
        k = spese * float((np.abs(d) * sc).sum() + v.sum() * SEC + (v / pr).sum() * FINRA)
        if giornale is not None:
            for j in np.flatnonzero(np.abs(d) > 0.005):
                giornale.append((cal[t], quando, ST[j], d[j], ob[j], E))
        E -= k
        tot["spese"] += k / E
        pos = ob

    ordine(W[NOTTE, a], a, "ingresso")
    prima = capitale
    for t in range(a, b + 1):
        gg = (cal[t] - cal[t - 1]).days
        E0 = E
        lunghi, cor = pos[pos > 0].sum(), -pos[pos < 0].sum()
        gua = pos * rn[t]
        if dividendi_persi is not None:
            gua = gua - np.maximum(pos, 0) * dividendi_persi[t]
        saldo = max(lunghi - E0, 0)
        if regolamento:                            # interessi dal regolamento (il giorno dopo): si paga sul debito della sera prima
            deb = saldo_prima * debito / 360 * gg
        else:
            deb = saldo * debito / 360 * gg
        saldo_prima = saldo
        pre = cor * prestito / 360 * gg
        inte = contanti * max(E0 - lunghi, 0) * D["c"].iloc[t]
        E += gua.sum() + inte - deb - pre
        pos = pos + gua
        tot["debito"] += deb / E0; tot["prestito"] += pre / E0; tot["interessi"] += inte / E0
        lev_n.append(np.abs(pos).sum() / E)
        marg25 += E < 0.25 * pos[pos > 0].sum() + 0.30 * -pos[pos < 0].sum()
        marg30 += E < 0.30 * np.abs(pos).sum()
        ordine(W[MATTINA, t].copy(), t, "apertura")
        lev_g.append(np.abs(pos).sum() / E)
        gua = pos * ri[t]
        E += gua.sum(); pos = pos + gua
        marg30 += E < 0.30 * np.abs(pos).sum()
        if t < b:                                  # come la prova: all'ultima chiusura (30/11/2026) nessun ordine
            ordine(W[NOTTE, t + 1].copy(), t, "chiusura")
        S.append(E / prima - 1); val.append(E); prima = E
    x = pd.Series(S, index=cal[a:b + 1])
    anni = len(x) / 252
    det = {k: v / anni for k, v in tot.items()} | {"notte_media": float(np.mean(lev_n)), "notte_max": float(np.max(lev_n)), "giorno_max": float(np.max(lev_g)),
          "margine25": marg25, "margine30": marg30, "corti": corti, "corti20": corti20, "finale": E}
    return x, det


# ---------------------------------------------------------------- misure
def mis(x, c):
    v = np.r_[1.0, np.cumprod(1 + x.to_numpy())]
    e = x - c.reindex(x.index)
    dd = v / np.maximum.accumulate(v) - 1
    return {"annuo": v[-1] ** (252 / len(x)) - 1, "totale": v[-1] - 1, "discesa": dd.min(), "fondo": x.index[dd.argmin() - 1].date().isoformat() if dd.min() < 0 else "-",
            "sharpe": e.mean() / e.std(ddof=1) * math.sqrt(252), **{str(y): (1 + g).prod() - 1 for y, g in x.groupby(x.index.year)}}


def riga(nome, x, c):
    k = mis(x, c)
    print(f"{nome:<34} annuo {k['annuo']*100:6.2f}%  totale {k['totale']*100:6.2f}%  discesa {k['discesa']*100:7.2f}% ({k['fondo']})  Sharpe {k['sharpe']:.3f}  "
          + "  ".join(f"{y} {k[y]*100:.2f}%" for y in ("2025", "2026") if y in k))
    return k


Q_A = {k: (1 / 3 if k in ("20", "35", "88") else 1 / 8) for k in NOMI}
Q_U = {k: 1 / 11 for k in NOMI}


def spy_tenuto(D, ini=INI, fin=FIN):
    x = D["ch"]["SPY"].pct_change()
    return x[(x.index >= ini) & (x.index <= fin)]


if __name__ == "__main__":
    D = dati()
    P, info = posizioni(D)
    ris = {}
    for nome, q in (("A", Q_A), ("U", Q_U)):
        W = unisci(P, q)
        m = moltiplicatore(D, W)
        x, det = conto(D, W, m)
        ris[nome] = x
        riga(nome, x, D["c"])
        print("   ", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in det.items()}, "m medio", round(m[(D['cal'] >= INI) & (D['cal'] <= FIN)].mean(), 4))
    ris["SPY"] = spy_tenuto(D)
    riga("SPY", ris["SPY"], D["c"])
    x, _ = conto(D, unisci(P, {"VIX": 1.0}), None, tetto=None)
    ris["VIX_sola"] = x
    riga("VIX sola", x, D["c"])
    s = pd.read_csv("/home/user/agentic_trading_system/stock/insieme/risultati_224/apertura/serie.csv.gz", index_col=0, parse_dates=True)
    for k, x in ris.items():
        d = (x - s[k]).abs()
        print(f"contro la serie salvata, {k}: giorni {len(d)} (vuoti {int(d.isna().sum())}), scarto massimo {d.max():.2e} il {d.idxmax().date()}, giorni sopra 1e-6: {int((d > 1e-6).sum())}")
    a, u, y = (mis(ris[k], D["c"]) for k in ("A", "U", "SPY"))
    print("condizione 1 (piu' dello SPY, discesa non peggiore):", a["annuo"] > y["annuo"] and a["discesa"] >= y["discesa"])
    print("condizione 2 (piu' di U):", a["annuo"] > u["annuo"])
    print("condizione 3 (Sharpe almeno 0,5516):", a["sharpe"] >= 1.1032593951371985 / 2)
