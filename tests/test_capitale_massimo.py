"""La misura «quanto capitale regge F5» (idea 283, 27 dicembre 2026)."""
import numpy as np
import pytest

from research.miglioramenti.misure_f5 import capitale_massimo as c


def _mercato(volume=1e6):
    n = 60
    return {"t0": 0, "simboli": ["A", "B"], "open": np.ones((n, 2)), "quote_volume": np.full((n, 2), volume)}


def test_un_ordine_solo_costa_quanto_dice_la_radice_quadrata():
    lun, sig = np.array([40, 47]), np.full((2, 2), 0.04)
    W = np.array([[0.0, 0.0], [0.5, 0.0]])
    m = c.misura(_mercato(), lun, sig, W, np.array([1]))["capitali"][10_000]
    atteso = 100 * 0.5 * 0.04 * np.sqrt(0.5 * 10_000 / 1e6) * 2 / 3 * 52
    assert m["costo_anno_Y1"] == pytest.approx(atteso) and m["costo_anno_Y05"] == pytest.approx(atteso / 2)
    assert m["ordine_mediano"] == 5_000 and m["quota_dell_ora_mediana"] == pytest.approx(5_000 / (1e6 / 24))


def test_il_costo_cresce_con_la_radice_del_capitale_e_i_pesi_fermi_non_costano():
    lun, sig = np.array([40, 47]), np.full((2, 2), 0.04)
    m = c.misura(_mercato(), lun, sig, np.array([[0.0, -0.2], [0.5, -0.2]]), np.array([1]))["capitali"]
    assert m[1_000_000]["costo_anno_Y1"] == pytest.approx(10 * m[10_000]["costo_anno_Y1"])
    assert c.ordini(_mercato(), lun, np.array([[0.5, -0.5], [0.5, -0.5]]), [1]) == []
