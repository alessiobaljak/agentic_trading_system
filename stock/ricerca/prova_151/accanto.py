"""Prova 151: le misure «accanto» (non giudicano e non scelgono niente). Scrive risultati/accanto_*.csv.
Lancio:  python3 -W ignore -m stock.ricerca.prova_151.accanto scarica      (barre delle 9:35 dei giorni estratti dal controllo a caso)
         python3 -W ignore -m stock.ricerca.prova_151.accanto
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from stock.ricerca.prova_151 import prova as pr, scarica as sc

DATI, RIS, RIC, INIZIO = sc.DATI, pr.RIS, sc.RIC, pr.INIZIO
ESTRAZIONI = 500


def giorni_del_mese(ops: pd.DataFrame, e: pd.DataFrame) -> pd.DataFrame:
    """Per ogni operazione di V1: tutti gli altri giorni dello stesso mese in cui il titolo e' nell'universo (stessa colonna), con
    apertura e chiusura giornaliere vere."""
    u = sc.universo().rename(columns={"simbolo": "col"})
    o = ops.copy()
    o["mese"] = o["data"].dt.to_period("M").dt.to_timestamp()
    coppie = o[["col", "simbolo", "ent", "mese"]].drop_duplicates()
    vecchie = pd.read_csv(DATI / "giornalieri_raw_vecchi.csv.gz", parse_dates=["data"], dtype={"simbolo": str}, keep_default_na=False)
    vecchie = vecchie[vecchie["simbolo"].isin(set(coppie.loc[coppie["ent"] < 0, "col"]))].rename(columns={"simbolo": "col"})
    ents = set(coppie.loc[coppie["ent"] >= 0, "ent"])
    pezzi = []
    for ch in pd.read_csv(sc.P134 / "giornalieri_raw.csv.gz", usecols=["ent", "data", "o", "c"], chunksize=500_000, parse_dates=["data"]):
        pezzi.append(ch[ch["ent"].isin(ents)])
    nuove = pd.concat(pezzi).drop_duplicates(["ent", "data"]).rename(columns={"o": "o_r", "c": "c_r"})
    a = coppie[coppie["ent"] < 0].merge(vecchie, on="col")
    b = coppie[coppie["ent"] >= 0].merge(nuove, on="ent")
    d = pd.concat([a, b], ignore_index=True)
    d = d[d["data"].dt.to_period("M").dt.to_timestamp() == d["mese"]]
    d = d[(d["data"] >= INIZIO) & (d["data"] <= "2024-12-31")]
    return d.merge(u[["mese", "col", "rango"]], on=["mese", "col"])


def scarica():
    e, s, sc_ = pr.carica()
    d = giorni_del_mese(pr.operazioni(e, "V1", sc_), e)
    f = DATI / "minuti_controllo"
    f.mkdir(exist_ok=True)
    for anno, g_anno in d.groupby(d["data"].dt.year):
        if (f / f"{anno}.csv.gz").exists():
            continue
        righe = []
        for g, x in g_anno.groupby("data"):
            a = pd.Timestamp(f"{g.date()} 09:35", tz=sc.NY).isoformat()
            vecchi = sorted(set(x.loc[x["ent"] < 0, "simbolo"]))
            nuovi = sorted(set(x.loc[x["ent"] >= 0, "simbolo"]))
            for lista, asof, fonte in ((vecchi, None, "oggi"), (nuovi, str(g.date()), "asof"), (nuovi, None, "nuovi_oggi")):
                for i in range(0, len(lista), 100):
                    for r in sc.barre(lista[i:i + 100], "5Min", a, a, asof=asof):
                        righe.append((str(g.date()), r[0], r[2], fonte))
        pd.DataFrame(righe, columns=["data", "simbolo", "o", "fonte"]).to_csv(f / f"{anno}.csv.gz", index=False)
        print(anno, len(righe), flush=True)
    print("FINITO")


def per_evento(x: pd.DataFrame) -> dict:
    cop = x["lordo"] - x["lato"] * (x["spy_c"] / x["spy_9:35"] - 1)
    return {"eventi": len(x), "lordo_pb": x["lordo"].mean() * 1e4, "netto_pb": x["netto"].mean() * 1e4, "coperto_lordo_pb": cop.mean() * 1e4,
            "coperto_netto_pb": (cop - x["costo"]).mean() * 1e4, "positivi_lordi": (x["lordo"] > 0).mean(),
            "positivi_netti": (x["netto"] > 0).mean(), "mediana_netta_pb": x["netto"].median() * 1e4}


def tutti_gli_eventi(e, v, sc_, entrata):
    """Come pr.operazioni ma senza il tetto dei 10."""
    posti, pr.POSTI = pr.POSTI, 100000
    try:
        return pr.operazioni(e, v, sc_, entrata=entrata)
    finally:
        pr.POSTI = posti


def main():
    e, s, sc_ = pr.carica()
    salto_spy = s["salto"]
    righe, conti = [], []
    for v in pr.VARIANTI:
        for entrata in ("9:35", "9:31", "10:00", "riapertura"):
            x = tutti_gli_eventi(e, v, sc_, entrata)
            if entrata != "9:35":                      # la colonna spy della copertura segue l'ora d'entrata
                x = x.assign(**{"spy_9:35": x[f"spy_{entrata}"]})
            parti = {"tutto": x, "2016-2022": x[x["data"].dt.year <= 2022], "2023-2024": x[x["data"].dt.year >= 2023]}
            if entrata == "9:35":
                sp = salto_spy.reindex(x["data"]).to_numpy()
                parti |= {"spy_apre_sotto_-2%": x[sp <= -0.02], "spy_apre_sopra_-2%": x[sp > -0.02]}
                parti |= {str(a): g for a, g in x.groupby(x["data"].dt.year)}
                parti |= {"lunghi": x[x["lato"] > 0], "corti": x[x["lato"] < 0]}
            for nome, g in parti.items():
                if len(g):
                    righe.append({"variante": v, "entrata": entrata, "parte": nome} | per_evento(g))
            ops = pr.operazioni(e, v, sc_, entrata=entrata)
            serie = pr.conto(ops, s)
            for nome, m in (("tutto", serie.index.year > 0), ("2016-2022", serie.index.year <= 2022), ("2023-2024", serie.index.year >= 2023)):
                conti.append({"variante": v, "entrata": entrata, "parte": nome, "annuo_conto": pr.composto(serie[m]),
                              "annuo_spy": pr.composto(s["r"][m]), "discesa_conto": pr.discesa(serie[m]), "discesa_spy": pr.discesa(s["r"][m]),
                              "sharpe_oltre_contanti": pr.es.sharpe((serie - pr.contanti_giornalieri(serie.index))[m])})
    pd.DataFrame(righe).to_csv(RIS / "accanto_per_evento.csv", index=False)
    pd.DataFrame(conti).to_csv(RIS / "accanto_entrate_e_periodi.csv", index=False)

    # costi: entrata x0 (nessuna), x1, x2 (regola), x3, x5; uscita all'asta 0,5 / 1 / 2 punti base
    costi = []
    for v in pr.VARIANTI:
        for nome, kw in (("entrata_x0", dict(molt_entrata=0)), ("entrata_x1", dict(molt_entrata=1)), ("regola_x2", {}),
                         ("entrata_x3", dict(molt_entrata=3)), ("entrata_x5", dict(molt_entrata=5)), ("uscita_0.5pb", dict(uscita_fissa=0.5e-4)),
                         ("uscita_1pb", dict(uscita_fissa=1e-4)), ("uscita_2pb", dict(uscita_fissa=2e-4))):
            ops = pr.operazioni(e, v, sc_, **kw)
            x = pr.conto(ops, s)
            costi.append({"variante": v, "caso": nome, "annuo_conto": pr.composto(x), "annuo_spy": pr.composto(s["r"]),
                          "costo_medio_pb": ops["costo"].mean() * 1e4, "lordo_medio_pb": ops["lordo"].mean() * 1e4})
    pd.DataFrame(costi).to_csv(RIS / "accanto_costi.csv", index=False)

    # correlazioni della parte a eventi (conto meno SPY) con le promosse
    r = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    altre = {13: ("serie_1.csv", "netto"), 20: ("chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"),
             50: ("serie_nette.csv.gz", "B3_VIX9D_sopra_VIX_fuori"), 56: ("rendimenti_giornalieri.csv", "4"),
             88: ("rendimenti_giornalieri.csv", "V3_sul_conto"), 96: ("rendimenti_giornalieri.csv", "V4"),
             116: ("rendimenti_giornalieri.csv", "V5")}
    corr = []
    for n, (f, col) in altre.items():
        d = pd.read_csv(RIC / f"prova_{n:03d}" / "risultati" / f, index_col=0, parse_dates=True)
        if col not in d:
            simili = [c for c in d.columns if col in str(c)]
            if len(simili) != 1:
                corr.append({"prova": n, "nota": "colonna non trovata"})
                continue
            col = simili[0]
        y = pd.to_numeric(d[col], errors="coerce").dropna()
        y = y[y.index <= "2024-12-31"]
        for v in pr.VARIANTI:
            j = pd.concat([(r[v] - r["SPY"]).rename("a"), r[v].rename("c"), y.rename("x")], axis=1, join="inner")
            corr.append({"prova": n, "variante": v, "giorni": len(j), "corr_parte_eventi": j["a"].corr(j["x"]), "corr_conto": j["c"].corr(j["x"])})
    pd.DataFrame(corr).to_csv(RIS / "accanto_correlazioni.csv", index=False)

    caso(e, s, sc_)


def caso(e, s, sc_):
    ops = pr.operazioni(e, "V1", sc_)
    d = giorni_del_mese(ops, e)
    m = pd.concat([pd.read_csv(f, parse_dates=["data"], dtype={"simbolo": str}, keep_default_na=False)
                   for f in sorted((DATI / "minuti_controllo").glob("*.csv.gz"))]).drop_duplicates(["data", "simbolo", "fonte"])
    k = d.merge(m, on=["data", "simbolo"])
    k = k[((k["ent"] < 0) & (k["fonte"] == "oggi")) | ((k["ent"] >= 0) & (k["fonte"] != "oggi"))].copy()
    # stessa serie scelta dell'evento: la barra delle 9:35 deve stare entro il 15% dall'apertura giornaliera dello stesso giorno
    k["dist"] = (k["o"] / k["o_r"] - 1).abs()
    k = k[k["dist"] <= 0.15].sort_values("dist").drop_duplicates(["data", "col"])
    k["r"] = k["c_r"] / k["o"] - 1
    k["costo"] = [2 * sc_[(pr.fascia(a), g.year)] + pr.C_USCITA[a <= 100] + pr.SEC for a, g in zip(k["rango"], k["data"])]
    pool = {c: g[["data", "r", "costo"]] for c, g in k.groupby(["col", "mese"])}
    o = ops.assign(mese=ops["data"].dt.to_period("M").dt.to_timestamp())
    cand, senza = [], 0
    for t in o.itertuples():
        g = pool.get((t.col, t.mese))
        g = g[g["data"] != t.data] if g is not None else None
        if g is None or g.empty:
            senza += 1
            continue
        cand.append((g["data"].to_numpy(), g["r"].to_numpy(), g["costo"].to_numpy(), t.netto, t.lordo))
    n = np.array([len(c[0]) for c in cand])
    inizio = np.concatenate([[0], np.cumsum(n)[:-1]])
    giorni = np.concatenate([c[0] for c in cand])
    rr, cc = np.concatenate([c[1] for c in cand]), np.concatenate([c[2] for c in cand])
    indice = s.index.get_indexer(pd.DatetimeIndex(giorni))
    rng = np.random.default_rng(pr.SEME)
    righe = []
    spy_r = s["r"].to_numpy()
    for _ in range(ESTRAZIONI):
        i = inizio + rng.integers(0, n)
        netto = rr[i] - cc[i]
        somma = np.bincount(indice[i], weights=netto * pr.PESO, minlength=len(s))
        x = spy_r + somma
        righe.append((rr[i].mean() * 1e4, netto.mean() * 1e4, float(np.prod(1 + x) ** (252 / len(x)) - 1)))
    z = pd.DataFrame(righe, columns=["lordo_pb", "netto_pb", "annuo_conto"])
    z.to_csv(RIS / "accanto_caso.csv", index=False)
    lordo_v1 = np.mean([c[4] for c in cand]) * 1e4
    netto_v1 = np.mean([c[3] for c in cand]) * 1e4
    xv = pr.composto(pr.conto(ops, s))
    print(f"caso: operazioni {len(cand)} (senza altri giorni {senza}); lordo V1 {lordo_v1:.1f} pb contro {z['lordo_pb'].mean():.1f} "
          f"(95% {z['lordo_pb'].quantile(0.95):.1f}), quota di estrazioni >= V1 {(z['lordo_pb'] >= lordo_v1).mean():.3f}; netto V1 {netto_v1:.1f} "
          f"contro {z['netto_pb'].mean():.1f}; conto V1 {xv*100:.2f}% contro {z['annuo_conto'].mean()*100:.2f}% "
          f"(95% {z['annuo_conto'].quantile(0.95)*100:.2f}%)")


if __name__ == "__main__":
    scarica() if "scarica" in sys.argv else main()
