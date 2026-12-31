"""Prima occhiata (nessun rendimento): quali società con volumi alti cadono nelle regole sui nomi di prova_280/nomi.py, per rivederle a mano."""
import glob
import numpy as np, pandas as pd
from stock.ricerca.prova_282.comune import *
from stock.ricerca.serie_complete import barre, attacca_serie
from stock.ricerca.prova_280.nomi import fondo, altro, estera


def societa():
    """cik -> SIC ultimo e tutti i nomi; e la tabella dei bilanci annuali (cik, accettato, form)."""
    F = []
    for f in sorted(glob.glob(str(DATI / "conti" / "*.parquet"))):
        if not "2014q1" <= f[-14:-8] <= "2024q4":
            continue
        d = pd.read_parquet(f, columns=["adsh", "cik", "name", "sic", "form", "accettato"])
        F.append(d[d.accettato <= FINE + pd.Timedelta(1, "D")].drop_duplicates("adsh"))
    F = pd.concat(F).drop_duplicates("adsh").sort_values("accettato")
    sic = pd.to_numeric(F.drop_duplicates("cik", keep="last").set_index("cik").sic, errors="coerce").fillna(0).astype(int).to_dict()
    nomi = F.groupby("cik")["name"].agg(lambda x: " | ".join(sorted(set(x)))).to_dict()
    ann = F[F.form.str.match(r"(10-K|20-F|40-F)")][["cik", "accettato", "form"]]
    return sic, nomi, ann


def nomi_alpaca():
    return pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()


def main():
    b = barre(["col", "simbolo", "data", "dollari"])
    m = b.groupby("col").agg(simbolo=("simbolo", "first"), dol=("dollari", "median"), data=("data", "max")).reset_index()
    m = m[m.dol > 2e7]
    mm = b[b.col.isin(set(m.col))].groupby("col").data.quantile(0.5, interpolation="nearest")
    m["data"] = m.col.map(mm)
    m = attacca_serie(m)
    sic, nomi, ann = societa()
    al = nomi_alpaca()
    righe = []
    for x in m.itertuples():
        c = None if pd.isna(x.cik) else int(x.cik)
        n = str(al.get(x.simbolo, "")) + " || " + str(nomi.get(c, ""))
        motivo = "senza_societa" if c is None else "settore" if sic.get(c) in (6221, 6722, 6726) else "fondo" if fondo(n) else "non_ordinaria" if altro(str(al.get(x.simbolo, ""))) else "estera" if estera(n) else ""
        if motivo:
            righe.append((x.simbolo, motivo, round(x.dol / 1e6), sic.get(c, 0), n[:150]))
    R = pd.DataFrame(righe, columns=["simbolo", "motivo", "milioni", "sic", "nome"]).sort_values("milioni", ascending=False)
    R.to_csv(D / "da_rivedere.csv", index=False)
    print("serie oltre 20 milioni:", len(m), "| segnate:", R.motivo.value_counts().to_dict())
    z = R[(R.motivo.isin(["fondo", "non_ordinaria"])) & (R.sic > 0)]
    print(len(z), "con settore e segnate fondo/non ordinaria")


if __name__ == "__main__":
    main()
