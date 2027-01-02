"""«Comprare i crolli» (348 C, nel paper): che cosa cambia con il capitale. Conto FISSO a K (posizioni sempre 10% di K), 2021-2024, 2 gennaio 2027.

La copertura si fa vendendo Bitcoin a passi di 0,001 e mai sotto 50 USDT: conta il prezzo del Bitcoin. Si prova col passo che vale in dollari quanto vale a un
prezzo scelto (46.843 oggi; 30.000, 60.000, 80.000, 101.000), con la regola del paper: sotto il minimo si salta la sola copertura.
Uso, dentro la copia preparata da `capitale_2027-01-02.py`: cd <cartella>/c1000 && CAP_K=1000 PYTHONPATH=. python3 <repository>/audits/repro/capitale_crolli_2027-01-02.py <uscita.json>"""
import json
import os
import sys

import numpy as np
import pandas as pd

from research.programma7 import trecentoquarantottesima as m
from research.src import vault

pan = vault.pannello_sviluppo()
u = json.loads((m.RIS / "universo.json").read_text())
filtri = json.loads((m.RIS.parent / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json").read_text())["vero"]
dati = {}
m.calcola("C", False, pan, u, filtri, raccolta=dati)
idx = np.arange(m.G0, m.G0 + 2000)
out = {}


def conto(nome, k, prezzo, esatta=False):
    os.environ["CAP_OGGI"] = str(prezzo)
    E, ops, saltate = m.portafoglio(dati["cand"], dati["funding"], filtri, m.N, False, capitale=float(k), solo_copertura=True, fisso=0.10 * k, esatta=esatta)
    E = np.asarray(E, float)
    E = E[np.isfinite(E)]
    g = np.diff(E) / k                                               # guadagno del giorno sul conto fisso
    n = len(g) // 7 * 7
    w = g[:n].reshape(-1, 7).sum(axis=1)
    c = np.r_[0.0, np.cumsum(g)]
    d = pd.DataFrame(ops)
    d["anno"] = pd.to_datetime((d.t // m.M5 + m.G0) * 86400, unit="s").dt.year
    d["netto_k"] = d.netto / k
    r = {"anno": float(g.sum() / len(g) * 365), "sharpe": float(w.mean() / w.std() * 52 ** 0.5), "discesa_punti": float((c - np.maximum.accumulate(c)).min()),
         "anni": {int(a): float(x) for a, x in d.groupby("anno").netto_k.sum().items()}, "operazioni": len(d), "coperta": float((d.qb * d.pb0 / (d.q * d.L)).mean()),
         "senza_copertura": float((d.qb == 0).mean()), "saltate_minimi": int(saltate["minimi"])}
    out[nome] = r
    print(nome, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in r.items()}, flush=True)


conto("senza passi", 100000, 46843, esatta=True)
for prezzo in (30000, 46843, 60000, 80000, 101000):
    for k in (300, 500, 750, 900, 1000, 1500, 2000, 3000, 5000, 10000):
        conto(f"{k} con Bitcoin a {prezzo}", k, prezzo)
json.dump(out, open(sys.argv[1], "w"), indent=1)
