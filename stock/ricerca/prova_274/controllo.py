"""Prova 274: 20 segnali a caso da ricontrollare a mano. Uso: python3 -m stock.ricerca.prova_274.controllo <seme>
Per ciascuno: i valori usati, i valori che lo stesso bilancio scrive per i due anni, le altre voci e la storia. Scrive controllo_<seme>.txt."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_274 import segnali as G

QUI = Path(__file__).parent


def main(seme):
    S = pd.read_parquet(G.USCITA / "segnali.parquet")
    M = pd.read_parquet(G.USCITA / "membri_V1.parquet", columns=["cik", "deposito", "sim"])
    A = S[S.aumento].merge(M.drop_duplicates(["cik", "deposito"]).rename(columns={"deposito": "depositato"}), on=["cik", "depositato"])
    scelti = A.sample(20, random_state=seme).sort_values("nome")
    d = G.voci(); d = d[d.cik.isin(set(scelti.cik))]
    mil = lambda v: "-" if pd.isna(v) else f"{v / 1e6:,.1f}"
    corto = {G.RS[0]: "rs", G.RS[1]: "rsEsc", "ResearchAndDevelopmentInProcess": "inProc", "Assets": "att", "Revenues": "ric", G.RICAVI[1]: "ricC606", "SalesRevenueNet": "vend"}
    R = []
    for n, r in enumerate(scelti.itertuples(), 1):
        x = d[d.cik == r.cik]
        R.append(f"--- {n}. {r.nome} [{r.sim}] sic {r.sic} {r.modulo} bilancio {r.periodo:%Y-%m-%d} depositato {r.depositato:%Y-%m-%d} adsh {r.adsh}")
        R.append(f"usati: rs {mil(r.rs)} prima {mil(r.rs1)} | attivo {mil(r.attivo)} prima {mil(r.attivo1)} | ricavi {mil(r.ricavi)} | rs/att {r.rs_attivo:.3f} rs/ric {r.rs_ricavi:.3f} cresc {r.cresc:.3f} cresc/att {r.cresc_attivo:.3f} | voci {corto[r.voce]} {corto[r.voce1]}")
        y = x[x.adsh == r.adsh]
        R.append("nello stesso bilancio: " + "; ".join(f"{corto[a.tag]} {a.data:%y%m} {mil(a.value)}" for a in y.sort_values(["tag", "data"]).itertuples()))
        h = x.drop_duplicates(["tag", "data"])
        h = h[h.data.between(r.periodo - pd.DateOffset(years=4), r.periodo + pd.DateOffset(years=3))]
        for t, z in h.groupby("tag"):
            R.append(f"storia {corto[t]}: " + ", ".join(f"{a.data:%y%m}={mil(a.value)}" for a in z.sort_values("data").itertuples()))
    (QUI / f"controllo_{seme}.txt").write_text("\n".join(R) + "\n")
    print("scritti", len(scelti), "casi su", len(A), "segnali usati")


if __name__ == "__main__":
    main(int(sys.argv[1]))
