"""Prova 292 (DUECENTONOVANTADUESIMA.md, con «Chiuso prima del calcolo»): quanto costano i minuti fra la mezzanotte e l'acquisto, per F5 e per F5 con la
tendenza e il tetto al 50%. Stessi ordini e stesse candele della prova 290. Regole fisse, nessun caso. Solo fino al 30 dicembre 2024.

Uso: python3 -m research.programma7.duecentonovantaduesima
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6.motore import MAKER, TAKER
from research.programma7 import duecentonovantesima as d290
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentonovantaduesima"
ID = "duecentonovantaduesima"
MINUTI = (1, 2, 3, 5, 10, 15, 20, 30, 45, 60)
LIMITE = (0, 2, 10, 15)
FERMI = {"F5": QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz", "F5T50": QUI / "risultati_duecentottantaduesima" / "giorni_F5T_B.csv.gz"}
ANNI = (2021, 2022, 2023, 2024)


def prezzi(o):
    """P_k / P_0 - 1 per k = 0..60: apertura del minuto k; se manca, l'ultima chiusura prima."""
    ultima = pd.Series(o[:, 3]).ffill().shift(1).to_numpy()
    p = np.where(np.isfinite(o[:, 0]), o[:, 0], ultima)
    return p / o[0, 0] - 1


def limite_al_minuto(o, mosso, compra, costo, k):
    """Ordine limite a P_k valido fino al minuto 60 (i dati finiscono lì), poi a mercato all'apertura del minuto 60: spesa per unità rispetto a P_0."""
    verso = 1.0 if compra else -1.0
    pk = o[0, 0] * (1 + mosso[k])
    x = o[k:60]
    preso = np.nanmin(x[:, 2], initial=np.inf) < pk if compra else np.nanmax(x[:, 1], initial=-np.inf) > pk
    return MAKER + verso * mosso[k] if preso else costo + verso * mosso[60]


def misure(x, anno):
    return {"media_per_lunedi": float(x.mean()), "l_anno": float(52 * x.mean()), **{str(a): float(52 * x[anno == a].mean()) for a in ANNI},
            "t": d290.t_semplice(x) if x.std() > 0 else 0.0, "t_robusto": d290.t_robusto(x) if x.std() > 0 else 0.0,
            "l_anno_senza_i_5_peggiori": float(52 * x.sort_values().iloc[:-5].mean())}


