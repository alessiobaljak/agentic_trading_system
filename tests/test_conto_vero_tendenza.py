"""F5 con la tendenza e il tetto al 50% per il conto vero: PRONTA E SPENTA (23 dicembre 2026), perché il 4 gennaio 2027 il proprietario
scelga fra F5 e questa senza aspettare il codice. Il conto vero resta su F5; qui si prova con una sottoclasse, come la miscela in
`tests/test_conto_vero_miscela.py`. Nessuna richiesta di rete vera: il Binance finto dei test del conto vero."""
from __future__ import annotations

import tests.conftest  # noqa: F401  (stesso isolamento della suite: prima di ogni import di bot)

import json

import pytest

from bot.portafoglio import conto_vero as cv
from bot.portafoglio import demo_binance_2 as d2
from bot.portafoglio import f5
from bot.portafoglio.f5 import PaperF5TB
from tests import test_conto_vero as T
from tests.test_demo_binance import _post
from tests.test_paper_f5 import _Finto

PESI = {"AUSDT": 0.5, "BUSDT": -0.5}
M0 = 20780                                    # lunedì 23 novembre 2026
M1 = M0 + 7


def test_la_tendenza_e_pronta_ma_spenta_e_legge_il_file_del_suo_paper():
    """Accendere questa riga (`STRATEGIA`) vuol dire soldi veri su un'altra strategia: la decide solo il proprietario."""
    assert cv.STRATEGIA == "F5" and cv.ContoVeroG1.STRATEGIA == "F5" and cv.FILE_STRATEGIA == cv.FILE_PAPER_F5
    assert set(cv.STRATEGIE) == {"F5", cv.STRATEGIA_TENDENZA, "F5+G11"}
    t = cv.STRATEGIE[cv.STRATEGIA_TENDENZA]
    assert t["file"] == PaperF5TB.FILE_DI_SERIE and t["file"].name == "paper_f5tb.json"      # il 50%, non il 30% (paper_f5tc)
    suoi = ("file", "peso_massimo")                                  # C445: il limite per moneta è il tetto del suo paper, non il 90% di F5
    assert {k: v for k, v in t.items() if k not in suoi} == {k: v for k, v in cv.STRATEGIE["F5"].items() if k not in suoi}   # il lunedì
    assert cv.STRATEGIA_TENDENZA == d2.DemoF5TC.STRATEGIA and t["file"] == d2.FILE_DECISIONE   # la stessa del secondo demo


def test_il_tetto_del_paper_sta_dentro_i_limiti_del_conto_vero():
    assert PaperF5TB.TETTO == 0.50 <= cv.PESO_MASSIMO_MONETA and cv.SOMMA_PESI_MASSIMA == 3.0
    # C445 (24 dicembre 2026): un punto sopra il tetto del paper, lo stesso numero sul secondo demo; F5 e la miscela restano al 90%
    assert cv.STRATEGIE[cv.STRATEGIA_TENDENZA]["peso_massimo"] == d2.DemoF5TC.PESO_MASSIMO_MONETA == 0.51
    assert cv.STRATEGIE["F5"]["peso_massimo"] == cv.STRATEGIE["F5+G11"]["peso_massimo"] == cv.PESO_MASSIMO_MONETA == 0.90
    assert [cv.STRATEGIE[k]["decide_il_lunedi"] for k in ("F5", cv.STRATEGIA_TENDENZA, "F5+G11")] == [True, True, False]   # C443


def _classe_tendenza():
    class _ContoVeroTendenza(cv.ContoVeroG1):
        STRATEGIA = cv.STRATEGIA_TENDENZA
        ETA_MASSIMA_DECISIONE_S = cv.STRATEGIE[cv.STRATEGIA_TENDENZA]["eta_s"]
        QUANDO_DECIDE = cv.STRATEGIE[cv.STRATEGIA_TENDENZA]["quando"]
        RIPARTE_IL_LUNEDI = cv.STRATEGIE[cv.STRATEGIA_TENDENZA]["riparte_il_lunedi"]
        DECIDE_IL_LUNEDI = cv.STRATEGIE[cv.STRATEGIA_TENDENZA]["decide_il_lunedi"]
        PESO_MASSIMO_MONETA = cv.STRATEGIE[cv.STRATEGIA_TENDENZA]["peso_massimo"]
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


@pytest.mark.parametrize("peso, ordini", [(0.505, True), (0.70, False)])
def test_c445_una_moneta_oltre_il_tetto_ferma_gli_ordini(tmp_path, monkeypatch, peso, ordini):
    """C445: se un errore del tetto lasciasse una moneta al 70%, il controllo indipendente rifiuta la decisione (con F5 passerebbe:
    il suo limite è il 90%) e lo dice; un punto di margine sopra il 50% passa."""
    pesi = {"AUSDT": peso, "BUSDT": -0.5}
    monkeypatch.setattr(cv, "ContoVeroG1", _classe_tendenza())
    d, fb, finto = T._conto(tmp_path, monkeypatch, pesi=PESI)
    T._fino_alla_decisione_dopo(d, tmp_path, pesi=pesi)
    allarme = fb.get_rtdb("/conto_vero/allarmi/pesi")
    if ordini:
        assert _limiti(finto) and allarme is None
    else:
        assert _limiti(finto) == {} and "oltre il 51%" in allarme["testo"]


