"""Prova 284: miscele di F5T (282-C), G1T (275 T1_s) e G11T (278 T1_s) a quote fisse, ribilanciate ogni lunedi. Solo sviluppo (fino al 29 dicembre 2024)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, terza as te
from research.programma7.duecentocinquantasettesima import commit, conv
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentottantaquattresima"
ID, SEME = "duecentottantaquattresima", 0
SCALA = "settimanale (ribilancio ogni lunedi), conti a rendimento giornaliero delle serie gia calcolate"
COSTO = 0.0005 + 0.0002   # 0,05% a mercato + scarto 0,02% (valore piu alto, verifica punto 4)
FONTI = {"F5T": "risultati_duecentottantaduesima/giorni_F5T_C.csv.gz", "G1T": "risultati_duecentosettantacinquesima/giorni_T1_s.csv.gz",
         "G11T": "risultati_duecentosettantottesima/giorni_G11_T1_s.csv.gz", "F5": "risultati_duecentottantaduesima/giorni_F5_R_minuto.csv.gz",
         "G1": "risultati_duecentosettantacinquesima/base_G1_275.csv.gz"}
VARIANTI = {"A": {"F5T": .7, "G1T": .3}, "B": {"F5T": .5, "G1T": .5}, "C": {"F5T": .5, "G1T": .25, "G11T": .25}, "D": {"F5T": 1 / 3, "G1T": 1 / 3, "G11T": 1 / 3}}
RIFER = {"F5T_sola": {"F5T": 1.0}, "rif_F5_G1_senza_tendenza_50_50": {"F5": .5, "G1": .5}}


def carica():
    S = {k: pd.read_csv(QUI / f) for k, f in FONTI.items()}
    g = S["F5T"].giorno.to_numpy()
    for k, d in S.items():
        assert (d.giorno.to_numpy() == g).all(), k
    return g, {k: d.rendimento.to_numpy(float) for k, d in S.items()}


def mescola(g, R, quote):
    n = len(g)
    nomi = list(quote)
    w0 = np.array([quote[k] for k in nomi])
    v = w0.copy()
    cap, rg, spese = 1.0, np.zeros(n), 0.0
    E = np.zeros(n)
    giorno_sett = (g + 3) % 7   # 0 = lunedi
    for i in range(n):
        if giorno_sett[i] == 0:
            tot = v.sum()
            target = w0 * tot
            costo = np.abs(target - v).sum() * COSTO if i > 0 else 0.0   # il primo lunedi si parte dalle quote, nessuno scambio
            spese += costo
            v = target - (costo * w0)
        prima = v.sum()
        v = v * (1 + np.array([R[k][i] for k in nomi]))
        rg[i] = v.sum() / prima - 1
        E[i] = v.sum()
    return rg, E, spese


def misure(g, rg, E, lun):
    Eall = np.concatenate([[1.0], E])
    wk = Eall[7::7] / Eall[:-7:7] - 1
    lw = np.log1p(wk)
    srt = np.sort(lw)[::-1]
    conc = lambda l: float(np.sort(l)[::-1][:5].sum() / l.sum())
    i22 = lun >= 18993   # 2022-01-03
    cs = np.cumsum(srt) / lw.sum()
    anno = pd.to_datetime(g * 86400, unit="s")
    r = pd.Series(rg, index=anno)
    mesi = (1 + r).groupby([r.index.year, r.index.month]).prod() - 1
    sh = lambda x: float(x.mean() / x.std(ddof=1) * math.sqrt(52))
    return {"rendimento_composto": float(E[-1] - 1), "capitale_finale": float(E[-1]),
            "per_anno": {int(a): float((1 + r[r.index.year == a]).prod() - 1) for a in sorted(set(r.index.year))},
            "sharpe_sett_2021_2024": sh(wk), "sharpe_sett_2022_2024": sh(wk[i22]),
            "sharpe_giorni_365": float(rg.mean() / rg.std(ddof=1) * math.sqrt(365)),
            "discesa_fine_giorno": float((Eall / np.maximum.accumulate(Eall) - 1).min()),
            "concentrazione_5_sett_2021_2024": conc(lw), "concentrazione_5_sett_2022_2024": conc(lw[i22]),
            "settimane": int(len(wk)), "settimane_di_perdita": int((wk < 0).sum()), "settimane_per_80pct_del_log": int(np.searchsorted(cs, 0.8) + 1),
            "mese_peggiore": float(mesi.min()), "mese_peggiore_quando": [int(x) for x in mesi.idxmin()],
            "peggior_anno": float(min(((1 + r[r.index.year == a]).prod() - 1) for a in set(r.index.year)))}, wk


def main() -> int:
    RIS.mkdir(exist_ok=True)
    cm = commit()
    g, R = carica()
    lun = (int(g[0]) + 7 * np.arange(len(g) // 7)).astype(np.int64)
    out, wks = {}, {}
    for nome, q in {**RIFER, **VARIANTI}.items():
        variante = nome in VARIANTI
        try:
            rg, E, sp = mescola(g, R, q)
            vault.controlla_serie(pd.Series(rg, index=g), "giorni")
            m, wk = misure(g, rg, E, lun)
            m["spese_ribilancio_punti_anno"] = float(sp / len(g) * 365)
            pd.DataFrame({"giorno": g, "rendimento": rg, "capitale_fine_giorno": E}).to_csv(RIS / f"giorni_{nome}.csv.gz", index=False)
            out[nome], wks[nome] = m, wk
            prove.registra(ID, nome, {"quote": q, "costo_su_scambiato": COSTO}, SCALA, len(g), {k: v for k, v in m.items()}, "calcolata" if variante else "riferimento",
                           note="esame nel rapporto" if variante else "riferimento, non variante", seme=SEME, commit=cm)
        except Exception as e:
            prove.registra(ID, nome, {"quote": q}, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            raise
    # esame in vigore, 4 miscele = una famiglia
    nuove = {f"MX_{x}_284": pd.Series(wks[x], index=lun) for x in VARIANTI}
    cand = {f"MX_{x}_284": {**te.numeri_settimana(nuove[f'MX_{x}_284']), "annuo": out[x]["rendimento_composto"], "per_anno": out[x]["per_anno"]} for x in VARIANTI}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
    F = out["F5T_sola"]
    tab = {}
    for x in VARIANTI:
        m = out[x]
        iv = ex["candidate"][f"MX_{x}_284"]["in_vigore"]
        p = {"p1_sharpe": m["sharpe_sett_2021_2024"] >= F["sharpe_sett_2021_2024"],
             "p2_concentrazione": (F["concentrazione_5_sett_2021_2024"] - m["concentrazione_5_sett_2021_2024"]) >= 0.10,
             "p2_concentrazione_2022_2024": (F["concentrazione_5_sett_2022_2024"] - m["concentrazione_5_sett_2022_2024"]) >= 0.10,
             "p3_discesa": m["discesa_fine_giorno"] >= F["discesa_fine_giorno"] - 0.03, "p3_anni_positivi": all(v > 0 for v in m["per_anno"].values()),
             "p3_mese": m["mese_peggiore"] > -0.25, "p4_esame": iv.get("esito") == "PROMETTENTE",
             "regola_non_passa_se_dimezza": bool(m["rendimento_composto"] < 0.5 * F["rendimento_composto"] and m["sharpe_sett_2021_2024"] < F["sharpe_sett_2021_2024"]),
             "rapporto_composto_su_F5T": m["rendimento_composto"] / F["rendimento_composto"],
             "rapporto_log_su_F5T": math.log1p(m["rendimento_composto"]) / math.log1p(F["rendimento_composto"])}
        p = {k: (bool(v) if isinstance(v, (bool, np.bool_)) else v) for k, v in p.items()}
        p["tutti_i_punti"] = bool(p["p1_sharpe"] and p["p2_concentrazione"] and p["p3_discesa"] and p["p3_anni_positivi"] and p["p3_mese"] and p["p4_esame"] and not p["regola_non_passa_se_dimezza"])
        p["esame_in_vigore"] = {k: iv.get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "N", "V") if k in iv}
        tab[x] = {"misure": m, "punti": p}
    (RIS / "tabella.json").write_text(json.dumps({"F5T_sola": F, "riferimento_F5_G1": out["rif_F5_G1_senza_tendenza_50_50"], "varianti": tab}, indent=1, default=conv))
    print(f"{'var':6}{'comp':>8}{'ShSet':>7}{'disc':>7}{'conc5':>7}{'mese':>7}{'esame':>11}{'tutti':>6}")
    for k, m in [("F5T", F), ("rifFG", out["rif_F5_G1_senza_tendenza_50_50"])] + [(x, tab[x]["misure"]) for x in VARIANTI]:
        pe = tab[k]["punti"] if k in tab else {}
        print(f"{k:6}{m['rendimento_composto']:8.1f}{m['sharpe_sett_2021_2024']:7.2f}{m['discesa_fine_giorno']:7.2f}{m['concentrazione_5_sett_2021_2024']:7.2f}{m['mese_peggiore']:7.2f}"
              f"{str(pe.get('esame_in_vigore', {}).get('esito', '')):>11}{str(pe.get('tutti_i_punti', '')):>6}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
