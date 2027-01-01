"""Prova 341: depositi candidati (regole 1, 2 e 5 prima delle barre al minuto) e giorno a caso di confronto. Uso: python3 -m stock.ricerca.prova_341.casi"""
import re
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca import vault
from stock.ricerca.prova_341 import ora as O

D = Path(__file__).resolve().parents[1] / "dati"; P = D / "p341"; QUI = Path(__file__).parent; SEME = 341
PROVE = ("CBX", "IGZ", "ZBZX")
FONDI = (r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|\b[23]X\b|Leveraged|Ultra|\bIndex\b|Select Sector|VelocityShares|\bTrust Series\b")


def calendario():
    f = P / "calendario.parquet"
    if not f.exists():
        r = requests.get("https://paper-api.alpaca.markets/v2/calendar", params={"start": "2016-01-01", "end": "2024-12-31"}, timeout=60); r.raise_for_status()
        c = pd.DataFrame(r.json())[["date", "open", "close"]]; c["date"] = pd.to_datetime(c.date); c.to_parquet(f)
    return pd.read_parquet(f)


def universo(barre, L):
    """Tavole sedute x serie: posto per dollari medi delle 20 sedute prima, e chiusura non corretta della seduta prima."""
    b = barre[barre.data <= vault.FINE_SVILUPPO]
    b = b[~b.simbolo.isin(PROVE) & ~((b.simbolo == "IBO") & (b.data.dt.year <= 2018))]
    n = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondi = set(n.index[n.str.contains(FONDI, case=False, regex=True)]); veri = set(L.col[L.tipo.isin(["forte", "confermato"])])
    b = b[~(b.simbolo.isin(fondi) & ~b.col.isin(veri))]
    dol = b.pivot(index="data", columns="col", values="dollari").astype("float32")
    posto = dol.rolling(20, min_periods=15).mean().shift(1).rank(axis=1, ascending=False)
    prima = b.pivot(index="data", columns="col", values="c_r").astype("float32").shift(1)
    return posto, prima, dol.notna()


def main():
    P.mkdir(parents=True, exist_ok=True)
    barre = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "simbolo", "data", "c_r", "dollari"]); L = pd.read_parquet(D / "legame_tutte.parquet")
    nome = barre.groupby("col").simbolo.first(); posto, prima, cisono = universo(barre, L); del barre
    cal = calendario(); intere = set(cal.date[cal.close == "16:00"])
    d = O.in_finestra(O.depositi()); n0 = len(d); d = d[d.giorno.isin(intere)]; n1 = len(d)
    x = d.merge(L[["col", "cik", "da", "a"]], on="cik"); x = x[(x.giorno >= x.da) & (x.giorno <= x.a) & x.col.isin(posto.columns)]
    i, j = posto.index.get_indexer(x.giorno), posto.columns.get_indexer(x.col)
    ok = (i >= 0) & (j >= 0); x = x[ok]; i, j = i[ok], j[ok]
    x["posto"] = posto.to_numpy()[i, j]; x["chiusura_prima"] = prima.to_numpy()[i, j]; x["scambiato"] = cisono.to_numpy()[i, j]
    x = x[x.scambiato & (x.posto <= 1500)].sort_values("posto").drop_duplicates(["cik", "acc"]); n2 = len(x)
    x = x[x.chiusura_prima >= 5].copy(); x["simbolo"] = nome.reindex(x.col).to_numpy(); x["tipo"] = "caso"
    x = x.sort_values(["ora", "cik", "acc"])[["tipo", "cik", "acc", "ora", "giorno", "col", "simbolo", "posto", "chiusura_prima"]]
    # giorno a caso della stessa serie, senza alcun deposito della società
    tutti = pd.read_parquet(D / "p184" / "depositi.parquet", columns=["cik", "utc"]); tutti = tutti[tutti.cik.isin(set(x.cik))]
    tutti["g"] = tutti.utc.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    con = tutti.groupby("cik").g.agg(set).to_dict()
    entra = (posto <= 1500) & (prima >= 5) & cisono; entra = entra[entra.index.isin(intere)]
    vita = L.groupby(["cik", "col"]).agg(da=("da", "min"), a=("a", "max")); rng = np.random.default_rng(SEME); R = []; giorni = {}
    for r in x.itertuples():
        k = (r.cik, r.col)
        if k not in giorni:
            g = entra.index[entra[r.col].to_numpy()]; v = vita.loc[k]
            giorni[k] = [t for t in g[(g >= v.da) & (g <= v.a)] if t not in con.get(r.cik, set())]
        if not giorni[k]: continue
        t = giorni[k][int(rng.integers(len(giorni[k])))]
        R.append(("caso_a_sorte", r.cik, r.acc, t + (r.ora - r.giorno), t, r.col, r.simbolo, float(posto.at[t, r.col]), float(prima.at[t, r.col])))
    y = pd.DataFrame(R, columns=x.columns)
    pd.concat([x, y], ignore_index=True).to_parquet(P / "candidati.parquet", index=False)
    senza = len(set(L.cik.dropna().astype(int)) - set(pd.read_parquet(D / "p184" / "depositi.parquet", columns=["cik"]).cik))
    print("depositi in finestra", n0, "| in seduta intera", n1, "| fra le 1500", n2, "| con prezzo >= 5", len(x), "| a sorte", len(y))
    print("per anno", x.giorno.dt.year.value_counts().sort_index().to_dict())
    print("giorni da scaricare", pd.concat([x.giorno, y.giorno]).nunique(), "| simboli", x.simbolo.nunique(), "| società del legame senza depositi", senza, "su", L.cik.nunique())


if __name__ == "__main__":
    main()
