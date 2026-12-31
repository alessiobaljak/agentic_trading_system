"""Domande 1, 2 e 4: parita' 2016-2024 con il conto del revisore, sguardo in avanti (dati tagliati), sensibilita', scelta delle tre a turno, concentrazione, caso. Tutto informazione: nessuna quota si ritocca.
    python3 -W ignore robustezza.py"""
import itertools
import sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura")
import numpy as np
import pandas as pd
import conto_mio as M

D = M.dati(); P, info = M.posizioni(D); cal = D["cal"]; c = D["c"]
spy = M.spy_tenuto(D)
SX = M.mis(spy, c)


def fai(q, PP=P, m="si", **kw):
    W = M.unisci(PP, q)
    return M.conto(D, W, M.moltiplicatore(D, W) if m == "si" else None, **kw)[0]


A, U = fai(M.Q_A), fai(M.Q_U)

print("== 1. 2016-2024 con il mio conto (dati del periodo chiuso fino al 2026, quindi con la finestra di Natale 2024)")
dev = pd.read_csv("/home/user/agentic_trading_system/stock/insieme/risultati_224/serie.csv.gz", index_col=0, parse_dates=True)
for k, q in (("A", M.Q_A), ("U", M.Q_U)):
    x = fai(q, ini=pd.Timestamp("2016-05-02"), fin=pd.Timestamp("2024-12-31"))
    d = (x - dev[k]).abs()
    M.riga(f"{k} 2016-2024", x, c)
    dd = d[d > 1e-5]
    print(f"   contro la serie salvata: giorni diversi oltre 1e-5: {len(dd)} ({', '.join(str(z.date()) for z in dd.index)}), scarto massimo {d.max():.1e}; prima del 17/12/2024 {d[:'2024-12-16'].max():.1e}")
P0 = {k: {s: v.copy() for s, v in P[k].items()} for k in P}
z = (cal >= "2024-12-18") & (cal <= "2025-01-02")
P0["20"]["SPY"][:, z] = 0
for k, q in (("A", M.Q_A),):
    W = M.unisci(P0, q); x = M.conto(D, W, M.moltiplicatore(D, W), ini=pd.Timestamp("2016-05-02"), fin=pd.Timestamp("2024-12-31"))[0]
    print(f"   {k} senza la finestra di Natale 2024 della 20: scarto massimo dalla salvata {(x - dev[k]).abs().max():.1e}")
w20 = [f for f in info["20"] if f[0].month == 12 and f[1].day in (23, 24)]
print("   finestre di Natale della 20 (entrata, vigilia, uscita):", "; ".join(f"{a.date()} {b.date()} {e.date()}" for a, b, e in w20))
r20 = D["ch"]["SPY"]
print(f"   SPY dal 17/12/2024 al 31/12/2024: {(r20['2024-12-31'] / r20['2024-12-17'] - 1) * 100:.2f}%, e il 2/1/2025 {(r20['2025-01-02'] / r20['2024-12-31'] - 1) * 100:.2f}%")

print("== 4. sguardo in avanti: posizioni rifatte con i dati tagliati a un giorno, contro quelle intere (esclusi 20, 88, 153: calendario noto prima)")
rng = np.random.default_rng(1)
j0, j1 = np.flatnonzero(cal >= M.INI)[0], np.flatnonzero(cal <= M.FIN)[-1]
diversi, prove = {}, 0
for t in sorted(rng.choice(np.arange(j0, j1), 40, replace=False)):
    g = cal[t]
    D2 = dict(D); D2["cal"] = cal[:t + 1]
    for k in ("ch", "ap", "gr"):
        D2[k] = D[k].iloc[:t + 1]
    D2["px"] = {s: v[v.index <= g] for s, v in D["px"].items()}
    D2["vix"], D2["vix9d"], D2["dix"] = D["vix"][:g], D["vix9d"][:g], D["dix"][:g]
    D2["epu"] = D["epu"][:g - pd.Timedelta(days=1)]
    P2, _ = M.posizioni(D2, dz4=M.dt_56(D2["epu"], D2["cal"]))
    prove += 1
    for k in ("35", "50", "56", "60", "61", "96", "116", "VIX"):
        for s in M.ST:
            a, b = P2[k][s][:, :t + 1], P[k][s][:, :t + 1]
            lim = t - 1 if k in ("60", "61", "96") else t            # l'ultima riga di settimana o di mese si riconosce solo il giorno dopo
            if np.abs(a[:, :lim + 1] - b[:, :lim + 1]).max() > 1e-9:
                diversi[k] = diversi.get(k, 0) + 1
