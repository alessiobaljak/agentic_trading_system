"""Tabelle di contorno dalle serie e dalle operazioni salvate."""
import numpy as np, pandas as pd
from forex.ricerca.prova_013.motore import giorno_scambio

Q = "forex/ricerca/prova_013/"
out = []
def p(*a): out.append(" ".join(map(str, a)))

for v in "ABC":
    o = pd.read_csv(Q + f"operazioni_{v}.csv.gz", parse_dates=["giorno", "entrata", "uscita"])
    for gr, g in o.groupby("gruppo"):
        cols = ["lordo", "differenza", "scarto", "interessi", "netto"]
        p(f"== {v} {gr}: n {len(g)}")
        p(" medie % ", (g[cols].mean() * 100).round(5).to_dict())
        t = g[cols].mul(g.quota_nel_gruppo, axis=0)
        p(" totali pesati % del conto", (t.sum() * 100).round(3).to_dict())
        p(" protezione", round(g.protezione.mean(), 4), "saltate", int(g.saltata.sum()), "per_tre", int(g.per_tre.sum()), "lati +1", int((g.lato > 0).sum()))
        notte = g[giorno_scambio(g.entrata) != giorno_scambio(g.uscita)]
        tardi = ((g.uscita.dt.tz_localize("UTC").dt.tz_convert("Europe/London").dt.strftime("%H:%M") != "17:00") & ~g.protezione).sum()
        p(" oltre le 17 NY", len(notte), "uscite a tempo dopo le 17:00 di Londra", int(tardi), "interessi pagati/incassati %", round(g.interessi.clip(upper=0).sum() * 100, 5), round(g.interessi.clip(lower=0).sum() * 100, 5),
          "lira venduta extra %", round(g.interessi_lira_extra.sum() * 100, 5))
        anno = g.groupby(g.giorno.dt.year)
        p(" anno: n, medio prima %, medio dopo %")
        for a, h in anno: p("  ", a, len(h), round(h.lordo.mean() * 100, 5), round(h.netto.mean() * 100, 5))
        val = {}
        for c in sorted(set(g.coppia.str[:3]) | set(g.coppia.str[3:])):
            m = (g.coppia.str[:3] == c) | (g.coppia.str[3:] == c); val[c] = (t.netto[m].sum() * 100, t.netto[m].sum() / t.netto.sum())
        p(" valute: netto % e quota:", {k: (round(a, 2), round(b, 2)) for k, (a, b) in val.items()})
        # esposizione netta per valuta (volte il conto), nei giorni con operazioni
        e = pd.concat([pd.DataFrame(dict(g=g.giorno, v=g.coppia.str[:3], q=g.lato * g.quota_nel_gruppo)),
                       pd.DataFrame(dict(g=g.giorno, v=g.coppia.str[3:], q=-g.lato * g.quota_nel_gruppo))]).groupby(["g", "v"]).q.sum()
        tot = g.groupby("giorno").quota_nel_gruppo.sum()
        p(" leva totale: media", round(tot.mean(), 2), "massima", round(tot.max(), 2), "| esposizione per valuta media/massima:", {k: (round(float(x.abs().mean()), 2), round(float(x.abs().max()), 2)) for k, x in e.groupby(level=1)})
        for d in ("2016-10-07", "2019-01-03", "2024-08-05"):
            h = g[g.giorno == d]; p(" giorno", d, "operazioni", len(h), "netto % conto", round(float((h.netto * h.quota_nel_gruppo).sum()) * 100, 3))
    p("")
for n in ("A", "B", "C", "altre20_A", "tutte48_A"):
    x = pd.read_csv(Q + f"serie_{n}.csv", parse_dates=["giorno"]).set_index("giorno").netto
    p("per anno", n, (((1 + x).groupby(x.index.year).prod() - 1) * 100).round(2).to_dict(), "giorni fermi", int((x == 0).sum()), "totale %", round(float(np.prod(1 + x) - 1) * 100, 2))
for f in ("per_coppia", "per_coppia_differenza_doppia"):
    d = pd.read_csv(Q + f + ".csv")
    p(f, "in guadagno", int((d.somma_netto > 0).sum()), "passano", int((d.passa == "si").sum()), "positive prima delle spese", int((d.medio_prima > 0).sum()), "senza operazioni", int((d.operazioni == 0).sum()), "max t", round(d.t.max(), 2), "max prob", round(d.probabilita.max(), 3))
    s = d.sort_values("rendimento_annuo", ascending=False)
    cols = ["coppia", "gruppo", "operazioni", "medio_prima", "medio_dopo", "rendimento_annuo", "discesa", "t", "probabilita", "anni_in_perdita"]
    p(s.head(5)[cols].to_string(index=False)); p(s.tail(5)[cols].to_string(index=False))
open("forex/ricerca/dati/p013/analisi.txt", "w").write("\n".join(out))
