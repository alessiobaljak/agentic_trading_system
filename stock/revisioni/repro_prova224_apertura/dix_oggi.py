"""Domanda 4, prova 116: il file DIX/GEX scaricato il 20/12/2026 contro quello pubblicato oggi dal fornitore (in memoria), e quanto conterebbero errori sulle righe del 2025-2026."""
import io, subprocess, sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura")
import numpy as np, pandas as pd, conto_mio as M
D = M.dati(); a = D["dix"]
t = subprocess.run(["curl", "-s", "-m", "60", "https://squeezemetrics.com/monitor/static/DIX.csv"], capture_output=True, text=True).stdout
b = pd.read_csv(io.StringIO(t), index_col=0, parse_dates=True)
k = a.index.intersection(b.index)
print("righe", len(a), len(b), "comuni", len(k), " scarto massimo dix", (a.dix - b.dix)[k].abs().max(), " gex relativo", ((a.gex - b.gex)[k].abs() / a.gex[k].abs()).max(), " righe diverse", int(((a.dix[k] - b.dix[k]).abs() + (a.gex[k] - b.gex[k]).abs() > 1e-9).sum()))
def prova(nome, dx):
    D["dix"] = dx; P, _ = M.posizioni(D)
    for n, q in (("A", M.Q_A), ("U", M.Q_U)):
        W = M.unisci(P, q); x, _ = M.conto(D, W, M.moltiplicatore(D, W)); M.riga(f"{n} {nome}", x, D["c"])
prova("com'e'", a)
r = a.shift(1).dropna(); prova("con la riga di un giorno prima", r)
rng = np.random.default_rng(224)
s = a.copy(); s["dix"] *= 1 + rng.normal(0, 0.02, len(s)); s["gex"] *= 1 + rng.normal(0, 0.10, len(s)); prova("con errori a caso (2% e 10%)", s)
cost = a.copy(); D["dix"] = cost
P, _ = M.posizioni(D); P["116"]["SPY"][:] = 1.0
for n, q in (("A", M.Q_A), ("U", M.Q_U)):
    W = M.unisci(P, q); x, _ = M.conto(D, W, M.moltiplicatore(D, W)); M.riga(f"{n} con la 116 ferma al 100%", x, D["c"])
