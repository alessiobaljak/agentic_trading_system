"""Conti sparsi: regola del demo sul VIX, vendite prima degli acquisti, indice dei giornali com'era la SERA PRIMA dell'ordine, riga fatta sommando le righe singole, climi, Sortino.
In memoria, nessun file scritto.   python3 -W ignore varie.py"""
import importlib.util
import io
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura")
import numpy as np
import pandas as pd
import conto_mio as M

D = M.dati(); P, info = M.posizioni(D); cal = D["cal"]; c = D["c"]
per = (cal >= M.INI) & (cal <= M.FIN); C = cal[per]
W = M.unisci(P, M.Q_A); m = M.moltiplicatore(D, W)
g = []
A, det = M.conto(D, W, m, giornale=g)
WU = M.unisci(P, M.Q_U); U, _ = M.conto(D, WU, M.moltiplicatore(D, WU))
S = M.spy_tenuto(D)

# --- regola sul VIX del primo demo
sp = importlib.util.spec_from_file_location("sv", "/home/user/agentic_trading_system/stock/servizio/strategia_vix.py")
sv = importlib.util.module_from_spec(sp); sp.loader.exec_module(sv)
ch, vx = D["ch"]["SPY"], D["vix"].reindex(cal)
dentro = np.array([np.nan if t < 13 else float(sv.premio(float(vx.iloc[t - 2]), list(ch.iloc[t - 13:t - 1])) > 0) for t in range(len(cal))])
print("regola del demo sul VIX (funzione premio del servizio) contro la mia posizione: giorni diversi", int((dentro[per] != P["VIX"]["SPY"][1][per]).sum()), "su", int(per.sum()))

# --- vendite prima degli acquisti: aumenti sommati a quello che c'e' gia'
t = pd.DataFrame(g, columns=["giorno", "quando", "fondo", "d", "ob", "E"])
oltre = 0; tot = 0; peggio = 0
for (gi, qu), x in t.groupby(["giorno", "quando"]):
    prima = (x.ob - x.d)
    dopo_acquisti = np.maximum(prima.abs(), x.ob.abs()).sum() / x.E.iloc[0]
    tot += 1; oltre += dopo_acquisti > 2; peggio = max(peggio, dopo_acquisti)
print("momenti con ordini", tot, "; momenti in cui gli acquisti prima delle vendite porterebbero oltre 2 volte il conto:", oltre, " massimo", round(peggio, 2))
x = t[t.fondo.isin(["TLT", "GLD", "DBC", "UUP"])]
print("passaggi da comprato a venduto sullo stesso fondo:", int(((x.ob - x.d) * x.ob < -1).sum()))

# --- indice dei giornali com'era la sera prima
dz = M.dt_56(D["epu"], cal)
giorni = [d for d in dz.index if pd.Timestamp("2024-12-20") <= d <= M.FIN]


def scarica(d):
    v = d - pd.Timedelta(days=1); c0 = (d - pd.Timedelta(days=1190)).date()
    u = f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=USEPUINDXD&cosd={c0}&coed={v.date()}&vintage_date={v.date()}"
    for _ in range(3):
        r = subprocess.run(["curl", "-s", "-m", "50", u], capture_output=True, text=True).stdout
        if r.startswith("observation_date"):
            return pd.to_numeric(pd.read_csv(io.StringIO(r), index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()


with ThreadPoolExecutor(8) as ex:
    V = dict(zip(giorni, ex.map(scarica, giorni)))
print("archivio della sera prima: mancanti", sum(v is None for v in V.values()), " ritardo dell'ultimo dato dal giorno dell'ordine:", pd.Series({d: (d - v.index[-1]).days for d, v in V.items() if v is not None}).value_counts().sort_index().to_dict())
al = dz.copy()
for d, v in V.items():
    if v is None:
        continue
    le = np.log(v.asfreq("D").ffill().rolling(5).mean()); k = v.index[-1]
    f = lambda q: (lambda a: (a[0] - a.mean()) / a.std(ddof=1))(np.array([le.get(q - pd.Timedelta(days=7 * j), np.nan) for j in range(156)]))
    al[d] = f(k) - f(k - pd.Timedelta(days=28))
print("decisioni diverse:", [(str(d.date()), round(dz[d], 2), round(al[d], 2)) for d in giorni if (dz[d] > 1) != (al[d] > 1)])
P2, _ = M.posizioni(D, dz4=al)
for n, q in (("A", M.Q_A), ("U", M.Q_U)):
    w = M.unisci(P2, q); M.riga(f"{n} con l'indice della sera prima", M.conto(D, w, M.moltiplicatore(D, w))[0], c)

# --- riga fatta sommando i rendimenti netti delle righe singole (quello che il conto insieme NON deve fare)
r_ = M.RIC; gi = "risultati/chiuso_2025_2026_giornaliero.csv"
F = {"20": ("prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"), "35": ("prova_035/" + gi, "netto"), "50": ("prova_050/" + gi, "netto"), "56": ("prova_056/" + gi, "netto"),
     "60": ("prova_060/risultati/chiuso_V1.csv", "netto"), "61": ("prova_061/risultati/chiuso_V1.csv", "insieme"), "88": ("prova_088/" + gi, "netto"), "96": ("prova_096/" + gi, "netto"),
     "116": ("prova_116/risultati/chiuso_2025_2026_serie_completa.csv", "conto"), "153": ("prova_153/risultati/chiuso_2025_2026_V1.csv", "x"), "VIX": ("prova_034/" + gi, "netto")}
N = pd.DataFrame({k: pd.read_csv(r_ / f, index_col=0, parse_dates=True)[col].reindex(C) for k, (f, col) in F.items()})
y = sum(M.Q_A[k] * N[k] for k in M.NOMI) * pd.Series(m, index=cal).reindex(C)
M.riga("A sommando le righe singole per quota", y, c)
print("   correlazione con il conto vero", round(np.corrcoef(y, A)[0, 1], 4), " scarto massimo in un giorno", round((y - A).abs().max() * 100, 2), "punti")

# --- climi e altre misure
ma = ch.rolling(200).mean().shift(1).reindex(C); su = (ch.shift(1).reindex(C) > ma)
for n, z in (("SPY sopra la media a 200 giorni", su), ("sotto", ~su)):
    print(f"{n}: {int(z.sum())} sedute, media l'anno A {A[z].mean()*252*100:.1f}%, U {U[z].mean()*252*100:.1f}%, SPY {S[z].mean()*252*100:.1f}%")
e = A - c.reindex(A.index)
print("Sortino di A", round(float(e.mean() / np.sqrt((np.minimum(e, 0) ** 2).mean()) * 252 ** .5), 2), " giorni in guadagno", round(float((A > 0).mean() * 100), 1), "%  giorno peggiore", round(float(A.min() * 100), 2), "% (", A.idxmin().date(), ") SPY", round(float(S.min() * 100), 2))
print("esposizione netta di A: media di notte", round(float((W * m[None, :, None])[0][per].sum(1).mean()), 2), " sedute con tutto fuori:", int((np.abs(W[1][per]).sum(1) < 1e-9).sum()))
d = (A - S); print("vantaggio senza novembre 2026: A", round(((1 + A[:'2026-10-31']).prod() ** (252 / len(A[:'2026-10-31'])) - 1) * 100, 2), "U", round(((1 + U[:'2026-10-31']).prod() ** (252 / len(U[:'2026-10-31'])) - 1) * 100, 2), "SPY", round(((1 + S[:'2026-10-31']).prod() ** (252 / len(S[:'2026-10-31'])) - 1) * 100, 2))
