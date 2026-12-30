"""Prova 225: controlli dei prezzi usati (nessun rendimento di strategia). Uso: python3 -m stock.ricerca.prova_225.controlli"""
import contextlib, io
import numpy as np, pandas as pd

from stock.ricerca.rettifiche import sospetti
from stock.ricerca.prova_225.eventi import D, QUI, calendario, candidati, eventi, serie, spy


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        E = [e for e in candidati(eventi()) if not e["senza"]]
        coppie = sorted({(e["sim"], e["asof"] or "") for e in E}); S = {k: serie(k[0], k[1] or None) for k in coppie}
    s = spy(); sedute = s.index[s.index >= "2016-01-01"]; R = []
    for (sim, asof), x in S.items():
        dentro = sedute[(sedute >= x.index[0]) & (sedute <= x.index[-1])]
        r = x.c.pct_change()
        R.append(dict(sim=sim, asof=asof, prima=x.index[0].date(), ultima=x.index[-1].date(), barre=len(x), buchi=len(dentro.difference(x.index)), fuori_calendario=len(x.index.difference(sedute)),
                      prezzi_non_positivi=int((x[["o", "c", "ro", "rc"]] <= 0).sum().sum()), correzioni_sospette=len(sospetti(x.c, x.rc)),
                      salti=int(((r > 1.5) | (r < -0.8)).sum()), dopo_2024=int((x.index > "2024-12-31").sum())))
    t = pd.DataFrame(R); t.to_csv(QUI / "controlli_prezzi.csv", index=False)
    spy_r = s["Adj Close"].reindex(sedute).pct_change()
    print("serie", len(t), "con buchi oltre 5%", int((t.buchi > 0.05 * t.barre).sum()), "giorni fuori calendario", int(t.fuori_calendario.sum()), "prezzi <=0", int(t.prezzi_non_positivi.sum()),
          "correzioni sospette", int(t.correzioni_sospette.sum()), "salti estremi", int(t.salti.sum()), "giorni dopo il 2024", int(t.dopo_2024.sum()))
    print("sedute SPY", len(sedute), "salti SPY oltre 12%", int((spy_r.abs() > 0.12).sum()))
    print(t[t.correzioni_sospette > 0][["sim", "correzioni_sospette"]].to_dict("records")[:10])


if __name__ == "__main__": main()