def main():
    RIS.mkdir(exist_ok=True)
    d = d290.ordini()
    M = d290.minuti()
    V = [M[(g, s)] for g, s in zip(d.lunedi, d.moneta)]
    d["ok"] = [st == 200 and np.isfinite(o[0, 0]) for st, o in V]
    P = np.array([prezzi(o) if ok else np.zeros(61) for (_, o), ok in zip(V, d.ok)])
    if not np.isfinite(P).all():
        raise RuntimeError("prezzi non finiti: mi fermo")
    for k in MINUTI:
        d[f"k{k}"] = d.d * P[:, k]
    for k in LIMITE:
        d[f"lim{k}"] = [abs(r.d) * limite_al_minuto(o, p, r.d > 0, r.costo, k) if r.ok else 0.0 for r, (_, o), p in zip(d.itertuples(), V, P)]
    out = {"ordini_senza_dati": {f: int((~x.ok).sum()) for f, x in d.groupby("fam")}}
    for fam, x in d.groupby("fam"):
        g = pd.read_csv(FERMI[fam])
        fermi = set(g.giorno[(g.rendimento == 0) & ((g.giorno + 3) % 7 == 0)].astype(int))
        lunedi = pd.Index([m for m in sorted(x.lunedi.unique()) if m not in fermi])
        x = x[x.ok & x.lunedi.isin(lunedi)]
        anno = pd.to_datetime(lunedi, unit="D").year
        col = [f"k{k}" for k in MINUTI] + [f"lim{k}" for k in LIMITE]
        parti = {"tutte": x, "comprate": x[x.d > 0], "vendute": x[x.d < 0]}
        serie = {n: p.groupby("lunedi")[col].sum().reindex(lunedi, fill_value=0.0) for n, p in parti.items()}
        for n, s in serie.items():
            vault.controlla_serie(s, "giorni")
            s.to_csv(RIS / f"ritardo_lunedi_{fam}_{n}.csv")
        s = serie["tutte"]
        r = {"lunedi": len(lunedi), "lunedi_fermi": [str(pd.to_datetime(m, unit="D").date()) for m in sorted(fermi)], "minuti": {}, "dal_minuto_1": {}, "limite": {}}
        for k in MINUTI:
            r["minuti"][k] = {n: misure(serie[n][f"k{k}"], anno) for n in serie}
            r["minuti"][k]["fattore_sul_saldo"] = float(np.prod(1 - s[f"k{k}"]))
            if k > 1:
                r["dal_minuto_1"][k] = misure(s[f"k{k}"] - s["k1"], anno)
        a, b = (15, 2) if fam == "F5T50" else (10, 2)
        diff = misure(s[f"k{a}"] - s[f"k{b}"], anno)
        diff["anni_positivi"] = sum(diff[str(y)] > 0 for y in ANNI)
        diff["passa"] = bool(diff["l_anno"] >= 0.02 and diff["anni_positivi"] >= 3 and diff["t"] >= 1.5)
        r["regola"] = {"differenza": f"{a} meno {b}", **diff}
        for k in LIMITE:
            r["limite"][k] = {"spesa_totale": float(s[f"lim{k}"].sum()), "contro_minuto_0": misure(s[f"lim{k}"] - s["lim0"], anno) if k else None,
                              "fattore_sul_saldo_contro_minuto_0": float(np.prod(1 - (s[f"lim{k}"] - s["lim0"])))}
        out[fam] = r
    out["regola_passa"] = bool(out["F5"]["regola"]["passa"] or out["F5T50"]["regola"]["passa"])
    (RIS / "misure.json").write_text(json.dumps(out, indent=1))
    for fam in d290.FAMIGLIE:
        r = out[fam]
        for k in MINUTI:
            m = r["minuti"][k]
            prove.registra(ID, f"minuto{k}_{fam}", {"prova": 292, "minuto": k, "strategia": fam, "periodo": "2021-01-04..2024-12-30"}, d290.SCALA, r["lunedi"],
                           {"l_anno": m["tutte"]["l_anno"], "t": m["tutte"]["t"], "comprate": m["comprate"]["l_anno"], "vendute": m["vendute"]["l_anno"],
                            "fattore": m["fattore_sul_saldo"]}, "misura")
        for k in LIMITE:
            prove.registra(ID, f"limite{k}_{fam}", {"prova": 292, "limite_al_minuto": k, "strategia": fam}, d290.SCALA, r["lunedi"],
                           {"spesa_totale": r["limite"][k]["spesa_totale"]}, "accanto")
        prove.registra(ID, f"regola_{fam}", {"prova": 292, "regola": r["regola"]["differenza"], "strategia": fam}, d290.SCALA, r["lunedi"],
                       {k: r["regola"][k] for k in ("l_anno", "t", "anni_positivi")}, "passa" if r["regola"]["passa"] else "non passa")
    print("senza dati", out["ordini_senza_dati"])
    for fam in d290.FAMIGLIE:
        r = out[fam]
        print(fam, "l'anno % (t):", " ".join(f"{k}:{100 * r['minuti'][k]['tutte']['l_anno']:.2f}({r['minuti'][k]['tutte']['t']:.1f})" for k in MINUTI))
        print(fam, "regola", r["regola"]["differenza"], round(100 * r["regola"]["l_anno"], 2), "t", round(r["regola"]["t"], 2), "anni+", r["regola"]["anni_positivi"],
              r["regola"]["passa"], "fattori 10/15", round(r["minuti"][10]["fattore_sul_saldo"], 3), round(r["minuti"][15]["fattore_sul_saldo"], 3))


if __name__ == "__main__":
    main()