# ---- C444: la catena del lunedì, dal paper di F5 a quello col tetto al 50% al conto vero ----
def _catena(tmp_path):
    """Il vero PaperF5 (Binance finto dei suoi test) e il vero PaperF5TB che parte dalla sua decisione, come in `bot/main.py`."""
    finto_f5 = _Finto(M0)
    for nome in ("f5_acceso", "f5tb_acceso"):
        (tmp_path / nome).write_text("si")
    p = f5.PaperF5(None, chiedi=finto_f5, file_stato=tmp_path / "f5.json", interruttore=tmp_path / "f5_acceso", pausa_s=0.0)
    b = PaperF5TB(None, chiedi=finto_f5, file_stato=tmp_path / "g1.json", interruttore=tmp_path / "f5tb_acceso", pausa_s=0.0)
    b.fonte = p
    return finto_f5, p, b


def _lunedi(finto_f5, m, *chi):
    now = m * 86400.0 + 400
    finto_f5.m, finto_f5.adesso_ms = m, int(now * 1000)
    for paper in chi:
        paper._ultimo_tentativo = 0.0
        paper.tick(now)
    return now


def _conto_della_catena(tmp_path, monkeypatch):
    class _Vero(T._Vero):
        PREZZI = {f"C{i:02d}USDT": str(10.0 + i) for i in range(30)}
    monkeypatch.setattr(cv, "ContoVeroG1", _classe_tendenza())
    vero = _Vero(simboli=tuple(_Vero.PREZZI))
    d, fb, _ = T._conto(tmp_path, monkeypatch, vero, capitale="1000")
    return d, fb, vero


def test_c444_il_lunedi_f5_poi_il_tetto_poi_il_conto_vero(tmp_path, monkeypatch):
    finto_f5, p, b = _catena(tmp_path)
    d, fb, vero = _conto_della_catena(tmp_path, monkeypatch)
    _lunedi(finto_f5, M0, p, b)
    assert b.carica()["ultimo_lunedi"] == p.carica()["ultimo_lunedi"] == M0
    d.tick(M0 * 86400.0 + 2.5 * 86400)                  # acceso a metà settimana: niente fino al lunedì dopo
    assert _post(vero) == []
    for i, s in enumerate(sorted(finto_f5.funding)):
        finto_f5.funding[s] = 0.0001 * (15 - i)         # segnale capovolto
    now = _lunedi(finto_f5, M1, p, b)
    pesi = b.carica()["pesi"]
    assert b.carica()["ultimo_lunedi"] == M1 and pesi and max(abs(w) for w in pesi.values()) <= 0.50 + 1e-9
    d.tick(now + 5)
    lati = {s: v[0] for s, v in _limiti(vero).items()}
    assert lati == {s: "BUY" if w > 0 else "SELL" for s, w in pesi.items() if abs(w) * 1000 >= 5}   # la decisione del tetto, tutta
    assert d.carica()["ultimo_giorno"] == M1


def test_c444_se_f5_non_decide_il_conto_vero_tiene_le_posizioni_e_non_ordina(tmp_path, monkeypatch):
    """Il lunedì in cui F5 fallisce: F5TB aspetta (niente decisione sua), il conto vero non esegue niente e, nella settimana già
    eseguita, non si allarma nessuno."""
    finto_f5, p, b = _catena(tmp_path)
    d, fb, vero = _conto_della_catena(tmp_path, monkeypatch)
    _lunedi(finto_f5, M0, p, b)
    d.tick(M0 * 86400.0 + 2.5 * 86400)
    now = _lunedi(finto_f5, M1, p, b)
    d.tick(now + 5)
    d.tick(now + 3700)
    n = len(_post(vero))
    assert n and d.carica()["ultimo_giorno"] == M1

    def guasto(*a, **k):
        raise RuntimeError("guasto finto")
    monkeypatch.setattr(p, "pesi_del_lunedi", guasto)
    now = (M1 + 7) * 86400.0 + 400
    finto_f5.m, finto_f5.adesso_ms = M1 + 7, int(now * 1000)
    for paper in (p, b):
        paper._ultimo_tentativo = 0.0
        try:
            paper.tick(now)
        except RuntimeError:
            pass
    assert b.carica()["ultimo_lunedi"] == M1
    d.tick(now + 5)
    assert len(_post(vero)) == n and d.carica()["ultimo_giorno"] == M1
    assert fb.get_rtdb("/conto_vero/allarmi/decisione_g1") is None