print("   tagli provati", prove, " strategie con posizioni diverse:", diversi or "nessuna")
# segnali con un giorno in piu' di ritardo, una strategia alla volta
print("   A se una sola strategia riceve gli ordini una seduta dopo (punti l'anno di differenza):")
base = M.mis(A, c)["annuo"]
r = {}
for k in M.NOMI:
    PP = {n: P[n] for n in P}
    PP[k] = {s: np.concatenate([np.zeros((2, 1)), v[:, :-1]], 1) for s, v in P[k].items()}
    r[k] = round((M.mis(fai(M.Q_A, PP), c)["annuo"] - base) * 100, 2)
print("  ", r)

print("== sensibilita' (2025-2026)")
def riga(n, a, u=None):
    ma = M.mis(a, c); mu = M.mis(u, c) if u is not None else None
    print(f"   {n:<44} A {ma['annuo']*100:5.2f}% {ma['discesa']*100:6.2f}% {ma['sharpe']:.2f}" + (f" | U {mu['annuo']*100:5.2f}% {mu['discesa']*100:6.2f}%" if mu else ""))
riga("come la prova", A, U)
for f in (0.8, 0.9, 1.1, 1.2):
    riga(f"quota delle tre a turno x {f}", fai({k: v * (f if k in ('20', '35', '88') else 1) for k, v in M.Q_A.items()}))
for f in (0.8, 0.9, 1.1, 1.2):
    riga(f"quota del fondo x {f}", fai({k: v * (1 if k in ('20', '35', '88') else f) for k, v in M.Q_A.items()}))
for f in (0.8, 0.9, 1.05):
    riga(f"tetto x {f}", fai(M.Q_A, tetto=1.9 * f), fai(M.Q_U, tetto=1.9 * f))
orig = M.moltiplicatore
for g_ in (50, 57, 69, 76, 126):
    def mm(D_, W, g_=g_):
        rn, ri = M.rend(D_); b = (1 + (W[0] * rn).sum(1)) * (1 + (W[1] * ri).sum(1)) - 1; s = (1 + rn[:, 0]) * (1 + ri[:, 0]) - 1
        m = np.ones(len(cal))
        for d in np.flatnonzero(np.r_[cal.month[1:] != cal.month[:-1], False]):
            if cal[d] >= pd.Timestamp("2016-06-01") and d + 2 < len(cal):
                m[d + 2:] = np.std(s[d - g_:d], ddof=1) / np.std(b[d - g_:d], ddof=1)
        return m
    M.moltiplicatore = mm
    riga(f"moltiplicatore su {g_} giorni", fai(M.Q_A), fai(M.Q_U))
M.moltiplicatore = orig
riga("moltiplicatore fermo a 1", fai(M.Q_A, m="no"), fai(M.Q_U, m="no"))
print("   senza una strategia (A e U senza la stessa):")
for k in M.NOMI:
    qa = {n: v for n, v in M.Q_A.items() if n != k}; qu = {n: 1 / 10 for n in M.NOMI if n != k}
    riga(f"  senza la {k}", fai(qa), fai(qu))

print("== la scelta delle tre a turno: tutte le 165 terne nel 2025-2026")
T = []
for t in itertools.combinations(M.NOMI, 3):
    x = fai({k: (1 / 3 if k in t else 1 / 8) for k in M.NOMI}); k = M.mis(x, c)
    T.append((t, k["annuo"], k["discesa"], k["sharpe"]))
T = pd.DataFrame(T, columns=["terna", "annuo", "discesa", "sharpe"])
mia = T[T.terna == ("20", "35", "88")].iloc[0]
print(f"   A: Sharpe {mia.sharpe:.3f}, percentile {(T.sharpe < mia.sharpe).mean()*100:.1f}; annuo percentile {(T.annuo < mia.annuo).mean()*100:.1f}; discesa migliore del {(T.discesa < mia.discesa).mean()*100:.1f}%")
print(f"   terna mediana: annuo {T.annuo.median()*100:.2f}%, discesa {T.discesa.median()*100:.2f}%, Sharpe {T.sharpe.median():.3f};  terne che passano le tre condizioni: {int(((T.annuo > SX['annuo']) & (T.discesa >= SX['discesa']) & (T.annuo > M.mis(U, c)['annuo']) & (T.sharpe >= 0.5516)).sum())} su 165")

