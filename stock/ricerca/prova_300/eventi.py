"""Dai segni delle lettere agli eventi delle versioni. Il conteggio viene prima di ogni rendimento."""
import re
from pathlib import Path
import pandas as pd
from candidati import P, scambi

QUI = Path(__file__).parent


def adsh(f):
    return re.search(r"(\d{10}-\d{2}-\d{6})", f).group(1)


def eventi():
    c = pd.read_csv(P / "candidati.csv", parse_dates=["giorno"])
    L = pd.read_csv(P / "lettere.csv", dtype={"sic": str})
    e = scambi()
    e = e[e.sc.isin(c.sc)].assign(adsh=lambda x: x.file.map(adsh))
    ft = set(pd.read_csv(P / "tema.csv", header=None)[0])
    a = L.groupby("sc").annuale.max(); tt = L.groupby("sc").tema.max(); veicolo = set(L.sc[L.sic.fillna("").str.startswith("6770")])
    ricerca = e.assign(h=e.adsh.isin(ft)).groupby("sc").h.max()
    c = c[c.sc.isin(L.sc) & ~c.sc.isin(veicolo)].copy()
    c["annuale"] = c.sc.map(a).astype(int); c["tema_testo"] = c.sc.map(tt).astype(int); c["tema_ricerca"] = c.sc.map(ricerca).astype(int)
    c["tema"] = c[["tema_testo", "tema_ricerca"]].max(axis=1)
    # quanto la ricerca a testo intero ritrova le lettere lette
    L = L.assign(h=L.file.map(adsh).isin(ft))
    controllo = dict(lette=len(L), tema_nel_testo=int(L.tema.sum()), di_queste_trovate_dalla_ricerca=int(L.h[L.tema == 1].sum()),
                     trovate_dalla_ricerca_ma_non_nel_testo=int(L.h[L.tema == 0].sum()), senza_testo=int((L.lungo < 200).sum()))
    return c[c.annuale == 1].copy(), controllo


if __name__ == "__main__":
    c, k = eventi()
    c.to_csv(QUI / "eventi.csv", index=False)
    v1 = c[c.tema == 1]; v2 = c[c.upload >= 2]
    t = pd.DataFrame({"V1": v1.groupby(v1.giorno.dt.year).size(), "V2": v2.groupby(v2.giorno.dt.year).size()}).reindex(range(2016, 2025)).fillna(0).astype(int)
    t.to_csv(QUI / "conteggio.csv")
    print(k); print(t.T.to_string()); print("V1", len(v1), "minimo l'anno", t.V1.min(), "V2", len(v2))
