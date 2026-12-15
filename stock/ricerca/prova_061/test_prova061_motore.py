"""Test della prova 61: finestra senza il futuro, ordine all'apertura del giorno dopo, costi del corto, tetto 1,5, SPY non scambiato."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_061 import prova as P

IDX = pd.bdate_range("2015-01-01", periods=700)
CL = P.CLASSI


def prezzi(seed=1, drift=0.0004):
    rng = np.random.default_rng(seed)
    return pd.DataFrame({c: 100 * np.cumprod(1 + drift + 0.01 * rng.standard_normal(len(IDX))) for c in CL}, index=IDX)


def fondi_da(adj, aperture=None):
    out = {}
    for c in CL:
        a = adj[c]
        out[c] = pd.DataFrame({"AdjClose": a, "AdjOpen": (a.shift(1) if aperture is None else aperture[c]).bfill()})
    return out


def test_finestra_senza_il_futuro():
    adj = prezzi()
    v = P.VARIANTI[1]
    t = P.fine_mese(IDX)
    b1 = P.bersagli(adj, v, t)
    adj2 = adj.copy()
    cut = t[len(t) // 2]
    adj2.loc[adj2.index > cut] *= 3.0           # cambio tutto cio' che viene dopo il giorno di decisione
    b2 = P.bersagli(adj2, v, t)
    comuni = b1.index[b1.index <= cut]
    assert len(comuni) > 0 and np.allclose(b1.loc[comuni], b2.loc[comuni])


def test_ordine_all_apertura_del_giorno_dopo():
    adj = prezzi()
    t = P.fine_mese(IDX)
    od = P.ordini(P.bersagli(adj, P.VARIANTI[1], t))
    tm = od.index[3]
    ap = adj.copy()
    df, contr, pos = P.simula(fondi_da(adj, ap), od, IDX, pd.Series(0.0, index=pd.date_range("2014-01-01", "2018-01-01")))
    i = IDX.get_loc(tm)
    assert (pos.iloc[i] == od.iloc[2]).all()                        # nel giorno della decisione vale ancora la posizione di prima
    assert (pos.iloc[i + 1] == od.loc[tm]).all()                  # effettiva dalla seduta dopo la decisione
    assert np.isclose(df["rotazione"].iloc[i], 0.0)                 # nessuno scambio nel giorno della decisione
    # lo scambio e' pagato nel giorno dopo la decisione, mai nel giorno della decisione
    assert np.isclose(df["rotazione"].iloc[i + 1], (od.iloc[3] - od.iloc[2]).abs().sum())


def test_corto_paga_prestito_titoli_e_nessun_interesse():
    adj = pd.DataFrame(100.0, index=IDX, columns=CL)             # prezzi fermi: nessun rendimento lordo
    fondi = fondi_da(adj, aperture=adj)
    ordine = pd.DataFrame([[-0.4, 0.0, 0.0, 0.0]], index=[IDX[5]], columns=CL)
    dff = pd.Series(5.0, index=pd.date_range("2014-01-01", "2018-01-01"))
    df, _, _ = P.simula(fondi, ordine, IDX, dff)
    g = df.iloc[20]
    giorni = (IDX[20] - IDX[19]).days
    assert np.isclose(g["lordo"], 0.0)
    assert np.isclose(g["c_corto"], 0.4 * 0.003 * giorni / 365)
    assert g["c_lungo"] == 0.0                                    # niente DFF sul corto: nessun interesse sul ricavato
    assert np.isclose(df["c_scambi"].iloc[6], 0.0005 * 0.4)       # 0,05% per lato solo all'ingresso


def test_lungo_paga_dff_piu_uno():
    adj = pd.DataFrame(100.0, index=IDX, columns=CL)
    ordine = pd.DataFrame([[0.0, 0.5, 0.0, 0.0]], index=[IDX[5]], columns=CL)
    dff = pd.Series(5.0, index=pd.date_range("2014-01-01", "2018-01-01"))
    df, _, _ = P.simula(fondi_da(adj, adj), ordine, IDX, dff)
    giorni = (IDX[20] - IDX[19]).days
    assert np.isclose(df["c_lungo"].iloc[20], 0.5 * (0.05 + 0.01) * giorni / 365)
    assert df["c_corto"].iloc[20] == 0.0


def test_somma_mai_sopra_1_5():
    p = pd.Series([0.5, -0.5, 0.5, -0.5], index=CL)
    assert np.isclose(P.limita(p).abs().sum(), 1.5)
    adj = prezzi(drift=0.002)
    for r in (0.04, 0.08):
        v = dict(P.VARIANTI[5], r=r)
        b = P.bersagli(adj, v, P.fine_mese(IDX))
        assert (b.abs().sum(axis=1) <= 1.5 + 1e-9).all()
        od = P.ordini(b)
        assert (od.abs().sum(axis=1) <= 1.5 + 1e-9).all() and (od.abs() <= 0.5 + 1e-9).all().all()


def test_soglia_di_cambio():
    bers = pd.DataFrame([[0.30, 0.20, 0.0, 0.0], [0.35, 0.20, 0.0, 0.0], [0.45, -0.05, 0.0, 0.0]], index=pd.to_datetime(["2020-01-31", "2020-02-28", "2020-03-31"]), columns=CL)
    od = P.ordini(bers)
    assert od.iloc[1]["TLT"] == 0.30                              # +0,05: sotto soglia, resta
    assert od.iloc[2]["TLT"] == 0.45                              # +0,15 dal 0,30: cambia
    assert od.iloc[2]["GLD"] == -0.05                             # il segno cambia: cambia anche sotto 0,10


def test_solo_lunghe_non_ha_corti():
    adj = prezzi(drift=-0.0005)
    b = P.bersagli(adj, P.VARIANTI[4], P.fine_mese(IDX))
    assert (b >= 0).all().all()


def test_lo_spy_non_e_scambiato():
    import inspect
    src = inspect.getsource(P.simula)
    assert "SPY" not in src                                       # la gamba non tocca lo SPY: nessun costo, nessuna posizione
    assert P.VARIANTI[1]["L"] == [252] and P.VARIANTI[3]["L"] == [21, 63, 252]
