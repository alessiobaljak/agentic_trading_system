"""Prova 039, secondo passo: i conti di gruppo e per coppia, le serie, l'esame e le tabelle.

python3 -m forex.ricerca.prova_039.conto"""
from __future__ import annotations
import json
import sys
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE
from forex.ricerca.esame import esame, sharpe
from forex.ricerca.prova_039 import prova_039 as p

QUI, CASA = p.QUI, p.CASA


def main() -> None:
    cal = dati.calendario()
    np.savez(CASA / "cambi.npz", **p.cambi(cal))
    tutto = pd.concat([pd.read_pickle(CASA / f"casi_{c}.pkl") for c in TUTTE], ignore_index=True)
    tutto["riga"] = np.arange(len(tutto))
    conti, rifiuti = {}, {}
    for versione in p.VERSIONI:
        for molt in p.COSTI:
            base = tutto[(tutto["versione"] == ("B" if versione == "B" else "A")) & (tutto["molt"] == molt)]
            if versione == "C":
                base = base[base["concorde"]]
            for nome, coppie in (("principale", p.GRUPPO), ("secondo", p.SECONDO)):
                conti[versione, molt, nome], rifiuti[versione, molt, nome] = p.conto_coppie(base, coppie, p.TETTO)
            pezzi = [p.conto_coppie(base, [c], None)[0] for c in TUTTE]
            conti[versione, molt, "sole"] = pd.concat(pezzi, ignore_index=True)
    usate = np.unique(np.concatenate([v["riga"].to_numpy() for v in conti.values()]))
    for c, g in tutto.loc[usate].groupby("coppia"):
        g.to_pickle(CASA / f"presi_{c}.pkl")
    with Pool(2) as pool:
        percorsi = pd.concat(pool.map(p.percorsi, TUTTE), ignore_index=True).set_index("riga")
    for chiave, v in conti.items():
        conti[chiave] = percorsi.loc[v["riga"]].reset_index()
    pd.to_pickle({"conti": conti, "rifiuti": rifiuti}, CASA / "conti.pkl")
    tutto[["versione", "molt", "coppia", "stato", "fine", "concorde"]].to_pickle(CASA / "stati.pkl")


def misure(x: pd.Series, e: dict, ops: pd.DataFrame, quota: float) -> dict:
    anni = len(x) / 260
    senza = x[x.index.year != 2023]
    giorno = lambda g: float(x.get(pd.Timestamp(g), np.nan))
    n = len(ops)
    return {"operazioni": n, "operazioni_anno": n / anni, "rendimento_annuo": e["rendimento_annuo"], "discesa": e["discesa_max"], "sharpe": e["sharpe"],
            "t": e["t_robusto"], "probabilita": e["probabilita"], "mesi_in_guadagno": e["mesi_in_guadagno"], "passa": e["passa"], "scritta": e["scritta"],
            "per_anno": e["per_anno"], "somma_netta": float(x.sum()), "media_lorda_op": float(ops["lordo_cambio"].mean()) if n else 0.0,
            "media_netta_op": float((ops["netto_cambio"] + ops["notte_incassata"] + ops["notte_pagata"]).mean()) if n else 0.0,
            "differenza_media_op": float(ops["differenza"].mean()) if n else 0.0,
            "differenza_anno": float(quota * ops["differenza"].sum() / anni), "scarto_anno": float(quota * (ops["lordo_cambio"] - ops["netto_cambio"] - ops["differenza"]).sum() / anni),
            "notte_pagata_anno": float(quota * ops["notte_pagata"].sum() / anni), "notte_incassata_anno": float(quota * ops["notte_incassata"].sum() / anni),
            "lordo_anno": float(quota * ops["lordo_cambio"].sum() / anni),
            "esiti": {k: float(v) for k, v in ops["esito"].value_counts(normalize=True).items()},
            "media_per_esito": {k: float(v) for k, v in ops.groupby("esito")["netto_cambio"].mean().items()},
            "per_lato": {int(k): float(quota * v) for k, v in (ops["netto_cambio"] + ops["notte_incassata"] + ops["notte_pagata"]).groupby(ops["lato"]).sum().items()},
            "sharpe_senza_2023": sharpe(senza), "somma_senza_2023": float(senza.sum()),
            "rendimento_senza_2023": float(np.prod(1 + senza.to_numpy()) ** (260 / len(senza)) - 1),
            "2016-10-07": giorno("2016-10-07"), "2019-01-03": giorno("2019-01-03"), "2024-08-05": giorno("2024-08-05")}


def valute(ops: pd.DataFrame, quota: float) -> dict:
    v = quota * (ops["netto_cambio"] + ops["notte_incassata"] + ops["notte_pagata"])
    return {x: float(v[ops["coppia"].str.contains(x)].sum()) for x in sorted({c[:3] for c in ops["coppia"]} | {c[3:] for c in ops["coppia"]})}


def registra(righe: list) -> None:
    f = QUI / "varianti.csv"
    ora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    pd.DataFrame([{"quando": ora, **r} for r in righe]).to_csv(f, mode="a", header=not f.exists(), index=False)


