"""Il segnale di vita del bot e la guardia sulla macchina (25 dicembre 2026, revisione del conto vero, C456 e punto 14 del primo avvio)."""
from __future__ import annotations

import tests.conftest  # noqa: F401

import json
import os

import pytest

from bot import main as bot_main
from bot.core.segnale_di_vita import SegnaleDiVita
from scripts import guardia as g
from scripts import ops_agent
from tests.test_main_audit import _bot_run

T0 = 1_800_000_000.0


class _Risposta:
    ok, status_code = True, 200


# ---- il segnale ----
def test_il_segnale_tocca_il_file_e_chiama_il_servizio_una_volta_al_minuto(tmp_path):
    chiamate = []
    s = SegnaleDiVita("https://servizio.invalid/abc", tmp_path / "d" / "battito", http=lambda u, timeout: chiamate.append((u, timeout)) or _Risposta())
    assert [s.batti(T0 + k * 30) for k in range(4)] == [True, False, True, False]
    s._filo.join(2)
    assert len(chiamate) == 2 and chiamate[0] == ("https://servizio.invalid/abc", 10.0) and (tmp_path / "d" / "battito").exists()


def test_il_segnale_non_solleva_e_non_scrive_mai_l_indirizzo(tmp_path, capsys):
    def rotto(u, timeout):
        raise RuntimeError(f"errore su {u}")
    s = SegnaleDiVita("https://servizio.invalid/segreto", tmp_path / "battito", http=rotto)
    s.batti(T0)
    s._filo.join(2)
    (tmp_path / "file").write_text("x")
    assert SegnaleDiVita("", tmp_path / "file" / "sotto").batti(T0)                 # cartella impossibile: solo nel log
    assert SegnaleDiVita("http://servizio.invalid/segreto", tmp_path / "b").url == ""
    fuori = capsys.readouterr().out
    assert "RuntimeError" in fuori and "segreto" not in fuori


def test_un_servizio_lento_non_accumula_chiamate(tmp_path):
    import threading
    via, n = threading.Event(), []
    s = SegnaleDiVita("https://servizio.invalid/x", tmp_path / "b", http=lambda u, timeout: (n.append(1), via.wait(5), _Risposta())[2])
    for k in range(5):
        s.batti(T0 + 60 * k)
    assert len(n) == 1
    via.set()


# ---- il giro del bot ----
def test_nel_giro_lungo_il_conto_vero_rigira_e_il_segnale_continua(monkeypatch):
    """Mezzanotte: ogni paper dura 5 minuti. Prima il conto vero girava una volta sola in tutto il giro."""
    ora = [T0]
    monkeypatch.setattr(bot_main.time, "time", lambda: ora[0])
    b = _bot_run(monkeypatch, fermo=True)
    segnali = []
    b.segnale_di_vita = type("S", (), {"batti": lambda self, now: segnali.append(now)})()
    for nome in ("paper_g1", "paper_g11", "paper_g1n"):
        giro = getattr(b, nome)
        vero = giro.tick

        def lento(now, vero=vero):
            vero(now)
            ora[0] += 300
        giro.tick = lento
    bot_main.TradingBot.run(b, max_iterations=1, sleep_s=0)
    assert b.ordine.count("conto_vero") == 4                     # il suo giro e uno dopo ogni paper lungo
    assert b.ordine[b.ordine.index("paper_g1") + 1] == "conto_vero" and b.ordine[b.ordine.index("paper_g11") + 1] == "conto_vero"
    assert max(y - x for x, y in zip(segnali, segnali[1:])) <= 300


def test_nei_giri_normali_il_conto_vero_gira_una_volta(monkeypatch):
    b = _bot_run(monkeypatch, fermo=True)
    bot_main.TradingBot.run(b, max_iterations=3, sleep_s=0)
    assert b.ordine.count("conto_vero") == 3


def test_un_errore_fra_un_giro_e_l_altro_non_ferma_niente(monkeypatch):
    b = _bot_run(monkeypatch, fermo=True)

    class _Rotto:
        def batti(self, now):
            raise RuntimeError("x")
    b.segnale_di_vita = _Rotto()
    bot_main.TradingBot.run(b, max_iterations=1, sleep_s=0)
    assert "paper_eventi" in b.ordine


