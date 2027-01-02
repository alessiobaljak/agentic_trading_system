"""Punto 5 delle regole: guadagno atteso, rischio, legami e posizioni. Usa solo dati fino al giorno di decisione."""
import numpy as np, pandas as pd
from numba import njit
from forex.ricerca import spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI

C = "/home/user/agentic_trading_system/forex/ricerca/dati/p088/cache/"
BASE = "EUR GBP JPY CHF AUD NZD CAD SEK NOK SGD PLN MXN ZAR".split()
EXTRA = "CZK HUF TRY".split()
SOLE = "DKK HKD".split()
FRED = {"JPY": ("DEXJPUS", -1), "CHF": ("DEXSZUS", -1), "GBP": ("DEXUSUK", 1), "CAD": ("DEXCAUS", -1), "AUD": ("DEXUSAL", 1), "NZD": ("DEXUSNZ", 1),
        "SEK": ("DEXSDUS", -1), "NOK": ("DEXNOUS", -1), "SGD": ("DEXSIUS", -1), "ZAR": ("DEXSFUS", -1), "MXN": ("DEXMXUS", -1)}
DAL = {"ZAR": "1995-04-01", "MXN": "1996-01-01"}
PAESE = dict(EUR="XM", GBP="GB", JPY="JP", CHF="CH", AUD="AU", NZD="NZ", CAD="CA", SEK="SE", NOK="NO", SGD="SG", PLN="PL", MXN="MX", ZAR="ZA",
             CZK="CZ", HUF="HU", TRY="TR", DKK="DK", HKD="HK")

def carica(fino=None):
    """fino = giorno di decisione: tutto quello che viene dopo si toglie (controllo 1); i prezzi al consumo si fermano al mese t-2."""
    b = pd.read_parquet(C + "bce.parquet"); f = pd.read_parquet(C + "fred.parquet"); p = pd.read_parquet(C + "prezzi.parquet"); p.index = pd.PeriodIndex(p.index, freq="M")
    t = spese.tassi()
    if fino is not None: b, t, p = b.loc[:fino], t.loc[:fino], p[p.index <= pd.Period(fino, "M") - 2]
    giorni = pd.DataFrame({v: (b["USD"] if v == "EUR" else b["USD"] / b[v]) for v in BASE + EXTRA + SOLE})
    return giorni, f, p, t

def mensile(giorni, f, p):
    """Per ogni valuta e mese: z (non ancora centrata), tendenza, variazione del mese dopo. Le variazioni stanno dentro una sola fonte."""
    idx = pd.period_range("1971-01", giorni.index[-1].to_period("M"), freq="M"); z, mom, y = {}, {}, {}
    pm = p.reindex(idx)
    trim = pm.copy()                                           # Australia e Nuova Zelanda: ultimo trimestre finito almeno due mesi prima
    for a in ("AU", "NZ"):
        q = pm[a].where(pm.index.month.isin([3, 6, 9, 12])).ffill(limit=2); trim[a] = q
    for a in trim: trim[a] = trim[a].shift(2)
    for v in BASE + EXTRA + SOLE:
        e = giorni[v].dropna(); e = e.groupby(e.index.to_period("M")).last()
        s = pd.Series(np.nan, idx); fonte = pd.Series("", idx)
        if v in FRED:
            col, verso = FRED[v]; h = f[col].dropna()
            if v in DAL: h = h.loc[DAL[v]:]
            h = h ** verso; h = h.groupby(h.index.to_period("M")).last(); h = h[h.index <= idx[-1]]; s[h.index] = h.values; fonte[h.index] = "F"
        s[e.index] = e.values; fonte[e.index] = "E"
        Q = s * trim[PAESE[v]] / trim["US"]
        media = Q.rolling(13, min_periods=13).mean().shift(54)
        z[v] = media / Q
        mom[v] = (s / s.shift(12) - 1).where(fonte == fonte.shift(12))
        y[v] = (s.shift(-1) / s - 1).where(fonte == fonte.shift(-1))
    return pd.DataFrame(z), pd.DataFrame(mom), pd.DataFrame(y)

def attesi(dec, valute, giorni, z, mom, y, tassi, solo_tassi=False):
    """Guadagno atteso in un anno per valute + quelle sole, e i due pesi imparati."""
    m = pd.Period(dec, "M")
    zc = z.sub(z[valute].mean(axis=1), axis=0).loc[:m]
    mo = mom.loc[:m]
    X1, X2, Y = zc[valute].iloc[:-1].to_numpy().ravel(), mo[valute].iloc[:-1].to_numpy().ravel(), y[valute].loc[:m - 1].to_numpy().ravel()
    ok = np.isfinite(X1) & np.isfinite(X2) & np.isfinite(Y)
    peso = np.linalg.lstsq(np.c_[X1[ok], X2[ok]], Y[ok], rcond=None)[0]
    if solo_tassi: peso = np.zeros(2)
    tutte = valute + [v for v in BASE + EXTRA + SOLE if v not in valute]
    r = tassi.loc[:dec].iloc[-1]
    mu = (r[tutte] - r["USD"]).astype(float)
    if not solo_tassi:
        a, b = zc.loc[m, tutte], mo.loc[m, tutte]
        assert np.isfinite(a[valute]).all() and np.isfinite(b[valute]).all(), (dec, a, b)
        mu = mu + 12 * (peso[0] * a + peso[1] * b)
    return mu, peso

