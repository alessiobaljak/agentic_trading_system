"""Prova 204 (REGOLE.md): SPY piu' titoli di Stato o oro secondo il legame recente. Uso: python3 -m stock.ricerca.prova_204.prova"""
from pathlib import Path
import math
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = QUI.parent / "dati"; COSTO, DEBITO = 2e-4, .0675
VERS = {"V0": (1.0, .5, "IEF"), "V1": (1.0, .25, "TLT"), "V2": (.75, .75, "IEF"), "V3": (1.0, 1.0, "IEF")}


def dati():
    d = pd.DataFrame({s: pd.read_csv(DATI / f"p28_yahoo_{s}.csv", parse_dates=["Date"]).set_index("Date").AdjClose for s in ("SPY", "IEF", "TLT", "GLD")}).dropna(); d = d[d.index <= "2024-12-31"]; return d / d.shift(1) - 1


def scelte(R):
    """Per ogni ultima seduta del mese: True = titoli di Stato, con i dati fino al giorno prima."""
    c = R.SPY.rolling(252).corr(R.IEF).shift(1); fine = R.index.to_series().groupby(R.index.to_period("M")).max(); return (c.reindex(fine) < 0).where(c.reindex(fine).notna()).dropna().astype(bool)


def conto(R, S, spy, sopra, bond, tasso, meta=False):
    """Pesi decisi alla chiusura di fine mese, validi dalla seduta dopo; dentro il mese i pesi si muovono coi prezzi."""
    x = pd.Series(0.0, index=R.index); ini = S.index; gg = R.index.to_series().diff().dt.days.fillna(1); w = np.zeros(3)
    for k, g in enumerate(ini):
        fine = ini[k + 1] if k + 1 < len(ini) else R.index[-1]; b = S.iloc[k]; n = np.array([spy, sopra * (.5 if meta else float(b)), sopra * (.5 if meta else float(not b))]); gira = np.abs(n - w).sum(); pos = n.copy(); cassa = 1 - n.sum(); v0 = 1.0
        for j, t in enumerate(R.index[(R.index > g) & (R.index <= fine)]):
            pos = pos * (1 + R.loc[t, ["SPY", bond, "GLD"]].to_numpy()); cassa += cassa * (tasso[t] * gg[t] / 360); v = pos.sum() + cassa; x[t] = v / v0 - 1 - (gira * COSTO if j == 0 else 0); v0 = v
        w = pos / v0
    return x[x.index > ini[0]]


def ann(x): return 100 * ((1 + x).prod() ** (252 / len(x)) - 1)
def dis(x): return 100 * ((1 + x).cumprod() / (1 + x).cumprod().cummax().clip(lower=1) - 1).min()


def main():
    R = dati(); S = scelte(R); S = S[S.index >= "2005-12-01"]; c = pd.Series(np.asarray(contanti_giornalieri(R.index)), index=R.index).ffill().fillna(0); fisso = pd.Series(DEBITO, index=R.index); mob = c * 252 + .025; X, T = {}, {}
    for v, (a, b, t) in VERS.items(): X[v] = conto(R, S, a, b, t, fisso); X[v + " debito mobile"] = conto(R, S, a, b, t, mob)
    X["meta' e meta' fissi"] = conto(R, S, 1.0, .5, "IEF", fisso, meta=True); w = R.SPY.reindex(X["V0"].index); X["SPY"] = w; con = c.reindex(w.index); r = w.index >= "2016-01-01"
    for k, x in X.items(): T[k] = {"annuo": ann(x), "discesa": dis(x), "annuo 2016-24": ann(x[r]), "discesa 2016-24": dis(x[r]), "anni sopra SPY": sum((1 + x[x.index.year == y]).prod() > (1 + w[w.index.year == y]).prod() for y in range(2006, 2025)), "2008": 100 * ((1 + x[x.index.year == 2008]).prod() - 1), "2022": 100 * ((1 + x[x.index.year == 2022]).prod() - 1)}
    T = pd.DataFrame(T).T; T.to_csv(RIS / "tabella.csv"); print(T.round(1).to_string()); print("mesi con titoli di Stato:", round(100 * S.mean(), 1), "%", S.groupby(S.index.year).mean().round(2).to_dict()); pd.DataFrame(X).to_csv(RIS / "serie.csv.gz")
    sh = [E.misure(X[v] - con)["sharpe"] for v in VERS]; shd = [E.misure(X[v] - w)["sharpe"] for v in VERS]; rng = np.random.default_rng(204); caso = np.array([ann(conto(R, pd.Series(np.roll(S.to_numpy(), int(rng.integers(12, len(S) - 12))), index=S.index), 1.0, .5, "IEF", fisso)) for _ in range(200)]); L = {}
    for v in VERS:
        x = X[v]; ex = E.esame(x, confronto=w, contanti=con, sharpe_versioni=sh, n_versioni=4); m, iv = ex["misure"], ex["in_vigore"]; d = [s for s in sh if abs(s * math.sqrt(len(x) / 252)) <= E.SOGLIA_T]; d = d if len(d) >= 2 else sh
        pa = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=ex["confronto_spy"]["misure"]["sharpe"] + C.soglia_sharpe(d, 4)); pb = E.esame(x - w, sharpe_versioni=shd, n_versioni=4)["esame"]["sconto"]["probabilita"]
        L[v] = {"1": ann(x) > ann(w) and dis(x) >= dis(w), "2": ann(x[r]) > ann(w[r]) and dis(x[r]) >= dis(w[r]), "3": T.loc[v, "anni sopra SPY"], "4": f"{pa:.2f} e {pb:.2f}", "esame intero": ex["esame"]["motivi"]}
    L["V0"]["5"] = f"meta' fissi {ann(X[chr(109)+'eta'+chr(39)+' e meta'+chr(39)+' fissi']):.1f}; scorrimento: V0 {ann(X['V0']):.2f}, 95° centile {np.quantile(caso, .95):.2f}, mediana {np.median(caso):.2f}"; pd.DataFrame(L).T.to_csv(RIS / "lettura.csv"); [print(v, k, "->", y) for v, z in L.items() for k, y in z.items()]


if __name__ == "__main__": main()
