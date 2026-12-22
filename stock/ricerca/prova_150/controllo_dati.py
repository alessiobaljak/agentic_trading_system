"""Prova 150: controllo dei dati (AMBIGUITA.md, parte A), prima di ogni rendimento delle varianti. Scrive risultati/controllo_dati*.
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_150.controllo_dati"""
import json
from pathlib import Path

import pandas as pd

from stock.ricerca.prova_150.scarica import DATI, SIMBOLI

RIS = Path(__file__).resolve().parent / "risultati"


def leggi(n):
    return pd.read_csv(DATI / n, index_col=0, parse_dates=True)


def principale():
    RIS.mkdir(exist_ok=True)
    op = json.loads((DATI / "operazioni.json").read_text())
    anni, giorni, div_out, scarti = [], [], [], []
    for s in SIMBOLI:
        a, ar, y = leggi(f"alpaca_{s}_all.csv"), leggi(f"alpaca_{s}_raw.csv"), leggi(f"yahoo_{s}.csv")
        com = a.index.intersection(y.index)
        ca, cy = a["Close"][com], y["AdjClose"][com]
        fa, fy = ca.groupby(com.year).last(), cy.groupby(com.year).last()
        ra, ry = fa / fa.shift(1), fy / fy.shift(1)
        ra.iloc[0], ry.iloc[0] = fa.iloc[0] / ca.iloc[0], fy.iloc[0] / cy.iloc[0]
        d = pd.DataFrame([v for v in op.get("cash_dividends", []) if v["symbol"] == s])
        d["ex"] = pd.to_datetime(d["ex_date"])
        d["q"] = [r / ar["Close"].asof(e - pd.Timedelta(days=1)) if e > ar.index[0] else r / ar["Close"].iloc[0] for r, e in zip(d["rate"], d["ex"])]
        yq = (y["Dividends"] / y["Close"].shift(1))[y.index >= a.index[0]]
        ydate = yq[yq > 0]
        for anno in ra.index:
            qa, qy = float(d.loc[d.ex.dt.year == anno, "q"].sum()), float(yq[yq.index.year == anno].sum())
            anni.append({"simbolo": s, "anno": anno, "rend_alpaca": ra[anno] - 1, "rend_yahoo": ry[anno] - 1,
                         "diff_punti": 100 * (ra[anno] - ry[anno]), "div_alpaca": qa, "div_yahoo": qy, "diff_div_punti": 100 * (qa - qy),
                         "n_div_alpaca": int((d.ex.dt.year == anno).sum()), "n_div_yahoo": int((ydate.index.year == anno).sum())})
        for e in sorted(set(d.ex) | set(ydate.index)):
            qa, qy = float(d.loc[d.ex == e, "q"].sum()), float(ydate.get(e, 0.0))
            if abs(qa - qy) > 0.0002:
                div_out.append({"simbolo": s, "data": str(e.date()), "quota_alpaca": round(qa, 5), "quota_yahoo": round(qy, 5)})
        rc = ca.pct_change() - cy.pct_change()
        ro = a["Open"][com] / a["Close"][com] / (y["Open"][com] / y["Close"][com]) - 1
        # apertura rettificata su chiusura rettificata del giorno prima: e' il prezzo a cui la prova esegue
        ya = y["Open"] * y["AdjClose"] / y["Close"]
        notte = a["Open"][com] / ca.shift(1) - ya[com] / cy.shift(1)
        for g in com:
            if abs(rc.get(g, 0)) > 0.005 or abs(notte.get(g, 0)) > 0.005:
                scarti.append({"simbolo": s, "data": str(g.date()), "scarto_chiusura": rc[g], "scarto_notte": notte[g]})
        ycal = y.index[y.index >= a.index[0]]
        spl = [v for k in ("forward_splits", "reverse_splits") for v in op.get(k, []) if v["symbol"] == s]
        giorni.append({"simbolo": s, "giorni_alpaca": len(a), "giorni_yahoo": len(ycal), "solo_alpaca": len(a.index.difference(ycal)),
                       "solo_yahoo": len(ycal.difference(a.index)), "chiusure_oltre_0_5pct": int((rc.abs() > 0.005).sum()),
                       "max_chiusura": float(rc.abs().max()), "aperture_oltre_0_5pct": int((ro.abs() > 0.005).sum()),
                       "max_apertura": float(ro.abs().max()), "apertura_media_alpaca_meno_yahoo": float(ro.mean()),
                       "volume_zero": int((a["Volume"] <= 0).sum() + (y["Volume"] <= 0).sum()),
                       "vuoti_yahoo": int(y[["Open", "Close", "AdjClose"]].isna().any(axis=1).sum()),
                       "frazionamenti_alpaca": "; ".join(f"{v.get('ex_date')} {v.get('new_rate')}:{v.get('old_rate')}" for v in spl),
                       "frazionamenti_yahoo": "; ".join(f"{i.date()} {v:g}" for i, v in y["Stock Splits"][y["Stock Splits"] != 0].items())})
    out = [pd.DataFrame(x) for x in (anni, giorni, div_out, scarti)]
    for t, n in zip(out, ("controllo_dati", "controllo_dati_giorni", "controllo_dati_dividendi", "controllo_dati_scarti")):
        t.to_csv(RIS / f"{n}.csv", index=False)
    return out


if __name__ == "__main__":
    t, g, dv, sc = principale()
    print(t.groupby("simbolo")[["diff_punti", "diff_div_punti"]].agg(lambda x: x.abs().max()).round(3).to_string())
    f = t[(t.diff_punti.abs() >= 0.5) | (t.diff_div_punti.abs() >= 0.5)]
    print("fuori soglia:", f[["simbolo", "anno", "diff_punti", "diff_div_punti", "n_div_alpaca", "n_div_yahoo"]].round(3).values.tolist())
    print("anni Yahoo senza 4 dividendi:", t[t.n_div_yahoo != 4][["simbolo", "anno", "n_div_yahoo"]].values.tolist())
    print(g.T.to_string())
    print("dividendi diversi:", len(dv), dv.head(8).values.tolist())
