"""Prova 193 (REGOLE.md): la 176 V2 con la commissione per azione del piano di Alpaca con le aste. Uso: python3 -m stock.ricerca.prova_193.misura"""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, prudente
from stock.ricerca.prova_176.conto_vero import conto, riga
RIS = Path(__file__).with_name("risultati"); N, EXTRA, AZIONE = 25, 1e-4, .0043


def con_commissione(Z, K, L, per_azione):
    """Come conto() della 176, meno per_azione dollari per ogni azione comprata e per ogni azione venduta. Rende serie, dollari di commissione per notte, ordini per notte."""
    cal = pd.DatetimeIndex(np.sort(Z.g.unique())); c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0); fetta = K * L / 2 / N
    f = Q.posizioni(Z[Z.P1 * 1.01 <= fetta], Z[Z.P1 * 1.01 <= fetta].V2, N); q = np.floor(fetta / (f.P1 * 1.01)); v = q * f.ch
    r = f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, Q.PRESTITO / 360 * f.giorni, 0) - 2 * EXTRA; com = 2 * per_azione * q
    per = lambda s: s.groupby(f.g).sum().reindex(cal).fillna(0)
    return per(v * r - com) / K + c * max(0.0, 1 - L / 2), per(com), 2 * len(f) / len(cal)


def main():
    pd.set_option("display.width", 240, "display.max_columns", 30); R = {}
    spy = pd.concat([pd.read_parquet(Q.DATI / f"p172_{e}.parquet", columns=["g", "spy_cc"]) for e in TAV]).drop_duplicates("g").set_index("g").spy_cc
    for et, fi in TAV.items():
        Z = prudente(pd.read_parquet(fi)); w = spy.reindex(np.sort(Z.g.unique())).dropna(); R[(et, "SPY")] = riga(w)
        for K in (3e4, 5e4, 1e5):
            for L in (1, 1.5):
                a, _, _ = con_commissione(Z, K, L, 0.0); b, _ = conto(Z, K, L, N, EXTRA); assert np.allclose(a, b), "senza commissione deve rifare conto()"
                x, d, o = con_commissione(Z, K, L, AZIONE); k = f"{K/1e3:g} mila $, leva {L:g}"
                R[(et, k + ", senza commissione")] = riga(a); R[(et, k + ", con commissione")] = {**riga(x), **{str(y): round(100 * ((1 + s).prod() - 1), 1) for y, s in x.groupby(x.index.year)}, "commissione $ l'anno": d.mean() * 252, "ordini a notte": o}
    R = pd.DataFrame(R).T; R.to_csv(RIS / "tabella.csv"); print(R.round(1).to_string())


if __name__ == "__main__": main()
