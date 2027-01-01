"""L'ordine che non si salta (il proprietario, 29 dicembre 2026: «errore gravissimo di processo»): 2021-2024, esame e revisione, poi il 2025-2026, e
solo dopo il paper (`research/VAULT.md`, regola 4). Il 28 dicembre le prove 302 e 305 erano entrate nel paper senza l'apertura."""
from __future__ import annotations

import json
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
# la prova di ogni strategia del paper; None = nate prima del periodo chiuso (11 dicembre 2026) e già misurate anche sul 2025-2026
PROVA = {"f5": None, "g1": None, "g11": None, "g1n": None, "eventi": None, "g1t": 275, "g1tm": 275, "f5t": 278, "f5tc": 282, "f5tb": 282,
         "f5tl": 302, "tendenza": 339, "crolli": 348}
# il dato non esiste prima di ottobre 2026, quindi il 2021-2024 e il 2025-2026 non si possono fare: vale il gruppo mai guardato, aperto una volta sola con le regole scritte prima, la revisione PASS e il sì del
# proprietario sia all'apertura sia al paper (31 dicembre 2026). Nessun'altra strategia entra così senza una sua richiesta esplicita
SENZA_PASSATO = {339: ("trecentotrentanovesima", "2026-12-31-PROVA_339.md")}
# tolte dal paper con il sì del proprietario (29 dicembre 2026) dopo il 2025-2026: non si riaccendono con le stesse regole
TOLTE = {"oab": 305, "oac": 305}


def _nel_paper() -> set:
    from bot.portafoglio.paper_come_demo import STRATEGIE
    from bot.portafoglio.paper_rete import INTERRUTTORE, RETI
    interruttori = {f.name[len("paper_"):-len("_acceso")] for f in (RADICE / "ops").glob("paper_*_acceso")} - {"mercato", "come_demo", "rete"}
    return set(STRATEGIE) | (set(RETI) if INTERRUTTORE.exists() else set()) | interruttori


def test_ogni_strategia_nel_paper_ha_la_sua_prova_scritta_qui():
    assert _nel_paper() == set(PROVA), "una strategia nuova: scrivi la sua prova, dopo aver aperto il 2025-2026"


def test_nessuna_strategia_nel_paper_senza_il_2025_2026():
    aperture = json.loads((RADICE / "research" / "vault" / "aperture.json").read_text(encoding="utf-8"))
    senza = {n: p for n, p in PROVA.items() if p is not None and str(p) not in aperture and p not in SENZA_PASSATO}
    assert not senza, f"prima si apre il periodo chiuso, poi il paper: {senza}"


def test_senza_passato_solo_con_il_gruppo_nuovo_la_revisione_e_il_si_del_proprietario():
    assert set(SENZA_PASSATO) == {339}
    for prova, (cartella, rapporto) in SENZA_PASSATO.items():
        dove = RADICE / "research" / "programma7" / f"risultati_{cartella}"
        assert json.loads((dove / "apri.json").read_text(encoding="utf-8"))["giudizio"]["esito"] == "passa"
        assert "proprietario" in json.loads((dove / "APERTURA.json").read_text(encoding="utf-8"))["consenso"]
        assert "PASS" in (RADICE / "audits" / "reports" / rapporto).read_text(encoding="utf-8")
        assert "Metto nel paper la vendita delle monete di tendenza" in (RADICE / "docs" / "decisioni_del_proprietario.md").read_text(encoding="utf-8")


def test_le_strategie_tolte_restano_spente_fuori_dalla_dashboard_e_con_lo_storico_salvato():
    """Il 30 dicembre 2026 il proprietario, vedendole ancora in dashboard: tolte dalla pagina, ma definizione e storico non si cancellano."""
    assert not set(TOLTE) & _nel_paper()
    testo = (RADICE / "dashboard" / "app" / "lib" / "strategie.ts").read_text(encoding="utf-8")
    mesi = json.loads((RADICE / "dashboard" / "app" / "data" / "storico_mesi.json").read_text(encoding="utf-8"))["strategie"]
    for n in TOLTE:
        voce = testo[testo.index(f"ramo: 'paper_come_demo/{n}'"):].split("\n  },")[0]
        assert "tolta: {" in voce and mesi[f"paper_come_demo/{n}"]["mesi"]
    assert "DI_PARTENZA.filter((s) => !s.tolta)" in testo
