import numpy as np, pandas as pd
from stock.ricerca.prova_199 import prova as P

ASTA = 9.5 * 3600 + 1                                    # asta uscita un secondo dopo le 9:30


def _barre(v): return np.array([(m, h, l, c, vw) for m, h, l, c, vw in v], float)


def test_vendita_eseguita_solo_se_superata_e_mai_nel_minuto_dell_asta():
    b = _barre([(570, 110, 99, 100, 100), (571, 100.04, 99, 99.5, 99.5), (572, 100.06, 99, 100, 100), (630, 98, 97, 98, 98)])
    assert P.uscita(b, 100.0, ASTA, 1, 0.0, 630, 5e-4, .001) == (100.0, 572, True)                  # 100,04 non basta, il minuto delle 9:30 non conta


def test_ricompra_e_uscita_a_mercato_quando_scade():
    b = _barre([(571, 101, 100.2, 101, 101), (630, 103, 102, 102.5, 102.0)]); p, m, ok = P.uscita(b, 100.0, ASTA, -1, 0.0, 630, 5e-4, .001); assert not ok and m == 630 and np.isclose(p, 102.0 * 1.001)
    p, m, ok = P.uscita(b, 100.0, ASTA, 1, 0.01, 630, 5e-4, .001); assert not ok and np.isclose(p, 102.0 * .999)          # limite a 101: 101 esatto non basta


def test_asta_in_ritardo_e_centesimo():
    b = _barre([(571, 120, 90, 100, 100), (580, 10.06, 9, 10, 10), (630, 10, 10, 10, 10)]); assert P.uscita(b, 10.0, 9.5 * 3600 + 530, 1, 0.0, 630, 5e-4, 0)[1] == 580          # le barre prima dell'asta non contano
    c = _barre([(571, 5.005, 4.9, 5, 5), (630, 5, 5, 5, 5)]); assert not P.uscita(c, 5.0, ASTA, 1, 0.0, 630, 5e-4, 0)[2]                                                      # almeno un centesimo


def test_conto_a_mano():
    f = pd.DataFrame({"g": pd.Timestamp("2024-03-04"), "sim": ["A", "B"], "lato": [1, -1], "P1": [50.0, 100.0], "ch": [50.0, 100.0], "y": [.01, .01], "giorni": 1.0}); x = P.pl(f, np.array([1.0, 1.02]))
    assert np.isclose(x[0], 9 * 50 * (.01 - P.Q.SEC - 3e-4)) and np.isclose(x[1], 4 * 100 * (-(1.01 * 1.02 - 1) - P.Q.SEC - P.Q.PRESTITO / 360 - 3e-4))


def test_bis_ordine_gia_eseguibile_prende_il_denaro():
    b = _barre([(570, 102, 99, 101, 100), (571, 101, 100, 100.5, 100.5), (630, 98, 97, 98, 98)]); assert P.uscita(b, 100.0, ASTA, 1, 0.0, 630, 5e-4, .001, arrivo=.003) == (101 * .997, 571, True)          # denaro 100,70 sopra il limite 100
    assert P.uscita(b, 100.0, ASTA, 1, 0.0, 630, 5e-4, .001, arrivo=.02) == (100.0, 571, True)                                                                                                             # denaro sotto: resta in attesa a 100
    p, m, ok = P.uscita(b, 100.0, ASTA, -1, 0.0, 630, 5e-4, .001, arrivo=.003); assert not ok and m == 630                                                                                                  # chi ricompra: lettera 101,3 sopra il limite, aspetta
