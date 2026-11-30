"""Riesame della prova 57 con i contanti al tasso dei buoni del Tesoro (`riesame_contanti.py`, `METODO.md`, sezione 4)."""
import sys

from stock.prove.riesame_contanti import riesame

if __name__ == "__main__":
    riesame("057", finta="--finta" in sys.argv)
