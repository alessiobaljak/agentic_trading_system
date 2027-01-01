"""Prova 018: le tre letture (le 28, le altre 20 insieme, ogni coppia da sola), esami e file salvati."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame as E
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_018 import motore, segnali as S

QUI = Path(__file__).parent
CAL = dati.calendario()
T = {c: pd.read_parquet(motore.LAVORO / f"simula_{c}.parquet") for c in TUTTE}
PEGGIORI = ["2016-10-07", "2019-01-03", "2024-08-05"]


def operazioni(sel: pd.DataFrame, doppia: int = 1) -> pd.DataFrame:
    """sel = giorno, coppia, lato, quota. Restano solo i segnali che hanno i prezzi per entrare."""
    pezzi = [g.merge(T[c][T[c].doppia == doppia], on=["giorno", "lato"]).assign(coppia=c) for c, g in sel.groupby("coppia")]
    col = ["giorno", "coppia", "lato", "quota"] + [x for x in motore.COLONNE if x not in ("giorno", "lato")] + ["spesa_diff"]
    r = pd.concat(pezzi) if pezzi else pd.DataFrame(columns=col)
    return r[col].sort_values(["giorno", "coppia"]).reset_index(drop=True)


def serie(op: pd.DataFrame, lira: bool = False) -> pd.Series:
    v = np.zeros(len(CAL))
    if len(op):
        q = op.quota.to_numpy(float); primo = op.primo.to_numpy(float); netto = op.netto.to_numpy(float) + (op.lira.to_numpy(float) if lira else 0)
        a = np.minimum(CAL.searchsorted(pd.DatetimeIndex(op.giorno)), len(CAL) - 1); b = np.minimum(CAL.searchsorted(pd.DatetimeIndex(op.giorno_uscita)), len(CAL) - 1)
        np.add.at(v, a, q * primo); np.add.at(v, b, q * (netto - primo))
    return pd.Series(v, index=CAL)


def numeri(op: pd.DataFrame, x: pd.Series) -> dict:
    n = len(op); q = op.quota.astype(float)
    media = lambda k: float(op[k].astype(float).mean()) if n else float("nan")
    return {"operazioni": n, "lordo_medio": media("lordo"), "netto_medio": media("netto"), "diff_media": media("spesa_diff"), "diff_meta_meta": media("diff_a"), "scarto_medio": media("scarto"),
            "somma_lordo": float((q * op.lordo.astype(float)).sum()), "somma_diff": float((q * op.spesa_diff.astype(float)).sum()), "somma_scarto": float((q * op.scarto.astype(float)).sum()),
            "interessi_pagati": float((q * op.interessi.astype(float).clip(upper=0)).sum()), "interessi_incassati": float((q * op.interessi.astype(float).clip(lower=0)).sum()),
            "notti": int((pd.DatetimeIndex(op.giorno_uscita) > pd.DatetimeIndex(op.giorno)).sum()), "protezioni": int(op.stop.astype(bool).sum()),
            "chiuse_nel_minuto_di_entrata": int((op.entrata == op.uscita).sum())}


def esamina(x: pd.Series, sh: list) -> dict:
    return E.esame(x, sh)


def main() -> None:
    sig = {n: S.segnali(n) for n in motore.DURATE}
    gruppo, altre, sola = {}, {}, {}
    for n, (g, lati) in sig.items():
        v = S.NOMI[n]
        gruppo[v] = g.assign(quota=1.0)
        l = lati[S.ALTRE].stack(); l = l[l != 0].rename("lato").rename_axis(["giorno", "coppia"]).reset_index()
        altre[v] = l.assign(quota=1.0 / l.groupby("giorno").lato.transform("size"))
        for c in TUTTE:
            s = lati[c][lati[c] != 0]
            sola[c, v] = pd.DataFrame({"giorno": s.index, "coppia": c, "lato": s.values, "quota": 1.0})
    R = {"gruppi": {}}
    for nome, sel in (("ventotto", gruppo), ("altre20", altre)):
        op = {v: operazioni(sel[v]) for v in "ABC"}; x = {v: serie(op[v]) for v in "ABC"}; sh = [E.sharpe(x[v]) for v in "ABC"]
        op2 = {v: operazioni(sel[v], 2) for v in "ABC"}; x2 = {v: serie(op2[v]) for v in "ABC"}; sh2 = [E.sharpe(x2[v]) for v in "ABC"]
        xl = {v: serie(op[v], True) for v in "ABC"}; shl = [E.sharpe(xl[v]) for v in "ABC"]
        for v in "ABC":
            e = esamina(x[v], sh); e2 = esamina(x2[v], sh2); el = esamina(xl[v], shl); o = op[v]
            valute = {}
            for val in sorted({k for c in o.coppia.unique() for k in (c[:3], c[3:])}):
                m = o.coppia.str[:3].eq(val) | o.coppia.str[3:].eq(val)
                valute[val] = [int(m.sum()), float((o.quota[m] * o.netto[m]).sum())]
            cop = {c: [len(g), float((g.quota * g.netto).sum())] for c, g in o.groupby("coppia")}
            R["gruppi"][f"{nome}_{v}"] = {"segnali": len(sel[v]), **numeri(o, x[v]), "esame": e, "somma_netto": float(x[v].sum()), "valute": valute, "coppie": cop,
                "peggiori": {d: float(x[v].get(pd.Timestamp(d), 0.0)) for d in PEGGIORI},
                "doppia": {k: e2[k] for k in ("scritta", "sharpe", "rendimento_annuo", "per_anno")}, "lira": {k: el[k] for k in ("scritta", "sharpe", "rendimento_annuo")},
                "per_anno_operazioni": {int(a): [len(g), float(g.lordo.mean()), float(g.netto.mean())] for a, g in o.groupby(o.giorno.dt.year)},
                "entrate_dopo_le_5": int((pd.DatetimeIndex(o.entrata).minute != 0).sum()),
                "massimo_segnali_giorno": int(sel[v].groupby("giorno").size().max())}
            x[v].rename("netto").rename_axis("giorno").to_csv(QUI / (f"serie_{v}.csv" if nome == "ventotto" else f"serie_altre20_{v}.csv"), float_format="%.10g")
    # coppie singole
    op = {k: operazioni(s) for k, s in sola.items()}; x = {k: serie(o) for k, o in op.items()}
    sh = {k: E.sharpe(s) for k, s in x.items()}; tutti = [sh[c, v] for c in TUTTE for v in "ABC"]
    righe = []
    for c in TUTTE:
        for n, v in S.NOMI.items():
            o, s = op[c, v], x[c, v]
            with np.errstate(all="ignore"):
                e = esamina(s, tutti)
            d = numeri(o, s); fissata = v == "B"
            riga = {"coppia": c, "versione": v, "candela_ore": n, "fra_le_28": c in S.VENTOTTO, "operazioni": d["operazioni"], "medio_prima_spese": d["lordo_medio"], "medio_dopo_spese": d["netto_medio"],
                    "rendimento_annuo": e["rendimento_annuo"], "discesa_max": e["discesa_max"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"], "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])),
                    "numero_anni_in_perdita": len(e["anni_in_perdita"]), "somma_netto": float(s.sum()), "mesi_in_guadagno": e["mesi_in_guadagno"],
                    "probabilita": e["probabilita"] if fissata and d["operazioni"] else np.nan, "esame": ("passa" if e["passa"] else "no") if fissata else "",
                    "netto_con_differenza_doppia": float(serie(operazioni(sola[c, v], 2)).sum()), "netto_con_lira_20_punti": float(serie(o, True).sum()),
                    "protezioni": d["protezioni"], "notti": d["notti"], "interessi_pagati": d["interessi_pagati"], "interessi_incassati": d["interessi_incassati"]}
            righe.append(riga)
    pc = pd.DataFrame(righe); pc.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")
    pd.DataFrame({c: x[c, "B"] for c in TUTTE}).rename_axis("giorno").to_csv(QUI / "serie_coppie_B.csv.gz", float_format="%.8g")
    # operazioni senza prezzi
    for v in "ABC":
        pezzi = [operazioni(gruppo[v]).assign(lettura="ventotto"), operazioni(altre[v]).assign(lettura="altre20")] + [op[c, v].assign(lettura="sola") for c in TUTTE]
        o = pd.concat([p for p in pezzi if len(p)])
        o = o[["lettura", "giorno", "coppia", "lato", "quota", "entrata", "uscita", "stop", "lordo", "spesa_diff", "scarto", "interessi", "netto"]]
        o.to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8g")
    # registro in sola aggiunta
    f = QUI / "varianti.csv"; ora = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M")
    v_righe = []
    for k, d in R["gruppi"].items():
        nome, v = k.split("_"); e = d["esame"]
        v_righe.append({"ora_utc": ora, "versione": v, "candela_ore": {a: b for b, a in S.NOMI.items()}[v], "lettura": nome, "fissata": v == "B", "operazioni": d["operazioni"], "rendimento_annuo": e["rendimento_annuo"],
                        "sharpe": e["sharpe"], "t_robusto": e["t_robusto"], "probabilita": e["probabilita"], "discesa_max": e["discesa_max"], "esito": e["scritta"]})
    for n, v in S.NOMI.items():
        s = pc[pc.versione == v]
        v_righe.append({"ora_utc": ora, "versione": v, "candela_ore": n, "lettura": "48 coppie da sole (per_coppia.csv)", "fissata": v == "B", "operazioni": int(s.operazioni.sum()),
                        "esito": f"in guadagno {int((s.somma_netto > 0).sum())} su 48; esame passa {int((s.esame == 'passa').sum())}"})
    pd.DataFrame(v_righe).to_csv(f, mode="a", header=not f.exists(), index=False, float_format="%.6g")
    R["sharpe_coppie_n"] = len(tutti)
    (motore.LAVORO / "riassunto.json").write_text(json.dumps(R, default=float), encoding="utf-8")
    for r in v_righe: print(r["versione"], r["lettura"], r["operazioni"], round(r.get("rendimento_annuo", np.nan), 5), r["esito"])


if __name__ == "__main__":
    main()
