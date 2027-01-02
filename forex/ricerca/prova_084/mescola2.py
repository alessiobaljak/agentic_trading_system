"""Le tre ricette sul banco veloce con i punti spostati di giorni a caso (200 volte), con le valute scambiate fra loro (200 volte) e con le ore spostate (solo orologio)."""
import numpy as np, pandas as pd
from forex.ricerca.esame import giorni_efficaci
from forex.ricerca.prova_084.casa1 import *

if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); w = np.nan_to_num(tre_voti()); h = np.asarray(loc.hour + loc.minute / 60); H = dentro_casa(h); tr = lambda x: x.mean() / x.std() * np.sqrt(giorni_efficaci(x)); z2 = (segnale(b7, w, 48) + segnale(b7, w, 72)) / 2; oc = z2.copy(); oc[:, [2, 3]] = 0
    casa = lambda a, c: -sum(b7.zeta(mossa2(b7, ~H * (((h - a) % 24) < (c - a))[:, None], o), 3) for o in (48, 72)) / 2; z3 = casa(15, 20); F = {"1": ((oc + z3) / 2, b7), "2": (z2[:, COL], b5), "3": (z3, b7)}; rng = np.random.default_rng(84)
    for n, (z, b) in F.items():
        vera = b.conto(z, 1)[0]; A = [b.conto(np.roll(z, int(rng.integers(20, len(z) - 20)), 0), 1) for _ in range(200)]; t = [tr(a[0]) for a in A]; an = [a[0].sum() * 20 for a in A]; lg = [tr(a[1]) for a in A]; B = [tr(b.conto(z[:, rng.permutation(z.shape[1])], 1)[0]) for _ in range(200)]
        print(f"ricetta {n}: vera t {tr(vera):.2f}, {vera.sum() * 20:.1f} punti l'anno | punti spostati di giorni: t medio {np.mean(t):.2f}, massimo {np.max(t):.2f}, punti l'anno medi {np.mean(an):.1f}, massimo {np.max(an):.1f}, t lordo medio {np.mean(lg):.2f} | valute scambiate: t medio {np.mean(B):.2f}, massimo {np.max(B):.2f}")
    print("orologio, la stessa fascia di 5 ore spostata nel giorno (fuori casa o no):", {f"{a}-{(a + 5) % 24}": round(float(tr(b7.conto(-sum(b7.zeta(mossa2(b7, np.ones_like(H) * (((h - a) % 24) < 5)[:, None], o), 3) for o in (48, 72)) / 2, 1)[0])), 1) for a in range(0, 24, 2)})