def tabelle() -> None:
    cal = dati.calendario()
    salvati = pd.read_pickle(CASA / "conti.pkl")
    conti, rifiuti = salvati["conti"], salvati["rifiuti"]
    stati = pd.read_pickle(CASA / "stati.pkl")
    ris, righe_var = {}, []
    serie = {k: p.serie_di(v, cal, p.QUOTA) for k, v in conti.items() if k[2] != "sole"}
    for molt in p.COSTI:
        for nome in ("principale", "secondo"):
            shs = [sharpe(serie[v, molt, nome]) for v in p.VERSIONI]
            for v in p.VERSIONI:
                ops, x = conti[v, molt, nome], serie[v, molt, nome]
                m = misure(x, esame(x, shs), ops, p.QUOTA)
                m["rifiutati_dal_tetto"] = rifiuti[v, molt, nome]
                m["valute"] = valute(ops, p.QUOTA)
                m["valuta_massima"] = p.esposizione(ops, p.QUOTA)
                if molt == 1:
                    m["dentro_il_giorno"] = p.dentro_il_giorno(ops, p.QUOTA)
                if nome == "secondo":
                    y = p.serie_di(ops, cal, p.QUOTA, lira=True)
                    e = esame(y, shs)
                    m["con_lira"] = {"rendimento_annuo": e["rendimento_annuo"], "scritta": e["scritta"]}
                ris[f"{v}|{molt}|{nome}"] = m
    serie_sole, per = {}, []
    for v in p.VERSIONI:
        for molt in p.COSTI:
            g = dict(tuple(conti[v, molt, "sole"].groupby("coppia")))
            vuoto = conti[v, molt, "sole"].iloc[:0]
            s = {c: p.serie_di(g.get(c, vuoto), cal, 1.0) for c in TUTTE}
            shs = [sharpe(s[c]) for c in TUTTE]
            for c in TUTTE:
                ops = g.get(c, vuoto)
                e = esame(s[c], shs)
                m = misure(s[c], e, ops, 1.0)
                per.append({"versione": v, "differenza_per": molt, "coppia": c, "gruppo": "principale" if c in p.GRUPPO else "secondo",
                            **{k: m[k] for k in ("operazioni", "rendimento_annuo", "discesa", "sharpe", "t", "probabilita", "mesi_in_guadagno", "media_lorda_op",
                                                 "media_netta_op", "differenza_anno", "scarto_anno", "notte_pagata_anno", "notte_incassata_anno", "somma_netta")},
                            "anni_in_perdita": len(e["anni_in_perdita"]), "passa": e["passa"]})
            if molt == 1:
                serie_sole[v] = pd.DataFrame(s)
    pd.DataFrame(per).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")
    serie_sole["A"].rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8g")
    for v in p.VERSIONI:
        serie[v, 1, "principale"].rename_axis("giorno").rename("netto").to_csv(QUI / f"serie_{v}.csv", float_format="%.8g")
        ops = pd.concat([conti[v, 1, "principale"].assign(gruppo="principale"), conti[v, 1, "secondo"].assign(gruppo="secondo")])
        ora = lambda m: pd.DatetimeIndex(np.asarray(m, dtype="datetime64[m]")).strftime("%Y-%m-%d %H:%M")
        pd.DataFrame({"entrata_utc": ora(ops["entrata"]), "uscita_utc": ora(ops["uscita"]), "coppia": ops["coppia"].to_numpy(), "gruppo": ops["gruppo"].to_numpy(),
                      "lato": ops["lato"].to_numpy(), "esito": ops["esito"].to_numpy(), "prima_delle_spese": ops["lordo_cambio"].to_numpy(),
                      "netto_prezzo": ops["netto_cambio"].to_numpy(), "differenza": ops["differenza"].to_numpy(),
                      "notte_incassata": ops["notte_incassata"].to_numpy(), "notte_pagata": ops["notte_pagata"].to_numpy()}
                     ).sort_values(["entrata_utc", "coppia"]).to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.7g")
    for chiave, m in ris.items():
        v, molt, nome = chiave.split("|")
        righe_var.append({"versione": v, "differenza_per": molt, "gruppo": nome, "stato": "eseguita",
                          **{k: m[k] for k in ("operazioni", "rendimento_annuo", "discesa", "sharpe", "t", "probabilita", "passa")}})
    registra(righe_var)
    stati["anno"] = pd.DatetimeIndex(np.asarray(stati["fine"], dtype="datetime64[m]")).year
    base = stati[stati["molt"] == 1]
    ris["segnali"] = {v: base[base["versione"] == v]["stato"].value_counts().to_dict() for v in ("A", "B")}
    ris["segnali_mediana_anno_A"] = float(base[base["versione"] == "A"].groupby(["coppia", "anno"]).size().median())
    ris["segnali_mediana_anno_B"] = float(base[base["versione"] == "B"].groupby(["coppia", "anno"]).size().median())
    ris["senza_prezzo_per_anno_A"] = {int(k): int(n) for k, n in base[(base["versione"] == "A") & (base["stato"] == "senza prezzo")].groupby("anno").size().items()}
    (CASA / "risultati.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False, default=float), encoding="utf-8")


if __name__ == "__main__":
    if "tabelle" not in sys.argv:
        main()
    tabelle()
