"""Prova 040: limiti di esposizione, serie giornaliere, esame e tabelle, dalle candidate di motore.py.

python3 -m forex.ricerca.prova_040.conti      (dopo motore con K=1 e K=2). Seme non necessario: nessun estratto a caso."""
from __future__ import annotations
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import INCROCI, LEGATE, PRINCIPALI, TUTTE
from forex.ricerca.esame import esame, sharpe

QUI = Path(__file__).parent
TMP = QUI.parent / "dati" / "p040" / "tmp"
G28 = PRINCIPALI + INCROCI
QUOTE = {"A": 0.5, "B": 0.25, "C": 0.5}
MAX_TOT, MAX_VAL = 5.0, 1.5
CAL = dati.calendario()


def scegli(d: pd.DataFrame, quota: float):
    """Ordine di arrivo, a parità alfabetico; restituisce le righe prese e i massimi raggiunti."""
    d = d.sort_values(["t_entrata", "coppia"])
    aperte, prese, saltate, max_tot, max_val = [], [], {"totale": 0, "valuta": 0}, 0.0, {}
    for k, c, t, u, lato in zip(d.index, d["coppia"], d["t_entrata"].values, d["t_uscita"].values, d["lato"]):
        aperte = [a for a in aperte if a[0] >= t]
        netta = {}
        for _, ca, la in aperte + [(u, c, lato)]:
            netta[ca[:3]] = netta.get(ca[:3], 0) + la * quota
            netta[ca[3:]] = netta.get(ca[3:], 0) - la * quota
        tot = (len(aperte) + 1) * quota
        if tot > MAX_TOT + 1e-9:
            saltate["totale"] += 1
        elif max(abs(netta[c[:3]]), abs(netta[c[3:]])) > MAX_VAL + 1e-9:
            saltate["valuta"] += 1
        else:
            aperte.append((u, c, lato)); prese.append(k)
            max_tot = max(max_tot, tot)
            for v in (c[:3], c[3:]):
                max_val[v] = max(max_val.get(v, 0), abs(netta[v]))
    return d.loc[prese], {"saltate": saltate, "max_totale": max_tot, "max_valuta": max_val}


