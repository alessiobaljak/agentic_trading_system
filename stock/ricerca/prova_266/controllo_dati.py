"""Prova 266: controllo delle serie (nessun rendimento di strategia). Scrive controllo_dati.csv."""
from pathlib import Path
import numpy as np, pandas as pd

QUI = Path(__file__).resolve().parent
DATI = QUI.parents[0] / "dati"
from stock.ricerca.prova_266.scarica import FONDI

def leggi(f):
    return pd.read_csv(f, index_col=0, parse_dates=True)

if __name__ == "__main__":
    spy = leggi(DATI / "SPY.csv")
    cal = spy.loc["2010-01-01":"2024-12-31"].index
    righe = []
    for s in FONDI + ["SSO", "SPY"]:
        d = spy.loc[cal] if s == "SPY" else leggi(DATI / "p266" / f"{s}.csv")
        r = d["Adj Close"].pct_change()
        fatt = (d["Adj Close"] / d["Close"]).pct_change()
        notte = d["Open"] / d["Close"].shift(1) - 1
        dentro = d["Close"] / d["Open"] - 1
        righe.append({"fondo": s, "primo": d.index[0].date(), "ultimo": d.index[-1].date(), "giorni": len(d),
                      "mancanti": len(cal.difference(d.index)), "in_piu": len(d.index.difference(cal)),
                      "nan": int(d[["Open", "Close", "Adj Close"]].isna().sum().sum()), "volume_zero": int((d["Volume"] == 0).sum()),
                      "prezzi_non_positivi": int((d[["Open", "Close", "Adj Close"]] <= 0).sum().sum()),
                      "max_ass_rend": float(r.abs().max()), "giorno_max": r.abs().idxmax().date(),
                      "salti_fattore_sopra_3pc": int((fatt.abs() > 0.03).sum()), "fattore_scende": int((fatt < -0.001).sum()),
                      "chiusure_ferme_5g": int((r == 0).rolling(5).sum().eq(5).sum()),
                      "max_ass_notte": float(notte.abs().max()), "max_ass_seduta": float(dentro.abs().max())})
    t = pd.DataFrame(righe)
    t.to_csv(QUI / "controllo_dati.csv", index=False)
    brutti = t[(t.mancanti > 0) | (t.in_piu > 0) | (t.nan > 0) | (t.prezzi_non_positivi > 0) | (t.volume_zero > 0) | (t.max_ass_rend > 0.25)
               | (t.salti_fattore_sopra_3pc > 0) | (t.fattore_scende > 0) | (t.chiusure_ferme_5g > 0)]
    print("serie:", len(t), "giorni di calendario:", len(cal), "segnalate:", len(brutti))
    print(brutti[["fondo", "primo", "mancanti", "in_piu", "nan", "volume_zero", "max_ass_rend", "giorno_max", "salti_fattore_sopra_3pc",
                  "fattore_scende", "chiusure_ferme_5g"]].to_string(index=False, max_rows=15))
