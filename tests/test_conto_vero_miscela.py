"""La miscela F5 e G11 metà e metà per il conto vero (`bot/portafoglio/miscela.py`; il proprietario, 18 dicembre 2026: «F5 e prepara la
miscela»). Il conto vero resta su F5: questi test provano la miscela con una sottoclasse, come `tests/test_conto_vero_g1.py` prova G1.
Nessuna richiesta di rete vera: il Binance finto dei test del conto vero."""
from __future__ import annotations

import tests.conftest  # noqa: F401  (stesso isolamento della suite: prima di ogni import di bot)

import json

import pytest

from bot.portafoglio import conto_vero as cv
from bot.portafoglio import miscela as mi
from tests import test_conto_vero as T
from tests.test_demo_binance import _post

LUNEDI = mi.lunedi_di(T.GIORNO)                   # lunedì 19 ottobre 2026 (T.GIORNO è sabato 24)
F5 = {"AUSDT": 0.6, "BUSDT": -0.6}
G11 = {"AUSDT": 0.4, "BUSDT": -0.2}
MISTA = {"AUSDT": 0.5, "BUSDT": -0.4}


def _scrivi(f, giorno, pesi):
    f.write_text(json.dumps({"ultimo_lunedi": giorno, "pesi": pesi, "altro": "non letto"}))


# ---- la composizione ---------------------------------------------------------------------------------------------------------------
def test_il_lunedi_di_un_giorno():
    assert mi.lunedi_di(4) == 4 and mi.lunedi_di(10) == 4 and mi.lunedi_di(11) == 11     # 1970: lunedì 5 e lunedì 12 gennaio
    assert mi.lunedi_di(20745) == 20745 and mi.lunedi_di(20751) == 20745 and mi.lunedi_di(20752) == 20752


def test_meta_e_meta_con_la_posizione_netta():
    d = mi.componi({"ultimo_lunedi": LUNEDI, "pesi": {**F5, "CUSDT": 0.2}}, {"ultimo_lunedi": T.GIORNO, "pesi": {**G11, "CUSDT": -0.2}})
    assert d["ultimo_lunedi"] == T.GIORNO and d["strategia"] == "F5+G11"
    assert d["pesi"] == pytest.approx(MISTA) and "CUSDT" not in d["pesi"]          # C si annulla: nessuna posizione
    assert d["decisioni"] == {"F5": LUNEDI, "G11": T.GIORNO} and d["quote"] == {"F5": 0.5, "G11": 0.5}


def test_serve_f5_della_settimana_del_giorno():
    g11 = {"ultimo_lunedi": LUNEDI + 7, "pesi": G11}                              # il lunedì dopo
    assert mi.componi({"ultimo_lunedi": LUNEDI, "pesi": F5}, g11) is None           # il lunedì si aspetta F5 nuova
    assert mi.componi({"ultimo_lunedi": LUNEDI + 7, "pesi": F5}, g11) is not None
    assert mi.componi({"ultimo_lunedi": LUNEDI - 7, "pesi": F5}, {"ultimo_lunedi": T.GIORNO, "pesi": G11}) is None   # F5 ferma
    assert mi.componi({"ultimo_lunedi": LUNEDI + 7, "pesi": F5}, {"ultimo_lunedi": T.GIORNO, "pesi": G11}) is None   # F5 nel futuro


@pytest.mark.parametrize("f5,g11", [
    ({}, {"ultimo_lunedi": T.GIORNO, "pesi": G11}),
    ({"ultimo_lunedi": LUNEDI, "pesi": {}}, {"ultimo_lunedi": T.GIORNO, "pesi": G11}),
    ({"ultimo_lunedi": LUNEDI, "pesi": F5}, {"ultimo_lunedi": T.GIORNO, "pesi": {"AUSDT": "x"}}),
    ({"ultimo_lunedi": LUNEDI, "pesi": F5}, {"ultimo_lunedi": T.GIORNO, "pesi": {"AUSDT": float("nan")}}),
    ({"ultimo_lunedi": "domani", "pesi": F5}, {"ultimo_lunedi": T.GIORNO, "pesi": G11}),
    ({"ultimo_lunedi": LUNEDI, "pesi": [0.5]}, {"ultimo_lunedi": T.GIORNO, "pesi": G11}),
])
def test_una_parte_rotta_non_fa_una_decisione(f5, g11):
    assert mi.componi(f5, g11) is None


