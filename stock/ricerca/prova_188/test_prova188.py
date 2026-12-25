"""Prove del codice della 188 su dati inventati (non leggono dati di mercato, salvo l'elenco delle rettifiche)."""
from types import SimpleNamespace
import numpy as np, pandas as pd
from stock.ricerca.prova_188 import conto as C, prova as P


def mercato(T, To=None, ultimo=None, tipo=None, giu=None):
    g, n = T.shape; cal = pd.bdate_range("2019-01-01", periods=g); fin = np.isfinite(T)
    u = np.where(fin.any(0), g - 1 - np.argmax(fin[::-1], axis=0), -1) if ultimo is None else ultimo
    return SimpleNamespace(T=T, To=T.copy() if To is None else To, cal=cal, da=0, giorni=cal[1:], cont=pd.Series(0.0, index=cal[1:]), spy=pd.Series(0.0, index=cal[1:]), ultimo=u, tipo=np.zeros(n, int) if tipo is None else tipo,
                           giu=np.zeros(T.shape) if giu is None else giu, tasso=np.full(T.shape, C.SCARTO_ALTRI), diff_barra=np.zeros(T.shape), cols=np.array([f"S{i}" for i in range(n)]), ch=T, P1=T)


def previsioni(g, n): return np.tile(np.arange(n, 0, -1.0), (g, 1))          # S0 il migliore, S(n-1) il peggiore


def test_titoli_fermi_nessuna_spesa_dopo_l_entrata():
    M = mercato(np.full((4, 60), 100.0)); x = C.simula(M, previsioni(4, 60), 25, mult=0.0); assert np.allclose(x, 0)
    y = C.simula(M, previsioni(4, 60), 100); assert y.iloc[0] < 0; assert np.allclose(y.iloc[1:], -C.Q.PRESTITO / 360 * np.array([(M.cal[i] - M.cal[i - 1]).days for i in (2, 3)]) * .5, atol=1e-5)


def test_guadagno_di_un_comprato_e_di_un_venduto():
    T = np.full((3, 60), 100.0); T[1:, 0] = 110.0; T[1:, 59] = 90.0; x = C.simula(mercato(T), previsioni(3, 60), 25, mult=0.0); assert np.isclose(x.iloc[0], .02 * .1 + .02 * .1)


def test_uscita_penalizzata_e_fusione_in_contanti():
    T = np.full((4, 60), 100.0); T[2:, 0] = np.nan; T[2:, 59] = np.nan; p = previsioni(4, 60)
    assert np.isclose(C.simula(mercato(T), p, 25, mult=0.0).iloc[1], -.02 * .30)          # -30% solo sul comprato, 0 sul venduto
    M = mercato(T, tipo=np.r_[1, np.zeros(58, int), 0]); assert np.isclose(C.simula(M, p, 25, mult=0.0).iloc[1], 0.0)


def test_sospensione_il_rendimento_si_conta_al_ritorno():
    T = np.full((4, 60), 100.0); T[1, 0] = np.nan; T[2:, 0] = 80.0; x = C.simula(mercato(T), previsioni(4, 60), 25, mult=0.0); assert np.isclose(x.iloc[0], 0) and np.isclose(x.iloc[1], -.02 * .2)


def test_cuscinetto_e_divieto_dei_corti():
    T = np.full((3, 300), 100.0); p = previsioni(3, 300); p[1, 0] = p[1, 80] + .5          # S0 scende al posto 80: resta con il cuscinetto, esce senza
    for soglia, scambi in ((100, 0), (25, 2)):
        _, d, _ = C.simula(mercato(T), p, soglia, registro=True); assert d["entrate"] >= 50 + (scambi > 0)
    giu = np.zeros((3, 300)); giu[:, 299] = -.10; M = mercato(T, giu=giu); _, d, _ = C.simula(M, previsioni(3, 300), 25, registro=True); assert d["entrate"] == 50


def test_rimescola_resta_nel_giorno_e_nel_gruppo():
    Z = pd.DataFrame({"g": pd.to_datetime(["2020-01-02"] * 6 + ["2020-01-03"] * 6), "gr": [500] * 3 + [1500] * 3 + [500] * 3 + [1500] * 3}); p = np.arange(12.0); r = C.rimescola(Z, p, 1001)
    for k in Z.groupby(["g", "gr"]).indices.values(): assert sorted(r[k]) == sorted(p[k])


def test_rettifica_anche_per_le_colonne_delle_societa_uscite():
    s = ["RTX", "RTX~1", "AAA"]; cal = pd.bdate_range("2020-03-30", "2020-04-09"); T = pd.DataFrame(100.0, index=cal, columns=s); T.loc["2020-04-03":, s] = 30.0
    Tc, Ta = P.rettifica(T, T.copy()); passo = Tc.loc["2020-04-03"] / Tc.loc["2020-04-02"]; assert np.allclose(passo.to_numpy(), [1, 1, .3])


def test_semi():
    assert list(P.semi_di("H1")) == [1, 2, 3, 4, 5] and list(P.semi_di("H1g5")) == [26, 27, 28, 29, 30]
