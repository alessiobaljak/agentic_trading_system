"""Prova 197 (REGOLE.md): la 176 V2 con meno titoli per lato e la commissione vera. Uso: python3 -m stock.ricerca.prova_197.prova"""
from pathlib import Path
import math
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, prudente
from stock.ricerca.prova_176.conto_vero import riga
from stock.ricerca.prova_194.prova import ann, dis
RIS = Path(__file__).with_name("risultati"); AZIONE, K = .0043, 3e4
VERS = {"V0": (10, False), "V1": (10, True), "V2": (15, False), "V3": (5, False)}


def scegli(z, n, netto, per_azione=AZIONE):
    """n comprati e n venduti; netto: la commissione si toglie dal punteggio (andata e ritorno in proporzione al prezzo)."""
    if not netto: return Q.posizioni(z, z.V2, n)
    c = 2 * per_azione / z.P1; z = z[z.V2.notna()]; z = z[z.groupby("g").V2.transform("size") >= 2 * n + 20]; c = c[z.index]
    k = (z.V2 - c).groupby(z.g).rank(ascending=False, method="first"); v = (z.V2 + c).where(~(z.giu < Q.SSR)).groupby(z.g).rank(ascending=True, method="first")
    z = z.assign(lato=np.where(k <= n, 1, np.where(v <= n, -1, 0))); return z[z.lato != 0].copy()


def serie(Z, n, netto=False, K=K, L=1.0, entra=1e-4, esce=1e-4, per_azione=AZIONE):
    cal = pd.DatetimeIndex(np.sort(Z.g.unique())); c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0); fetta = K * L / 2 / n
    f = scegli(Z[Z.P1 * 1.01 <= fetta], n, netto, per_azione); q = np.floor(fetta / (f.P1 * 1.01)); v = q * f.ch
    f["pl"] = v * (f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, Q.PRESTITO / 360 * f.giorni, 0) - entra - esce) - 2 * per_azione * q
    return f.groupby("g").pl.sum().reindex(cal).fillna(0) / K + c * max(0.0, 1 - L / 2), f


def a_caso(Z, n, giri=200, seme=197):
    """Come V0 ma con titoli presi a caso fra quelli dello stesso giorno (stessi divieti sui venduti)."""
    cal = pd.DatetimeIndex(np.sort(Z.g.unique())); c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0).to_numpy() * .5; fetta = K / 2 / n
    z = Z[(Z.P1 * 1.01 <= fetta) & Z.V2.notna()].sort_values("g"); q = np.floor(fetta / (z.P1 * 1.01)).to_numpy(); v = q * z.ch.to_numpy(); y = z.y.fillna(0).to_numpy(); com = 2 * AZIONE * q
    lu = (v * (y - Q.SEC - 2e-4) - com) / K; co = (v * (-y - Q.SEC - Q.PRESTITO / 360 * z.giorni.to_numpy() - 2e-4) - com) / K; ok = ~(z.giu.to_numpy() < Q.SSR); i = np.searchsorted(cal, z.g.to_numpy()); inizio = np.searchsorted(i, np.arange(len(cal))); fine = np.searchsorted(i, np.arange(len(cal)), side="right")
    rng = np.random.default_rng(seme); R = np.zeros((len(cal), giri))
    for d, (a, b) in enumerate(zip(inizio, fine)):
        if b - a < 2 * n + 20: continue
        ven = np.flatnonzero(ok[a:b]) + a
        for s in range(giri): l = rng.choice(b - a, n, replace=False) + a; k = rng.choice(ven, n, replace=False); R[d, s] = lu[l].sum() + co[k].sum()
    return pd.DataFrame(R + c[:, None], index=cal)


