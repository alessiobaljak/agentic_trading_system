"""Prova 63: dal valore di prospettiva alle posizioni di ogni mese."""
import pandas as pd
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_063.motore import A, B, C


def valuta(coppia: str) -> str:
    """La valuta diversa dal dollaro di una coppia con il dollaro."""
    return coppia[:3] if coppia[3:] == "USD" else coppia[3:]


def agli_estremi(riga: pd.Series, coppie: list, n: int, quota: float) -> dict:
    di = {valuta(c): c for c in coppie}
    ordine = sorted(di, key=lambda v: (riga[v], v))
    piano = {}
    for verso, scelte in ((1, ordine[:n]), (-1, ordine[-n:])):
        for v in scelte:
            c = di[v]
            piano[c] = (verso if c[:3] == v else -verso, quota)
    return piano


def verso_coppia(riga: pd.Series, coppia: str) -> int:
    base, seconda = coppia[:3], coppia[3:]
    t = lambda v: 0.0 if v == "USD" else float(riga[v])
    return 1 if (t(base), base) < (t(seconda), seconda) else -1


def schemi(tk: pd.DataFrame) -> dict:
    """tk: riga = mese del segnale; lo schema è indicizzato dal mese in cui si scambia."""
    S = {"A": {}, "B": {}, "C": {}, "sole": {c: {} for c in TUTTE}}
    for m, riga in tk.iterrows():
        dopo = m + 1
        S["A"][dopo] = agli_estremi(riga, A, 2, 1.0)
        S["B"][dopo] = agli_estremi(riga, B, 3, 2 / 3)
        S["C"][dopo] = {c: (verso_coppia(riga, c), 4 / 28) for c in C}
        for c in TUTTE:
            S["sole"][c][dopo] = {c: (verso_coppia(riga, c), 1.0)}
    return S


def leggi_tk(percorso) -> pd.DataFrame:
    t = pd.read_csv(percorso, index_col=0)
    t.index = pd.PeriodIndex(t.index, freq="M")
    return t
