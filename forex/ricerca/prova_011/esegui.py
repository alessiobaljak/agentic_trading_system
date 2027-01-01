"""Prova 011: esegue le versioni di REGOLE.md e salva serie, operazioni e tabelle."""
import csv, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import esame
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_011 import motore

QUI = Path(__file__).parent
EXTRA = QUI.parents[0] / "dati" / "p011"
G28 = PRINCIPALI + INCROCI
G20 = [c for c in TUTTE if c not in G28]
ANNI = 9


def registra(versione, gruppo, stato, **k):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    col = ["ora_utc", "versione", "gruppo", "stato", "operazioni", "rendimento_annuo", "discesa_max", "sharpe", "t_robusto", "probabilita", "esito"]
    with f.open("a", newline="") as h:
        w = csv.DictWriter(h, col)
        if nuovo: w.writeheader()
        w.writerow(dict(ora_utc=time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), versione=versione, gruppo=gruppo, stato=stato, **k))


def riga(e, ops):
    return dict(operazioni=len(ops), rendimento_annuo=round(e["rendimento_annuo"], 6), discesa_max=round(e["discesa_max"], 6), sharpe=round(e["sharpe"], 4),
                t_robusto=round(e["t_robusto"], 3), probabilita=round(e["probabilita"], 4), esito=e["scritta"])


def misure(ops, quota, s):
    v = dict(operazioni=len(ops), per_anno_op=len(ops) / ANNI, medio_lordo=ops.lordo.mean(), medio_netto=ops.netto.mean(), medio_spesa=ops.spesa.mean(),
             riuscite=(ops.netto > 0).mean(), riuscite_lorde=(ops.lordo > 0).mean(), esiti=ops.motivo.value_counts(normalize=True).to_dict(),
             netto_per_esito=ops.groupby("motivo").netto.mean().to_dict(),
             spese_conto_anno=quota * ops.spesa.sum() / ANNI, notte_pagata=quota * ops.interessi.clip(upper=0).sum(), notte_incassata=quota * ops.interessi.clip(lower=0).sum(),
             notti=int(ops.notti.sum()), notti_venduto_lire=int(ops.notti[ops.coppia.str.endswith("TRY") & (ops.lato == -1)].sum()),
             per3=int(ops.per3.sum()), protezioni_saltate=int(ops.saltata_oltre.sum()))
    ob, pr = (ops.motivo == "obiettivo").sum(), (ops.motivo == "protezione").sum(); v["obiettivo_su_chiusi"] = ob / (ob + pr)
    per_c = (ops.groupby("coppia").netto.sum() * quota).sort_values(); v["coppie_in_guadagno"] = int((per_c > 0).sum())
    v["per_coppia_somma"] = per_c.to_dict()
    val = {x: per_c[[x in (c[:3], c[3:]) for c in per_c.index]].sum() for x in sorted({y for c in per_c.index for y in (c[:3], c[3:])})}
    v["per_valuta"] = val; v["somma_netto"] = float(per_c.sum())
    v["giorni_speciali"] = {g: float(s.get(pd.Timestamp(g), np.nan)) for g in ("2016-10-07", "2019-01-03", "2024-08-05")}
    v["per_anno_operazioni"] = ops.groupby(pd.DatetimeIndex(ops.giorno).year).size().to_dict()
    v["per_anno_lordo_medio"] = ops.groupby(pd.DatetimeIndex(ops.giorno).year).lordo.mean().to_dict()
    v["per_anno_netto_medio"] = ops.groupby(pd.DatetimeIndex(ops.giorno).year).netto.mean().to_dict()
    v["per_anno_riuscite"] = (ops.netto > 0).groupby(pd.DatetimeIndex(ops.giorno).year).mean().to_dict()
    return v


def salva_ops(ops, nome):
    o = ops[["entrata", "uscita", "coppia", "lato", "motivo", "lordo", "netto"]].copy()
    o[["lordo", "netto"]] = o[["lordo", "netto"]].round(7)
    o.sort_values(["entrata", "coppia"]).to_csv(QUI / f"operazioni_{nome}.csv.gz", index=False, date_format="%Y-%m-%d %H:%M")


def main():
    EXTRA.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as ex: D = dict(zip(TUTTE, ex.map(motore.carica, TUTTE)))
    out = {"salti_dati": {c: D[c]["conta"] for c in TUTTE}}
    gruppi = [("A", "28", G28, "A", 1.0), ("B", "28", G28, "B", 1.0), ("C", "28", G28, "C", 1.0), ("A_doppia", "28 (accanto)", G28, "A", 2.0), ("A20", "altre 20", G20, "A", 1.0)]
    ris = {}
    for nome, gruppo, coppie, versione, fattore in gruppi:
        registra(nome, gruppo, "avviata")
        try:
            ops, conta = motore.simula(D, coppie, versione, True, fattore)
            s = motore.serie(ops, 0.3); ris[nome] = (ops, conta, s)
        except Exception as e:
            registra(nome, gruppo, "errore", esito=repr(e)); raise
        s.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{nome}.csv", float_format="%.8f")
        salva_ops(ops, nome)
    sh = [esame.sharpe(ris[v][2].values) for v in ("A", "B", "C")]
    for nome, gruppo, *_ in gruppi:
        ops, conta, s = ris[nome]
        lista = [esame.sharpe(s.values)] if nome == "A20" else ([esame.sharpe(s.values), sh[1], sh[2]] if nome == "A_doppia" else sh)
        e = esame.esame(s, lista)
        out[nome] = dict(esame=e, conta=conta, **misure(ops, 0.3, s))
        registra(nome, gruppo, "completata", **riga(e, ops))
    # ogni coppia da sola
    registra("A", "ogni coppia da sola (48)", "avviata")
    sole = {c: motore.simula(D, [c], "A", tetti=False)[0] for c in TUTTE}
    S = pd.DataFrame({c: motore.serie(sole[c], 1.0) for c in TUTTE})
    S.rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8f")
    salva_ops(pd.concat(sole.values()), "A_coppie")
    shc = [esame.sharpe(S[c].values) for c in TUTTE]
    righe = []
    for c in TUTTE:
        o = sole[c]; e = esame.esame(S[c], shc); n = len(o)
        righe.append(dict(coppia=c, gruppo="28" if c in G28 else "20", operazioni=n, medio_prima_spese=o.lordo.mean() if n else np.nan,
                          medio_dopo_spese=o.netto.mean() if n else np.nan, quota_riuscita=(o.netto > 0).mean() if n else np.nan,
                          rendimento_annuo=e["rendimento_annuo"], discesa_max=e["discesa_max"], sharpe=e["sharpe"], anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])),
                          t=e["t_robusto"], probabilita=e["probabilita"], esame="passa" if e["passa"] else "no"))
    pc = pd.DataFrame(righe); pc.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    registra("A", "ogni coppia da sola (48)", "completata", operazioni=int(pc.operazioni.sum()), esito=f"coppie che passano: {(pc.esame == 'passa').sum()} su 48")
    (EXTRA / "riepilogo.json").write_text(json.dumps(out, indent=1, default=float, ensure_ascii=False))
    print("fatto")


if __name__ == "__main__":
    main()
