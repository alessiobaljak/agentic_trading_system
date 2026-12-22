"""Controllo dei dati della prova 142 (AMBIGUITA.md punto 2). Nessun rendimento di variante. Lancio dalla radice:
PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_142.controllo_dati"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_142.scarica import FONDI, SEGNALE_1545

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"


def leggi(nome):
    return pd.read_csv(DATI / nome, index_col=0, parse_dates=True)


def principale():
    op = json.loads((DATI / "operazioni.json").read_text())
    spy = leggi("yahoo_SPY.csv").index
    annui, salti, fraz, riass = [], [], [], []
    for s in FONDI:
        y = leggi(f"yahoo_{s}.csv")
        a, raw = leggi(f"alpaca_{s}_all.csv"), leggi(f"alpaca_{s}_raw.csv")
        attesi = spy[spy >= y.index[0]]
        ry, ra = y["AdjClose"].pct_change(), a["Close"].pct_change()
        com = ry.index.intersection(ra.index)[1:]
        d = ry[com] - ra[com]
        for anno in range(2016, 2025):
            j = com[com.year == anno]
            annui.append({"fondo": s, "anno": anno, "yahoo": float((1 + ry[j]).prod() - 1), "alpaca": float((1 + ra[j]).prod() - 1),
                          "diff_punti": float(((1 + ry[j]).prod() - (1 + ra[j]).prod()) * 100)})
        for g in d[d.abs() > 0.05].index:
            salti.append({"fondo": s, "data": g.date().isoformat(), "yahoo": float(ry[g]), "alpaca": float(ra[g])})
        al = {}
        for tipo in ("forward_splits", "reverse_splits"):
            for o in op.get(tipo, []):
                if o.get("symbol") == s:
                    al[o["ex_date"]] = o["new_rate"] / o["old_rate"]
        ya = {g.date().isoformat(): v for g, v in y["Stock Splits"].items() if v}
        for g in sorted(set(al) | set(ya)):
            t = pd.Timestamp(g)
            fraz.append({"fondo": s, "data": g, "yahoo": ya.get(g), "alpaca": al.get(g), "rend_yahoo": float(ry.get(t, np.nan)),
                         "rend_alpaca": float(ra.get(t, np.nan)),
                         "rend_grezzo_alpaca": float(raw["Close"].pct_change().get(t, np.nan))})
        riass.append({"fondo": s, "dal": y.index[0].date().isoformat(), "giorni": len(y), "mancanti_yahoo": len(attesi.difference(y.index)),
                      "nulli_yahoo": int(y[["Open", "Close", "AdjClose"]].isna().sum().sum()),
                      "mancanti_alpaca_2016": len(spy[spy >= "2016-01-01"].difference(a.index)),
                      "scarto_giorno_max": float(d.abs().max()), "giorni_oltre_05": int((d.abs() > 0.005).sum()),
                      "rend_yahoo_max": float(ry.max()), "rend_yahoo_min": float(ry.min()),
                      "apertura_max": float((y["Open"] / y["Close"].shift(1) - 1).abs().max())})
    m = leggi("alpaca_1545.csv")
    for s in SEGNALE_1545:
        x = m[m["simbolo"] == s]["prezzo"]
        ch = leggi(f"yahoo_{s}.csv")["Close"]
        fatt = (x / ch.reindex(x.index)).dropna()
        cal = spy[spy >= "2016-01-01"]
        print(s, "15:45: giorni mancanti", len(cal.difference(x.index)), "rapporto con Close Yahoo mediana %.4f min %.3f max %.3f" % (
            fatt.median(), fatt.min(), fatt.max()))
    for nome, t in (("controllo_dati_anni", annui), ("controllo_dati_salti", salti), ("controllo_dati_frazionamenti", fraz),
                    ("controllo_dati", riass)):
        pd.DataFrame(t).to_csv(RIS / f"{nome}.csv", index=False, float_format="%.6f")
    r = pd.DataFrame(riass)
    print(r[["fondo", "dal", "mancanti_yahoo", "nulli_yahoo", "mancanti_alpaca_2016", "scarto_giorno_max", "giorni_oltre_05"]].to_string(index=False))


def segnali_e_aperture():
    """Solo controllo: quanti giorni il segnale calcolato su Alpaca è diverso da quello su Yahoo (dal 2017, a storia pronta) e quanto
    differiscono le aperture (prezzo d'ordine), in rapporto alla chiusura dello stesso giorno. Nessun rendimento di variante."""
    from stock.ricerca.prova_142 import prova as P
    C, O, _ = P.carica()
    A = {s: leggi(f"alpaca_{s}_all.csv") for s in FONDI}
    Ca = pd.DataFrame({s: A[s]["Close"] for s in FONDI}).reindex(C.index[C.index >= "2016-01-01"])
    righe = []
    for regole in ("base", "senza_uvxy", "senza_leva"):
        y = pd.Series(P.segnali(P.indicatori(C), regole), index=C.index)
        a = pd.Series(P.segnali(P.indicatori(Ca), regole), index=Ca.index)
        g = Ca.index[Ca.index >= "2017-01-01"]
        diversi = int((y[g] != a[g]).sum())
        print("segnale", regole, "giorni", len(g), "diversi fra Alpaca e Yahoo", diversi)
        righe.append({"regole": regole, "giorni": len(g), "diversi": diversi})
    pd.DataFrame(righe).to_csv(RIS / "controllo_dati_segnali.csv", index=False)
    ap = []
    for s in FONDI:
        r = (O[s] / C[s]).loc["2016":]
        ra = (A[s]["Open"] / A[s]["Close"]).reindex(r.index)
        d = (r / ra - 1).abs()
        ap.append({"fondo": s, "mediana": float(d.median()), "giorni_oltre_1": int((d > 0.01).sum()), "giorni_oltre_3": int((d > 0.03).sum()),
                   "massimo": float(d.max()), "giorno_massimo": d.idxmax().date().isoformat()})
    t = pd.DataFrame(ap)
    t.to_csv(RIS / "controllo_dati_aperture.csv", index=False, float_format="%.6f")
    print(t.to_string(index=False))


if __name__ == "__main__":
    principale()
    segnali_e_aperture()