def main():
    pd.set_option("display.width", 250, "display.max_columns", 40); S, W, F, T, Zs = {}, {}, {}, {}, {}
    spy = pd.concat([pd.read_parquet(Q.DATI / f"p172_{e}.parquet", columns=["g", "spy_cc"]) for e in TAV]).drop_duplicates("g").set_index("g").spy_cc
    for et, fi in TAV.items():
        Z = prudente(pd.read_parquet(fi)); W[et] = spy.reindex(np.sort(Z.g.unique())).dropna(); Z = Z[Z.g.isin(W[et].index)]; Zs[et] = Z
        S[et, "176 (25)"], _ = serie(Z, 25)
        for v, (n, nt) in VERS.items(): S[et, v], F[et, v] = serie(Z, n, nt)
        for e in (2e-4, 3e-4): S[et, f"V0, scarto {1e4*e:g} pb"], _ = serie(Z, 10, entra=e, esce=e)
        S[et, "V0, 100 mila $"], _ = serie(Z, 10, K=1e5)
        for n in (10, 25): S[et, f"gratuito a, {n} per lato, 10 mila $"], _ = serie(Z, n, K=1e4, entra=4.4e-4, esce=0, per_azione=0); S[et, f"gratuito b, {n} per lato, 10 mila $"], _ = serie(Z, n, K=1e4, entra=4.4e-4, esce=18e-4, per_azione=0)
    anni = lambda x: {str(y): 100 * ((1 + s).prod() - 1) for y, s in x.groupby(x.index.year)}
    for (et, v), x in S.items(): T[et, v] = {"annuo": ann(x), "discesa": dis(x), "sharpe": riga(x)["sharpe"], "notte peggiore": 100 * x.min(), **anni(x)}
    for et, w in W.items(): T[et, "SPY"] = {"annuo": ann(w), "discesa": dis(w), "sharpe": riga(w)["sharpe"], "notte peggiore": 100 * w.min(), **anni(w)}
    T = pd.DataFrame(T).T.sort_index(); T.to_csv(RIS / "tabella.csv"); print(T.round(1).to_string()); pd.concat(S).to_frame("rendimento").to_csv(RIS / "serie.csv.gz")
    w, w2 = W["sviluppo"], W["chiuso"]; con = pd.Series(np.asarray(contanti_giornalieri(w.index)), index=w.index).ffill().fillna(0); nn = ~w.index.year.isin([2020, 2021]); viste = [S["sviluppo", v] for v in (*VERS, "176 (25)")]
    sh = [E.misure(x - con)["sharpe"] for x in viste]; shd = [E.misure(x - w)["sharpe"] for x in viste]; R = {}
    sopra = lambda x: sum((1 + x[x.index.year == y]).prod() > (1 + w[w.index.year == y]).prod() for y in range(2018, 2025))
    for v in VERS:
        x, x2 = S["sviluppo", v], S["chiuso", v]; d, d2 = x - S["sviluppo", "176 (25)"], x2 - S["chiuso", "176 (25)"]; t = d.mean() / d.std() * math.sqrt(len(d)); ex = E.esame(x, confronto=w, contanti=con, sharpe_versioni=sh, n_versioni=6); m, iv = ex["misure"], ex["in_vigore"]
        dentro = [s for s in sh if abs(s * math.sqrt(len(x) / 252)) <= E.SOGLIA_T]; dentro = dentro if len(dentro) >= 2 else sh; pa = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=ex["confronto_spy"]["misure"]["sharpe"] + C.soglia_sharpe(dentro, 6)); pb = E.esame(x - w, sharpe_versioni=shd, n_versioni=6)["esame"]["sconto"]["probabilita"]
        senza = x.copy(); senza[x.nlargest(10).index] = 0; f = F["sviluppo", v]; tit = f.groupby("sim").pl.sum().sort_values(ascending=False); quota = tit.iloc[0] / tit.sum()
        c = [ann(x) > ann(w) and dis(x) >= dis(w) and ann(x2) > ann(w2) and dis(x2) >= dis(w2), ann(x[nn]) > ann(w[nn]), t >= 2 and d2.mean() > 0, sopra(x) >= 4, pa >= .8 and pb >= .8, ann(senza) > ann(w) and quota <= .10 and x.min() >= -.10]
        R[v] = {"1": c[0], "2": f"{ann(x[nn]):.1f} contro {ann(w[nn]):.1f}: {c[1]}", "3": f"t {t:.2f}; 2025-26 {25200*d2.mean():+.1f} punti: {c[2]}", "4": f"{sopra(x)} su 7: {c[3]}", "5": f"{pa:.2f} e {pb:.2f}: {c[4]}", "6": f"senza 10 notti {ann(senza):.1f}; primo titolo {tit.index[0]} {100*quota:.1f}%; notte peggiore {100*x.min():.1f}: {c[5]}", "esame intero": str(ex["esame"]["motivi"])}
        for k, y in R[v].items(): print(v, k, "->", y, flush=True)
    A, A2 = a_caso(Zs["sviluppo"], 10), a_caso(Zs["chiuso"], 10); passa = [ann(A[s]) > ann(w) and dis(A[s]) >= dis(w) and ann(A2[s]) > ann(w2) and dis(A2[s]) >= dis(w2) and ann(A[s][nn]) > ann(w[nn]) and sopra(A[s]) >= 4 for s in A]; q = np.array([ann(A[s]) for s in A])
    R["V0"]["7"] = f"passano {sum(passa)} su 200; 95° centile {np.quantile(q, .95):.1f}, mediana {np.median(q):.1f}: {sum(passa) <= 10 and ann(S['sviluppo', 'V0']) > np.quantile(q, .95)}"; print("V0 7 ->", R["V0"]["7"]); pd.DataFrame(R).T.to_csv(RIS / "lettura.csv")


if __name__ == "__main__": main()
