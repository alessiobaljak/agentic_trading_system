"""Prova 46, fase 1: i segnali di Open Source Asset Pricing (regole: REGOLE.md, verifica: VERIFICA.md).
Lancio: python3 -m stock.ricerca.prova_046.prova   (scrive varianti.csv in sola aggiunta, tabella.csv, riepilogo.json)."""
from __future__ import annotations

import csv
import json
import math
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni, vault
from stock.ricerca.prova_046 import p46_esame as pe

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
VERSIONI = {"V-A": "ex_nyse_p20_me", "V-B": "deciles_vw", "V-C": "op"}
COSTO, COSTI_ACCANTO = 0.003, (0.0, 0.006)
INI, FIN = pd.Timestamp("2016-01-01"), pd.Timestamp("2024-12-31")
N_UFFICIALE = 636          # 212 x 3, come scritto nelle regole
MIN_MESI = 100
SCALA = "mesi (rendimento mensile di fine mese dei portafogli OAP, 2016-2024)"
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "mesi", "sharpe_netto", "t_robusto",
         "probabilita", "p_batte_spy", "anni_negativi", "esito", "note"]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"regole 7ef8c00; HEAD {c} (codice della prova non ancora committato)"


def carica(v: str) -> pd.DataFrame:
    d = pd.read_csv(DATI / f"p46_{v}.csv.gz", parse_dates=["date"])
    d = d[d.port == "LS"].set_index("date")
    d = vault.taglia(d)                       # subito, prima di ogni conto
    return d.reset_index()[["signalname", "date", "ret"]]


def spy_mensile() -> pd.Series:
    d = dati_comuni.giornalieri_yahoo(["SPY"])["SPY"]["AdjClose"].astype(float)
    return d.resample("ME").last().pct_change().dropna()


