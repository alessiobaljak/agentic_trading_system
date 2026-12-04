"""La misura 85 (la miscela con la leva): il prestito al DTB3 del giorno prima più l'1,5% per i giorni di calendario, su tutto (L − 1)
anche nei giorni a rendimento zero; L = 1 uguale alla serie; il 6% fisso; la perdita massima (dal capitale iniziale, la durata fino al
ritorno al picco); il valore finale; gli anni; e il conto intero con dati finti, senza rete e senza scrivere file."""
from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest

from stock.prove import m085

GIOVEDI, VENERDI, LUNEDI, MARTEDI = date(2020, 1, 2), date(2020, 1, 3), date(2020, 1, 6), date(2020, 1, 7)
CAL = [date(2019, 12, 31), GIOVEDI, VENERDI, LUNEDI, MARTEDI]


def _tassi():
    # 4% fino al venerdì compreso, 8% dal lunedì: il lunedì usa ancora il 4% (quello del venerdì), il martedì l'8%
    return pd.Series([4.0, 4.0, 4.0, 8.0], index=[date(2019, 12, 30), date(2019, 12, 31), VENERDI, LUNEDI])


def test_il_prestito_al_dtb3_del_giorno_prima_piu_1_5_per_i_giorni_di_calendario():
    p = m085.tasso_del_prestito(CAL, _tassi())
    assert list(p.index) == CAL[1:]
    assert p[GIOVEDI] == pytest.approx((0.04 + 0.015) / 360 * 2)       # dal 31 dicembre: due giorni di calendario
    assert p[VENERDI] == pytest.approx((0.04 + 0.015) / 360)
    assert p[LUNEDI] == pytest.approx((0.04 + 0.015) / 360 * 3)        # il fine settimana si paga; il DTB3 del lunedì non si usa
    assert p[MARTEDI] == pytest.approx((0.08 + 0.015) / 360)


def test_il_tasso_fisso_diviso_360():
    f = m085.tasso_fisso(CAL, 0.06)
    assert f[LUNEDI] == pytest.approx(0.06 / 360 * 3)
    assert f[VENERDI] == pytest.approx(0.06 / 360)


def test_la_leva_e_il_prestito_su_tutto_anche_nei_giorni_a_zero():
    g = pd.Series([0.01, 0.0, -0.02, 0.005], index=CAL[1:])
    p = m085.tasso_del_prestito(CAL, _tassi())
    x = m085.con_la_leva(g, 1.5, p)
    for k in g.index:
        assert x[k] == pytest.approx(1.5 * g[k] - 0.5 * p[k])
    assert x[VENERDI] == pytest.approx(-0.5 * (0.055 / 360))           # miscela tutta in contanti: il prestito si paga lo stesso
    assert x[LUNEDI] == pytest.approx(1.5 * -0.02 - 0.5 * 0.055 / 360 * 3)
    y = m085.con_la_leva(g, 2.0, m085.tasso_fisso(CAL))
    assert y[LUNEDI] == pytest.approx(2 * -0.02 - 0.06 / 360 * 3)


def test_la_leva_1_e_la_serie_com_e():
    g = pd.Series([0.01, 0.0, -0.02, 0.005], index=CAL[1:])
    x = m085.con_la_leva(g, 1.0, m085.tasso_del_prestito(CAL, _tassi()))
    pd.testing.assert_series_equal(x, g)
    assert x is not g


def test_senza_il_costo_di_un_giorno_ci_si_ferma():
    g = pd.Series([0.01, 0.0], index=[GIOVEDI, date(2020, 2, 3)])
    with pytest.raises(ValueError, match="manca il costo"):
        m085.con_la_leva(g, 1.25, m085.tasso_fisso(CAL))


def test_la_perdita_massima_la_durata_e_il_valore_finale():
    d = [date(2021, 1, 4) + timedelta(days=k) for k in range(5)]
    g = pd.Series([0.10, -0.5, 0.2, 1.0, -0.01], index=d)              # valori 1 → 1,1 → 0,55 → 0,66 → 1,32 → 1,3068
    pm = m085.perdita_massima(g, date(2020, 12, 31))
    assert pm["dd"] == pytest.approx(-0.5)
    assert (pm["picco"], pm["fondo"], pm["recupero"], pm["giorni"]) == (d[0], d[1], d[3], 3)
    c = m085.misure(g, None, pd.Series([0.0], index=[date(2020, 1, 1)]), date(2020, 12, 31))
    assert c["finale"] == pytest.approx(100_000 * 1.1 * 0.5 * 1.2 * 2.0 * 0.99)
    assert c["tot"] == pytest.approx(1.1 * 0.5 * 1.2 * 2.0 * 0.99 - 1)
    assert c["batte"] is None


