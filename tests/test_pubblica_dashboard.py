"""Vercel non si satura: la dashboard va online a orari fissi, con un tetto, mai a ogni salvataggio (il proprietario, 2 gennaio 2027)."""
import json
import re
from datetime import datetime, timedelta, timezone

from scripts import pubblica_dashboard as p

LAVORO = (p.RADICE / ".github" / "workflows" / "pubblica_dashboard.yml").read_text(encoding="utf-8")


def test_l_interruttore_delle_pubblicazioni_c_e_e_il_resto_del_file_non_cambia():
    v = json.loads(p.VERCEL.read_text(encoding="utf-8"))
    assert isinstance(v["git"]["deploymentEnabled"], bool)          # acceso solo per i secondi di una pubblicazione: lo spegne il lavoro stesso
    acceso = json.loads(p.con_interruttore(p.VERCEL.read_text(encoding="utf-8"), True))
    spento = json.loads(p.con_interruttore(json.dumps(acceso), False))
    assert acceso["git"]["deploymentEnabled"] is True and spento["git"]["deploymentEnabled"] is False
    assert acceso["ignoreCommand"] == spento["ignoreCommand"] == v["ignoreCommand"]
    assert json.loads(p.con_interruttore('{"ignoreCommand": "x"}', False)) == {"ignoreCommand": "x", "git": {"deploymentEnabled": False}}


def test_si_pubblica_solo_se_e_cambiata_e_sotto_il_tetto():
    assert p.decidi(True, 0) == "" and p.decidi(True, p.TETTO - 1) == ""
    assert "uguale" in p.decidi(False, 0) and "tetto" in p.decidi(True, p.TETTO) and "limite di Vercel" in p.decidi(True, 0, p.LIMITE)


def test_il_conto_delle_24_ore_scorre():
    ora = datetime(2027, 1, 2, 9, 0, tzinfo=timezone.utc)
    f = lambda ore: {"created_at": (ora - timedelta(hours=ore)).strftime("%Y-%m-%dT%H:%M:%SZ")}
    assert p.nelle_ultime_24_ore([f(1), f(23), f(25), f(60)], ora) == 2


def test_il_lavoro_non_parte_a_ogni_salvataggio_e_resta_molto_sotto_il_limite_di_vercel():
    assert "push:" not in LAVORO and "workflow_dispatch" in LAVORO and "concurrency" in LAVORO and "--da-solo" in LAVORO
    nome = re.search(r"workflows: \[(.+)\]", LAVORO)[1]
    assert f"name: {nome}\n" in (p.RADICE / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")      # se i test cambiano nome, la pubblicazione non partirebbe più
    assert p.PAUSA_MIN >= 90 and p.TETTO <= 25 and p.LIMITE <= 80      # il limite di Vercel è 100 e vale per tutte le aree


def test_da_solo_aspetta_due_ore_e_la_mattina():
    f = lambda h, m=0: datetime(2027, 1, 2, h, m, tzinfo=timezone.utc)
    ultima = [{"created_at": "2027-01-02T08:30:08Z"}]
    assert "minuti fa" in p.e_ora(ultima, f(9, 40)) and p.e_ora(ultima, f(10, 30)) == "" and p.e_ora([], f(12)) == ""
    assert "notte" in p.e_ora(ultima, f(23)) and "notte" in p.e_ora(ultima, f(4))
