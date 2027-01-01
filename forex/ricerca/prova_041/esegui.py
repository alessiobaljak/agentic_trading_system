"""Prova 041: calcolo intero delle tre versioni. Scrive serie, operazioni, misure e il registro delle varianti."""
from __future__ import annotations
import json, sys, traceback
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame as es, vault
from forex.ricerca.coppie import TUTTE, LEGATE
from forex.ricerca.prova_041 import motore as mo

QUI = Path(__file__).parent
GIORNI_NOTI = ("2016-10-07", "2019-01-03", "2024-08-05")


def registra(versione, cosa, stato, nota=""):
    f = QUI / "varianti.csv"
    if not f.exists():
        f.write_text("ora_utc,versione,candela_ore,lettura,stato,nota\n")
    with f.open("a") as h:
        h.write(f"{pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%M:%S')},{versione},{mo.VERSIONI[versione]},{cosa},{stato},{nota}\n")


def misure(r, quota=0.25):
    op = pd.DataFrame([{k: o[k] for k in ("c", "lato", "motivo", "ti", "tx", "lordo", "dif", "scarto", "interessi", "int_pos", "netto", "totale", "ritardo", "notizia", "N")} for o in r["op"]])
    op["anno"] = pd.to_datetime(op.ti, unit="m").dt.year
    x = r["serie"]
    out = dict(operazioni=len(op), operazioni_anno=len(op) / 9, ops_per_anno=op.groupby("anno").size().to_dict(),
               lordo_medio=op.lordo.mean(), spesa_media=(op.lordo - op.netto).mean(), dif_media=op.dif.mean(), scarto_medio=op.scarto.mean(),
               interesse_medio=op.interessi.mean(), netto_medio=op.totale.mean(), in_guadagno=float((op.totale > 0).mean()),
               motivi=op.motivo.value_counts().to_dict(), saltate=r["saltate"], max_lordo=r["max_lordo"], max_valuta=r["max_valuta"],
               per_valuta_max=r["per_valuta"], leva_max_fine_giorno=r["leva_max_fine_giorno"],
               ritardi_uscita=int((op.ritardo > 30).sum()), ritardi_oltre_un_giorno=int((op.ritardo > 1440).sum()), entrate_in_notizia=float(op.notizia.mean()),
               durata_ore_mediana=float((op.tx - op.ti).median() / 60))
    anni = 9
    out["punti_anno"] = dict(lordo=quota * op.lordo.sum() / anni, differenza=quota * op.dif.sum() / anni, scarto=quota * op.scarto.sum() / anni,
                             interessi_incassati=quota * op.int_pos.sum() / anni, interessi_pagati=quota * (op.interessi - op.int_pos).sum() / anni,
                             netto=quota * op.totale.sum() / anni)
    out["lati"] = {("acquisti" if l == 1 else "vendite"): dict(n=len(g), lordo_medio=g.lordo.mean(), netto_medio=g.totale.mean(), punti=quota * g.totale.sum(),
                   per_anno=(quota * g.groupby("anno").totale.sum()).to_dict()) for l, g in op.groupby("lato")}
    cop = quota * op.groupby("c").totale.sum()
    val = {}
    for c, v in cop.items():
        for k in (c[:3], c[3:]):
            val[k] = val.get(k, 0) + v / 2
    out["coppie_punti"] = cop.to_dict()
    out["valute_punti"] = val
    out["giorni_noti"] = {g: dict(chiusura=float(x.get(pd.Timestamp(g), np.nan)), dentro=None if r["dentro"] is None else float(r["dentro"].get(pd.Timestamp(g)))) for g in GIORNI_NOTI}
    if r["dentro"] is not None:
        out["dentro_peggiore"] = [str(r["dentro"].idxmin().date()), float(r["dentro"].min())]
    out["chiusura_peggiore"] = [str(x.idxmin().date()), float(x.min())]
    return out


