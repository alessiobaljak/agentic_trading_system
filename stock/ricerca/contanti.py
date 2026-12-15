"""Il rendimento dei contanti di ogni giorno (buoni del Tesoro a 3 mesi, FRED DTB3), per l'esame al netto degli interessi.

Decisione del proprietario, 15 dicembre 2026: «sì, misura il guadagno al netto degli interessi». Dalla prova 69 l'esame
(`prova_001/esame.py`) si chiama con `contanti=contanti_giornalieri(indice)`: strategia e confronto vengono giudicati sul
rendimento oltre i contanti. Il tasso usato per il giorno t è quello pubblicato fino al giorno prima (nessuno sguardo avanti).
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

DATI = Path(__file__).resolve().parent / "dati"
FILE = DATI / "fred_DTB3.csv"
FILE_GIA_SCARICATO = DATI / "p61_fred_DTB3.csv"
URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd=2006-01-01&coed=2024-12-31"
GIORNI = 252


def _leggi() -> pd.Series:
    for f in (FILE, FILE_GIA_SCARICATO):
        if f.exists():
            d = pd.read_csv(f)
            break
    else:
        import io, requests
        r = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        DATI.mkdir(parents=True, exist_ok=True)
        FILE.write_text(r.text)
        d = pd.read_csv(io.StringIO(r.text))
    d.columns = ["data", "tasso"]
    s = pd.to_numeric(d["tasso"], errors="coerce")
    s.index = pd.to_datetime(d["data"])
    return s[s.index <= "2024-12-31"].dropna()


def contanti_giornalieri(indice) -> pd.Series:
    """Rendimento giornaliero dei contanti sugli stessi giorni dell'indice: tasso del giorno di borsa prima / 100 / 252."""
    indice = pd.DatetimeIndex(indice)
    tasso = _leggi().reindex(_leggi().index.union(indice)).ffill().shift(1)
    return (tasso.reindex(indice) / 100.0 / GIORNI).fillna(0.0)
