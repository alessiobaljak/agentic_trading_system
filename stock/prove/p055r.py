"""Riesame della prova 55 con i contanti al tasso dei buoni del Tesoro (`riesame_contanti.py`, `METODO.md`, sezione 4)."""
import sys

from stock.prove.riesame_contanti import riesame

if __name__ == "__main__":
    riesame("055", finta="--finta" in sys.argv)
