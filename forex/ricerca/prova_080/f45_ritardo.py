"""Famiglia 45: le ricette se si decide prima o si arriva in ritardo, e con altre ore d'uscita. Uso: f45 segnale,decisione,mattina ..."""
import sys
from forex.ricerca.prova_080 import ricette as R
from forex.ricerca.prova_080.prove import voto
if __name__ == "__main__":
    for a, b, m in (x.split(",") for x in sys.argv[1:]):
        R.SEGNALE, R.DECISIONE, R.MATTINA = (930, int(a)), int(b), int(m); R.ORE = [R.MATTINA, R.PRIMA_BCE, R.MERIGGIO, R.DECISIONE, R.PRIMA_FED]; d = R.leggi(R.ORE, [R.SEGNALE[0], R.SEGNALE[1]])
        for N in (1, 2, 3): print("segnale", a, "decisione", b, "uscita", m, "ricetta", N, voto(R.calcola(R.RICETTE[N], d)[0]), flush=True)
