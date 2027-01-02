"""Ricerca 68: il lotto minimo di 1.000 dollari su un conto da 10.000: quanto cambia."""
import pandas as pd
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import riga
print(pd.DataFrame({f"ricetta {N} lotto {l}": riga({**C, "lotto": l}) for N, C in rc.RICETTE.items() for l in (.01, 100, 1000, 2000)}).T.to_string())
