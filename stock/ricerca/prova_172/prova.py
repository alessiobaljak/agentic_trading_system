"""Prova 172: la notte fra azioni tutta alle aste (REGOLE.md). Uso: python3 -m stock.ricerca.prova_172.prova tabella|conto|capitale [sviluppo|chiuso]
Decisione alle 15:45, ordini d'asta di chiusura, uscita con ordini d'asta d'apertura. Rendimenti oltre gli interessi, salvo dove scritto."""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import aste
from stock.ricerca.vault import PeriodoChiuso, aperta
from stock.ricerca.prova_170.prova import posto, SEC, PRESTITO
from stock.ricerca.prova_171.prova import riga, leggi1545
QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = QUI.parent / "dati"
ROTTE = 0.40
SSR = -0.07                  # niente vendite allo scoperto sui titoli scesi oltre il 7% dalla chiusura di ieri alle 15:45: sopra il 10% la regola americana le limita


def dati(et):
    """Barre aggiustate, universo, aste, prezzo delle 15:45 (non aggiustato). Nel chiuso la storia parte dal 2023 per avere le 252 notti."""
    from stock.ricerca.prova_006 import prova as p6
    if et == "sviluppo":
        P, spy, u = p6.carica(); _, elig, scambi = p6.prepara(P, u); return P, spy, elig, scambi, aste.pannelli(P), leggi1545()
    if not aperta(172): raise PeriodoChiuso("172 non aperta")
    from stock.ricerca import chiuso_gruppo1 as cg
    cg.attiva(); P, spy, u = p6.carica(); _, elig, scambi = p6.prepara(P, u); A = aste.pannelli(P, ("aste500", "aste500c"))
    R = []
    for f in sorted(glob.glob(str(DATI / "ore1545c" / "*.parquet"))):
        d = pd.read_parquet(f); d["pv"] = d.vw.astype(float) * d.v; x = d.groupby("sim").agg(pv=("pv", "sum"), v=("v", "sum"), n=("v", "size")); x = x[x.n >= 2]; R.append((x.pv / x.v).rename(pd.Timestamp(Path(f).stem)))
    return P, spy, elig, scambi, A, pd.concat([leggi1545(), pd.DataFrame(R)]).sort_index()


def quarti(et):
    """Prezzo medio delle due barre che finiscono 15 minuti (15:28-15:29) e 30 minuti (15:13-15:14) prima delle 15:45; nelle sedute corte tre ore prima."""
    R = {15: [], 30: []}
    for f in sorted(glob.glob(str(DATI / ("quarti" if et == "sviluppo" else "quartic") / "*.parquet"))):
        d = pd.read_parquet(f); g = pd.Timestamp(Path(f).stem); m = d["min"] % 60; d["pv"] = d.vw.astype(float) * d.v
        for k, a, b in ((15, 28, 29), (30, 13, 14)): x = d[(m >= a) & (m <= b)].groupby("sim")[["pv", "v"]].sum(); R[k].append((x.pv / x.v).rename(g))
    return {k: pd.DataFrame(v) for k, v in R.items()}


def tabella(et="sviluppo", con_mosse="si"):
    P, spy, elig, scambi, A, P1 = dati(et); el = elig.index; c = elig.columns; P1 = P1.reindex(index=el, columns=c); ap, ch, no = A["ap"], A["ch"], A["notte"]
    sg = no.rolling(252, min_periods=227).mean(); ok = elig.shift(1, fill_value=False) & P1.notna() & ap.notna() & sg.notna() & ch.notna(); oggi = P1 / ap - 1; T = {"giu": P1 / (ch.shift(1) / A["k"]) - 1, "r2": posto(oggi, ok), "r3": posto(sg, ok), "P1": P1, "ch": ch, "y": no.shift(-1), "yb": A["notte_barre"].shift(-1), "rs": scambi.shift(1).where(ok).rank(axis=1, ascending=False)}
    if con_mosse == "si" and (DATI / ("quarti" if et == "sviluppo" else "quartic")).exists():
        Q = quarti(et)
        for k, v in Q.items(): v = v.reindex(index=el, columns=c); T[f"q{k}"] = posto(-(P1 / v - 1), ok & v.notna())
        v = Q[30].reindex(index=el, columns=c); T["r2p"] = posto(v / ap - 1, ok & v.notna())
    ix = None; D = {}
    for k, v in T.items(): D[k] = v.where(ok).stack(); ix = D[k].index if ix is None else ix
    Z = pd.DataFrame({k: v.reindex(ix) for k, v in D.items()}).reset_index(); Z.columns = ["g", "sim"] + list(Z.columns[2:]); cal = el; gg = pd.Series(cal, index=cal).shift(-1).sub(pd.Series(cal, index=cal)).dt.days
    Z["giorni"] = Z.g.map(gg); Z["nspy"] = Z.g.map((spy["Open"] / spy["Close"].shift(1) - 1).shift(-1)); Z["spy_cc"] = Z.g.map((spy["Close"] / spy["Close"].shift(1) - 1).shift(-1)); Z = Z[Z.giorni.notna()]
    if et != "sviluppo": Z = Z[Z.g >= "2024-12-31"]
    Z.to_parquet(DATI / f"p172_{et}.parquet"); print(A["conteggi"], Z.shape, Z.g.min().date(), Z.g.max().date(), "titoli al giorno", round(len(Z) / Z.g.nunique()))


