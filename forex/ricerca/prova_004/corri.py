"""Versioni e controlli della prova 004. python3 -m forex.ricerca.prova_004.corri; registro in varianti.csv (solo aggiunta)."""
from __future__ import annotations
import csv, datetime as dt, subprocess, traceback
import numpy as np
import pandas as pd
from forex.ricerca import spese, vault
from forex.ricerca.esame import esame, sharpe
from forex.ricerca.prova_004.motore import QUI, Mercato, simula

VOCI = ["prezzo", "int_incassati", "int_pagati", "differenza", "scarto"]
CONTROLLI = {"A": {}, "B": {}, "C": {}, "A_differenza_doppia": dict(k_diff=2.0), "A_margini_doppi": dict(margini=2.0)}


def registra(nome, stato, extra):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    campi = ["ora_utc", "commit", "variante", "tipo", "stato", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "anni_in_perdita", "nota"]
    with f.open("a", newline="") as h:
        w = csv.DictWriter(h, campi, restval="")
        if nuovo: w.writeheader()
        w.writerow(dict(ora_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), commit=commit, variante=nome, tipo="versione" if len(nome) == 1 else "controllo", stato=stato, **extra))


def main():
    M = Mercato(); R = {}
    base_m, base_b = dict(spese.MARGINE), spese.MARGINE_BASE
    for nome, opt in CONTROLLI.items():
        opt = dict(opt); m = opt.pop("margini", 1.0)
        try:
            spese.MARGINE.update({k: v * m for k, v in base_m.items()}); spese.MARGINE_BASE = base_b * m
            R[nome] = simula(M, nome.split("_")[0], **opt); vault.controlla_serie(R[nome]["serie"])
        except Exception as e:
            registra(nome, "errore", dict(nota=repr(e)[:200])); traceback.print_exc(); raise
        finally:
            spese.MARGINE.update(base_m); spese.MARGINE_BASE = base_b
    sh = [sharpe(R[v]["serie"].netto) for v in "ABC"]
    for nome, r in R.items():
        e = esame(r["serie"].netto, sh); r["esame"] = e
        registra(nome, "calcolata", dict(sharpe=round(e["sharpe"], 4), t_robusto=round(e["t_robusto"], 4), probabilita=round(e["probabilita"], 4), rendimento_annuo=round(e["rendimento_annuo"], 5),
                 discesa_max=round(e["discesa_max"], 5), anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])), nota=e["scritta"]))
    for v in "ABC":
        r = R[v]; r["serie"].netto.rename("netto").to_csv(QUI / f"serie_{v}.csv", float_format="%.10f")
        r["episodi"].to_csv(QUI / f"operazioni_{v}.csv", index=False, float_format="%.8f")
    for nome, r in R.items():
        e, s = r["esame"], r["serie"]
        print(nome, "sh %.2f t %.2f p %.2f ann %.4f dd %.4f" % (e["sharpe"], e["t_robusto"], e["probabilita"], e["rendimento_annuo"], e["discesa_max"]), e["scritta"])
    pd.to_pickle({k: {x: y for x, y in r.items()} for k, r in R.items()}, QUI.parent / "dati/p004/risultati.pkl")


if __name__ == "__main__":
    main()
