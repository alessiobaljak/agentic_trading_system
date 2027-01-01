"""Prova 023: le tre versioni, le coppie da sole e i file dei risultati."""
import json
from pathlib import Path
import pandas as pd
from forex.ricerca import esame
from forex.ricerca.prova_023 import segnali, motore

QUI = Path(__file__).parent
SOLE = motore.GRUPPO + ["USDMXN"]


def registra(versione, stato, e=None, nota=""):
    f = QUI / "varianti.csv"
    riga = {"quando_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M"), "versione": versione, "stato": stato,
            "sharpe": None if e is None else round(e["sharpe"], 4), "t_robusto": None if e is None else round(e["t_robusto"], 3),
            "probabilita": None if e is None else round(e["probabilita"], 4), "rendimento_annuo": None if e is None else round(e["rendimento_annuo"], 5),
            "esito": "" if e is None else e["scritta"], "nota": nota}
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)


def annue(voci):
    return {k: float(v) for k, v in (voci.sum() * 260 / len(voci)).items()}


def main():
    sig = segnali.per_martedi()
    gruppo = {}
    for v in segnali.VERSIONI:
        try:
            gruppo[v] = motore.conto(motore.GRUPPO, sig[v], dentro=True)
        except Exception as x:
            registra(v, "errore", nota=repr(x)[:200]); raise
        gruppo[v]["netto"].rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10f")
    sh = [esame.sharpe(gruppo[v]["netto"]) for v in segnali.VERSIONI]
    out = {}
    for v in segnali.VERSIONI:
        r = gruppo[v]; e = esame.esame(r["netto"], sh)
        registra(v, "calcolata", e, "gruppo di 28 coppie")
        doppia = motore.conto(motore.GRUPPO, sig[v], molt_diff=2.0)["netto"]
        d = esame.esame(doppia, sh)
        op = pd.DataFrame(r["operazioni"]).drop(columns="_conto")
        op.to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f")
        tot = float(r["netto"].sum())
        out[v] = {"esame": e, "operazioni": len(op), "operazioni_anno": len(op) / 9, "netto_medio_operazione": float(op["netto"].mean()),
                  "lordo_medio_operazione": float(op["lordo"].mean()), "vinte_su_100": float((op["netto"] > 0).mean() * 100),
                  "voci_anno": annue(r["voci"]), "voci_per_anno": {int(a): g.sum().round(5).to_dict() for a, g in r["voci"].groupby(r["voci"].index.year)},
                  "per_valuta": {k: [round(x, 5), round(x / tot, 3) if tot else None] for k, x in r["per_valuta"].items()},
                  "per_coppia_gruppo": {c: float(m.sum() * 260 / len(m)) for c, m in r["per_coppia"].items()},
                  "differenza_doppia": {"rendimento_annuo": d["rendimento_annuo"], "sharpe": d["sharpe"], "scritta": d["scritta"]},
                  "giorni_speciali": {g: float(r["netto"].get(pd.Timestamp(g), 0)) for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
                  "dentro": r["dentro"], "dentro_giorno": str(r["dentro_giorno"]), "peggior_giorno": float(r["netto"].min()), "peggior_giorno_data": str(r["netto"].idxmin()),
                  "leva_max": r["leva_max"], "netta_max": r["netta_max"], "segni_vecchi": r["segni_vecchi"],
                  "saltati": len(r["saltati"]), "saltati_con_peso": sum(1 for x in r["saltati"] if x[2]),
                  "saltati_per_anno": pd.Series([x[0].year for x in r["saltati"]]).value_counts().sort_index().to_dict() if r["saltati"] else {}}
    # coppie da sole: 1 volta il conto
    sole, serie = {}, {}
    for v in segnali.VERSIONI:
        for c in SOLE:
            r = motore.conto([c], sig[v], solo_sola=True)
            sole[c, v] = r
    shc = [esame.sharpe(r["netto"]) for r in sole.values()]
    righe = []
    for c in SOLE:
        r = sole[c, "A"]; e = esame.esame(r["netto"], shc); serie[c] = r["netto"]
        a = annue(r["voci"])
        righe.append({"coppia": c, "nel_gruppo": c in motore.GRUPPO, "rendimento_annuo": e["rendimento_annuo"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"],
                      "probabilita": e["probabilita"], "discesa_max": e["discesa_max"], "mesi_in_guadagno": e["mesi_in_guadagno"], "anni_in_perdita": len(e["anni_in_perdita"]),
                      "esame": e["scritta"], "operazioni": len(r["operazioni"]), **{f"{k}_anno": x for k, x in a.items()},
                      "contributo_al_gruppo_anno_A": out["A"]["per_coppia_gruppo"].get(c), "sharpe_B": esame.sharpe(sole[c, "B"]["netto"]),
                      "sharpe_C": esame.sharpe(sole[c, "C"]["netto"]), "rendimento_annuo_B": esame.esame(sole[c, "B"]["netto"], shc)["rendimento_annuo"],
                      "rendimento_annuo_C": esame.esame(sole[c, "C"]["netto"], shc)["rendimento_annuo"]})
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    pd.DataFrame(serie).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.10f")
    (QUI / "riassunto.json").write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