def segnali(Z):
    A = Z.r2 + Z.r3; S = {"A": A}
    if "q15" in Z: S |= {"B15": A + Z.q15, "B30": A + Z.q30, "C": Z.r2p + Z.r3 + Z.q30}
    return S


def posizioni(Z, S, n, ssr=True):
    z = Z.assign(S=S); z = z[z.S.notna()]; z = z[z.groupby("g").S.transform("size") >= 2 * n + 20]; k = z.groupby("g").S.rank(ascending=False, method="first"); v = z.S.where(~(z.giu < SSR)) if ssr else z.S
    c = v.groupby(z.g).rank(ascending=True, method="first"); z = z.assign(lato=np.where(k <= n, 1, np.where(c <= n, -1, 0))); return z[z.lato != 0].copy()


def rend(f, n, forma="L+C", extra=0.0, y="y"):
    r = f.lato * f[y].fillna(0) - SEC - np.where(f.lato < 0, PRESTITO / 360 * f.giorni, 0) - 2 * extra; L, C = (r[f.lato == s].groupby(f.g).sum() / n for s in (1, -1))
    if forma == "L+C": return .5 * (L + C)
    if forma == "L": return L
    h = f.groupby("g").nspy.first().fillna(0); return .5 * (L - h - 2e-4)


def conto(et="sviluppo"):
    pd.set_option("display.width", 240, "display.max_columns", 20); Z = pd.read_parquet(DATI / f"p172_{et}.parquet"); R, S = {}, {}
    for s, v in segnali(Z).items():
        for n in (10, 25, 50): f = posizioni(Z, v, n); x = rend(f, n); R[f"{s}|{n}"] = riga(x); S[f"{s}|{n}"] = x
    f = posizioni(Z, segnali(Z)["A"], 25)
    for e in (1e-4, 2e-4, 5e-4): R[f"A|25 +{1e4*e:g}pb per lato"] = riga(rend(f, 25, extra=e))
    for fo in ("L-SPY", "L"): x = rend(f, 25, fo); R[f"A|25 {fo}"] = riga(x); S[f"A|25|{fo}"] = x
    R["A|25 con i corti sotto -7%"] = riga(rend(posizioni(Z, segnali(Z)["A"], 25, ssr=False), 25)); R["A|25 con le barre"] = riga(rend(f, 25, y="yb")); R["A|25 senza notti oltre 40%"] = riga(rend(f[f.y.abs().fillna(0) <= ROTTE], 25)); w = Z.drop_duplicates("g").set_index("g"); R["SPY tenuto (meno niente)"] = riga(w.spy_cc.dropna())
    R = pd.DataFrame(R).T; R.to_csv(RIS / f"varianti_{et}.csv"); pd.DataFrame(S).to_csv(RIS / f"serie_{et}.csv"); print(R.round(2).to_string()); x = S["A|25"]; print("A|25 per anno %", (100 * x.groupby(x.index.year).sum()).round(1).to_dict(), "beta", round(np.cov(x, w.nspy.reindex(x.index).fillna(0))[0, 1] / w.nspy.var(), 3))
    q = f[f.y.abs() > ROTTE][["g", "sim", "lato", "y", "yb"]]; print("notti oltre 40% in mano:", len(q)); print(q.to_string())


def capitale(et="sviluppo"):
    from stock.ricerca.contanti import contanti_giornalieri
    pd.set_option("display.width", 240, "display.max_columns", 20); Z = pd.read_parquet(DATI / f"p172_{et}.parquet"); R, S = {}, {}; A = segnali(Z)["A"]; cal = pd.DatetimeIndex(np.sort(Z.g.unique())); c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).fillna(0)
    for K in (1e4, 2.5e4, 5e4, 1e5):
        for L in (1, 2):
            for n in (10, 25):
                fetta = K * L / 2 / n; z = Z[Z.P1 * 1.01 <= fetta]; f = posizioni(z, A.reindex(z.index), n); f["q"] = np.floor(fetta / (f.P1 * 1.01)); r = f.lato * f.y.fillna(0) - SEC - np.where(f.lato < 0, PRESTITO / 360 * f.giorni, 0); val = f.q * f.ch
                x = (val * r).groupby(f.g).sum().reindex(cal).fillna(0) / K + c * (.5 if L == 1 else 0.0); S[f"{K:g}|{L}|{n}"] = x; R[f"{K/1e3:g} mila $, leva {L}, {n} per lato"] = {**riga(x), "parte_$": fetta, "investito": val.groupby(f.g).sum().mean() / K}
    w = Z.drop_duplicates("g").set_index("g").spy_cc.dropna(); R["SPY tenuto"] = riga(w); R = pd.DataFrame(R).T; R.to_csv(RIS / f"capitale_{et}.csv"); pd.DataFrame(S).to_csv(RIS / f"serie_capitale_{et}.csv"); print("sul conto, interessi compresi"); print(R.round(2).to_string())


if __name__ == "__main__": {"tabella": tabella, "conto": conto, "capitale": capitale}[sys.argv[1]](*sys.argv[2:])
