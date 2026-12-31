"""Prova 275: legame fra il titolare del brevetto e la società (numero SEC), per uguaglianza esatta del nome normalizzato (AMBIGUITA.md, punti 4-6).
Uso: python3 -m stock.ricerca.prova_275.nomi   ->  dati/p275/legame_titolari.parquet (titolare, cik, chiave, nome_sec)"""
import re
from pathlib import Path
import pandas as pd

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
G = D / "p275"
TOLTE = set("INC CORP CO LTD LLC PLC HOLDINGS GROUP THE DE INCORPORATED CORPORATION COMPANY LIMITED".split())


def normale(nome):
    s = str(nome).upper().replace("/DE/", " ")
    s = re.sub(r"[.'’]", "", s)
    return " ".join(p for p in re.sub(r"[^0-9A-Z]+", " ", s).split() if p not in TOLTE)


def nomi_sec(ciks):
    R = []
    with open(G / "cik-lookup-data.txt", encoding="latin-1") as f:
        for riga in f:
            p = riga.rstrip().rsplit(":", 2)
            if len(p) == 3 and p[1].isdigit() and int(p[1]) in ciks:
                R.append((int(p[1]), p[0]))
    return pd.DataFrame(R, columns=["cik", "nome_sec"])


def main():
    ciks = set(pd.read_parquet(D / "legame_serie.parquet", columns=["cik"]).cik.astype(int))
    S = nomi_sec(ciks)
    S["chiave"] = S.nome_sec.map(normale)
    S = S[S.chiave != ""].drop_duplicates(["cik", "chiave"])
    T = pd.DataFrame(dict(titolare=pd.read_parquet(G / "assegni.parquet", columns=["titolare"]).titolare.cat.categories))
    T["chiave"] = T.titolare.map(normale)
    L = T[T.chiave != ""].merge(S, on="chiave")[["titolare", "cik", "chiave", "nome_sec"]]
    L.to_parquet(G / "legame_titolari.parquet", index=False)
    q = L.groupby("chiave").cik.nunique()
    print("società quotate con serie", len(ciks), "| con nome SEC", S.cik.nunique(), "| titolari legati", L.titolare.nunique(), "| società con un titolare", L.cik.nunique(),
          "| nomi uguali per più società", int((q > 1).sum()))


if __name__ == "__main__":
    main()
