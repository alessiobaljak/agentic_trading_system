"""Prova 43: controllo dei dati PRIMA di calcolare i rendimenti della strategia (buchi rispetto ai giorni dello SPY, salti dei fondi
con divisioni inverse, confronto Yahoo contro Alpaca). Scrive controllo_dati.md."""
from __future__ import annotations
import numpy as np
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_043.scarica import SIMBOLI, COPPIE, scarica, alpaca

QUI = __import__("pathlib").Path(__file__).parent


def spy() -> pd.Series:
    d = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True))
    return d["Adj Close"].astype(float)


def main() -> None:
    S = spy()
    L = ["# Prova 43: controllo dei dati (fatto prima di calcolare i rendimenti della strategia)\n"]
    y = {s: scarica(s) for s in SIMBOLI}
    for nome, (a, b) in COPPIE.items():
        idx = y[a].index.intersection(y[b].index)
        giorni_spy = S.index[(S.index >= idx[0]) & (S.index <= idx[-1])]
        mancano = giorni_spy.difference(idx)
        extra = idx.difference(S.index)
        L.append(f"* {nome}: primo giorno comune {idx[0].date()}, ultimo {idx[-1].date()}, {len(idx)} giorni; giorni dello SPY mancanti nella coppia: {len(mancano)} "
                 f"{[str(x.date()) for x in mancano[:5]]}; giorni della coppia che lo SPY non ha: {len(extra)}; AdjClose non positivi: "
                 f"{int((y[a]['AdjClose'] <= 0).sum() + (y[b]['AdjClose'] <= 0).sum())}")
    L.append("\n## Salti giornalieri più grandi (AdjClose di Yahoo) e divisioni/raggruppamenti (rapporto Close/AdjClose che cambia di colpo non è una divisione: guarda Close grezzo)\n")
    for s in SIMBOLI:
        r = y[s]["AdjClose"].pct_change().dropna()
        gr = y[s]["Close"].pct_change().dropna()
        salti_grezzi = gr[(gr.abs() > 0.5)]
        top = r.reindex(r.abs().sort_values(ascending=False).index[:3])
        L.append(f"* {s}: 3 salti più grandi " + ", ".join(f"{d.date()} {v*100:+.1f}%" for d, v in top.items())
                 + f"; salti del Close grezzo oltre ±50% (divisioni/raggruppamenti): {len(salti_grezzi)} "
                 + ", ".join(f"{d.date()} {v*100:+.0f}% (adj {r.get(d, float('nan'))*100:+.1f}%)" for d, v in salti_grezzi.items()))
    L.append("\n## Yahoo (AdjClose) contro Alpaca (aggiustamento «all»), rendimenti giornalieri 2016-2024\n")
    for s in SIMBOLI:
        a = alpaca(s)["Close"].astype(float)
        ra, ry = a.pct_change(), y[s]["AdjClose"].astype(float).pct_change()
        j = pd.concat([ra, ry], axis=1, keys=["alp", "yah"]).dropna()
        j = j[j.index >= "2016-01-04"]
        dif = (j["alp"] - j["yah"]).abs()
        cum_a, cum_y = (1 + j["alp"]).prod(), (1 + j["yah"]).prod()
        L.append(f"* {s}: {len(j)} giorni in comune (Alpaca {len(a)}, Yahoo dal 2016 {int((y[s].index>='2016-01-01').sum())}); differenza massima {dif.max()*100:.2f} punti; "
                 f"giorni con differenza oltre 1 punto: {int((dif > 0.01).sum())}; rendimento totale 2016-2024 Alpaca {cum_a-1:+.3f}, Yahoo {cum_y-1:+.3f}")
    (QUI / "controllo_dati.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L)[:6000])


if __name__ == "__main__":
    main()
