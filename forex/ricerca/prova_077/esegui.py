"""Prova 077: calcolo intero. python3 -m forex.ricerca.prova_077.esegui
Scrive serie, operazioni, per_coppia.csv, esiti.json e aggiunge righe a varianti.csv (sola aggiunta)."""
from __future__ import annotations
import csv, gc, json, subprocess, time
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import esame as es
from forex.ricerca.coppie import INCROCI, PRINCIPALI, TUTTE
from forex.ricerca.prova_077 import finestre as f, motore as m

QUI = Path(__file__).parent
ANNI = len(f.CAL) / es.GIORNI


def registra(**r):
    p = QUI / "varianti.csv"; campi = "quando_utc commit versione tipo operazioni sharpe rendimento_annuo t_robusto probabilita esito".split()
    nuovo = not p.exists()
    with p.open("a", newline="") as h:
        w = csv.DictWriter(h, campi)
        if nuovo: w.writeheader()
        w.writerow(dict(quando_utc=time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
                        commit=subprocess.run(["git", "log", "-1", "--format=%h"], capture_output=True, text=True, cwd=QUI).stdout.strip(), **r))


def copia(per):
    return {c: [dict(o) for o in v] for c, v in per.items()}


def prezzate(per, **k):
    return [o for c in sorted(per) for o in m.prezza(per[c], **k)]


def misure(x, ops, versioni):
    r = es.esame(x, versioni)
    r["sharpe_versioni"] = versioni
    r["operazioni"] = len(ops)
    r["somma_annua"] = float(x.sum() / ANNI)
    return r


def spese_e_interessi(ops):
    """Tutto in frazione del conto l'anno (media sui nove anni), pesato per il valore di ogni operazione."""
    w = np.array([o["N"] / o["conto"] for o in ops])
    v = {k: np.array([o[k] for o in ops]) for k in ("lordo", "differenza", "scarto", "interessi", "margine", "netto")}
    return {"prezzo_lordo": float((w * v["lordo"]).sum() / ANNI), "differenza": float((w * v["differenza"]).sum() / ANNI),
            "scarto": float((w * v["scarto"]).sum() / ANNI), "interessi_incassati": float((w * np.maximum(v["interessi"], 0)).sum() / ANNI),
            "interessi_pagati": float((w * np.minimum(v["interessi"], 0)).sum() / ANNI), "margine": float((w * v["margine"]).sum() / ANNI),
            "netto": float((w * v["netto"]).sum() / ANNI)}


def per_finestra(ops):
    d = pd.DataFrame([{k: o[k] for k in ("entra", "lordo", "differenza", "scarto", "interessi", "margine", "netto")} | {"w": o["N"] / o["conto"]} for o in ops])
    d["prima"] = d.lordo + d.interessi
    # una finestra = le operazioni aperte nello stesso istante
    g = d.assign(a=d.prima * d.w, b=d.netto * d.w, c=d.lordo * d.w).groupby("entra")[["a", "b", "c"]].sum()
    return {"finestre": int(len(g)), "per_finestra_prezzo": float(g.c.mean()), "per_finestra_prima": float(g.a.mean()), "per_finestra_dopo": float(g.b.mean()),
            "finestre_in_guadagno": float((g.b > 0).mean()), "per_operazione_prezzo": float(d.lordo.mean()), "per_operazione_prima": float(d.prima.mean()),
            "per_operazione_dopo": float(d.netto.mean())}


def salva_operazioni(ops, nome):
    pd.DataFrame([{"entra_utc": o["te"], "esce_utc": o["tx"], "coppia": o["coppia"], "lato": o["lato"], "valuta_comprata_o_venduta": o["valuta"],
                   "quota_del_conto": round(o["N"] / o["conto"], 6), "notti": o["notti"], "annuncio_vicino": o["forte"],
                   **{k: float(f"{o[k]:.9g}") for k in ("lordo", "differenza", "scarto", "interessi", "margine", "netto")}} for o in ops]).to_csv(QUI / nome, index=False)


