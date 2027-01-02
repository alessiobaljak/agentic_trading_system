"""Famiglia 41: cambio di Londra e fine mese nello stesso conto: scala dell'attesa di fine mese, quali giorni, avversione al rischio."""
from forex.ricerca.prova_080.prove import *
def mese(scala=1.0, att={2: .0009, 1: .0009, 0: -.0012}, resto={1: .0004, 0: .0004, -1: -.0005}, soglia=.02, massimo=1.5): return dict(soglia=soglia, massimo=massimo, attesa={k: v * scala for k, v in att.items()}, resto={k: v * scala for k, v in resto.items()})
if __name__ == "__main__":
    d = dati(); B = BASE
    prova("solo cambio di Londra", B, d); prova("con fine mese", {**B, "mese": mese()}, d)
    for s in (.5, .75, 1.3, 1.6): prova(f"fine mese scala {s}", {**B, "mese": mese(s)}, d)
    prova("solo T", {**B, "mese": mese(att={0: -.0012}, resto={-1: -.0005})}, d); prova("T-1 e T", {**B, "mese": mese(att={1: .0009, 0: -.0012}, resto={0: .0004, -1: -.0005})}, d)
    prova("senza resto al mattino", {**B, "mese": mese(resto={})}, d)
    for so, mx in ((.01, 1.), (.03, 1.5), (.02, 1.), (.02, 2.)): prova(f"soglia {so} massimo {mx}", {**B, "mese": mese(soglia=so, massimo=mx)}, d)
    for av in (5, 7, 15, 20): prova(f"con fine mese, avversione {av}", {**B, "mese": mese(), "avversione": float(av)}, d)
