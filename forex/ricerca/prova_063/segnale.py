"""Prova 63: scarica i cambi della Banca centrale europea, li taglia subito al 31/12/2024 e calcola il valore di prospettiva."""
import io
import urllib.request
import zipfile
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path(__file__).parent
DATI = QUI.parent / "dati" / "p063"
URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
VALUTE = "EUR GBP JPY CHF AUD NZD CAD SEK NOK SGD ZAR MXN PLN HUF CZK TRY DKK HKD".split()
FINE = pd.Timestamp("2024-12-31")
K = 60


def cambi() -> pd.DataFrame:
    """Dollari per un'unità di ogni valuta. Il file intero resta solo in memoria: su disco va la parte tagliata."""
    f = DATI / "bce.csv.gz"
    if not f.exists():
        DATI.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "ricerca"}), timeout=60) as r:
            z = zipfile.ZipFile(io.BytesIO(r.read()))
        t = pd.read_csv(z.open(z.namelist()[0]), index_col=0, parse_dates=True, na_values=["N/A"]).sort_index()
        t = t.loc[:FINE, ["USD"] + [v for v in VALUTE if v != "EUR"]]
        t.to_csv(f)
    t = pd.read_csv(f, index_col=0, parse_dates=True)
    if t.index.max() > FINE:
        raise SystemExit("file non tagliato")
    t["EUR"] = 1.0
    return pd.DataFrame({v: t["USD"] / t[v] for v in VALUTE})


def pesi(p, g):
    return p ** g / (p ** g + (1 - p) ** g) ** (1 / g)


def tk(m: np.ndarray) -> float:
    k = len(m)
    neg, pos = np.sort(m[m < 0]), np.sort(m[m >= 0])[::-1]
    totale = 0.0
    for gruppo, g, segno in ((neg, 0.69, -2.25), (pos, 0.61, 1.0)):
        if len(gruppo):
            w = np.diff(pesi(np.arange(len(gruppo) + 1) / k, g))
            totale += float(np.sum(w * segno * np.abs(gruppo) ** 0.88))
    return totale


def fine_mese() -> pd.DataFrame:
    c = cambi()
    return c.groupby(c.index.to_period("M")).tail(1)


def segnale(da="2014-12", a="2024-11") -> pd.DataFrame:
    """Riga = mese del segnale (si scambia il mese dopo)."""
    f = fine_mese()
    f.index = f.index.to_period("M")
    mov = f / f.shift(1) - 1
    righe = {}
    for m in pd.period_range(da, a, freq="M"):
        x = mov.loc[m - (K - 1):m]
        if len(x) != K or x.isna().any().any():
            raise SystemExit(f"mancano cambi per {m}")
        righe[m] = {v: tk(x[v].to_numpy()) for v in VALUTE}
    return pd.DataFrame(righe).T


if __name__ == "__main__":
    assert abs(tk(np.full(60, 0.01)) - 0.01 ** 0.88 * pesi(1.0, 0.61)) < 1e-15, "controllo dei movimenti uguali"
    s = np.linspace(0.001, 0.05, 30)
    assert tk(np.concatenate([s, -s])) < 0, "controllo della serie simmetrica"
    c = cambi()
    z = c.loc["2009-12-01":]
    print("cambi:", c.index.min().date(), c.index.max().date(), "| buchi dal dic 2009:", int(z.isna().sum().sum()))
    print("salto massimo di un giorno:", round(float(z.pct_change().abs().max().max()), 3), z.pct_change().abs().max().idxmax())
    print("giorni fra due date, massimo:", int(z.index.to_series().diff().dt.days.max()))
    t = segnale()
    t.to_csv(DATI / "tk.csv")
    print("segnali:", len(t), t.index.min(), t.index.max(), "| controlli della formula: passati")
