"""Prova 139: profilo dell'archivio (ore, anni, fonti, simboli, data dell'indirizzo). Nessun prezzo."""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
FILE = ["All_external", "nasdaq_exteral_data"]


def pezzi(nome, colonne):
    yield from pd.read_csv(DATI / f"{nome}.csv.gz", usecols=colonne, dtype=str, keep_default_na=False, chunksize=1_000_000)


def main():
    conta, mesi_fonte, url_b = [], [], []
    for nome in FILE:
        for d in pezzi(nome, ["Date", "Stock_symbol", "Url", "Publisher", "lunghezza_testo"]):
            d["anno"] = d["Date"].str[:4]
            d["con_ora"] = d["Date"].str[11:19].ne("00:00:00") & d["Date"].str.len().gt(10)
            d["dominio"] = d["Url"].str.extract(r"://(?:www\.)?([^/]+)", expand=False).fillna("(senza indirizzo)")
            d["file"] = nome
            d["vuoto"] = d["Stock_symbol"].eq("")
            conta.append(d.groupby(["file", "anno", "dominio"]).agg(righe=("Date", "size"), con_ora=("con_ora", "sum"),
                                                                    senza_simbolo=("vuoto", "sum")).reset_index())
            # indirizzi di Benzinga: /aa/mm/ dice quando l'articolo è nato
            m = d["Url"].str.extract(r"benzinga\.com/.*?/(\d\d)/(\d\d)/\d+/")
            ok = m[0].notna()
            if ok.any():
                scarto = ((d.loc[ok, "Date"].str[:4].astype(int) - 2000 - m.loc[ok, 0].astype(int)) * 12
                          + d.loc[ok, "Date"].str[5:7].astype(int) - m.loc[ok, 1].astype(int))
                url_b.append(scarto.value_counts())
    c = pd.concat(conta).groupby(["file", "anno", "dominio"]).sum().reset_index()
    c.to_csv(RIS / "archivio_per_anno_e_sito.csv", index=False)
    u = pd.concat(url_b).groupby(level=0).sum().sort_values(ascending=False)
    u.to_csv(RIS / "benzinga_mesi_di_scarto.csv")
    a = c.groupby(["file", "anno"])[["righe", "con_ora", "senza_simbolo"]].sum()
    print(a[a.index.get_level_values(1) >= "2015"].to_string())
    print("scarto mesi data - indirizzo Benzinga:", u.head(4).to_dict(), "totale", int(u.sum()))


if __name__ == "__main__":
    main()
