"""Prova 081, decimo giro: il ciclo del mese come conto: gamba prima della fine (borsa del mese) e gamba dopo la fine (dollaro del mese, borsa del mese), anno per anno, al netto delle spese."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, EM, VAL, CAL, prezzi, riga, tabella
P = prezzi(11).reindex(CAL); dol = -P[G10].mean(axis=1); spx = sg.materie("SPXUSD", 11).reindex(CAL)
mese = pd.Series(CAL.to_period("M"), index=CAL); a = mese.groupby(mese).cumcount(ascending=False).to_numpy(); da = mese.groupby(mese).cumcount().to_numpy() + 1
ult = np.where(a == 0)[0]; ult = ult if CAL[-1].day > 29 else ult[:-1]
def gamba(k0, k1, f, col, modo="segno", sc=0.02, limite=2.0):
    """Posizione dal giorno k0 (compreso) al giorno k1 (escluso) rispetto alla fine del mese, decisa al giorno k0; f = condizione o None."""
    w = pd.DataFrame(0.0, index=CAL, columns=col)
    for i, j in enumerate(ult):
        if j + k0 < 1 or j + k0 >= len(CAL): continue
        pr = ult[i - 1] if i else 0; q = min(j + k0, j)
        x = 1.0 if f is None else f.iloc[q] - f.iloc[pr]
        if not np.isfinite(x): continue
        x = np.sign(x) if modo == "segno" else np.clip(x / sc, -limite, limite); w.iloc[j + k0:min(j + k1, len(CAL))] = x / len(col)
    return w
if __name__ == "__main__":
    E3, E5, E8 = ["EUR", "GBP", "CHF"], ["EUR", "GBP", "CHF", "SEK", "NOK"], ["EUR", "GBP", "CHF", "PLN", "HUF", "CZK"]; R = []
    for n, c in (("e3", E3), ("e5", E5), ("e8", E8), ("g10", G10)):
        for k0 in (-3, -2, -1): R.append(riga(f"prima {k0}..0 borsa segno {n}", gamba(k0, 0, spx, c)))
        R.append(riga(f"prima -2..0 borsa grandezza {n}", gamba(-2, 0, spx, c, "g")))
        R.append(riga(f"prima -2..0 sempre {n}", gamba(-2, 0, None, c)))
        for k0, k1 in ((0, 2), (0, 5), (0, 7)): R.append(riga(f"dopo {k0}..{k1} contro borsa {n}", -gamba(k0, k1, spx, c)))
        for k0, k1 in ((0, 2), (0, 5), (1, 4), (1, 6), (1, 7), (2, 5), (0, 7), (1, 9)): R.append(riga(f"dopo {k0}..{k1} contro dollaro {n}", gamba(k0, k1, dol, c)))
        R.append(riga(f"dopo 1..6 contro dollaro grandezza {n}", gamba(1, 6, dol, c, "g", .01)))
        for k0, k1 in ((3, 6), (6, 9), (9, 12)): R.append(riga(f"mezzo {k0}..{k1} contro dollaro {n}", gamba(k0, k1, dol, c)))
    print(tabella(R))
