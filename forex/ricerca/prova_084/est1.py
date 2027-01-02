"""Zloty, fiorino e corona ceca sul motore intero: contro il movimento fatto a Europa chiusa, entrata alle 3 di New York, coperto con l'euro o con il dollaro; da solo e accanto alla ricetta 1."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.motore84 import PASSI_ORA, a_ora, conto, mercato, tempo
from forex.ricerca.prova_084.prova_motore import scheda
from forex.ricerca.prova_084.ricette import QUI
from forex.ricerca.prova_084.segnale84 import passi

EST = {"PLN": "USDPLN", "HUF": "USDHUF", "CZK": "USDCZK", "ZAR": "USDZAR", "SEK": "USDSEK", "NOK": "USDNOK"}


def punti_est(val, ora=3, chiude=12, riferimento="media"):
    ny = tempo()[0].tz_localize("UTC").tz_convert("America/New_York"); h = np.asarray(ny.hour); fuori = ((h >= chiude) | (h < ora)).astype(float); d = np.stack([-np.clip(np.nan_to_num(np.diff(mercato(EST[v])[1], prepend=np.nan)), -.04, .04) for v in val], 1); s = passi(); rif = s.sum(1, keepdims=True) / 8 if riferimento == "media" else s[:, :1]
    i = a_ora(ora); k = np.maximum(i, 24 * PASSI_ORA); cs = np.cumsum((d - rif) * fuori[:, None], 0); m = cs[k] - cs[k - 24 * PASSI_ORA]; m[i < 0] = 0; z = m / np.sqrt(pd.DataFrame(m ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy()); x = np.stack([np.where(i >= 0, mercato(EST[v])[1][np.maximum(i, 0)], np.nan) for v in val], 1); vol = np.sqrt((pd.DataFrame(x).ffill().diff() ** 2).rolling(60, min_periods=20).mean().shift(1)).to_numpy(); return -np.nan_to_num(z), vol


if __name__ == "__main__":
    uno = pd.read_csv(QUI / "serie_ricetta_1.csv", index_col=0, parse_dates=True)["netto"]
    for val in (["PLN", "HUF", "CZK"], ["ZAR"], ["SEK", "NOK"]):
        for rif in ("media", "euro"):
            z, vol = punti_est(val, riferimento=rif)
            for so in (1.5, 2, 2.5):
                s = np.where(np.abs(z) > so, np.sign(z) * np.minimum(np.abs(z), 3), 0); s = pd.DataFrame(s).rolling(2, min_periods=1).mean().to_numpy(); x = np.clip(np.nan_to_num(s * .0125 / vol / np.sqrt(3)), -1.5, 1.5)
                for cop in ("dollaro", "euro"):
                    if cop == "euro": xx, vv = np.c_[x, -x.sum(1)], val + ["EUR"]
                    else: xx, vv = x, val
                    r = conto(xx, vv, 3, 5.0); q = scheda(f"{'+'.join(val)} {rif} z>{so} coperto {cop}", r); u = uno + q; print("      legame con la 1:", round(float(np.corrcoef(uno, q)[0, 1]), 2), "insieme t:", round(float(u.mean() / u.std() * np.sqrt(len(u))), 2), "contro", round(float(uno.mean() / uno.std() * np.sqrt(len(uno))), 2))
