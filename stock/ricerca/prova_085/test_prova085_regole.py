"""Test della prova 85 su dati inventati e sui dati veri (solo date): M, T-4, ordine alla chiusura, prestito del corto, placebo, controllo a caso, periodo chiuso."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_085 import prova as P

# calendario inventato: giorni feriali 2020-01-01.. senza festivi (basta per le regole)
CAL = pd.bdate_range("2019-12-02", "2020-06-30")


def _r(val=0.0):
    return pd.Series(val, index=CAL)


def test_M_primo_giorno_dal_15():
    k = P.calendario(CAL)
    for m in k["M"]:
        assert CAL[m].day >= 15 and (CAL[m - 1].day < 15 or CAL[m - 1].month != CAL[m].month)
    # febbraio 2020: il 15 e' sabato -> M e' lunedi 17
    j = k["mesi"].index(pd.Period("2020-02"))
    assert CAL[k["M"][j]] == pd.Timestamp("2020-02-17")
    # T0 = ultimo giorno di borsa del mese
    assert CAL[k["T0"][j]] == pd.Timestamp("2020-02-28")
    assert CAL[k["T0"][k["mesi"].index(pd.Period("2020-05"))]] == pd.Timestamp("2020-05-29")


def test_T_meno_4_conta_giorni_di_borsa():
    f = P.finestre("V4", CAL)
    k = P.calendario(CAL)
    j = k["mesi"].index(pd.Period("2020-02"))
    a, b, s = [w for w in f if w[0] == k["T0"][j] - 5][0]
    assert s == 1 and b == k["T0"][j] + 3
    assert CAL[a + 1] == CAL[k["T0"][j] - 4]                 # il primo giorno di rendimento e' T-4
    assert (k["T0"][j] - (a + 1)) == 4


def test_ordine_alla_chiusura_del_giorno_scritto():
    n = len(CAL)
    f = [(10, 14, 1)]
    pos = P.posizione(f, n)
    assert pos[10] == 0 and pos[11] == 1 and pos[14] == 1 and pos[15] == 0   # rendimenti dei giorni 11..14
    r = _r(0.0); r.iloc[11] = 0.01; r.iloc[10] = 0.5; r.iloc[15] = 0.5; r.iloc[0] = np.nan
    s = P.simula(pos, r, _r(0.0))
    x = s["x"]
    assert abs(x[CAL[11]] - 0.01) < 1e-12 and abs(x[CAL[15]]) < 1e-12 and abs(x[CAL[10]] - (0 - P.LATO)) < 1e-12   # costo di acquisto alla chiusura del 10
    assert abs(x[CAL[14]] - (0 - P.LATO - P.SEC)) < 1e-12                                                                   # vendita alla chiusura del 14


def test_il_corto_paga_il_prestito():
    n = len(CAL)
    pos = P.posizione([(10, 14, -1)], n)
    r = _r(0.0); r.iloc[0] = np.nan
    s = P.simula(pos, r, _r(0.0))
    assert abs(s["x"][CAL[12]] - (-P.PRESTITO / P.GIORNI)) < 1e-12
    s0 = P.simula(pos, r, _r(0.0), prestito=0.0)
    assert abs(s0["x"][CAL[12]]) < 1e-12
    # i contanti si prendono sul ricavo del corto: oltre i contanti il prestito e' tutto
    c = _r(0.0001)
    s2 = P.simula(pos, r, c)
    assert abs((s2["x"][CAL[12]] - c[CAL[12]]) - (-P.PRESTITO / P.GIORNI)) < 1e-12
    # apertura del corto = vendita (costo + tassa); chiusura = acquisto (solo costo)
    assert abs(s["x"][CAL[10]] - (-(P.LATO + P.SEC))) < 1e-12 and abs(s["x"][CAL[14]] - (-P.PRESTITO / P.GIORNI - P.LATO)) < 1e-12


def test_passaggio_lungo_corto_costa_due_vendite():
    pos = P.posizione([(10, 14, 1), (14, 18, -1)], len(CAL))
    r = _r(0.0); r.iloc[0] = np.nan
    s = P.simula(pos, r, _r(0.0))
    assert abs(s["costo"][CAL[14]] - 2 * (P.LATO + P.SEC)) < 1e-12


def test_placebo_spostato_di_10_giorni():
    f1 = P.finestre("V1", CAL)
    f5 = P.finestre("V5", CAL, P.SPOSTA)
    assert len(f5) <= len(f1)
    d = {a: b for a, b, _ in f1}
    for a, b, _ in f5:
        assert d[a - 10] == b - 10


def test_controllo_a_caso_seme_7_stessi_giorni_per_mese():
    pos1 = P.posizione(P.finestre("V1", CAL), len(CAL))
    per = CAL.to_period("M")
    p1 = P.caso_posizioni(pos1, CAL, np.random.default_rng(7))
    p2 = P.caso_posizioni(pos1, CAL, np.random.default_rng(7))
    p3 = P.caso_posizioni(pos1, CAL, np.random.default_rng(8))
    assert (p1 == p2).all() and not (p1 == p3).all()
    for m in pd.unique(per):
        righe = np.flatnonzero(per == m)
        assert (p1[righe] == 1).sum() == (pos1[righe] == 1).sum()
        idx = np.flatnonzero(p1[righe] == 1)
        if len(idx):
            assert (np.diff(idx) == 1).all()                  # blocco contiguo


def test_nessun_dato_dopo_il_31_12_2024():
    cal, r = P.carica()
    assert cal[-1] <= pd.Timestamp("2024-12-31")
    for v in ("V1", "V2", "V3", "V4", "V5"):
        for a, b, _ in P.finestre(v, cal, P.SPOSTA if v == "V5" else 0):
            assert b <= len(cal) - 1
