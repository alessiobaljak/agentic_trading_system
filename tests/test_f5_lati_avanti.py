"""La misura in avanti «F5 con la tendenza su un lato o su due» (prova 302, 26 dicembre 2026)."""
import pytest

from research.miglioramenti.misure_f5 import f5_lati_avanti as m

LUNGHE = [f"L{k}" for k in range(8)]
CORTE = [f"C{k}" for k in range(8)]


def _pesi():
    base = {**{s: 0.125 for s in LUNGHE}, **{s: -0.125 for s in CORTE}}
    tendenza = {**{s: (0.1 if k < 6 else -0.1) for k, s in enumerate(LUNGHE)}, **{s: (-0.1 if k < 5 else 0.1) for k, s in enumerate(CORTE)}}
    return m.pesi_delle_tre(base, {s: 0.05 for s in base}, tendenza)


def test_il_filtro_su_un_lato_solo_non_tocca_l_altro():
    tre = _pesi()
    lato = lambda n, segno: {s: v for s, v in tre[n].items() if v * segno > 0}  # noqa: E731
    assert set(lato("comprate", 1)) == set(LUNGHE[:6]) == set(lato("due lati", 1))
    assert lato("comprate", -1) == pytest.approx(lato("F5", -1)) and set(lato("due lati", -1)) == set(CORTE[:5])


def test_ogni_lato_vale_il_150_per_cento():
    for w in _pesi().values():
        assert sum(v for v in w.values() if v > 0) == pytest.approx(1.5) and sum(v for v in w.values() if v < 0) == pytest.approx(-1.5)


def test_i_pesi_del_lunedi_si_salvano_una_volta():
    p = {"adesso": {"F5": {"lunedi": "2026-12-28", "long": {"A": 0.5}, "short": {"B": -0.5}}}}
    s = m.salva_pesi(p, {})
    assert s == {"2026-12-28": {"A": 0.5, "B": -0.5}}
    p["adesso"]["F5"]["long"] = {"Z": 1.0}
    assert m.salva_pesi(p, s) == s
    p["adesso"]["F5"]["lunedi"] = "2026-12-14"
    assert m.salva_pesi(p, {}) == {}
