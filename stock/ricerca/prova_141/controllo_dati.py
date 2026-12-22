"""Prova 141: controllo dei dati (AMBIGUITA.md, parte A), prima di ogni rendimento delle varianti. Scrive risultati/controllo_dati*.csv.
Lancio dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_141.controllo_dati"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_141.scarica import BORSA, COMUNI, DATI

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"


def leggi(n):
    return pd.read_csv(DATI / n, index_col=0, parse_dates=True)


def annui(c):
    """Rendimento per anno: da ultima chiusura dell'anno prima (o prima chiusura) all'ultima dell'anno."""
    fine = c.groupby(c.index.year).last()
    base = fine.shift(1)
    base.iloc[0] = c.iloc[0]
    return fine / base - 1


def principale():
    op = json.loads((DATI / "operazioni.json").read_text())
    righe, giorni = [], []
    for s in BORSA:
        a, ar, y = leggi(f"alpaca_{s}_all.csv"), leggi(f"alpaca_{s}_raw.csv"), leggi(f"yahoo_{s}.csv")
        y = y[y.index >= a.index[0]]
        com = a.index.intersection(y.index)
        ra, ry = annui(a["Close"][com]), annui(y["AdjClose"][com])
        div = pd.DataFrame([d for d in op.get("cash_dividends", []) if d["symbol"] == s])
        spl = [d for k in ("forward_splits", "reverse_splits") for d in op.get(k, []) if d["symbol"] == s]
        # Yahoo: Close e dividendi già riportati ai frazionamenti di oggi; il rapporto dividendi/prezzo non cambia
        ya = y["Dividends"].groupby(y.index.year).sum() / y["Close"].groupby(y.index.year).mean()
        if len(div):
            div["data"] = pd.to_datetime(div["ex_date"])
            al = (div.groupby(div["data"].dt.year)["rate"].sum() / ar["Close"].groupby(ar.index.year).mean()).fillna(0.0)
            # con un frazionamento dentro l'anno il rapporto va fatto dividendo per dividendo, sul prezzo grezzo del giorno
            q = [(r["data"].year, r["rate"] / ar["Close"].asof(r["data"] - pd.Timedelta(days=1))) for _, r in div.iterrows()]
            alq = pd.DataFrame(q, columns=["a", "q"]).groupby("a")["q"].sum()
            yq = y["Dividends"] / y["Close"].shift(1)
            yaq = yq.groupby(yq.index.year).sum()
        else:
            alq = pd.Series(dtype=float)
            yq = y["Dividends"] / y["Close"].shift(1)
            yaq = yq.groupby(yq.index.year).sum()
        for anno in ra.index:
            righe.append({"simbolo": s, "anno": anno, "rend_alpaca": ra[anno], "rend_yahoo": ry[anno], "diff_punti": 100 * (ra[anno] - ry[anno]),
                          "div_alpaca": float(alq.get(anno, 0.0)), "div_yahoo": float(yaq.get(anno, 0.0)),
                          "diff_div_punti": 100 * float(alq.get(anno, 0.0) - yaq.get(anno, 0.0))})
        rd = a["Close"][com].pct_change() - y["AdjClose"][com].pct_change()
        ro = a["Open"][com] / a["Close"][com] / (y["Open"][com] / y["Close"][com]) - 1
        giorni.append({"simbolo": s, "giorni_alpaca": len(a), "giorni_yahoo": len(y), "solo_alpaca": len(a.index.difference(y.index)),
                       "solo_yahoo": len(y.index.difference(a.index)), "giorni_scarto_oltre_0_5pct": int((rd.abs() > 0.005).sum()),
                       "max_scarto_giorno": float(rd.abs().max()), "giorni_apertura_scarto_oltre_0_5pct": int((ro.abs() > 0.005).sum()),
                       "max_scarto_apertura": float(ro.abs().max()), "giorni_senza_volume": int((a["Volume"] <= 0).sum()),
                       "frazionamenti_alpaca": "; ".join(f"{d.get('ex_date')} {d.get('new_rate')}:{d.get('old_rate')}" for d in spl),
                       "frazionamenti_yahoo": "; ".join(f"{i.date()} {v:g}" for i, v in y["Stock Splits"][y["Stock Splits"] != 0].items())})
    # fondi comuni: Yahoo contro la ricostruzione da quota + distribuzioni
    comuni = []
    for s in COMUNI:
        y = leggi(f"yahoo_{s}.csv")
        g = y["Stock Splits"] if "Stock Splits" in y else pd.Series(0.0, index=y.index)
        cg = y["Capital Gains"] if "Capital Gains" in y else pd.Series(0.0, index=y.index)
        ric = ((y["Close"] + y["Dividends"] + 0 * cg) / y["Close"].shift(1) - 1).fillna(0.0)
        rr = (1 + ric).groupby(y.index.year).prod() - 1
        ra = annui(y["AdjClose"])
        for anno in ra.index:
            comuni.append({"simbolo": s, "anno": anno, "rend_adjclose": ra[anno], "rend_quota_piu_distribuzioni": rr[anno],
                           "diff_punti": 100 * (ra[anno] - rr[anno]), "distribuzioni": float((y["Dividends"] / y["Close"].shift(1))[y.index.year == anno].sum()),
                           "plusvalenze_a_parte": float(cg[y.index.year == anno].sum()), "frazionamenti": float(g[y.index.year == anno].sum()),
                           "giorni": int((y.index.year == anno).sum()), "giorni_fermi": int((y["Close"].diff()[y.index.year == anno] == 0).sum()),
                           "max_giorno": float(y["AdjClose"].pct_change()[y.index.year == anno].abs().max())})
    RIS.mkdir(exist_ok=True)
    t, g, c = pd.DataFrame(righe), pd.DataFrame(giorni), pd.DataFrame(comuni)
    t.to_csv(RIS / "controllo_dati.csv", index=False); g.to_csv(RIS / "controllo_dati_giorni.csv", index=False)
    c.to_csv(RIS / "controllo_dati_fondi_comuni.csv", index=False)
    return t, g, c


