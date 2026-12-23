"""L'elenco dei file che il secondo demo porta sulla macchina (`file.txt`): il programma del giro, la pagina, e i moduli del paper e delle prove
che importano. L'installatore copia solo questi; il test controlla che l'elenco sia completo e senza file in più.

    python3 -m stock.demo2.macchina.pacchetto                   # riscrive file.txt
    python3 -m stock.demo2.macchina.pacchetto --copia CARTELLA  # copia i file in CARTELLA (per le prove; sulla macchina lo fa installa_demo2.sh)
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[3]
ELENCO = Path(__file__).with_name("file.txt")
DATI = ["stock/ricerca/prova_017/riunioni_fed_2016_2024.csv", "stock/ricerca/prova_118/risultati/singole_leva2.csv"]
_MODULI = ("import sys, stock.demo2.macchina.avvia, stock.demo2.macchina.controllo, stock.demo2_dashboard\n"
           "for m in list(sys.modules.values()):\n"
           "    f = getattr(m, '__file__', None)\n"
           "    if f and (m.__name__ == 'stock' or m.__name__.startswith('stock.')): print(f)\n")


def elenco() -> list:
    r = subprocess.run([sys.executable, "-W", "ignore", "-B", "-c", _MODULI], cwd=RADICE, capture_output=True, text=True, check=True)
    f = {str(Path(x).resolve().relative_to(RADICE)) for x in r.stdout.split()}
    for x in list(f):                                         # gli __init__.py delle cartelle, quando ci sono
        for p in Path(x).parents:
            if str(p) != "." and (RADICE / p / "__init__.py").exists():
                f.add(str(p / "__init__.py"))
    return sorted(f | set(DATI))


def leggi() -> list:
    return [x for x in ELENCO.read_text(encoding="utf-8").split("\n") if x.strip()]


def copia(dove: Path) -> int:
    for x in leggi():
        (dove / x).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(RADICE / x, dove / x)
    return len(leggi())


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--copia":
        print(f"{copia(Path(sys.argv[2]))} file copiati in {sys.argv[2]}")
    else:
        ELENCO.write_text("\n".join(elenco()) + "\n", encoding="utf-8")
        print(f"{ELENCO}: {len(leggi())} file")
