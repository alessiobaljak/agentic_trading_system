"""Il riesame delle prove 55-57 con i contanti al tasso dei buoni del Tesoro (`stock/prove/riesame_contanti.py`)."""
from datetime import date

import pandas as pd
import pytest

from stock.prove import riesame_contanti as rc


class Stato:
    def __init__(self, contanti, valore):
        self.contanti, self._v = contanti, valore

    def valore(self):
        return self._v


class Risultato:
    pass


def finto_simula(barre, strategia, costi, **kw):
    for g, st in ((date(2020, 1, 2), Stato(50.0, 100.0)), (date(2020, 1, 3), Stato(100.0, 100.0)), (date(2020, 1, 6), Stato(5.0, 0.0))):
        strategia(g, None, st)
    return Risultato()


def test_la_cassa_letta_dallo_stato_e_la_strategia_non_cambia():
    viste = []
    r = rc.con_la_cassa(finto_simula)({}, lambda g, h, s: viste.append((g, s.contanti)) or [], None, capitale=1)
    assert r.cassa == {date(2020, 1, 2): 0.5, date(2020, 1, 3): 1.0, date(2020, 1, 6): 0.0}
    assert viste == [(date(2020, 1, 2), 50.0), (date(2020, 1, 3), 100.0), (date(2020, 1, 6), 5.0)]


def test_al_tasso_tiene_la_serie_di_prima_e_aggiunge_i_contanti_del_giorno_prima():
    giorni = [date(2020, 1, 2), date(2020, 1, 3), date(2020, 1, 6)]
    g = pd.Series([0.0, 0.001, -0.002], index=giorni)
    r = Risultato()
    r.cassa = {giorni[0]: 1.0, giorni[1]: 0.5, giorni[2]: 0.0}
    tassi = pd.Series([3.6, 3.6, 7.2], index=[date(2019, 12, 31), date(2020, 1, 2), date(2020, 1, 6)])
    c = rc.al_tasso({"g": {"costi": g}, "out": {"costi": r}}, tassi)
    assert c["zero"]["costi"] is g
    # 3 gen: la cassa del 2 gen (1,0) per il 3,6% / 360 per 1 giorno; 6 gen: la cassa del 3 gen (0,5) per il 3,6% / 360 per 3 giorni
    # (il 7,2% del 6 gennaio vale solo dal giorno dopo)
    assert c["g"]["costi"].tolist() == pytest.approx([0.0, 0.001 + 0.0001, -0.002 + 0.00015])


def test_senza_serie_non_si_tocca_niente_e_la_serie_accanto_si_corregge():
    assert rc.al_tasso({"g": None}, pd.Series(dtype=float)) == {"g": None}
    giorni = [date(2020, 1, 2), date(2020, 1, 3)]
    r = Risultato()
    r.cassa = {giorni[0]: 1.0, giorni[1]: 1.0}
    tassi = pd.Series([3.6], index=[date(2019, 12, 31)])
    zero = pd.Series([0.0, 0.0], index=giorni)
    c = rc.al_tasso({"g": {"costi": zero}, "out": {"costi": r}, "accanto": {"g": {"costi": zero}, "out": {"costi": r}}}, tassi)
    assert c["accanto"]["g"]["costi"].tolist() == pytest.approx([0.0, 0.0001])


def test_senza_fred_ci_si_ferma(monkeypatch):
    def rotto():
        raise ConnectionError("giù")
    monkeypatch.setattr(rc, "dtb3", rotto)
    with pytest.raises(SystemExit, match="riesame della prova 055 fermato"):
        rc.tassi_dei_buoni("055")
    t, fonte = rc.tassi_dei_buoni("055", finta=True)
    assert "contanti a zero" in fonte and float(t.sum()) == 0.0


def test_un_dtb3_che_non_copre_il_periodo_ferma():
    vecchio = pd.Series([1.0], index=[date(2015, 1, 2)])
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(rc, "dtb3", lambda: vecchio)
        with pytest.raises(SystemExit):
            rc.tassi_dei_buoni("056")


def test_oltre_i_contanti_toglie_il_tasso_del_giorno_e_i_contanti_fermi_fanno_zero():
    giorni = [date(2020, 1, 2), date(2020, 1, 3), date(2020, 1, 6)]
    tassi = pd.Series([3.6, 3.6], index=[date(2019, 12, 31), date(2020, 1, 2)])
    solo_contanti = rc.al_tasso({"g": {"costi": pd.Series(0.0, index=giorni)}, "out": {"costi": type("R", (), {"cassa": dict.fromkeys(giorni, 1.0)})()}},
                                tassi)["g"]["costi"]
    assert rc.oltre_i_contanti(solo_contanti, tassi).tolist() == pytest.approx([0.0, 0.0, 0.0])
    g = pd.Series([0.01, 0.002, 0.003], index=giorni)
    assert rc.oltre_i_contanti(g, tassi).tolist() == pytest.approx([0.01, 0.002 - 0.0001, 0.003 - 0.0003])
