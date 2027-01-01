"""Crypto e azioni lavorano allo stesso modo (il proprietario, 31 dicembre 2026: «le due sessioni crypto e stock devono seguire stessi processi, protocollo, agenti e modi di lavorare [...] quello che cambia possono essere solo gli
agenti scout e ricercatore»). `REGOLE_COMUNI.md`, sezioni 5 e 5b."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

RADICE = Path(__file__).resolve().parents[1]
AGENTI = RADICE / ".claude" / "agents"
PER_SETTORE = [(n, f"{n}-{area}") for n in ("strategy-scout", "strategy-researcher") for area in ("azioni", "forex")]
PER_TUTTI = {"backtest-auditor", "strategy-improver", "strategy-combiner", "live-path-reviewer", "gate2-reconciler", "portfolio-allocator"}
ESECUTORI = {"installer"}                 # senza memoria e senza giudizio: esegue l'ordine della sessione principale (31 dicembre 2026)
INIZIO, FINE = "<!-- UGUALE PER TUTTE LE AREE: inizio (tests/test_agenti_uguali.py) -->", "<!-- UGUALE PER TUTTE LE AREE: fine -->"


def leggi_agente(nome: str) -> str:
    return (AGENTI / f"{nome}.md").read_text(encoding="utf-8")


def sezione(t: str, titolo: str) -> str:
    return t.split(f"\n{titolo}\n", 1)[1].split("\n## ", 1)[0]


def test_nessun_agente_in_piu_o_in_meno():
    """Un agente di un'area sola è ammesso solo per chi cerca e chi calcola."""
    assert {f.stem for f in AGENTI.glob("*.md")} == PER_TUTTI | ESECUTORI | {n for coppia in PER_SETTORE for n in coppia}


@pytest.mark.parametrize("crypto,altra", PER_SETTORE)
def test_chi_cerca_e_chi_calcola_lavorano_allo_stesso_modo(crypto, altra):
    parti = []
    for nome in (crypto, altra):
        t = leggi_agente(nome)
        assert t.count(INIZIO) == 1 == t.count(FINE) and re.search(rf"^name: {nome}$", t, re.M)
        parti.append(t.split(INIZIO)[1].split(FINE)[0])
    assert parti[0] == parti[1] and len(parti[0]) > 2500
    for modello in ("tools", "model"):
        assert re.search(rf"^{modello}: .*$", leggi_agente(crypto), re.M)[0] == re.search(rf"^{modello}: .*$", leggi_agente(altra), re.M)[0]


def test_gli_altri_sei_sono_uno_solo_per_tutti():
    parti = {sezione(leggi_agente(n), "## Per quale area lavori").split("Non mescoli mai le strategie di due aree.")[0].strip() for n in PER_TUTTI}
    assert len(parti) == 1 and "sezione 5b" in parti.pop()
    for n in PER_TUTTI:
        assert "di solito le crypto" not in leggi_agente(n)


def test_la_scheda_di_ogni_area_nomina_file_che_esistono():
    t = (RADICE / "REGOLE_COMUNI.md").read_text(encoding="utf-8")
    scheda = t.split("## 5b. ", 1)[1].split("\n## 6.", 1)[0]
    percorsi = {p for p in re.findall(r"`([\w./-]+/[\w./-]*)`", scheda) if "NNN" not in p}
    assert len(percorsi) > 25
    assert not [p for p in percorsi if not (RADICE / p).exists()]


def test_gli_incarichi_fissi_ci_sono_per_tutte_le_aree_e_non_hanno_risultati():
    for f in ("research/INCARICHI.md", "stock/INCARICHI.md"):
        t = (RADICE / f).read_text(encoding="utf-8")
        assert "Non si aggiunge mai" in t and not re.search(r"[+−-]\s?\d+(?:[.,]\d+)?\s*%", t)


def test_il_controllo_del_lunedi_gira_e_conosce_tutti_gli_agenti():
    from scripts import parita_aree as pa
    assert PER_TUTTI <= set(pa.AGENTI) and set(pa.AREE) == {"crypto", "azioni", "forex"}
    assert "scripts.parita_aree" in (RADICE / "REGOLE_COMUNI.md").read_text(encoding="utf-8")
    prove = pa.regole_prima({"research/programma7/PRIMA.md": (2, 0.0), "research/programma7/RISULTATI_PRIMA.md": (2, 0.0),
                             "stock/ricerca/prova_224/RISULTATI.md": (3, 0.0), "forex/ricerca/prova_001/REGOLE.md": (3, 0.0), "forex/ricerca/prova_001/RISULTATI.md": (4, 0.0)})
    assert prove["forex"] == (["001"], [])
    assert prove["crypto"] == (["prima"], ["prima"])                    # regole e risultato nello stesso salvataggio: da guardare


def test_i_doppioni_si_trovano_anche_per_autore():
    """31 dicembre 2026: «Barberis» non trovava la prova 250, che lo cita solo nelle regole; lo scout ha riscritto la stessa idea. Restano solo nomi, mai numeri."""
    from research.src import registro
    dati = registro.leggi()
    for autore in ("Barberis", "Mukherjee"):
        righe = registro.doppioni(dati, autore)
        assert any(r.startswith("prova 250:") for r in righe) and not any("%" in r or "Sharpe" in r for r in righe)


def test_i_doppioni_tagliati_si_dicono_e_le_due_aree_si_vedono_tutte_e_due():
    """1° gennaio 2027: la lista si fermava a 80 righe senza dirlo, con le azioni in fondo."""
    from research.src import registro
    righe = registro.a_schermo([f"prova {i}: x" for i in range(200)] + [f"azioni {i}: x" for i in range(70)])
    assert "azioni 0: x" in righe and "prova 0: x" in righe
    assert [r for r in righe if r.startswith("ATTENZIONE")] == ["ATTENZIONE: altre 140 righe di crypto non mostrate, cerca con una parola più precisa", "ATTENZIONE: altre 10 righe di azioni non mostrate, cerca con una parola più precisa"]
    assert registro.a_schermo(["prova 1: x", "azioni 2: y"]) == ["prova 1: x", "azioni 2: y"]


def test_i_doppioni_non_si_perdono_per_un_accento():
    from research.src import registro
    dati = registro.leggi()
    assert registro.doppioni(dati, "anton") == registro.doppioni(dati, "antón") and any("Antón" in r for r in registro.doppioni(dati, "anton"))