def main():
    registra(versione="avvio del calcolo", tipo="nota")
    gruppi = {q: f.intenzioni(f.passi(q), f.gruppo) for q in ("A", "B", "fuori", "sempre")}
    passi_a = f.passi("A")
    sole = {c: f.intenzioni(passi_a, lambda g, c=c: f.sola(c, g)) for c in TUTTE}
    per = {q: {} for q in gruppi}; per_sole, saltate, controllo = {}, {q: [] for q in list(gruppi) + ["sole"]}, {}
    for c in TUTTE:
        idx, o, cl = m.leggi(c)
        anni = pd.DatetimeIndex(idx).year
        controllo[c] = {"anni": int(len(np.unique(anni))), "minimo_positivo": bool(min(o.min(), cl.min()) > 0)}
        if controllo[c]["anni"] != 9 or not controllo[c]["minimo_positivo"]: raise RuntimeError(f"controllo dei dati fallito: {c} {controllo[c]}")
        for q, ops in gruppi.items():
            mie = [x for x in ops if x["coppia"] == c]
            if mie:
                per[q][c], s = m.trova(idx, o, cl, mie, q == "sempre"); saltate[q] += s
        per_sole[c], s = m.trova(idx, o, cl, sole[c], False); saltate["sole"] += s
        del idx, o, cl; gc.collect()
    m.metti_cambi({**per_sole, **{f"{q}{c}": v for q in per for c, v in per[q].items()}})
    print("prezzi pronti", flush=True)

    esiti, serie, ops_di = {}, {}, {}
    for q in gruppi:
        ops = prezzate(per[q]); x, leva, usd = m.conto(ops, 0.5)
        serie[q], ops_di[q] = x, ops
    ver = [es.sharpe(serie["A"]), es.sharpe(serie["B"])]
    alt = [es.sharpe(serie["fuori"]), es.sharpe(serie["sempre"])]
    for q in gruppi:
        x, ops = serie[q], ops_di[q]
        _, leva, usd = m.conto(ops, 0.5)
        r = misure(x, ops, ver if q in "AB" else alt)
        r["leva_massima"], r["dollaro_massimo"] = leva, usd
        r["conti"] = spese_e_interessi(ops); r["finestre"] = per_finestra(ops) if q != "sempre" else None
        r["peggiore_dentro_il_giorno"] = m.dentro_il_giorno(ops) if q in "AB" else None
        soldi = pd.DataFrame({"coppia": [o["coppia"] for o in ops], "valuta": [o["valuta"] for o in ops], "d": [o["netto"] * o["N"] for o in ops]})
        r["dollari_totali"] = float(soldi.d.sum())
        r["per_coppia"] = soldi.groupby("coppia").d.sum().round(1).to_dict(); r["per_valuta"] = soldi.groupby("valuta").d.sum().round(1).to_dict()
        r["giorni_brutti"] = {g: float(x[g]) for g in ("2016-10-07", "2019-01-03", "2024-08-05")}
        r["peggiore_giorno"] = [str(x.idxmin().date()), float(x.min())]
        r["saltate"] = len(saltate[q])
        r["saltate_per_anno"] = pd.Series([t.year for _, t in saltate[q]], dtype=int).value_counts().sort_index().to_dict()
        tardi = [o for o in ops if (o["tx"] - o["esce"]) > pd.Timedelta(minutes=5)]
        r["uscite_in_ritardo"] = len(tardi); r["ritardo_massimo_ore"] = float(max([(o["tx"] - o["esce"]) / pd.Timedelta(hours=1) for o in tardi], default=0))
        r["netto_uscite_in_ritardo"] = float(sum(o["netto"] * o["N"] / o["conto"] for o in tardi))
        r["sere_con_prezzo_vecchio"] = int(sum((o["eta"] > 60).sum() for o in ops))
        r["annunci_vicini"] = int(sum(o["forte"] for o in ops))
        if q in "AB":
            doppie = prezzate(copia(per[q]), moltiplica=2.0); xd, _, _ = m.conto(doppie, 0.5)
            r["differenza_doppia"] = misure(xd, doppie, ver)
            x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{q}.csv")
            salva_operazioni(ops, f"operazioni_{q}.csv.gz")
        esiti[q] = r
        registra(versione=q, tipo="versione" if q in "AB" else "lettura", operazioni=len(ops), sharpe=round(r["sharpe"], 4), rendimento_annuo=round(r["rendimento_annuo"], 5),
                 t_robusto=round(r["t_robusto"], 3), probabilita=round(r["probabilita"], 4), esito=r["scritta"])
    print("gruppo fatto", flush=True)

    xs, ops_sole, lira = {}, {}, {}
    for c in TUTTE:
        ops = prezzate({c: per_sole[c]}) if per_sole[c] else []
        xs[c] = m.conto(ops, 1.0)[0] if ops else pd.Series(0.0, index=f.CAL)
        ops_sole[c] = ops
        if c.endswith("TRY"):
            lunghe = sum(o["lato"] == 1 for o in ops); lira[c] = {"operazioni_che_vendono_lire": int(lunghe)}
            if lunghe:
                altre = prezzate(copia({c: per_sole[c]}), lira=0.20); r = misure(m.conto(altre, 1.0)[0], altre, [0.0])
                lira[c].update(rendimento_annuo_con_20_punti=r["rendimento_annuo"])
    sh48 = [es.sharpe(xs[c]) for c in TUTTE]
    righe = []
    for c in TUTTE:
        r = es.esame(xs[c], sh48); ops = ops_sole[c]
        righe.append(dict(coppia=c, operazioni=len(ops), rendimento_annuo=r["rendimento_annuo"], discesa_max=r["discesa_max"], sharpe=r["sharpe"], t_robusto=r["t_robusto"],
                          probabilita=r["probabilita"], mesi_in_guadagno=r["mesi_in_guadagno"], anni_in_perdita=" ".join(map(str, r["anni_in_perdita"])), passa=r["passa"],
                          **{k: v for k, v in (spese_e_interessi(ops) if ops else {}).items()}, **{str(a): v for a, v in r["per_anno"].items()},
                          saltate=sum(a == c for a, _ in saltate["sole"])))
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False)
    pd.DataFrame(xs).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8g")
    nomi = {"28 principali e incroci": PRINCIPALI + INCROCI, "altre 20": [c for c in TUTTE if c not in PRINCIPALI + INCROCI], "tutte le 48": TUTTE}
    medie = {n: sum(xs[c] for c in v) / len(v) for n, v in nomi.items()}
    sh3 = [es.sharpe(x) for x in medie.values()]
    for n, x in medie.items():
        ops = [o for c in nomi[n] for o in ops_sole[c]]
        r = misure(x, ops, sh3); r["finestre"] = per_finestra(ops); r["conti"] = {k: v / len(nomi[n]) for k, v in spese_e_interessi(ops).items()}
        esiti[n] = r
        registra(versione=n, tipo="lettura", operazioni=len(ops), sharpe=round(r["sharpe"], 4), rendimento_annuo=round(r["rendimento_annuo"], 5),
                 t_robusto=round(r["t_robusto"], 3), probabilita=round(r["probabilita"], 4), esito=r["scritta"])
    registra(versione="48 coppie da sole (per_coppia.csv)", tipo="lettura", operazioni=sum(map(len, ops_sole.values())), esito=f"{sum(r['passa'] for r in righe)} passano")
    esiti["lira"] = lira
    esiti["saltate_sole"] = len(saltate["sole"])
    (QUI / "esiti.json").write_text(json.dumps(esiti, indent=1, default=str, ensure_ascii=False))
    print("finito", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        registra(versione="calcolo interrotto", tipo="errore", esito=f"{type(e).__name__}: {e}"[:200])
        raise
