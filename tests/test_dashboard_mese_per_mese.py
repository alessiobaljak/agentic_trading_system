"""«Mese per mese» nei Dettagli della dashboard (23 dicembre 2026): ogni strategia del paper e del demo ha il suo passato in
`dashboard/app/data/storico_mesi.json` (scritto da research/miglioramenti/misure_f5/mesi_dashboard.py), senza mesi o giorni mancanti."""
from __future__ import annotations

import json
import re
from datetime import date, timedelta
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
STORICO = json.loads((RADICE / "dashboard" / "app" / "data" / "storico_mesi.json").read_text(encoding="utf-8"))


def _strategie() -> dict:
    """{ramo: ramo del passato} delle strategie di `lib/strategie.ts` che non sono il conto vero (un demo usa quello che segue)."""
    testo = (RADICE / "dashboard" / "app" / "lib" / "strategie.ts").read_text(encoding="utf-8")
    elenco = testo[testo.index("const DI_PARTENZA"):]
    elenco = elenco[:elenco.index("\n];")]
    out = {}
    for voce in re.split(r"\n  \{\n", elenco)[1:]:
        ramo, tipo = re.search(r"ramo: '([\w/]+)'", voce)[1], re.search(r"tipo: '(\w+)'", voce)[1]
        segue = re.search(r"segue: '(\w+)'", voce)
        if tipo != "vero" and "senzaPassato: true" not in voce:      # le nuove dal 27 dicembre: il 2025-2026 è chiuso, niente passato fino a oggi
            out[ramo] = segue[1] if tipo == "demo" and segue else ramo
    return out


def test_ogni_strategia_in_paper_o_demo_ha_il_suo_passato():
    rami = _strategie()
    assert {"demo_binance", "demo_binance_2", "paper_g1", "paper_f5tb", "paper_eventi"} <= set(rami)
    assert set(rami.values()) <= set(STORICO["strategie"]), set(rami.values()) - set(STORICO["strategie"])


def test_il_passato_non_ha_buchi_e_i_numeri_sono_possibili():
    primo = STORICO["giorni_dal"]
    attesi = [f"{a}-{m:02d}" for a in range(2021, 2027) for m in range(1, 13) if f"{a}-{m:02d}" < primo[:7]]
    for ramo, s in STORICO["strategie"].items():
        assert list(s["mesi"]) == attesi, ramo
        giorni = [date.fromisoformat(g) for g in s["giorni"]]
        assert giorni[0].isoformat() == primo and giorni[-1].isoformat() == s["al"], ramo
        assert all(b - a == timedelta(days=1) for a, b in zip(giorni, giorni[1:])), ramo
        assert all(-1 < x < 5 for x in [*s["mesi"].values(), *s["giorni"].values()]), ramo


def test_i_conti_come_il_demo_della_dashboard_sono_quelli_del_bot():
    from bot.portafoglio.paper_come_demo import RAMO_MERCATO, STRATEGIE
    testo = (RADICE / "dashboard" / "app" / "lib" / "strategie.ts").read_text(encoding="utf-8")
    nomi = re.findall(r"'(\w+)'", re.search(r"const COME_DEMO = \[([^\]]+)\]", testo)[1])
    assert sorted(nomi) == sorted(STRATEGIE) and f"'{RAMO_MERCATO}/'" in testo
    assert {f"paper_{n}" for n in nomi} - {"paper_f5tl"} <= set(_strategie())
    from bot.portafoglio.paper_rete import RETI
    assert all(f"ramo: 'paper_come_demo/{n}'" in testo for n in RETI)
