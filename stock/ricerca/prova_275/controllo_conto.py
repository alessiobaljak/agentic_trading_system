"""Prova 275: controlli per un'altra strada (nessuna versione nuova): V1 rifatta da apertura ad apertura senza spese, il segnale rifatto a mano su tre società,
i rendimenti di posizione più grandi e i buchi di prezzo dentro il mese. Uso: python3 -m stock.ricerca.prova_275.controllo_conto"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_275 import conto as C

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_275")
G = C.G


def main():
    T = pd.read_parquet(G / "segnale.parquet"); mk = C.Mercato(sorted(T.col.unique()))
    date = sorted(T.data.unique()); ingressi = [mk.cal.get_loc(g) + 1 for g in date]
    mesi, pos, buchi = [], [], 0
    for k, g in enumerate(date):
        x = T[(T.data == g) & T.seg.notna()].sort_values(["seg", "col"], ascending=[False, True]); x = x.head(len(x) // 5)
        a = ingressi[k]; fine = ingressi[k + 1] if k + 1 < len(date) else None
        r = []
        for c in x.col:
            j = mk.ix[c]
            if not mk.barra[a, j]:
                r.append(0.0); continue
            esce = mk.es[fine, j] if fine is not None else mk.chiusa[-1, j]
            r.append(esce / mk.es[a, j] - 1)
            b = mk.barra[a:(fine or len(mk.cal)), j]; i = np.flatnonzero(b)
            buchi += int(len(i) > 1 and np.diff(i).max() > 5)
            pos.append((str(mk.cal[a])[:7], c, r[-1]))
        mesi.append(np.mean(r))
    lordo = float(np.prod(1 + np.array(mesi)) ** (12 / len(mesi)) - 1)
    netto = json.loads((QUI / "esito.json").read_text())["versioni"]["V1"]
    print("V1 da apertura ad apertura, senza spese: annuo", round(lordo, 4), "| simulatore netto", round(netto["annuo"], 4), "costi", round(netto["costi_annui"], 4), "scambiato l'anno", round(netto["scambiato_annuo"], 1))
    p = pd.DataFrame(pos, columns=["mese", "col", "r"]).sort_values("r")
    print("posizioni", len(p), "| con buco di prezzo oltre 5 sedute nel mese", buchi)
    print("peggiori", [(a, b, round(c, 2)) for a, b, c in p.head(5).values]); print("migliori", [(a, b, round(c, 2)) for a, b, c in p.tail(5).values])
    # segnale rifatto a mano
    U = pd.read_parquet(G / "universo.parquet"); U = U[U.brevetti]
    B = pd.read_parquet(G / "brevetti.parquet")
    g = pd.Timestamp(date[60]); x = U[U.data == g]; z = np.load(G / "tavole.npz"); col = list(z["col"]); K = pd.DatetimeIndex(z["giorni"])
    w = B[(B.data > g - pd.DateOffset(months=60)) & (B.data <= g) & B.cik.isin(set(x.cik))]
    V = w.assign(classe=w.classe.astype(str)).groupby(["cik", "classe"]).size().unstack(fill_value=0)
    V = V.div(np.sqrt((V ** 2).sum(1)), axis=0)
    prima = K[K < g.to_period("M").start_time][-5:]
    C_ = pd.DataFrame(z["c"][:, [col.index(c) for c in x.col]], index=K, columns=x.cik.to_numpy())
    r = C_.loc[g] / C_.loc[prima].ffill().iloc[-1] - 1
    massimo = 0.0
    for y in T[(T.data == g) & T.seg.notna()].sample(3, random_state=1).itertuples():
        s = (V @ V.loc[y.cik]).drop(y.cik)
        s = s[r.reindex(s.index).notna()]
        a = float((s * r.reindex(s.index)).sum() / s.sum()); massimo = max(massimo, abs(a - y.seg))
    print("segnale rifatto a mano su 3 società del", str(g.date()), "differenza massima", float(f"{massimo:.2e}"))
    q = T.groupby("data").seg.std()
    print("dispersione mediana del segnale fra le ammesse in un mese", round(float(q.median()), 4))


if __name__ == "__main__":
    main()
