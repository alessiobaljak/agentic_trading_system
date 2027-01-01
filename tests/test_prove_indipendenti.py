"""La regola di pietra (il proprietario, 29 dicembre 2026: «le nuove strategie non possono assolutamente vedere gli anni ed i risultati delle altre
strategie [...] mettilo ovunque tu non possa mai dimenticare»). Testo: `research/VAULT.md`."""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from research.src import registro

RADICE = Path(__file__).resolve().parents[1]
DALLA_PROVA = 309                       # le prove scritte dopo la regola; fino alla 308 è storia (research/VAULT.md)
DALLA_PROVA_AZIONI = 212                # lo stesso per le azioni: fino alla 211 è storia
GANCIO = RADICE / ".claude" / "hooks" / "prove_indipendenti.py"


def _gancio():
    spec = importlib.util.spec_from_file_location("prove_indipendenti", GANCIO)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.mark.parametrize("file", ["CLAUDE.md", "REGOLE_COMUNI.md", "research/VAULT.md", "research/programma7/METODO.md", ".claude/agents/strategy-scout.md",
                                  ".claude/agents/backtest-auditor.md"])
def test_la_regola_sta_scritta_ovunque_con_i_quattro_passi(file):
    t = (RADICE / file).read_text(encoding="utf-8")
    assert "**OGNI STRATEGIA È INDIPENDENTE**" in t and t.count("vede per la prima volta il **2021-2024**") == 1
    assert "solo se passa vede per la prima volta il **2025-2026**" in t and "solo se passa anche quello va nel **paper**" in t


