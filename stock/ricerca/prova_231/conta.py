"""Conta i giorni di vendita/acquisto obbligato del modello (nessun rendimento di strategia). Solo fino al 31/12/2024."""
import numpy as np, pandas as pd
from pathlib import Path
d = pd.read_csv(Path(__file__).parents[1] / "dati" / "SPY.csv", index_col=0, parse_dates=True).loc[:"2024-12-31"]
r = np.log(d["Close"].astype(float)).diff().dropna()
s = np.sqrt(252 * np.maximum((r**2).ewm(alpha=0.06, adjust=False).mean(), (r**2).ewm(alpha=0.03, adjust=False).mean()))
w = (0.10 / s).clip(upper=1.5)
flusso = (w.shift(2) - w.shift(3)).loc["2016":"2024"]
for nome, m in (("vendite", flusso <= -0.05), ("vendite10", flusso <= -0.10), ("acquisti", flusso >= 0.05)):
    print(nome, int(m.sum()), m.groupby(m.index.year).sum().astype(int).tolist())