def esegui():
    csvf = QUI / "varianti.csv"
    if csvf.exists():
        raise SystemExit("varianti.csv esiste gia': registro in sola aggiunta")
    cm = commit()
    spy = spy_mensile()
    spy = spy[(spy.index >= INI) & (spy.index <= FIN)]
    serie = {}
    for ver, nome in VERSIONI.items():
        d = carica(nome)
        for s, g in d.groupby("signalname"):
            x = (g.set_index("date")["ret"] / 100.0).dropna()
            gi = x[(x.index >= INI) & (x.index <= FIN)]
            ac = x[(x.index >= "2008-01-01") & (x.index < INI)]
            vault.controlla_serie(gi, prova=46)
            serie[(s, ver)] = (gi, ac)
    info = {}
    for (s, ver), (gi, ac) in serie.items():
        if len(gi) < MIN_MESI:
            info[(s, ver)] = {"insufficiente": True, "mesi": len(gi)}
            continue
        m = pe.misure(gi - COSTO, spy)
        m["sharpe_0"] = pe.sharpe(gi - COSTI_ACCANTO[0])
        m["sharpe_06"] = pe.sharpe(gi - COSTI_ACCANTO[1])
        m["t_0"] = m["sharpe_0"] * math.sqrt(m["mesi_efficaci"] / 12)
        m["sharpe_2008_2015"] = pe.sharpe(ac - COSTO) if len(ac) > 12 else float("nan")
        info[(s, ver)] = m
    suff = {k: m for k, m in info.items() if not m.get("insufficiente")}
    sr_tutti = [m["sharpe"] for m in suff.values()]
    sr_V = [m["sharpe"] for m in suff.values() if abs(m["t_semplice"]) <= 3.0]       # V simmetrica
    s0_uff = pe.sr0(sr_V, N_UFFICIALE)
    s0_603 = pe.sr0(sr_V, len(serie))
    s0_Vtutti = pe.sr0(sr_tutti, N_UFFICIALE)
    righe, uscita = [], []
    for (s, ver), m in info.items():
        base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 46, "variante": f"{s}|{ver}",
                "parametri": json.dumps({"segnale": s, "versione": ver, "port": "LS", "costo_mensile": COSTO}),
                "scala_di_tempo": SCALA, "commit": cm, "seme": 0}
        if m.get("insufficiente"):
            righe.append({**base, "mesi": m["mesi"], "esito": "dato insufficiente", "note": f"{m['mesi']} mesi validi nel 2016-2024, sotto {MIN_MESI}"})
            uscita.append({"segnale": s, "versione": ver, "mesi": m["mesi"], "esito": "dato insufficiente"})
            continue
        args = (m["sharpe"], m["mesi_efficaci"], m["asim"], m["curt"])
        m["p_sconto"] = pe.prob(*args, s0_uff)
        m["p_sconto_N603"] = pe.prob(*args, s0_603)
        m["p_sconto_Vtutti"] = pe.prob(*args, s0_Vtutti)
        c = {"t>=3": m["t_robusto"] >= 3.0, "p_sconto>=0,80": m["p_sconto"] >= 0.80, "anni_tutti_positivi": not m["anni_negativi"],
             "batte_spy": bool(m["sharpe_piu_alto"] and m["p_batte_spy"] >= 0.80)}
        if m["media_mensile"] <= 0:
            esito = "segno opposto / non positivo"
        elif all(c.values()):
            esito = "passa fase 1" if ver != "V-C" else "passerebbe ma V-C non si promuove"
        else:
            esito = "non passa: " + ", ".join(k2 for k2, v2 in c.items() if not v2)
        righe.append({**base, "mesi": m["mesi"], "sharpe_netto": m["sharpe"], "t_robusto": m["t_robusto"], "probabilita": m["p_sconto"],
                      "p_batte_spy": m["p_batte_spy"], "anni_negativi": ",".join(map(str, m["anni_negativi"])), "esito": esito, "note": ""})
        uscita.append({"segnale": s, "versione": ver, "mesi": m["mesi"], "sharpe_netto": m["sharpe"], "t_robusto": m["t_robusto"],
                       "anni_negativi": ",".join(map(str, m["anni_negativi"])), "n_anni_negativi": len(m["anni_negativi"]),
                       "probabilita_sconto": m["p_sconto"], "p_sconto_N603": m["p_sconto_N603"], "p_sconto_V_tutti": m["p_sconto_Vtutti"],
                       "p_batte_spy": m["p_batte_spy"], "sharpe_spy": m["sharpe_spy"], "sharpe_costo0": m["sharpe_0"],
                       "sharpe_costo06": m["sharpe_06"], "t_costo0": m["t_0"], "sharpe_2008_2015": m["sharpe_2008_2015"],
                       "media_mensile_netta": m["media_mensile"], "cond_t": c["t>=3"], "cond_sconto": c["p_sconto>=0,80"],
                       "cond_anni": c["anni_tutti_positivi"], "cond_spy": c["batte_spy"], "esito": esito})
    with csvf.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        w.writeheader()
        for r in righe:
            w.writerow({k: r.get(k, "") for k in CAMPI})
    tab = pd.DataFrame(uscita)
    tab.to_csv(QUI / "tabella.csv", index=False)
    json.dump({"serie": len(serie), "sufficienti": len(suff), "N_ufficiale": N_UFFICIALE, "sr0_annuo_ufficiale": s0_uff * math.sqrt(12),
               "sr0_annuo_N603": s0_603 * math.sqrt(12), "sr0_annuo_Vtutti": s0_Vtutti * math.sqrt(12), "n_in_V": len(sr_V),
               "sd_V_annua": float(np.std(sr_V, ddof=1)), "sd_tutti_annua": float(np.std(sr_tutti, ddof=1)),
               "sharpe_spy": float(pe.sharpe(spy)), "mesi_spy": len(spy), "spy_ultimo": str(spy.index.max().date())},
              open(QUI / "riepilogo.json", "w"), indent=1)
    return tab


if __name__ == "__main__":
    print(len(esegui()), "serie")