def main():
    cal = dati.calendario()
    M = mo.Mercato(TUTTE, range(2015, 2025), cal, "2016-01-01", "2024-12-31")
    ris = {"versioni": {}, "candele": {}}
    serie28, serie48, singole, esiti_singole = {}, {}, {}, {}
    for v, ore in mo.VERSIONI.items():
        registra(v, "28 48 coppie-sole doppia lira", "avvio")
        try:
            c28 = [M.coppie[c].candele[ore] for c in mo.G28]
            ris["candele"][v] = dict(non_valide_28=1 - sum(a["valide"] for a in c28) / sum(a["tutte"] for a in c28))
            r = mo.conto(M, ore, mo.G28, minuto=True)
            serie28[v] = r["serie"]
            vault.controlla_serie(r["serie"])
            r["serie"].rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10g")
            pd.DataFrame([dict(coppia=o["c"], lato=o["lato"], entrata_utc=pd.Timestamp(o["ti"], unit="m"), uscita_utc=pd.Timestamp(o["tx"], unit="m"),
                               motivo=o["motivo"], lordo=o["lordo"], spesa_prezzo=o["lordo"] - o["netto"], interessi=o["interessi"], netto=o["totale"]) for o in r["op"]]
                         ).to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8g")
            mis = {"28": misure(r)}
            r48 = mo.conto(M, ore, TUTTE, minuto=True)
            serie48[v] = r48["serie"]
            mis["48"] = misure(r48)
            rd = mo.conto(M, ore, mo.G28, molt=2.0)
            mis["doppia"] = dict(serie=rd["serie"])
            rl = mo.conto(M, ore, TUTTE, lira=0.20)
            mis["lira"] = dict(serie=rl["serie"])
            for c in TUTTE:
                rs = mo.conto(M, ore, [c], quota=1.0)
                singole[c, v] = rs["serie"]
                o = rs["op"]
                esiti_singole[c, v] = dict(n=len(o), lordo=float(np.mean([a["lordo"] for a in o])), netto=float(np.mean([a["totale"] for a in o])),
                                           saltate=sum(rs["saltate"].values()))
            ris["versioni"][v] = mis
            registra(v, "28 48 coppie-sole doppia lira", "finita")
        except Exception as e:
            registra(v, "28 48 coppie-sole doppia lira", "errore", type(e).__name__)
            traceback.print_exc()
            sys.exit(1)
        print("fatta", v, flush=True)
    sh28 = [es.sharpe(serie28[v]) for v in mo.VERSIONI]
    sh48 = [es.sharpe(serie48[v]) for v in mo.VERSIONI]
    shc = [es.sharpe(s) for s in singole.values()]
    for v in mo.VERSIONI:
        mis = ris["versioni"][v]
        mis["28"]["esame"] = es.esame(serie28[v], sh28)
        mis["48"]["esame"] = es.esame(serie48[v], sh48)
        mis["doppia"] = es.esame(mis["doppia"]["serie"], sh28)
        mis["lira"] = es.esame(mis["lira"]["serie"], sh48)
    righe = []
    for (c, v), s in singole.items():
        e = es.esame(s, shc)
        righe.append(dict(coppia=c, versione=v, legata=int(c in LEGATE), sharpe=e["sharpe"], rendimento_annuo=e["rendimento_annuo"], discesa=e["discesa_max"],
                          t=e["t_robusto"], probabilita=e["probabilita"], passa=int(e["passa"]), anni_in_perdita=len(e["anni_in_perdita"]), mesi=e["mesi_in_guadagno"],
                          operazioni=esiti_singole[c, v]["n"], lordo_medio=esiti_singole[c, v]["lordo"], netto_medio=esiti_singole[c, v]["netto"],
                          punti_nel_gruppo_28=ris["versioni"][v]["28"]["coppie_punti"].get(c), punti_nel_gruppo_48=ris["versioni"][v]["48"]["coppie_punti"].get(c)))
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")
    pd.DataFrame({c: singole[c, "A"] for c in TUTTE}).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8g")
    ris["sharpe"] = dict(g28=sh28, g48=sh48)
    (QUI / "misure.json").write_text(json.dumps(ris, indent=1, default=float) + "\n")
    for v in mo.VERSIONI:
        e = ris["versioni"][v]["28"]["esame"]
        print(v, e["scritta"], "| sh", round(e["sharpe"], 2), "rend", round(e["rendimento_annuo"], 4), "disc", round(e["discesa_max"], 4), "ops", ris["versioni"][v]["28"]["operazioni"])


if __name__ == "__main__":
    main()
