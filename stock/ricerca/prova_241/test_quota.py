"""La quota di Kelly non usa operazioni non ancora chiuse né prezzi futuri."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_238 import motore as M
from stock.ricerca.prova_241.prova import quota, regola_b, regola_c


def test_quota_non_guarda_avanti():
    d = M.dati("SPY")
    rng = np.random.default_rng(241)
    for reg in (regola_b, regola_c):
        q, ing = quota(d, reg)
        for taglio in (3000, 5900, 6600, 7700):
            d2 = d.copy()
            k = rng.uniform(0.5, 1.5, len(d) - taglio)
            for col in ("Open", "Close", "Adj Close", "AO"):
                d2.iloc[taglio:, d2.columns.get_loc(col)] *= k
            q2, _ = quota(d2, reg)
            pd.testing.assert_series_equal(q.iloc[:taglio], q2.iloc[:taglio])
        # ogni ingresso conta solo le uscite eseguite entro il giorno della decisione
        ops = M.operazioni(d, M.voluta_da(reg(d["Close"])))
        for r in ing.itertuples():
            assert r.operazioni_chiuse == int((ops.uscita <= r.decisione).sum())
            assert (r.quota == 0) if r.operazioni_chiuse < 20 else (0 <= r.quota <= 0.5)
