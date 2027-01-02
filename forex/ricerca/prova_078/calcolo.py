"""Prova 078: tre versioni, conti a parte ed esame. Scrive le serie e le tabelle nella cartella della prova; il riassunto in dati/p078/esiti.json."""
import csv
import json
import subprocess
import traceback
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from forex.ricerca import esame as E
from forex.ricerca.prova_078 import motore as M

Q = M.QUI
SPECIALI = ["2016-10-07", "2019-01-03", "2024-08-05"]


def registra(versione: str, stato: str, r: dict | None = None, nota: str = "") -> None:
    f = Q / "varianti.csv"; nuovo = not f.exists()
    commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", str(Q / "REGOLE.md")], capture_output=True, text=True, cwd=M.RADICE).stdout.strip()
    with open(f, "a", newline="") as out:
        w = csv.writer(out)
        if nuovo: w.writerow("ora_utc versione entrata_giorni commit_regole stato rendimento_annuo sharpe t_robusto probabilita discesa anni_in_perdita esame nota".split())
        x = r or {}
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), versione, M.VERSIONI.get(versione, ("", ""))[1], commit, stato,
                    *[round(x[k], 5) if k in x else "" for k in ("rendimento_annuo", "sharpe", "t_robusto", "probabilita", "discesa_max")],
                    " ".join(map(str, x.get("anni_in_perdita", []))), x.get("scritta", ""), nota])


def metriche(s: pd.Series) -> dict:
    v = s.to_numpy(); conto = np.cumprod(1 + v); sh = E.sharpe(v)
    return {"rendimento_annuo": float(conto[-1] ** (260 / len(v)) - 1), "sharpe": sh, "t_robusto": sh * (E.giorni_efficaci(v) / 260) ** 0.5,
            "discesa_max": float((conto / np.maximum(1, np.maximum.accumulate(conto)) - 1).min()),
            "per_anno": {int(a): float(c) for a, c in ((1 + s).groupby(s.index.year).prod() - 1).items()}}


def tabella(ops: list, pesi: np.ndarray) -> pd.DataFrame:
    t = pd.DataFrame([{k: v for k, v in r.items() if not k.startswith("via")} for r in ops])
    t["peso"] = pesi
    return t


def per_caso(t: pd.DataFrame) -> dict:
    voci = ["lordo", "differenza", "scarto", "prezzo", "interessi_incassati", "interessi_pagati", "margine", "netto"]
    t = t.assign(**{"differenza": -t.differenza, "scarto": -t.scarto})
    sulla_posizione = t.groupby("caso")[voci].mean()
    sul_conto = t[voci].mul(t.peso, axis=0).groupby(t.caso).sum()
    return {"casi": int(t.caso.nunique()), "operazioni": len(t), "media_posizione_%": (sulla_posizione.mean() * 100).round(5).to_dict(),
            "media_conto_%": (sul_conto.mean() * 100).round(5).to_dict(), "totale_conto_annuo_%": (sul_conto.sum() / 9 * 100).round(5).to_dict(),
            "casi_in_guadagno_su_100": float((sulla_posizione.netto > 0).mean() * 100), "casi_in_guadagno_prima_delle_spese_su_100": float((sulla_posizione.lordo > 0).mean() * 100)}


