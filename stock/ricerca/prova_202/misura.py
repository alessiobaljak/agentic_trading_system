"""Misura 202 (REGOLE.md): la V0 della 197 con il listino a scaglioni di Interactive Brokers. Uso: python3 -m stock.ricerca.prova_202.misura"""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, pulita
from stock.ricerca.prova_194.prova import ann, dis
from stock.ricerca.prova_197.prova import scegli, serie as elite
RIS = Path(__file__).with_name("risultati"); N, BORSA = 10, .0017


def ordine(q, prezzo): return np.where(q > 0, np.minimum(np.maximum(.0035 * q, .35), .01 * q * prezzo) + BORSA * q, 0.0)


def serie(Z, K):
    cal = pd.DatetimeIndex(np.sort(Z.g.unique())); c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0); fetta = K / 2 / N; f = scegli(Z[Z.P1 * 1.01 <= fetta], N, False); q = np.floor(fetta / (f.P1 * 1.01)); v = q * f.ch; com = 2 * ordine(q, f.ch)
    x = v * (f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, Q.PRESTITO / 360 * f.giorni, 0) - 2e-4) - com; return x.groupby(f.g).sum().reindex(cal).fillna(0) / K + .5 * c, com.sum() / len(cal) * 252


def main():
    pd.set_option("display.width", 220); R = {}; spy = pd.concat([pd.read_parquet(Q.DATI / f"p172_{e}.parquet", columns=["g", "spy_cc"]) for e in TAV]).drop_duplicates("g").set_index("g").spy_cc
    for et, fi in TAV.items():
        Z = pulita(pd.read_parquet(fi)); w = spy.reindex(np.sort(Z.g.unique())).dropna(); Z = Z[Z.g.isin(w.index)]; nn = ~w.index.year.isin([2020, 2021]); riga = lambda x: {"annuo": ann(x), "discesa": dis(x), "senza 2020-21": ann(x[nn])}; R[et, "SPY"] = riga(w)
        for K in (1e4, 2e4, 3e4, 5e4, 1e5):
            x, c = serie(Z, K); R[et, f"IB {K/1e3:g} mila"] = {**riga(x), "spese % del conto": 100 * c / K}; y, f = elite(Z, N, K=K); q = np.floor(K / 2 / N / (f.P1 * 1.01)); R[et, f"Elite {K/1e3:g} mila"] = {**riga(y), "spese % del conto": 100 * (2 * .0043 * q).sum() / len(w) * 252 / K}
    R = pd.DataFrame(R).T; R.to_csv(RIS / "tabella.csv"); print(R.round(1).to_string())


if __name__ == "__main__": main()
