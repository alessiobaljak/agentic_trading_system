"""Passo 14: t robusto e probabilita' con e senza il tetto dei giorni veri (trappola 5). Uso: python3 14_giorni_efficaci.py <yahoo>"""
import sys; sys.dont_write_bytecode = True
import motore as m, pandas as pd, numpy as np
Y = sys.argv[1]; d = pd.read_csv(m.R / "prova_235" / "serie_giornaliere.csv", parse_dates=["data"]).set_index("data"); c = d.contanti; s = d.SPY - c
for v in ("V1", "V2", "V3", "SPY"):
    x = d[v] - c; R = []
    for L in (0, 5, 10, 20, 40, 65):
        n, N = m.nw(x, L) if L else (len(x), len(x)); R.append(f"{L}: n {n} t {m.sh(x)*(n/252)**.5:.2f} 2a {m.psr(m.sh(x), n, x, m.sh(s)):.3f}")
    print(v, "Sharpe oltre gli interessi", round(m.sh(x), 3), "| ritardi →", " | ".join(R)); n, N = m.nw(x); k = min(n, N); print("   con il tetto dei giorni veri: t", round(m.sh(x)*(k/252)**.5, 3), "2a", round(m.psr(m.sh(x), k, x, m.sh(s)), 3))
x = d.V1 - c; print("autocorrelazione dei primi 5 ritardi V1", [round(x.autocorr(i), 3) for i in range(1, 6)]); k = ~((x.index >= "2020-02-20") & (x.index <= "2020-04-30")); n, N = m.nw(x[k]); print("senza 20/2-30/4/2020: rapporto", round(n / N, 3), "Sharpe", round(m.sh(x[k]), 3), "t", round(m.sh(x[k]) * (n/252)**.5, 2), "t semplice", round(m.sh(x[k]) * (N/252)**.5, 2))
w = (1 + x).groupby(x.index.to_period("W")).prod() - 1; q = (1 + x).groupby(x.index.to_period("M")).prod() - 1; print("t semplice su settimane", round(w.mean()/w.std()*len(w)**.5, 2), "su mesi", round(q.mean()/q.std()*len(q)**.5, 2))
