"""Prova 47: le 10 miscele sul 2016-2024 (regole: REGOLE.md, letture: VERIFICA.md). Legge pesi.csv deciso sul 1995-2015.
Lancio: python3 -m stock.ricerca.prova_047.prova"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_046 import p46_esame as pe
from stock.ricerca.prova_046.prova import spy_mensile
from stock.ricerca.prova_047 import p47_comune as pc

QUI = pc.QUI
COSTO, ACCANTO = 0.003, (0.0, 0.006)
INI, FIN = pd.Timestamp("2016-01-01"), pd.Timestamp("2024-12-31")
N_UFF = 10 + 636
SCALA = "mesi (rendimento mensile di fine mese, miscele di portafogli OAP, 2016-2024)"
CAMPI = ["ora_utc", "prova", "variante", "parametri", "impronta_pesi", "scala_di_tempo", "commit", "seme", "mesi", "sharpe_netto",
         "t_robusto", "probabilita", "p_batte_spy", "anni_negativi", "esito", "note"]


def serie_netta(R, pesi_df, m, costo):
    if m == "M5":
        lordo, uso = pc.miscela_lorda(R[pesi_df.segnale.tolist()], None, dinamica=True)
    else:
        lordo, uso = pc.miscela_lorda(R[pesi_df.segnale.tolist()], pesi_df.set_index("segnale").peso)
    k = float(pesi_df.scala_k.iloc[0])
    return k * (lordo - costo * uso)


def main():
    f = QUI / "pesi.csv"
    if not f.exists():
        raise SystemExit("manca pesi.csv: prima scelta.py")
    imp = hashlib.sha256(f.read_bytes()).hexdigest()[:16]
    pesi = pd.read_csv(f)
    csvf = QUI / "varianti.csv"
    if csvf.exists():
        raise SystemExit("varianti.csv esiste gia': registro in sola aggiunta")
    cm = "regole 9209d07; HEAD " + subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                                                   cwd=QUI).stdout.strip() + " (codice non committato)"
    spy = spy_mensile()
    spy = spy[(spy.index >= INI) & (spy.index <= FIN)]
    info = {}
    for ver, nome in pc.VERSIONI.items():
        R = pc.carica(nome)
        for m in pc.MISCELE:
            pm = pesi[(pesi.versione == ver) & (pesi.miscela == m)]
            netta = serie_netta(R, pm, m, COSTO)
            gi = netta[(netta.index >= INI) & (netta.index <= FIN)]
            vault.controlla_serie(gi, prova=47)
            ac = netta[(netta.index >= "2008-01-01") & (netta.index < INI)]
            r = pe.misure(gi, spy)
            r["sharpe_0"] = pe.sharpe(serie_netta(R, pm, m, ACCANTO[0]).loc[gi.index])
            r["sharpe_06"] = pe.sharpe(serie_netta(R, pm, m, ACCANTO[1]).loc[gi.index])
            r["sharpe_2008_2015"] = pe.sharpe(ac)
            r["n_segnali"] = len(pm)
            r["vol_annua_2016_2024"] = float(gi.std(ddof=1) * math.sqrt(12))
            r["rend_annuo_2016_2024"] = float(gi.mean() * 12)
            r["peggior_mese"] = float(gi.min())
            r["serie"] = gi
            info[(m, ver)] = r
    # sconto: V dalle serie della prova 46 (solo lette) e dalle 10 miscele, filtro |t semplice| <= 3
    t46 = pd.read_csv(QUI.parent / "prova_046" / "tabella.csv").dropna(subset=["sharpe_netto"])
    t46["ts"] = t46.sharpe_netto * np.sqrt(t46.mesi / 12)
    sr46 = t46[t46.ts.abs() <= 3].sharpe_netto.tolist()
    sr46_tutti = t46.sharpe_netto.tolist()
    sr_mix = [r["sharpe"] for r in info.values() if abs(r["t_semplice"]) <= 3]
    sr_mix_tutti = [r["sharpe"] for r in info.values()]
    s0 = pe.sr0(sr46 + sr_mix, N_UFF)
    s0_tutti = pe.sr0(sr46_tutti + sr_mix_tutti, N_UFF)
    righe, tab = [], []
    for (m, ver), r in info.items():
        args = (r["sharpe"], r["mesi_efficaci"], r["asim"], r["curt"])
        p = pe.prob(*args, s0)
        p_tutti = pe.prob(*args, s0_tutti)
        c = {"t>=3": r["t_robusto"] >= 3.0, "p_sconto>=0,80": p >= 0.80, "anni_tutti_positivi": not r["anni_negativi"],
             "batte_spy": bool(r["sharpe_piu_alto"] and r["p_batte_spy"] >= 0.80)}
        if r["media_mensile"] <= 0:
            esito = "segno opposto / non positivo"
        elif all(c.values()):
            esito = "promettente: passa l'esame (fase 2)"
        else:
            esito = "non passa: " + ", ".join(k for k, v in c.items() if not v)
        righe.append({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 47, "variante": f"{m}|{ver}",
                      "parametri": json.dumps({"miscela": m, "versione": ver, "costo_mensile": COSTO, "vol_obiettivo": 0.10,
                                               "segnali": r["n_segnali"]}), "impronta_pesi": imp, "scala_di_tempo": SCALA,
                      "commit": cm, "seme": 0, "mesi": r["mesi"], "sharpe_netto": r["sharpe"], "t_robusto": r["t_robusto"],
                      "probabilita": p, "p_batte_spy": r["p_batte_spy"], "anni_negativi": ",".join(map(str, r["anni_negativi"])),
                      "esito": esito, "note": ""})
        tab.append({"miscela": m, "versione": ver, "segnali": r["n_segnali"], "mesi": r["mesi"], "sharpe_netto": r["sharpe"],
                    "t_robusto": r["t_robusto"], "t_semplice": r["t_semplice"], "anni_negativi": ",".join(map(str, r["anni_negativi"])),
                    "probabilita_sconto": p, "p_sconto_V_tutti": p_tutti, "p_senza_sconto": r["p_senza_sconto"],
                    "p_batte_spy": r["p_batte_spy"], "sharpe_spy": r["sharpe_spy"], "sharpe_costo0": r["sharpe_0"],
                    "sharpe_costo06": r["sharpe_06"], "sharpe_2008_2015": r["sharpe_2008_2015"],
                    "rend_annuo": r["rend_annuo_2016_2024"], "vol_annua": r["vol_annua_2016_2024"], "peggior_mese": r["peggior_mese"],
                    **{f"cond_{k}": v for k, v in c.items()}, "esito": esito})
    with csvf.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPI)
        w.writeheader()
        w.writerows(righe)
    t = pd.DataFrame(tab)
    t.to_csv(QUI / "tabella.csv", index=False)
    pd.DataFrame({f"{m}|{v}": r["serie"] for (m, v), r in info.items()}).to_csv(QUI / "serie_mensili.csv")
    json.dump({"N": N_UFF, "sr0_annuo": s0 * math.sqrt(12), "sr0_annuo_V_tutti": s0_tutti * math.sqrt(12),
               "n_V": len(sr46) + len(sr_mix), "sd_V_annua": float(np.std(sr46 + sr_mix, ddof=1)),
               "sharpe_spy": float(pe.sharpe(spy)), "mesi_spy": len(spy), "impronta_pesi": imp},
              open(QUI / "riepilogo.json", "w"), indent=1)
    print(t[["miscela", "versione", "segnali", "sharpe_netto", "t_robusto", "anni_negativi", "probabilita_sconto", "p_batte_spy",
             "esito"]].round(3).to_string())
    print("S0 annuo", round(s0 * math.sqrt(12), 3), "Sharpe SPY", round(pe.sharpe(spy), 3))


if __name__ == "__main__":
    main()