def etichetta(t: pd.DatetimeIndex) -> np.ndarray:
    return (t.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize().values.astype("datetime64[D]")


_MIN = {}


def minuti(coppia: str, k: float):
    if coppia not in _MIN:
        d = dati.minuti(coppia, range(2014, 2025))
        _MIN[coppia] = (d.index.values.astype("datetime64[ns]"), d["c"].to_numpy(), etichetta(d.index), d.index)
    return _MIN[coppia]


def percorso(r, k: float):
    """[(giorno, minuti dalle 17:00 di New York, variazione rispetto alla chiusura del giorno prima, valore a fine giorno)] di una operazione."""
    t, c, g, idx = minuti(r.coppia, k)
    i, u = np.searchsorted(t, np.datetime64(r.t_entrata, "ns")), np.searchsorted(t, np.datetime64(r.t_uscita, "ns"))
    quando = idx[i:u + 1]
    if r.lato > 0:
        val = c[i:u + 1] / r.entrata - 1
    else:
        val = 1 - c[i:u + 1] * (1 + spese.differenza(r.coppia, quando) * k) / r.entrata
    lab = g[i:u + 1]
    ny = quando.tz_localize("UTC").tz_convert("America/New_York")
    minuto = (np.asarray(ny.hour) * 60 + np.asarray(ny.minute) - 17 * 60) % 1440
    giorni = [x for x in np.unique(lab)]
    if r.interessi != 0 and len(giorni) > 1:
        note = spese.notte(r.coppia, giorni[:-1], r.lato)
    else:
        note = np.zeros(max(len(giorni) - 1, 0))
    out, prima, cum = [], 0.0, 0.0
    for n, q in enumerate(giorni):
        s = lab == q
        v = val[s] + cum
        if n == len(giorni) - 1:
            v[-1] = r.netto
        else:
            cum += note[n]; v[-1] += note[n]
        out.append((q, minuto[s], v - prima, v[-1] - prima))
        prima = v[-1]
    return out


def al_calendario(giorno) -> int:
    return min(int(CAL.searchsorted(pd.Timestamp(giorno))), len(CAL) - 1)


def serie(righe: pd.DataFrame, quota: float, k: float) -> np.ndarray:
    x = np.zeros(len(CAL))
    piu = righe["piu_giorni"].to_numpy()
    semplici = righe[~piu]
    pos = np.minimum(CAL.searchsorted(pd.DatetimeIndex(semplici["giorno"])), len(CAL) - 1)
    np.add.at(x, pos, quota * semplici["netto"].to_numpy())
    for r in righe[piu].itertuples():
        for q, _, _, fine in percorso(r, k):
            x[al_calendario(q)] += quota * fine
    return x


def dentro_il_giorno(righe: pd.DataFrame, quota: float, k: float):
    """La perdita peggiore dentro il giorno, minuto per minuto, contro il conto alle 17:00 del giorno prima."""
    griglie = {}
    for c, g in righe.groupby("coppia"):
        for r in g.itertuples():
            for q, minuto, var, fine in percorso(r, k):
                gr = griglie.setdefault(q, np.zeros(1440))
                pieno = np.zeros(1440)
                ind = np.full(1440, -1); ind[minuto] = np.arange(len(minuto))
                ind = np.maximum.accumulate(ind)
                pieno[ind >= 0] = var[ind[ind >= 0]]
                gr += quota * pieno
        _MIN.pop(c, None)
    peggiore = min(griglie, key=lambda q: griglie[q].min())
    return float(griglie[peggiore].min()), str(peggiore)


def gruppo(d: pd.DataFrame, coppie: list, v: str, k: float):
    g = d[(d.versione == v) & d.coppia.isin(coppie) & (d.giorno >= "2016-01-01")]
    prese, info = scegli(g, QUOTE[v])
    return prese, info, pd.Series(serie(prese, QUOTE[v], k), index=CAL)


def leggi(k: int) -> pd.DataFrame:
    d = pd.read_parquet(TMP / f"candidate_k{k}.parquet").reset_index(drop=True)
    d["piu_giorni"] = etichetta(pd.DatetimeIndex(d["t_uscita"])) > d["giorno"].values.astype("datetime64[D]")
    return d


def riassunto(prese, info, x, quota, ex):
    anni = len(CAL) / 260
    annuo = lambda col: float(quota * prese[col].sum() / anni * 100)
    val = {}
    for c, n in zip(prese["coppia"], quota * prese["netto"]):
        val[c[:3]] = val.get(c[:3], 0) + n; val[c[3:]] = val.get(c[3:], 0) + n
    lati = {}
    for nome, lato in (("compere", 1), ("vendite", -1)):
        p = prese[prese.lato == lato]
        s = pd.Series(serie(p, quota, 1.0), index=CAL)
        lati[nome] = {"operazioni": len(p), "somma_netta": float(s.sum() * 100), "lordo_medio": float(p.lordo.mean() * 100), "netto_medio": float(p.netto.mean() * 100),
                      "per_anno": {int(a): float(c * 100) for a, c in ((1 + s).groupby(s.index.year).prod() - 1).items()}}
    return {"esame": ex, "operazioni": len(prese), "operazioni_anno": len(prese) / 9, "lordo_medio": float(prese.lordo.mean() * 100),
            "netto_medio": float(prese.netto.mean() * 100), "differenza_media": float(prese.c_differenza.mean() * 100), "scarto_medio": float(prese.c_scarto.mean() * 100),
            "lordo_anno": annuo("lordo"), "differenza_anno": annuo("c_differenza"), "scarto_anno": annuo("c_scarto"),
            "interessi_pagati": float(quota * prese.interessi.clip(upper=0).sum() * 100), "interessi_incassati": float(quota * prese.interessi.clip(lower=0).sum() * 100),
            "notti": int((prese.interessi != 0).sum()), "piu_giorni": int(prese.piu_giorni.sum()), "uscite_tardi": int(prese.uscita_tardi.sum()),
            "esiti": prese.tipo.value_counts().to_dict(), "limiti": info,
            "per_coppia": {c: float(quota * n * 100) for c, n in prese.groupby("coppia").netto.sum().sort_values().items()},
            "per_valuta": {c: float(n * 100) for c, n in sorted(val.items(), key=lambda z: z[1])}, "somma_netta": float(quota * prese.netto.sum() * 100),
            "lati": lati, "giorni_noti": {g: float(x.get(pd.Timestamp(g), np.nan) * 100) for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
            "peggior_giorno": [float(x.min() * 100), str(x.idxmin().date())], "miglior_giorno": [float(x.max() * 100), str(x.idxmax().date())],
            "senza_5_giorni_migliori": float(((1 + x.drop(x.nlargest(5).index)).prod() - 1) * 100), "totale": float(((1 + x).prod() - 1) * 100)}


def registra(v, nome, ops, ex):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["ora_utc", "versione", "lettura", "operazioni", "rendimento_annuo", "sharpe", "t_robusto", "probabilita", "discesa_max", "esito"])
        w.writerow([datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), v, nome, ops, f"{ex['rendimento_annuo']:.5f}", f"{ex['sharpe']:.3f}",
                    f"{ex['t_robusto']:.2f}", f"{ex['probabilita']:.3f}", f"{ex['discesa_max']:.4f}", ex["scritta"]])


