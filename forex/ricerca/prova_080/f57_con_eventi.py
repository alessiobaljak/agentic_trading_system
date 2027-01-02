"""Famiglia 57: la ricetta insieme con la tenuta giusta di fine mese (si chiude alle 14:50 solo il primo giorno del mese) e con le vigilie delle banche centrali."""
from forex.ricerca.prova_080.prove import *
from forex.ricerca.prova_080.f41_insieme import mese
if __name__ == "__main__":
    d = dati(); B = {**BASE, "prudenza": 1.25, "mese": MESE}; F = EVENTI["FED"]; E = dict(vigilia=.0005, mattina=.0003, pomeriggio=0., resto_cambio=0.)
    prova("solo cambio", {**B, "mese": None}, d); prova("cambio e fine mese", B, d)
    for s_ in (.5, .75, 1.3): prova(f"  fine mese scala {s_}", {**B, "mese": mese(s_)}, d)
    prova("  resto piu grande", {**B, "mese": mese(resto={1: .0006, 0: .0006, -1: -.0006})}, d); prova("  solo T", {**B, "mese": mese(att={0: -.0012}, resto={-1: -.0005})}, d)
    prova("con vigilia FED", {**B, "eventi": {"FED": F}}, d); prova("con vigilia FED meta", {**B, "eventi": {"FED": {k: v * (.5 if k != "resto_cambio" else 1) for k, v in F.items()}}}, d)
    prova("con vigilia BCE", {**B, "eventi": {"BCE": E}}, d); prova("con tutte e due", {**B, "eventi": {"FED": F, "BCE": E}}, d)
    prova("solo vigilia FED", {**B, "mese": None, "cambio": False, "eventi": {"FED": F}}, d); prova("solo vigilia BCE", {**B, "mese": None, "cambio": False, "eventi": {"BCE": E}}, d); prova("FED, BCE e fine mese senza cambio", {**B, "cambio": False, "eventi": {"FED": F, "BCE": E}}, d); prova("fine mese senza cambio", {**B, "cambio": False}, d)
