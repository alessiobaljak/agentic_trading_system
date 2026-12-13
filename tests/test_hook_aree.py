"""Il blocco delle aree (`.claude/hooks/aree.py`, richiesta del proprietario dell'11 novembre 2026): ogni sessione scrive solo nella
sua area e nei file in comune; leggere e' sempre permesso."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

RADICE = Path(__file__).resolve().parents[1]
HOOK = RADICE / ".claude" / "hooks" / "aree.py"
sys.path.insert(0, str(HOOK.parent))
import aree  # noqa: E402

MAPPA = aree.carica()
R = str(RADICE)


def _m(strumento, x, area):
    ingresso = x if isinstance(x, dict) else {"command": x}
    return aree.motivo(strumento, ingresso, area, MAPPA, R)


def test_la_mappa_conosce_le_aree_e_la_sessione_crypto():
    """Dall'11 dicembre 2026 l'area azioni riparte da zero: la sua sessione nuova si registra da sola (le vecchie sono tolte)."""
    assert MAPPA["sessioni"]["01Cp2h5z2VoCmU6nnMGp1yEh"] == "crypto"
    assert set(MAPPA["aree"]) >= {"crypto", "stock"} and "trader_ai" not in MAPPA["aree"]


@pytest.mark.parametrize("rel,chi", [
    ("bot/main.py", "crypto"), ("research/REGISTRO.md", "crypto"), ("ops/requests/x.req", "crypto"), ("docs/andremo_live.md", "crypto"),
    ("stock/avanti/a.py", "stock"), ("dashboard/app/components/stock/Azioni.tsx", "stock"),
    ("dashboard/app/page.tsx", "comune"), ("dashboard/prova/dati.ts", "comune"), (".github/workflows/x.yml", "comune"),
    ("AREE.json", "comune"), ("CLAUDE.md", "comune"), (".claude/settings.json", "comune"),
])
def test_proprietario(rel, chi):
    assert aree.proprietario(rel, MAPPA) == chi


@pytest.mark.parametrize("strumento,x", [
    ("Write", {"file_path": f"{R}/bot/portafoglio/f5.py"}),
    ("Edit", {"file_path": f"{R}/research/REGISTRO.md"}),
    ("Write", {"file_path": f"{R}/dashboard/app/page.tsx"}),
    ("Write", {"file_path": "/tmp/claude-0/scratchpad/x.py"}),
    ("Bash", "cat >> docs/andremo_live.md <<'EOF'\nrm stock/x\nEOF"),
    ("Bash", "git add research/notizie research/trader_copiati && git commit -q -m \"a > stock/b\""),
    ("Bash", "cat stock/README.md > /tmp/claude-0/x.txt"),
    ("Bash", "grep -n x stock/README.md"),
])
def test_crypto_scrive_le_sue_cartelle_e_le_comuni(strumento, x):
    assert _m(strumento, x, "crypto") == "", x


@pytest.mark.parametrize("strumento,x", [
    ("Write", {"file_path": f"{R}/stock/avanti/a.py"}),
    ("Edit", {"file_path": f"{R}/dashboard/app/components/stock/Azioni.tsx"}),
    ("Bash", "echo x > stock/nota.md"),
    ("Bash", "rm -rf stock/avanti/giorni"),
    ("Bash", "git add stock/avanti"),
    ("Bash", "cp /tmp/a.py dashboard/app/components/stock/a.tsx"),
    ("Bash", "sed -i 's/a/b/' stock/README.md"),
])
def test_crypto_non_scrive_le_azioni(strumento, x):
    assert "area «stock»" in _m(strumento, x, "crypto"), x


@pytest.mark.parametrize("strumento,x,bloccato", [
    ("Write", {"file_path": f"{R}/stock/avanti/a.py"}, False),
    ("Write", {"file_path": f"{R}/dashboard/app/components/stock/Operazioni.tsx"}, False),
    ("Write", {"file_path": f"{R}/.github/workflows/stock.yml"}, False),
    ("Write", {"file_path": f"{R}/bot/main.py"}, True),
    ("Edit", {"file_path": f"{R}/research/REGISTRO.md"}, True),
    ("Bash", "echo x >> docs/andremo_live.md", True),
    ("Bash", "git add ops/requests/0800-x.req", True),
])
def test_stock_scrive_solo_le_sue_cartelle(strumento, x, bloccato):
    assert bool(_m(strumento, x, "stock")) is bloccato, x


def test_sessione_non_registrata_scrive_solo_i_comuni():
    assert _m("Write", {"file_path": f"{R}/dashboard/app/page.tsx"}, None) == ""
    assert "non ha un'area registrata" in _m("Write", {"file_path": f"{R}/bot/main.py"}, None)
    assert "non ha un'area registrata" in _m("Write", {"file_path": f"{R}/stock/a.py"}, None)


def test_come_hook_vero():
    def gira(sessione, dati):
        amb = dict(os.environ)
        amb.pop("CLAUDE_CODE_REMOTE_SESSION_ID", None)
        if sessione:
            amb["CLAUDE_CODE_REMOTE_SESSION_ID"] = sessione
        return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(dati), capture_output=True, text=True, env=amb)
    scrivi_stock = {"tool_name": "Write", "tool_input": {"file_path": f"{R}/stock/x.md"}, "cwd": R}
    r = gira("cse_01Cp2h5z2VoCmU6nnMGp1yEh", scrivi_stock)
    assert r.returncode == 2 and "[aree]" in r.stderr
    assert gira("cse_017Vw3XC56GxQ5Fj3d48vf6H", scrivi_stock).returncode == 2      # sessione vecchia tolta: non registrata
    assert gira("", scrivi_stock).returncode == 0                          # fuori da una sessione remota: niente blocco
    assert subprocess.run([sys.executable, str(HOOK)], input="non e' json", capture_output=True, text=True).returncode == 0


@pytest.mark.parametrize("rel", ["REGOLE_COMUNI.md", "AREE.md", "CLAUDE.md", ".claude/agents/strategy-scout.md", ".claude/hooks/aree.py",
                                 ".claude/settings.json"])
def test_le_regole_comuni_le_scrive_solo_il_custode(rel):
    """Decisione del proprietario dell'11 dicembre 2026: le altre sessioni non cambiano le regole comuni (REGOLE_COMUNI.md)."""
    assert MAPPA["custode"] == "crypto"
    assert _m("Write", {"file_path": f"{R}/{rel}"}, "crypto") == ""
    for area in ("stock", "trader_ai", None):
        assert "regola comune" in _m("Write", {"file_path": f"{R}/{rel}"}, area), (rel, area)
    assert "regola comune" in _m("Bash", f"sed -i 's/a/b/' {rel}", "stock")


