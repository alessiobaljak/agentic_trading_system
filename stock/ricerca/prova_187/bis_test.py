"""Prova 187 bis: controlli piccoli. python3 -m pytest stock/ricerca/prova_187/bis_test.py -q"""
import numpy as np, pandas as pd, pytest
from stock.ricerca.prova_187 import bis_gemelli as B, bis_prova as BP

FATTI = (BP.D / "tav_completo.parquet").exists()


def test_venti_piu_simili_a_pari_merito_il_numero_piu_basso():
    n = 30; C = np.zeros((n, n)); C[0, 25] = .9; C[0, 0] = 1
    j = B.scegli(C, np.arange(n)[::-1].copy())[0]                       # i numeri di società sono al contrario degli indici
    assert len(j) == 20 and 0 not in j and j[0] == 25 and list(j[1:4]) == [29, 28, 27]


def test_media_gemelli_salta_chi_non_ha_il_dato():
    V = np.array([[1.0, np.nan, 3.0]]); A = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], "float32")
    m, n = BP.media_gemelli(V, A); assert n.tolist() == [[1, 2, 1]] and m.tolist() == [[3, 2, 1]]


def test_conto_mensile_spese_e_pesi():
    cal = pd.date_range("2020-01-01", periods=3); rend = np.zeros((3, 100)); rend[1:] = .01; spy = np.array([0, .02, 0.0])
    r, _ = BP.simula(cal, {0: np.arange(100)}, rend, spy, {0: np.full(100, .001)})
    spese = .5 * .001 + .5 * BP.COMM_SPY
    assert r.iloc[0] == pytest.approx((1 - spese) * (1 + .5 * .01 + .5 * .02) - 1)
    assert len(r) == 2


@pytest.mark.skipif(not FATTI, reason="tavole non calcolate")
def test_colonne_di_una_riga_rifatte_a_mano():
    """JPMorgan, 16 marzo 2020, elenco completo: movimento di oggi dei 20 gemelli della lista di febbraio."""
    Z = pd.read_parquet(BP.D / "tav_completo.parquet", columns=["g", "sim", "own_oggi", "gm_oggi", "gm_scarto", "gm_som"], filters=[("g", "==", pd.Timestamp("2020-03-16"))])
    E = pd.read_parquet(BP.F / "bis_gemelli_completo.parquet").query("mese == '2020-02' and cik == 19617"); assert len(E) == 20
    from stock.ricerca.prova_184 import prova as P
    Z = Z.reset_index(drop=True); Z["cik"] = P.legame(Z); per = Z[Z.cik >= 0].groupby("cik").own_oggi.mean(); v = per.reindex(E.gemello).dropna(); r = Z[Z.sim == "JPM"].iloc[0]
    assert len(v) >= 5 and r.gm_oggi == pytest.approx(v.mean(), abs=1e-6) and r.gm_scarto == pytest.approx(r.own_oggi - v.mean(), abs=1e-6)
    assert r.gm_som == pytest.approx(E.coseno.mean(), abs=1e-6)
