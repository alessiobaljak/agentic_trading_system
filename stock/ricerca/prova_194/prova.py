"""Prova 194 (REGOLE.md): la 176 V2 scelta al netto della commissione per azione. Uso: python3 -m stock.ricerca.prova_194.prova"""
from pathlib import Path
import math
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, prudente
from stock.ricerca.prova_176.conto_vero import riga
from stock.ricerca.prova_193.misura import con_commissione
RIS = Path(__file__).with_name("risultati"); N, AZIONE, K = 25, .0043, 3e4


def scegli(Z, versione, fetta):
    """Le posizioni della notte. V0/V3: punteggio meno commissione per chi si compra, piu' commissione per chi si vende. V1: solo se resta un guadagno previsto. V2: 176 fra i titoli da 20 $ in su."""
    z = Z[Z.P1 * 1.01 <= fetta]
    if versione == "176": return Q.posizioni(z, z.V2, N)
    if versione == "V2": z = z[z.P1 >= 20]; return Q.posizioni(z, z.V2, N)
    c = 2 * AZIONE / z.P1; z = z.assign(S=z.V2, su=z.V2 - c, giu_=z.V2 + c); z = z[z.S.notna()]; z = z[z.groupby("g").S.transform("size") >= 2 * N + 20]
    k = z.groupby("g").su.rank(ascending=False, method="first"); v = z.giu_.where(~(z.giu < Q.SSR)); g = v.groupby(z.g).rank(ascending=True, method="first")
    z = z.assign(lato=np.where(k <= N, 1, np.where(g <= N, -1, 0))); f = z[z.lato != 0].copy()
    if versione == "V1":
        netto = np.where(f.lato > 0, f.su, -f.giu_ - Q.PRESTITO / 360 * f.giorni) - Q.SEC - 2e-4; f = f[netto > 0]
    return f


def serie(Z, versione, K=K, L=1.0, extra=1e-4, per_azione=AZIONE):
    cal = pd.DatetimeIndex(np.sort(Z.g.unique())); c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0); fetta = K * L / 2 / N
    f = scegli(Z, versione, fetta); q = np.floor(fetta / (f.P1 * 1.01)); v = q * f.ch; com = 2 * per_azione * q
    r = f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, Q.PRESTITO / 360 * f.giorni, 0) - 2 * extra
    per = lambda s: s.groupby(f.g).sum().reindex(cal).fillna(0); comprato = per(v.where(f.lato > 0, 0)) / K
    x = per(v * r - com) / K + c * (1 - comprato if versione == "V1" else max(0.0, 1 - L / 2))              # V1: i posti vuoti restano contanti
    return x, {"commissione $ l'anno": per(com).mean() * 252, "prezzo mediano": f.P1.median(), "posizioni a notte": len(f) / len(cal)}


def dis(x): return 100 * ((1 + x).cumprod() / (1 + x).cumprod().cummax().clip(lower=1) - 1).min()
def ann(x): return 100 * ((1 + x).prod() ** (252 / len(x)) - 1)