def test_la_regola_si_rilegge_a_ogni_avvio_e_il_blocco_e_acceso():
    assert "LA REGOLA DI PIETRA" in (RADICE / ".claude" / "hooks" / "session-start.sh").read_text(encoding="utf-8")
    ganci = json.loads((RADICE / ".claude" / "settings.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
    assert any("prove_indipendenti.py" in h["command"] and {"Bash", "Read", "Grep", "Glob"} <= set(g["matcher"].split("|")) for g in ganci for h in g["hooks"])
    assert "regola di pietra" in (RADICE / ".claude" / "agents" / "strategy-researcher.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("chi", ["strategy-scout", "strategy-scout-azioni", "strategy-scout-forex"])
@pytest.mark.parametrize("percorso", ["stock/PROGRAMMA_OGNI_GIORNO.md", "stock/METODO_REVISIONE.md", "stock/insieme/RISULTATI_224.md", "stock/miglioramenti/LOG.md", "domande/azioni.json",
                                      "stock/STATO.md", "audits/INDEX.md", "research/insieme/INDEX.md"])
def test_il_blocco_vale_per_i_due_scout_e_copre_anche_le_azioni(chi, percorso):
    m = _gancio()
    assert m.motivo({"agent_type": chi, "tool_name": "Read", "tool_input": {"file_path": f"/home/user/agentic_trading_system/{percorso}"}})
    for lecito in ("stock/README.md", "stock/VAULT.md", "stock/INCARICHI.md", "stock/ricerca/giudizio.py"):
        assert not m.motivo({"agent_type": chi, "tool_name": "Read", "tool_input": {"file_path": f"/home/user/agentic_trading_system/{lecito}"}})


def test_le_regole_di_una_prova_gia_calcolata_non_si_aprono():
    """31 dicembre 2026: in fondo alle regole di 311 e 339 ci sono gli esiti, e il blocco lasciava aprirle. I due esempi e le prove non ancora calcolate restano leggibili."""
    m, p7 = _gancio(), RADICE / "research" / "programma7"
    leggi = lambda nome: m.motivo({"agent_type": "strategy-scout", "tool_name": "Read", "tool_input": {"file_path": str(p7 / nome)}})  # noqa: E731
    assert leggi("TRECENTOUNDICESIMA.md") and leggi("TRECENTOTRENTANOVESIMA.md") and leggi("TRECENTOTRENTUNESIMA.md")
    for esempio in ("TRECENTONOVESIMA.md", "TRECENTODECIMA.md", "METODO_PROVE.md"):
        assert not leggi(esempio)
        assert not _colpe((p7 / esempio).read_text(encoding="utf-8"))


def _colpe(testo: str) -> list:
    """Le frasi che portano nelle regole di una prova i risultati di un'altra, o rendimenti del periodo chiuso."""
    testa = re.split(r"\n## (?:Chiuso prima|Il periodo chiuso)", testo)[0]
    numero = r"[+−-]\s?\d+(?:[.,]\d+)?\s*(?:%|punti)"
    return [m[0].strip()[:160] for p in (rf"[^\n]*\b[Pp]rov[ae] \d+[^.\n]{{0,200}}{numero}", rf"[^\n]*\b202[56]\b[^.\n]{{0,120}}{numero}", rf"[^\n]*{numero}[^.\n]{{0,80}}\b202[56]\b")
            for m in re.finditer(p, testa)]


def test_le_colpe_si_riconoscono():
    assert _colpe("* Parenti: prova 104 (rincorrere le fiammate, −1,74% a operazione)") and _colpe("nel 2025 +12% e poi giù")
    assert not _colpe("* Parente: prova 104 (rincorrere le fiammate): qui la domanda è un'altra. Costi 0,05% per lato, uscita a +30%.")
    assert not _colpe("regole\n## Il periodo chiuso\nprova 309 nel 2025 +12%")


def test_le_regole_delle_prove_nuove_non_citano_i_risultati_delle_altre():
    colpe = {}
    for n, celle in registro.leggi()["prove"].items():
        m = re.search(r"programma(\d+)/([A-Z_]+)\.md", celle[0])
        f = RADICE / "research" / f"programma{m[1]}" / f"{m[2]}.md" if m else None
        if n >= DALLA_PROVA and f and f.exists():
            c = _colpe(f.read_text(encoding="utf-8"))
            if c:
                colpe[n] = c
    assert not colpe, colpe


def test_le_regole_delle_prove_nuove_delle_azioni_non_citano_i_risultati_delle_altre():
    colpe = {}
    for f in (RADICE / "stock" / "ricerca").glob("prova_*/REGOLE.md"):
        if int(f.parent.name.split("_")[1]) >= DALLA_PROVA_AZIONI and _colpe(f.read_text(encoding="utf-8")):
            colpe[f.parent.name] = _colpe(f.read_text(encoding="utf-8"))
    assert not colpe, colpe


def test_i_doppioni_delle_azioni_sono_solo_nomi():
    righe = registro.doppioni_azioni("a")
    assert len(righe) > 150 and not [r for r in righe if re.search(r"\bpassa(no)?\b|\d\s*%|Sharpe \d", r)]


def test_i_doppioni_si_vedono_senza_risultati():
    dati = registro.leggi()
    righe = registro.doppioni(dati, "a")
    assert len(righe) > 300 and not [r for r in righe if re.search(r"\d\s*%|Sharpe \d|\bt [\d−+-]", r)]
    assert any(r.startswith("prova 305:") for r in registro.doppioni(dati, "sotto il prezzo"))
    assert registro.senza_numeri("Rete a 6 scarti (+2,58% a operazione, p 0,18), Sharpe 2,43 → prova 305: no") == "Rete a 6 scarti , Sharpe …"


@pytest.mark.parametrize("strumento,ingresso", [
    ("Read", {"file_path": "/x/research/programma7/RISULTATI_TRECENTOSEIESIMA.md"}), ("Read", {"file_path": "/x/docs/leve_di_profitto.md"}),
    ("Bash", {"command": "python3 -m research.src.registro --riepilogo"}), ("Bash", {"command": "cat research/vault/aperture.json"}),
    ("Bash", {"command": "grep -rn funding research"}), ("Bash", {"command": "ls; grep -n funding research/programma7/TRECENTOCINQUESIMA.md"}), ("Grep", {"pattern": "funding", "path": "/x/research"}), ("Grep", {"pattern": "funding"}),
    ("Bash", {"command": "head research/programma7/risultati_trecentocinquesima/giorni_OA-B.csv.gz"}), ("Read", {"file_path": "/x/stock/ELENCO_PROVE.md"}), ("Read", {"file_path": "/x/research/programma7/TRECENTOCINQUESIMA.md"}),
    ("Bash", {"command": "cd research/programma7 && sed -n 1,20p TRECENTOCINQUESIMA.md"}), ("Bash", {"command": "head -40 research/programma7/TRE*"}),
    ("Read", {"file_path": "/x/research/programma7/METODO.md"}), ("Bash", {"command": "cat research/programma7/*.md"}), ("Grep", {"path": "/x/research/programma6/QUINTA.md", "pattern": "a"}), ("Bash", {"command": "tail -5 research/idee/LOG.md"}),
    ("Read", {"file_path": "/x/stock/ricerca/prova_209/RISULTATI.md"}), ("Bash", {"command": "cat stock/ricerca/prova_142/uscite/anni.json"}), ("Read", {"file_path": "/x/stock/revisioni/INDEX.md"}),
    ("Bash", {"command": "python3 - <<'EOF'\nimport subprocess\nsubprocess.run(['grep', '-rn', 'funding', 'research'])\nEOF"}), ("Bash", {"command": "python3 - <<EOF\nprint(open('docs/leve_di_profitto.md').read())\nEOF"}),
    ("Bash", {"command": "cat <<'EOF'\nciao\nEOF\ngrep -rn funding research"})])
def test_chi_scrive_le_idee_non_puo_leggere_i_risultati(strumento, ingresso):
    m = _gancio()
    assert m.motivo({"agent_type": "strategy-scout", "tool_name": strumento, "tool_input": ingresso})
    assert not m.motivo({"agent_type": "backtest-auditor", "tool_name": strumento, "tool_input": ingresso})
    assert not m.motivo({"tool_name": strumento, "tool_input": ingresso})                   # la sessione principale


@pytest.mark.parametrize("strumento,ingresso", [
    ("Bash", {"command": "python3 -m research.src.registro --doppioni fiammate"}), ("Read", {"file_path": "/x/research/VAULT.md"}),
    ("Bash", {"command": "python3 conta_casi.py"}), ("Bash", {"command": "grep -n def research/src/vault.py | head -5"}),
    ("Bash", {"command": "python3 -m research.src.registro --doppioni notizie | grep -i coin"}), ("Read", {"file_path": "/x/stock/VAULT.md"}), ("Read", {"file_path": "/x/research/programma7/TRECENTODECIMA.md"}),
    ("Bash", {"command": "sed -n 1,40p research/programma7/TRECENTONOVESIMA.md"}), ("Read", {"file_path": "/x/research/VAULT.md"}), ("Read", {"file_path": "/x/stock/ricerca/prova_209/prova.py"}),
    ("Read", {"file_path": "/x/research/programma7/METODO_PROVE.md"}),
    ("Bash", {"command": "cat > /tmp/conta.py <<'EOF'\nx = 'abc'\ni = x.find('b')  # find\nEOF\npython3 /tmp/conta.py"})])
def test_chi_scrive_le_idee_puo_fare_il_suo_lavoro(strumento, ingresso):
    assert not _gancio().motivo({"agent_type": "strategy-scout", "tool_name": strumento, "tool_input": ingresso})


def test_il_metodo_per_le_prove_nuove_non_porta_risultati():
    t = (RADICE / "research" / "programma7" / "METODO_PROVE.md").read_text(encoding="utf-8")
    assert not re.search(r"[+−-]\s?\d+(?:[.,]\d+)?\s*%|\bprova \d+|\b(F5|G1|G11|G1N)\b", t) and "in_vigore" in t


def test_il_gancio_esce_con_il_blocco():
    dati = {"agent_type": "strategy-scout", "tool_name": "Read", "tool_input": {"file_path": "audits/INDEX.md"}}
    r = subprocess.run([sys.executable, str(GANCIO)], input=json.dumps(dati), capture_output=True, text=True)
    assert r.returncode == 2 and "regola di pietra" in r.stderr
    assert subprocess.run([sys.executable, str(GANCIO)], input="{rotto", capture_output=True, text=True).returncode == 0


def test_il_voto_minimo_non_conta_le_altre_prove():
    """Il proprietario, 29 dicembre 2026: «voto minimo resta lo stesso». La stessa serie prende lo stesso voto con un mazzo piccolo o grande."""
    import numpy as np
    import pandas as pd

    from research.programma6 import asticella as a
    g = np.random.default_rng(1)
    lunedi = [18631 + 7 * k for k in range(208)]
    x = pd.Series(0.012 + 0.03 * g.standard_normal(208), index=lunedi)
    altre = {f"{k} X": pd.Series(0.03 * g.standard_normal(208), index=lunedi) for k in range(1, 40)}
    voti = []
    for n in (3, 39):
        r = a.esame(None, ["900 A"], base=({**dict(list(altre.items())[:n]), "900 A": x}, []))["candidate"]["900 A"]
        voti.append((r["in_vigore"]["probabilita"], r["in_vigore"]["t"], r["in_vigore"]["esito"], r["non_ufficiali"]["regola_fino_al_29_dicembre"]["probabilita"]))
    assert voti[0][:3] == voti[1][:3] and voti[0][3] > voti[1][3] and "29 dicembre 2026" in a.REGOLA_IN_VIGORE


hook = _gancio()


# ---- chi calcola vede solo la sua prova (1° gennaio 2027, «Fai tutte e 5») ----
@pytest.fixture
def calcola(tmp_path, monkeypatch):
    monkeypatch.setattr(hook, "MEMORIA", tmp_path / "prove")

    def chiede(strumento, agente="a1", chi="strategy-researcher", **x):
        return hook.motivo({"agent_type": chi, "agent_id": agente, "tool_name": strumento, "tool_input": x})
    return chiede


SUA = "cat research/programma7/TRECENTOQUARANTOTTESIMA.md"


def test_chi_calcola_apre_la_sua_prova_e_non_le_altre(calcola):
    assert not calcola("Bash", command=SUA)
    for lecito in ("sed -n 1,40p research/programma7/RISULTATI_TRECENTOQUARANTOTTESIMA.md", "zcat research/programma7/risultati_trecentoquarantottesima/giorni_A.csv.gz | head", "cat research/trials/trecentoquarantottesima.csv",
                   "cat audits/repro/prova348_2027-01-01_esito.json", "cat research/programma7/trecentotrentaduesima.py", "grep -rn STABILI research/programma7/*.py", "grep -rn --include=*.py funding research/programma6",
                   "git log -1 --format=%h -- research/programma7/TRECENTOQUARANTOTTESIMA.md", "git status --short", "git ls-files --error-unmatch research/programma7/TRECENTOQUARANTOTTESIMA.md", "cat research/vault/aperture.json",
                   "python3 -m research.src.registro --doppioni funding", "ls research/programma7/risultati_trecentesima", "python3 -m pytest -q tests/test_vault.py", "cat research/programma7/risultati_ottantaseiesima/filtri_binance_2026-11-06.json",
                   "cat research/programma7/METODO_PROVE.md", "cat /tmp/x/vault_operazioni.csv"):
        assert not calcola("Bash", command=lecito), lecito
    for vietato in ("cat research/programma7/RISULTATI_TRECENTOQUARANTASEIESIMA.md", "zcat research/programma7/risultati_trecentoquarantaquattresima/settimane_A.csv.gz | head -2", "cat research/trials/trecentoquarantasettesima.csv",
                    "git log --oneline -3", "git log -3 --format='%h %s'", "python3 -m research.src.registro --riepilogo", "python3 -m research.src.registro --prova 346", "grep -rn t research/programma7", "tail docs/andremo_live.md", "cat docs/leve_di_profitto.md",
                    "cat audits/reports/2027-01-01-REVISIONE_AGENTI.md", "cat research/REGISTRO.md", "python3 -m research.src.registro", "python3 -m research.src.registro | head", "cat docs/conto_vero.md", "cat docs/decisioni_del_proprietario.md", "cat research/programma7/TRECENTOQUARANTASEIESIMA.md"):
        assert calcola("Bash", command=vietato), vietato
    assert calcola("Read", file_path="/r/research/programma7/RISULTATI_TRECENTESIMA.md") and not calcola("Read", file_path="/r/research/programma7/RISULTATI_TRECENTOQUARANTOTTESIMA.md")
    assert calcola("Grep", pattern="t", path="/r/research/programma7") and not calcola("Grep", pattern="t", path="/r/research/programma7", glob="*.py")


def test_ogni_ricercatore_ha_la_sua_prova_anche_se_lavorano_insieme(calcola):
    """Il criterio non può essere «non ancora salvato in git»: i risultati degli altri due al lavoro non lo sono ancora."""
    calcola("Bash", command=SUA)
    calcola("Bash", agente="a2", command="cat research/programma7/TRECENTOQUARANTASETTESIMA.md")
    altrui = "cat research/programma7/RISULTATI_TRECENTOQUARANTASETTESIMA.md"
    assert calcola("Bash", command=altrui) and not calcola("Bash", agente="a2", command=altrui)
    assert calcola("Bash", agente="a3", command=altrui)                     # senza una prova sua non apre i risultati di nessuno


@pytest.mark.parametrize("area,chi", [("stock", "strategy-researcher-azioni"), ("forex", "strategy-researcher-forex")])
def test_vale_anche_per_azioni_e_forex(calcola, area, chi):
    assert not calcola("Bash", chi=chi, command=f"cat {area}/ricerca/prova_012/REGOLE.md {area}/README.md")
    assert not calcola("Bash", chi=chi, command=f"cat {area}/ricerca/prova_012/RISULTATI.md {area}/ricerca/prova_012/varianti.csv")
    assert calcola("Bash", chi=chi, command=f"cat {area}/ricerca/prova_011/RISULTATI.md") and calcola("Bash", chi=chi, command=f"cat {area}/ricerca/prova_0121/RISULTATI.md") and calcola("Bash", chi=chi, command=f"cat {area}/STATO.md")
    assert not calcola("Bash", chi=chi, command=f"cat {area}/ricerca/prova_011/calcolo.py")


def test_chi_scrive_le_idee_non_aggira_il_blocco_con_un_programma():
    def scrive(**x):
        return hook.motivo({"agent_type": "strategy-scout", "tool_name": "Write", "tool_input": x})
    assert scrive(file_path="/tmp/x/conta.py", content="open('research/programma7/RISULTATI_TRECENTESIMA.md').read()")
    assert not scrive(file_path="/tmp/x/conta.py", content="from research.src import vault\npan = vault.pannello_sviluppo()")
    assert not scrive(file_path="research/programma7/TRECENTOCINQUANTESIMA.md", content="Si consegna RISULTATI_TRECENTOCINQUANTESIMA.md e il registro in research/trials/")


def test_il_blocco_e_collegato_anche_a_chi_scrive_file():
    d = json.loads((RADICE / ".claude" / "settings.json").read_text(encoding="utf-8"))
    collegati = {g["matcher"] for g in d["hooks"]["PreToolUse"] if any("prove_indipendenti.py" in h["command"] for h in g["hooks"])}
    assert collegati == {"Bash|Read|Grep|Glob", "Edit|Write"}


# ---- i nomi senza esiti (1° gennaio 2027) ----
@pytest.mark.parametrize("prima,dopo", [
    ("CM: il funding coperto (la 157 rifatta dopo il FAIL di backtest-auditor): due portafogli", "CM: il funding coperto: due portafogli"),
    ("FS: con lo stop al minuto (idea 281; i due problemi della revisione della 278 prima di proporre F5T per il demo; regole in X)", "FS: con lo stop al minuto (idea 281; regole in X)"),
    ("Comprare al lunedì (vicina alla 35, già nel paper e sul demo)", "Comprare al lunedì (vicina alla 35)"),
    ("**Il Bitcoin che passa un numero tondo**", "Il Bitcoin che passa un numero tondo"),
    ("Il valore del prospetto (Barberis, Mukherjee e Wang 2016)", "Il valore del prospetto (Barberis, Mukherjee e Wang 2016)")])
def test_il_nome_di_una_prova_non_dice_com_e_andata(prima, dopo):
    assert registro.senza_esiti(registro.senza_numeri(prima)) == dopo


def test_nessun_titolo_dei_doppioni_dice_un_esito():
    """Con parole che prendono quasi tutto, nelle tre aree: niente «rifatta dopo il FAIL», «già nel paper», «bocciata»."""
    dati = registro.leggi(registro.REGISTRO)
    righe = {r for w in ("e", "a", "o") for r in registro.doppioni(dati, w)}
    assert len(righe) > 600
    colpe = [r for r in righe if re.search(r"\bFAIL\b|nel paper|sul demo|conto vero|bocciat|promettent|backtest-auditor|\*\*", r) and not r.startswith("idea 137:")]      # la 137 è «Il riesame delle prove bocciate di poco»: non dice quali
    assert not colpe, colpe[:5]


def test_non_si_cerca_com_e_andata(capsys):
    for parola in ("bocciata", "nel paper", "promettente", "3,5"):
        registro.main(["--doppioni", parola])
        assert "chiede com'è andata" in capsys.readouterr().out


def test_i_file_che_arrivano_da_soli_non_dicono_quale_strategia_ha_vinto():
    """CLAUDE.md arriva anche a chi cerca e a chi calcola: 25 frasi dicevano un esito. Le decisioni intere stanno in docs/decisioni_del_proprietario.md."""
    for f in ("CLAUDE.md", "REGOLE_COMUNI.md", "research/INCARICHI.md", ".claude/agents/strategy-scout.md", ".claude/agents/strategy-researcher.md", "research/programma7/METODO_PROVE.md", "research/programma7/CHI_CALCOLA.md", "research/VAULT.md"):
        trovate = [r[:160] for r in (RADICE / f).read_text(encoding="utf-8").splitlines() if re.search(r"(?<![a-z0-9])(f5t?|g1[nt]?|g11)(?![a-z0-9])", r.lower().replace("_", " "))]
        assert not trovate, (f, trovate)


def test_la_scheda_dei_fatti_non_porta_esiti():
    """Le due pagine che chi cerca e chi calcola leggono sempre: niente numeri di prove, rendimenti con il segno, paper, demo o conto vero."""
    for f in ("METODO_PROVE.md", "CHI_CALCOLA.md"):
        testo = (RADICE / "research" / "programma7" / f).read_text(encoding="utf-8")
        assert not _colpe(testo) and not re.search(r"\b[Pp]rov[ae] \d+|[+−]\d+(,\d+)?%|\bdemo\b|\bconto vero\b|\bnon passa\b", testo), f
        assert len(testo.splitlines()) <= 220


def test_i_minimi_della_scheda_sono_quelli_del_conto():
    leggi = lambda p: json.loads((RADICE / p).read_text(encoding="utf-8"))["filtri"]  # noqa: E731
    assert leggi("research/src/minimi_binance.json") == leggi("bot/portafoglio/filtri_conto_vero.json")
