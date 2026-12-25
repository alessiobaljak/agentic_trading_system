"""I lavori di GitHub possono solo leggere Firebase (il proprietario, 13 dicembre 2026; problema 54 parte ii, fatto il 25 dicembre): la
memoria del monitor sta in un file, il paper del programma 6 va in un file della dashboard, e il controllo dei collegamenti pretende che
le scritture siano rifiutate."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from scripts import connectivity_check as cc
from scripts import monitor, pubblica_paper6

RADICE = Path(__file__).resolve().parents[1]
FLUSSI = RADICE / ".github" / "workflows"


class _SolaLettura:
    """Un Firebase che si legge e basta: una scrittura è un errore del test."""

    def __init__(self, dati):
        self.dati = dati

    def get_rtdb(self, nodo):
        return self.dati.get(nodo)

    def set_rtdb(self, nodo, valore):
        raise AssertionError(f"scrittura su Firebase da GitHub: {nodo}")


class _Telefono:
    def __init__(self):
        self.mandati = []

    def send(self, testo):
        self.mandati.append(testo)
        return True


ACCESO = {"/demo_binance/allarmi": {"margine": {"testo": "margine basso", "ora": 1000.0}}}


def test_il_monitor_non_scrive_su_firebase_e_manda_una_volta_sola(tmp_path):
    f, tel = tmp_path / "x" / "memoria.json", _Telefono()
    for k in range(3):                                          # tre giri, ognuno con la memoria riletta dal file
        monitor.avvisa_allarmi(_SolaLettura(ACCESO), tel, now=2000.0 + 900 * k, memoria=monitor.MemoriaSuFile(f))
    assert len(tel.mandati) == 1 and json.loads(f.read_text())[monitor.NODO_AVVISATI]
    monitor.avvisa_allarmi(_SolaLettura({}), tel, now=9000.0, memoria=monitor.MemoriaSuFile(f))      # spento: si dimentica
    assert monitor.MemoriaSuFile(f).get_rtdb(monitor.NODO_AVVISATI) is None
    monitor.avvisa_allarmi(_SolaLettura(ACCESO), tel, now=10000.0, memoria=monitor.MemoriaSuFile(f))
    assert len(tel.mandati) == 2                                # riacceso: si manda di nuovo


@pytest.mark.parametrize("contenuto", [None, "", "{", "[1]"])
def test_memoria_persa_o_rotta_l_allarme_parte_lo_stesso(tmp_path, contenuto):
    f, tel = tmp_path / "memoria.json", _Telefono()
    if contenuto is not None:
        f.write_text(contenuto)
    monitor.avvisa_allarmi(_SolaLettura(ACCESO), tel, now=2000.0, memoria=monitor.MemoriaSuFile(f))
    assert len(tel.mandati) == 1


def test_il_flusso_del_monitor_tiene_la_memoria_con_la_cache():
    yml = (FLUSSI / "monitoring.yml").read_text(encoding="utf-8")
    assert "MONITOR_MEMORIA: .monitor/memoria.json" in yml and yml.count("path: .monitor/memoria.json") == 2
    assert "actions/cache/restore@v4" in yml and "actions/cache/save@v4" in yml and "restore-keys: monitor-memoria-" in yml


def test_nessun_flusso_lancia_a_orario_uno_script_che_scrive_su_firebase():
    """Gli script lanciati dai flussi con la chiave di Firebase non scrivono; il controllo dei collegamenti prova apposta e il ciclo di
    apprendimento del vecchio sistema parte solo a mano."""
    for f in sorted(FLUSSI.glob("*.yml")):
        yml = f.read_text(encoding="utf-8")
        if "FIREBASE_SERVICE_ACCOUNT" not in yml or "schedule:" not in yml:
            continue
        for modulo in re.findall(r"python -m (scripts\.\w+)", yml):
            src = (RADICE / (modulo.replace(".", "/") + ".py")).read_text(encoding="utf-8")
            assert not re.search(r"\bfb\.(set_rtdb|set_doc|incrementa|update_doc|delete_doc)\(", src), (f.name, modulo)
        assert "bot.learning.learning_loop" not in yml
    assert "schedule:" not in (FLUSSI / "learning.yml").read_text(encoding="utf-8")


def test_il_paper6_va_nel_file_della_dashboard_solo_se_cambia(tmp_path):
    u = tmp_path / "paper6.json"
    doc = pubblica_paper6.documento({"dati_fino_al": "2026-12-23"}, adesso=1.0)
    assert pubblica_paper6.scrivi(doc, u) is True
    assert pubblica_paper6.scrivi(dict(doc, meta=dict(doc["meta"], generato_at=2.0)), u) is False      # solo l'ora: niente
    assert json.loads(u.read_text())["meta"]["generato_at"] == 1.0
    assert pubblica_paper6.scrivi(dict(doc, dati_fino_al="2026-12-24"), u) is True
    assert "firebase_client" not in (RADICE / "scripts" / "pubblica_paper6.py").read_text(encoding="utf-8")


class PermissionDenied(Exception):
    """Come google.api_core.exceptions.PermissionDenied: conta il nome."""


class _Chiave:
    """Una chiave finta: ``None`` = la scrittura riesce, altrimenti l'errore che dà."""

    def __init__(self, rtdb, firestore):
        self.rtdb, self.firestore = rtdb, firestore
        self._db = self

    def reference(self, nodo):
        return self

    def set(self, valore):
        if self.rtdb is not None:
            raise self.rtdb

    def set_doc(self, *a):
        if self.firestore is not None:
            raise self.firestore


NO = PermissionDenied("403")


@pytest.mark.parametrize("rtdb,firestore,va_bene", [(NO, NO, True), (None, NO, False), (NO, None, False), (ConnectionError("rete"), NO, False)])
def test_il_controllo_dei_collegamenti_pretende_la_sola_lettura(monkeypatch, rtdb, firestore, va_bene):
    """C460: solo un rifiuto per permesso prova la sola lettura; la rete caduta no."""
    import types
    monkeypatch.setattr(cc, "settings", types.SimpleNamespace(FIREBASE_RTDB_URL="https://prova.invalid"))
    assert cc._solo_lettura(_Chiave(rtdb, firestore)) is va_bene
