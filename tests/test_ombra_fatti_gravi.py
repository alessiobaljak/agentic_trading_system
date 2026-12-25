"""La misura in avanti «F5 senza le monete segnate contro nei fatti gravi» (idea 320, regole del 25 dicembre 2026)."""
from datetime import date

import pytest

from research.miglioramenti.misure_f5 import ombra_fatti_gravi as o

RIGA = "| {m} | sì | {d} | 1 | 5,0 | perché |\n"


def test_i_pesi_si_salvano_una_volta_e_solo_dal_28_dicembre():
    p = {"adesso": {"F5": {"lunedi": "2026-12-21", "long": {"A": 1}, "short": {}}}}
    assert o.salva_pesi(p, {}) == {}
    p["adesso"]["F5"]["lunedi"] = "2026-12-28"
    s = o.salva_pesi(p, {})
    assert s == {"2026-12-28": {"long": {"A": 1}, "short": {}}}
    p["adesso"]["F5"]["long"] = {"B": 1}
    assert o.salva_pesi(p, s) == s


def test_le_segnate_sono_quelle_dei_sette_giorni_prima_e_vince_l_ultima(tmp_path):
    def foglio(g, *casi):
        (tmp_path / f"2026-12-{g:02d}.md").write_text("".join(RIGA.format(m=m, d=d) for m, d in casi))
    foglio(20, ("VECCHIAUSDT", "giù"))
    foglio(21, ("INITUSDT", "giù"), ("CAMBIAUSDT", "giù"))
    foglio(27, ("CAMBIAUSDT", "su"))
    foglio(28, ("DOPOUSDT", "giù"))                              # il foglio del lunedì è dopo la decisione delle 00:05
    assert o.segnate(date(2026, 12, 28), tmp_path) == {"INITUSDT": "giù", "CAMBIAUSDT": "su"}


def test_il_vantaggio_e_quanto_era_meglio_non_averla():
    r = {"A": -0.30, "B": 0.02, "C": 0.04, "D": 0.20, "E": -0.02, "F": 0.02}.get
    casi = o.casi_del_lunedi("2026-12-28", {"long": {"A": 1, "B": 1, "C": 1}, "short": {"D": -1, "E": -1, "F": -1}},
                             {"A": "giù", "B": "su", "D": "su", "E": "giù"}, r)
    assert [(c["moneta"], round(c["vantaggio"], 4)) for c in casi] == [("A", 0.33), ("D", 0.20)]
    assert o.casi_del_lunedi("x", {"long": {"A": 1}, "short": {}}, {"A": "giù"}, r) == []             # nessun'altra con cui confrontarla


@pytest.mark.parametrize("v,inizio", [([0.05] * 14, "in corso (14"), ([0.03, 0.05] * 20, "serve"), ([0.05, -0.05] * 20, "in corso"),
                                      ([0.05, -0.05] * 40, "non serve"), ([0.06, 0.05, 0.04] * 5, "serve"), ([0.002, 0.004] * 20, "in corso")])
def test_il_giudizio_e_quello_scritto_nelle_regole(v, inizio):
    assert o.giudizio(v).startswith(inizio)
