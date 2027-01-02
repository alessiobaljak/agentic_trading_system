"""Calcolo intero della prova 070: le tre versioni, la differenza doppia, le 48 coppie da sole, l'esame.
  python3 -m forex.ricerca.prova_070.calcolo versioni | sole | dentro | accanto"""
from __future__ import annotations
import json, sys, time
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_070 import motore, segnale
from forex.ricerca.prova_070.motore import D, QUI

VERSIONI = ("A", "B", "C")


def registra(versione: str, stato: str, **k) -> None:
    f = QUI / "varianti.csv"
    riga = {"quando_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime()), "versione": versione, "stato": stato, "periodo": "2016-2024", "seme": 70,
            "commit_regole": "1674ed5f", **k}
    colonne = ["quando_utc", "versione", "stato", "periodo", "seme", "commit_regole", "rendimento_annuo", "sharpe", "t_robusto", "probabilita", "discesa_max", "nota"]
    pd.DataFrame([riga]).reindex(columns=colonne).to_csv(f, mode="a", header=not f.exists(), index=False)


def valute_di(pc: dict, gruppo: str) -> pd.Series:
    out = dict.fromkeys(segnale.VALUTE, 0.0)
    for c, v in pc.items():
        tot = sum(v.values()); a, b = c[:3], c[3:]
        if gruppo == "C":
            out[a] += tot / 2; out[b] += tot / 2
        else:
            out[a if b == "USD" else b] += tot
    return pd.Series(out)


