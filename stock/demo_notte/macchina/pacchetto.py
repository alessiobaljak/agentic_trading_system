"""I file che la notte fra azioni porta sulla macchina (`file.txt`), trovati importando il programma; più i modelli. Uso: python3 -m stock.demo_notte.macchina.pacchetto [--copia CARTELLA]"""
import shutil, subprocess, sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[3]; ELENCO = Path(__file__).with_name("file.txt")
_MODULI = ("import sys, stock.demo_notte.avvia, stock.demo_notte.macchina.controllo, stock.ricerca.prova_170.prova\nfor m in list(sys.modules.values()):\n    f = getattr(m, '__file__', None)\n"
           "    if f and (m.__name__ == 'stock' or m.__name__.startswith('stock.')): print(f)\n")


def elenco() -> list:
    r = subprocess.run([sys.executable, "-W", "ignore", "-B", "-c", _MODULI], cwd=RADICE, capture_output=True, text=True, check=True)
    f = {str(Path(x).resolve().relative_to(RADICE)) for x in r.stdout.split()}
    for x in list(f):
        f |= {str(p / "__init__.py") for p in Path(x).parents if str(p) != "." and (RADICE / p / "__init__.py").exists()}
    return sorted(f | {str(p.relative_to(RADICE)) for p in (RADICE / "stock/paper/modelli").glob("v2_*.joblib")} | {"stock/ricerca/prova_017/riunioni_fed_2016_2024.csv"})


def leggi() -> list: return [x for x in ELENCO.read_text(encoding="utf-8").split("\n") if x.strip()]


def copia(dove: Path) -> int:
    for x in leggi(): (dove / x).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(RADICE / x, dove / x)
    return len(leggi())


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--copia": print(copia(Path(sys.argv[2])), "file copiati")
    else: ELENCO.write_text("\n".join(elenco()) + "\n", encoding="utf-8"); print(len(leggi()), "file")
