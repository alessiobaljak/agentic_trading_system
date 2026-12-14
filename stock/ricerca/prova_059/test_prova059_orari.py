"""Prova 59: beta e deviazione senza il giorno t; uscita all'Open di t+1; copertura SPY di segno opposto a somma beta*p; pesi lordi mai sopra 1."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_059 import prova as p


def _dati(n=200, seed=3):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2020-01-01", periods=n)
    m = pd.Series(rng.normal(0, 0.01, n), index=idx)
    S = pd.DataFrame({c: 0.5 * m + rng.normal(0, 0.005, n) for c in p.FONDI}, index=idx)
    return S, m


def test_beta_e_deviazione_senza_il_giorno_t():
    S, m = _dati()
    b1, e1, z1 = p.segnali(S, m)
    S2, m2 = S.copy(), m.copy()
    k = 100
    S2.iloc[k + 1:] = 9.0
    m2.iloc[k + 1:] = -9.0                                        # cambio tutto da t+1 in poi: z di t non cambia
    b2, e2, z2 = p.segnali(S2, m2)
    assert np.allclose(b1.iloc[k], b2.iloc[k]) and np.allclose(z1.iloc[k], z2.iloc[k])
    S3 = S.copy()
    S3.iloc[k] = 5.0                                              # cambiando s di t cambia z ma non beta
    b3, _, z3 = p.segnali(S3, m)
    assert np.allclose(b1.iloc[k], b3.iloc[k]) and not np.allclose(z1.iloc[k], z3.iloc[k])


def test_prima_seduta_con_segnale_e_la_61esima():
    S, m = _dati()
    _, _, z = p.segnali(S, m)
    assert z.iloc[:60].isna().all().all() and z.iloc[60].notna().all()


def test_uscita_all_apertura_di_t_piu_1():
    idx = pd.bdate_range("2020-01-01", periods=3)
    d = {}
    for s in p.FONDI + ["SPY"]:
        d[s] = pd.DataFrame({"AdjOpen": [10.0, 11.0, 12.0], "AdjClose": [10.5, 10.8, 99.0]}, index=idx)
    nt = p.notte(d)
    assert len(nt) == 2                                           # l'ultimo giorno non ha notte
    assert np.isclose(nt["EWJ"].iloc[0], 11.0 / 10.5 - 1)        # Open(t+1)/Close(t)
    assert np.isclose(nt["EWJ"].iloc[1], 12.0 / 10.8 - 1)        # non usa il Close di t+1


def test_pesi_lordi_mai_sopra_1():
    S, m = _dati()
    _, _, z = p.segnali(S, m)
    for v in (1, 2, 3, 4):
        assert (p.pesi(v, z, m).abs().sum(axis=1) <= 1 + 1e-12).all()
    z2 = z.copy()
    z2.iloc[100] = 5.0                                            # tutti i fondi al taglio
    w = p.pesi(1, z2, m)
    assert np.isclose(w.iloc[100].abs().sum(), 1.0) and (w.iloc[100] < 0).all()


def test_copertura_spy_segno_opposto_alla_somma_beta_p():
    S, m = _dati()
    beta, _, z = p.segnali(S, m)
    idx = S.index
    z2 = z.copy()
    z2.iloc[100] = 5.0                                            # tutti i fondi corti con beta > 0
    nt = pd.DataFrame(0.0, index=idx[:-1], columns=p.FONDI + ["SPY"])
    nt["SPY"] = 0.01                                              # lo SPY sale 1% ogni notte, i fondi 0
    df, pe = p.simula(1, beta, z2, m, nt, idx)
    t_uscita = idx[101]
    h = df.loc[t_uscita, "copertura"]
    atteso = -(beta.iloc[100] * p.pesi(1, z2, m).iloc[100]).sum()
    assert h > 0 and np.isclose(h, atteso)                        # corti sui fondi -> copertura lunga sullo SPY
    assert np.isclose(df.loc[t_uscita, "lordo"], h * 0.01)


def test_v3_un_solo_fondo_solo_se_z_almeno_2():
    S, m = _dati()
    _, _, z = p.segnali(S, m)
    z = z.copy()
    z.iloc[100] = [1.0, 1.9, -2.5, 0.2, 1.5, 2.0]                 # massimo |z| = EWT con -2,5
    z.iloc[101] = [1.0, 1.9, -1.9, 0.2, 1.5, 1.99]
    w = p.pesi(3, z, m)
    assert np.isclose(w.iloc[100]["EWT"], 0.5) and np.isclose(w.iloc[100].abs().sum(), 0.5)
    assert np.isclose(w.iloc[101].abs().sum(), 0.0)
