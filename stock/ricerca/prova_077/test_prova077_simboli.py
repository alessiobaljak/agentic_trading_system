"""Test della prova 77 (pulizia del nome, somiglianza, due strade, finestre di volume) su casi inventati e sui casi CTXS, TWTR, MDVN."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_077 import simboli as S

CAL = pd.bdate_range("2015-01-02", periods=1500)


def test_pulizia_del_nome():
    assert S.pulisci("Citrix Systems, Inc.") == ["CITRIX", "SYSTEMS"]
    assert S.pulisci("TWITTER, INC.") == ["TWITTER"]
    assert S.pulisci("MEDIVATION, INC.") == ["MEDIVATION"]
    assert S.pulisci("Celgene Corporation Common Stock") == ["CELGENE"]
    assert S.pulisci("AT&T Inc.") == ["AT", "T"]


def test_somiglianza_parole_in_comune_su_totali():
    assert S.somiglianza("Celgene Corporation", "CELGENE CORP COMMON STOCK") == 1.0
    assert abs(S.somiglianza("Alfa Beta Gamma", "Alfa Beta Delta") - 0.5) < 1e-12
    assert S.somiglianza("Inc", "Corp") == 0.0


def test_nome_di_una_parola_almeno_6_lettere():
    assert S.nome_valido("TWITTER, INC.")          # 7 lettere
    assert not S.nome_valido("Zoom Inc")           # 4 lettere
    assert S.nome_valido("Alfa Beta")


def _elenco(righe):
    el = pd.DataFrame(righe, columns=["simbolo", "borsa", "stato", "nome"])
    ix, ins = S.indice_parole(el)
    return el, ix, ins


def test_casi_ctxs_twtr_mdvn_strada_A_si_strada_B_no_se_non_in_elenco():
    # CTXS, TWTR e MDVN non sono nell'elenco di Alpaca (verificato sul dato vero il 16 dicembre): la strada B non trova nulla e vale A
    el = S.elenco_alpaca()
    assert not set(["CTXS", "TWTR", "MDVN"]) & set(el["simbolo"])
    assert S.P70.simbolo_da_documento("ctxs-20220630.htm") == "CTXS"
    assert S.decidi("CTXS", None) == ("CTXS", "A", "")
    assert S.decidi("TWTR", None) == ("TWTR", "A", "")
    assert S.decidi("MDVN", None) == ("MDVN", "A", "")


def test_candidati_e_pari_merito_scartato():
    el, ix, ins = _elenco([("CELG", "NASDAQ", "inactive", "Celgene Corporation Common Stock"), ("GOOG", "NASDAQ", "active", "Alphabet Inc. Class B"),
                           ("GOOGL", "NASDAQ", "active", "Alphabet Inc. Class A")])
    assert [s for s, _ in S.candidati_nome("CELGENE CORP", el, ix, ins)] == ["CELG"]
    c = S.candidati_nome("Alphabet Inc", el, ix, ins)
    assert {s for s, _ in c} == {"GOOG", "GOOGL"}
    prezzi = lambda s: {"pos": np.array([100, 700]), "s": s}
    s, mot = S.scegli_b(c, {"GOOG": "active", "GOOGL": "active"}, 300, None, CAL, prezzi)
    assert s is None and mot.startswith("pari merito")


def test_A_e_B_diversi_scartato_e_una_sola_strada_vale():
    assert S.decidi("AAA", "BBB")[0] is None
    assert S.decidi("AAA", "AAA") == ("AAA", "AB", "")
    assert S.decidi(None, "BBB") == ("BBB", "B", "")
    assert S.decidi(None, None)[0] is None


def test_finestre_di_volume_uscito_e_attivo():
    sym = lambda u: {"pos": np.array([10, u])}
    D = 300
    uscita = str(CAL[400].date())
    assert S.finestra_ok(sym(400), "inactive", D, uscita, CAL)
    assert S.finestra_ok(sym(395), "inactive", D, uscita, CAL)           # 5 giorni prima: dentro
    assert not S.finestra_ok(sym(394), "inactive", D, uscita, CAL)       # 6 prima: fuori
    assert S.finestra_ok(sym(460), "inactive", D, uscita, CAL)           # 60 dopo: dentro
    assert not S.finestra_ok(sym(461), "inactive", D, uscita, CAL)
    assert S.finestra_ok(sym(700), "inactive", D, None, CAL)             # senza modulo: D..D+400
    assert not S.finestra_ok(sym(701), "inactive", D, None, CAL)
    assert S.finestra_ok(sym(481), "active", D, None, CAL)               # attivo: volume dopo D+180
    assert not S.finestra_ok(sym(480), "active", D, None, CAL)


def test_candidati_senza_prezzi_cadono_e_il_migliore_vince():
    el, ix, ins = _elenco([("AAA", "NYSE", "active", "Foo Bar Baz"), ("BBB", "NYSE", "active", "Foo Bar Baz Qux")])
    c = S.candidati_nome("Foo Bar Baz", el, ix, ins)
    assert [s for s, _ in c] == ["AAA"]
    prezzi = lambda s: None
    assert S.scegli_b(c, {"AAA": "active"}, 300, None, CAL, prezzi)[0] is None
