"""Prova 63: test del motore (annuali depositati entro il 30 aprile, interessi nulli, eta' 10 anni, ordine all'apertura del giorno dopo,
chiusura dopo 12 mesi, beta fra 0,5 e 2, prestito sul valore venduto). Lancio: python3 -m pytest stock/ricerca/prova_063/test_prova063_motore.py -q"""
import numpy as np
import pandas as pd

from stock.ricerca.prova_063 import motore63 as m


def righe(oi, ie, filed, anni=(2019, 2020, 2021)):
    r = []
    for a, o, i, f in zip(anni, oi, ie, filed):
        r.append(["OperatingIncomeLoss", f"{a}-01-01", f"{a}-12-31", o, f])
        r.append(["InterestExpense", f"{a}-01-01", f"{a}-12-31", i, f])
    return r


D = pd.Timestamp(2022, 4, 30)


def test_solo_depositi_entro_30_aprile():
    r = righe([-10, -10, -10], [5, 5, 5], ["2020-02-20", "2021-02-20", "2022-05-02"])   # l'ultimo e' depositato dopo il 30 aprile
    assert m.copertura(r, D, 3) is None                                   # l'anno 2021 non si vede ancora: il bilancio piu' recente e' 2020, manca un anno
    r2 = righe([-10, -10, -10], [5, 5, 5], ["2020-02-20", "2021-02-20", "2022-02-22"])
    c, fini = m.copertura(r2, D, 3)
    assert c == [-2.0, -2.0, -2.0] and fini[0] == pd.Timestamp(2021, 12, 31)


def test_interessi_nulli_o_mancanti_escludono():
    assert m.copertura(righe([-10, -10, -10], [5, 0, 5], ["2020-02-20", "2021-02-20", "2022-02-22"]), D, 3) is None
    r = [x for x in righe([-10, -10, -10], [5, 5, 5], ["2020-02-20", "2021-02-20", "2022-02-22"]) if not (x[0] == "InterestExpense" and x[2].startswith("2020"))]
    assert m.copertura(r, D, 3) is None


def test_bilancio_vecchio_escluso():
    assert m.copertura(righe([1, 1, 1], [1, 1, 1], ["2017-02-20", "2018-02-20", "2019-02-22"], anni=(2016, 2017, 2018)), D, 3) is None


def test_eta_da_10_anni():
    eta = [["2010-03-01", "2008-01-01"], ["2020-03-01", "2008-01-01"]]
    assert m.eta_anni(eta, pd.Timestamp(2018, 4, 30)) >= 10.0
    assert m.eta_anni(eta, pd.Timestamp(2017, 4, 30)) < 10.0
    assert m.eta_anni([["2012-01-01", "2005-01-01"]], pd.Timestamp(2011, 4, 30)) is None   # il fatto non e' ancora depositato


def test_ordine_all_apertura_del_giorno_dopo_e_chiusura_dopo_12_mesi():
    cal = pd.bdate_range("2016-01-04", "2024-12-31")
    t0, tX, tr = m.giorni_entrata_uscita(cal, 2017, pd.Timestamp("2024-12-31"))
    assert t0 == pd.Timestamp(2017, 5, 2) and tX == pd.Timestamp(2018, 5, 1) and not tr          # 1 maggio 2017 e' un lunedi: si entra il giorno dopo
    t0, tX, tr = m.giorni_entrata_uscita(cal, 2016, pd.Timestamp("2024-12-31"))
    assert t0 == pd.Timestamp(2016, 5, 2)                                                       # 1 maggio 2016 e' domenica
    t0, tX, tr = m.giorni_entrata_uscita(cal, 2024, pd.Timestamp("2024-12-31"))
    assert tr and tX == pd.Timestamp("2024-12-31")


def test_beta_fra_05_e_2():
    rng = np.random.RandomState(1)
    s = rng.normal(0, 0.01, 252)
    assert m.beta_clip(5 * s, s) == 2.0
    assert m.beta_clip(0.1 * s, s) == 0.5
    assert abs(m.beta_clip(1.2 * s, s) - 1.2) < 1e-6
    assert m.beta_clip(s[:20], s[:20]) == 1.0                                                    # troppi pochi giorni


def test_prestito_sul_valore_venduto_e_costi():
    cal = pd.bdate_range("2020-01-01", "2020-01-10")                                             # 8 giorni di borsa
    O = np.full((len(cal), 1), 10.0)
    C = np.full((len(cal), 1), 10.0)
    C[1:, 0] = 20.0                                                                              # il titolo raddoppia il secondo giorno
    f = m.simula_coorte(cal, O, C, cal[0], cal[-1], True, [(0, 0.03, -1, m.COSTO_AZ)], np.array([len(cal) - 1]), 0.05)
    attesi = 0.05 / 365 * 0.03 * (sum((cal[1:] - cal[:-1]).days))
    assert abs(f["prestito"].sum() - attesi) < 1e-12                                              # sul valore venduto, non sul valore di mercato
    assert abs(f["pnl"].sum() - (-0.03 / 10 * 10)) < 1e-12                                        # corto perde il 100%
    assert abs(f["costi"].iloc[0] - (m.COSTO_AZ * 0.03 + m.TASSA_SEC * 0.03)) < 1e-15


def test_pesi_massimo_3_per_cento():
    assert m.pesi_uguali(10) == 0.03 and abs(m.pesi_uguali(50) - 0.02) < 1e-12 and m.pesi_uguali(0) == 0.0
