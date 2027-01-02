"""Prova 52: calcolo intero, una coppia alla volta. Scrive serie, operazioni, per_coppia.csv, riassunto.json e aggiunge righe a varianti.csv."""
import gc
import json
import subprocess
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.esame import esame, sharpe
from forex.ricerca.prova_052 import motore as m

QUI = Path(__file__).parent
CASA = QUI.parents[2]


def registra(versione, lettura, coppie, n, r):
    f = QUI / "varianti.csv"
    riga = {"ora_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), "versione": versione, "lettura": lettura, "coppie": coppie, "operazioni": n,
            "rendimento_annuo": round(r["rendimento_annuo"], 6), "sharpe": round(r["sharpe"], 4), "t_robusto": round(r["t_robusto"], 4),
            "probabilita": round(r["probabilita"], 4), "discesa_max": round(r["discesa_max"], 6), "esito": r["scritta"],
            "commit_regole": subprocess.run(["git", "log", "-1", "--format=%h"], cwd=CASA, capture_output=True, text=True).stdout.strip()}
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)


def main():
    t = m.segnali()
    ops = {v: [] for v in m.VERSIONI}
    percorsi = {v: {} for v in m.VERSIONI}
    saltate = []
    for c in m.TUTTE12:
        d = dati.minuti(c)
        for v in m.VERSIONI if c in m.GRUPPO else ("A",):
            if c in m.GRUPPO:
                e, s, p = m.operazioni(c, d, t, v, percorso=True)
                percorsi[v][c] = p
            else:
                e, s = m.operazioni(c, d, t, v)
            ops[v].append(e)
            saltate += [(v, c, str(g.date())) for g in s]
        del d
        gc.collect()
    ops = {v: pd.concat(x, ignore_index=True) for v, x in ops.items()}

    riass = {"saltate": saltate, "versioni": {}}
    serie = {v: m.serie(o[o.coppia.isin(m.GRUPPO)], 1.5) for v, o in ops.items()}
    sharpe3 = [sharpe(serie[v]) for v in m.VERSIONI]
    anni = 2340 / 260
    for v in m.VERSIONI:
        x = serie[v]
        g = ops[v][ops[v].coppia.isin(m.GRUPPO)]
        r = esame(x, sharpe3)
        registra(v, "gruppo (decide)", "AUDUSD NZDUSD", len(g), r)
        x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10f")
        o = ops[v].copy()
        o[["giorno", "entrata_utc", "uscita_utc", "coppia", "lato", "lordo", "netto", "notte"]].sort_values(["entrata_utc", "coppia"]).to_csv(
            QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f")
        doppia = g.assign(netto=g.netto - g.differenza)
        rd = esame(m.serie(doppia, 1.5), sharpe3)
        registra(v, "gruppo, differenza doppia (conto a parte)", "AUDUSD NZDUSD", len(g), rd)
        uno, due = (percorsi[v][c] for c in m.GRUPPO)
        u = uno.merge(due, on=["giorno", "t"], how="outer").sort_values(["giorno", "t"])
        u[m.GRUPPO] = u.groupby("giorno")[m.GRUPPO].ffill()
        tot = 1.5 * u[m.GRUPPO].fillna(0).sum(axis=1)
        k = tot.idxmin()
        anno = g.giorno.dt.year
        lati = {}
        for nome, lato in (("comprate", 1), ("vendute", -1)):
            s = g[g.lato == lato]
            lati[nome] = {"operazioni": len(s), "lordo_medio": s.lordo.mean(), "netto_medio": s.netto.mean(), "contributo_conto_anno": 1.5 * s.netto.sum() / anni}
        quanti = g.groupby("giorno").size()
        agosto = x[(x.index >= "2019-08-01") & (x.index <= "2019-08-31")]
        riass["versioni"][v] = {
            "esame": r, "doppia": rd, "operazioni": len(g), "operazioni_per_anno": {int(a): int(n) for a, n in anno.value_counts().sort_index().items()},
            "giorni_con_posizione": int(len(quanti)), "leva_massima": float(1.5 * quanti.max()),
            "lordo_medio": g.lordo.mean(), "netto_medio": g.netto.mean(), "differenza_media": g.differenza.mean(), "scarto_medio": g.scarto.mean(),
            "differenza_conto_anno": 1.5 * g.differenza.sum() / anni, "scarto_conto_anno": 1.5 * g.scarto.sum() / anni,
            "lordo_conto_anno": 1.5 * g.lordo.sum() / anni, "netto_conto_anno": 1.5 * g.netto.sum() / anni,
            "notti_pagate": 1.5 * g.notte[g.notte < 0].sum(), "notti_incassate": 1.5 * g.notte[g.notte > 0].sum(), "operazioni_con_notte": int((g.notte != 0).sum()),
            "lordo_per_anno": {int(a): 1.5 * s for a, s in g.groupby(anno).lordo.sum().items()},
            "lati": lati, "peggiore_dentro_giorno": float(tot.min()), "giorno_peggiore": str(u.giorno.loc[k].date()),
            "peggiore_chiuso_giorno": float(x.min()), "giorni_scelti": {d: float(x.loc[d]) for d in ("2016-10-07", "2019-01-03", "2024-08-05")},
            "agosto_2019": float(agosto.sum()), "somma": float(x.sum()), "senza_10_migliori": float(x.sum() - x.nlargest(10).sum()),
        }

    a = ops["A"]
    for nome, coppie, quota in (("altre 10", m.ALTRE, 0.5), ("tutte le 12", m.TUTTE12, 5 / 12)):
        s = a[a.coppia.isin(coppie)]
        x = m.serie(s, quota)
        r = esame(x, [sharpe(x)])
        registra("A", nome, " ".join(coppie), len(s), r)
        riass[nome] = {"esame": r, "operazioni": len(s), "lordo_medio": s.lordo.mean(), "netto_medio": s.netto.mean(),
                       "leva_massima": float(quota * s.groupby("giorno").size().max())}

    singole = {c: m.serie(a[a.coppia == c], 1.0) for c in m.TUTTE12}
    sh12 = [sharpe(x) for x in singole.values()]
    righe = []
    for v, o in ops.items():
        for c in o.coppia.unique():
            s = o[o.coppia == c]
            x = m.serie(s, 1.0)
            r = esame(x, sh12 if v == "A" else [sharpe(m.serie(o[o.coppia == k], 1.0)) for k in m.GRUPPO])
            if v == "A":
                registra("A", "coppia da sola", c, len(s), r)
            righe.append({"versione": v, "coppia": c, "operazioni": len(s), "lordo_medio": s.lordo.mean(), "netto_medio": s.netto.mean(),
                          "differenza_media": s.differenza.mean(), "notti_pagate": s.notte[s.notte < 0].sum(), "notti_incassate": s.notte[s.notte > 0].sum(),
                          "rendimento_annuo": r["rendimento_annuo"], "sharpe": r["sharpe"], "t_robusto": r["t_robusto"],
                          "probabilita": r["probabilita"] if v == "A" else np.nan, "discesa_max": r["discesa_max"],
                          "anni_in_perdita": " ".join(map(str, r["anni_in_perdita"])), "passa": r["passa"] if v == "A" else ""})
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.8f")
    pd.DataFrame(singole).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.10f")
    (QUI / "riassunto.json").write_text(json.dumps(riass, indent=1, default=float), encoding="utf-8")
    for v, z in riass["versioni"].items():
        r = z["esame"]
        print(v, z["operazioni"], f"ann {r['rendimento_annuo']:.4f} sh {r['sharpe']:.2f} t {r['t_robusto']:.2f} p {r['probabilita']:.3f} dd {r['discesa_max']:.3f} mesi {r['mesi_in_guadagno']:.1f}", r["scritta"])
        print("  anni", {a: round(c * 100, 2) for a, c in r["per_anno"].items()})


if __name__ == "__main__":
    main()