def giorni_per_anno():
    """Giorni in cui le due fonti non si accordano, per anno (solo prezzi, nessun rendimento di varianti)."""
    out = []
    for s in BORSA:
        a, y = leggi(f"alpaca_{s}_all.csv"), leggi(f"yahoo_{s}.csv")
        com = a.index.intersection(y.index)
        rd = a["Close"][com].pct_change() - y["AdjClose"][com].pct_change()
        ro = a["Open"][com] / a["Close"][com] / (y["Open"][com] / y["Close"][com]) - 1
        for anno, g in rd.groupby(rd.index.year):
            i = g.abs().idxmax()
            out.append({"simbolo": s, "anno": anno, "giorni_chiusura_oltre_0_5pct": int((g.abs() > 0.005).sum()), "max_chiusura": float(g.abs().max()),
                        "giorno_max": str(i.date()) if pd.notna(i) else "", "max_apertura": float(ro[g.index].abs().max()),
                        "giorni_volume_zero": int((a["Volume"][g.index] <= 0).sum())})
    d = pd.DataFrame(out)
    d.to_csv(RIS / "controllo_dati_giorni_per_anno.csv", index=False)
    return d


def registra_fermata():
    """Una riga per ogni variante e controllo dichiarato: non eseguiti. Sola aggiunta."""
    import csv, hashlib
    from datetime import datetime, timezone
    voci = {"V1": "SSO 50 + DBMF 50", "V2": "SSO 50 + DBMF 25 + GLD 25", "V3": "SSO 67 + DBMF 33", "V4": "UPRO 33 + DBMF 67",
            "V5": "SSO 50 + DBMF 25 + BTAL 25", "V6": "SPY 100 + DBMF 50 a debito 6,75%", "C_contanti": "V1 con DBMF in contanti",
            "C_AQMIX": "V1 con AQMIX dal 2010", "C_PQTIX": "V1 con PQTIX dal 2014"}
    f = QUI / "varianti.csv"
    if f.exists():
        return
    with f.open("a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "operazioni",
                    "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "anni_non_positivi",
                    "prob_batte_spy", "criterio_proprietario", "esame", "esito", "note"])
        for v, p in voci.items():
            par = json.dumps({"v": v, "pesi": p}, sort_keys=True)
            w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), 141, v, par, hashlib.sha1(par.encode()).hexdigest()[:10],
                        "giorni di borsa; ribilancio a fine mese, ordine all'apertura dopo", "non committato (regole committate dalla sessione principale)",
                        "", "", "", "", "", "", "", "", "", "", "", "", "",
                        "non eseguita: prova ferma al controllo dei dati", "nessun rendimento calcolato"])


if __name__ == "__main__":
    t, g, c = principale()
    m = t.groupby("simbolo")[["diff_punti", "diff_div_punti"]].agg(lambda x: x.abs().max())
    print(m.round(3).to_string())
    print(t[(t.diff_punti.abs() >= 0.5) | (t.diff_div_punti.abs() >= 0.5)].round(4).to_string(index=False))
    print(g.to_string(index=False))
    print(c[["simbolo", "anno", "rend_adjclose", "diff_punti", "distribuzioni", "max_giorno", "giorni_fermi"]].round(4).to_string(index=False))
    giorni_per_anno()
    registra_fermata()
