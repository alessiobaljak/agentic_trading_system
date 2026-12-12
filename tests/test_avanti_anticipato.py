"""Programma 5, prova in avanti: il sì prima dei 400 trade (il proprietario, 12 dicembre 2026, «sì cambiala così»).

Una procedura passa prima dei 400 trade solo se supera tutti i criteri con la soglia più severa soglia × (n/400)², da almeno 100
trade; il «no» resta solo a 400 trade o alla data finale (research/programma5/REGOLE.md, sezione 9).
"""
import numpy as np
import pandas as pd
import pytest

av2 = pytest.importorskip("research.programma5.avanti.avanti2")


def _trade(n: int, media: float, dispersione: float, seme: int = 1) -> pd.DataFrame:
    r = np.random.default_rng(seme)
    netto = r.normal(media, dispersione, n)
    giorni = np.arange(n) % 60                                  # 60 giorni diversi, qualche trade al giorno
    return pd.DataFrame({"minuto": giorni * 1440 + np.arange(n) % 1440, "netto": netto, "netto_doppio": netto - 0.001,
                         "simbolo": [f"M{i % 12}USDT" for i in range(n)]})


def test_una_procedura_molto_positiva_passa_prima_dei_400():
    e = av2.esame(_trade(300, 0.02, 0.01), pd.DataFrame(), finale=False)
    assert e["esito"].startswith("PASSA prima dei 400 trade")


def test_una_procedura_incerta_resta_in_corso_e_mostra_la_soglia_anticipata():
    e = av2.esame(_trade(300, 0.001, 0.03), pd.DataFrame(), finale=False)
    soglia = 0.05 / len(av2.PROCEDURE) * (300 / 400) ** 2
    assert e["esito"].startswith("in corso (300 trade chiusi su 400; per passare prima serve p entro")
    assert f"{soglia:.4f}" in e["esito"]


def test_prima_di_100_trade_non_si_decide_niente():
    e = av2.esame(_trade(80, 0.02, 0.01), pd.DataFrame(), finale=False)
    assert e["esito"] == "in corso (80 trade chiusi su 400)"


def test_prima_dei_400_non_si_dice_mai_no():
    e = av2.esame(_trade(300, -0.02, 0.01), pd.DataFrame(), finale=False)
    assert e["esito"].startswith("in corso")


def test_a_400_trade_il_verdetto_resta_quello_di_prima():
    assert av2.esame(_trade(400, -0.02, 0.01), pd.DataFrame(), finale=True)["esito"].startswith("non passa")
    assert av2.esame(_trade(400, 0.02, 0.01), pd.DataFrame(), finale=True)["esito"] == "PASSA: strategia valida"
