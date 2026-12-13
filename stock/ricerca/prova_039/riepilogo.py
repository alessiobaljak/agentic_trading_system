"""Prova 39: mette insieme le 486 varianti (stima e costo misurato), controllo con la stima, esami, N = 486, registro varianti.csv.
Uso: python3 -m stock.ricerca.prova_039.riepilogo"""
from __future__ import annotations

import csv
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_018 import conto

QUI = Path(__file__).parent
RIC = QUI.parent
RIS = QUI / "risultati"
SOGLIA = 0.80
ORIGINE = {18: "prova_018", 21: "prova_021", 31: "prova_031"}


def carica_tutto():
    mis, sti, org = {}, {}, {}
    for p in (18, 21, 31):
        for modo, dest in (("stima", sti), ("misurato", mis)):
            v = json.loads((RIS / f"p{p}_{modo}" / "risultati.json").read_text())["variabili"]
            for k, m in v.items():
                dest[f"{p}|{k}"] = {**m, "resto": bool(not m["motivi"] and -0.3 <= m["beta"] <= 0.3 and m["sharpe"] > m["sharpe_spy"]
                                                          and m["p_batte_spy"] >= SOGLIA)}
        for k, m in json.loads((RIC / ORIGINE[p] / "risultati/risultati.json").read_text())["variabili"].items():
            org[f"{p}|{k}"] = m
    for modo, dest in (("stima", sti), ("misurato", mis)):
        v = json.loads((RIS / f"p4_6_{modo}.json").read_text())
        for k, m in v.items():
            assert "errore" not in m, (k, m)
            dest[k] = {**m, "resto": bool(m["passa"]), "candidata": bool(m["passa"])}
    for i in (1, 2, 3):
        org[f"4|variante{i}"] = json.loads((RIC / f"prova_004/risultati/variante{i}.json").read_text())["misure"]
    for k, r in json.loads((RIC / "prova_006/risultati/risultati.json").read_text())["varianti"].items():
        org[f"6|{k}"] = r["metà costi (verdetto)"]["misure"]
    return sti, mis, org


def main():
    sti, mis, org = carica_tutto()
    assert len(mis) == len(sti) == len(org) == 486, (len(mis), len(sti), len(org))
    assert set(mis) == set(sti) == set(org)
    diff = {k: abs(sti[k]["sharpe"] - org[k]["sharpe"]) for k in sti}
    sh486 = [m["sharpe"] for m in mis.values()]
    righe = []
    for k, m in mis.items():
        s = sti[k]
        p486 = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh486, 486)
        p486s = conto.sharpe_corretto(s["sharpe"], s["giorni_efficaci"], s["asimmetria"], s["curtosi"], [x["sharpe"] for x in sti.values()], 486)
        prova, nome = k.split("|", 1)
        righe.append({"prova": int(prova), "variante": nome,
                      "sharpe_stima": s["sharpe"], "sharpe_misurato": m["sharpe"],
                      "annuo_stima": s["annuo_composto"], "annuo_misurato": m["annuo_composto"],
                      "discesa_stima": s["discesa_max"], "discesa_misurato": m["discesa_max"],
                      "costo_bp_giorno_stima": s["costo_bp_giorno"], "costo_bp_giorno_misurato": m["costo_bp_giorno"],
                      "t_stima": s["t_robusto"], "t_misurato": m["t_robusto"],
                      "prob_stima": s["probabilita"], "prob_misurato": m["probabilita"],
                      "passa_esame_stima": s["resto"], "passa_esame_misurato": m["resto"],
                      "candidata_stima": bool(s["candidata"]), "candidata_misurato": bool(m["candidata"]),
                      "p_486_misurato": p486, "p_486_stima": p486s,
                      "candidata_486_misurato": bool(m["resto"] and p486 >= SOGLIA), "candidata_486_stima": bool(s["resto"] and p486s >= SOGLIA),
                      "differenza_controllo": diff[k]})
    t = pd.DataFrame(righe)
    t.to_csv(RIS / "tabella_486.csv", index=False)
    # registro in sola aggiunta
    f = QUI / "varianti.csv"
    if f.exists():
        raise SystemExit("varianti.csv esiste gia': registro in sola aggiunta")
    cm = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    ora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    campi = ["ora_utc", "prova_039", "prova_origine", "variante", "modo_costo", "scala_di_tempo", "commit", "seme", "giorni", "sharpe", "annuo_composto",
             "discesa_max", "t_robusto", "probabilita", "costo_bp_giorno", "esito", "note"]
    with f.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=campi); w.writeheader()
        for k in mis:
            for modo, d in (("stima", sti[k]), ("misurato", mis[k])):
                p, n = k.split("|", 1)
                w.writerow({"ora_utc": ora, "prova_039": 39, "prova_origine": p, "variante": n, "modo_costo": modo,
                            "scala_di_tempo": "giorni di borsa (252)", "commit": cm + " (codice non ancora committato)",
                            "seme": {"4": "nessuno", "6": "nessuno", "18": 18, "21": 21, "31": 18}[p], "giorni": d["giorni"], "sharpe": d["sharpe"],
                            "annuo_composto": d["annuo_composto"], "discesa_max": d["discesa_max"], "t_robusto": d["t_robusto"],
                            "probabilita": d["probabilita"], "costo_bp_giorno": d["costo_bp_giorno"],
                            "esito": "passa/candidata" if d["candidata"] else "non passa", "note": "; ".join(d["motivi"])[:200]})
    out = {"controllo_max_diff_sharpe": {p: max(v for k, v in diff.items() if k.startswith(f"{p}|")) for p in (4, 6, 18, 21, 31)},
           "controllo_max_totale": max(diff.values())}
    (RIS / "sintesi.json").write_text(json.dumps(out, indent=1))
    print(out)
    for p, g in t.groupby("prova"):
        print(p, len(g), "Sharpe mediana stima %.3f mis %.3f | max stima %.3f mis %.3f | passa esame stima %d mis %d | candidate stima %d mis %d | cand486 mis %d | cambiano esito %d | Sharpe sale in %d" % (
            g.sharpe_stima.median(), g.sharpe_misurato.median(), g.sharpe_stima.max(), g.sharpe_misurato.max(), g.passa_esame_stima.sum(), g.passa_esame_misurato.sum(),
            g.candidata_stima.sum(), g.candidata_misurato.sum(), g.candidata_486_misurato.sum(),
            ((g.candidata_stima != g.candidata_misurato) | (g.passa_esame_stima != g.passa_esame_misurato)).sum(), (g.sharpe_misurato > g.sharpe_stima).sum()))


if __name__ == "__main__":
    main()
