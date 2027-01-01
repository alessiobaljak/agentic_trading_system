"""Prova 017: conto del gruppo, esame, coppie da sole, file da salvare."""
import json
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.esame import esame, sharpe
from forex.ricerca.vault import controlla_serie
from forex.ricerca.prova_017 import motore

QUI = motore.USCITA.parents[1] / "prova_017"
G28 = PRINCIPALI + INCROCI
ALTRE = [c for c in TUTTE if c not in G28]
CAL = dati.calendario()


def leggi(suff=""):
    d = pd.concat([pd.read_parquet(motore.USCITA / f"op_{c}{suff}.parquet") for c in TUTTE], ignore_index=True)
    return d.sort_values(["entrata", "coppia"]).reset_index(drop=True)


def scegli(op, limiti=True):
    """Le operazioni che entrano: una posizione per coppia; nel gruppo anche somma 5 e netto per valuta 2."""
    aperte, si, no, massimo = [], [], {"posizione gia aperta": 0, "somma 5": 0, "valuta 2": 0}, 0.0
    for r in op[["entrata", "uscita", "coppia", "lato", "quota"]].itertuples():
        aperte = [a for a in aperte if a.uscita >= r.entrata]
        if any(a.coppia == r.coppia for a in aperte): no["posizione gia aperta"] += 1; continue
        if limiti:
            somma = sum(a.quota for a in aperte) + r.quota
            if somma > 5 + 1e-9: no["somma 5"] += 1; continue
            netto = {}
            for a in aperte + [r]:
                for val, segno in ((a.coppia[:3], 1), (a.coppia[3:], -1)): netto[val] = netto.get(val, 0) + segno * a.lato * a.quota
            if max(abs(netto[r.coppia[:3]]), abs(netto[r.coppia[3:]])) > 2 + 1e-9: no["valuta 2"] += 1; continue
            massimo = max(massimo, somma)
        aperte.append(r); si.append(r.Index)
    return op.loc[si], no, massimo


def giornaliera(op, colonna="netto"):
    v = np.zeros(len(CAL))
    semplici = op[op.parti == ""] if colonna == "netto" else op
    np.add.at(v, np.minimum(CAL.searchsorted(semplici.giorno_uscita), len(CAL) - 1), (semplici.quota * semplici[colonna]).values)
    if colonna == "netto":
        for r in op[op.parti != ""].itertuples():
            for pezzo in r.parti.split(";"):
                g, val = pezzo.split(":"); v[min(CAL.searchsorted(pd.Timestamp(g)), len(CAL) - 1)] += r.quota * float(val)
    return pd.Series(v, index=CAL)


def misure(serie, n_versioni):
    if not serie.abs().sum():
        return {"passa": False, "motivi": ["nessuna operazione"], "scritta": "esame intero: no (nessuna operazione)", "sharpe": 0.0, "t_robusto": 0.0,
                "probabilita": 0.0, "rendimento_annuo": 0.0, "discesa_max": 0.0, "per_anno": {a: 0.0 for a in range(2016, 2025)}, "anni_in_perdita": []}
    return esame(serie, n_versioni)


def numeri(op, serie):
    return {"operazioni": len(op), "lordo_medio": float(op.lordo.mean()) if len(op) else 0.0, "netto_medio": float(op.netto.mean()) if len(op) else 0.0,
            "lordo_conto_anno": float((op.quota * op.lordo).sum() / len(CAL) * 260), "diff_conto_anno": float((op.quota * op["diff"]).sum() / len(CAL) * 260),
            "scarto_conto_anno": float((op.quota * (op.scarto + op.scarto_extra)).sum() / len(CAL) * 260),
            "notte_pagata": float(-(op.quota * op.notte.clip(upper=0)).sum()), "notte_incassata": float((op.quota * op.notte.clip(lower=0)).sum()),
            "con_notte": int((op.parti != "").sum()), "quota_media": float(op.quota.mean()) if len(op) else 0.0, "quota_piena": float((op.quota >= 1).mean()) if len(op) else 0.0,
            "tipi": op.tipo.value_counts().to_dict(), "venduto": int((op.lato == -1).sum()), "notizia": int(op.notizia.sum()),
            "per_anno_operazioni": op.giorno.dt.year.value_counts().sort_index().to_dict(),
            "per_anno_lordo": op.groupby(op.giorno.dt.year).apply(lambda x: float((x.quota * x.lordo).sum()), include_groups=False).to_dict(),
            "netto_medio_per_tipo": op.groupby("tipo").netto.mean().to_dict()}