def main():
    out = {}
    for k in (1, 2):
        d = leggi(k)
        for nome, coppie in (("28", G28), ("48", TUTTE)):
            r = {v: gruppo(d, coppie, v, float(k)) for v in "ABC"}
            sh = [sharpe(r[v][2]) for v in "ABC"]
            for v, (prese, info, x) in r.items():
                ex = esame(x, sh)
                lettura = f"gruppo {nome}" + (" differenza doppia" if k == 2 else "")
                registra(v, lettura, len(prese), ex)
                if k == 1:
                    out[f"{v}_{nome}"] = riassunto(prese, info, x, QUOTE[v], ex)
                    x.rename("netto").rename_axis("giorno").to_csv(QUI / (f"serie_{v}.csv" if nome == "28" else f"serie48_{v}.csv"), float_format="%.10f")
                    if nome == "28":
                        dg = dentro_il_giorno(prese, QUOTE[v], 1.0)
                        out[f"{v}_{nome}"]["dentro_il_giorno"] = [dg[0] * 100, dg[1]]
                else:
                    out[f"{v}_{nome}_doppia"] = {"esame": ex, "lordo_medio": float(prese.lordo.mean() * 100), "netto_medio": float(prese.netto.mean() * 100)}
            if k == 1:
                colonne = {}
                for v in "ABC":
                    colonne[v] = r[v][0]
                out.setdefault("prese", {})[nome] = {v: set(colonne[v].index) for v in "ABC"}
        if k == 1:
            d1 = d
    prese_idx = out.pop("prese")

    # operazioni salvate: solo ore, coppia, lato e guadagni in frazione
    for v in "ABC":
        g = d1[(d1.versione == v) & (d1.giorno >= "2016-01-01")].copy()
        g["peso28"] = np.where(g.index.isin(prese_idx["28"][v]), QUOTE[v], 0.0)
        g["peso48"] = np.where(g.index.isin(prese_idx["48"][v]), QUOTE[v], 0.0)
        colonne = ["giorno", "t_entrata", "t_uscita", "coppia", "lato", "tipo", "lordo", "c_differenza", "c_scarto", "interessi", "netto", "peso28", "peso48"]
        g.sort_values(["t_entrata", "coppia"])[colonne].to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f")

    # ogni coppia da sola, quota 1
    sole = {}
    for v in "ABC":
        for c in TUTTE:
            p = d1[(d1.versione == v) & (d1.coppia == c) & (d1.giorno >= "2016-01-01")]
            sole[(c, v)] = (p, pd.Series(serie(p, 1.0, 1.0), index=CAL))
        _MIN.clear()
    sh = [sharpe(x) for _, x in sole.values()]
    righe = []
    for (c, v), (p, x) in sole.items():
        ex = esame(x, sh)
        registra(v, f"coppia {c}", len(p), ex)
        righe.append({"coppia": c, "versione": v, "nel_gruppo_28": c in G28, "legata": c in LEGATE, "operazioni": len(p),
                      "rendimento_annuo_pct": ex["rendimento_annuo"] * 100, "sharpe": ex["sharpe"], "t_robusto": ex["t_robusto"], "probabilita": ex["probabilita"],
                      "discesa_max_pct": ex["discesa_max"] * 100, "anni_in_perdita": len(ex["anni_in_perdita"]), "mesi_in_guadagno": ex["mesi_in_guadagno"],
                      "lordo_medio_pct": p.lordo.mean() * 100, "netto_medio_pct": p.netto.mean() * 100, "differenza_pct": p.c_differenza.sum() / 9 * 100,
                      "scarto_pct": p.c_scarto.sum() / 9 * 100, "interessi_pagati_pct": p.interessi.clip(upper=0).sum() * 100,
                      "interessi_incassati_pct": p.interessi.clip(lower=0).sum() * 100, "passa": ex["passa"]})
    pc = pd.DataFrame(righe)
    pc.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.5f")
    pd.DataFrame({c: sole[(c, "A")][1] for c in TUTTE}).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8f")

    # 15 gennaio 2015, fuori dall'esame; lira con 20 punti in più
    for v in "ABC":
        for nome, coppie in (("28", G28), ("48", TUTTE)):
            p = d1[(d1.versione == v) & (d1.giorno == "2015-01-15") & d1.coppia.isin(coppie)]
            p, _ = scegli(p, QUOTE[v]) if len(p) else (p, None)
            out[f"{v}_{nome}"]["15_gennaio_2015"] = {"operazioni": len(p), "netto_conto": float(QUOTE[v] * p.netto.sum() * 100),
                                                     "con_franco": int(p.coppia.str.contains("CHF").sum()), "netto_franco": float(QUOTE[v] * p[p.coppia.str.contains("CHF")].netto.sum() * 100)}
        g = d1[(d1.versione == v) & d1.index.isin(prese_idx["48"][v]) & d1.coppia.str.endswith("TRY") & (d1.lato > 0) & d1.piu_giorni]
        notti = sum(len(pd.bdate_range(r.giorno, pd.Timestamp(etichetta(pd.DatetimeIndex([r.t_uscita]))[0]) - pd.Timedelta(days=1))) for r in g.itertuples())
        out[f"{v}_48"]["lira_20_punti"] = {"operazioni": len(g), "notti": int(notti), "costo_conto_pct": float(QUOTE[v] * notti * 0.20 / 360 * 100)}
    (QUI / "riassunto.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print("fatto")


if __name__ == "__main__":
    main()
