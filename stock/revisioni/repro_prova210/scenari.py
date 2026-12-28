"""Revisione della prova 210: scenari con il motore del revisore (versioni, solo contratto, escluse dentro, paesi, decisione con i prezzi del giorno prima, date a caso)."""
import glob, numpy as np, pandas as pd, rifai as R, escluse_conto as E
T = pd.Timestamp; N = list(R.OFF); L = {n: R.prepara(n) for n in N}
def va(nome, L, stampa=True, **kw):
    out = []; ex = []
    for per in (1, 2):
        v, s, rr, r, _ = R.conto([p for p in L if (p["mod"].year < 2016) == (per == 1)], per, **kw); out += [100 * v[0], 100 * v[1]]; ex += [x["oltre"] for x in rr]
    ex = np.array(ex)
    if stampa: print(f"{nome:44s} {out[0]:6.2f} / {out[1]:6.1f} | {out[2]:6.2f} / {out[3]:6.1f} | n {len(ex)} media {100*ex.mean():6.2f}% t {ex.mean()/(ex.std(ddof=1)/len(ex)**.5):5.2f} sopra {(ex>0).sum()}")
    return out
senza = lambda *v: [p for n, p in L.items() if n not in v]
def solo_contratto():
    c = pd.read_csv(R.QUI / "da_dove.csv", index_col=0).L_contr; out = []
    for n, p in L.items():
        if not p["presa"]: continue
        s = R.SPYT / R.SPYT[p["e"]]; out.append(dict(p, m=p["pm"] * s, v=p["pm"] * s * np.exp(c[n]), fin=1.))      # la madre va come lo SPY e alla scadenza si incassa solo lo sconto del contratto
    return out
def con_escluse():
    out = list(L.values())
    for n, m, r, mod, s0, s1, sc, cap, fin, kb in E.O:
        e = R.CAL[R.CAL < T(s0)][-8]; pm = m[e]; rap = min(cap, pm / (1 - sc) / r[e]); prem = rap * r[e] * kb / pm - 1
        out.append(dict(n=n, m=m, v=r * kb, dv=pd.Series(dtype=float, index=pd.DatetimeIndex([])), mod=T(mod), s=T(s1), e=e, x=R.CAL[R.CAL > T(s1)][4], pm=pm, prem=prem, presa=prem >= .03, fin=fin))
    return out
if __name__ == "__main__":
    print("SPY 7.29/-55.2 | 14.41/-33.7"); va("V0", senza()); va("V1", senza(), quota=.5); va("V2", [R.prepara(n, primo=True) for n in N]); va("V3", [R.prepara(n, k=4) for n in N])
    va("senza i 100 $", senza(), spesa=0.); va("conto 30.000 $", senza(), iniz=30000.); va("conto 100.000 $", senza(), iniz=1e5); va("senza McKesson", senza("MCK20")); va("senza le 2 migliori di ogni periodo", senza("MCD06", "GE15", "ECL20", "LMT16")); va("senza Ecolab e Lockheed", senza("ECL20", "LMT16"))
    va("solo lo sconto del contratto, meno le spese", solo_contratto()); va("con 5 delle 9 escluse", con_escluse()); va("senza le offerte con limiti scritti per l'Europa", senza("MCD06", "HAL07", "GE15", "LLY19", "MCK20"))
    va("vendita alla 7a seduta, senza Ecolab e Lockheed", [R.prepara(n, attesa=7) for n in N if n not in ("ECL20", "LMT16")])
    # decisione con le chiusure del giorno prima
    for n, p in L.items():
        g = R.CAL[R.CAL < p["e"]][-1]; pr = min(R.ultimo(p["tt"], g), p["m"][g] / (1 - p["sco"]) / p["v"][:g].iloc[-1]) * p["v"][:g].iloc[-1] / p["m"][g] - 1
        if (pr >= .03) != p["presa"]: print("decisione diversa con i prezzi del giorno prima:", n, round(pr, 4), round(p["prem"], 4))
    # date a caso (condizione 6), con un sorteggio del revisore
    D = "/home/user/agentic_trading_system/stock/ricerca/dati/p210/"; tot = {}
    for n, p in L.items():
        m = R.OFF[n][0]
        if p["mod"].year < 2016: tot[n] = R._y(m)["Adj Close"]
        else: f = [x for x in glob.glob(D + f"a_{m}_{p['mod'].year}*_all.csv")]; tot[n] = pd.read_csv(f[0], index_col=0, parse_dates=True).c
    rng = np.random.default_rng(28); fin = [(R.OFF[n][0], p["mod"], p["x"]) for n, p in L.items()]; A = []
    cand = {}
    for n, p in L.items():
        if not p["presa"]: continue
        k = R.CAL.get_loc(p["x"]) - R.CAL.get_loc(p["e"]); da = R.CAL[(R.CAL.year == p["e"].year) & (R.CAL >= T("2006-07-03"))]; c = []
        for d in da:
            i = R.CAL.get_loc(d)
            if i + k >= len(R.CAL): continue
            u = R.CAL[i + k]
            if u.year > 2015 and d.year <= 2015 or u > T("2024-12-31") or d not in tot[n].index or u not in tot[n].index or any(m == R.OFF[n][0] and d <= b and u >= a for m, a, b in fin): continue
            c.append((d, u))
        cand[n] = c
    for _ in range(200):
        Z = []
        for n, c in cand.items(): d, u = c[rng.integers(len(c))]; z = tot[n]; Z.append(dict(L[n], m=L[n]["pm"] * z / z[d], e=d, x=u, s=u, pm=L[n]["pm"], dv=pd.Series(dtype=float, index=pd.DatetimeIndex([])), mod=T("2006-01-01") if L[n]["mod"].year < 2016 else T("2016-01-01")))
        A.append(va("", Z, False, spesa=0.))
    A = np.array(A); print("date a caso, 95esimo centile:", np.quantile(A[:, 0], .95).round(2), np.quantile(A[:, 2], .95).round(2), "massimo", A[:, 0].max().round(2), A[:, 2].max().round(2))
