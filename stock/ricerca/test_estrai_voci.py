from stock.ricerca import estrai_voci as E

RIEMPI = lambda w, n=300: " ".join([w] * n)


def pagina(rimando="see “Item 1A. Risk Factors” of this report"):
    return ("<p>Item 1. Business</p><p>4</p><p>Item 1A. Risk Factors</p><p>9</p><p>Item 1B. Unresolved Staff Comments</p>"
            f"<p>Forward-looking statements, {rimando}. {RIEMPI('avvertenza')}</p><p><b>ITEM&nbsp;1.</b> BUSINESS</p><p>{RIEMPI('attivita')} {rimando}. {RIEMPI('concorrenza')}</p>"
            f"<table><tr><td>Item 1A.</td><td>Risk Factors</td></tr></table><p>{RIEMPI('pericolo')}</p><p>Item 1B. Unresolved Staff Comments</p><p>None.</p>")


def test_un_rimando_nel_testo_non_taglia_la_voce():
    b = E.voce(E.testo_a_righe(pagina()), "B"); assert "concorrenza" in b and "pericolo" not in b and "avvertenza" not in b


def test_un_rimando_in_testa_non_fa_cominciare_i_rischi():
    r = E.voce(E.testo_a_righe(pagina()), "R"); assert r.startswith("pericolo") and "attivita" not in r and "none" not in r


def test_rimando_che_apre_un_paragrafo():
    r = E.voce(E.testo_a_righe(pagina().replace("<p>Forward", "<p>Item 1A. Risk Factors of this report lists more.</p><p>Forward")), "R"); assert r.startswith("pericolo")


def test_titoli_scritti_in_altri_modi():
    t = E.testo_a_righe(f"<div>Items 1 and 2. Business and Properties</div><div>{RIEMPI('petrolio')}</div><div>Item 1.A. Risk Factors</div><div>{RIEMPI('pericolo')}</div><div>Item 2. Properties</div>")
    assert set(E.voce(t, "B").split()) == {"petrolio"} and set(E.voce(t, "R").split()) == {"pericolo"}


def test_voce_assente():
    assert E.voce(E.testo_a_righe("<p>nothing here</p>"), "B") == ""