if __name__ == "__main__":
    op, doppia = leggi(), leggi("_doppia")
    ris, per_coppia, singole, colonne_C = {}, [], {}, {}
    # coppie da sole
    for v in "ABC":
        for c in TUTTE:
            o, _, _ = scegli(op[(op.versione == v) & (op.coppia == c)], limiti=False)
            singole[c, v] = (o, giornaliera(o))
    tutti_sharpe = [sharpe(s) for _, s in singole.values()]
    for (c, v), (o, s) in singole.items():
        e = misure(s, tutti_sharpe); controlla_serie(s)
        per_coppia.append({"coppia": c, "versione": v, "gruppo": "28" if c in G28 else "altre 20", "operazioni": len(o),
                           "lordo_medio": o.lordo.mean() if len(o) else 0, "netto_medio": o.netto.mean() if len(o) else 0,
                           "rendimento_anno": e["rendimento_annuo"], "discesa": e["discesa_max"], "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])),
                           "n_anni_in_perdita": len(e["anni_in_perdita"]), "sharpe": e["sharpe"], "t": e["t_robusto"],
                           "probabilita": e["probabilita"] if v == "C" else "", "passa": ("si" if e["passa"] else "no") if v == "C" else ""})
        if v == "C": colonne_C[c] = s
    pd.DataFrame(per_coppia).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")
    pd.DataFrame(colonne_C).rename_axis("giorno").to_csv(QUI / "serie_coppie_C.csv.gz", float_format="%.8g")
    # gruppi
    fatte = {v: [] for v in "ABC"}
    for nome, gruppo in (("28", G28), ("altre20", ALTRE)):
        scelte = {v: scegli(op[(op.versione == v) & op.coppia.isin(gruppo)]) for v in "ABC"}
        serie = {v: giornaliera(scelte[v][0]) for v in "ABC"}
        sh = [sharpe(serie[v]) for v in "ABC"]
        for v in "ABC":
            o, no, massimo = scelte[v]; s = serie[v]; controlla_serie(s); e = misure(s, sh)
            s2 = giornaliera(scegli(doppia[(doppia.versione == v) & doppia.coppia.isin(gruppo)])[0]); e2 = misure(s2, sh)
            mezzi = s + giornaliera(o.assign(extra=o["diff"] - o.diff_mezzi), "extra")
            uno_scarto = s + giornaliera(o, "scarto_extra")
            r = {"esame": e, "doppia": {k: e2[k] for k in ("rendimento_annuo", "sharpe", "per_anno", "scritta")}, **numeri(o, s), "saltate": no, "leva_max": massimo,
                 "diff_meta_e_meta_anno": float(misure(mezzi, sh)["rendimento_annuo"]), "uno_scarto_anno": float(misure(uno_scarto, sh)["rendimento_annuo"]),
                 "giorni": {g: float(s.get(pd.Timestamp(g), 0)) for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
                 "dati_ultima_uscita_tardi": int((((o.uscita.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.hour * 60 + o.uscita.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.minute) > 990) & (o.tipo == "ora")).sum())}
            valute = sorted({x for c in gruppo for x in (c[:3], c[3:])}); tot = float((o.quota * o.netto).sum())
            r["totale_netto_somma"] = tot
            r["per_valuta"] = {val: float((o.quota * o.netto)[o.coppia.str[:3].eq(val) | o.coppia.str[3:].eq(val)].sum()) for val in valute}
            r["per_coppia_nel_gruppo"] = (o.quota * o.netto).groupby(o.coppia).sum().to_dict()
            ris[f"{nome}_{v}"] = r
            fatte[v] += list(o.index)
            if nome == "28": s.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10g")
            else: s.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_altre20_{v}.csv", float_format="%.10g")
            with open(QUI / "varianti.csv", "a") as f:
                f.write(f"{pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%M},{v},{nome},{len(gruppo)},calcolata,{len(o)},{e['rendimento_annuo']:.5f},{e['sharpe']:.3f},{e['t_robusto']:.3f},{e['probabilita']:.3f},{e['scritta'].replace(',', ';')}\n")
    for v in "ABC":
        x = op[op.versione == v].copy(); x["gruppo"] = np.where(x.coppia.isin(G28), "28", "altre 20"); x["fatta_nel_gruppo"] = x.index.isin(fatte[v]).astype(int)
        x = x[["entrata", "uscita", "coppia", "lato", "tipo", "gruppo", "fatta_nel_gruppo", "quota", "lordo", "netto", "diff", "scarto", "scarto_extra", "notte"]]
        x.to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8g")
    saltati = pd.concat([pd.read_csv(motore.USCITA / f"saltati_{c}.csv") for c in TUTTE])
    ris["segnali_non_entrati"] = saltati.groupby(["versione", "motivo"]).size().unstack(fill_value=0).to_dict("index")
    ris["soglia_casi"] = ris["28_C"]["operazioni"] >= 500
    pc = pd.DataFrame(per_coppia)
    with open(QUI / "varianti.csv", "a") as f:
        for v in "ABC":
            x = pc[pc.versione == v]
            f.write(f"{pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%M},{v},coppie da sole,48,calcolate,{x.operazioni.sum()},,,,,in guadagno {(x.rendimento_anno > 0).sum()} di 48 (dettaglio per_coppia.csv)\n")
    json.dump(ris, open(QUI / "misure.json", "w"), indent=1, default=float)
    print("fatto")
