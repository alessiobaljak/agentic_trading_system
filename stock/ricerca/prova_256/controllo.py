"""Prova 256: controllo dei dati e numero di segnali, PRIMA di ogni rendimento della regola.
Lancio: python3 -m stock.ricerca.prova_256.controllo   Scrive controllo_dati.json e segnali_per_anno.csv."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati" / "p256"
FONDI = ["SPY", "QQQ", "IWM", "DIA", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]  # l'ordine delle regole (parita')
TOLL = 1e-4  # tolleranza relativa su massimo e minimo (arrotondamenti di Yahoo)


def leggi(s: str) -> pd.DataFrame:
    d = pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(d)
    return d


def main() -> None:
    px = {s: leggi(s) for s in FONDI}
    cal = px["SPY"].index
    fuori, segnali = {}, []
    for s, d in px.items():
        o, h, l, c, a = (d[k].to_numpy(float) for k in ("Open", "High", "Low", "Close", "AdjClose"))
        atteso = cal[cal >= d.index[0]]
        alto = (np.maximum(o, c) - h) / c
        basso = (l - np.minimum(o, c)) / c
        r = pd.Series(a, index=d.index).pct_change()
        rapporto = pd.Series(a / c, index=d.index).pct_change()
        err_i = d.index[(alto > TOLL) | (basso > TOLL) | (l > h)]
        fuori[s] = {
            "giorni": len(d), "primo": str(d.index[0].date()), "ultimo": str(d.index[-1].date()),
            "doppi": int(d.index.duplicated().sum()), "mancanti": [str(x.date()) for x in atteso.difference(d.index)],
            "in_piu": [str(x.date()) for x in d.index.difference(cal)],
            "vuoti": int(d[["Open", "High", "Low", "Close", "AdjClose"]].isna().any(axis=1).sum()),
            "non_positivi": int((d[["Open", "High", "Low", "Close", "AdjClose"]] <= 0).any(axis=1).sum()),
            "massimo_minimo_incoerenti": [str(x.date()) for x in err_i],
            "incoerenza_massima": float(max(alto.max(), basso.max(), 0.0)),
            "massimo_uguale_minimo": int((h == l).sum()), "volume_zero": int((d["Volume"] == 0).sum()),
            "salti_oltre_15pc": {str(k.date()): round(float(v), 4) for k, v in r[r.abs() > 0.15].items()},
            "correzioni_oltre_3pc": {str(k.date()): round(float(v), 4) for k, v in rapporto[rapporto.abs() > 0.03].items()},
        }
        with np.errstate(invalid="ignore", divide="ignore"):
            x = np.where(h > l, (c - l) / (h - l), np.nan)
            sig = pd.Series(x < 0.10, index=d.index)
        for anno, v in sig[sig.index >= "2000-01-01"].groupby(sig[sig.index >= "2000-01-01"].index.year):
            segnali.append({"fondo": s, "anno": int(anno), "segnali": int(v.sum()), "giorni": len(v)})
    # SPY a rendimento totale: il file comune contro lo scarico di oggi
    t = pd.read_csv(QUI.parent / "dati" / "SPY.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(t)
    r1 = t["Adj Close"].pct_change().reindex(cal)
    r2 = px["SPY"]["AdjClose"].pct_change()
    scarto = (r1 - r2)["2000-01-01":]
    fuori["_spy_file_comune"] = {"giorni_mancanti": int(t["Adj Close"].reindex(cal).isna().sum()), "scarto_massimo_rendimento": float(scarto.abs().max()),
                                 "giorni_scarto_oltre_10pb": int((scarto.abs() > 0.001).sum()), "doppi": int(t.index.duplicated().sum())}
    (QUI / "controllo_dati.json").write_text(json.dumps(fuori, indent=1), encoding="utf-8")
    tab = pd.DataFrame(segnali)
    tab.to_csv(QUI / "segnali_per_anno.csv", index=False)
    for s in FONDI:
        f = fuori[s]
        print(s, f["giorni"], "dop", f["doppi"], "manc", len(f["mancanti"]), "piu", len(f["in_piu"]), "vuoti", f["vuoti"] + f["non_positivi"],
              "incoer", len(f["massimo_minimo_incoerenti"]), f"{f['incoerenza_massima']:.4f}", "h=l", f["massimo_uguale_minimo"], "v0", f["volume_zero"],
              "salti", len(f["salti_oltre_15pc"]), "corr", list(f["correzioni_oltre_3pc"])[:3])
    print("SPY comune", fuori["_spy_file_comune"])
    p = tab[tab.anno >= 2016].pivot(index="fondo", columns="anno", values="segnali")
    print("segnali 2016-2024 totale per anno", p.sum().to_dict())
    print("per fondo min/max annuo", int(p.min().min()), int(p.max().max()))


if __name__ == "__main__":
    main()
