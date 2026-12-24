"""Le azioni nella dashboard, speculari alle crypto (24 dicembre 2026): i dati scritti da dashboard/strumenti/azioni_dati.py."""
from __future__ import annotations

import csv
import importlib.util
import json
import re
from pathlib import Path

import pytest

RADICE = Path(__file__).resolve().parents[1]
DATI = RADICE / "dashboard" / "app" / "data"
_spec = importlib.util.spec_from_file_location("azioni_dati", RADICE / "dashboard" / "strumenti" / "azioni_dati.py")
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


@pytest.fixture(scope="module")
def serie():
    return A.serie_passate()


def test_ogni_strategia_delle_azioni_ha_il_suo_passato_mese_per_mese():
    testo = (RADICE / "dashboard" / "app" / "components" / "stock" / "elenco.ts").read_text(encoding="utf-8")
    linee = set(re.findall(r"^  paper\('[^']+', '([^']+)'", testo, flags=re.M)) | set(re.findall(r"linea: '(\w+)'", testo))
    mesi = json.loads((DATI / "azioni_mesi.json").read_text(encoding="utf-8"))["strategie"]
    assert linee == set(mesi) and {A.chiave(x) for x in A.LINEE} == linee - {"demo1", "demo2"}
    attesi = [f"{a}-{m:02d}" for a in range(2021, 2027) for m in range(1, 13) if f"{a}-{m:02d}" < A.MESE_A_GIORNI]
    for k, s in mesi.items():
        assert list(s["mesi"]) == attesi, k
        assert all(-0.5 < r < 0.6 for r in s["mesi"].values()), k


def test_il_secondo_demo_ricostruito_da_gli_stessi_anni_della_prova_118(serie):
    """Le quattro parti a leva 2: gli anni della riga «20+50+88+96» di singole_leva2.csv. Il 2024 resta fuori: la serie della 20 usata lì è
    tagliata al 31 dicembre 2024 e salta la finestra di Natale, che qui c'è."""
    with open(A.R / "prova_118/risultati/singole_leva2.csv", encoding="utf-8") as h:
        righe = {r["periodo"]: r for r in csv.DictReader(h) if r["strategia"] == "20+50+88+96" and r["leva"] == "2.0"}
    for periodo, dal, al in (("2016-2024", "2016-01-04", "2024-12-31"), ("2025-2026", "2025-01-01", "2026-12-31")):
        anni: dict[str, float] = {}
        for g, x in A.secondo_demo(serie, A.contanti(), dal, al).items():
            anni[g[:4]] = anni.get(g[:4], 1.0) * (1 + x)
        for a, f in anni.items():
            if a != "2024":
                assert f - 1 == pytest.approx(float(righe[periodo][f"anno_{a}"]), abs=0.00006), a


def test_il_paper_giorno_per_giorno_parte_da_diecimila():
    righe = [
        {"data": "2026-12-18", "linea": "20-vigilia", "tipo": "partenza", "quota": "SPY=1.0000", "costi": "", "rendimento_netto": "", "valore": "100.0"},
        {"data": "2026-12-18", "linea": "20-vigilia", "tipo": "giorno", "quota": "SPY=0.0000", "costi": "0.0002", "rendimento_netto": "-0.0002", "valore": "99.98"},
        {"data": "2026-12-21", "linea": "20-vigilia", "tipo": "giorno", "quota": "SPY=1.0000", "costi": "0", "rendimento_netto": "0.01", "valore": "100.9798"},
        {"data": "2026-12-22", "linea": "20-vigilia", "tipo": "giorno", "quota": "SPY=0.0000", "costi": "0", "rendimento_netto": "0", "valore": "100.9798"},
        {"data": "2026-12-18", "linea": "SPY", "tipo": "giorno", "quota": "SPY=1.0000", "costi": "0", "rendimento_netto": "0.01", "valore": "101"},
        {"data": "2026-12-21", "linea": "SPY", "tipo": "giorno", "quota": "SPY=1.0000", "costi": "0", "rendimento_netto": "0.01", "valore": "102.01"},
    ]
    v = A.paper(righe)["linee"]["20-vigilia"]
    assert v["giorni"] == {"2026-12-18": 9998.0, "2026-12-21": 10097.98, "2026-12-22": 10097.98}
    assert v["spese"] == 2.0 and v["borsa"] == pytest.approx(0.0201)
    # il giorno della partenza si entra alla chiusura: non è un cambio; l'uscita del 22 sì
    assert v["cambi"] == [{"giorno": "2026-12-22", "prima": {"SPY": 1.0}, "dopo": {"SPY": 0.0}}]


def test_il_secondo_demo_ai_giri_salvati():
    g = lambda d, q, p: {"data": d, "simbolo": "SPY", "quote_volute": q, "prezzo_eseguito": p, "prezzo_riferimento": "1"}
    v = A.demo2([g("2026-12-21", "20=13.6793|96=0.0000", "731.02"), g("2026-12-22", "20=27.3590|96=0.0000", "727.88")])
    assert v == {"20": {"2026-12-21": 10000.0, "2026-12-22": 9957.05}, "96": {"2026-12-21": 10000.0, "2026-12-22": 10000.0}}


def test_le_pagine_delle_azioni_sono_quelle_delle_crypto():
    pagine = {}
    for area in ("crypto", "stock"):
        testo = (RADICE / "dashboard" / "app" / "components" / area / "area.tsx").read_text(encoding="utf-8")
        pagine[area] = re.findall(r"\{ id: '(\w+)', nome: '([^']+)'", testo)
    assert pagine["stock"] == pagine["crypto"] == [("strategie", "Strategie"), ("dettagli", "Dettagli"), ("archivio", "Archivio")]
