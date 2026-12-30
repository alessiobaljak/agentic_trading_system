"""Passo 17: i giorni in cui la rifinitura cambia lo stato, e i mesi instabili del metodo di Hannan e Rissanen. Uso: python3 17_quattro_giorni.py <yahoo> <stime>"""
import sys; sys.dont_write_bytecode = True
import motore as m, pandas as pd, numpy as np
Y, ST = sys.argv[1:3]; leggi = lambda f: pd.read_csv(f, parse_dates=["g"]).set_index("g"); a = leggi(m.SEG); b = leggi(f"{ST}/otto_senza_rifinitura.csv"); k = (a.p < 0) != (b.p < 0)
print(pd.DataFrame({"p prova": a.p[k], "p senza rifinitura": b.p[k]}).round(3).to_string()); g, A, C, K, dv = m.prezzi(Y); su = m.stato(g); base = m.mis(m.conto(g, A, C, K, dv, su, (.9, .1, 0), (1, 0, 0))[0])
for t in a.index[k]:
    s = su.copy(); i = g.searchsorted(t) + 1; s[i] = ~s[i]; z = m.mis(m.conto(g, A, C, K, dv, s, (.9, .1, 0), (1, 0, 0))[0]); print("solo il segnale del", t.date(), "rovesciato: V1", round(z["tot"], 1), "disc", round(z["disc"], 1), "contro", round(base["tot"], 1))
h = leggi(f"{ST}/hannan.csv"); print("hannan: mesi con previsione infinita", sorted(set(h.index[~np.isfinite(h.previsione)].strftime("%Y-%m"))))
