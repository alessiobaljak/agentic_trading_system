import numpy as np, pandas as pd
from stock.ricerca.prova_204 import prova as P


def _R(n=600, seme=1):
    r = np.random.default_rng(seme); i = pd.bdate_range("2010-01-01", periods=n); s = r.normal(0, .01, n); return pd.DataFrame({"SPY": s, "IEF": -.3 * s + r.normal(0, .002, n), "TLT": 0.0, "GLD": 0.0}, index=i)


def test_la_scelta_non_usa_il_giorno_stesso_ne_il_futuro():
    R = _R(); S = P.scelte(R); g = S.index[5]; Q = R.copy(); Q.loc[Q.index >= g, "IEF"] = Q.SPY[Q.index >= g]; assert P.scelte(Q)[g] == S[g] and S.all()


def test_conto_senza_niente_sopra_e_lo_spy_meno_l_acquisto():
    R = _R(); S = P.scelte(R); x = P.conto(R, S, 1.0, 0.0, "IEF", pd.Series(.0675, index=R.index)); y = R.SPY.reindex(x.index); assert np.allclose(x.iloc[1:], y.iloc[1:]) and np.isclose(x.iloc[0], y.iloc[0] - P.COSTO)


def test_il_debito_si_paga():
    R = _R() * 0; S = pd.Series(True, index=P.scelte(_R()).index); x = P.conto(R, S, 1.0, 1.0, "IEF", pd.Series(.0675, index=R.index)); anni = (x.index[-1] - S.index[0]).days / 360; assert abs((1 + x).prod() - (1 - .0675 * anni)) < .012
