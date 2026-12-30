"""Il controllo di chiusura ferma chi chiede il permesso di cercare o provare idee (il proprietario, 30 dicembre 2026: «deve farlo sempre»), e lascia passare le domande che spettano a lui."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

RADICE = Path(__file__).resolve().parents[1]
GANCI = RADICE / ".claude" / "hooks"
sys.path.insert(0, str(GANCI))
from controllo_domande import chiede_permesso  # noqa: E402

FERMATE = [
    "Nessuna delle due passa. Vuoi che cerchi strategie che guadagnano quando la borsa scende?",
    "Posso continuare con la ricerca di idee nuove?",
    "**Procedo con le prossime prove nuove?**",
    "Devo cercare altre idee?",
    "Vuoi che provi la seconda idea della lista?",
    "Aspetto il tuo via per cercare idee nuove.",
    "Fammi sapere se vuoi altre idee da provare.",
    "Ti va bene se faccio partire lo scout su strategie nuove?".replace("Ti va bene se", "Va bene se"),
]
PASSANO = [
    "Vuoi che riavvii il bot?",
    "Accendo la strategia nuova sul secondo demo? Vuoi che la provi lì?",
    "Vuoi che spenga la strategia 13?",
    "Il dato costa 30 euro al mese: vuoi che lo compri per provare l'idea?",
    "Ho provato due idee nuove, nessuna passa. La ricerca continua stasera.",
    "Hai scritto «vuoi che cerchi idee nuove?» e la risposta è che lo faccio sempre.",
    "Perché la ricerca delle idee non si ferma? Perché lo hai chiesto tu.",
    "Per il conto vero, preferisci partire con F5 o con la miscela?",
    "Non serve niente da te. Ti scrivo l'esito appena c'è.",
]


@pytest.mark.parametrize("testo", FERMATE)
def test_chi_chiede_il_permesso_di_cercare_viene_fermato(testo):
    assert chiede_permesso(testo)


@pytest.mark.parametrize("testo", PASSANO)
def test_le_domande_del_proprietario_passano(testo):
    assert not chiede_permesso(testo)


def _gancio(tmp_path, testo, attivo=False):
    f = tmp_path / "t.jsonl"
    f.write_text(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": testo}]}}, ensure_ascii=False) + "\n", encoding="utf-8")
    r = subprocess.run([sys.executable, str(GANCI / "controllo_lingua.py")], input=json.dumps({"transcript_path": str(f), "stop_hook_active": attivo}), capture_output=True, text=True, timeout=20)
    assert r.returncode == 0, r.stderr
    return r.stdout


def test_il_gancio_blocca_una_volta_sola(tmp_path):
    assert "deve farlo sempre" in _gancio(tmp_path, FERMATE[0])
    assert _gancio(tmp_path, FERMATE[0], attivo=True) == ""
    assert _gancio(tmp_path, PASSANO[0]) == ""


def test_il_controllo_della_lingua_funziona_ancora(tmp_path):
    assert "sembra in inglese" in _gancio(tmp_path, "The tests are running and the results will be here when they are done, so there is nothing for you to do with this one.")


def test_la_regola_e_il_regista_sono_scritti():
    comuni = (RADICE / "REGOLE_COMUNI.md").read_text(encoding="utf-8")
    claude = (RADICE / "CLAUDE.md").read_text(encoding="utf-8")
    for t in (comuni, claude):
        assert "non si chiede mai" in t.lower() and "strategy-combiner" in t
    agente = (RADICE / ".claude" / "agents" / "strategy-combiner.md").read_text(encoding="utf-8")
    assert "stock/insieme/" in agente and "research/insieme/" in agente and "accanto" in agente
