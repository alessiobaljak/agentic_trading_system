import pytest
from stock.ricerca.giudizio import giudizio


def _e(anni, motivi=(), contanti=True):
    m = list(motivi) + (["anni non positivi " + ",".join(map(str, anni))] if anni else [])
    return {"esame": {"anni_non_positivi": anni, "motivi": m, "oltre_i_contanti": contanti}}


def test_un_anno_in_perdita_si_accetta_due_no():
    assert giudizio(_e([]))["passa"] and giudizio(_e([2022]))["scritta"] == "esame intero: passa"
    g = giudizio(_e([2018, 2022])); assert not g["passa"] and "2018, 2022" in g["scritta"] and g["scritta"].startswith("esame intero: no")


def test_gli_altri_motivi_restano():
    assert not giudizio(_e([2022], ["t robusto 2,10 sotto 3"]))["passa"]
    with pytest.raises(ValueError): giudizio(_e([], contanti=False))