# ---- la guardia ----
def _controlla(tmp_path, now, eta=None, riesce=True, libero=50.0, acceso=False, riavvii=None):
    f, mandati = tmp_path / "battito", []
    if eta is not None:
        f.write_text("x")
        os.utime(f, (now - eta, now - eta))
    interruttore = tmp_path / "acceso"
    if acceso:
        interruttore.write_text("sì")
    stato = g.controlla(now, manda=lambda t: mandati.append(t) or riesce, file_battito=f, file_stato=tmp_path / "s.json",
                        interruttore=interruttore, libero_gb=libero,
                        riavvia_bot=(lambda: riavvii.append(now) or True) if riavvii is not None else None)
    return mandati, stato


def test_bot_appeso_un_messaggio_e_uno_quando_torna(tmp_path):
    assert _controlla(tmp_path, T0)[0] == []                                          # mai scritto: codice di prima
    assert _controlla(tmp_path, T0, eta=590)[0] == []
    assert "non dà segni di vita da 10 minuti" in _controlla(tmp_path, T0, eta=601)[0][0]
    assert _controlla(tmp_path, T0 + 60, eta=661)[0] == []                            # già detto
    assert "tornato vivo" in _controlla(tmp_path, T0 + 120, eta=5)[0][0]
    assert _controlla(tmp_path, T0 + 180, eta=5)[0] == []
    assert len(_controlla(tmp_path, T0 + 9000, eta=700)[0]) == 1                      # un altro episodio


def test_messaggio_non_arrivato_si_riprova(tmp_path):
    assert len(_controlla(tmp_path, T0, eta=700, riesce=False)[0]) == 1
    assert len(_controlla(tmp_path, T0 + 60, eta=760)[0]) == 1
    assert _controlla(tmp_path, T0 + 120, eta=820)[0] == []


def test_il_riavvio_da_solo_e_spento_di_serie_e_una_volta_per_episodio(tmp_path):
    assert not g.INTERRUTTORE_RIAVVIO.exists()                                        # lo accende solo il proprietario
    riavvii = []
    _controlla(tmp_path, T0, eta=5000, riavvii=riavvii)
    assert riavvii == []
    _controlla(tmp_path, T0 + 60, eta=1100, riavvii=riavvii, acceso=True)
    assert riavvii == []
    _controlla(tmp_path, T0 + 120, eta=1300, riavvii=riavvii, acceso=True)
    _controlla(tmp_path, T0 + 180, eta=1360, riavvii=riavvii, acceso=True)
    assert len(riavvii) == 1


def test_disco_quasi_pieno_una_volta_al_giorno(tmp_path):
    assert "Disco" in _controlla(tmp_path, T0, eta=5, libero=1.2)[0][0]
    assert _controlla(tmp_path, T0 + 3600, eta=5, libero=1.0)[0] == []
    assert len(_controlla(tmp_path, T0 + 86400, eta=5, libero=1.0)[0]) == 1


def test_l_agente_usa_solo_la_voce_della_lista_bianca(tmp_path, monkeypatch):
    lanciati = []
    monkeypatch.setattr(ops_agent, "run", lambda cmd, timeout=0: lanciati.append(cmd) or {"code": 0})
    monkeypatch.setattr(ops_agent, "carica_lista", lambda p: ({}, ""))
    assert ops_agent._riavvia_il_bot() is False and lanciati == []
    monkeypatch.setattr(ops_agent, "carica_lista", lambda p: ({"riavvia-bot": {"cmd": "systemctl restart trading-bot.service", "args": False}}, ""))
    assert ops_agent._riavvia_il_bot() is True and lanciati == [["systemctl", "restart", "trading-bot.service"]]


def test_la_guardia_rotta_non_ferma_l_agente(monkeypatch, capsys):
    monkeypatch.setattr(g, "controlla", lambda **k: (_ for _ in ()).throw(ValueError("x")))
    ops_agent.guardia()
    assert "guardia non riuscita" in capsys.readouterr().out


def test_stato_illeggibile_vale_vuoto(tmp_path):
    (tmp_path / "s.json").write_text("{")
    assert len(_controlla(tmp_path, T0, eta=700)[0]) == 1 and "fermo" in json.loads((tmp_path / "s.json").read_text())


def test_c463_l_indirizzo_del_servizio_non_esce_dalle_risposte():
    assert "abc-123" not in ops_agent.redact("SEGNALE_DI_VITA_URL=https://servizio.invalid/abc-123\naltro")
    assert "servizio non raggiunto" in ops_agent.redact("[segnale_di_vita] servizio non raggiunto (Timeout)")
