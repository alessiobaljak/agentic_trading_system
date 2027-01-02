"""Controlli sui depositi e sui prezzi alle 13:00 di Londra, prima di ogni rendimento."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system")
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.prova_076.comune import depositi, segnali, istante, QUI

s = depositi()
attesi = pd.date_range("2015-12-25", "2024-12-27", freq="7D")
manca = [str(g.date()) for g in attesi if g not in s.index or pd.isna(s[g])]
print("1) venerdì attesi", len(attesi), "mancanti", len(manca), manca[:5])
print("   venerdì 2016-2024 con valore", int(s["2016":"2024"].notna().sum()))
otto = {"2021-09-10": 714.8, "2021-09-03": 714.9, "2021-12-03": 720.3, "2022-02-25": 725.2,
        "2022-09-23": 747.1, "2022-09-16": 754.5, "2023-01-13": 536.2, "2024-06-21": 451.8}
for g, v in otto.items():
    print("2)", g, "file", round(float(s[g]), 3), "agenzie", v, "scarto", round(abs(float(s[g]) - v), 3), "ok" if abs(float(s[g]) - v) <= 0.15 else "NO")
for soglia in (2, 1):
    x = segnali(soglia)
    print("3) soglia", soglia, "totale", len(x), x.groupby(x.index.year).size().to_dict())
print("   soglia 2 fino al 16/09/2022:", len(segnali(2, "2022-09-16")))
righe = []
for c in ("EURCHF", "USDCHF", "GBPCHF", "AUDCHF", "CADCHF", "NZDCHF", "CHFJPY"):
    idx = dati.minuti(c).index
    for m in pd.date_range("2016-01-05", "2024-12-31", freq="7D"):
        t = istante(m); k = idx.searchsorted(t)
        righe.append((c, str(m.date()), None if k >= len(idx) else round((idx[k] - t).total_seconds() / 60, 1)))
r = pd.DataFrame(righe, columns=["coppia", "martedi", "minuti_di_attesa"])
r.to_csv(QUI / "controllo_prezzi.csv", index=False)
fuori = r[~(r["minuti_di_attesa"] <= 5)]
print("4) martedì senza prezzo entro 5 minuti, per coppia", fuori.groupby("coppia").size().to_dict(), "su", r["martedi"].nunique())
