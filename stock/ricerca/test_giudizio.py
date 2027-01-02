import pytest
from stock.ricerca.giudizio import giudizio


def _e(anni, motivi=(), contanti=True):
    m = list(motivi) + (["anni non positivi " + ",".join(map(str, anni))] if anni else [])
    return {"esame": {"anni_non_positivi": anni, "motivi": m, "oltre_i_contanti": contanti}}


def test_nessun_anno_in_perdita():
    assert giudizio(_e([]))["scritta"] == "esame intero: passa"
    g = giudizio(_e([2022])); assert not g["passa"] and "1 anni in perdita (2022), al massimo 0" in g["scritta"]             # 31 dicembre 2026: nessun anno in perdita
    assert giudizio(_e([2022]), anni_ammessi=1)["passa"]                                                                      # come si leggevano le prove dal 29 al 31 dicembre
    g = giudizio(_e([2018, 2022]), anni_dal=2016); assert not g["passa"] and "2018, 2022" in g["scritta"] and g["scritta"].startswith("esame intero: no")  # com'era fino al 2 gennaio 2027


def test_contano_gli_anni_dal_2021():
    """Il proprietario, 2 gennaio 2027: «se dal 2021 ad oggi zero anni in rosso [...] questa è la base di partenza»."""
    g = giudizio(_e([2018])); assert g["passa"] and g["anni_in_perdita"] == [] and g["anni_prima"] == [2018] and g["scritta"] == "esame intero: passa [in perdita prima del 2021: 2018]"
    g = giudizio(_e([2020, 2021])); assert not g["passa"] and g["anni_in_perdita"] == [2021] and "1 anni in perdita (2021)" in g["scritta"]
    assert not giudizio(_e([2018], ["t robusto 2,10 sotto 3"]))["passa"]


def test_gli_altri_motivi_restano():
    assert not giudizio(_e([2022], ["t robusto 2,10 sotto 3"]))["passa"]
    with pytest.raises(ValueError): giudizio(_e([], contanti=False))