def test_il_file_si_scrive_solo_con_una_decisione_nuova(tmp_path):
    f5, g11, out = tmp_path / "f5.json", tmp_path / "g11.json", tmp_path / "miscela.json"
    assert mi.aggiorna(f5, g11, out) is None and not out.exists()                   # niente file del paper: niente decisione
    _scrivi(f5, LUNEDI, F5)
    _scrivi(g11, T.GIORNO, G11)
    assert mi.aggiorna(f5, g11, out)["ultimo_lunedi"] == T.GIORNO
    scritto = json.loads(out.read_text())
    assert scritto["pesi"] == pytest.approx(MISTA) and not (tmp_path / "miscela.json.tmp").exists()
    prima = out.stat().st_mtime_ns
    mi.aggiorna(f5, g11, out)
    assert out.stat().st_mtime_ns == prima                                         # uguale: non si riscrive
    _scrivi(g11, LUNEDI + 7, G11)                                                  # il lunedì dopo, F5 non ancora nuova
    assert mi.aggiorna(f5, g11, out) is None and json.loads(out.read_text())["ultimo_lunedi"] == T.GIORNO
    g11.write_text("{rotto")
    assert mi.aggiorna(f5, g11, out) is None and json.loads(out.read_text())["ultimo_lunedi"] == T.GIORNO


# ---- il conto vero con la miscela ------------------------------------------------------------------------------------------------
def test_la_strategia_di_serie_resta_f5_e_la_miscela_e_fissata():
    """Il proprietario, 18 dicembre 2026: F5 per gennaio; la miscela pronta ma spenta. Cambiare queste righe va spiegato e approvato."""
    assert cv.STRATEGIA == "F5" and cv.ContoVeroG1.STRATEGIA == "F5" and cv.RIPARTE_IL_LUNEDI is False
    m = cv.STRATEGIE["F5+G11"]
    assert m["file"].name == "miscela_f5_g11.json" and m["eta_s"] == 26 * 3600 and m["riparte_il_lunedi"] is True
    assert mi.QUOTE == {"F5": 0.5, "G11": 0.5}
    assert cv.FILE_PAPER_F5.name == "paper_f5.json" and cv.FILE_PAPER_G11.name == "paper_g11.json"


def _classe_miscela(tmp_path):
    class _ContoVeroMiscela(cv.ContoVeroG1):
        STRATEGIA = "F5+G11"
        ETA_MASSIMA_DECISIONE_S = cv.STRATEGIE["F5+G11"]["eta_s"]
        QUANDO_DECIDE = cv.STRATEGIE["F5+G11"]["quando"]
        RIPARTE_IL_LUNEDI = True

        def __init__(self, *a, **k):
            k.setdefault("file_f5", tmp_path / "paper_f5.json")
            k.setdefault("file_g11", tmp_path / "paper_g11.json")
            super().__init__(*a, **k)
    return _ContoVeroMiscela


def _limiti(finto):
    return {q["symbol"]: (q["side"], q["quantity"]) for q in _post(finto) if q["type"] == "LIMIT"}


def test_la_miscela_manda_gli_stessi_ordini_della_decisione_composta(tmp_path, monkeypatch):
    """Il conto vero con la miscela, che compone il file dai due file del paper, manda gli stessi ordini del conto vero di F5 con
    nel file la decisione già composta a mano: la miscela cambia solo il file della decisione."""
    a, b = tmp_path / "miscela", tmp_path / "a_mano"
    a.mkdir()
    b.mkdir()
    # con la miscela: i due file del paper, la decisione del giorno dopo l'accensione
    monkeypatch.setattr(cv, "ContoVeroG1", _classe_miscela(a))
    _scrivi(a / "paper_f5.json", LUNEDI, F5)
    _scrivi(a / "paper_g11.json", T.GIORNO, G11)
    dm_, _, finto_m = T._conto(a, monkeypatch)
    dm_.tick(T.MEZZOGIORNO)
    assert json.loads((a / "g1.json").read_text())["pesi"] == pytest.approx(MISTA)   # il file composto al posto di quello del test
    dm_.tick(T.MEZZOGIORNO + 3700)
    _scrivi(a / "paper_g11.json", T.GIORNO + 1, G11)                               # domenica: G11 nuova, F5 della stessa settimana
    dm_.tick(T.DOPO)
    monkeypatch.undo()
    # a mano: il conto vero di serie con la decisione composta nel file
    d, _, finto = T._conto(b, monkeypatch, pesi=MISTA)
    T._fino_alla_decisione_dopo(d, b, pesi=MISTA)
    assert _limiti(finto_m) and _limiti(finto_m) == _limiti(finto)
    assert _limiti(finto_m)["AUSDT"][0] == "BUY" and _limiti(finto_m)["BUSDT"][0] == "SELL"


