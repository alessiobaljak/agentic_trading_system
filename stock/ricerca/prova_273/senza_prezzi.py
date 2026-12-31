"""Prova 273: quante società che passerebbero i filtri di bilancio non hanno una serie di prezzi legata (per anno). Solo conteggi.
Uso: python3 -m stock.ricerca.prova_273.senza_prezzi"""
import os, sys
import pandas as pd
from stock.ricerca.legame import legame
from stock.ricerca.prova_273.dati import D, QUI, C, ANT, MODULI, bilanci, vicina


def main():
    cik = set()
    for f in sorted((D / "conti_voci").glob("20*.parquet")):
        cik |= set(pd.read_parquet(f, columns=["cik"], filters=[("tag", "in", ANT)]).cik)
    ant, att, dep = bilanci(sorted(int(x) for x in cik))
    L = legame()
    serie = set(pd.read_parquet(C / "lungo.parquet", columns=["simbolo"]).simbolo)
    legate = set(L[L.sim.isin(serie)].cik.astype("int64"))
    righe = []
    for u in dep[dep.form.str.startswith("10-K") & (dep.periodo >= "2015-07-01") & (dep.periodo <= "2024-06-30")].itertuples(index=False):
        a, t = ant.get(u.cik, {}), att.get(u.cik, {})
        d = u.periodo
        if not str(u.sic).isdigit() or 6000 <= int(u.sic) <= 6999 or d not in a or d not in t:
            continue
        p, tp = vicina(a, d), vicina(t, d)
        if p is None or tp is None or not t[d] > 0 or not t[tp] > 0 or a[d][0] < 0.02 * t[d] or t[d] / t[tp] - 1 > 0.25:
            continue
        righe.append((u.cik, (u.accettato.year), u.name, t[d], u.cik in legate))
    x = pd.DataFrame(righe, columns=["cik", "anno", "nome", "attivo", "legata"]).drop_duplicates(["cik", "anno"])
    x = x[x.anno.between(2016, 2024)]
    g = x.groupby("anno").agg(passano=("cik", "size"), legate=("legata", "sum"))
    g["senza_prezzi"] = g.passano - g.legate
    g["senza_prezzi_attivo_oltre_1mld"] = x[~x.legata & (x.attivo > 1e9)].groupby("anno").size()
    g.to_csv(QUI / "senza_prezzi.csv")
    x[~x.legata].sort_values("attivo", ascending=False).drop_duplicates("cik").head(60).to_csv(QUI / "senza_prezzi_grandi.csv", index=False)
    print(g.to_string())
    print(" | ".join(x[~x.legata].sort_values("attivo", ascending=False).drop_duplicates("cik").nome.head(30)))


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