def versioni() -> None:
    ris = {}
    for v in VERSIONI:
        try:
            w = segnale.pesi(v); r = motore.conto(w); r2 = motore.conto(w, molt=2.0)
        except Exception as ecc:
            registra(v, "errore", nota=type(ecc).__name__); raise
        ris[v] = (r, r2)
    sh = [esame.sharpe(ris[v][0]["serie"]) for v in VERSIONI]
    out = {}
    for v in VERSIONI:
        r, r2 = ris[v]; e = esame.esame(r["serie"], sh); e2 = esame.esame(r2["serie"], sh)
        registra(v, "fatta", rendimento_annuo=e["rendimento_annuo"], sharpe=e["sharpe"], t_robusto=e["t_robusto"], probabilita=e["probabilita"],
                 discesa_max=e["discesa_max"], nota=e["scritta"])
        r["serie"].rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10f")
        r["voci"].rename_axis("giorno").to_csv(D / f"voci_{v}.csv")
        r["girato"].to_csv(D / f"girato_{v}.csv"); r["pesi_tenuti"].to_csv(D / f"pesi_{v}.csv")
        pd.to_pickle({"eventi": r["eventi"], "equita": r["equita"]}, D / f"eventi_{v}.pkl")
        ops = pd.DataFrame(r["operazioni"])
        for k in ("lordo", "spese", "interessi", "margine"): ops[k] = ops[k] / ops["equita"]
        ops["netto"] = ops[["lordo", "spese", "interessi", "margine"]].sum(axis=1)
        ops[["aperta", "chiusa", "coppia", "quantita", "lordo", "spese", "interessi", "margine", "netto"]].sort_values(["aperta", "coppia"]).to_csv(
            QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f")
        if v == "A":
            r["pc_giorno"].rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.10f")
        x = r["serie"]; voci = r["voci"]; anni = x.index.year; lordo = voci["prezzo"]
        out[v] = {"esame": e, "doppia": e2, "operazioni": len(ops), "op_lordo_medio": float(ops.lordo.mean()), "op_netto_medio": float(ops.netto.mean()),
                  "op_in_guadagno": float((ops.netto > 0).mean()), "lordo_annuo": float((1 + lordo).prod() ** (260 / len(x)) - 1),
                  "voci_media_annua": {k: float(voci[k].sum() / len(x) * 260) for k in voci.columns},
                  "voci_per_anno": {int(a): {k: float(g[k].sum()) for k in g.columns} for a, g in voci.groupby(anni)},
                  "lordo_per_anno": {int(a): float((1 + g).prod() - 1) for a, g in lordo.groupby(anni)},
                  "per_coppia": {c: float(sum(z.values())) for c, z in r["per_coppia"].items()},
                  "per_coppia_voci": r["per_coppia"], "per_valuta": valute_di(r["per_coppia"], v).to_dict(),
                  "girato_annuo": float(r["girato"].sum() / 9), "ordini_forti": r["ordini_in_ora_forte"], "leva_max": r["leva_max"],
                  "mancati": r["mancati"], "rinviati": r["rinviati"], "conto_finale": float(r["equita"].iloc[-1])}
    (D / "risultati.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    for v in VERSIONI:
        o = out[v]; e = o["esame"]
        print(v, e["scritta"], "| annuo %.4f sharpe %.3f t %.3f p %.3f disc %.4f mesi %.1f" % (e["rendimento_annuo"], e["sharpe"], e["t_robusto"], e["probabilita"], e["discesa_max"], e["mesi_in_guadagno"]))
        print("   lordo annuo %.4f | voci" % o["lordo_annuo"], {k: round(x, 4) for k, x in o["voci_media_annua"].items()})
        print("   anni", {a: round(x * 100, 2) for a, x in e["per_anno"].items()})
        print("   lordo per anno", {a: round(x * 100, 2) for a, x in o["lordo_per_anno"].items()})
        print("   doppia: annuo %.4f anni in perdita %s | ops %d girato %.1f leva %.2f mancati %d rinviati %d forti %d" % (
            o["doppia"]["rendimento_annuo"], o["doppia"]["anni_in_perdita"], o["operazioni"], o["girato_annuo"], o["leva_max"], o["mancati"], o["rinviati"], o["ordini_forti"]))


def sole() -> None:
    w = segnale.pesi("sole"); ris = {}
    for c in TUTTE:
        r = motore.conto(w[[c]], mercato=segnale.GRUPPO_C if c in segnale.GRUPPO_C else None)
        ris[c] = (r["serie"], r["voci"].sum(), len(r["operazioni"]))
    sh48 = [esame.sharpe(ris[c][0]) for c in TUTTE]; sh32 = [esame.sharpe(ris[c][0]) for c in segnale.GRUPPO_C]
    ris_v = json.loads((D / "risultati.json").read_text())
    righe = []
    for c in TUTTE:
        x, voci, n = ris[c]
        e48, e32 = esame.esame(x, sh48), esame.esame(x, sh32)
        righe.append({"coppia": c, "scambiata": c in segnale.GRUPPO_C, "operazioni": n, "rendimento_annuo": e48["rendimento_annuo"], "sharpe": e48["sharpe"],
                      "t_robusto": e48["t_robusto"], "probabilita": min(e48["probabilita"], e32["probabilita"]), "discesa_max": e48["discesa_max"],
                      "anni_in_perdita": len(e48["anni_in_perdita"]), "mesi_in_guadagno": e48["mesi_in_guadagno"], "passa": e48["passa"] and e32["passa"],
                      **{f"somma_{k}": float(voci[k]) for k in voci.index},
                      **{f"contributo_{v}": ris_v[v]["per_coppia"].get(c, 0.0) for v in VERSIONI}})
    t = pd.DataFrame(righe); t.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.8f")
    s = t[t.scambiata].sort_values("rendimento_annuo", ascending=False)
    print("in guadagno da sole:", int((s.rendimento_annuo > 0).sum()), "su", len(s), "| passano:", int(t.passa.sum()), "| senza anni in perdita:", int((s.anni_in_perdita == 0).sum()))
    print("prime", [(r.coppia, round(r.rendimento_annuo * 100, 2), round(r.t_robusto, 2), round(r.probabilita, 2), r.anni_in_perdita) for r in s.head(5).itertuples()])
    print("ultime", [(r.coppia, round(r.rendimento_annuo * 100, 2)) for r in s.tail(5).itertuples()])


def dentro() -> None:
    for v in VERSIONI:
        x = motore.dentro_il_giorno(pd.read_pickle(D / f"eventi_{v}.pkl"))
        x.rename("peggiore").rename_axis("giorno").to_csv(D / f"dentro_{v}.csv")
        print(v, "peggiore dentro il giorno %.4f il %s |" % (x.min(), x.idxmin().date()),
              {g: round(float(x.loc[g]) * 100, 2) for g in ("2016-10-07", "2019-01-03", "2024-08-05")})


def accanto() -> None:
    for v in VERSIONI:
        x = pd.read_csv(QUI / f"serie_{v}.csv", index_col=0, parse_dates=True)["netto"]
        print(v, "giorni:", {g: round(float(x.loc[g]) * 100, 2) for g in ("2016-10-07", "2019-01-03", "2024-08-05")}, "| giorno peggiore %.2f%% il %s" % (x.min() * 100, x.idxmin().date()))
        w = pd.read_csv(D / f"pesi_{v}.csv", index_col=0, parse_dates=True)
        e = pd.DataFrame(0.0, index=w.index, columns=segnale.VALUTE)
        for c in w.columns: e[c[:3]] += w[c]; e[c[3:]] -= w[c]
        medio = e.groupby(e.index.year).mean(); ass = e.abs().groupby(e.index.year).mean()
        pd.concat({"netta": medio, "assoluta": ass}).round(4).to_csv(QUI / f"esposizione_{v}.csv", index_label=["misura", "anno"])
        print("   lorda media per coppie %.2f" % w.abs().sum(axis=1).mean(), "| netta media", {k: round(float(z), 2) for k, z in e.mean().items()})
    # 15 gennaio 2015: solo il movimento sulle posizioni che la regola avrebbe avuto
    w = segnale.pesi("A", pd.DatetimeIndex(["2015-01-12"])).iloc[0]
    m = {}
    for c in w.index[w != 0]:
        d = dati.minuti(c, [2014, 2015])["c"]
        g = (d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        ch = d.groupby(g).last()
        m[c] = float(ch.loc["2015-01-15"] / ch.loc["2015-01-14"] - 1)
    tot = sum(w[c] * m[c] for c in m)
    print("15 gennaio 2015 posizioni", {c: float(w[c]) for c in m}, "| movimento sul conto %.2f%%" % (tot * 100),
          "| di cui USDCHF %.2f%%" % (w["USDCHF"] * m.get("USDCHF", 0) * 100))


if __name__ == "__main__":
    {"versioni": versioni, "sole": sole, "dentro": dentro, "accanto": accanto}[sys.argv[1]]()
