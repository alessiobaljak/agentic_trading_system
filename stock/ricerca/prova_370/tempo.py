"""Quanto dura un giro (epoca) con un processore: 40 gruppi di addestramento e 10 di controllo misurati sul modello 2020, poi il conto per tutti i modelli."""
import comune as K
import os, time
import numpy as np, torch
import rete as R

X, y = R.insieme(2020); tr, va = R.divisione(len(y), 2020, 1); media, scarto = R.costanti(X, tr)
r = R.rete(1); ott = torch.optim.Adam(r.parameters(), lr=R.PASSO)
R.giro(r, ott, X, y, tr, media, scarto, 2020, 1, 1, fino=3)                       # riscaldamento
t0, c0 = time.time(), time.process_time()
R.giro(r, ott, X, y, tr, media, scarto, 2020, 1, 2, fino=40)
ta, ca = (time.time() - t0) / (40 * 128), (time.process_time() - c0) / (40 * 128)
t0, c0 = time.time(), time.process_time()
R.valida(r, X, y, va[:5120], media, scarto)
tv, cv = (time.time() - t0) / 5120, (time.process_time() - c0) / 5120
print("pesi", sum(p.numel() for p in r.parameters()), "| per immagine, ms: addestramento %.2f (processore %.2f), controllo %.2f (processore %.2f)" % (ta * 1e3, ca * 1e3, tv * 1e3, cv * 1e3))
tot = {a: len(R.insieme(a)[1]) for a in R.ANNI}
print("immagini per modello:", tot, "somma", sum(tot.values()))
for nome, a, v in (("orologio", ta, tv), ("processore", ca, cv)):
    un_giro = 3 * sum(tot.values()) * (0.7 * a + 0.3 * v) / 3600
    print("%s: un giro di tutti i 27 modelli %.1f ore; 3 giri (il minimo) %.0f; 5 giri %.0f; 10 giri %.0f" % (nome, un_giro, 3 * un_giro, 5 * un_giro, 10 * un_giro))
    print("%s: un giro del solo modello 2016 %.2f ore, del 2024 %.2f ore" % (nome, tot[2016] * (0.7 * a + 0.3 * v) / 3600, tot[2024] * (0.7 * a + 0.3 * v) / 3600))
print("carico", os.getloadavg(), "memoria GB", K.memoria_massima())
