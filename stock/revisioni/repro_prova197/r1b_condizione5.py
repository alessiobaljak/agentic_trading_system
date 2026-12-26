"""Perche' la mia 0,7997 e la loro 0,7988: stessa serie, si confrontano i pezzi (qui, e solo qui, si importa il loro esame)."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system"); sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova197")
from base import *
from stock.ricerca.prova_001 import esame as E
S, F, W = pd.read_pickle("/tmp/claude-0/s/783908924507/scratchpad/r1.pkl"); w = W["sviluppo"]; V = ["V0", "V1", "V2", "V3", "176 (25)"]
sh = [E.misure(S["sviluppo", v] - w)["sharpe"] for v in V]; x = S["sviluppo", "V0"] - w; e = E.esame(x, sharpe_versioni=sh, n_versioni=6); print(sh, e["misure"], e["in_vigore"], e["esame"]["sconto"])
u = x.to_numpy(); print("mio", shp(u), pd.Series(u).skew(), pd.Series(u).kurt() + 3, np.var(u) / nw(u), prob(u, atteso_massimo(np.std([s for s in sh if abs(s * (len(u) / 252) ** .5) <= 3], ddof=1), 6)))
