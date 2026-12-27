"""Rifà a mano 5 operazioni V0 a caso della 201 e 5 ordini e 5 eseguiti V0 della 200 (solo il lato dell'ordine), richiedendo di nuovo barre e aste ad Alpaca, senza la tavola delle prove."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.scarica_opzioni import chiedi

QUI = Path(__file__).parent; D = QUI.parent / "dati" / "p200"


def barre(s, da, a, adj="raw"):
    j = chiedi("v2/stocks/bars", dict(symbols=s, timeframe="1Day", start=da, end=a, limit=10000, adjustment=adj, feed="sip"))
    return pd.DataFrame([(b["t"][:10], b["c"], b["v"]) for b in (j["bars"] or {}).get(s, [])], columns=["g", "c", "v"]).set_index("g")


def asta(s, g):
    j = chiedi("v2/stocks/auctions", dict(symbols=s, start=g, end=g + "T23:59:00Z", limit=100, feed="sip"))
    y = [z for r in (j.get("auctions") or {}).get(s, []) for z in (r.get("c") or []) if z["c"] == "6" and z["t"][:10] == g]
    return (max(y, key=lambda z: z.get("s", 0))["p"], max(z.get("s", 0) for z in y)) if y else (None, 0)


def main():
    cal = list(barre("SPY", "2016-01-01", "2024-12-31").index); i = {g: k for k, g in enumerate(cal)}
    h = json.load(open(QUI / "risultati" / "scarto.json"))["usato"]; L = pd.read_csv(QUI / "legami.csv", keep_default_na=False).set_index("sim").ordinaria
    ced = pd.concat([pd.read_parquet(D / f"cedole_{f}.parquet").assign(f=f) for f in ("alpaca", "yahoo")])
    t = pd.read_csv(QUI / "risultati" / "operazioni_V0.csv")
    print("201: segnale il giorno prima dell'entrata; netto rifatto contro quello del conto")
    for r in t.sample(5, random_state=7).itertuples():
        s, e, x = r.simbolo, i[r.entrata], i[r.uscita]; g = cal[e - 1]
        b = barre(s, cal[e - 75], r.uscita); pff = barre("PFF", cal[e - 8], g, "all").c; spy = barre("SPY", cal[e - 8], g, "all").c; o = barre(L[s], cal[e - 8], g, "all").c
        rel = b.c[g] / b.c[cal[e - 2]] - 1 - (pff[g] / pff[cal[e - 2]] - 1)
        o1 = o[g] / o[cal[e - 2]] - spy[g] / spy[cal[e - 2]]; o5 = o[g] / o[cal[e - 6]] - spy[g] / spy[cal[e - 6]]
        med = np.median([b.c.get(d, 0) * b.v.get(d, 0) for d in cal[e - 61:e - 1]])
        pe = asta(s, r.entrata)[0] or b.c[r.entrata]; pu = asta(s, r.uscita)[0] or b.c[r.uscita]
        c = ced[(ced.sim == s) & (pd.to_datetime(ced.g) > r.entrata) & (pd.to_datetime(ced.g) <= r.uscita)].sort_values("f").drop_duplicates("g").importo.sum()
        netto = (pu * (1 - h) * r.quote + c * r.quote) / (pe * (1 + h) * r.quote) - 1
        print(f"{s} {g} prima {b.c[cal[e-2]]:.2f} caduta {rel:+.4f} ord {o1:+.4f}/{o5:+.4f} mediana {med:,.0f} contr {b.c[g]*b.v[g]:,.0f} | entra {r.entrata} {pe} esce {r.uscita} ({x-e} sedute) {pu} cedole {c:.3f} | netto {netto:+.5f} conto {r.netto:+.5f}")
    from stock.ricerca.prova_200 import base as K, prova as P
    T = K.Tavola(); U = [m[-1] for m in P.sedute_del_mese(T)]; md = [m for m in P.ordini(T, U, 0.02)[0] if np.isfinite(T.AP[m[0], m[1]])]
    rng = np.random.default_rng(7)
    print("200: ordine e risposta dell'asta (nessun rendimento)")
    es = [m for m in md if m[4]]; prese = [md[k] for k in rng.choice(len(md), 5, replace=False)] + [es[k] for k in rng.choice(len(es), 5, replace=False)]
    for tt, j, lim, q, ok in prese:
        s, g = T.sim[j], str(T.cal[tt].date()); n = i[g]
        b = barre(s, cal[n - 75], g); prima = b.c[cal[n - 1]]; div = T.DIV[tt, j]; l2 = np.floor((prima - div) * 0.98 * 100 + 1e-7) / 100; p, qa = asta(s, g); q2 = int(500 // l2)
        med = np.median([b.c.get(d, 0) * b.v.get(d, 0) for d in cal[n - 60:n]])
        ok2 = bool(p is not None and p <= l2 - 0.01 + 1e-9 and qa >= 10 * q2)
        print(f"{s} {g} prima {prima:.3f} cedola {div:.3f} limite {l2:.2f}/{lim:.2f} quote {q2}/{q} asta {p} x {qa:.0f} mediana {med:,.0f} eseguito {ok2}/{ok}")


if __name__ == "__main__":
    main()