def rischio(dec, valute, giorni):
    """Movimento atteso del mese dopo (al quadrato, mensile) e matrice annua dei legami con il rischio."""
    g = giorni[valute].loc[:dec]; r = pd.DataFrame({v: g[v].dropna().pct_change() for v in valute}).reindex(g.index)
    mese = r.index.to_period("M"); rv = (r ** 2).groupby(mese).sum(min_count=1)
    x, yy = rv.shift(1), rv
    ok = x.notna() & yy.notna()
    xm, ym = x.where(ok).mean(), yy.where(ok).mean()
    dx, dy = (x.where(ok) - xm), (yy.where(ok) - ym)
    b = float(np.nansum((dx * dy).to_numpy()) / np.nansum((dx ** 2).to_numpy())); a = ym - b * xm
    media5 = rv.rolling(60, min_periods=1).mean()
    prev = np.maximum(a + b * rv.iloc[-1], 0.25 * media5.iloc[-1])                      # mese dopo la decisione
    passati = np.maximum(a + b * rv.shift(1), 0.25 * media5.shift(1))                   # mese per mese, con i coefficienti di oggi
    st = r / np.sqrt(passati.reindex(mese).to_numpy())
    st = st.dropna().iloc[-1250:]; assert len(st) == 1250
    K = 0.9 * np.corrcoef(st.to_numpy(), rowvar=False) + 0.1 * np.eye(len(valute))
    return np.sqrt(12 * prev[valute].to_numpy()), K, b

def coppie_di(valute):
    return [c for c in TUTTE if c[:3] in valute + ["USD"] and c[3:] in valute + ["USD"]]

def matrice(valute, coppie):
    A = np.zeros((len(valute), len(coppie)))
    for j, c in enumerate(coppie):
        if c[:3] != "USD": A[valute.index(c[:3]), j] += 1
        if c[3:] != "USD": A[valute.index(c[3:]), j] -= 1
    return A

def margini_costi(coppie):
    m = np.array([max(spese.MARGINE.get(c[:3], spese.MARGINE_BASE), spese.MARGINE.get(c[3:], spese.MARGINE_BASE)) for c in coppie])
    k = np.array([2 * (0.00015 if c in PRINCIPALI + INCROCI else 0.00025 if {c[:3], c[3:]} & {"SEK", "NOK"} and not {c[:3], c[3:]} & set("PLN MXN ZAR CZK HUF TRY".split()) else 0.0004) for c in coppie])
    return m, k

@njit(cache=False)
def scendi(H, g_lin, m, k, x0, z, soglia, giri):
    """Massimo di g_lin*z - m|z| - k|z-x0| - 1/2 z'Hz, una coppia alla volta."""
    n = len(z); g = H @ z; cand = np.empty(6)
    for it in range(giri):
        mosso = 0.0
        for j in range(n):
            a = H[j, j]; rj = g_lin[j] - (g[j] - a * z[j])
            cand[0] = 0.0; cand[1] = x0[j]; cand[2] = (rj - m[j] - k[j]) / a; cand[3] = (rj - m[j] + k[j]) / a; cand[4] = (rj + m[j] - k[j]) / a; cand[5] = (rj + m[j] + k[j]) / a
            best = 0.0; bv = np.inf
            for y in cand:
                v = 0.5 * a * y * y - rj * y + m[j] * abs(y) + k[j] * abs(y - x0[j])
                if v < bv - 1e-15: best, bv = y, v
            d = best - z[j]
            if d != 0.0:
                for i in range(n): g[i] += H[i, j] * d
                z[j] = best
                if abs(d) > mosso: mosso = abs(d)
        if mosso <= soglia: return it + 1
    return -1

def valore(x, mu_c, m, k, x0, Q):
    return mu_c @ x - m @ np.abs(x) - k @ np.abs(x - x0) - 1.5 * x @ Q @ x

def posizioni(mu, s, K, A, m, k, x0, tetti, registra=None):
    """Risolve, applica i tre limiti nell'ordine delle regole. Ritorna x e le note."""
    mu_c = A.T @ mu; Sigma = np.outer(s, s) * K; Q = A.T @ Sigma @ A; su = s.copy(); z = x0.copy(); rialzi = 0
    while True:
        Qa = A.T @ (np.outer(su, su) * K) @ A
        n = scendi(3 * Qa, mu_c, m, k, x0, z, 1e-5, 200000); assert n > 0
        if rialzi == 0 and registra is not None: registra.update(mu_c=mu_c, Q=Qa.copy(), x=z.copy(), x0=x0.copy(), m=m, k=k, giri=n)
        fuori = np.abs(A @ z) > tetti + 1e-6
        if not fuori.any(): break
        su = np.where(fuori, su * 1.2, su); rialzi += 1; assert rialzi < 200
    x = z.copy(); vol = float(np.sqrt(x @ Q @ x)); f1 = min(1.0, 0.18 / vol) if vol > 0 else 1.0; x *= f1
    lordo = np.abs(x).sum(); f2 = min(1.0, 5 / lordo) if lordo > 0 else 1.0; x *= f2
    return x, dict(rialzi=rialzi, taglio_rischio=f1 < 1, taglio_leva=f2 < 1, rischio=float(np.sqrt(x @ Q @ x)), lordo=float(np.abs(x).sum()), dollaro=float(-(A @ x).sum()), valuta_max=float(np.abs(A @ x).max()))

def tetti_di(valute):
    return np.array([0.25 if v == "TRY" else 0.75 if v in "PLN MXN ZAR CZK HUF".split() else 1.5 for v in valute])

def decisioni():
    g = pd.read_parquet(C + "bce.parquet").index
    u = pd.Series(g, index=g).groupby(g.to_period("M")).last()
    return list(u.loc["2015-12":"2024-11"])
