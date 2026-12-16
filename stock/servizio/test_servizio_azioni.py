"""Test del servizio delle azioni: python -m pytest stock/servizio -q"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import servizio_azioni as s  # noqa: E402

CHIAVE = "PKABCDEFGHIJKLMNOPQR"
SEGRETO = "x" * 40


def test_rifiuta_conto_vero():
    with pytest.raises(s.ErroreConfig):
        s.config_alpaca({"APCA_API_KEY_ID": CHIAVE, "APCA_API_SECRET_KEY": SEGRETO, "APCA_BASE_URL": "https://api.alpaca.markets"})


def test_rifiuta_indirizzi_simili():
    for u in ("https://paper-api.alpaca.markets.evil.com", "http://paper-api.alpaca.markets", "https://paper-api.alpaca.markets/v2"):
        with pytest.raises(s.ErroreConfig):
            s.config_alpaca({"APCA_API_KEY_ID": CHIAVE, "APCA_API_SECRET_KEY": SEGRETO, "APCA_BASE_URL": u})


def test_demo_di_serie_e_chiavi_controllate():
    cfg = s.config_alpaca({"APCA_API_KEY_ID": CHIAVE, "APCA_API_SECRET_KEY": SEGRETO})
    assert cfg["indirizzo"] == s.INDIRIZZO_DEMO
    with pytest.raises(s.ErroreConfig):
        s.config_alpaca({"APCA_API_KEY_ID": "", "APCA_API_SECRET_KEY": SEGRETO})


def test_leggi_env(tmp_path):
    f = tmp_path / "a.env"
    f.write_text(f"# commento\nAPCA_API_KEY_ID='{CHIAVE}'\n\nAPCA_API_SECRET_KEY={SEGRETO}\n")
    assert s.leggi_env(f) == {"APCA_API_KEY_ID": CHIAVE, "APCA_API_SECRET_KEY": SEGRETO}


def test_oscura():
    assert SEGRETO not in s.oscura(f"errore {SEGRETO} qui", [CHIAVE, SEGRETO])


class _Risposta:
    def __init__(self, codice, corpo):
        self.status_code, self._corpo = codice, corpo

    def json(self):
        return self._corpo


class _Http:
    def __init__(self):
        self.headers, self.chiamate = {}, []

    def get(self, url, params=None, timeout=None, allow_redirects=True):
        assert allow_redirects is False, "un rimando porterebbe le chiavi altrove"
        self.chiamate.append(url)
        corpi = {"/v2/account": {"equity": "1000.5", "cash": "10", "last_equity": "990", "status": "ACTIVE", "currency": "USD"},
                 "/v2/positions": [{"symbol": "BRK.B", "qty": "2", "side": "long", "market_value": "990.5"}],
                 "/v2/clock": {"is_open": True},
                 "/v2/orders": [{"id": "abc-1", "symbol": "SPY", "side": "buy", "status": "filled", "client_order_id": "notte"}]}
        return _Risposta(200, corpi[url.replace(s.INDIRIZZO_DEMO, "")])

    def post(self, *a, **k):  # pragma: no cover
        raise AssertionError("il servizio non deve mai mandare richieste POST")


def test_giro_solo_get_e_forma_dei_dati():
    http = _Http()
    cfg = s.config_alpaca({"APCA_API_KEY_ID": CHIAVE, "APCA_API_SECRET_KEY": SEGRETO})
    adesso = datetime(2026, 12, 11, 22, 0, tzinfo=timezone.utc)  # 17:00 a New York
    dati = s.giro(s.AlpacaDemo(cfg, sessione=http), adesso)
    assert all(u.startswith(s.INDIRIZZO_DEMO + "/v2/") for u in http.chiamate)
    assert dati["demo"]["valore"] == 1000.5
    assert "BRK_B" in dati["demo"]["posizioni"]
    assert dati["demo_giorni/2026-12-11"] == 1000.5
    # nessuna chiave è antenata di un'altra (Firebase lo rifiuterebbe nello stesso aggiornamento)
    chiavi = list(dati)
    assert not any(a != b and b.startswith(a + "/") for a in chiavi for b in chiavi)


def test_giorno_di_new_york():
    adesso = datetime(2026, 12, 12, 3, 0, tzinfo=timezone.utc)  # 22:00 dell'11 a New York
    assert "demo_giorni/2026-12-11" in s.dati_finti(adesso)


def test_percorso_non_previsto():
    cfg = s.config_alpaca({"APCA_API_KEY_ID": CHIAVE, "APCA_API_SECRET_KEY": SEGRETO})
    with pytest.raises(ValueError):
        s.AlpacaDemo(cfg, sessione=_Http()).leggi("/v1/qualcosa")


def test_un_solo_tipo_di_ordine_nel_codice():
    testo = (Path(__file__).parent / "servizio_azioni.py").read_text()
    assert testo.count(".post(") == 1 and ".delete(" not in testo and ".patch(" not in testo
    assert '"time_in_force": "day"' in testo and '"cls"' not in testo


def test_giro_vix_senza_decisione_non_cancella_l_allarme(monkeypatch, tmp_path):
    """16 dic 2026: l'allarme scritto nella finestra degli ordini resta finché un giro non decide davvero."""
    import strategia_vix as sv
    from datetime import datetime, timezone
    import servizio_azioni as s

    class A:
        barre_giornaliere = None
    a = A()
    monkeypatch.setattr(sv, "giro_strategia", lambda *a, **k: {"giorno": "2026-12-15", "nota": "fuori dalla finestra degli ordini"})
    out = s.giro_vix(a, datetime(2026, 12, 15, 21, 0, tzinfo=timezone.utc), tmp_path, [])
    assert "allarmi/vix" not in out and out["strategie/vix_premio_nota"]["nota"].startswith("fuori")

    def ferma(*a, **k):
        raise sv.Fermo("prova")
    monkeypatch.setattr(sv, "giro_strategia", ferma)
    out = s.giro_vix(a, datetime(2026, 12, 15, 20, 45, tzinfo=timezone.utc), tmp_path, [])
    assert out["allarmi/vix"]["testo"] == "regola VIX ferma: prova"

    monkeypatch.setattr(sv, "giro_strategia", lambda *a, **k: {"giorno": "2026-12-16", "giorno_segnale": "2026-12-15", "acceso": True})
    out = s.giro_vix(a, datetime(2026, 12, 16, 20, 45, tzinfo=timezone.utc), tmp_path, [])
    assert out["allarmi/vix"] is None
