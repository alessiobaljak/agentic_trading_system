"""Prova 339, le strade che non si vedono finché non si apre (revisione del programma, 31 dicembre 2026): una moneta tolta dal listino con il prezzo mark che continua, il funding vero che manca."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import numpy as np
import pytest

from research.programma7 import trecentotrentanovesima as t

UTC = timezone.utc
G0 = datetime(2026, 11, 10, tzinfo=UTC)
MS = 3_600_000


def _mercato(monkeypatch, tolta_all_ora: int | None):
    """Due monete per cinque giorni: BTC ferma a 100; X sale di 1 l'ora anche dopo l'ultimo scambio."""
    def scarica(genere, richieste):
        return {s: [(genere, s, tuple(sorted(gg)))] for s, gg in richieste.items()}

    def colonne(file, indici):
        out = {}
        for genere, s, giorni in file:
            for g in giorni:
                for h in range(24):
                    ora = datetime(g.year, g.month, g.day, h, tzinfo=UTC)
                    k = int((ora - G0).total_seconds() // 3600)
                    p = 100.0 if s == "BTCUSDT" else 100.0 + 0.1 * k
                    if genere == "klines":
                        v = 0.0 if s != "BTCUSDT" and tolta_all_ora is not None and k >= tolta_all_ora else 1e6
                        out[int(ora.timestamp() * 1000)] = (v,)
                    else:
                        riga = {1: p, 2: p, 4: p}
                        out[int(ora.timestamp() * 1000)] = tuple(riga[i] for i in indici)
        return out
    monkeypatch.setattr(t, "scarica", scarica)
    monkeypatch.setattr(t, "colonne", colonne)
    giorni = {(G0 + timedelta(days=k)).date() for k in range(5)}
    return t.Mercato({"BTCUSDT": giorni, "XUSDT": giorni})


def test_una_moneta_tolta_vale_l_ultimo_prezzo_con_scambi(monkeypatch):
    m = _mercato(monkeypatch, 40)
    r = t.venduta(m, "XUSDT", G0 + timedelta(hours=10))
    assert r["tolta"] and r["h"] == 30 and r["uscita"] == pytest.approx(103.9)          # l'ora 39, non il mark finto dell'ora 82
    assert m.fine_scambi == {"XUSDT": G0 + timedelta(hours=40)}
    assert np.isnan(m.O[m.col["XUSDT"], 40:]).all() and not np.isnan(m.O[m.col["BTCUSDT"]]).any()


def test_senza_cancellazione_non_cambia_niente(monkeypatch):
    m = _mercato(monkeypatch, None)
    r = t.venduta(m, "XUSDT", G0 + timedelta(hours=10))
    assert not r["tolta"] and r["h"] == t.ORE and r["uscita"] == pytest.approx(108.2) and not m.fine_scambi


def test_il_funding_si_ferma_con_gli_scambi_e_senza_quello_vero_non_si_giudica(monkeypatch):
    m = _mercato(monkeypatch, 40)
    chieste = []
    monkeypatch.setattr(t.mis, "funding_mese", lambda *a: None)
    monkeypatch.setattr(t, "funding_dal_registro", lambda s, u, v: chieste.append((s, u, v)) or [(int((G0 + timedelta(hours=16)).timestamp() * 1000), 0.001)])
    m.prepara_funding({"XUSDT": (G0 + timedelta(hours=10), G0 + timedelta(hours=83))})
    assert chieste == [("XUSDT", G0 + timedelta(hours=10), G0 + timedelta(hours=40))] and not m.senza_funding_vero
    assert m.funding("XUSDT", G0 + timedelta(hours=10), G0 + timedelta(hours=40)) == (pytest.approx(0.001), False)
    monkeypatch.setattr(t, "funding_dal_registro", lambda *a: None)
    monkeypatch.setattr(t.Mercato, "_stima", lambda *a: ([], []))
    m.prepara_funding({"XUSDT": (G0 + timedelta(hours=10), G0 + timedelta(hours=83))})
    assert m.senza_funding_vero == {"XUSDT 2026-11"}


def test_non_si_apre_senza_consenso_e_i_file_di_misura_devono_essere_salvati():
    s = open(t.__file__, encoding="utf-8").read()
    assert "if not CONSENSO.exists():" in s and "for m in (mis, let)" in s and "senza_funding_vero:" in s
