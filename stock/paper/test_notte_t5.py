"""Paper della notte con il modello T5: prove senza rete."""
import numpy as np, pandas as pd, joblib
from stock.paper import notte_t5 as N
from stock.ricerca import aste


def _finte(r_lungo, r_corto, linea="175-T5"):
    g = pd.Timestamp("2026-12-24"); d = pd.Timestamp("2026-12-28")
    return pd.DataFrame([dict(g=g, dopo=d, linea=linea, sim=f"A{i}", lato=l, r=r, y=l * r, nspy=0.001) for l, r in ((1, r_lungo), (-1, r_corto)) for i in range(25)])


def test_riga_meta_del_conto_per_lato_e_unione():
    r = N.righe(pd.concat([_finte(.02, .01), _finte(.00, -.01, "176-T5-medie")])).set_index("linea").netto
    assert np.isclose(r["175-T5"], .015) and np.isclose(r["176-T5-medie"], -.005) and np.isclose(r["175-176-meta"], .005)


def test_niente_rendimenti_prima_dell_inizio():
    assert N.INIZIO >= pd.Timestamp("2026-12-24") and N.N == 25 and set(N.GRUPPI) == {"175-T5", "176-T5-medie"}


def test_modello_dell_anno_presente_e_con_i_25_dati():
    L = joblib.load(N.QUI / "modelli" / "t5_2026.joblib"); assert len(L) == 5 and all(m.n_features_in_ == len(N.T.F) == 25 for m in L)


def test_vigilia_di_natale_seduta_corta():
    assert pd.Timestamp("2026-12-24") in N.CORTE and pd.Timestamp("2026-12-23") not in N.CORTE


def test_fattore_non_usa_la_chiusura_di_oggi(monkeypatch):
    """Il difetto trovato dal revisore: se la barra di chiusura di oggi differisce dall'asta, la notte appena passata non deve cambiare."""
    cal = pd.date_range("2026-01-05", periods=4, freq="B"); C = pd.DataFrame({"X": [10., 10., 5., 5.]}, index=cal); raw = pd.DataFrame({"X": [20., 20., 5., 5.]}, index=cal)      # dal terzo giorno il fattore passa da 0,5 a 1
    ch = pd.DataFrame({"X": [20., 20., 5., 5.05]}, index=cal); ap = pd.DataFrame({"X": [20., 20., 10.2, 5.]}, index=cal); monkeypatch.setattr(aste, "leggi", lambda c: {"ap": ap, "ch": ch})
    A = aste.pannelli({"Open": C, "Close": C}, (), grezze=raw); assert np.isclose(A["k"]["X"].iloc[2], 2.0) and A["k"]["X"].iloc[3] == 1.0 and np.isclose(A["notte"]["X"].iloc[2], 10.2 * 2 / 20 - 1)
    ch2 = ch.copy(); ch2.iloc[3] = 9.0; monkeypatch.setattr(aste, "leggi", lambda c: {"ap": ap, "ch": ch2}); B = aste.pannelli({"Open": C, "Close": C}, (), grezze=raw); assert np.allclose(A["notte"], B["notte"], equal_nan=True)
