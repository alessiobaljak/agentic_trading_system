"""Controlli dopo il conto (solo informazione, nessuna versione nuova): operazioni rifatte a mano dalle barre, entrata dopo la pubblicazione, peso dei lotti da 100.
Uso: python3 -m stock.ricerca.prova_300.verifica"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_300 import conto as C

QUI = Path(__file__).parent
ev = pd.read_csv(QUI / "eventi.csv", parse_dates=["giorno"])
V = {"V1": ev[ev.tema == 1], "V2": ev[ev.upload >= 2]}; V["V3"] = C.v3(V["V1"])
ops = {n: pd.read_csv(QUI / f"operazioni_{n}.csv", parse_dates=["entrata", "uscita"]) for n in V}
cols = set(ev.col)
b = pd.read_parquet(C.DATI / "barre_complete.parquet", columns=["col", "data", "c_a", "dollari"], filters=[("col", "in", sorted(cols))])
b = b[b.dollari > 0].set_index(["col", "data"]).c_a.sort_index()
D = C.Dati(cols); out = {}
for n, o in ops.items():
    mio = []
    for r in o.itertuples():
        s = b.loc[r.col]
        mio.append(float(s[:r.uscita].iloc[-1]) / float(s[:r.entrata].iloc[-1]) - 1)
    diff = np.abs(np.array(mio) - o.titolo.to_numpy())
    prima = []
    for r in o.itertuples():
        g = V[n].giorno[(V[n].col == r.col) & (V[n].giorno < r.entrata)]
        k = D.K.searchsorted(g.max(), side="right") if len(g) else -1
        prima.append(len(g) > 0 and D.K[k] == r.entrata)
    sedute = D.K.searchsorted(o.uscita) - D.K.searchsorted(o.entrata)
    D2 = D.difficili; D.difficili = set(); x = C.gira(D, C.segnali(D, V[n])).iloc[1:]; D.difficili = D2
    netto = o.iwm - o.titolo; per_mese = netto.groupby(o.entrata.dt.to_period("M")).mean()
    out[n] = dict(operazioni=len(o), diverse_oltre_un_millesimo=int((diff > 0.001).sum()), diff_max=float(diff.max()), entrata_giusta=int(sum(prima)),
                  uscite_a_50=int((sedute == 50).sum()), titolo_medio=float(o.titolo.mean()), iwm_medio=float(o.iwm.mean()), iwm_meno_titolo=float(netto.mean()),
                  t_per_mese=float(per_mese.mean() / per_mese.std() * np.sqrt(len(per_mese))),
                  senza_lotti=C.riga(x, D.spy.iloc[1:]))
(QUI / "verifica.json").write_text(json.dumps(out, indent=1))
for n, v in out.items():
    print(n, {k: (round(a, 4) if isinstance(a, float) else a) for k, a in v.items() if k != "senza_lotti"}, "senza lotti annuo", round(v["senza_lotti"]["annuo"], 4), "discesa", round(v["senza_lotti"]["discesa"], 3))
