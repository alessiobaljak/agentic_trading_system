"""Prova 359: conta i casi (nessun rendimento). Indici SEC 2015-2024 e serie di casa."""
import gzip, sys, time, random
from pathlib import Path
import numpy as np, pandas as pd, requests

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
TMP = DATI / "p359" / "tmp"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FINE = pd.Timestamp("2024-12-31")


def scarica():
    for a in range(2015, 2025):
        for q in range(1, 5):
            f = TMP / f"master_{a}q{q}.gz"
            if f.exists():
                continue
            r = requests.get(f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/master.gz", headers=UA, timeout=90)
            r.raise_for_status()
            f.write_bytes(r.content)
            time.sleep(2)


def indice():
    R = []
    voluti = {"424B4", "10-K", "10-Q", "S-1", "S-1/A", "S-11", "S-11/A", "F-1", "F-1/A"}
    for f in sorted(TMP.glob("master_*.gz")):
        for riga in gzip.decompress(f.read_bytes()).decode("latin-1").splitlines():
            p = riga.split("|")
            if len(p) == 5 and p[2] in voluti:
                R.append((int(p[0]), p[1], p[2], p[3], p[4]))
    d = pd.DataFrame(R, columns=["cik", "nome", "modulo", "data", "file"])
    d["data"] = pd.to_datetime(d.data)
    return d


def terzo_venerdi(a, m):
    d = pd.Timestamp(a, m, 1)
    return d + pd.Timedelta(days=(4 - d.weekday()) % 7 + 14)


def finestre():
    R = []
    for a in range(2016, 2025):
        for m in (3, 9, 12):
            eff = terzo_venerdi(a, m)
            rank = eff - pd.Timedelta(35, "D")
            if m == 3:
                inizio = terzo_venerdi(a - 1, 12) - pd.Timedelta(35, "D")
            elif m == 9:
                d = pd.Timestamp(a, 5, 1)
                inizio = d + pd.Timedelta(days=(4 - d.weekday()) % 7 + 7)
            else:
                inizio = terzo_venerdi(a, 9) - pd.Timedelta(35, "D")
            R.append((eff, rank, inizio, eff - pd.Timedelta(14, "D")))
    return R


def casi():
    d = indice()
    p = d[d.modulo == "424B4"].sort_values("data")
    s = d[d.modulo.isin(["S-1", "S-1/A", "S-11", "S-11/A"])]
    f = d[d.modulo.isin(["F-1", "F-1/A"])]
    v = d[d.modulo.isin(["10-K", "10-Q"])].groupby("cik").data.min()
    gs = {k: v.data.to_numpy() for k, v in s.groupby("cik")}
    gf = {k: v.data.to_numpy() for k, v in f.groupby("cik")}
    b = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "simbolo", "data", "c_r", "dollari"])
    b = b[(b.data <= FINE) & (b.dollari > 0)].sort_values(["col", "data"])
    prima = b.groupby("col").data.min()
    L = pd.read_parquet(DATI / "legame_tutte.parquet", columns=["col", "cik"]).drop_duplicates()
    L = L.assign(prima=prima.reindex(L.col).to_numpy()).dropna()
    per_cik = {k: list(zip(v.col, v.prima)) for k, v in L.groupby("cik")}
    gb = {k: v for k, v in b.groupby("col")}
    conta = dict(moduli_424B4=len(p), domestiche=0, con_serie_nuova=0)
    R, visti = [], set()
    for x in p.itertuples():
        if x.cik in visti:
            continue
        lim = x.data - pd.Timedelta(540, "D")
        ha = lambda g: x.cik in g and ((g[x.cik] <= np.datetime64(x.data)) & (g[x.cik] >= np.datetime64(lim))).any()
        if not ha(gs) or ha(gf):
            continue
        if x.cik in v.index and (x.data - v[x.cik]).days > 180:
            continue
        conta["domestiche"] += 1
        vicine = [(c, t) for c, t in per_cik.get(x.cik, []) if -3 <= (t - x.data).days <= 7 and t >= pd.Timestamp("2016-01-11")]
        if not vicine:
            continue
        conta["con_serie_nuova"] += 1
        visti.add(x.cik)
        col, t0 = min(vicine, key=lambda z: z[1])
        R.append((x.cik, x.nome, col, t0, x.data, x.file))
    c = pd.DataFrame(R, columns=["cik", "nome", "col", "primo", "prospetto", "file"])
    c = c.sort_values("primo").drop_duplicates("col")
    righe = []
    scarti = dict(nome=0, veicolo=0, fuori_finestra=0, poche_sedute=0, prezzo=0, scambi=0)
    F = finestre()
    for x in c.itertuples():
        n = " " + x.nome.upper().replace(",", " ") + " "
        if "ACQUISITION" in n or " L.P. " in n or " LP " in n or " FUND " in n or any(k in n for k in (" LTD", " PLC", " N.V", " S.A", " AG ")):
            scarti["nome"] += 1
            continue
        g = gb[x.col]
        primi = g.c_r.to_numpy()[:5]
        if ((primi >= 9.5) & (primi <= 10.8)).all():
            scarti["veicolo"] += 1
            continue
        fin = [(e, r, i, en) for e, r, i, en in F if i < x.primo <= r]
        if not fin:
            scarti["fuori_finestra"] += 1
            continue
        eff, rank, _, entrata = fin[0]
        h = g[g.data <= rank]
        if len(h) < 5:
            scarti["poche_sedute"] += 1
            continue
        if h.c_r.iloc[-1] < 5:
            scarti["prezzo"] += 1
            continue
        if h.dollari.tail(20).median() < 2e6:
            scarti["scambi"] += 1
            continue
        righe.append((eff, x.nome, g.simbolo.iloc[0], x.primo, x.prospetto, float(h.c_r.iloc[-1]), float(h.dollari.tail(20).median() / 1e6), len(h), x.file))
    z = pd.DataFrame(righe, columns=["effettiva", "nome", "simbolo", "primo", "prospetto", "prezzo", "milioni", "sedute", "file"])
    z.to_csv(TMP / "casi.csv", index=False)
    print(conta, "uniche", len(c))
    print(scarti, "casi", len(z))
    print(z.groupby(z.effettiva.dt.year).size().to_dict())
    n = z.groupby("effettiva").size()
    print("per finestra: finestre", len(n), "mediana", n.median(), "min", n.min(), "max", n.max(), "con almeno 5", int((n >= 5).sum()))
    print("senza casi", [str(e[0].date()) for e in F if e[0] not in n.index])
    print(n.to_string().replace("\n", " | "))
    random.seed(359)
    for i in sorted(random.sample(range(len(z)), 10)):
        r = z.iloc[i]
        print(r.simbolo, r["nome"], str(r.prospetto.date()), str(r.primo.date()), str(r.effettiva.date()), round(r.prezzo, 2), round(r.milioni, 1), r.sedute)


if __name__ == "__main__":
    scarica()
    casi()
