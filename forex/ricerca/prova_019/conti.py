"""Prova 019: tutte le coppie (2 processi), i conti dei gruppi e delle coppie da sole, l'esame. Scrive solo nella cartella della prova."""
from __future__ import annotations
import json, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI, EMERGENTI
from forex.ricerca.dati import calendario
from forex.ricerca.esame import esame, sharpe, mesi_in_guadagno
from forex.ricerca.prova_019.motore import Coppia, DURATE

QUI = Path(__file__).parent
G32 = PRINCIPALI + INCROCI + ["EURNOK", "EURSEK", "USDNOK", "USDSEK"]
ALTRE = [c for c in TUTTE if c not in G32]
GRUPPI = {"32": G32, "altre16": ALTRE, "emergenti": EMERGENTI, "tutte48": TUTTE}
CAL = calendario()


def una(nome):
    c = Coppia(nome); out = {}
    for v, n in DURATE.items():
        for doppia in (1, 2):
            ops, cam, conta = c.operazioni(n, float(doppia))
            out[v, doppia] = (ops, cam if doppia == 1 else None, conta)
    return nome, out


def limiti(ops, quota):
    """Ordine di ora e poi alfabetico; somma al massimo 5 volte, netto per valuta al massimo 2 volte."""
    aperte, prese, saltate, massimo = [], [], {"somma": 0, "valuta": 0}, 0.0
    for o in sorted(ops, key=lambda x: (x["entrata"], x["coppia"])):
        aperte = [a for a in aperte if a["uscita"] >= o["entrata"]]
        if (len(aperte) + 1) * quota > 5 + 1e-9: saltate["somma"] += 1; continue
        netto = {}
        for a in aperte + [o]:
            netto[a["coppia"][:3]] = netto.get(a["coppia"][:3], 0) + a["lato"] * quota
            netto[a["coppia"][3:]] = netto.get(a["coppia"][3:], 0) - a["lato"] * quota
        if any(abs(netto[k]) > 2 + 1e-9 for k in (o["coppia"][:3], o["coppia"][3:])): saltate["valuta"] += 1; continue
        aperte.append(o); prese.append(o); massimo = max(massimo, len(aperte) * quota)
    return prese, saltate, massimo


def serie(ops, quota, campo=None):
    x = np.zeros(len(CAL))
    for o in ops:
        for g, v in o["pezzi"]:
            x[min(CAL.searchsorted(g), len(CAL) - 1)] += quota * v
    return pd.Series(x, CAL.rename("giorno"), name="netto")


def dentro_il_giorno(ops, cammini, quota):
    g = np.concatenate([np.full(len(cammini[id(o)][0]), o["giorno"].value) for o in ops])
    t = np.concatenate([cammini[id(o)][0] for o in ops])
    d = np.concatenate([np.diff(cammini[id(o)][1].astype(float), prepend=0.0) for o in ops])
    z = pd.DataFrame({"g": g, "t": t, "d": d}).groupby(["g", "t"]).d.sum()
    cum = z.groupby(level=0).cumsum() * quota
    return float(cum.min()), str(pd.Timestamp(cum.idxmin()[0]).date())


def misure(ops, x, quota):
    if not ops: return {"operazioni": 0}
    a = pd.DataFrame([{k: o[k] for k in ("coppia", "lato", "come", "lordo", "differenza", "scarto", "notte", "notte_lira_alta", "netto")} for o in ops])
    anni = pd.Series([o["giorno"].year for o in ops])
    ore = pd.DatetimeIndex([o["entrata"] for o in ops]).tz_localize("UTC").tz_convert("America/New_York").hour
    tot = a.netto.sum()
    valute = {}
    for v in sorted({c[:3] for c in a.coppia} | {c[3:] for c in a.coppia}):
        s = a.netto[a.coppia.str.contains(v)].sum(); valute[v] = [int(a.coppia.str.contains(v).sum()), float(s * quota), float((tot - s) * quota)]
    giorni = {g: float(x.get(pd.Timestamp(g), 0.0)) for g in ("2016-10-07", "2019-01-03", "2024-08-05")}
    peggiore = x.idxmin(), float(x.min())
    return {"operazioni": len(a), "per_anno_operazioni": {int(k): int(v) for k, v in anni.value_counts().sort_index().items()},
            "in_guadagno_su_100": float((a.netto > 0).mean() * 100),
            "lordo_medio": float(a.lordo.mean()), "netto_medio": float(a.netto.mean()), "differenza_media": float(a.differenza.mean()),
            "scarto_medio": float(a.scarto.mean()), "lordo_medio_anno": {int(k): float(v) for k, v in a.lordo.groupby(anni).mean().items()},
            "netto_medio_anno": {int(k): float(v) for k, v in a.netto.groupby(anni).mean().items()},
            "differenza_conto": float(a.differenza.sum() * quota), "scarto_conto": float(a.scarto.sum() * quota), "lordo_conto": float(a.lordo.sum() * quota),
            "interessi_incassati": float(a.notte[a.notte > 0].sum() * quota), "interessi_pagati": float(a.notte[a.notte < 0].sum() * quota),
            "notti": int((a.notte != 0).sum()), "lira_alta": float(a.notte_lira_alta.sum() * quota),
            "uscite": {k: [int((a.come == k).sum()), float(a.netto[a.come == k].mean())] for k in ("obiettivo", "protezione", "fine")},
            "lato": {int(k): [int((a.lato == k).sum()), float(a.netto[a.lato == k].mean())] for k in (1, -1)},
            "ora_entrata": {int(k): [int((ore == k).sum()), float(a.netto[ore == k].mean()), float(a.lordo[ore == k].mean())] for k in sorted(set(ore))},
            "valute": valute, "giorni_segnati": giorni, "giorno_peggiore": [str(peggiore[0].date()), peggiore[1]]}


