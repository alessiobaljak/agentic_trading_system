"""Prova 053, passo 3: versioni, letture, esame, file. La serie dentro il giorno è in giorno.py."""
import subprocess
import numpy as np
import pandas as pd
from motore import RADICE, PREP, TUTTE, CAL, CONTO, VERSIONI, GRUPPI, TMP, simula, pesi
from forex.ricerca import dati
from forex.ricerca.esame import esame, sharpe

QUI = RADICE / "forex/ricerca/prova_053"
ANNI = len(CAL) / 260
COMMIT = subprocess.run(["git", "log", "-1", "--format=%h"], cwd=RADICE, capture_output=True, text=True).stdout.strip()
GIORNI_NOTI = ("2016-10-07", "2019-01-03", "2024-08-05")


def registra(righe):
    f = QUI / "varianti.csv"
    d = pd.DataFrame(righe)
    d.insert(0, "quando_utc", pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M"))
    d["commit"], d["seme"] = COMMIT, 53
    d.to_csv(f, mode="a", header=not f.exists(), index=False)


def voci_medie(r):
    v = {k: x.sum(axis=1) for k, x in r["voci"].items()}
    i = r["voci"]["interessi"].to_numpy()
    return {"lordo_anno": v["lordo"].sum() / ANNI, "differenza_anno": v["differenza"].sum() / ANNI, "scarto_anno": v["scarto"].sum() / ANNI,
            "interessi_incassati_anno": i[i > 0].sum() / ANNI, "interessi_pagati_anno": i[i < 0].sum() / ANNI, "margine_anno": v["margine"].sum() / ANNI}


def riassunto(r, e):
    x = r["serie"]
    netta = r["netta"].abs().max()
    out = {"rendimento_annuo": e["rendimento_annuo"], "sharpe": e["sharpe"], "t": e["t_robusto"], "probabilita": e["probabilita"], "discesa": e["discesa_max"],
           "mesi_in_guadagno": e["mesi_in_guadagno"], "esame": e["scritta"], "conto_finale": CONTO * float(np.prod(1 + x))}
    out.update({f"a{a}": v for a, v in e["per_anno"].items()})
    out.update(voci_medie(r))
    out.update({"aperto_max_al_cambio": r["aperto_max_cambio"], "aperto_max": float(r["aperto"].max()), "aperto_medio": float(r["aperto"].mean()),
                "netta_max_valuta": netta.idxmax(), "netta_max": float(netta.max())})
    out.update({f"g_{g}": float(x.loc[g]) for g in GIORNI_NOTI})
    return out


def verso(ordini):
    o = pd.DataFrame(ordini)
    s = np.sign(o["posizione"]); prima = s.groupby(o["coppia"]).shift(1)
    return int(len(o)), float(((prima.notna()) & (s != prima)).sum() / 9)


def operazioni(r, coppie, nome):
    """Un rigo per ordine: quantità in frazione del conto e guadagni (frazione) fino all'ordine dopo sulla stessa coppia."""
    o = pd.DataFrame(r["ordini"]); tr = r["tracce"]
    fx = np.column_stack([__import__("motore").FX[c[3:]] for c in coppie])
    pre = np.array([tr["u0"][t, j] * (p - tr["mark"][t, j]) * fx[t, j] / tr["E0"][t] for t, j, _, p, _ in tr["ex"]])
    o["pre"] = pre
    V = {k: x.to_numpy().cumsum(axis=0) for k, x in r["voci"].items()}
    righe = []
    for j, g in o.groupby("j", sort=True):
        t = g["t"].to_numpy(); fine = np.append(t[1:], len(CAL)); avanti = np.append(g["pre"].to_numpy()[1:], 0.0)
        for (_, x), a, b, dopo in zip(g.iterrows(), t, fine, avanti):
            v = {k: c[b - 1, j] - (c[a - 1, j] if a else 0.0) for k, c in V.items()}
            v["lordo"] += dopo - x["pre"]
            righe.append({"ora_utc": x["ora"], "coppia": x["coppia"], "ordine_frazione": x["ordine"], "posizione_frazione": x["posizione"], **v, "netto": sum(v.values())})
    out = pd.DataFrame(righe).sort_values(["ora_utc", "coppia"])
    out.to_csv(QUI / f"operazioni_{nome}.csv.gz", index=False, float_format="%.8g")
    return out


def main():
    righe, tabella, sim = [], [], {}
    for gr, coppie in GRUPPI.items():
        for v in VERSIONI:
            sim[gr, v] = simula(coppie, v, dettagli=True)
    for gr, coppie in GRUPPI.items():
        sh = [sharpe(sim[gr, v]["serie"]) for v in VERSIONI]
        for v in VERSIONI:
            r = sim[gr, v]; e = esame(r["serie"], sh); x = riassunto(r, e)
            x["ordini"], x["cambi_di_verso_anno"] = verso(r["ordini"])
            d2 = simula(coppie, v, diff_per=2.0); e2 = esame(d2["serie"], sh)
            x.update({"diff_doppia_rendimento": e2["rendimento_annuo"], "diff_doppia_esame": e2["scritta"]})
            if any(c in ("USDTRY", "EURTRY") for c in coppie):
                l = simula(coppie, v, lira=0.20); el = esame(l["serie"], sh)
                x.update({"lira_rendimento": el["rendimento_annuo"], "lira_esame": el["scritta"], **{f"lira_a{a}": k for a, k in el["per_anno"].items()}})
            z = simula(coppie, v, spese_on=0.0)["serie"]
            x["senza_spese_rendimento"] = float(np.prod(1 + z) ** (260 / len(z)) - 1); x["senza_spese_sharpe"] = sharpe(z)
            x.update({f"lordo_a{a}": float(k) for a, k in ((1 + z).groupby(z.index.year).prod() - 1).items()})
            tabella.append({"gruppo": gr, "versione": v, **x})
            righe.append({"versione": v, "gruppo": gr, "sharpe": e["sharpe"], "t": e["t_robusto"], "probabilita": e["probabilita"], "rendimento_annuo": e["rendimento_annuo"], "esito": e["scritta"]})
    pd.DataFrame(tabella).to_csv(QUI / "riassunto.csv", index=False, float_format="%.8g")
    registra(righe)

    for v in VERSIONI:
        sim["48", v]["serie"].rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10g")
        operazioni(sim["48", v], TUTTE, v)
    A = sim["48", "A"]
    A["coppie"].rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8g")

    # ogni coppia da sola, versione A
    sole = {c: simula([c], "A", sola=True) for c in TUTTE}
    sh = [sharpe(sole[c]["serie"]) for c in TUTTE]
    pd.DataFrame({c: sole[c]["serie"] for c in TUTTE}).rename_axis("giorno").to_csv(QUI / "serie_coppie_sole_A.csv.gz", float_format="%.8g")
    per, righe = [], []
    for c in TUTTE:
        e = esame(sole[c]["serie"], sh); vm = voci_medie(sole[c])
        riga = {"coppia": c}
        for v in VERSIONI:
            for k, x in sim["48", v]["voci"].items():
                riga[f"{v}_{k}"] = float(x[c].sum())
            riga[f"{v}_netto"] = float(sim["48", v]["coppie"][c].sum())
        riga.update({"sola_rendimento_annuo": e["rendimento_annuo"], "sola_sharpe": e["sharpe"], "sola_t": e["t_robusto"], "sola_probabilita": e["probabilita"],
                     "sola_discesa": e["discesa_max"], "sola_mesi_in_guadagno": e["mesi_in_guadagno"], "sola_anni_in_perdita": len(e["anni_in_perdita"]),
                     "sola_esame": e["scritta"], **{f"sola_{k}": x for k, x in vm.items()}, **{f"sola_a{a}": x for a, x in e["per_anno"].items()}})
        if c in ("USDTRY", "EURTRY"):
            l = simula([c], "A", sola=True, lira=0.20); el = esame(l["serie"], sh)
            riga.update({"sola_lira_rendimento": el["rendimento_annuo"], "sola_lira_esame": el["scritta"]})
        per.append(riga)
        righe.append({"versione": "A", "gruppo": c, "sharpe": e["sharpe"], "t": e["t_robusto"], "probabilita": e["probabilita"], "rendimento_annuo": e["rendimento_annuo"], "esito": e["scritta"]})
    pd.DataFrame(per).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.8g")
    registra(righe)

    # valute
    val = []
    for v in VERSIONI:
        s = sim["48", v]["coppie"].sum(); tot = float(s.sum())
        for k in sorted({x for c in TUTTE for x in (c[:3], c[3:])}):
            con = float(s[[c for c in TUTTE if k in (c[:3], c[3:])]].sum())
            val.append({"versione": v, "valuta": k, "netto_coppie_con_la_valuta": con, "quota_sul_totale": con / tot, "quota_a_meta": con / 2 / tot,
                        "netta_max": float(sim["48", v]["netta"][k].abs().max()), "totale_gruppo": tot})
    pd.DataFrame(val).to_csv(QUI / "per_valuta.csv", index=False, float_format="%.8g")
    pd.to_pickle({k: {"tracce": sim[k]["tracce"], "serie": sim[k]["serie"]} for k in sim}, TMP / "tracce.pkl")


if __name__ == "__main__":
    try:
        main()
    except Exception as errore:
        registra([{"versione": "-", "gruppo": "-", "sharpe": np.nan, "t": np.nan, "probabilita": np.nan, "rendimento_annuo": np.nan, "esito": f"errore: {type(errore).__name__}"}])
        raise
    t = pd.read_csv(QUI / "riassunto.csv")
    print(t[["gruppo", "versione", "rendimento_annuo", "sharpe", "t", "probabilita", "discesa", "mesi_in_guadagno", "conto_finale"]].round(4).to_string(index=False))
    for _, x in t[t.gruppo.astype(str) == "48"].iterrows():
        print(x.versione, x.esame)
