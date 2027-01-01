"""«Mese per mese» nei Dettagli della dashboard (23 dicembre 2026): ogni strategia del paper e del demo ha il suo passato in
`dashboard/app/data/storico_mesi.json` (scritto da research/miglioramenti/misure_f5/mesi_dashboard.py), senza mesi o giorni mancanti."""
from __future__ import annotations

import json
import re
from datetime import date, timedelta
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
SENZA_PASSATO = {"paper_mercato/tendenza"}      # la lista di tendenza prima del 31 ottobre 2026 non esiste: solo i numeri veri del bot (prova 339)
SOLO_SVILUPPO: set = set()                     # strategie con il 2025-2026 ancora chiuso: nel paper nessuna (29 dicembre 2026)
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
        if tipo != "vero":
            out[ramo] = segue[1] if tipo == "demo" and segue else ramo
    return out


def test_ogni_strategia_in_paper_o_demo_ha_il_suo_passato():
    rami = _strategie()
    assert {"demo_binance", "demo_binance_2", "paper_g1", "paper_f5tb", "paper_eventi"} <= set(rami)
    assert set(rami.values()) - SENZA_PASSATO <= set(STORICO["strategie"]), set(rami.values()) - set(STORICO["strategie"])
    assert SENZA_PASSATO <= set(rami) and not SENZA_PASSATO & set(STORICO["strategie"])


def test_il_passato_non_ha_buchi_e_i_numeri_sono_possibili():
    primo = STORICO["giorni_dal"]
    attesi = [f"{a}-{m:02d}" for a in range(2021, 2027) for m in range(1, 13) if f"{a}-{m:02d}" < primo[:7]]
    for ramo, s in STORICO["strategie"].items():
        assert all(-1 < x < 5 for x in [*s["mesi"].values(), *s["giorni"].values()]), ramo
        if ramo in SOLO_SVILUPPO:                                     # le nuove dal 27 dicembre: il 2025-2026 è chiuso (research/VAULT.md)
            assert list(s["mesi"]) == [m for m in attesi if m < "2025"] and s["giorni"] == {} and s["al"] == "2024-12-29", ramo
            continue
        assert list(s["mesi"]) == attesi, ramo
        giorni = [date.fromisoformat(g) for g in s["giorni"]]
        assert giorni[0].isoformat() == primo and giorni[-1].isoformat() == s["al"], ramo
        assert all(b - a == timedelta(days=1) for a, b in zip(giorni, giorni[1:])), ramo


def test_le_strategie_nuove_mostrano_solo_il_2021_2024_e_lo_dicono():
    testo = (RADICE / "dashboard" / "app" / "lib" / "strategie.ts").read_text(encoding="utf-8")
    nuove = {re.search(r"ramo: '([\w/]+)'", v)[1] for v in re.split(r"\n  \{\n", testo[testo.index("const DI_PARTENZA"):])[1:] if "senzaPassato: true" in v}
    assert nuove == SOLO_SVILUPPO


def test_un_conto_solo_per_strategia_con_lo_storico_di_sempre():
    """29 dicembre 2026, il proprietario: «vedo solo 3 gg, dovrei vedere mesi [...] modificare i conti di sempre e adattarli, lasciando gli importi di
    partenza originali». Ogni paper tiene ramo, pagina e storico; dal 28 dicembre prosegue con il conto del bot sui prezzi veri, alla stessa scala."""
    from bot.portafoglio.paper_come_demo import RAMO_MERCATO, STRATEGIE
    from bot.portafoglio.paper_rete import RETI
    testo = (RADICE / "dashboard" / "app" / "lib" / "strategie.ts").read_text(encoding="utf-8")
    valori = dict(re.findall(r"(\w+): ([\d.]+)", re.search(r"const VALORE_AL_28: Record<string, number> = \{([^}]+)\}", testo)[1]))
    assert set(valori) == set(STRATEGIE) and all(9000 < float(v) < 12000 for v in valori.values()) and f"`{RAMO_MERCATO}/${{nome}}`" in testo
    assert "vecchio" not in testo and testo.count(RAMO_MERCATO + "/") <= 5          # nessuna scheda in più per i conti di sempre; le due strategie nate lì (tendenza, crolli) hanno la loro
    for ramo, pagina in (("paper_f5", "f5"), ("paper_g1", "g1"), ("paper_g11", "g11"), ("paper_g1n", "g1neutra")):
        assert f"ramo: '{ramo}', pagina: '{pagina}'" in testo
    assert all(f"ramo: 'paper_come_demo/{n}'" in testo for n in RETI)