def main():
    t0 = time.time()
    with Pool(2) as p: tutto = dict(p.map(una, TUTTE, chunksize=1))
    esito = {}; coppie_righe = []; serie_sole = {}
    sh = {}
    for v in DURATE:                                              # coppia da sola: posizione 1 volta il conto
        for c in TUTTE:
            x = serie(tutto[c][v, 1][0], 1.0); sh[c, v] = sharpe(x.to_numpy()); serie_sole[c, v] = x
    tutti_sh = [sh[c, v] for v in DURATE for c in TUTTE]
    for v, n in DURATE.items():
        for c in TUTTE:
            ops, cam, conta = tutto[c][v, 1]; x = serie_sole[c, v]; e = esame(x, tutti_sh)
            e2 = serie(tutto[c][v, 2][0], 1.0)
            coppie_righe.append({"coppia": c, "versione": v, "ore": n, "gruppo32": c in G32, "operazioni": len(ops),
                "netto_totale_composto": float(np.prod(1 + x) - 1), "somma_netto": float(x.sum()), "rendimento_annuo": e["rendimento_annuo"],
                "discesa_max": e["discesa_max"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"], "probabilita": e["probabilita"],
                "lordo_medio": float(np.mean([o["lordo"] for o in ops])) if ops else 0.0, "netto_medio": float(np.mean([o["netto"] for o in ops])) if ops else 0.0,
                "differenza_conto": float(sum(o["differenza"] for o in ops)), "scarto_conto": float(sum(o["scarto"] for o in ops)),
                "interessi": float(sum(o["notte"] for o in ops)), "mesi_in_guadagno": e["mesi_in_guadagno"],
                "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])), "esame": ("passa" if e["passa"] else "no") if v == "A" else "",
                "netto_composto_diff_doppia": float(np.prod(1 + e2) - 1)})
    pd.DataFrame(coppie_righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")
    pd.DataFrame({c: serie_sole[c, "A"] for c in TUTTE}).to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8g")

    for nome, elenco in GRUPPI.items():
        res = {}
        for doppia in (1, 2):
            for v in DURATE:
                candidati = [o for c in elenco for o in tutto[c][v, doppia][0]]
                prese, saltate, leva = limiti(candidati, 0.25)
                res[v, doppia] = (prese, serie(prese, 0.25), saltate, leva)
        shg = [sharpe(res[v, 1][1].to_numpy()) for v in DURATE]
        shg2 = [sharpe(res[v, 2][1].to_numpy()) for v in DURATE]
        for v, n in DURATE.items():
            prese, x, saltate, leva = res[v, 1]
            cam = {id(o): k for c in elenco for o, k in zip(tutto[c][v, 1][0], tutto[c][v, 1][1])}
            e = esame(x, shg); e.update(misure(prese, x, 0.25)); e["saltate_limiti"] = saltate; e["leva_massima"] = leva
            e["peggiore_dentro_il_giorno"] = dentro_il_giorno(prese, cam, 0.25)
            e["conta"] = {k: int(sum(tutto[c][v, 1][2][k] for c in elenco)) for k in tutto[elenco[0]][v, 1][2]}
            p2, x2 = res[v, 2][0], res[v, 2][1]; e2 = esame(x2, shg2)
            e["doppia"] = {"operazioni": len(p2), "rendimento_annuo": e2["rendimento_annuo"], "scritta": e2["scritta"], "per_anno": e2["per_anno"],
                           "netto_medio": float(np.mean([o["netto"] for o in p2])), "lordo_medio": float(np.mean([o["lordo"] for o in p2]))}
            esito[f"{nome}_{v}"] = e
            if nome in ("32", "altre16", "tutte48"):
                x.to_csv(QUI / (f"serie_{v}.csv" if nome == "32" else f"serie_{nome}_{v}.csv"), float_format="%.8g")
            for o in prese: o["in_" + nome] = 1
    for v, n in DURATE.items():
        righe = [{**{k: o[k] for k in ("coppia", "lato", "segnale", "entrata", "uscita", "come", "lordo", "differenza", "scarto", "notte", "netto")},
                  "in_32": o.get("in_32", 0), "in_altre16": o.get("in_altre16", 0), "in_tutte48": o.get("in_tutte48", 0)} for c in TUTTE for o in tutto[c][v, 1][0]]
        pd.DataFrame(righe).sort_values(["entrata", "coppia"]).to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.6g")
    esito["conta_per_coppia"] = {f"{c}_{v}": tutto[c][v, 1][2] for c in TUTTE for v in DURATE}
    (QUI / "esami.json").write_text(json.dumps(esito, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    ora = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M")
    with open(QUI / "varianti.csv", "a") as f:
        for v, n in DURATE.items():
            for nome in GRUPPI:
                e = esito[f"{nome}_{v}"]
                f.write(f"{ora},{v},{n},{nome},{'passa' if e['passa'] else 'no'},sharpe {e['sharpe']:.3f}; t {e['t_robusto']:.2f}; probabilita {e['probabilita']:.3f}; annuo {e['rendimento_annuo']:.4f}\n")
            r = [x for x in coppie_righe if x["versione"] == v]
            f.write(f"{ora},{v},{n},48 coppie da sole,{sum(x['esame'] == 'passa' for x in r) if v == 'A' else ''},in guadagno {sum(x['netto_totale_composto'] > 0 for x in r)} su 48\n")
    print("fatto in", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
