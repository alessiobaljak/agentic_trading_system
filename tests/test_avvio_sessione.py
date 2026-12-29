"""L'avvio delle sessioni non riempie il disco (29 dicembre 2026: 22 GB di avanzi di pip nella sessione delle azioni)."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

AVVIO = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "session-start.sh"

FINTO_PYTHON = """#!/bin/bash
case "$*" in
  *"pip install"*)
    echo "$PIP_ONLY_BINARY|$TMPDIR|$*" >> "$REGISTRO"
    mkdir -p "$TMPDIR/pip-install-x" && echo avanzo > "$TMPDIR/pip-install-x/sorgente"
    exit 1 ;;
  *sys.executable*) echo "$0" ;;
esac
"""


def _avvia(tmp_path: Path) -> tuple[Path, list[str], str]:
    progetto, programmi, tmp = tmp_path / "progetto", tmp_path / "programmi", tmp_path / "tmp"
    for d in (progetto, programmi, tmp):
        d.mkdir(exist_ok=True)
    (progetto / "requirements.txt").write_text("numpy==1.26.4\npytest==8.2.0\n")
    for nome in ("python", "python3"):
        (programmi / nome).write_text(FINTO_PYTHON)
        (programmi / nome).chmod(0o755)
    registro = tmp_path / "pip.txt"
    ambiente = {"PATH": f"{programmi}:/usr/bin:/bin", "HOME": str(tmp_path), "CLAUDE_CODE_REMOTE": "true", "CLAUDE_PROJECT_DIR": str(progetto),
                "TMPDIR": str(tmp), "REGISTRO": str(registro), "GIT_CEILING_DIRECTORIES": str(tmp_path)}
    r = subprocess.run(["bash", str(AVVIO)], env=ambiente, capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return tmp, registro.read_text().splitlines(), r.stdout


def test_pip_usa_solo_pacchetti_pronti_e_non_lascia_avanzi(tmp_path):
    tmp, righe, uscita = _avvia(tmp_path)
    assert len(righe) >= 8                                      # aggiornamento di pip, ricerca (due tentativi) e librerie, bot
    for r in righe:
        solo_pronti, cartella, _ = r.split("|", 2)
        assert solo_pronti == ":all:" and cartella.startswith(f"{tmp}/avvio-sessione-pip."), r
    assert list(tmp.iterdir()) == []                            # anche se pip fallisce ogni volta
    assert "Completato" in uscita


def test_l_avvio_toglie_gli_avanzi_di_uno_ucciso_ma_non_quelli_di_uno_in_corso(tmp_path):
    tmp = tmp_path / "tmp"
    finito = subprocess.Popen(["true"])
    finito.wait()
    morto, vivo, altro = tmp / f"avvio-sessione-pip.{finito.pid}", tmp / f"avvio-sessione-pip.{os.getpid()}", tmp / "roba-di-altri"
    for d in (morto, vivo, altro):
        d.mkdir(parents=True)
        (d / "file").write_text("x")
    _avvia(tmp_path)
    assert not morto.exists() and (vivo / "file").exists() and (altro / "file").exists()


def test_nessun_pip_fuori_dalla_funzione_che_pulisce():
    righe = [r for r in AVVIO.read_text(encoding="utf-8").splitlines() if "pip install" in r and not r.lstrip().startswith("#")]
    assert len(righe) == 1 and righe[0].startswith("installa()")
