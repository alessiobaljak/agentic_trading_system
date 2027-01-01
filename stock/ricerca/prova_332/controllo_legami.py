"""Prova 332, punto 6 della nota: 30 legami fra mancate consegne e titolo presi a caso fra i casi di V1 (seme 332), prima dei rendimenti.
Per ognuno: tutti i prezzi del file SEC di quel periodo contro la chiusura non corretta della seduta prima, e i due nomi da guardare a mano.
Uso: python3 -m stock.ricerca.prova_332.controllo_legami"""
import glob
import numpy as np, pandas as pd
from stock.ricerca.prova_332.casi import DATI, D, QUI, calendario, barre, scelte


def main():
    K = calendario(); b = barre()[["col", "data", "c_r"]]
    dopo = pd.Series(K[1:], index=K[:-1]); b = b.assign(g=b.data.map(dopo)).dropna(subset=["g"])
    v1 = scelte(pd.read_parquet(D / "eventi_x5.parquet"), "V1")
    L = pd.read_parquet(D / "legame_cusip.parquet")[["cusip", "col"]]
    F = glob.glob(str(DATI / "p280" / "c_*.parquet")) + glob.glob(str(D / "c_*.parquet"))
    c = pd.concat([pd.read_parquet(f).assign(meta=f[-15:-8]) for f in F], ignore_index=True)
    x = v1[["col", "meta", "simbolo", "data"]].merge(L, on="col").merge(c, on=["cusip", "meta"])
    coppie = x[["cusip", "col"]].drop_duplicates().sort_values(["cusip", "col"]).reset_index(drop=True)
    sc = coppie.iloc[np.sort(np.random.default_rng(332).choice(len(coppie), 30, replace=False))]
    ns = pd.read_parquet(DATI / "p280" / "nomi_cusip.parquet"); ns = dict(zip(ns.cusip, ns.nome))
    na = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    R = []
    for r in sc.itertuples():
        y = x[(x.cusip == r.cusip) & (x.col == r.col)]; caso = y.sort_values("data").iloc[len(y) // 2]
        z = y[(y.meta == caso.meta)].drop_duplicates("g").merge(b[b.col == r.col][["g", "c_r"]], on="g", how="left")
        dentro = (z.c_r / z.p - 1).abs() <= 0.005
        R.append(dict(cusip=r.cusip, simbolo=caso.simbolo, periodo=caso.meta, simbolo_file=caso.sim, prezzi=int(z.c_r.notna().sum()), uguali=int(dentro.sum()),
                      prezzo_file=float(z.p.iloc[0]), chiusura=float(z.c_r.iloc[0]), nome_sec=str(ns.get(r.cusip, ""))[:38], nome_alpaca=str(na.get(caso.simbolo, ""))[:38]))
    t = pd.DataFrame(R); t.to_csv(QUI / "controllo_legami.csv", index=False)
    print("coppie nei casi V1:", len(coppie))
    for r in t.itertuples():
        print(r.simbolo, r.simbolo_file, f"{r.uguali}/{r.prezzi}", "|", r.nome_sec[:30], "|", r.nome_alpaca[:30])


if __name__ == "__main__":
    main()
