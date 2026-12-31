"""Chi resta nel paper e in dashboard (il proprietario, 31 dicembre 2026: «c'erano strategie con anni in perdita, oppure aveva creato un cluster [...] deve seguire le regole che gli abbiamo dato»;
`REGOLE_COMUNI.md`, sezione 4, punto 6): nessuna strategia accesa con un anno in perdita, in nessuna area."""
from __future__ import annotations

import json
from pathlib import Path

from scripts import parita_aree as p

RADICE = Path(__file__).resolve().parents[1]


def test_nessuna_strategia_accesa_ha_un_anno_in_perdita():
    persi = p.con_anni_in_perdita()
    assert persi["crypto"] == {}, persi
    assert persi["azioni"] == {}, persi


def test_il_controllo_vede_davvero_le_strategie_e_gli_anni():
    accese = p.accese()
    assert {"paper_g1", "paper_f5", "paper_f5tb", "demo_binance"} - set(accese["crypto"]) <= {"demo_binance"} and "176-notte" in accese["azioni"]
    assert all({"2021", "2022", "2023", "2024", "2025"} <= set(x) for x in accese["crypto"].values())
    assert p.anni({"mesi": {"2022-01": 0.1, "2022-02": -0.2}, "giorni": {"2022-02-28": 0.5, "2023-01-02": -0.01}}) == {"2022": 1.1 * 0.8 * 1.5 - 1, "2023": -0.010000000000000009}


def test_chi_resta_per_sua_scelta_ha_le_sue_parole_scritte():
    """Il proprietario, 31 dicembre 2026, 13:02 UTC: «Ok solo queste 4» (176, regola sul VIX, 20 e conto insieme). Una voce in più serve una sua frase nuova."""
    assert set(p.TENUTE_DA_LUI) == {"224-insieme", "paper_eventi"} and all("«" in x for x in p.TENUTE_DA_LUI.values())
    decisioni = (RADICE / "docs" / "decisioni_del_proprietario.md").read_text(encoding="utf-8")
    assert "«Ok solo queste 4»" in decisioni and "«No, Eventi resta accesa»" in decisioni


def test_chi_resta_in_eccezione_ha_una_domanda_aperta_al_proprietario():
    """Le voci di IN_DOMANDA dicono fra apici inversi quale domanda aspetta la risposta."""
    aperte = {x["id"] for f in ("crypto", "azioni") for x in json.loads((RADICE / "domande" / f"{f}.json").read_text(encoding="utf-8"))["domande"]}
    assert all(any(f"`{i}`" in perche for i in aperte) for perche in p.IN_DOMANDA.values())


def test_i_demo_delle_azioni_sono_fuori_dalla_classifica():
    app = RADICE / "dashboard" / "app" / "components"
    assert "def.tipo !== 'demo'" in (app / "quadro" / "QuadroAzioni.tsx").read_text(encoding="utf-8")
    assert "s.nelGrafico && s.tipo === 'paper'" in (app / "dettagli" / "DettagliAzioni.tsx").read_text(encoding="utf-8")
