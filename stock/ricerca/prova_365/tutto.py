"""Prova 365: fa in fila la ricerca vera, l'esame (programma separato), lo sconto, i 20 giri contro il caso e la lettura.
Riprendibile: ogni passo finito lascia un segno in dati/p365/tmp; dentro i passi si riprende per generazione e per pezzi."""
import fcntl
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dati
from ricerca import diario_file
from esame_365 import registra


def passo(nome, programma, *argomenti):
    segno = dati.TMP / f"fatto_{nome}"
    if segno.exists():
        return
    for tentativo in (1, 2, 3):
        diario_file(f"inizio {nome} (tentativo {tentativo})")
        with open(dati.TMP / "errori.txt", "a") as err:
            r = subprocess.run([sys.executable, str(dati.QUI / programma), *argomenti], stdout=err, stderr=err)
        if r.returncode == 0:
            segno.touch()
            diario_file(f"fine {nome}")
            return
        diario_file(f"ERRORE in {nome}, codice {r.returncode} (dettagli in dati/p365/tmp/errori.txt)")
        registra([f"tutte,interrotta da un errore nel passo {nome} tentativo {tentativo},,,,,,"])
        time.sleep(60)
    diario_file("FERMO: tre errori di fila")
    sys.exit(1)


def main():
    blocco = open(dati.TMP / "tutto.lock", "w")
    fcntl.flock(blocco, fcntl.LOCK_EX | fcntl.LOCK_NB)          # una copia sola
    f = dati.QUI / "impronte_dati.json"
    ora = dati.impronte()
    import hashlib
    for nome in ("barre_tutte.parquet", "legame_tutte.parquet", "fred_DTB3.csv", "p61_fred_DTB3.csv", "p365/tmp/azioni.npz"):
        if (dati.D / nome).exists():
            h = hashlib.sha256()
            with open(dati.D / nome, "rb") as g:
                while pezzo := g.read(1 << 22):
                    h.update(pezzo)
            ora[nome] = h.hexdigest()
    if f.exists():
        assert json.loads(f.read_text()) == ora, "i dati sono cambiati dopo l'inizio"
    else:
        f.write_text(json.dumps(ora, indent=1))
    passo("ricerca_0", "ricerca.py", "0")
    passo("esame_0", "esame_365.py", "versioni", "0")
    passo("sconto", "esame_365.py", "sconto")
    for g in range(1, 21):
        passo(f"ricerca_{g}", "ricerca.py", str(g))
        passo(f"esame_{g}", "esame_365.py", "versioni", str(g))
    passo("lettura", "esame_365.py", "lettura")
    diario_file("CALCOLO FINITO")


if __name__ == "__main__":
    main()
