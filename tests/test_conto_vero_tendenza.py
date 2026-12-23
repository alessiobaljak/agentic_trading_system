"""F5 con la tendenza e il tetto al 50% per il conto vero: PRONTA E SPENTA (23 dicembre 2026), perché il 4 gennaio 2027 il proprietario
scelga fra F5 e questa senza aspettare il codice. Il conto vero resta su F5; qui si prova con una sottoclasse, come la miscela in
`tests/test_conto_vero_miscela.py`. Nessuna richiesta di rete vera: il Binance finto dei test del conto vero."""
from __future__ import annotations

import tests.conftest  # noqa: F401  (stesso isolamento della suite: prima di ogni import di bot)

import json

import pytest

from bot.portafoglio import conto_vero as cv
from bot.portafoglio import demo_binance_2 as d2
from bot.portafoglio.f5 import PaperF5TB
from tests import test_conto_vero as T
from tests.test_demo_binance import _post

PESI = {"AUSDT": 0.5, "BUSDT": -0.5}


def test_la_tendenza_e_pronta_ma_spenta_e_legge_il_file_del_suo_paper():
    """Accendere questa riga (`STRATEGIA`) vuol dire soldi veri su un'altra strategia: la decide solo il proprietario."""
    assert cv.STRATEGIA == "F5" and cv.ContoVeroG1.STRATEGIA == "F5" and cv.FILE_STRATEGIA == cv.FILE_PAPER_F5
    assert set(cv.STRATEGIE) == {"F5", cv.STRATEGIA_TENDENZA, "F5+G11"}
    t = cv.STRATEGIE[cv.STRATEGIA_TENDENZA]
    assert t["file"] == PaperF5TB.FILE_DI_SERIE and t["file"].name == "paper_f5tb.json"      # il 50%, non il 30% (paper_f5tc)
    assert {k: v for k, v in t.items() if k != "file"} == {k: v for k, v in cv.STRATEGIE["F5"].items() if k != "file"}   # il lunedì, come F5
    assert cv.STRATEGIA_TENDENZA == d2.DemoF5TC.STRATEGIA and t["file"] == d2.FILE_DECISIONE   # la stessa del secondo demo


def test_il_tetto_del_paper_sta_dentro_i_limiti_del_conto_vero():
    assert PaperF5TB.TETTO == 0.50 <= cv.PESO_MASSIMO_MONETA and cv.SOMMA_PESI_MASSIMA == 3.0


def _classe_tendenza():
    class _ContoVeroTendenza(cv.ContoVeroG1):
        STRATEGIA = cv.STRATEGIA_TENDENZA
        ETA_MASSIMA_DECISIONE_S = cv.STRATEGIE[cv.STRATEGIA_TENDENZA]["eta_s"]
        QUANDO_DECIDE = cv.STRATEGIE[cv.STRATEGIA_TENDENZA]["quando"]
        RIPARTE_IL_LUNEDI = cv.STRATEGIE[cv.STRATEGIA_TENDENZA]["riparte_il_lunedi"]
    return _ContoVeroTendenza


def _limiti(finto):
    return {q["symbol"]: (q["side"], q["quantity"]) for q in _post(finto) if q["type"] == "LIMIT"}


def test_con_la_tendenza_gli_stessi_ordini_di_f5_a_parita_di_pesi(tmp_path, monkeypatch):
    """La strategia cambia solo il file della decisione e i nomi nei messaggi: a parità di pesi gli ordini sono gli stessi di F5."""
    a, b = tmp_path / "tendenza", tmp_path / "f5"
    a.mkdir()
    b.mkdir()
    with monkeypatch.context() as m:
        m.setattr(cv, "ContoVeroG1", _classe_tendenza())
        d, _, finto_t = T._conto(a, m, pesi=PESI)
        T._fino_alla_decisione_dopo(d, a, pesi=PESI)
    d, _, finto = T._conto(b, monkeypatch, pesi=PESI)
    T._fino_alla_decisione_dopo(d, b, pesi=PESI)
    assert _limiti(finto_t) and _limiti(finto_t) == _limiti(finto)
    assert _limiti(finto_t)["AUSDT"][0] == "BUY" and _limiti(finto_t)["BUSDT"][0] == "SELL"
    assert json.loads((a / "g1.json").read_text())["pesi"] == pytest.approx(PESI)      # nessuno riscrive il file della decisione
