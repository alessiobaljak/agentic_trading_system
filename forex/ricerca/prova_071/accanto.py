"""Prova 071, accanto: perdita peggiore dentro il giorno (minuto per minuto), ordini vicino alle banche centrali, verso del segnale."""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI)); sys.path.insert(0, str(QUI.parents[2]))
from forex.ricerca import dati
from motore import CHIUSURE, GIORNI, cal_e, conto, lati_gruppo
from prepara import PRINCIPALI_A
from segnale import VALUTE, COLONNE, rapporti

out = {"intraday": {}}
giri = {v: conto(lati_gruppo(v), 0.5) for v in "ABC"}
peggio = {v: (0.0, None) for v in "ABC"}
riferimento = {v: (1 + giri[v]["netto"]).cumprod().shift(1).fillna(1.0) for v in "ABC"}
for anno in range(2016, 2025):
    m = pd.concat({c: dati.minuti(c, [anno])["c"] for c in PRINCIPALI_A}, axis=1).sort_index().ffill().bfill()
    ora = m.index.as_unit("ns")
    g = (ora.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    for v in "ABC":
        stati = giri[v]["stati"]; tempi = pd.DatetimeIndex([s[0] for s in stati]).as_unit("ns")
        tagli = np.r_[ora.searchsorted(tempi), len(ora)]
        valore = np.full(len(ora), np.nan)
        for k, (t, cassa, pos) in enumerate(stati):
            a, b = tagli[k], tagli[k + 1]
            if b <= a:
                continue
            x = np.full(b - a, cassa)
            for j, p in enumerate(pos):
                if not p:
                    continue
                c = giri[v]["coppie"][j]; prezzo = m[c].to_numpy()[a:b]
                q = 1.0 if c.endswith("USD") else 1 / prezzo
                costi = (p["unita"] * p["pe"] * (p["d"] if p["lato"] > 0 else 0.0) + p["unita"] * p["pe"] * p["s"]) * q
                x = x + p["lato"] * (prezzo - p["pe"]) * p["unita"] * q - costi
            valore[a:b] = x
        rif = riferimento[v].reindex(g).to_numpy()
        d = pd.Series(valore / rif - 1, index=ora).dropna()
        if len(d) and d.min() < peggio[v][0]:
            quando = d.idxmin(); peggio[v] = (float(d.min()), str(g[ora.get_loc(quando)].date()))
    del m
out["intraday"] = peggio

# decisioni di banca centrale entro 5 minuti da un ordine
b = pd.read_csv(QUI.parent / "banche_centrali.csv")
out["colonne_banche"] = list(b.columns)
(QUI / "accanto.json").write_text(json.dumps(out, indent=1, default=str))
print(peggio); print(list(b.columns)); print(b.groupby(b.columns[0]).first().to_string())

# verso: flusso di quattro rapporti contro il movimento della valuta nelle stesse quattro settimane
t = rapporti()
for nome, (a, bb, _) in COLONNE.items():
    corr = {}
    for v in VALUTE:
        g_ = t[t.v == v].sort_values("d").set_index("d"); f = ((g_[a] - g_[bb]) / g_.open_interest_all).diff(4)
        cop = v + "USD" if v + "USD" in CHIUSURE else "USD" + v
        p = CHIUSURE[cop] if cop.startswith(v) else 1 / CHIUSURE[cop]
        r = p.reindex(g_.index, method="ffill").pct_change(4)
        corr[v] = round(float(pd.concat([f, r], axis=1).loc["2016":"2024"].corr().iloc[0, 1]), 2)
    print(nome, corr)
