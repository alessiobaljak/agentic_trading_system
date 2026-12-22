"""Prova 139: misure accanto al controllo (non cambiano l'esito fissato): letture più larghe delle date, chi manca, ore, raccolta.
Uso dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_139.accanto   (dopo controllo.py)
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from stock.ricerca.prova_139 import controllo as C
from stock.ricerca.prova_134 import scarica as S


def main():
    m, e = C.mensili()
    top = C.le_500(m)
    n = pd.read_pickle(C.DATI / "notizie_500.pkl")
    _, alias, _ = C.copertura(m, e, top, n)
    d = pd.read_csv(C.RIS / "date_100_risultati.csv", parse_dates=["salto_volume", "deposito"])
    spy = pd.DatetimeIndex(pd.to_datetime([r[1] for r in S.barre(["SPY"], "1Day", "raw", "", fine="2023-12-31")]))
    per_simbolo = {s: g["giorno"] for s, g in n.groupby("simbolo")}
    chiave = {}
    for r in top.itertuples():
        for s in alias[r.ent]:
            chiave.setdefault((r.anno, s), r.ent)
    qualunque = []
    for r in d.itertuples():
        ent = chiave[(r.deposito.year, r.simbolo)]
        g = [per_simbolo[s] for s in alias[ent] if s in per_simbolo]
        g = pd.concat(g).to_numpy() if g else np.array([], dtype="datetime64[ns]")
        dist = spy.searchsorted(g) - spy.searchsorted(r.salto_volume)
        qualunque.append(bool((np.abs(dist) <= 1).any()))
    anno = n["giorno"].dt.year
    fonte = np.where(n["url"].str.contains("nasdaq.com", regex=False), "nasdaq.com", "altri")
    ore = n.groupby([anno, fonte])["con_ora"].mean().unstack().round(3)
    conta = n.groupby([anno, fonte]).size().unstack()
    pd.concat({"notizie": conta, "quota_con_ora": ore}, axis=1).to_csv(C.RIS / "notizie_500_per_anno_e_fonte.csv")
    out = {"almeno_una_notizia_qualunque_entro_un_giorno_su_100": int(sum(qualunque)),
           "quota_con_ora_vera_2017_2019": float(n.loc[anno.between(2017, 2019), "con_ora"].mean()),
           "quota_con_ora_vera_2021_2022": float(n.loc[anno.between(2021, 2022), "con_ora"].mean())}
    (C.RIS / "accanto.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))
    print(pd.concat({"notizie": conta, "con_ora": ore}, axis=1).loc[2016:2023].to_string())


if __name__ == "__main__":
    main()
