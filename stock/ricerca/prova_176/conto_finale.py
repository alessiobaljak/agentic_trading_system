"""La V2 sul conto con gli elenchi completi (anche le societa' uscite dalla borsa) e, dove asta e barra distano oltre il 5%, il prezzo peggiore per noi. Azioni intere, interessi compresi. Uso: python3 -m stock.ricerca.prova_176.conto_finale"""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_vero import conto, riga
RIS = Path(__file__).with_name("risultati"); TAV = {"sviluppo": Q.DATI / "p176d" / "tavola.parquet", "chiuso": Q.DATI / "p176x" / "tavola_completo.parquet"}


def prudente(Z):
    """Peggiore fra asta e barra per il lato che il modello sceglie: la V2 alta compra, la bassa vende."""
    Z.loc[(Z.sim == "LK") | Z.sim.str.startswith("LK~"), "y"] = Z.y.where(Z.g != "2020-04-06", -.43)          # sospesa e riaperta a 2,52 $ (revisore, Basso 2)
    Z["ch"] = Z.ch.where((Z.ch / Z.P1 - 1).abs() <= .15, Z.P1)                                                # grandezza della posizione mai su un'asta sbagliata (Basso 3)
    w = (Z.y - Z.yb).abs() > .05; su = Z.V2 > Z.groupby("g").V2.transform("median"); return Z.assign(y=Z.y.where(~w, np.where(su, np.minimum(Z.y, Z.yb), np.maximum(Z.y, Z.yb))))



def pulita(Z):
    """prudente() con le due correzioni del revisore del 26/12/2026 (prova 197): BHVN comprata in contanti il 3/10/2022 (il simbolo e' passato alla societa' nuova: la notte vale circa zero, non -95%) e la stessa societa' tenuta con due simboli (FI/FISV, BK/BNY...). Le prove fino alla 192 usano prudente()."""
    Z = prudente(Z); Z.loc[(Z.sim == "BHVN") & (Z.g == "2022-10-03"), ["y", "yb"]] = 0.0; return Z[~(Z.duplicated(["g", "P1", "ch"], keep="first") & Z.ch.notna())]


if __name__ == "__main__":
    pd.set_option("display.width", 240, "display.max_columns", 30); R, S = {}, {}
    spy = pd.concat([pd.read_parquet(Q.DATI / f"p172_{e}.parquet", columns=["g", "spy_cc"]) for e in TAV]).drop_duplicates("g").set_index("g").spy_cc
    for et, f in TAV.items():
        Z = prudente(pd.read_parquet(f)); R[(et, "SPY tenuto")] = riga(spy.reindex(np.sort(Z.g.unique())).dropna())
        for L in (1, 1.5, 2):
            for e in (0, 1e-4, 2e-4):
                x, i = conto(Z, 1e4, L, 25, e); k = f"10 mila $, leva {L}, +{1e4*e:g} pb per lato"; R[(et, k)] = {**riga(x), **{str(a): round(100 * ((1 + v).prod() - 1), 1) for a, v in x.groupby(x.index.year)}, "investito": i}; S[(et, k)] = x
    R = pd.DataFrame(R).T; R.to_csv(RIS / "conto_finale.csv"); pd.concat(S).to_frame("rendimento").to_csv(RIS / "serie_conto_finale.csv.gz"); print(R.round(1).to_string())
