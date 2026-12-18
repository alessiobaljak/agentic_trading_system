"""Test della regola sul VIX: python -m pytest stock/servizio -q"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import strategia_vix as sv  # noqa: E402


def test_premio_come_pandas():
    import numpy as np
    import pandas as pd
    c = [100, 101, 99, 102, 103, 101, 104, 105, 103, 106, 107]
    vol = pd.Series(c).pct_change().dropna().std() * np.sqrt(252) * 100
    assert sv.premio(20.0, c) == pytest.approx(400 - vol ** 2)


def test_premio_servono_undici_chiusure():
    with pytest.raises(sv.Fermo):
        sv.premio(20.0, [100] * 10)


def test_quote_con_margine():
    assert sv.quote_da_comprare(100000, 600.0) == 163
    assert sv.quote_da_comprare(-5, 600.0) == 0
    # anche se oggi lo SPY sale dell'1,9%, la posizione resta dentro il conto
    assert 163 * 600.0 * 1.019 < 100000


def test_fermo_illeggibile_vale_come_fermo(tmp_path, monkeypatch):
    assert sv.fermo_presente(tmp_path / "manca") is False
    (tmp_path / "c").write_text("")
    assert sv.fermo_presente(tmp_path / "c") is True
    def nega(self, *a, **k):
        raise PermissionError("negato")
    monkeypatch.setattr(sv.Path, "stat", nega)
    assert sv.fermo_presente(tmp_path / "manca") is True


def test_finestra():
    from zoneinfo import ZoneInfo
    ny = ZoneInfo("America/New_York")
    ch = datetime(2026, 12, 14, 16, 0, tzinfo=ny)
    assert sv.in_finestra(datetime(2026, 12, 14, 15, 42, tzinfo=ny), ch)
    assert not sv.in_finestra(datetime(2026, 12, 14, 15, 50, tzinfo=ny), ch)
    assert not sv.in_finestra(datetime(2026, 12, 14, 15, 30, tzinfo=ny), ch)


def test_decidi_rifiuta_dati_vecchi():
    spy = [("2026-12-10", 100.0)] * 11
    with pytest.raises(sv.Fermo):
        sv.decidi({"2026-12-11": 15.0}, spy, "2026-12-11")


def test_vix_cboe():
    t = "DATE,OPEN,HIGH,LOW,CLOSE\n12/11/2026,15,16,14,15.5\n"
    assert sv.vix_cboe(t) == {"2026-12-11": 15.5}


class _Alpaca:
    def __init__(self, posizioni, aperta=True, aperti=None, ultimo=600.0, valore="100000"):
        self.ordini, self._pos, self._aperta, self._aperti, self._ultimo = [], posizioni, aperta, aperti or [], ultimo
        self._valore = valore

    def ultimo_prezzo(self, s):
        return self._ultimo

    def leggi(self, p, par=None):
        return {"/v2/clock": {"is_open": self._aperta, "next_close": "2026-12-14T16:00:00-05:00"},
                "/v2/calendar": [{"date": "2026-12-10"}, {"date": "2026-12-11"}, {"date": "2026-12-14"}],
                "/v2/account": {"equity": self._valore},
                "/v2/positions": self._pos, "/v2/orders": self._aperti}[p]

    def ordina_alla_chiusura(self, s, q, lato, idc):
        self.ordini.append((s, q, lato, idc))
        return {"side": lato, "status": "accepted", "id": "x"}


def _dati(simbolo, inizio, fine):
    giorni = ["2026-11-%02d" % d for d in (25, 26, 28)] + ["2026-12-%02d" % d for d in (1, 2, 3, 4, 7, 8, 9, 10, 11)]
    return {"bars": [{"t": g + "T05:00:00Z", "c": 600.0 + i * 0.1} for i, g in enumerate(giorni)]}


class _Http:
    def get(self, url, **k):
        class R:
            status_code = 200
            text = "DATE,OPEN,HIGH,LOW,CLOSE\n12/11/2026,15,16,14,15.0\n"
        return R()


def test_giro_compra_una_volta_sola(monkeypatch, tmp_path):
    monkeypatch.setattr(sv, "INTERRUTTORE", tmp_path / "FERMA")
    a = _Alpaca([])
    adesso = datetime(2026, 12, 14, 20, 42, tzinfo=timezone.utc)   # 15:42 a New York
    fatti = set()
    st = sv.giro_strategia(a, _dati, _Http(), adesso, fatti)
    # conto da 100.000: valore usato 10.000 (tetto del 18 dicembre); 98% di 10.000 / 601,1 (la chiusura di ieri, più alta dell'ultimo) = 16
    assert st["acceso"] and st["valore_usato"] == 10000 and a.ordini == [("SPY", 16, "buy", "vix-premio-2026-12-14")]
    st2 = sv.giro_strategia(a, _dati, _Http(), adesso, fatti)
    assert len(a.ordini) == 1 and st2["nota"] == "ordine di oggi già deciso"


def test_interruttore_e_posizioni_estranee(monkeypatch, tmp_path):
    f = tmp_path / "FERMA"
    f.write_text("")
    monkeypatch.setattr(sv, "INTERRUTTORE", f)
    adesso = datetime(2026, 12, 14, 20, 42, tzinfo=timezone.utc)
    with pytest.raises(sv.Fermo):
        sv.giro_strategia(_Alpaca([]), _dati, _Http(), adesso, set())
    f.unlink()
    with pytest.raises(sv.Fermo):
        sv.giro_strategia(_Alpaca([{"symbol": "AAPL", "qty": "1"}]), _dati, _Http(), adesso, set())


def test_niente_ribilanciamento_se_gia_dentro(monkeypatch, tmp_path):
    monkeypatch.setattr(sv, "INTERRUTTORE", tmp_path / "FERMA")
    a = _Alpaca([{"symbol": "SPY", "qty": "16"}], ultimo=620.0)   # 16 × 620 = 9.920, sotto il tetto
    st = sv.giro_strategia(a, _dati, _Http(), datetime(2026, 12, 14, 20, 42, tzinfo=timezone.utc), set())
    assert st["acceso"] and a.ordini == []


def test_prezzo_di_oggi_piu_alto_usa_il_piu_alto(monkeypatch, tmp_path):
    monkeypatch.setattr(sv, "INTERRUTTORE", tmp_path / "FERMA")
    a = _Alpaca([], ultimo=650.0)
    sv.giro_strategia(a, _dati, _Http(), datetime(2026, 12, 14, 20, 42, tzinfo=timezone.utc), set())
    assert a.ordini[0][1] == 15 and 15 * 650.0 <= 10000


def test_ordini_aperti_fermano(monkeypatch, tmp_path):
    monkeypatch.setattr(sv, "INTERRUTTORE", tmp_path / "FERMA")
    with pytest.raises(sv.Fermo):
        sv.giro_strategia(_Alpaca([], aperti=[{"id": "x"}]), _dati, _Http(), datetime(2026, 12, 14, 20, 42, tzinfo=timezone.utc), set())


def test_segnale_spento_vende_tutto(monkeypatch, tmp_path):
    monkeypatch.setattr(sv, "INTERRUTTORE", tmp_path / "FERMA")

    class _HttpAlto:
        def get(self, url, **k):
            class R:
                status_code = 200
                text = "DATE,OPEN,HIGH,LOW,CLOSE\n12/11/2026,0,0,0,0.0\n"   # VIX quasi zero: premio negativo
            return R()
    a = _Alpaca([{"symbol": "SPY", "qty": "150"}])
    st = sv.giro_strategia(a, _dati, _HttpAlto(), datetime(2026, 12, 14, 20, 42, tzinfo=timezone.utc), set())
    assert not st["acceso"] and a.ordini == [("SPY", 150, "sell", "vix-premio-2026-12-14")]


def test_leggi_vix_indirizzo_e_agente():
    """15 dic 2026: la Cboe serve il file da cdn-api.cboe.com; Yahoo vuole un agente da browser."""
    assert sv.FONTE_VIX.startswith("https://cdn-api.cboe.com/")
    chiamate = []

    class Risposta:
        def __init__(self, codice, testo=""):
            self.status_code, self.text = codice, testo

        def json(self):
            return {"chart": {"result": [{"timestamp": [], "indicators": {"quote": [{"close": []}]}}]}}

    class Http:
        def get(self, url, timeout, allow_redirects, headers):
            chiamate.append((url, allow_redirects, headers["User-Agent"]))
            if "cboe" in url:
                return Risposta(200, "DATE,OPEN,HIGH,LOW,CLOSE\n12/11/2026,1,2,1,15.5\n")
            return Risposta(429)

    v, fonte = sv.leggi_vix(Http())
    assert v == {"2026-12-11": 15.5} and fonte == "cdn-api.cboe.com"
    assert chiamate == [(sv.FONTE_VIX, False, "ricerca-azioni/1.0")]


def test_chiusure_spy_non_chiede_oggi():
    """16 dic 2026: la richiesta delle barre finisce a ieri, mai a oggi (Alpaca gratuito risponde 403 ai dati recenti)."""
    chieste = []

    def dati(simbolo, inizio, fine):
        chieste.append(fine)
        return _dati(simbolo, inizio, fine)

    spy = sv.chiusure_spy(dati, "2026-12-11")
    assert chieste == ["2026-12-11"] and spy[-1][0] == "2026-12-11"


ADESSO = datetime(2026, 12, 14, 20, 42, tzinfo=timezone.utc)   # 15:42 a New York


def test_tetto_valore_usato():
    assert sv.TETTO_CAPITALE == 10_000
    assert sv.valore_usato(29_000) == 10_000 and sv.valore_usato(8_000) == 8_000 and sv.valore_usato(-5) == 0


def test_tetto_dentro_con_42_quote_vende_la_parte_sopra(monkeypatch, tmp_path):
    """18 dic 2026: conto da 29.000 $ con 42 quote e segnale «dentro» → si vende fino a stare sotto i 10.000 $, nessun acquisto."""
    monkeypatch.setattr(sv, "INTERRUTTORE", tmp_path / "FERMA")
    a = _Alpaca([{"symbol": "SPY", "qty": "42"}], ultimo=690.0, valore="29000")
    st = sv.giro_strategia(a, _dati, _Http(), ADESSO, set())
    assert st["acceso"] and st["valore_usato"] == 10000
    assert len(a.ordini) == 1 and a.ordini[0][2] == "sell" and a.ordini[0][3] == "vix-premio-2026-12-14"
    restano = 42 - a.ordini[0][1]
    assert 0 < restano and restano * 690.0 <= 10000 and restano == 14   # floor(9.800 / 690) = 14: si vendono 28 quote


def test_tetto_conto_piccolo_usa_il_conto(monkeypatch, tmp_path):
    monkeypatch.setattr(sv, "INTERRUTTORE", tmp_path / "FERMA")
    a = _Alpaca([], ultimo=600.0, valore="8000")
    st = sv.giro_strategia(a, _dati, _Http(), ADESSO, set())
    assert st["valore_usato"] == 8000 and a.ordini == [("SPY", 13, "buy", "vix-premio-2026-12-14")]   # floor(7.840 / 601,1) = 13


def test_tetto_fuori_vende_tutto_e_resta_a_zero(monkeypatch, tmp_path):
    monkeypatch.setattr(sv, "INTERRUTTORE", tmp_path / "FERMA")

    class _HttpBasso:
        def get(self, url, **k):
            class R:
                status_code = 200
                text = "DATE,OPEN,HIGH,LOW,CLOSE\n12/11/2026,0,0,0,0.0\n"
            return R()
    a = _Alpaca([{"symbol": "SPY", "qty": "42"}], ultimo=690.0, valore="29000")
    st = sv.giro_strategia(a, _dati, _HttpBasso(), ADESSO, set())
    assert not st["acceso"] and a.ordini == [("SPY", 42, "sell", "vix-premio-2026-12-14")]
    vuoto = _Alpaca([], valore="29000")
    sv.giro_strategia(vuoto, _dati, _HttpBasso(), ADESSO, set())
    assert vuoto.ordini == []


def _dentro_con(quote, prezzo, monkeypatch, tmp_path):
    monkeypatch.setattr(sv, "INTERRUTTORE", tmp_path / "FERMA")
    a = _Alpaca([{"symbol": "SPY", "qty": str(quote)}], ultimo=prezzo, valore="29000")
    st = sv.giro_strategia(a, _dati, _Http(), ADESSO, set())
    assert st["acceso"]
    return a.ordini


def test_tetto_posizione_a_10500_nessun_ordine(monkeypatch, tmp_path):
    assert _dentro_con(15, 700.0, monkeypatch, tmp_path) == []   # 10.500 $: sotto gli 11.000, nessuna vendita


def test_tetto_posizione_a_11500_vende_fino_al_tetto(monkeypatch, tmp_path):
    ordini = _dentro_con(16, 718.75, monkeypatch, tmp_path)   # 16 × 718,75 = 11.500 $: sopra gli 11.000
    assert len(ordini) == 1 and ordini[0][2] == "sell"
    restano = 16 - ordini[0][1]
    assert restano == 13 and restano * 718.75 <= 10000   # floor(9.800 / 718,75) = 13
