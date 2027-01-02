"""Domanda del proprietario, 2 gennaio 2027: «ci sono strategie che non hanno mai perso negli ultimi 6 anni?». Anni aperti: 2019-2024 (il 2025-2026 è chiuso).
Ogni versione di gruppo di ogni prova, dalla serie salvata, con la commissione corretta (0,003% in meno a operazione) dove le operazioni riproducono la serie.
Uso: PYTHONPATH=. python3 forex/ricerca/controllo_spese/ultimi_sei.py"""
import glob
import re
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import esame as E
src = open("forex/ricerca/controllo_spese/rifai.py").read().split("righe, coppie = [], []")[0].replace("Path(__file__).parent", 'Path(".")'); exec(src)
from forex.ricerca.coppie import INCROCI, PRINCIPALI
V28 = PRINCIPALI + INCROCI; N9 = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "NZDUSD", "USDCAD", "USDSEK", "USDNOK"]; out, cop = [], []
for sf in sorted(glob.glob("forex/ricerca/prova_*/serie_*.csv")):
    m = re.search(r"prova_(\d+)/serie_([ABC]|V[123])\.csv$", sf)
    if not m or int(m[1]) in (25, 29, 42): continue
    s = pd.read_csv(sf, index_col=0, parse_dates=True); s = s[[c for c in s if "nett" in c] or s.columns[:1]].iloc[:, 0].reindex(CAL).fillna(0.0); nota = "come salvata"
    f = glob.glob(f"forex/ricerca/prova_{m[1]}/operazioni_{m[2]}.csv*"); d = leggi(f[0]) if f and int(m[1]) not in (27, 37) else None
    if d is not None:
        best = (-1,)
        for n, w in pesi(d).items():
            for ins in (None, V28, N9):
                q = w if ins is None or d.coppia.eq("?").all() else w * d.coppia.isin(ins); x = serie(d, 1.0, q); v = float(x @ x)
                if v == 0: continue
                a = float(x @ s) / v; c = float(np.corrcoef(x.resample("ME").sum(), s.resample("ME").sum())[0, 1])
                if c > best[0]: best = (c, a, q)
        if best[0] > .97:
            s = s + (0.00003 * best[1] * best[2]).groupby(d["_giorno"]).sum().reindex(CAL).fillna(0.0); nota = "commissione corretta"
        for cp, g in d.groupby("coppia"):
            if cp == "?": continue
            g = g.drop_duplicates(subset=["_giorno", "lato", "_lordo", "_costo"]); x = ((g["_lordo"] + g["_int"] - g["_costo"] + 0.00003)).groupby(g["_giorno"]).sum().reindex(CAL).fillna(0.0)
            y = x.groupby(x.index.year).sum(); cop.append((int(m[1]), m[2], cp, len(g), *(y[a] * 100 for a in range(2016, 2025))))
    y = (1 + s).groupby(s.index.year).prod() - 1; out.append((int(m[1]), m[2], nota, *(y[a] * 100 for a in range(2016, 2025))))
A = list(range(2016, 2025)); t = pd.DataFrame(out, columns=["prova", "versione", "nota", *A]); t.round(2).to_csv("forex/ricerca/controllo_spese/ultimi_sei.csv", index=False)
k = (t[[2019, 2020, 2021, 2022, 2023, 2024]] > 0).all(axis=1); print("versioni", len(t), "senza anni persi 2019-2024:", int(k.sum())); print(t[k].round(1).to_string())
k4 = (t[[2021, 2022, 2023, 2024]] > 0).all(axis=1); print("senza anni persi 2021-2024:", int(k4.sum())); print(t[k4].round(1).to_string())
k1 = (t[[2019, 2020, 2021, 2022, 2023, 2024]] <= 0).sum(axis=1) == 1; print("un solo anno perso 2019-2024"); print(t[k1].round(1).to_string())
c = pd.DataFrame(cop, columns=["prova", "versione", "coppia", "operazioni", *A]); c = c[c.operazioni >= 30]; q = (c[[2019, 2020, 2021, 2022, 2023, 2024]] > 0).all(axis=1)
print("coppie da sole", len(c), "senza anni persi 2019-2024", int(q.sum()), "di cui anche 2016-2018", int((q & (c[[2016, 2017, 2018]] > 0).all(axis=1)).sum())); print(c[q].round(1).to_string()); c.round(3).to_csv("forex/ricerca/controllo_spese/ultimi_sei_coppie.csv.gz", index=False)
