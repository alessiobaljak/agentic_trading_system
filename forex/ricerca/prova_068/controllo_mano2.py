"""Prova 068: controllo a mano di un obiettivo e di un'uscita oltre le 17:00 (interessi)."""
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_068.motore import carica
from forex.ricerca.prova_068.operazioni import cambio, segnali_di, operazioni
from forex.ricerca.prova_068.controllo_mano import a_mano, confronta

rng = np.random.default_rng(680); cal = dati.calendario()
while True:
    g = cal[rng.integers(len(cal))]; m = a_mano("GBPUSD", g)
    k = [i for i, a in enumerate(m) if a["motivo"] == "obiettivo"]
    if k: confronta("GBPUSD", g, k[0]); break
for c in ("EURHUF", "USDHUF", "USDTRY", "EURTRY"):
    P = carica(c); S, _ = segnali_di(P, "A"); df, _, _ = operazioni(c, P, cambio(c), S, "netto")
    y = df[df.notte_pos + df.notte_neg != 0]
    if len(y):
        a = y.iloc[rng.integers(len(y))]; g = pd.Timestamp(int(a.giorno), unit="D"); m = a_mano(c, g)
        q = [i for i, b in enumerate(m) if b["uscita"].date() != g.date() or b["uscita"].hour >= 17]
        confronta(c, g, q[0])
        lato = m[q[0]]["lato"]; t = spese.tassi().loc[g]; marg = max(spese.MARGINE.get(c[:3], .0075), spese.MARGINE.get(c[3:], .0075))
        giorni = pd.date_range(g, (m[q[0]]["uscita"] + pd.Timedelta("7h")).normalize() - pd.Timedelta("1D"))
        notti = sum((3 if d.dayofweek == 2 else 1) * (d.dayofweek < 5) for d in giorni)
        print(f"interessi a mano {notti * (lato * (t[c[:3]] - t[c[3:]]) - marg) / 360:.3e} motore {a.notte_pos + a.notte_neg:.3e} tassi {t[c[:3]]:.4f}/{t[c[3:]]:.4f} notti {notti} uscite oltre le 17 nella coppia {len(y)}")
        break
