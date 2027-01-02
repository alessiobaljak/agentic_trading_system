"""Prova 376: le tabelle del rapporto, prese da varianti.csv.   python3 -m stock.ricerca.prova_376.tabelle fissate|anni|quasi|altre"""
from stock.ricerca.prova_376 import comune as K
import sys

import numpy as np
import pandas as pd

p = lambda v, k=1: f"{100 * v:.{k}f}%".replace(".", ",")
n = lambda v, k=2: f"{v:.{k}f}".replace(".", ",")


def leggi():
    d = pd.read_csv(K.VARIANTI); d = d[d.versione != "nessuna"].copy(); d["lettura"] = d.lettura.fillna(""); return d


def nome(r):
    return f"{r.prova}{' ' + r.lettura if r.lettura else ''}"


def main(cosa):
    d = leggi(); v = d[~d.lettura.str.contains("prezzo esatto")]; f = v[v.fissata == "si"].sort_values(["prova", "lettura"])
    if cosa == "fissate":
        for r in f.itertuples():
            print(f"| {nome(r)} | `{r.versione.replace('|', ' ')}` | {r.fondo} | {p(r.annuo_conto)} ({p(r.spy_annuo)}) | {p(r.discesa)} ({p(r.spy_discesa)}) | {n(r.sharpe_oltre)} ({n(r.spy_sharpe)}) | {p(r.spese_annue, 2)} | {n(r.t_robusto)} / {n(r.t_con_tetto)} | {n(r.prob_sconto)} | "
                  f"{n(r.prob_battere_spy)} / {n(r.prob_differenza)} | {r.anni_perdita_dal_2021 if isinstance(r.anni_perdita_dal_2021, str) else (int(r.anni_perdita_dal_2021) if r.anni_perdita_dal_2021 == r.anni_perdita_dal_2021 else 'nessuno')} | {r.mesi_buoni:.0f} ({r.mesi_buoni_spy:.0f}) | {r.cond1} / {r.cond2} / {r.cond3} |")
    if cosa == "anni":
        for r in f.itertuples(): print(f"| {nome(r)} | " + " | ".join(p(getattr(r, f"a{a}")) if getattr(r, f"a{a}") == getattr(r, f"a{a}") else "-" for a in range(2016, 2025)) + " |")
        s = K.spy_totale(); s = s[s.index >= "2016-01-01"]; print("| SPY, tutte le sedute | " + " | ".join(p(float((1 + g).prod() - 1)) for _, g in s.groupby(s.index.year)) + " |")
    if cosa == "livelli":
        for r in f.itertuples(): print(f"| {nome(r)} | {r.operazioni} | {p(r.zero_annuo)} | {p(r.annuo_conto)} | {p(r._asdict()['_35'] if False else d.loc[r.Index, '001_annuo'])} | {p(d.loc[r.Index, '002_annuo'])} | {p(r.origine_annuo)} | {p(r.origine_spese_annue, 2)} |")
    if cosa == "quasi":
        v = v.copy(); v["n_anni"] = v.anni_perdita_dal_2021.fillna("").astype(str).str.split().str.len(); q = v[(v.t_robusto >= 2.0) & (v.prob_sconto >= 0.8)].sort_values("t_robusto", ascending=False)
        for r in q.head(18).itertuples(): print(f"| {nome(r)} {r.versione[:40].replace('|', ' ')} | {p(r.annuo_conto)} | {p(r.discesa)} | {n(r.t_robusto)} / {n(r.t_con_tetto)} | {n(r.prob_sconto)} | {r.anni_perdita_dal_2021} | {r.anni_perdita_prima} | {r.mesi_buoni:.0f} | {r.cond1} {r.cond2} {r.cond3} |")
    if cosa == "89":
        for r in v[v.prova == 89].itertuples(): print(f"| {r.versione} {r.fondo} | {p(r.annuo_conto)} | {p(r.discesa)} | {n(r.sharpe_oltre)} | {n(r.t_robusto)} / {n(r.t_con_tetto)} | {n(r.prob_sconto)} | {n(r.prob_battere_spy)} / {n(r.prob_differenza)} | {r.anni_perdita_dal_2021} | {r.mesi_buoni:.0f} | {p(d.loc[r.Index, '001_annuo'])} {d.loc[r.Index, '001_cond2']} | {p(r.origine_annuo)} {r.origine_cond2} |")


if __name__ == "__main__":
    main(sys.argv[1])
