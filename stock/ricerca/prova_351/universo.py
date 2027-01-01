"""Prova 351: società estere (moduli 6-K) e universo del mese. Uso: python3 -m stock.ricerca.prova_351.universo sei_k | universo"""
import gzip, sys
import numpy as np, pandas as pd
from stock.ricerca.serie_complete import attacca_serie
from stock.ricerca.prova_351.comune import DATI, D, T, FINE, sec, salva


def sei_k():
    """Dagli indici trimestrali della SEC: chi ha depositato un 6-K e quando (2015-2024)."""
    T.mkdir(parents=True, exist_ok=True)
    righe = []
    for a in range(2015, 2025):
        for q in range(1, 5):
            f = T / f"sk_{a}_{q}.parquet"
            if not f.exists():
                r = sec(f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/master.gz")
                r.raise_for_status()
                v = []
                for x in gzip.decompress(r.content).decode("latin-1").splitlines():
                    p = x.split("|")
                    if len(p) == 5 and p[2] in ("6-K", "6-K/A"):
                        v.append((int(p[0]), p[3]))
                salva(pd.DataFrame(v, columns=["cik", "data"]), f)
            righe.append(pd.read_parquet(f))
    d = pd.concat(righe)
    d["data"] = pd.to_datetime(d.data)
    salva(d[d.data <= FINE], D / "sei_k.parquet")
    print("6-K:", len(d), "società", d.cik.nunique())


def universo():
    b = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "simbolo", "data", "c_r", "dollari"])
    b = b[(b.dollari > 0) & (b.data <= FINE)].sort_values(["col", "data"]).reset_index(drop=True)
    # titoli di prova della borsa (stock/README.md)
    prova = b.simbolo.str.match(r"^(CBX|IGZ|ZBZX)") | ((b.simbolo == "IBO") & (b.data < "2019-01-01"))
    b = b[~prova]
    b["adv"] = b.groupby("col")["dollari"].transform(lambda s: s.rolling(60, min_periods=40).mean())
    giorni = pd.DatetimeIndex(sorted(b.data.unique()))
    primi = pd.Series(giorni, index=giorni).groupby(giorni.to_period("M")).first()
    ultimi = {g: giorni[giorni.get_loc(g) - 1] for g in primi if giorni.get_loc(g) > 0}
    u = b[b.data.isin(set(ultimi.values()))].dropna(subset=["adv"])
    u = u[u.c_r >= 5].copy()
    inv = {v: k for k, v in ultimi.items()}
    u["mese"] = u.data.map(inv).dt.to_period("M").astype(str)
    L = pd.read_parquet(DATI / "legame_tutte.parquet")
    u = attacca_serie(u.reset_index(drop=True), L)
    u = u.sort_values(["mese", "adv", "col"], ascending=[True, False, True])
    # quante delle serie più scambiate restano senza società
    u["pos_tutte"] = u.groupby("mese").cumcount() + 1
    senza = u[u.pos_tutte <= 300].assign(s=lambda x: x.cik.isna())
    senza[["mese", "col", "simbolo", "s"]].to_csv(D / "senza_legame.csv", index=False)
    u = u[u.cik.notna()].drop_duplicates(["mese", "cik"])            # una serie per società
    u["pos"] = u.groupby("mese").cumcount() + 1
    u = u[u.pos <= 1000].copy()
    k = pd.read_parquet(D / "sei_k.parquet")
    per = {c: np.sort(x.data.to_numpy()) for c, x in k.groupby("cik")}

    def estera(c, g):                                                # un 6-K nei 365 giorni prima
        v = per.get(c)
        if v is None:
            return False
        i = np.searchsorted(v, np.datetime64(g))
        return bool(i > 0 and v[i - 1] >= np.datetime64(g - pd.Timedelta(days=365)))

    u["estera"] = [estera(int(c), g) for c, g in zip(u.cik, u.data)]
    u["a"] = u.pos <= 300
    u = u.rename(columns={"data": "formata"})
    salva(u[["mese", "col", "simbolo", "cik", "formata", "c_r", "adv", "pos", "a", "estera"]], D / "universo.parquet")
    v = u[~u.estera]
    print("mesi", u.mese.nunique(), u.mese.min(), u.mese.max(), "A media", round(v[v.a].groupby("mese").size().mean()), "C media",
          round(v.groupby("mese").size().mean()), "simboli", v.simbolo.nunique(), "cik", v.cik.nunique())
    print("senza società fra le 300 più scambiate:", round(float(senza.s.mean()), 4))


if __name__ == "__main__":
    {"sei_k": sei_k, "universo": universo}[sys.argv[1]]()
