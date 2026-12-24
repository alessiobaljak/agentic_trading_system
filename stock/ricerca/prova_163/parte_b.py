"""Prova 163, parte B: interessi più una quota di rischio dosata (REGOLE.md). Uso: python3 -m stock.ricerca.prova_163.parte_b
La base è il conto a interessi (contanti): nessun fondo della parte A rispetta la regola scritta su tutto il periodo (tassi quasi zero fino al 2021)."""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_118 import prova as P, demo_cinque_leva2 as D
RIS = Path(__file__).with_name("risultati")
FONTI, TRAG = [13, 20, 50, 88, 96, 116], [0.0025, 0.005, 0.01, 0.02, 0.04, 0.08, 0.12]


def fonti():
    a = P.carica(); b = D.dati_2025_2026(); X, C, Y = [], [], []
    for z in (a, b):
        S, cal, c, spy, co, *_ = z
        c = c.reindex(cal).fillna(0.0); ex = pd.DataFrame({n: co[n].reindex(cal) - c for n in FONTI})
        for n in FONTI: ex.loc[~cal.isin(S[n].index), n] = np.nan if n == 13 else 0.0
        X.append(ex); C.append(c); Y.append(spy.reindex(cal))
    X, C, Y = (pd.concat(q) for q in (X, C, Y)); k = ~X.index.duplicated()
    return X[k], C[k], Y[k].fillna(0.0)


def combina(X, c, trag, ini="2017-01-03"):
    """Pesi a inizio mese con le sole 252 sedute prima."""
    idx = X.index; W = pd.DataFrame(0.0, index=idx, columns=X.columns); cur = pd.Series(0.0, index=X.columns)
    for i, g in enumerate(idx):
        if i and (g.month != idx[i - 1].month):
            st = X.iloc[max(0, i - 252):i]; ok = st.count() >= 126; s = st.std(); ok &= s > 1e-6; cur = pd.Series(0.0, index=X.columns)
            if ok.any():
                w = (1 / s[ok]); w /= w.sum(); som = (st[w.index].fillna(0) * w).sum(axis=1); w = w * trag / (som.std() * 252 ** .5)
                w = w.clip(upper=1.0); w = w * min(1, 2 / w.sum()); cur.loc[w.index] = w
        W.iloc[i] = cur
    x = (W * X.fillna(0)).sum(axis=1); prestito = (W.sum(axis=1) - 1).clip(lower=0) * 0.015 / 252
    return (c + x - prestito)[idx >= ini], W


def riga(x, c, spy):
    v = (1 + x).cumprod(); f = lambda z, p: (1 + z).groupby(z.index.to_period(p)).prod() - 1; e = x - c; a = f(x, "Y")
    return {"annuo": 100 * (v.iloc[-1] ** (252 / len(x)) - 1), "sopra_int": 100 * e.mean() * 252, "sharpe": e.mean() / e.std() * 252 ** .5, "discesa": 100 * (v / v.cummax().clip(lower=1) - 1).min(), "giorni": 100 * (x > 0).mean(),
            "sett": 100 * (f(x, "W") > 0).mean(), "mesi": 100 * (f(x, "M") > 0).mean(), "peggiore": 100 * x.min(), "anni_neg": int((a < 0).sum())}


if __name__ == "__main__":
    pd.set_option("display.width", 200, "display.max_columns", 20); X, c, spy = fonti(); print(X.loc["2017":"2024"].corr().round(2).to_string())
    T = {}; serie = {}
    for con13 in (True, False):
        Z = X if con13 else X.drop(columns=13)
        for t in TRAG:
            x, W = combina(Z, c, t); serie[f"{'con' if con13 else 'senza'}13_{t}"] = x
            for et, (i, f) in {"2017-2024": ("2017", "2024"), "2025-2026": ("2025", "2026")}.items(): T[(et, "con 13" if con13 else "senza 13", f"{100*t:g}%")] = riga(x.loc[i:f], c.loc[x.index].loc[i:f], spy)
    for et, (i, f) in {"2017-2024": ("2017", "2024"), "2025-2026": ("2025", "2026")}.items():
        T[(et, "solo interessi", "-")] = riga(c.loc[i:f] + 1e-12, c.loc[i:f] * 0, spy); T[(et, "SPY", "-")] = riga(spy.loc[i:f], c.loc[i:f], spy)
    T = pd.DataFrame(T).T.sort_index(); T.to_csv(RIS / "tabella_b.csv"); pd.DataFrame(serie).to_csv(RIS / "serie_b.csv"); print(T.round(2).to_string())
