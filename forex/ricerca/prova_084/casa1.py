"""Casa e fuori casa: i movimenti di una valuta quando il suo mercato è chiuso tornano indietro, quelli nelle sue ore continuano? Ora per ora, per gruppi, e in aggiunta alla ricetta 1."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *
from forex.ricerca.prova_084.rischio1 import tre_voti

CASA = {"EUR": (2, 12), "GBP": (3, 12), "AUD": (17, 2), "NZD": (16, 0), "JPY": (19, 3), "CHF": (2, 12), "CAD": (7, 17)}


def dentro_casa(h): return np.stack([((h >= a) & (h < c)) if a < c else ((h >= a) | (h < c)) for a, c in CASA.values()], 1)


def mossa2(b, W, ore):
    """come mossa ma con un peso diverso per valuta; prima si toglie la media delle otto in ogni passo."""
    d = b.DR - b.DR.sum(1, keepdims=True) / 8; cs = np.cumsum(d * W, 0); k = np.maximum(b.k, 12 * ore); m = cs[k] - cs[k - 12 * ore]; m[~b.ok] = 0; return m


if __name__ == "__main__":
    b7 = Banco(P7); w = np.nan_to_num(tre_voti()); h = np.asarray(loc.hour + loc.minute / 60); R = np.nan_to_num(np.clip(b7.R / b7.vol, -5, 5)); R = R; tt = lambda x: round(float(x.mean() / x.std() * np.sqrt(len(x))), 1); H = dentro_casa(h); p = segnale(b7, (h >= 15) & (h < 17), 48); z3 = (segnale(b7, w, 48) + segnale(b7, w, 72)) / 2; u = z3 + .5 * p; u[:, [2, 3]] = p[:, [2, 3]]; scrivi("ricetta 1 (banco)", b7.conto(u, 1))
    for nome, W in {"fuori casa": ~H, "in casa": H, "fuori casa e poco liquido": ~H * w[:, None], "in casa e poco liquido": H * w[:, None], "fuori casa, resto": ~H * (1 - w)[:, None], "fuori casa 20-2": ~H * ((h >= 20) | (h < 2))[:, None], "in casa 20-2": H * ((h >= 20) | (h < 2))[:, None], "fuori casa 12-15": ~H * ((h >= 12) & (h < 15))[:, None], "fuori casa 15-20": ~H * ((h >= 15) & (h < 20))[:, None]}.items():
        for o in (48, 72): z = -b7.zeta(mossa2(b7, W, o), 3); r = b7.conto(z, 1); m = misura(r[0]); print(f"contro: {nome:28s} {o}h t lordo {tt((z * R)[60:].sum(1)):5.1f} netto {m['t']:5.2f} anni", [tt((z * R).sum(1)[ANNI == a]) for a in range(2016, 2021)], "per valuta", [tt((z * R)[60:, i]) for i in range(7)], "| con ricetta 1:", misura(b7.conto(u + .4 * z, 1)[0])["t"], misura(b7.conto(u - .4 * z, 1)[0])["t"])