def test_la_perdita_massima_parte_dal_capitale_iniziale_e_puo_non_tornare():
    d = [date(2021, 1, 4) + timedelta(days=k) for k in range(3)]
    pm = m085.perdita_massima(pd.Series([-0.2, 0.1, 0.05], index=d), date(2021, 1, 1))
    assert pm["dd"] == pytest.approx(-0.2)
    assert pm["picco"] == date(2021, 1, 1) and pm["recupero"] is None and pm["giorni"] == 3
    assert m085.perdita_massima(pd.Series([0.01, 0.02], index=d[:2]), date(2021, 1, 1))["dd"] == 0.0


def test_il_periodo_piu_lungo_sotto_il_picco():
    d = [date(2021, 1, 4) + timedelta(days=k) for k in range(7)]
    # sotto per 2 giorni (fondo profondo), poi nuovo picco, poi sotto per 3 giorni fino alla fine
    g = pd.Series([0.1, -0.3, 0.5, 0.01, -0.01, -0.01, 0.005], index=d)
    s = m085.piu_lungo_sotto(g, date(2021, 1, 3))
    assert s == {"giorni": 3, "picco": d[3], "recupero": None}


def test_gli_anni_i_mesi_e_gli_anni_in_cui_batte_lo_spy():
    d = [date(2020, 12, 30), date(2020, 12, 31), date(2021, 1, 4), date(2022, 6, 1)]
    g = pd.Series([0.1, -0.1, 0.05, -0.2], index=d)
    s = pd.Series([-0.05, 0.0, 0.10, -0.3], index=d)
    assert m085.per_anno(g)[2020] == pytest.approx(1.1 * 0.9 - 1)
    c = m085.misure(g, s, pd.Series([0.0], index=[date(2019, 1, 1)]), date(2020, 12, 29))
    assert c["batte"] == (2, 3)                                         # 2020 e 2022 sì, 2021 no
    assert c["anno_peggiore"] == (2022, pytest.approx(-0.2))
    assert c["mese_peggiore"] == ("2022-06", pytest.approx(-0.2))
    assert c["a_parte"][2020][0] == pytest.approx(-0.01)
    assert c["a_parte"][2022][1]["dd"] == pytest.approx(-0.2)           # dentro l'anno, dal valore alla fine del 2021
    assert c["a_parte"][2022][1]["picco"] == date(2021, 1, 4)


def test_il_conto_intero_con_dati_finti():
    rng = np.random.default_rng(3)
    giorni = [x.date() for x in pd.bdate_range("2016-10-20", "2024-12-31")]
    ch = pd.Series(100 * np.cumprod(1 + rng.normal(0.0004, 0.01, len(giorni))), index=giorni)
    m = pd.Series(rng.normal(0.0003, 0.006, len(giorni)), index=giorni)
    m = m[m.index >= date(2016, 11, 1)]
    m.iloc[::7] = 0.0
    tassi = pd.Series(2.0, index=[x.date() for x in pd.date_range("2016-01-01", "2024-12-31", freq="D")])
    c = m085.calcola(m, ch, tassi)
    assert c["inizio"] == date(2016, 10, 31) and c["uguale"] == 0.0 and c["in_piu_spy"] == []
    l1, l15 = c["principali"]["L = 1"], c["principali"]["L = 1,5"]
    assert l1["tot"] == pytest.approx(float((1 + m).prod() - 1))
    assert l15["vol"] == pytest.approx(1.5 * l1["vol"], rel=1e-3)
    assert l15["pm"]["dd"] < l1["pm"]["dd"]
    assert c["prestito_anno"] == pytest.approx(0.035 * 365.25 / 360, rel=1e-3)
    assert c["fisso_anno"] == pytest.approx(0.06 * 365.25 / 360, rel=1e-3)
    righe = m085.testo(c)
    assert any(r.startswith("| **Valore finale di 100'000 dollari** |") for r in righe)
    assert len(m085.tabella({**c["principali"], "Tenere lo SPY": c["spy"]})) <= 18


def test_un_giorno_della_miscela_che_manca_nello_spy_ferma_il_conto():
    giorni = [date(2020, 1, 2), date(2020, 1, 3), date(2020, 1, 6)]
    ch = pd.Series([1.0, 1.01], index=giorni[:2])
    with pytest.raises(ValueError, match="lo SPY non ha 1 giorni"):
        m085.calcola(pd.Series([0.01, 0.02], index=giorni[1:]), ch, pd.Series([1.0], index=[date(2019, 1, 1)]))
