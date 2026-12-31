"""Domanda 4, prova 56: le 100 decisioni del 2025-2026 rifatte con l'indice dei giornali com'era pubblicato il giorno dell'ordine (ALFRED, archivio pubblico della Fed di St. Louis).
Tutto in memoria: nessun file scritto. Stampa le decisioni diverse e l'effetto su A e U.
    python3 -W ignore indice_di_allora.py"""
import io
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura")
import numpy as np
import pandas as pd
import conto_mio as M

D = M.dati(); cal = D["cal"]
dz_oggi = M.dt_56(D["epu"], cal)
giorni = [d for d in dz_oggi.index if pd.Timestamp("2024-12-20") <= d <= M.FIN]


def scarica(d):
    c0 = (d - pd.Timedelta(days=1190)).date()
    u = f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=USEPUINDXD&cosd={c0}&coed={d.date()}&vintage_date={d.date()}"
    for _ in range(3):
        t = subprocess.run(["curl", "-s", "-m", "50", u], capture_output=True, text=True).stdout
        if t.startswith("observation_date"):
            x = pd.read_csv(io.StringIO(t), index_col=0, parse_dates=True).iloc[:, 0]
            return pd.to_numeric(x, errors="coerce").dropna()
    return None


if __name__ == "__main__":
    with ThreadPoolExecutor(8) as ex:
        V = dict(zip(giorni, ex.map(scarica, giorni)))
    print("decisioni", len(giorni), " archivio non arrivato:", [str(d.date()) for d, v in V.items() if v is None])
    V = {d: v for d, v in V.items() if v is not None}
    rit = pd.Series({d: (d - v.index[-1]).days for d, v in V.items()})
    print("giorni fra l'ultimo valore pubblicato e il giorno dell'ordine:", rit.value_counts().sort_index().to_dict())
    rev = [abs(D["epu"][v.index[-1]] / v.iloc[-1] - 1) for v in V.values()]
    print(f"ultimo valore pubblicato contro quello di oggi: scarto medio {np.mean(rev)*100:.0f}%, massimo {np.max(rev)*100:.0f}%")

    def z(le, c):
        v = np.array([le.get(c - pd.Timedelta(days=7 * k), np.nan) for k in range(156)])
        return (v[0] - v.mean()) / v.std(ddof=1)
    allora, stesso = dz_oggi.copy(), dz_oggi.copy()
    tab = []
    for d, v in V.items():
        s = v.asfreq("D").ffill()
        le = np.log(s.rolling(5).mean())
        c = v.index[-1]                                    # l'ultimo giorno davvero pubblicato quel giorno
        allora[d] = z(le, c) - z(le, c - pd.Timedelta(days=28))
        c1 = d - pd.Timedelta(days=1)                      # come la regola (il giorno prima), se c'era
        stesso[d] = z(le, c1) - z(le, c1 - pd.Timedelta(days=28)) if c >= c1 else np.nan
        tab.append((d, c, dz_oggi[d], allora[d]))
    t = pd.DataFrame(tab, columns=["ordine", "ultimo_dato", "dz4_oggi", "dz4_allora"])
    diverse = t[(t.dz4_oggi > 1) != (t.dz4_allora > 1)]
    print("decisioni diverse:", len(diverse)); print(diverse.round(2).to_string(index=False))
    print("decisioni con il dato del giorno prima gia' pubblicato:", int(sum(1 for d, v in V.items() if v.index[-1] >= d - pd.Timedelta(days=1))))
    for nome, dz in (("indice di oggi", dz_oggi), ("indice di allora", allora)):
        P, _ = M.posizioni(D, dz4=dz)
        for k, q in (("A", M.Q_A), ("U", M.Q_U)):
            W = M.unisci(P, q)
            x, _ = M.conto(D, W, M.moltiplicatore(D, W))
            M.riga(f"{k} con {nome}", x, D["c"])
        x, _ = M.conto(D, M.unisci(P, {"56": 1.0}), None, tetto=None)
        M.riga(f"56 sola con {nome}", x, D["c"])
