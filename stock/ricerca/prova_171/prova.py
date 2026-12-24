"""Prova 171: la notte fra azioni decisa alle 15:58 (REGOLE.md). Uso: python3 -m stock.ricerca.prova_171.prova tabella|conto [sviluppo]"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import aste
from stock.ricerca.prova_170.prova import posto, SEC, PRESTITO
QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = QUI.parent / "dati"
FASCE = [(25, 1.52e-4), (100, 1.75e-4), (250, 2.09e-4), (10 ** 9, 2.51e-4)]


def leggi1559(cart="ore1559", dal="2016", al="2024-12-31"):
    """Per giorno e titolo: P57 (15:56-15:57), P589 (15:58-15:59), P59, volume in dollari 15:58-15:59."""
    R = []
    for f in sorted(glob.glob(str(DATI / cart / "*.parquet"))):
        g = pd.Timestamp(Path(f).stem)
        if not (pd.Timestamp(dal) <= g <= pd.Timestamp(al)): continue
        d = pd.read_parquet(f, columns=["sim", "min", "vw", "v"]); d["m"] = d["min"] % 60 ; d["pv"] = d.vw.astype(float) * d.v
        def media(a, b, n):
            x = d[(d.m >= a) & (d.m <= b)].groupby("sim")[["pv", "v"]].sum(); return (x.pv / x.v).rename(n)
        z = pd.concat([media(56, 57, "P57"), media(58, 59, "P589"), media(59, 59, "P59"), d[d.m >= 58].groupby("sim").pv.sum().rename("usd589")], axis=1); z["g"] = g; R.append(z.rename_axis("sim").reset_index())
    return pd.concat(R)


def pannello(P, spy, elig, scambi, P1, A, M):
    ch, ap, no = A["ch"], A["ap"], A["notte"]; per = lambda k: M.pivot(index="g", columns="sim", values=k).reindex(index=elig.index, columns=elig.columns)
    P57, P589, P59, U = (per(k) for k in ("P57", "P589", "P59", "usd589")); cal = elig.index; gg = pd.Series(cal, index=cal).shift(-1).sub(pd.Series(cal, index=cal)).dt.days
    sg = no.rolling(252, min_periods=227).mean(); ok = elig.shift(1, fill_value=False) & P1.notna() & ap.notna() & P57.notna() & P589.notna() & sg.notna() & ch.notna()
    r1, r2, r3 = posto(-(P57 / P1 - 1), ok), posto(P1 / ap - 1, ok), posto(sg, ok); rs = scambi.shift(1).where(ok).rank(axis=1, ascending=False)
    T = {"r1": r1, "r2": r2, "r3": r3, "r3b": r3, "P1": P1, "ch": ch, "P57": P57, "P589": P589, "P59": P59, "usd589": U, "y": no.shift(-1), "rs": rs}
    T = {k: v.where(ok).stack() for k, v in T.items() if k != "r3b"}; ix = T["r1"].index; Z = pd.DataFrame({k: v.reindex(ix) for k, v in T.items()}).reset_index(); Z.columns = ["g", "sim"] + list(Z.columns[2:])
    Z["giorni"] = Z.g.map(gg); Z["nspy"] = Z.g.map((spy["Open"] / spy["Close"].shift(1) - 1).shift(-1)); Z["mezzo"] = np.select([Z.rs <= a for a, _ in FASCE], [b for _, b in FASCE]); return Z


def leggi1545(cart="ore1545"):
    p1 = pd.concat([pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False, na_values={"p1545": [""]}, parse_dates=["giorno"]) for f in sorted(glob.glob(str(DATI / cart / "p1545_*.csv.gz")))])
    return p1[p1.barre >= 2].drop_duplicates(["giorno", "simbolo"]).pivot(index="giorno", columns="simbolo", values="p1545")


def tabella():
    from stock.ricerca.prova_006 import prova as p6
    P, spy, u = p6.carica(); _, elig, scambi = p6.prepara(P, u); A = aste.pannelli(P); P1 = leggi1545().reindex(index=elig.index, columns=elig.columns)
    Z = pannello(P, spy, elig, scambi, P1, A, leggi1559()); Z.to_parquet(DATI / "p171_sviluppo.parquet"); print(Z.shape, Z.g.min(), Z.g.max(), Z.groupby(Z.g.dt.year).g.nunique().to_dict(), "titoli al giorno", round(len(Z) / Z.g.nunique()))


def gioca(Z, S, n, modo="1558", extra=0.0, solo=None, senza_conti=False, minuto59=False):
    """Meta' del capitale per lato, N titoli per lato, pesi uguali. Ritorna rendimento netto del giorno (oltre gli interessi) e le posizioni."""
    z = Z.assign(S=S); z = z[z.S.notna()]
    if solo: z = z[z.rs <= solo]
    if senza_conti: z = z[z.y.abs().fillna(0) <= .10]
    k = z.groupby("g").S.rank(ascending=False, method="first"); t = z.groupby("g").S.transform("size"); z = z[t >= 2 * n + 20]; k, t = k[z.index], t[z.index]
    z = z.assign(lato=np.where(k <= n, 1, np.where(k > t - n, -1, 0))); f = z[z.lato != 0].copy(); pe = f.ch if modo == "asta" else (f.P59 if minuto59 else f.P589); f["pe"] = pe
    co = (0.0 if modo == "asta" else f.mezzo) + extra; f["r"] = (f.lato * ((1 + f.y.fillna(0)) * f.ch / pe - 1)) - co - SEC - np.where(f.lato < 0, PRESTITO / 360 * f.giorni, 0); f["r"] = f.r.where(pe.notna(), 0.0)
    return (f.groupby("g").r.sum() * .5 / n).sort_index(), f


