"""Prova 174, parte 2 (CENTOSETTANTAQUATTRESIMA.md): F5 con m = 1, 1,5 e 2 in avanti, sul paper della ricerca dal 26 ottobre 2026.
Poi scrive PER_IL_PROPRIETARIO.md (legge risultati.json, esame.json e avanti.json).

Uso:  python3 -m research.programma7.centosettantaquattresima_avanti
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as c174
from research.programma7.centosettantaquattresima import M, RIS, SEME, ID, H, conta, conv, contesto, rapporti_orari, simula, metriche

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]


def snapshot_bot() -> list:
    righe = []
    for f in sorted((RADICE / "ops" / "results").glob("*stato*.md")):
        txt = f.read_text(encoding="utf-8", errors="ignore")
        sez = re.search(r"^## Paper F5[^\n]*\n(.*?)(?=^## |\Z)", txt, re.S | re.M)
        if not sez:
            continue
        s = sez.group(1)
        a = re.search(r"- stato: \*\*[^*]*\*\* \((\d{4}-\d{2}-\d{2} \d{2}:\d{2}) UTC\)", s)
        e = re.search(r"- equity: \*\*\$([\d,\.]+)\*\* su \$10,000", s)
        c = re.search(r"costi \$([\d,\.]+) · funding pagato \$(-?[\d,\.]+)", s)
        if a and e and c:
            righe.append({"file": f.name, "ora_utc": a.group(1), "equity": float(e.group(1).replace(",", "")),
                          "costi": float(c.group(1).replace(",", "")), "funding_pagato": float(c.group(2).replace(",", ""))})
    return righe


def main() -> int:
    from research.programma6 import cinquantaseiesima as cs, ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.programma6.paper import aggiorna as ag
    from research.src import prove
    cm = c174.commit()
    log = lambda s: print(s, flush=True)
    ctx = contesto()
    pan, ps, W5, R, F, simboli, costo = ctx["pan"], ctx["ps"], ctx["W5"], ctx["R"], ctx["F"], ctx["simboli"], ctx["costo"]
    lun_all = ps["lunedi"]
    pj = json.loads((QUI.parent / "programma6" / "paper" / "paper.json").read_text())
    righe = np.flatnonzero(lun_all >= ag.INIZIO_SETTIMANE)
    lg = lun_all[righe]
    ultimo_pannello = int(pan["t0"] + pan["close"].shape[0] - 1)
    out = {"commit": cm, "dati_fino_al_paper_json": pj["dati_fino_al"], "ultimo_giorno_pannello": sc.data(ultimo_pannello),
           "settimane": [sc.data(int(x)) for x in lg]}
    ok_pannello = sc.data(ultimo_pannello) >= pj["dati_fino_al"]
    out["pannello_arriva_fino_all_ultima_settimana_completa"] = bool(ok_pannello and ultimo_pannello >= int(lg[-1]) + 6)
    if not out["pannello_arriva_fino_all_ultima_settimana_completa"]:
        out["esito"] = "non leggibile"
        (RIS / "avanti.json").write_text(json.dumps(out, indent=1, default=conv))
        prove.registra(ID, "avanti_paper", {"periodo": "dal 2026-10-26"}, "settimanale", 0, out, "non leggibile", seme=SEME, commit=cm)
        print("Parte 2 non leggibile")
        return 1
    # ---- i conti per m sulle righe del paper (storia intera: la deriva parte dalle settimane prima, come in aggiorna.py) ----
    conti = {k: conta(ctx, m) for k, m in M.items()}
    # parita' in avanti, m = 1, a mercato
    pw = pj["candidate"]["F5"]["settimane"]
    dif = []
    for data_s, v in pw.items():
        g = int((pd.Timestamp(data_s) - pd.Timestamp("1970-01-01")).days)
        dif.append((data_s, float(v), float(conti["F5"]["netto_mercato"].loc[g]), abs(float(v) - float(conti["F5"]["netto_mercato"].loc[g]))))
    out["parita_in_avanti"] = {"settimane": dif, "differenza_massima": max(x[3] for x in dif), "soglia": 5e-7,
                               "regge": bool(max(x[3] for x in dif) <= 5e-7 and len(dif) == len(righe))}
    # ---- tabella settimana per settimana ----
    tab, serie = {}, []
    for k, m in M.items():
        d = conti[k].iloc[righe[0]:righe[-1] + 1]
        for mod, col in (("mercato", "netto_mercato"), ("limite", "netto")):
            sp = d["spese_mercato"] if mod == "mercato" else d["spese"]
            netto = d[col].to_numpy()
            cap = 10000 * np.cumprod(1 + netto)
            picco = np.maximum.accumulate(np.concatenate([[10000.0], cap]))[1:]
            tab[f"{k}_{mod}"] = {"m": m, "composto": float(cap[-1] / 10000 - 1), "equity_finale": float(cap[-1]),
                                 "discesa_fine_settimana": float(min(0.0, (cap / picco - 1).min(), cap[0] / 10000 - 1)),
                                 "settimana_peggiore": float(netto.min()), "settimane": [
                                     {"lunedi": sc.data(int(g)), "lordo": float(a), "funding": float(f), "spese": float(s), "netto": float(n)}
                                     for g, a, f, s, n in zip(lg, d["lordo"], d["funding"], sp, netto)]}
        for g, a, f, s, n, sm, nm in zip(lg, d["lordo"], d["funding"], d["spese"], d["netto"], d["spese_mercato"], d["netto_mercato"]):
            serie.append({"m": m, "lunedi": sc.data(int(g)), "lordo": a, "funding": f, "spese_limite": s, "netto_limite": n,
                          "spese_mercato": sm, "netto_mercato": nm})
    pd.DataFrame(serie).to_csv(RIS / "avanti_settimane.csv", index=False)
    out["tabella"] = tab
    # ---- apertura dal vuoto della prima settimana (descrittiva) ----
    vuoto = {}
    for k, m in M.items():
        W2 = np.vstack([np.zeros(W5.shape[1]), W5[righe[0]] * m])
        sl = float(cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[0], lg[0]]), simboli, costo, ore_di=ctx["ore"])[0][1])
        sm = float((np.abs(W2[1]) * costo).sum())
        vuoto[k] = {"spese_apertura_limite": sl, "spese_apertura_mercato": sm,
                    "spese_giro_normale_limite": float(conti[k]["spese"].iloc[righe[0]]), "spese_giro_normale_mercato": float(conti[k]["spese_mercato"].iloc[righe[0]])}
    out["apertura_dal_vuoto_prima_settimana"] = vuoto
    # ---- ora per ora (stesse regole della parte 1), capitale 1 al 26 ottobre ----
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    ultima_ora = {}
    for j in np.flatnonzero((W5[righe] != 0).any(axis=0)):
        b = ctx["ore"](simboli[j])
        ultima_ora[simboli[j]] = int(b.index.max()) if not b.empty else -1
    fine_sett = (int(lg[-1]) + 7) * 24 - 1
    out["candele_arrivano_alla_fine"] = bool(all(v >= fine_sett for v in ultima_ora.values()))
    out["monete_con_candele_corte"] = [s for s, v in ultima_ora.items() if v < fine_sett]
    if out["candele_arrivano_alla_fine"]:
        G, stc = rapporti_orari(ctx, righe, lg, anno)
        out["candele_a_1_ora"] = {k: stc[k] for k in ("coppie", "totale", "quota_peso_senza_candele")}
        ore = {}
        for k, m in M.items():
            d = conti[k].iloc[righe[0]:righe[-1] + 1]
            ap = lambda q, m=m: float(cs.spese_a_limite(np.vstack([np.zeros(W5.shape[1]), W5[righe[q]] * m]), np.zeros((2, W5.shape[1])),
                                                           np.array([lg[q], lg[q]]), simboli, costo, ore_di=ctx["ore"])[0][1])
            res = {}
            for nome, stop in (("con_stop", True), ("senza_stop", False)):
                s = simula(ctx, righe, lg, G, d, m, stop, "lunedi", ap)
                mm, _ = metriche(s, lg, anno, d["netto"].to_numpy())
                res[nome] = {x: mm[x] for x in ("rendimento_composto", "discesa_fine_settimana", "discesa_fine_giorno", "discesa_dentro_chiusure_orarie",
                                                "discesa_dentro_caso_peggiore", "perdita_una_ora_caso_peggiore", "perdita_una_ora_caso_peggiore_quando",
                                                "stop_scatti", "stop_eventi", "liquidazioni_1pc", "liquidazioni_2_5pc", "garanzia")}
            ore[k] = res
        out["ore"] = ore
    else:
        out["ore"] = "candele non arrivano alla fine"
    # ---- settimana in corso (dal 30 novembre), fuori dai totali ----
    giorni = np.arange(pan["close"].shape[0] + 1) + pan["t0"]
    lun_ix = np.flatnonzero((giorni + 3) % 7 == 0)
    mi = int(lun_ix[-1])
    ult_i = pan["close"].shape[0] - 1
    lunedi_in_corso = int(mi + pan["t0"])
    in_corso = {"lunedi": sc.data(lunedi_in_corso), "fino_al": sc.data(ult_i + pan["t0"])}
    if mi <= ult_i and lunedi_in_corso > int(lg[-1]):
        lun_idx = lun_all - pan["t0"]
        S7 = se.funding_7(pan, lun_idx)
        sig5 = ot.sigma_30(pan, lun_idx)
        ct5 = np.where(np.isfinite(sig5), -S7, np.nan)
        s7 = np.cumsum(pan["funding"], axis=0)[mi - 1] - np.cumsum(pan["funding"], axis=0)[mi - 8]
        sig = ot.sigma_30(pan, np.array([mi]))[0]
        Um5 = np.zeros((1, len(simboli)), bool)
        Um5[0, [simboli.index(x) for x in ag.posizioni_settimana(pan, mi, np.zeros(len(simboli)), False, universo=True)]] = True
        prima = lun_idx < mi
        ct_m = np.vstack([ct5[prima], np.where(np.isfinite(sig), -s7, np.nan)[None]])
        W5m = vq.pesi_banda(ct_m, np.vstack([ps["U"][prima], Um5]), np.vstack([sig5[prima], sig[None]]))[-1]
        with np.errstate(all="ignore"):
            r_sett = np.nan_to_num(pan["close"][ult_i] / pan["open"][mi] - 1)
        f_sett = pan["funding"][mi: ult_i + 1].sum(axis=0)
        n_in = float(W5m @ r_sett - W5m @ f_sett)
        pj_in = pj["settimana_in_corso"]["F5"]
        in_corso["controllo_con_paper_json_netto_senza_costi"] = {"mio": n_in, "paper_json": pj_in.get("netto_senza_costi"), "lunedi_paper_json": pj_in.get("lunedi"),
                                                                   "fino_al_paper_json": pj_in.get("fino_al")}
        Wx = np.vstack([W5, W5m[None]])
        Rx = np.vstack([R, np.zeros((1, R.shape[1]))])
        Fx = np.vstack([F, np.zeros((1, F.shape[1]))])
        lunx = np.append(lun_all, lunedi_in_corso)
        for k, m in M.items():
            dx = te.conto(Wx * m, Rx, Fx, costo)
            sp_m = float(dx["spese"].iloc[-1])
            sp_l = float(cs.spese_a_limite(Wx * m, Rx, lunx, simboli, costo, ore_di=ctx["ore"])[0][-1])
            lordo = float(m * (W5m @ r_sett))
            fund = float(m * (W5m @ f_sett))
            cap5 = {mod: float(np.prod(1 + conti[k][col].iloc[righe[0]:righe[-1] + 1].to_numpy())) for mod, col in (("mercato", "netto_mercato"), ("limite", "netto"))}
            in_corso[k] = {"lordo": lordo, "funding": fund, "spese_mercato": sp_m, "spese_limite": sp_l,
                           "netto_mercato": lordo - fund - sp_m, "netto_limite": lordo - fund - sp_l,
                           "fino_all_ultimo_giorno_composto_mercato": cap5["mercato"] * (1 + lordo - fund - sp_m) - 1,
                           "fino_all_ultimo_giorno_composto_limite": cap5["limite"] * (1 + lordo - fund - sp_l) - 1}
    else:
        in_corso["nota"] = "nessuna settimana in corso dopo l'ultima completa"
    out["settimana_in_corso"] = in_corso
    # ---- il paper del bot (solo istantanee delle risposte della macchina) ----
    snap = snapshot_bot()
    out["bot"] = {"istantanee": len(snap), "prima": snap[0] if snap else None, "ultima": snap[-1] if snap else None,
                  "composto_dalla_prima_all_ultima": (snap[-1]["equity"] / snap[0]["equity"] - 1) if snap else None,
                  "composto_da_10000": (snap[-1]["equity"] / 10000 - 1) if snap else None}
    (RIS / "avanti.json").write_text(json.dumps(out, indent=1, default=conv))
    pd.DataFrame(snap).to_csv(RIS / "avanti_bot_istantanee.csv", index=False)
    for k in M:
        prove.registra(ID, f"avanti_{k}", {"m": M[k], "periodo": "dal 2026-10-26, settimane complete del paper.json"}, "settimanale", len(righe),
                       {"mercato": {x: tab[f"{k}_mercato"][x] for x in ("composto", "discesa_fine_settimana", "settimana_peggiore")},
                        "limite": {x: tab[f"{k}_limite"][x] for x in ("composto", "discesa_fine_settimana", "settimana_peggiore")}},
                       "descrittivo, nessun giudizio", note="parte 2, in avanti", seme=SEME, commit=cm)
    log(f"parita avanti: differenza massima {out['parita_in_avanti']['differenza_massima']:.2e} regge {out['parita_in_avanti']['regge']}")
    for k in M:
        log(f"m={M[k]}: mercato {tab[k + '_mercato']['composto']:+.4f} limite {tab[k + '_limite']['composto']:+.4f}")
    log(f"bot: {out['bot']['composto_da_10000']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
