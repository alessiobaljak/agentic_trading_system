"""Prova 283: z della retta che si allarga e pesi delle tre versioni. Nessun rendimento.
  python3 -m stock.ricerca.prova_283.segnale   ->  controllo scritto a mano, z per data, numero di cambi (dati/p283/segnale.csv)"""
from pathlib import Path
import numpy as np, pandas as pd

P = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p283")
PRIMA = 35          # indice della 36a data


def z_allargata(t, x):
    """z[i] = scarto dell'ultima data dalla retta su log(x) stimata con le sole date 0..i, diviso la deviazione standard (n-1) degli scarti."""
    t, y = np.asarray(t, float), np.log(np.asarray(x, float)); z = np.full(len(y), np.nan)
    for i in range(2, len(y)):
        b, a = np.polyfit(t[: i + 1], y[: i + 1], 1); e = y[: i + 1] - a - b * t[: i + 1]; s = e.std(ddof=1)
        if s > 1e-9: z[i] = e[-1] / s
    return z


def pesi(z):
    """Peso di SPY scelto a ogni data FINRA (1 prima della 36a)."""
    A, B, C, ultimo = [], [], [], 1.0
    for i, v in enumerate(z):
        if i < PRIMA:
            A.append(1.0); B.append(1.0); C.append(1.0); continue
        A.append(0.0 if v > 0 else 1.0); B.append(-0.5 if v > 0 else 1.5)
        nuovo = float(np.clip(1 - v, -0.5, 1.5))
        if abs(nuovo - ultimo) >= 0.10 - 1e-12: ultimo = nuovo
        C.append(ultimo)
    return dict(A=np.array(A), B=np.array(B), C=np.array(C))


def controllo_a_mano():
    """x = e^0, e^1, e^2, e^5 ai tempi 0..3. A mano: retta y = -0,4 + 1,6 t, scarti 0,4 -0,2 -0,8 0,6, deviazione radice(1,2/3), z = 0,948683."""
    x = np.exp([0.0, 1, 2, 5]); z = z_allargata([0, 1, 2, 3], x)
    assert abs(z[3] - 0.6 / np.sqrt(0.4)) < 1e-9 and np.isnan(z[2])
    z2 = z_allargata([0, 1, 2, 3, 4, 5], np.concatenate([x, np.exp([-7.0, 40])]))
    assert z2[3] == z[3]                     # le date dopo non cambiano la z di una data
    return float(z[3])


def serie():
    r = pd.read_csv(P / "per_data.csv", parse_dates=["data"]).sort_values("data")
    t = (r.data - r.data.iloc[0]).dt.days.to_numpy()
    d = pd.DataFrame(dict(data=r.data, x=r.media, z=z_allargata(t, r.media)))
    for k, v in pesi(d.z.to_numpy()).items(): d[k] = v
    return d


if __name__ == "__main__":
    print("controllo a mano: z =", round(controllo_a_mano(), 6))
    d = serie(); d.to_csv(P / "segnale.csv", index=False)
    r = pd.read_csv(P / "per_data.csv", parse_dates=["data"])
    u = d.iloc[PRIMA:]
    zz = z_allargata((r.data - r.data.iloc[0]).dt.days.to_numpy()[:100], r.media.to_numpy()[:100])
    assert np.allclose(zz[PRIMA:], d.z.to_numpy()[PRIMA:100])        # stessa z anche se le date successive non esistono
    print("date", len(d), "prima col segnale", u.data.iloc[0].date(), "date con segnale", len(u), "con z>0:", int((u.z > 0).sum()))
    print("cambi di peso: A", int((d.A.diff().fillna(0) != 0).sum()), "B", int((d.B.diff().fillna(0) != 0).sum()), "C", int((d.C.diff().fillna(0) != 0).sum()))
