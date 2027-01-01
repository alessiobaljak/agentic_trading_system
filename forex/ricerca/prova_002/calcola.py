"""Calcolo intero della prova 002: tre versioni, registro, serie, operazioni, conti accanto. python3 -m forex.ricerca.prova_002.calcola"""
import csv, json, subprocess, datetime as dt, traceback
from pathlib import Path
import numpy as np, pandas as pd
from forex.ricerca import esame
from forex.ricerca.vault import controlla_serie
from forex.ricerca.prova_002 import prova as P

QUI = Path(__file__).parent
COMMIT = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()

def registra(v, esito, **k):
    f = QUI / "varianti.csv"; campi = "ora_utc commit versione parametri esito operazioni rendimento_annuo discesa sharpe t_robusto probabilita nota".split()
    nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.DictWriter(h, campi, restval="")
        if nuovo: w.writeheader()
        n, s, d = P.VERSIONI[v]
        w.writerow(dict(ora_utc=dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M"), commit=COMMIT, versione=v, parametri=f"giorni={n} soglia={s} durata={d}", esito=esito, **k))

def gira(v, md=1.0, ms=1.0):
    ops, conte = [], {}
    for c in P.COPPIE:
        o, k = P.operazioni(c, v); ops += o; conte[c] = k
    serie, ops, leva, espo, fine = P.conto(ops, md, ms)
    controlla_serie(serie)
    return serie, ops, leva, espo, fine, conte

ris = {}
for v in P.VERSIONI:
    try: ris[v] = gira(v)
    except Exception as ex:
        registra(v, "errore", nota=str(ex)[:150]); raise
sh = [esame.sharpe(ris[v][0].values) for v in P.VERSIONI]
out = {}
for v, (serie, ops, leva, espo, fine, conte) in ris.items():
    e = esame.esame(serie, sh)
    registra(v, e["scritta"], operazioni=len(ops), rendimento_annuo=round(e["rendimento_annuo"], 5), discesa=round(e["discesa_max"], 5), sharpe=round(e["sharpe"], 3), t_robusto=round(e["t_robusto"], 3), probabilita=round(e["probabilita"], 3))
    serie.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10g")
    t = pd.DataFrame([dict(coppia=o["coppia"], lato=o["lato"], entrata_utc=o["in_t"], uscita_utc=o["out_t"], motivo=o["motivo"], lordo=o["gross"], differenza=o["diff"], scarto=o["scarto"],
        interessi_pagati=o["int_pag"], interessi_incassati=o["int_inc"], netto=o["netto"], contributo_conto=o["contr"]) for o in ops]).sort_values("entrata_utc")
    t.to_csv(QUI / f"operazioni_{v}.csv", index=False, float_format="%.8g")
    # costi in frazione del conto (somma): frazione dell'operazione per valore entrato / conto di quel momento
    E = 10000 * (1 + serie).cumprod().shift(1).fillna(1.0)
    peso = np.array([o["N"] / E.iat[o["i"]] for o in ops])
    voci = {k: float((np.array([o[k] for o in ops]) * peso).sum()) for k in ("gross", "diff", "scarto", "int_pag", "int_inc")}
    coppia = t.groupby("coppia").agg(operazioni=("netto", "size"), contributo=("contributo_conto", "sum"), medio=("netto", "mean"), peggiore=("netto", "min"), lordo_medio=("lordo", "mean"))
    valuta = {q: float(coppia.contributo[[c for c in coppia.index if q in (c[:3], c[3:])]].sum()) for q in "AUD NZD CAD EUR GBP CHF".split()}
    anni = {}
    for a, x in serie.groupby(serie.index.year):
        dentro = t[pd.to_datetime(t.entrata_utc).dt.year == a]
        anni[int(a)] = dict(rendimento=float((1 + x).prod() - 1), operazioni=len(dentro), per_coppia={c: float(0) for c in []})
    extra = {}
    for nome, md, ms in (("differenza doppia", 2, 1), ("differenza e scarto per 3", 3, 3), ("senza differenza e scarto", 0, 0)):
        s2 = gira(v, md, ms)[0]; e2 = esame.esame(s2, sh)
        extra[nome] = dict(rend=e2["rendimento_annuo"], t=e2["t_robusto"], p=e2["probabilita"], scritta=e2["scritta"], anni=e2["anni_in_perdita"])
    gio = {d: float(serie.get(pd.Timestamp(d), np.nan)) for d in "2016-06-24 2016-10-07 2019-01-03 2024-08-05".split()}
    pos_g = {d: [f"{o['coppia']} {o['lato']:+d}" for o in ops if P.giorno_scambio(o["in_t"]) <= pd.Timestamp(d) and (o["out_t"] is None or P.giorno_scambio(o["out_t"]) >= pd.Timestamp(d))] for d in gio}
    durate = [(o["u"] if o["u"] is not None else len(P.CAL) - 1) - o["i"] for o in ops]
    out[v] = dict(esame=e, n=len(ops), fine=fine, voci=voci, coppia=coppia.round(6).to_dict("index"), valuta=valuta, anni=anni, extra=extra, giorni_brutti=gio, posizioni=pos_g,
        peggior_giorno=(str(serie.idxmin().date()), float(serie.min())), peggiore_op=t.loc[t.netto.idxmin(), ["coppia", "lato", "entrata_utc", "uscita_utc", "netto"]].astype(str).to_dict(),
        leva_max=float(leva.max()), espo_max=espo.abs().max().to_dict(), motivi=t.motivo.value_counts().to_dict(), durata_media=float(np.mean(durate)), vinte=float((t.netto > 0).mean()), conte=conte,
        per_anno_coppia={str(a): {c: float(x.contributo_conto.sum()) for c, x in g.groupby("coppia")} for a, g in t.groupby(pd.to_datetime(t.uscita_utc).dt.year.fillna(2024))})
(QUI / "dettaglio.json").write_text(json.dumps(out, indent=1, default=str))
for v in out:
    e = out[v]["esame"]; print(v, out[v]["n"], f"rend {e['rendimento_annuo']:.4%} dd {e['discesa_max']:.3%} sh {e['sharpe']:.3f} t {e['t_robusto']:.2f} p {e['probabilita']:.3f} gg_eff {e['giorni_efficaci']}"); print("  ", e["scritta"]); print("  ", {a: round(x * 100, 2) for a, x in e["per_anno"].items()})
