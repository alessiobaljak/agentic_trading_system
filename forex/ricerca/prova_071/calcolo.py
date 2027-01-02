"""Prova 071: versioni A, B, C, controlli accanto, coppie da sole. Scrive serie, operazioni, per_coppia, riepilogo e registro."""
import csv
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI)); sys.path.insert(0, str(QUI.parents[2]))
from forex.ricerca import dati, esame as es, vault
from forex.ricerca.coppie import TUTTE
from motore import COPPIE, FUORI, GIORNI, cal_e, conto, lati_coppia, lati_gruppo, ordine_valute

VOCI = ["lordo", "differenza", "scarto", "tassi", "margine"]
NOMI = {"A": "gestori di fondi (fissata)", "B": "fondi a leva", "C": "contro i piccoli"}
GIORNATE = ["2016-10-07", "2019-01-03", "2024-08-05"]


def registra(versione, tipo, r, x):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["ora_utc", "versione", "tipo", "sharpe", "rendimento_annuo", "discesa_max", "t_robusto", "probabilita", "esito"])
        w.writerow([pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), versione, tipo, round(x["sharpe"], 4), round(x["rendimento_annuo"], 6),
                    round(x["discesa_max"], 6), round(x["t_robusto"], 3), round(x["probabilita"], 4), x["scritta"]])


def voci(r):
    s = pd.DataFrame(r["parti"].sum(axis=1), index=GIORNI, columns=VOCI)
    assert np.allclose(s.sum(axis=1), r["netto"])
    return s


giri = {v: conto(lati_gruppo(v), 0.5) for v in "ABC"}
sharpe = [es.sharpe(giri[v]["netto"]) for v in "ABC"]
out = {}
for v in "ABC":
    r = giri[v]; vault.controlla_serie(r["netto"]); x = es.esame(r["netto"], sharpe)
    registra(v, "versione", r, x)
    r["netto"].rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv")
    r["operazioni"].to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f")
    s = voci(r); libero = conto(lati_gruppo(v), 0.5, spese_accese=False)["netto"]
    parti = pd.DataFrame(r["parti"].sum(axis=2), index=GIORNI, columns=r["coppie"])
    e = r["esposizione"]
    e.groupby(e.index.year).mean().round(4).to_csv(QUI / f"esposizione_{v}.csv")
    o = r["operazioni"]
    out[v] = {"esame": x, "operazioni": len(o), "operazioni_anno": len(o) / 9, "girato_anno": float(o.quantita.sum() * 2 / 9),
              "prima_delle_spese_annuo": float((1 + libero).prod() ** (260 / len(libero)) - 1),
              "voci_somma_anno_media": (s.sum() / 9).to_dict(), "voci_per_anno": s.groupby(s.index.year).sum().to_dict("index"),
              "notti_pagati_anno": r["pagati"] / 9, "notti_incassati_anno": r["incassati"] / 9,
              "per_coppia_somma": parti.sum().to_dict(), "per_coppia_per_anno": parti.groupby(parti.index.year).sum().to_dict("index"),
              "giornate": {g: float(r["netto"].loc[g]) for g in GIORNATE}, "peggior_giorno_chiusura": [str(r["netto"].idxmin().date()), float(r["netto"].min())],
              "leva_max_apertura": r["leva_max"], "lorda_media": float(e.drop(columns="USD").abs().sum(axis=1).mean()),
              "lorda_max_chiusura": float(e.drop(columns="USD").abs().sum(axis=1).max()), "coppie_saltate_per_prezzo": r["saltate"]}

doppia = conto(lati_gruppo("A"), 0.5, doppia=2.0)
x = es.esame(doppia["netto"], sharpe); registra("A_differenza_doppia", "controllo", doppia, x); out["A_doppia"] = x

sole, serie = {}, {}
for c in TUTTE:
    if c in COPPIE:
        r = conto(lati_coppia(c), 1.0); serie[c] = r["netto"]; o = r["operazioni"]; s = voci(r)
        sole[c] = {"operazioni": len(o), **(s.sum() / 9).round(6).to_dict(), "pagati": r["pagati"] / 9, "incassati": r["incassati"] / 9,
                   "saltate": r["saltate"], "leva_max": r["leva_max"]}
    else:
        serie[c] = pd.Series(0.0, index=GIORNI); sole[c] = {"operazioni": 0}
tutti = [es.sharpe(serie[c]) for c in TUTTE]
righe = []
for c in TUTTE:
    x = es.esame(serie[c], tutti); registra("A_coppia_" + c, "coppia da sola", None, x)
    righe.append({"coppia": c, "con_dati": c in COPPIE, "rendimento_annuo": x["rendimento_annuo"], "sharpe": x["sharpe"], "discesa_max": x["discesa_max"],
                  "t_robusto": x["t_robusto"], "probabilita": x["probabilita"], "anni_in_perdita": len(x["anni_in_perdita"]),
                  "mesi_in_guadagno": x["mesi_in_guadagno"], "esame": x["scritta"], **sole[c]})
pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
pd.DataFrame(serie).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.10f")
(QUI / "riepilogo.json").write_text(json.dumps(out, indent=1, default=float))

# confronto con il calcolo a mano
m = json.loads((FUORI / "mano.json").read_text()); o = giri["A"]["operazioni"]
righe = []
for h in m:
    y = o[(o.coppia == h["coppia"]) & (o.entrata == pd.Timestamp(h["entrata"]))].iloc[0]
    righe.append(f"{h['coppia']} lato {int(y.lato)}/{h['lato']} uscita {y.uscita}/{h['uscita']} " + " ".join(
        f"{k} {y[k] / y.quantita:.7f}/{h[j]:.7f}" for k, j in (("lordo", "lordo"), ("differenza", "differenza"), ("scarto", "scarto_pagato"), ("netto", "netto"))) +
        f" interessi {(y.tassi + y.margine) / y.quantita:.7f}/{h['interessi']:.7f} quantità {y.quantita:.4f}")
(QUI / "confronto_mano.txt").write_text("motore/mano, per unità di posizione\n" + "\n".join(righe) + "\n")
print("\n".join(righe))
for v in "ABC":
    x = out[v]["esame"]
    print(v, x["scritta"], "rend", round(x["rendimento_annuo"] * 100, 2), "sh", round(x["sharpe"], 2), "t", round(x["t_robusto"], 2), "p", round(x["probabilita"], 3), "dd", round(x["discesa_max"] * 100, 1), "mesi", round(x["mesi_in_guadagno"], 1))