def riga(x, f=None):
    t = x.mean() / x.std() * np.sqrt(len(x)); a = x.groupby(x.index.year).sum(); p = lambda k: 100 * (x.groupby(x.index.to_period(k)).sum() > 0).mean(); v = (1 + x).cumprod()
    d = dict(annuo=100 * x.mean() * 252, sharpe=x.mean() / x.std() * 252 ** .5, t=t, giorni=100 * (x > 0).mean(), sett=p("W"), mesi=p("M"), peggiore=100 * x.min(), discesa=100 * (v / v.cummax().clip(lower=1) - 1).min(), senza10=100 * x.sort_values().iloc[:-10].sum() / (len(x) / 252), anni_neg=int((a < 0).sum()))
    if f is not None: d["lungo_pb"] = 1e4 * f.r[f.lato > 0].mean(); d["corto_pb"] = 1e4 * f.r[f.lato < 0].mean()
    return d


def punteggi(Z): return {"E1": (Z.r1 + Z.r2 + Z.r3, "1558"), "E2": (2 * Z.r1 + Z.r2 + Z.r3, "1558"), "E3": (Z.r2 + Z.r3, "asta")}


def conto():
    pd.set_option("display.width", 240, "display.max_columns", 20); Z = pd.read_parquet(DATI / "p171_sviluppo.parquet"); Pu = punteggi(Z); R, S = {}, {}
    for e, (s, m) in Pu.items():
        for n in (25, 50, 100): x, f = gioca(Z, s, n, m); R[f"{e}|{n}"] = riga(x, f); S[f"{e}|{n}"] = x
    s, m = Pu["E1"]
    for nome, kw in {"V0 +2pb": dict(extra=2e-4), "V0 +5pb": dict(extra=5e-4), "V0 entrata 15:59": dict(minuto59=True), "V0 solo primi 250": dict(solo=250), "V0 senza salti oltre 10%": dict(senza_conti=True)}.items(): x, f = gioca(Z, s, 50, m, **kw); R[nome] = riga(x, f)
    x, f = gioca(Z, s, 50, "asta"); R["(non eseguibile: decide 15:58, compra all'asta)"] = riga(x, f)
    for k in ("r1", "r2", "r3"): x, f = gioca(Z, Z[k], 50); R[f"solo {k}"] = riga(x, f)
    R = pd.DataFrame(R).T; R.to_csv(RIS / "varianti_sviluppo.csv"); pd.DataFrame(S).to_csv(RIS / "serie_sviluppo.csv"); print(R.round(2).to_string()); x = S["E1|50"]; print("V0 per anno %", (100 * x.groupby(x.index.year).sum()).round(1).to_dict()); w = Z.drop_duplicates("g").set_index("g").nspy.reindex(x.index); print("beta con la notte dello SPY", round(np.cov(x, w.fillna(0))[0, 1] / w.var(), 3))


def capitale(Z, S, modo="1558", tasso_prestito=0.0675, contanti=None):
    """Azioni intere: fra i titoli il cui prezzo sta nella parte (conto x leva / 2N) si prendono gli N migliori e gli N peggiori. Interessi sul conto a parte; a leva 2 il lungo e' tutto pagato
    dal conto (100%) e il corto (100%) e' garantito: nessun debito, solo il prestito delle azioni gia' in r."""
    R = {}
    for K in (1e4, 2.5e4, 5e4, 1e5):
        for L in (1, 2):
            for n in (25, 50):
                fetta = K * L / 2 / n; z = Z[Z.P589 <= fetta]; x, f = gioca(z, S.reindex(z.index), n, modo); q = np.floor(fetta / f.pe); u = (q * f.pe * f.r).groupby(f.g).sum() / K; inv = (q * f.pe).groupby(f.g).sum().mean() / K
                u = u.reindex(sorted(Z.g.unique())).fillna(0.0); R[f"{K/1e3:g} mila $, leva {L}, {n} per lato"] = {**riga(u), "fetta_$": fetta, "investito": inv}
    return pd.DataFrame(R).T


def cap():
    pd.set_option("display.width", 240, "display.max_columns", 20); Z = pd.read_parquet(DATI / "p171_sviluppo.parquet"); s, m = punteggi(Z)["E1"]; T = capitale(Z, s, m); T.to_csv(RIS / "capitale_sviluppo.csv"); print(T.round(2).to_string())


if __name__ == "__main__": {"tabella": tabella, "conto": conto, "capitale": cap}[sys.argv[1]]()
