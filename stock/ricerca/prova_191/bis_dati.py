"""Prova 191 bis: simboli e prezzi delle decisioni nuove. Uso: python3 -m stock.ricerca.prova_191.bis_dati simboli | prezzi raw|all"""
import sys
import pandas as pd
from stock.ricerca.prova_184.scarica import moduli
from stock.ricerca.prova_070.bis_dati import scegli_simbolo
from stock.ricerca.prova_191 import dati as P
from stock.ricerca.prova_191.scarica import D

B = P.B


def decisioni() -> pd.DataFrame:
    return pd.read_csv(D / "bis_decisioni.csv.gz", parse_dates=["noto", "data", "data_prima"])


def simboli():
    t = decisioni(); m = moduli(); m = m[m.cik.isin(set(t.cik))]
    per = {c: g for c, g in m.groupby("cik")}; vuoto = m.iloc[:0]
    t["simbolo"] = [scegli_simbolo(per.get(c, vuoto), n.normalize())[0] for c, n in zip(t.cik, t.noto)]
    t[["id", "cik", "simbolo"]].to_csv(D / "bis_simboli.csv", index=False)
    print("decisioni", len(t), "con simbolo", int((t.simbolo != "").sum()), "simboli", t.simbolo[t.simbolo != ""].nunique())


def con_simbolo() -> pd.DataFrame:
    s = pd.read_csv(D / "bis_simboli.csv", keep_default_na=False, dtype={"simbolo": str})
    return decisioni().merge(s[["id", "simbolo"]], on="id")


def chiavi() -> pd.DataFrame:
    """(società, simbolo) -> data «asof» dei file. Si riusa quella della 191 (file già scaricati), altrimenti l'ultimo annuncio."""
    t = con_simbolo(); t = t[(t.simbolo != "") & (t.data >= "2017-01-01")]
    k = t.groupby(["cik", "simbolo"]).noto.max().dt.strftime("%Y-%m-%d").reset_index(name="asof")
    vecchie = P.chiavi().set_index(["cik", "simbolo"])["asof"].to_dict()
    k["asof"] = [vecchie.get((c, s), a) for c, s, a in zip(k.cik, k.simbolo, k["asof"])]
    return k


def prezzi(tipo):
    B.mkdir(exist_ok=True); k = chiavi()
    lista = pd.concat([k[["simbolo", "asof"]], pd.DataFrame([("XBI", "2024-12-31"), ("SPY", "2024-12-31")], columns=["simbolo", "asof"])]).drop_duplicates()
    nuovi = 0
    for x in lista.itertuples():
        nuovi += P.una(x.simbolo, x.asof, tipo)
    print("FINITO", tipo, len(lista), "scaricati", nuovi)


if __name__ == "__main__":
    simboli() if sys.argv[1] == "simboli" else prezzi(sys.argv[2])
