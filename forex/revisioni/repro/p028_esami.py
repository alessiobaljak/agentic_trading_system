"""Revisione 028/029: spese, serie, esame della 028 e tre condizioni della 029 rifatti con un programma mio (formule scritte da zero; dei file comuni usa solo la tabella delle differenze)."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
import json, math
import numpy as np, pandas as pd
from scipy.stats import norm, skew, kurtosis
from forex.ricerca import spese
from forex.revisioni.repro.p028_conti import R, T, COPPIE, mio, feriale_prima, grezzi, esegui, TS, scambio, utc
NY = "America/New_York"
def cal(a, b): g = pd.bdate_range(f"{a}-01-01", f"{b}-12-31"); return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]
tab = pd.read_csv(R / "differenze.csv")
def tabella(c, a, m, dow, h):
    """La differenza riletta dalla tabella: il campione del mese, mai sotto la mediana degli anni."""
    k = tab[(tab.coppia == c) & (tab.giorno == dow) & (tab.ora == h)]; camp = {2016: 2, 2017: 5, 2018: 8, 2019: 11, 2020: 3 if m in (3, 4) else 8, 2021: 6, 2022: 9, 2023: 4, 2024: 10}[a]
    v = k[(k.anno == a) & (k.mese == camp)].media; med = k.media.median(); return max(v.iloc[0] if len(v) else med, med) + 1e-4
MED = {}
def media16(c):
    if c not in MED: MED[c] = float(spese.differenza(c, (cal(2016, 2024) + pd.Timedelta(hours=16)).tz_localize(NY)).mean())
    return MED[c]
def netti(x, modo, volte=1.0):
    """modo '028': differenza dell'ora in cui si compra; '029': media delle 16. Aggiunge netto; prezzi = effetto dei soli prezzi dopo le spese."""
    out = []
    for r in x.itertuples():
        t = r.t1 if r.lato == 1 else r.t2
        if modo == "028": d = float(spese.differenza(r.coppia, [t])[0])
        elif modo == "028v":
            g = [pd.Timestamp(a, m, 1) + pd.Timedelta(days=(t.tz_localize("UTC").tz_convert(NY).dayofweek - pd.Timestamp(a, m, 1).dayofweek) % 7) for a in range(2016, 2025) for m in range(1, 13)]
            n = t.tz_localize("UTC").tz_convert(NY); k = (r.coppia, n.dayofweek, n.hour, n.minute >= 55)
            if k not in MED: MED[k] = float(spese.differenza(r.coppia, (pd.DatetimeIndex(g) + pd.Timedelta(hours=n.hour, minutes=n.minute)).tz_localize(NY)).mean())
            d = MED[k]
        else:
            d = media16(r.coppia); n = t.tz_localize("UTC").tz_convert(NY)
            if n.hour == 16 and n.minute >= 55: d += 5.4e-4 if r.coppia[3:] in ("SEK", "NOK") else 1e-4
        d *= volte; s = 2e-5 * volte
        if r.lato == 1: v = r.rap * (1 - s) / ((1 + d) * (1 + s)) - 1
        else: v = -(r.rap * (1 + d) * (1 + s) / (1 - s) - 1) * r.conv
        out.append(v + r.notte)
    return np.array(out)