def test_il_lunedi_la_miscela_aspetta_f5_nuova(tmp_path, monkeypatch):
    monkeypatch.setattr(cv, "ContoVeroG1", _classe_miscela(tmp_path))
    _scrivi(tmp_path / "paper_f5.json", LUNEDI, F5)
    _scrivi(tmp_path / "paper_g11.json", T.GIORNO, G11)
    d, _, finto = T._conto(tmp_path, monkeypatch)
    d.tick(T.MEZZOGIORNO)
    d.tick(T.MEZZOGIORNO + 3700)
    lunedi = LUNEDI + 7
    _scrivi(tmp_path / "paper_g11.json", lunedi, G11)
    d.tick(lunedi * 86400.0 + 400)
    assert json.loads((tmp_path / "g1.json").read_text())["ultimo_lunedi"] == T.GIORNO   # F5 del lunedì non ancora scritta
    assert not _limiti(finto)
    _scrivi(tmp_path / "paper_f5.json", lunedi, F5)
    d.tick(lunedi * 86400.0 + 500)
    assert json.loads((tmp_path / "g1.json").read_text())["ultimo_lunedi"] == lunedi
    assert _limiti(finto)


# ---- dopo lo stop sul conto la miscela riparte il lunedì dopo (C387: il giro intero, uno stop per ogni giorno della settimana) ----
M0 = 20780                                    # lunedì 23 novembre 2026
assert mi.lunedi_di(M0) == M0


def _giorno(g, ore=0.0, sec=360):
    return g * 86400.0 + ore * 3600 + sec


def _paper(tmp_path, giorno):
    """I due file del paper della decisione del giorno: G11 di quel giorno, F5 del lunedì della sua settimana."""
    _scrivi(tmp_path / "paper_f5.json", mi.lunedi_di(giorno), F5)
    _scrivi(tmp_path / "paper_g11.json", giorno, G11)


def _conto_miscela(tmp_path, monkeypatch, finto=None):
    monkeypatch.setattr(cv, "ContoVeroG1", _classe_miscela(tmp_path))
    return T._conto(tmp_path, monkeypatch, finto)


def _stop_il_giorno(tmp_path, monkeypatch, giorno_stop):
    """Acceso la domenica prima di M0, un ribilancio ogni giorno fino al giorno dello stop; quel giorno il conto sale a 430 e poi scende
    a 270: lo stop chiude tutto, e il conto è vuoto mezz'ora dopo."""
    finto = T._Vero()
    finto.posizioni_vive = True
    d, fb, finto = _conto_miscela(tmp_path, monkeypatch, finto)
    _paper(tmp_path, M0 - 1)
    d.tick(_giorno(M0 - 1, 12))
    for g in range(M0, giorno_stop + 1):
        _paper(tmp_path, g)
        d.tick(_giorno(g))
        d.tick(_giorno(g, 1, 400))
    assert _limiti(finto)                                # ha comprato prima dello stop
    finto.equity, finto.non_realizzato = "430", 150.0
    d.tick(_giorno(giorno_stop, 10))
    finto.equity, finto.non_realizzato = "270", -10.0
    d.tick(_giorno(giorno_stop, 12))
    assert d.carica()["fermo"]["motivo"].startswith("stop sul conto")
    d.tick(_giorno(giorno_stop, 12, 500))
    assert d.carica()["fermo"].get("vuoto")
    return d, fb, finto


def _ordini_limite(finto):
    return [q for q in _post(finto) if q.get("type") == "LIMIT"]


@pytest.mark.parametrize("giorno_stop", range(M0, M0 + 7))
def test_dopo_lo_stop_la_miscela_compra_solo_il_lunedi_dopo(tmp_path, monkeypatch, giorno_stop):
    d, fb, finto = _stop_il_giorno(tmp_path, monkeypatch, giorno_stop)
    lunedi_dopo = M0 + 7
    n = len(_ordini_limite(finto))
    for g in range(giorno_stop + 1, lunedi_dopo):        # ogni giorno il paper decide, il conto riparte da solo ma non compra
        _paper(tmp_path, g)
        d.tick(_giorno(g, 0, 120))
        d.tick(_giorno(g))
        d.tick(_giorno(g, 12))
        assert len(_ordini_limite(finto)) == n, f"ha comprato il giorno {g}"
        assert not d.carica().get("fermo")              # ripartito da solo
    if giorno_stop == M0 + 6:                            # stop di domenica: riparte il lunedì a mezzanotte
        d.tick(_giorno(lunedi_dopo, 0, 120))
    st = d.carica()
    assert not st.get("fermo") and int(st.get("compra_dal") or 0) == lunedi_dopo
    assert int(st.get("ultimo_giorno") or 0) < lunedi_dopo                # mai un giorno nel futuro (problema 45)
    assert fb.get_rtdb("/conto_vero/ripartenza_da_sola")["compra_alla_decisione_dopo_il"] == "2026-11-29"
    _paper(tmp_path, lunedi_dopo)
    d.tick(_giorno(lunedi_dopo))
    assert len(_ordini_limite(finto)) > n                # il lunedì dopo compra
    assert "compra_dal" not in d.carica()


