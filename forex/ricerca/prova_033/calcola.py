"""Prova 033: calcolo intero (tre versioni e letture in più), file salvati, registro delle varianti in sola aggiunta."""
import datetime as dt
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
from forex.ricerca import esame as es
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_033 import motore as m

QUI, TMP = m.QUI, m.TMP
VERSIONI = {"A": dict(valute=m.NOVE, nfac=2, soglia=1.25), "B": dict(valute=m.NOVE, nfac=1, soglia=1.25), "C": dict(valute=m.NOVE, nfac=2, soglia=2.0)}
LETTURE = {"16": dict(valute=m.NOVE + m.ALTRE, nfac=2, soglia=1.25), "16_lira": dict(valute=m.NOVE + m.ALTRE, nfac=2, soglia=1.25, extra_lire=True)}
DATE = ["2016-10-07", "2019-01-03", "2024-08-05"]
COLONNE = ["lordo", "spese_prezzo", "notte_pagata", "notte_incassata", "netto"]


def registra(righe):
    f = QUI / "varianti.csv"
    commit = subprocess.run(["git", "log", "-1", "--format=%h"], capture_output=True, text=True).stdout.strip()
    d = pd.DataFrame(righe); d.insert(0, "ora_utc", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"))
    d.insert(1, "commit", commit); d.insert(2, "seme", 33)
    d.to_csv(f, mode="a", header=not f.exists(), index=False)


def uno(nome):
    k = {**VERSIONI, **LETTURE}[nome]
    r = m.gruppo(**k)
    doppia = m.gruppo(**k, molt=2.0)
    dentro = m.dentro_il_giorno(r)
    o = r["ops"]
    fuori = {"nome": nome, "serie": r["serie"], "righe": r["righe"], "per_coppia": r["per_coppia"], "ops": o, "doppia": doppia["serie"],
             "salti": r["salti"], "max_lordo": r["max_lordo"], "max_apertura": r["max_lordo_apertura"], "max_netta": r["max_netta"],
             "fine": r["fine"], "fine_doppia": doppia["fine"], "peggiore_dentro": float(dentro.min()), "giorno_peggiore": str(dentro.idxmin().date()),
             "date": {d: [float(r["serie"].get(pd.Timestamp(d), np.nan)), float(dentro.get(pd.Timestamp(d), np.nan))] for d in DATE}}
    return fuori


def una_coppia(c):
    s, o, salt = m.sola(c)
    d, _, _ = m.sola(c, molt=2.0)
    return c, s, o, salt, d


def riassunto(serie, sharpe_versioni):
    e = es.esame(serie, sharpe_versioni)
    return {k: e[k] for k in ("scritta", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "per_anno", "anni_in_perdita", "mesi_in_guadagno", "giorni_efficaci")} | {
        "netto_totale": float((1 + serie).prod() - 1), "somma_giorni": float(serie.sum())}


def main():
    nomi = list(VERSIONI) + list(LETTURE)
    with ProcessPoolExecutor(2) as p:
        R = {x["nome"]: x for x in p.map(uno, nomi)}
        C = list(p.map(una_coppia, TUTTE))
    sh3 = [es.sharpe(R[v]["serie"]) for v in VERSIONI]
    paniere = pd.concat([s for _, s, _, _, _ in C], axis=1).mean(axis=1)
    paniere_d = pd.concat([d for _, _, _, _, d in C], axis=1).mean(axis=1)
    sh48 = [es.sharpe(s) for _, s, _, _, _ in C]
    out, registro = {}, []
    for n in nomi + ["paniere_48"]:
        if n == "paniere_48":
            serie, doppia = paniere, paniere_d
        else:
            serie, doppia = R[n]["serie"], R[n]["doppia"]
        prove = sh3 if n in VERSIONI else sh3 + [es.sharpe(serie)]
        a = riassunto(serie, prove)
        a["doppia"] = riassunto(doppia, prove)
        if n != "paniere_48":
            r = R[n]; o = r["ops"]; righe = r["righe"]
            a.update({k: r[k] for k in ("salti", "max_lordo", "max_apertura", "max_netta", "fine", "fine_doppia", "peggiore_dentro", "giorno_peggiore", "date")})
            a["operazioni"] = len(o); a["operazioni_per_anno"] = o.groupby(o["aperta_utc"].dt.year).size().to_dict()
            a["medie"] = o[COLONNE].mean().to_dict(); a["giorni_medi"] = float(o["giorni"].mean()); a["giorni_mediani"] = float(o["giorni"].median())
            a["motivi_uscita"] = o["motivo"].value_counts().to_dict(); a["lati_valuta"] = o.assign(v=np.where(o["coppia"].str.startswith("USD"), -o["lato"], o["lato"])).groupby("v")["netto"].agg(["size", "mean"]).to_dict("index")
            a["per_valuta_dollari"] = o.groupby("valuta")["netto_dollari"].sum().round(1).to_dict()
            a["per_valuta_ops"] = o.groupby("valuta").size().to_dict()
            a["per_coppia_frazione"] = r["per_coppia"].sum().round(5).to_dict()
            a["annuo"] = {k: float(righe[k].sum() / (len(righe) / 260)) for k in ("netto", "spese_prezzo", "notte_pagata", "notte_incassata")}
            a["per_anno_dettaglio"] = righe.groupby(righe.index.year)[["netto", "spese_prezzo", "notte_pagata", "notte_incassata"]].sum().round(5).to_dict("index")
        out[n] = a
        registro.append({"versione": n, "tipo": "versione" if n in VERSIONI else "lettura", "sharpe": round(a["sharpe"], 4), "t_robusto": round(a["t_robusto"], 3),
                         "probabilita": round(a["probabilita"], 3), "rendimento_annuo": round(a["rendimento_annuo"], 5), "discesa_max": round(a["discesa_max"], 5),
                         "netto_totale": round(a["netto_totale"], 5), "esito": a["scritta"]})
        if n in VERSIONI:
            serie.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{n}.csv", float_format="%.8f")
            R[n]["ops"][["aperta_utc", "chiusa_utc", "coppia", "lato", "giorni", "motivo"] + COLONNE].to_csv(QUI / f"operazioni_{n}.csv.gz", index=False, float_format="%.7f")
        elif n in LETTURE or n == "paniere_48":
            serie.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{n}.csv", float_format="%.8f")
    R["A"]["per_coppia"].rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8f")
    tab = []
    for c, s, o, salt, d in C:
        a = riassunto(s, sh48); b = riassunto(d, sh48)
        tab.append({"coppia": c, "netto_totale": a["netto_totale"], "rendimento_annuo": a["rendimento_annuo"], "discesa_max": a["discesa_max"], "sharpe": a["sharpe"],
                    "t_robusto": a["t_robusto"], "probabilita": a["probabilita"], "anni_in_perdita": len(a["anni_in_perdita"]), "mesi_in_guadagno": a["mesi_in_guadagno"],
                    "operazioni": len(o), "lordo_medio": o["lordo"].mean(), "spese_medie": o["spese_prezzo"].mean(), "notte_pagata_media": o["notte_pagata"].mean(),
                    "notte_incassata_media": o["notte_incassata"].mean(), "netto_medio": o["netto"].mean(), "aperture_saltate": salt,
                    "netto_differenza_doppia": b["netto_totale"], "esito": a["scritta"]})
        registro.append({"versione": c, "tipo": "coppia_sola", "sharpe": round(a["sharpe"], 4), "t_robusto": round(a["t_robusto"], 3), "probabilita": round(a["probabilita"], 3),
                         "rendimento_annuo": round(a["rendimento_annuo"], 5), "discesa_max": round(a["discesa_max"], 5), "netto_totale": round(a["netto_totale"], 5), "esito": a["scritta"]})
    pd.DataFrame(tab).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    registra(registro)
    (TMP / "riassunto.json").write_text(json.dumps(out, indent=1, default=str))
    for n, a in out.items():
        print(n, f"annuo {a['rendimento_annuo']*100:.2f}% sh {a['sharpe']:.2f} t {a['t_robusto']:.2f} p {a['probabilita']:.2f} disc {a['discesa_max']*100:.1f}% mesi {a['mesi_in_guadagno']:.0f} doppia {a['doppia']['netto_totale']*100:.1f}% netto {a['netto_totale']*100:.1f}%")


if __name__ == "__main__":
    main()