def main():
    pd.set_option("display.width", 250, "display.max_columns", 40); S, I, W = {}, {}, {}
    spy = pd.concat([pd.read_parquet(Q.DATI / f"p172_{e}.parquet", columns=["g", "spy_cc"]) for e in TAV]).drop_duplicates("g").set_index("g").spy_cc
    for et, fi in TAV.items():
        Z = prudente(pd.read_parquet(fi)); W[et] = spy.reindex(np.sort(Z.g.unique())).dropna(); Z = Z[Z.g.isin(W[et].index)]
        a, _ = serie(Z, "176"); b, _, _ = con_commissione(Z, K, 1, AZIONE); assert np.allclose(a, b), "la riga della 176 deve rifare la 193"
        for v, L in (("176", 1.0), ("V0", 1.0), ("V1", 1.0), ("V2", 1.0), ("V3", 1.5)): S[et, v], I[et, v] = serie(Z, v, L=L)
        S[et, "V0 a 50 mila $"], I[et, "V0 a 50 mila $"] = serie(Z, "V0", K=5e4); S[et, "V0 con 0,02% di scarto"], I[et, "V0 con 0,02% di scarto"] = serie(Z, "V0", extra=2e-4)
        S[et, "176 a leva 1,5"], I[et, "176 a leva 1,5"] = serie(Z, "176", L=1.5)
    T = {}
    for (et, v), x in S.items():
        w = W[et]; an = {str(y): 100 * ((1 + s).prod() - 1) for y, s in x.groupby(x.index.year)}; T[et, v] = {"annuo": ann(x), "discesa": dis(x), "sharpe": riga(x)["sharpe"], **I[et, v], **an}
    for et, w in W.items(): T[et, "SPY"] = {"annuo": ann(w), "discesa": dis(w), "sharpe": riga(w)["sharpe"], **{str(y): 100 * ((1 + s).prod() - 1) for y, s in w.groupby(w.index.year)}}
    T = pd.DataFrame(T).T.sort_index(); T.to_csv(RIS / "tabella.csv"); print(T.round(1).to_string()); pd.concat(S).to_frame("rendimento").to_csv(RIS / "serie.csv.gz")
    nomi = ("V0", "V1", "V2", "V3"); w = W["sviluppo"]; con = contanti_giornalieri(w.index); con = pd.Series(np.asarray(con), index=w.index).ffill().fillna(0)
    sh = [E.misure(S["sviluppo", v] - con)["sharpe"] for v in nomi]; shd = [E.misure(S["sviluppo", v] - w)["sharpe"] for v in nomi]; R = {}
    for v in nomi:
        base = "176 a leva 1,5" if v == "V3" else "176"; x, x2 = S["sviluppo", v], S["chiuso", v]; w2 = W["chiuso"]; nn = ~x.index.year.isin([2020, 2021]); d = x - S["sviluppo", base]; d2 = x2 - S["chiuso", base]
        ex = E.esame(x, confronto=w, contanti=con, sharpe_versioni=sh, n_versioni=4); m, iv = ex["misure"], ex["in_vigore"]
        dentro = [s for s in sh if abs(s * math.sqrt(len(x) / 252)) <= E.SOGLIA_T]; dentro = dentro if len(dentro) >= 2 else sh
        pa = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=ex["confronto_spy"]["misure"]["sharpe"] + C.soglia_sharpe(dentro, 4))
        pb = E.esame(x - w, sharpe_versioni=shd, n_versioni=4)["esame"]["sconto"]["probabilita"]
        su = sum(((1 + x[x.index.year == y]).prod() > (1 + w[w.index.year == y]).prod()) for y in range(2018, 2025)); t = d.mean() / d.std() * math.sqrt(len(d))
        c1 = ann(x) > ann(w) and dis(x) >= dis(w) and ann(x2) > ann(w2) and dis(x2) >= dis(w2)
        R[v] = {"1 batte SPY nei due periodi": c1, "2 senza 2020-2021": f"{ann(x[nn]):.1f} contro {ann(w[nn]):.1f}: {ann(x[nn]) > ann(w[nn])}", "3 t contro 176": f"{t:.2f}, 2025-26 {252*100*d2.mean():.1f} punti l'anno: {t >= 2 and d2.mean() > 0}",
                "4 anni sopra SPY": f"{su} su 7: {su >= 4}", "5 probabilita'": f"{pa:.2f} e {pb:.2f}: {pa >= .8 and pb >= .8}", "esame intero": ex["esame"]["motivi"]}
    n176 = ~w.index.year.isin([2020, 2021]); print("176 con commissione senza 2020-2021:", round(ann(S["sviluppo", "176"][n176]), 1), "contro", round(ann(w[n176]), 1))
    pd.DataFrame(R).T.to_csv(RIS / "lettura.csv"); [print(v, k, "->", y) for v, q in R.items() for k, y in q.items()]


if __name__ == "__main__": main()
