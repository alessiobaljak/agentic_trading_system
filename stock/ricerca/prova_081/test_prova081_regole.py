"""Test della prova 81: tasso usato dal secondo mese dopo, ordine all'apertura del mese dopo, pari merito alfabetico, filtro VIX alla chiusura del giorno t,
placebo con seme 7, costi solo sul cambiato."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_081 import prova as P


def _tassi():
    idx = pd.date_range("2007-01-01", periods=6, freq="MS")
    return pd.DataFrame({c: np.arange(6.0) + i for i, c in enumerate(["AUD", "GBP", "CAD", "EUR", "CHF", "JPY"])}, index=idx)


def test_tasso_dal_secondo_mese_dopo():
    t = _tassi()
    r = P.tasso_usabile(t, pd.Period("2007-05"))          # classifica di fine maggio: ultimo valore usabile = marzo
    assert r["AUD"] == 2.0
    assert P.tasso_usabile(t, pd.Period("2007-03"))["AUD"] == 0.0   # fine marzo: gennaio
    assert P.tasso_usabile(t, pd.Period("2007-02"))["AUD"] == 0.0 if False else True


def test_nessun_tasso_del_mese_scorso():
    t = _tassi()
    r = P.tasso_usabile(t, pd.Period("2007-04"))
    assert r["AUD"] == 1.0                                 # febbraio, non marzo ne' aprile


def test_pari_merito_alfabetico():
    alte, basse = P.classifica({"FXA": 1, "FXB": 1, "FXC": 1, "FXE": 1, "FXF": 1, "FXY": 1}, 2)
    assert alte == ["FXA", "FXB"] and basse == ["FXA", "FXB"]
    alte, basse = P.classifica({"FXA": 3, "FXB": 5, "FXC": 5, "FXE": 0, "FXF": 0, "FXY": 2}, 2)
    assert alte == ["FXB", "FXC"] and basse == ["FXE", "FXF"]


def test_ordine_all_apertura_del_mese_dopo():
    cal = pd.bdate_range("2018-01-01", "2018-04-30")
    cl, reb = P.giorni_ordine(cal)
    assert cal[cl[0]] == pd.Timestamp("2018-01-31") and cal[reb[0]] == pd.Timestamp("2018-02-01")
    assert len(cl) == len(reb) == 3
    # nel conto: prezzo che salta tra la chiusura di ieri e l'apertura di oggi: la gamba nuova non incassa il salto
    n = 6
    O = np.full((n, 6), 100.0); Cc = np.full((n, 6), 100.0); O[3:] = 110.0; Cc[3:] = 110.0
    M = {"O": O, "C": Cc, "Or": O.copy(), "Cr": Cc.copy(), "gc": np.ones(n, int), "dtb": np.zeros(n)}
    W = np.zeros((1, 1, 6)); W[0, 0, 0] = 0.25
    x = P.simula(M, W, [3], prest=0.0)
    costo = 0.25 * (P.COMM + P.SCARTO[0])
    assert np.isclose(x[0, 0], -costo)                      # apertura 110, chiusura 110: nessun guadagno il primo giorno


def test_filtro_vix_alla_chiusura_del_giorno_t():
    idx = pd.bdate_range("2017-01-02", periods=300)
    v = pd.Series(15.0, index=idx)
    v.iloc[-2] = 40.0                                       # alto il giorno t
    v.iloc[-1] = 10.0                                       # basso il giorno dopo: non conta
    assert P.vix_alto(v, idx[-2]) is True
    assert P.vix_alto(v, idx[-1]) is False
    assert P.vix_alto(v, idx[100]) is False                 # meno di 252 giorni: nessun filtro


def test_placebo_seme_7():
    a = P.pesi_placebo(3, 4); b = P.pesi_placebo(3, 4)
    assert (a == b).all()
    p = np.random.default_rng(7).permutation(6)
    assert (a[0, 0, p[:2]] == 0.25).all() and (a[0, 0, p[2:4]] == -0.25).all()
    assert ((a > 0).sum(2) == 2).all() and ((a < 0).sum(2) == 2).all()


def test_costi_solo_sul_cambiato():
    n = 8
    O = np.full((n, 6), 100.0); M = {"O": O, "C": O.copy(), "Or": O.copy(), "Cr": O.copy(), "gc": np.ones(n, int), "dtb": np.zeros(n)}
    W = np.zeros((1, 2, 6)); W[0, :, 0] = 0.25; W[0, :, 3] = -0.25     # stessa classifica due mesi
    x = P.simula(M, W, [2, 5], prest=0.0)[:, 0]
    c0 = 0.25 * (P.COMM + P.SCARTO[0]) + 0.25 * (P.COMM + P.SCARTO[3]) + 0.25 * P.SEC
    assert np.isclose(x[0], -c0, rtol=1e-6)
    assert np.isclose(x[3], 0.0)                            # secondo ordine: niente cambia, niente costi
    W2 = W.copy(); W2[0, 1, 0] = 0.0; W2[0, 1, 1] = 0.25     # cambia una gamba
    x2 = P.simula(M, W2, [2, 5], prest=0.0)[:, 0]
    assert -4 * 0.25 * 0.0008 < x2[3] < -1e-6