def main() -> None:
    ops, salti = M.percorsi()
    esiti = {"salti": pd.DataFrame(salti, columns=["v", "coppia", "D", "motivo"]).groupby(["v", "motivo"]).size().reset_index().values.tolist()}
    pd.DataFrame(salti, columns=["v", "coppia", "D", "motivo"]).to_csv(M.DATI / "salti.csv", index=False)
    conti = {v: M.simula(ops[v]) for v in ops}
    sharpi = [E.sharpe(conti[v][0].to_numpy()) for v in ops]
    for v in ops:
        s, dentro, leva, pesi = conti[v]
        r = E.esame(s, sharpi)
        registra(v, "eseguita", r)
        s.rename("netto").rename_axis("giorno").to_csv(Q / f"serie_{v}.csv", float_format="%.8f")
        t = tabella(ops[v], pesi)
        t["entrata_utc"] = (M.ZERO + t.ie.to_numpy().astype("timedelta64[m]")).astype(str)
        t["uscita_utc"] = (M.ZERO + t.ix.to_numpy().astype("timedelta64[m]")).astype(str)
        t[["entrata_utc", "uscita_utc", "banca", "coppia", "lato", "peso", "notti", "slittata", "forti", "lordo", "differenza", "scarto", "interessi_incassati",
           "interessi_pagati", "margine", "netto"]].to_csv(Q / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f")
        e = {k: r[k] for k in ("passa", "scritta", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "per_anno", "mesi_in_guadagno", "giorni_efficaci")}
        e["finale_$"] = float(10000 * np.prod(1 + s))
        e["somma_annua"] = {int(a): float(x) for a, x in s.groupby(s.index.year).sum().items()}
        e["peggio_dentro_il_giorno"] = [float(dentro.min()), str(dentro.idxmin().date())]
        e["leva_massima_all_apertura"] = float(leva)
        e["giorni_con_posizioni"] = int((s != 0).sum())
        e["ridotte_dal_tetto"] = int((t.peso < 2 / 7 - 1e-9).sum()); e["casi_ridotti"] = int(t[t.peso < 2 / 7 - 1e-9].caso.nunique())
        e["uscite_slittate"] = [int(t.slittata.sum()), float((t.peso * t.netto)[t.slittata == 1].sum())]
        e["ordini_con_spesa_per_3"] = int(t.forti.sum())
        e["per_caso"] = per_caso(t)
        e["caso_per_anno_%"] = (t.assign(a=t.D.dt.year).groupby(["a", "caso"])[["lordo", "netto"]].mean().groupby("a").mean() * 100).round(4).to_dict("index")
        e["casi_per_anno"] = t.assign(a=t.D.dt.year).groupby("a").caso.nunique().to_dict()
        sd = M.simula(ops[v], doppie=True)[0]
        e["spese_doppie"] = metriche(sd) | {"scritta": E.esame(sd, sharpi)["scritta"]}
        e["senza_2022_2023"] = metriche(s[~s.index.year.isin([2022, 2023])])
        no = t[~t.D.dt.year.isin([2022, 2023])]
        e["senza_2022_2023"]["per_caso"] = per_caso(no)
        e["solo_2022_2023_per_caso"] = per_caso(t[t.D.dt.year.isin([2022, 2023])])
        for nome, gruppo in (("principali", M.PRINCIPALI), ("incroci", M.INCROCI)):
            sg = M.simula([x for x in ops[v] if x["coppia"] in gruppo])[0]
            parte = t[t.coppia.isin(gruppo)]
            e[nome] = metriche(sg) | {"netto_medio_posizione_%": float(parte.netto.mean() * 100)}
        contributo = (t.peso * t.netto)
        e["per_banca_contributo_annuo_%"] = (contributo.groupby(t.banca).sum() / 9 * 100).round(4).to_dict()
        e["per_valuta_nella_coppia_annuo_%"] = {x: round(float(contributo[t.coppia.str[:3].eq(x) | t.coppia.str[3:].eq(x)].sum() / 9 * 100), 4) for x in M.VALUTE}
        e["speciali"] = {}
        for g in SPECIALI:
            g = pd.Timestamp(g); j = M.CAL.get_loc(g)
            vive = t[(t.primo <= j) & (t.ultimo >= j)]
            e["speciali"][str(g.date())] = {"giorno": float(s[g]), "dentro": float(dentro[g]), "aperte": len(vive), "coppie_con_la_banca": sorted(vive.banca.unique().tolist())}
        esiti[v] = e

    # ogni banca da sola
    righe = []
    for v in ops:
        for banca in M.VALUTE:
            qui = [x for x in ops[v] if x["banca"] == banca]
            if not qui: continue
            s, dentro, leva, pesi = M.simula(qui); m = metriche(s); t = tabella(qui, pesi); c = per_caso(t)
            righe.append({"versione": v, "banca": banca, "casi": c["casi"], "operazioni": c["operazioni"], "lordo_per_caso_%": c["media_posizione_%"]["lordo"],
                          "netto_per_caso_%": c["media_posizione_%"]["netto"], "rendimento_annuo_%": m["rendimento_annuo"] * 100, "sharpe": m["sharpe"], "t": m["t_robusto"],
                          "discesa_%": m["discesa_max"] * 100, "contributo_nel_gruppo_annuo_%": esiti[v]["per_banca_contributo_annuo_%"].get(banca, 0),
                          "anni_in_perdita": " ".join(str(a) for a, x in m["per_anno"].items() if x < 0)})
    pd.DataFrame(righe).to_csv(Q / "per_banca.csv", index=False, float_format="%.5f")

    # ogni coppia da sola, versione A
    sole = {c: M.simula([x for x in ops["A"] if x["coppia"] == c], per_caso=1.0, quota=1.0) for c in M.COPPIE}
    sc = [E.sharpe(sole[c][0].to_numpy()) for c in M.COPPIE]
    righe = []
    for c in M.COPPIE:
        s = sole[c][0]; r = E.esame(s, sc); qui = [x for x in ops["A"] if x["coppia"] == c]
        righe.append({"coppia": c, "operazioni": len(qui), "rendimento_annuo_%": r["rendimento_annuo"] * 100, "sharpe": r["sharpe"], "t": r["t_robusto"], "probabilita_su_28": r["probabilita"],
                      "discesa_%": r["discesa_max"] * 100, "netto_medio_operazione_%": np.mean([x["netto"] for x in qui]) * 100,
                      "anni_in_perdita": " ".join(map(str, r["anni_in_perdita"])), "esame": r["scritta"],
                      **{f"nel_gruppo_{v}_annuo_%": float(sum(w * x["netto"] for x, w in zip(ops[v], conti[v][3]) if x["coppia"] == c) / 9 * 100) for v in ops}})
    pd.DataFrame(righe).sort_values("rendimento_annuo_%", ascending=False).to_csv(Q / "per_coppia.csv", index=False, float_format="%.5f")
    pd.DataFrame({c: sole[c][0] for c in M.COPPIE}).rename_axis("giorno").to_csv(Q / "serie_coppie_A.csv.gz", float_format="%.8f")
    (M.DATI / "esiti.json").write_text(json.dumps(esiti, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)))


if __name__ == "__main__":
    try:
        main()
    except Exception as errore:
        registra("tutte", "interrotta", nota=type(errore).__name__)
        traceback.print_exc()
        raise SystemExit(1)
