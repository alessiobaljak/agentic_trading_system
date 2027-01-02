"""Prova 081, undicesimo giro: la gamba dopo la fine del mese. Ogni valuta contro il suo mese, dollaro comune, borsa, misti; profilo giorno per giorno della ripresa; legame fra le gambe; ore."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, EM, VAL, CAL, prezzi, riga, tabella, prova
from forex.ricerca.prova_081.esplora_10 import gamba, ult, dol, spx, P, mese
E3, E6, EE = ["EUR", "GBP", "CHF"], ["EUR", "GBP", "CHF", "PLN", "HUF", "CZK"], ["PLN", "HUF", "CZK"]; R = []
def propria(k0, k1, col, relativa=False, passo=1, modo="segno"):
    """Contro il movimento del mese di ogni valuta (o solo della parte sua, tolta la media)."""
    w = pd.DataFrame(0.0, index=CAL, columns=col)
    for i, j in enumerate(ult):
        if i == 0 or j + k0 >= len(CAL): continue
        x = P[G10 + [c for c in col if c not in G10]].iloc[j] - P[G10 + [c for c in col if c not in G10]].iloc[ult[i - passo] if i >= passo else 0]
        if relativa: x = x - x[G10].mean()
        x = x[col]; w.iloc[j + k0:min(j + k1, len(CAL))] = (-np.sign(x) / len(col)).to_numpy() if modo == "segno" else (-np.clip(x / .02, -2, 2) / len(col)).to_numpy()
    return w
for n, c in (("g10", G10), ("e6", E6), ("tutte", VAL), ("em", EM)):
    for k0, k1 in ((1, 6), (0, 7)):
        R.append(riga(f"propria {k0}..{k1} {n}", propria(k0, k1, c))); R.append(riga(f"propria relativa {k0}..{k1} {n}", propria(k0, k1, c, True))); R.append(riga(f"propria relativa grandezza {k0}..{k1} {n}", propria(k0, k1, c, True, modo="g")))
for p in (2, 3): R.append(riga(f"propria 1..6 ultimi {p} mesi g10", propria(1, 6, G10, passo=p)))
a = gamba(-2, 0, spx, E3); b = gamba(1, 6, dol, E3); c = gamba(0, 1, spx, E3); d = gamba(1, 6, spx, E3); b0 = gamba(0, 6, dol, E3); d0 = gamba(0, 6, spx, E3)
for n, w in (("prima + dopo dollaro", a + b), ("prima + 0..1 contro borsa + dopo dollaro", a - c + b), ("prima + dopo mezzo dollaro mezzo borsa", a - c + (b - d) / 2), ("dopo mezzo e mezzo", (b - d) / 2), ("dopo mezzo e mezzo da 0", (b0 - d0) / 2), ("dopo somma con segno", np.sign(b - d) / 3)): R.append(riga(n + " e3", w))
print(tabella(R))
x, y = prova(a), prova(b); m = lambda s: (1 + s).groupby(mese).prod() - 1
print("legame fra gambe, mesi:", round(np.corrcoef(m(x), m(y).shift(-1).fillna(0))[0, 1], 2), "stesso mese di calendario", round(np.corrcoef(m(x), m(y))[0, 1], 2))
# profilo di un giorno della ripresa per valute europee
for nome, f, seg in (("contro dollaro", dol, 1), ("contro borsa", spx, -1)):
    r = [];
    for k in range(-5, 16):
        v = []
        for i, j in enumerate(ult):
            if i == 0 or j + k + 1 >= len(CAL): continue
            s = np.sign(f.iloc[j + min(k, 0)] - f.iloc[ult[i - 1]]); v.append(seg * s * 1e4 * (P[E3].iloc[j + k + 1] - P[E3].iloc[j + k]).mean())
        r.append((k, np.mean(v), np.mean(v) / np.std(v) * np.sqrt(len(v))))
    print(nome); print(pd.DataFrame(r, columns=["k", "media", "t"]).set_index("k").T.round(1).to_string())