def t_nw(v, L=20):
    v = np.asarray(v, float); n = len(v); u = v - v.mean(); g0 = u @ u / n; lv = g0 + 2 * sum((1 - k / (L + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, L + 1))
    return v.mean() / math.sqrt(lv / n), g0 / lv
def esame(s, sh_tutti):
    v = s.to_numpy(); n = len(v); sh = v.mean() / v.std(ddof=1) * math.sqrt(260); _, q = t_nw(v); ne = min(n, max(3, round(n * q))); t = sh * math.sqrt(ne / 260)
    k = [z for z in sh_tutti if abs(z) * math.sqrt(n / 260) <= 3]; sd = np.std(k, ddof=1); N = len(sh_tutti); e = .5772156649
    r0 = 0 if N < 2 else sd * ((1 - e) * norm.ppf(1 - 1 / N) + e * norm.ppf(1 - 1 / (N * math.e))); r = sh / math.sqrt(260); r0 /= math.sqrt(260)
    p = norm.cdf((r - r0) * math.sqrt(ne - 1) / math.sqrt(1 - skew(v) * r + (kurtosis(v) + 2) / 4 * r * r)); c = (1 + s).cumprod()
    a = (1 + s).groupby(s.index.year).prod() - 1; return dict(annuo=c.iloc[-1] ** (260 / n) - 1, t=t, p=p, sharpe=sh, discesa=(c / c.cummax().clip(lower=1) - 1).min(), perdita=[int(y) for y in a.index if a[y] <= 0], anni=a)
def serie_evento(ev, g):
    """Tutto il guadagno di un evento sul giorno dell'uscita (senza dividere a metà alle 17): differenza piccola dalla loro serie."""
    s = pd.Series(0.0, index=g)
    for d, v in ev.items(): s[d] += v
    return s
if __name__ == "__main__":
    x = pd.read_parquet(T / "mie_operazioni.parquet")
    chk = []
    for c in COPPIE:
        for a in range(2016, 2025):
            for m in (3, 9):
                for d in (1, 2):
                    g = pd.Timestamp(a, m, 7); g += pd.Timedelta(days=(d - g.dayofweek) % 7, hours=16, minutes=1); chk.append(tabella(c, a, m, d, 16) - float(spese.differenza(c, [g.tz_localize(NY)])[0]))
    print("tabella riletta contro spese.differenza, scarto massimo", max(map(abs, chk)))
    for nome, f, da, al, modo, volte in (("028 2016-24", "prova_028/operazioni_A.csv.gz", 2016, 2024, "028", 1), ("028 2013-15", "prova_028/operazioni_A_2013_2015.csv.gz", 2013, 2015, "028v", 1), ("029 2000-12", "prova_029/operazioni_A.csv.gz", 2000, 2012, "029", 2)):
        m = x[x.data.dt.year.between(da, al)].copy(); m["netto"] = netti(m, modo, volte); s = pd.read_csv(R / f, parse_dates=["entrata", "uscita"])
        k = m.merge(s, left_on=["coppia", "t1"], right_on=["coppia", "entrata"], suffixes=("", "_l")); dd = (k.netto - k.netto_l).abs()
        print(f"{nome}: netto, scarto massimo fra le operazioni {dd.max():.2e}; oltre 1e-6: {(dd > 1e-6).sum()}; somma loro {(s.netto * s.peso).sum():.4f} mia {m.netto.sum() / 3:.4f}")
        for r in k[dd > 1e-6].head(8).itertuples(): print("    ", r.coppia, r.t1, r.t2, f"{r.netto:.6f} {r.netto_l:.6f}")
        m.to_parquet(T / f"netti_{da}.parquet")
    # esame 028 dalle loro serie, con le mie formule; e dalle mie operazioni
    S = {v: pd.read_csv(R / f"prova_028/serie_{v}.csv", index_col=0, parse_dates=True).iloc[:, 0] for v in "ABC"}
    sh = [z.mean() / z.std(ddof=1) * math.sqrt(260) for z in S.values()]
    for v in "ABC": e = esame(S[v], sh); print("esame dalle loro serie", v, {k: (round(float(z), 4) if not isinstance(z, list) else z) for k, z in e.items() if k != "anni"})
    m = pd.read_parquet(T / "netti_2016.parquet"); ev = m.groupby("data").netto.sum() / 3; s = serie_evento(ev, cal(2016, 2024)); e = esame(s, [s.mean() / s.std(ddof=1) * math.sqrt(260), sh[1], sh[2]])
    print("esame dalle mie operazioni, A:", {k: (round(float(z), 4) if not isinstance(z, list) else z) for k, z in e.items() if k != "anni"}); print((e["anni"] * 100).round(2).to_dict())
    print("t semplice sui 71 eventi", round(ev.mean() / ev.std(ddof=1) * math.sqrt(len(ev)), 2))
    # 029
    m = pd.read_parquet(T / "netti_2000.parquet"); ev = (m.groupby("data").netto.sum() / 3).reindex(mio[mio.year <= 2012], fill_value=0.0); s = serie_evento(ev, cal(2000, 2012)); a = (1 + s).groupby(s.index.year).prod() - 1
    print("029 condizione 1: somma", round(s.sum() * 100, 2), "conto", round((1 + s).prod(), 4)); print("029 condizione 3:", [int(y) for y in a.index if a[y] <= 0], (a * 100).round(2).to_dict())
    print("t semplice sui 104 eventi", round(ev.mean() / ev.std(ddof=1) * math.sqrt(len(ev)), 2), "t robusto", round(t_nw(s)[0], 2))
