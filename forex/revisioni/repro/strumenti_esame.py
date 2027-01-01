"""Punto 7: esame del forex contro crypto (asticella) e azioni sulle stesse serie. python3 -m forex.revisioni.repro.strumenti_esame"""
import math, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats
from forex.ricerca import esame as F, dati
from stock.ricerca.prova_001 import esame as A
from research.programma6 import asticella as C
cal = dati.calendario(); g = np.random.default_rng(7)
def ar(n, ro, mu, sd): u = g.normal(0, 1, n); x = np.zeros(n); x[0] = u[0]; [x.__setitem__(i, ro * x[i - 1] + u[i]) for i in range(1, n)]; x = x / x.std() * sd; return x - x.mean() + mu
serie = {"rumore buono": ar(len(cal), 0, 4e-4, .004), "trascinata 0,3": ar(len(cal), .3, 5e-4, .004), "che rimbalza -0,2": ar(len(cal), -.2, 4e-4, .004), "code grosse": g.standard_t(3, len(cal)) * .002 + 3e-4, "ferma a tratti": np.where(g.random(len(cal)) < .8, 0, g.normal(2e-3, .006, len(cal)))}
print("serie | sharpe f/a | t f / a riportato a 260 / c (settimane) | prob f / a / c")
for n, v in serie.items():
    x = pd.Series(v, index=cal); f = F.esame(x, [1.0]); a = A.esame(x); iv = a["in_vigore"]
    w = x.groupby(pd.Grouper(freq="W-FRI")).sum(); sh = float(w.mean() / w.std(ddof=1) * math.sqrt(52)); rob = C._robusto(w, len(w), sh, C.RITARDI); pc = C.probabilita_da_sola(sh, rob["settimane_efficaci"], float(w.skew()), float(w.kurt() + 3))
    print(f"{n:20s} | {f['sharpe']:.3f} {a['misure']['sharpe'] * math.sqrt(260 / 252):.3f} | {f['t_robusto']:.3f} {iv['t_robusto']:.3f} {rob['t']:.3f} | {f['probabilita']:.4f} {iv['probabilita']:.4f} {pc:.4f} | efficaci {f['giorni_efficaci']} {iv['giorni_efficaci']}")
# verifica dello sconto con il caso puro: N versioni senza valore, la migliore passa da sola la probabilità 0,80 quante volte?
def prova(N, ro, giri=600, costo=0.0):
    ok = ok0 = t3 = 0
    for _ in range(giri):
        z = g.normal(size=(len(cal), 1)); X = math.sqrt(ro) * z + math.sqrt(1 - ro) * g.normal(size=(len(cal), N)) - costo; s = X.mean(0) / X.std(0, ddof=1) * math.sqrt(260); b = s.max()
        r0 = F.soglia_versioni(list(s), len(cal)) ; n = len(cal); pr = stats.norm.cdf((b - r0) / math.sqrt(260) * math.sqrt(n - 1)); ok += pr >= .8; ok0 += stats.norm.cdf(b / math.sqrt(260) * math.sqrt(n - 1)) >= .8; t3 += b * math.sqrt(n / 260) >= 3
    return f"N={N} correlazione {ro}: con lo sconto {ok / giri:.1%}, senza {ok0 / giri:.1%}, t da 3 {t3 / giri:.1%}"
for N, ro in ((1, 0), (3, 0), (3, .7), (48, 0), (48, .3)): print("la migliore di versioni senza valore supera 0,80:", prova(N, ro))
print("sconto: una versione", F.soglia_versioni([1.0]), "tre uguali", F.soglia_versioni([1.0, 1.0, 1.0]), "48 perdenti sicure", round(F.soglia_versioni([-5.0] * 48), 3), "teorico migliore di 48 (Sharpe annuo)", round(float(np.mean([np.max(g.normal(size=48)) for _ in range(4000)])) * math.sqrt(260 / len(cal)), 3))
mix = [.1, -.1] + [-9.] * 46; print("48 di cui solo 2 dentro (±0,1):", round(F.soglia_versioni(mix), 3))
# anni in perdita, mesi, conto azzerato
x = pd.Series(4e-4, index=cal) + g.normal(0, .002, len(cal)); y = x.copy(); y[y.index.year == 2020] = 0.0; print("anno a zero esatto:", F.esame(y, [1.])["anni_in_perdita"])
z = x.copy(); z.iloc[100] = -1.5; z.iloc[101] = -1.5; r = F.esame(z, [1.]); print("due giorni a -150%:", r["scritta"], "discesa", r["discesa_max"])
z = x * 3; z.iloc[1000] = -2.; z.iloc[1001] = -3.; r = F.esame(z, [1.]); print("conto azzerato e risalito:", r["scritta"], round(r["discesa_max"], 2), r["rendimento_annuo"])
try: print("serie con 200 giorni mancanti:", F.esame(x.drop(x.index[500:700]), [1.])["scritta"])
except ValueError as e: print("serie con 200 giorni mancanti: si ferma,", e)
try: F.esame(x, [])
except ValueError as e: print("elenco vuoto: si ferma,", e)