def test_un_riavvio_durante_l_attesa_aspetta_lo_stesso_il_lunedi(tmp_path, monkeypatch):
    d, fb, finto = _stop_il_giorno(tmp_path, monkeypatch, M0 + 2)     # stop di mercoledì
    _paper(tmp_path, M0 + 3)
    d.tick(_giorno(M0 + 3, 0, 120))
    d.tick(_giorno(M0 + 3))
    n = len(_ordini_limite(finto))
    nuovo = cv.ContoVeroG1(fb, cliente=d._cliente, file_stato=tmp_path / "st.json", file_g1=tmp_path / "g1.json",
                           interruttore=tmp_path / "conto_vero_acceso", file_chiudi=tmp_path / "chiudi",
                           file_capitale=tmp_path / "conto_vero_capitale", verifica_codice=lambda: None)
    T._orologio_del_giro(nuovo)
    for g in (M0 + 4, M0 + 5, M0 + 6):
        _paper(tmp_path, g)
        nuovo.tick(_giorno(g))
        assert len(_ordini_limite(finto)) == n
    _paper(tmp_path, M0 + 7)
    nuovo.tick(_giorno(M0 + 7))
    assert len(_ordini_limite(finto)) > n


def test_compra_dal_e_fra_i_numeri_controllati_della_copia():
    with pytest.raises(ValueError):
        cv.ContoVeroG1._controlla_la_copia({"compra_dal": float("nan")})
    cv.ContoVeroG1._controlla_la_copia({"compra_dal": M0 + 7})


def test_con_f5_lo_stop_non_scrive_compra_dal(tmp_path, monkeypatch):
    d, _, _ = T._conto(tmp_path, monkeypatch)
    assert d._compra_dal_dopo_lo_stop(M0 + 2) is None
    st = {}
    assert d._aspetta_il_lunedi(st, M0 + 3) is False and st == {}


# ---- le guardie (revisione del 18 dicembre: C388, C390) ----------------------------------------------------------------------------
def test_la_miscela_non_riscrive_mai_un_file_del_paper(tmp_path, monkeypatch, capsys):
    classe = _classe_miscela(tmp_path)
    monkeypatch.setattr(cv, "ContoVeroG1", classe)
    _paper(tmp_path, T.GIORNO)
    d, _, _ = T._conto(tmp_path, monkeypatch)
    d.file_g1 = tmp_path / "paper_f5.json"            # per errore il file della decisione è quello del paper di F5
    prima = d.file_g1.read_text()
    d.tick(T.MEZZOGIORNO)
    assert d.file_g1.read_text() == prima and "file del paper" in capsys.readouterr().out


def test_un_errore_della_miscela_non_ferma_il_giro(tmp_path, monkeypatch):
    monkeypatch.setattr(cv, "ContoVeroG1", _classe_miscela(tmp_path))
    d, _, _ = T._conto(tmp_path, monkeypatch)

    def rotta(*a, **k):
        raise OSError("disco")
    monkeypatch.setattr(mi, "aggiorna", rotta)
    giri = []
    monkeypatch.setattr(d, "_giro_del_conto_vero", lambda now: giri.append(now))
    d.tick(T.MEZZOGIORNO)
    assert giri == [T.MEZZOGIORNO]


def test_una_scrittura_a_meta_lascia_il_file_di_prima(tmp_path, monkeypatch):
    f5, g11, out = tmp_path / "f5.json", tmp_path / "g11.json", tmp_path / "miscela.json"
    _scrivi(f5, LUNEDI, F5)
    _scrivi(g11, T.GIORNO, G11)
    mi.aggiorna(f5, g11, out)
    prima = out.read_text()
    _scrivi(g11, T.GIORNO + 1, G11)

    def guasto(a, b):
        raise OSError("disco pieno")
    monkeypatch.setattr(mi.os, "replace", guasto)
    with pytest.raises(OSError):
        mi.aggiorna(f5, g11, out)
    assert out.read_text() == prima


def test_con_f5_il_giro_non_tocca_i_file_del_paper_ne_quello_della_decisione(tmp_path, monkeypatch):
    """C388: i due file del paper in ``tmp_path`` (non quelli di serie, che nella sessione non esistono)."""
    _paper(tmp_path, T.GIORNO)
    d, _, _ = T._conto(tmp_path, monkeypatch)
    d.file_f5, d.file_g11 = tmp_path / "paper_f5.json", tmp_path / "paper_g11.json"
    testi = {f: f.read_text() for f in (tmp_path / "g1.json", d.file_f5, d.file_g11)}
    d.tick(T.MEZZOGIORNO)
    assert {f: f.read_text() for f in testi} == testi
