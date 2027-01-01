"""Serie, esami, tabelle e registro delle versioni. I numeri vanno nei file di dati."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI

QUI = Path("forex/ricerca/prova_010"); FUORI = Path("forex/ricerca/dati/p010"); QUOTA = 0.15
VENTOTTO = PRINCIPALI + INCROCI; ALTRE = [c for c in TUTTE if c not in VENTOTTO]
cal = dati.calendario(); ANNI = len(cal) / 260
assert len(VENTOTTO) == 28 and len(ALTRE) == 20
op = {v: pd.concat([pd.read_parquet(FUORI / f"{c}_{v}.parquet") for c in (TUTTE if v == "A" else VENTOTTO)], ignore_index=True) for v in "ABC"}
salti = {c: json.loads((FUORI / f"{c}_salti.json").read_text()) for c in TUTTE}


def serie(d, col="netto", quota=QUOTA):
    return d.groupby("giorno")[col].sum().reindex(cal, fill_value=0.0).astype(float) * quota


def scorte(d):
    """Massimo di posizioni aperte insieme e massima esposizione netta per valuta (in volte il conto)."""
    ev = pd.concat([pd.DataFrame({"q": d.entrata, "ord": 1, "s": 1, "lato": d.lato, "c": d.coppia}),
                    pd.DataFrame({"q": d.uscita, "ord": 0, "s": -1, "lato": d.lato, "c": d.coppia})]).sort_values(["q", "ord"])
    massimo = int(ev.s.cumsum().max()); esp = {}
    for val in sorted({c[:3] for c in ev.c} | {c[3:] for c in ev.c}):
        verso = np.where(ev.c.str[:3] == val, 1, np.where(ev.c.str[3:] == val, -1, 0))
        esp[val] = float(np.abs((verso * ev.s * ev.lato).cumsum()).max() * QUOTA)
    return massimo, esp


def riassunto(d, sh_versioni, quota=QUOTA):
    x = serie(d, quota=quota); e = esame.esame(x, sh_versioni)
    lordo = serie(d, "lordo", quota); doppia = serie(d, "netto_doppia", quota)
    s = d.coppia.map(lambda c: 0.00002 if {c[:3], c[3:]} <= set("USD EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()) else 0.0001)
    sc = s * (d.cara_in + d.cara_out); spesa = d.lordo + d.interessi - d.netto
    top = x.sort_values(ascending=False)
    massimo, esp = scorte(d)
    val = {}
    for v in sorted({c[:3] for c in d.coppia} | {c[3:] for c in d.coppia}):
        ha = (d.coppia.str[:3] == v) | (d.coppia.str[3:] == v)
        val[v] = {"netto": float(d.netto[ha].sum() * quota), "senza": float(d.netto[~ha].sum() * quota)}
    return {"esame": e, "operazioni": len(d), "operazioni_anno": len(d) / ANNI,
            "lordo_medio": float(d.lordo.mean()), "netto_medio": float(d.netto.mean()),
            "vinte_lorde": float((d.lordo > 0).mean()), "vinte_nette": float((d.netto > 0).mean()),
            "somma_netto": float(x.sum()), "somma_lordo": float(lordo.sum()),
            "differenza_anno": float((spesa - sc).sum() * quota / ANNI), "scarto_anno": float(sc.sum() * quota / ANNI),
            "interessi_pagati": float(d.interessi.clip(upper=0).sum() * quota), "interessi_incassati": float(d.interessi.clip(lower=0).sum() * quota),
            "notti": int((d.interessi != 0).sum()), "lira": float(d.lira.sum() * quota),
            "per_anno_lordo": {int(a): float(c) for a, c in ((1 + lordo).groupby(cal.year).prod() - 1).items()},
            "per_anno_operazioni": {int(a): int(n) for a, n in d.groupby(d.giorno.dt.year).size().items()},
            "lordo_medio_anno": {int(a): float(n) for a, n in d.groupby(d.giorno.dt.year).lordo.mean().items()},
            "sharpe_lordo": esame.sharpe(lordo), "sharpe_doppia": esame.sharpe(doppia), "somma_doppia": float(doppia.sum()),
            "giorni_speciali": {g: float(x.loc[g]) for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
            "dieci_migliori": float(top.iloc[:10].sum()), "migliori": [(str(a.date()), float(b)) for a, b in top.iloc[:3].items()],
            "peggiori": [(str(a.date()), float(b)) for a, b in top.iloc[-3:].items()],
            "posizioni_max": massimo, "leva_max": massimo * quota, "esposizione_valuta_max": esp, "per_valuta": val,
            "protezione": float(d.protezione.mean()), "care": float(((d.cara_in > 1) | (d.cara_out > 1)).mean())}


gr = {v: op[v][op[v].coppia.isin(VENTOTTO)] for v in "ABC"}
sh = [esame.sharpe(serie(gr[v])) for v in "ABC"]
ris = {f"{v} 28": riassunto(gr[v], sh) for v in "ABC"}
altre = op["A"][op["A"].coppia.isin(ALTRE)]
ris["A altre20"] = riassunto(altre, [esame.sharpe(serie(altre))])

singole = {c: serie(op["A"][op["A"].coppia == c], quota=1.0) for c in TUTTE}
sh48 = [esame.sharpe(singole[c]) for c in TUTTE]
righe = []
for c in TUTTE:
    d = op["A"][op["A"].coppia == c]; e = esame.esame(singole[c], sh48)
    righe.append({"coppia": c, "gruppo": "28" if c in VENTOTTO else "altre20", "operazioni": len(d), "lordo_medio": d.lordo.mean() if len(d) else 0.0,
                  "netto_medio": d.netto.mean() if len(d) else 0.0, "rendimento_annuo": e["rendimento_annuo"], "discesa": e["discesa_max"],
                  "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])), "n_anni_in_perdita": len(e["anni_in_perdita"]),
                  "sharpe": e["sharpe"], "t": e["t_robusto"], "probabilita": e["probabilita"], "passa": "passa" if e["passa"] else "no",
                  "differenza_doppia_netto_medio": d.netto_doppia.mean() if len(d) else 0.0})
per = pd.DataFrame(righe); per.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")

for nome, d in (("serie_A", gr["A"]), ("serie_B", gr["B"]), ("serie_C", gr["C"]), ("serie_A_altre20", altre)):
    serie(d).rename("netto").rename_axis("giorno").to_csv(QUI / f"{nome}.csv", float_format="%.10g")
pd.DataFrame(singole).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8g")
for v in "ABC":
    op[v][["coppia", "lato", "entrata", "uscita", "lordo", "interessi", "netto"]].to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.6g")

reg = QUI / "varianti.csv"
nuove = []
for nome, r in ris.items():
    v, g = nome.split(); e = r["esame"]
    nuove.append({"quando": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M"), "versione": v, "gruppo": g, "stato": "eseguita", "operazioni": r["operazioni"],
                  "rendimento_annuo": e["rendimento_annuo"], "discesa": e["discesa_max"], "sharpe": e["sharpe"], "t": e["t_robusto"], "probabilita": e["probabilita"], "esito": e["scritta"]})
nuove.append({"quando": nuove[0]["quando"], "versione": "A", "gruppo": "48 coppie singole", "stato": "eseguita", "operazioni": len(op["A"]),
              "esito": f"coppie che passano: {int((per.passa == 'passa').sum())} su 48 (dettaglio in per_coppia.csv)"})
pd.DataFrame(nuove, columns=list(nuove[0])).to_csv(reg, mode="a", header=not reg.exists(), index=False, float_format="%.6g")
tot = {k: sum(salti[c]["A"][k] for c in TUTTE) for k in salti[TUTTE[0]]["A"]}
tot28 = {k: sum(salti[c]["A"][k] for c in VENTOTTO) for k in tot}
(FUORI / "riassunto.json").write_text(json.dumps({"ris": ris, "salti48": tot, "salti28": tot28, "sharpe48_soglia": esame.soglia_versioni(sh48)}, indent=1))