print("== quanto pesa il caso")
for n, d in (("A - SPY", A - spy), ("A - U", A - U)):
    s = d.std(ddof=1)
    v = d.to_numpy(); L = len(v); b = 21
    g = np.random.default_rng(224); m_ = []
    for _ in range(20000):
        i = (g.integers(0, L, L // b + 1)[:, None] + np.arange(b)).ravel()[:L] % L
        m_.append(v[i].mean())
    print(f"   {n}: media {d.mean()*252*100:.2f} punti l'anno, t {d.mean()/s*np.sqrt(L):.2f}, giorni a favore {(d > 0).mean()*100:.0f}%, probabilita' (pezzi di 21 giorni) che la media sia sopra zero {np.mean(np.array(m_) > 0):.2f}; "
          f"giorni perche' il t arrivi a 2 a parita' di passo: {int((2 * s / d.mean()) ** 2)}")
g = np.random.default_rng(5); e1 = e2 = e3 = 0; n = 20000
X = np.column_stack([A, U, spy, c.reindex(A.index)])
for _ in range(n):
    i = (g.integers(0, 479, 24)[:, None] + np.arange(21)).ravel()[:479] % 479
    y = X[i]; an = np.log1p(y[:, :3]).sum(0); ec = np.cumprod(1 + y[:, :3], 0); dd = (ec / np.maximum.accumulate(np.maximum(ec, 1), 0) - 1).min(0)
    e = y[:, 0] - y[:, 3]
    k1 = an[0] > an[2] and dd[0] >= dd[2]; k2 = an[0] > an[1]; k3 = e.mean() / e.std(ddof=1) * 252 ** .5 >= 0.5516
    e1 += k1; e2 += k2; e3 += k1 and k2 and k3
print(f"   rimescolando i pezzi di 21 giorni: condizione 1 vera nel {e1/n*100:.0f}%, condizione 2 nel {e2/n*100:.0f}%, tutte e tre nel {e3/n*100:.0f}%")

print("== concentrazione e mesi")
tot = np.log1p(A).sum()
print(f"   5 giorni migliori di A: {', '.join(f'{i.date()} {v*100:+.1f}%' for i, v in A.nlargest(5).items())}; senza: annuo {((1 + A.drop(A.nlargest(5).index)).prod() ** (252 / 474) - 1)*100:.1f}% (SPY senza i suoi 5: {((1 + spy.drop(spy.nlargest(5).index)).prod() ** (252 / 474) - 1)*100:.1f}%)")
me = lambda x: (1 + x).groupby([x.index.year, x.index.month]).prod() - 1
ma, ms, mu = me(A), me(spy), me(U)
print(f"   3 mesi migliori di A: {', '.join(f'{i[1]}/{i[0]} {v*100:+.1f}%' for i, v in ma.nlargest(3).items())}, quota del guadagno {np.log1p(ma.nlargest(3)).sum() / tot*100:.0f}% (SPY {np.log1p(ms.nlargest(3)).sum() / np.log1p(spy).sum()*100:.0f}%)")
print(f"   mesi in cui A batte lo SPY {int((ma > ms).sum())} su {len(ma)}, U {int((ma > mu).sum())} su {len(ma)}; mesi con SPY in calo ({int((ms < 0).sum())}): A {ma[ms < 0].mean()*100:.2f}% in media contro {ms[ms < 0].mean()*100:.2f}%; mesi in salita ({int((ms >= 0).sum())}): {ma[ms >= 0].mean()*100:.2f}% contro {ms[ms >= 0].mean()*100:.2f}%")
print("   vantaggio sullo SPY per mese (punti):", " ".join(f"{i[1]}/{str(i[0])[2:]} {v*100:+.1f}" for i, v in (ma - ms).items()))
fa, fu, fs = (1 + A).cumprod(), (1 + U).cumprod(), (1 + spy).cumprod()
f = [i for i in range(125, 479) if i == 478 or A.index[i].month != A.index[i + 1].month]
print("   se il periodo fosse finito a una delle fini mese da luglio 2025: A sopra SPY", sum(fa.iloc[i] > fs.iloc[i] for i in f), "su", len(f), "; A sopra U", sum(fa.iloc[i] > fu.iloc[i] for i in f), "su", len(f), "; fini mese con A sotto U:", [str(A.index[i].date()) for i in f if fa.iloc[i] <= fu.iloc[i]])
print("   beta di A sullo SPY", round(float(np.cov(A, spy)[0, 1] / spy.var()), 2), " correlazione", round(float(np.corrcoef(A, spy)[0, 1]), 3), " oscillazione l'anno: A", round(float(A.std() * 252 ** .5 * 100), 1), "SPY", round(float(spy.std() * 252 ** .5 * 100), 1))
x = fai(M.Q_A, fin=pd.Timestamp("2026-12-11")); M.riga("   A fino all'11/12/2026 (oltre la regola)", x, c); M.riga("   U fino all'11/12/2026", fai(M.Q_U, fin=pd.Timestamp("2026-12-11")), c); M.riga("   SPY fino all'11/12/2026", M.spy_tenuto(D, fin=pd.Timestamp("2026-12-11")), c)
e = (1 + A).cumprod(); dd = e / np.maximum(e.cummax(), 1) - 1
su = [i for i in range(1, 479) if dd.iloc[i] == 0]; lung = max(b - a for a, b in zip(su, su[1:] + [478]))
print("   periodo piu' lungo sotto il massimo: A", lung, "sedute")
