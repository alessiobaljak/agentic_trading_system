"""Controlli sul guadagno: prezzi dell'intermediario svizzero al posto dei nostri, entrata ritardata, differenza vera alle 19 contro la tabella."""
import numpy as np, pandas as pd
from forex.ricerca import offerte, spese
from forex.ricerca.prova_084.valute7 import *

if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); w = morb(comp("EURUSD")); z = segnale(b7, w)[:, COL]; i0 = idx(19); ok = np.isfinite(i0); k = np.where(ok, i0, 0).astype(int); t = G[k]
    for n in ("EURUSD", "GBPUSD", "USDJPY"):
        d = offerte.minuti(n); i = d.index.as_unit("ns").asi8; q = np.searchsorted(i, t.as_unit("ns").asi8 + 60_000_000_000); q = np.minimum(q, len(i) - 1); va = ok & (np.abs(i[q] - t.as_unit("ns").asi8) < 400_000_000_000); dm = np.where(va, d["dm"].to_numpy()[q], np.nan); tab = spese.differenza(n, t) - spese.RICARICO
        m = np.log(np.where(va, (d["c"].to_numpy()[q] + d["ac"].to_numpy()[q]) / 2, np.nan)); nos = np.where(ok, E[k, TUTTE.index(n)], np.nan); r1 = pd.Series(m).ffill().diff().shift(-1).to_numpy(); r2 = pd.Series(nos).ffill().diff().shift(-1).to_numpy(); s = z[:, P5.index({"EURUSD": "EUR", "GBPUSD": "GBP", "USDJPY": "JPY"}[n])] * (-1 if n == "USDJPY" else 1); f = lambda r: round(1e4 * np.nansum(s * r) / np.nansum(np.abs(s)), 2)
        print(n, "differenza vera media pb", [round(1e4 * np.nanmean(dm[ANNI == a]), 2) for a in range(2016, 2021)], "tabella", [round(1e4 * tab[ANNI == a].mean(), 2) for a in range(2016, 2021)], "guadagno lordo pb: svizzero", f(r1), "nostro", f(r2), "legame", round(np.corrcoef(np.nan_to_num(r1), np.nan_to_num(r2))[0, 1], 4))
    print("entrata dopo, segnale delle 19:"); J = b5.J
    for en in (19, 19.25, 19.5, 20, 21, 22, 1, 3, 4, 8): bb = Banco(P5, en=en); scrivi(f"  entra alle {en}", bb.conto(z, 1))