def test_le_altre_sessioni_scrivono_ancora_la_loro_scheda_e_la_registrazione():
    assert _m("Write", {"file_path": f"{R}/dashboard/app/components/stock/Azioni.tsx"}, "stock") == ""
    assert _m("Bash", "git add AREE.json", "stock") == ""


@pytest.mark.parametrize("x", [
    "git log --oneline -- stock/",
    "git --no-pager log -5",
    "git -C /home/user/agentic_trading_system show f0f4989~1:stock/STATO.md",
    "git show HEAD~3",
    "git diff f0f4989~1 HEAD -- stock",
    "git checkout 6e17c85 -- stock/avanti",
    "git restore --source=f0f4989~1 stock/",
    "git fetch --unshallow origin claude/brave-albattani-1b12fv",
    "git cat-file -p 5bb6242",
    "gh api repos/alessiobaljak/agentic_trading_system/commits?path=stock",
    "curl -s https://raw.githubusercontent.com/alessiobaljak/agentic_trading_system/5bb6242/stock/STATO.md",
])
def test_le_azioni_ripartite_non_aprono_la_storia(x):
    """Decisione del proprietario dell'11 dicembre 2026: l'area azioni riparte da zero e non riapre il lavoro vecchio."""
    assert MAPPA["aree"]["stock"]["storia_chiusa_prima_del"] == "2026-12-11"
    assert "ripartita da zero" in _m("Bash", x, "stock"), x
    assert "ripartita da zero" not in _m("Bash", x, "crypto"), x


@pytest.mark.parametrize("x", [
    "git status --short", "git add stock/README.md", "git commit -q -m 'x' -- stock/README.md", "git diff", "git diff --cached",
    "git fetch -q origin claude/brave-albattani-1b12fv", "git merge -q --no-edit origin/claude/brave-albattani-1b12fv",
    "git push -q origin HEAD:claude/brave-albattani-1b12fv", "cat REGOLE_COMUNI.md",
])
def test_le_azioni_lavorano_sui_file_di_oggi(x):
    assert "ripartita da zero" not in _m("Bash", x, "stock"), x


def test_le_azioni_non_aprono_le_pagine_della_storia_su_github():
    assert "ripartita da zero" in _m("WebFetch", {"url": "https://github.com/alessiobaljak/agentic_trading_system/commits/x"}, "stock")
    assert _m("WebFetch", {"url": "https://www.sec.gov/edgar"}, "stock") == ""


@pytest.mark.parametrize("x,bloccato", [
    ("git restore audits/AUDIT_LOG.md audits/INDEX.md audits/KNOWN_PITFALLS.md", False),
    ("git restore -- audits/INDEX.md", False),
    ("git restore --staged --worktree audits/INDEX.md", False),
    ("git restore -SW audits/INDEX.md", False),
    ("git restore --source=HEAD~1 audits/INDEX.md", True),
    ("git restore --source HEAD~1 audits/INDEX.md", True),
    ("git restore -s HEAD~1 audits/INDEX.md", True),
    ("git restore -Ws HEAD~1 audits/INDEX.md", True),
    ("git checkout -- audits/INDEX.md", True),
    ("git add audits/INDEX.md", True),
])
def test_si_scartano_le_modifiche_locali_di_unaltra_area(x, bloccato):
    """Richiesta del proprietario del 13 dicembre 2026: `git restore` senza sorgente riporta un file di un'altra area alla versione
    salvata (scarta solo le modifiche locali, nessun contenuto nuovo); con una sorgente scelta resta bloccato."""
    assert bool(_m("Bash", x, "stock")) is bloccato, x
