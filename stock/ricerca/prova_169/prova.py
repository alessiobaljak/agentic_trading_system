"""Prova 169: ordini limite all'asta di chiusura, uscita all'asta d'apertura dopo (REGOLE.md). Uso: python3 -m stock.ricerca.prova_169.prova [sviluppo]"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import aste
from stock.ricerca.vault import FINE_SVILUPPO, aperta, PeriodoChiuso
from stock.ricerca.prova_168.prova import riga, campione
QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = QUI.parent / "dati"
SEC, PRESTITO = 0.0000206, 0.03


def tabella():
    from stock.ricerca.prova_006 import prova as p6
    P, spy, u = p6.carica(); _, elig, _ = p6.prepara(P, u); A = aste.pannelli(P); print(A["conteggi"])
    p1 = pd.concat([pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False, na_values={"p1545": [""]}, parse_dates=["giorno"]) for f in sorted(glob.glob(str(DATI / "ore1545" / "p1545_*.csv.gz")))])
    P1 = p1[p1.barre >= 2].drop_duplicates(["giorno", "simbolo"]).pivot(index="giorno", columns="simbolo", values="p1545").reindex(index=elig.index, columns=elig.columns)
    ch = A["ch"]; nt = A["notte"].shift(-1); cal = elig.index; gg = pd.Series(cal, index=cal).shift(-1).sub(pd.Series(cal, index=cal)).dt.days
    s = (ch / P1 - 1).where(((ch / P1 - 1).abs() < .15)); sc = s.abs().rolling(21, min_periods=5).mean().shift(1); ok = elig.shift(1, fill_value=False) & P1.notna() & ch.notna() & s.notna()
    z = pd.DataFrame({"P1": P1.where(ok).stack(), "ch": ch.where(ok).stack(), "nt": nt.where(ok).stack(), "sc21": sc.where(ok).stack()}).dropna().reset_index(); z.columns = ["g", "sim", "P1", "ch", "nt", "sc21"]
    z["giorni"] = z.g.map(gg); z["nspy"] = z.g.map((spy["Open"] / spy["Close"].shift(1) - 1).shift(-1)); z.to_parquet(DATI / "p169_tabella_sviluppo.parquet"); print(z.shape); return z


def calcola(z, x, lati, n_ordini, conto, extra=0.0):
    z = z[z.groupby("g").sc21.rank(ascending=False, method="first") <= n_ordini].copy(); b = np.floor(z.P1 * (1 - x) * 100 + 1e-6) / 100; s = np.ceil(z.P1 * (1 + x) * 100 - 1e-6) / 100
    z["lato"] = np.where(z.ch <= b + 1e-9, 1, np.where((z.ch >= s - 1e-9) & (lati == 2), -1, 0)); f = z[z.lato != 0].copy(); f["quote"] = np.floor(1000 / f.P1)
    f["r"] = f.lato * f.nt - SEC - np.where(f.lato < 0, PRESTITO / 360 * f.giorni, 0) - 2 * extra; f = f[f.r.abs() < .5]; f["usd"] = f.quote * f.ch * f.r; f["cop"] = f.quote * f.ch * f.lato * f.nspy; cal = sorted(z.g.unique())
    return (f.groupby("g").usd.sum() / conto).reindex(cal).fillna(0.0), f, ((f.groupby("g").usd.sum() - f.groupby("g").cop.sum()) / conto).reindex(cal).fillna(0.0)


if __name__ == "__main__":
    z = tabella(); z = z[~z.g.isin(campione())]; S, R = {}, {}
    for x in (.003, .005, .01):
        for l in (1, 2):
            for n, c in ((20, 1e4), (200, 1e5)):
                s, f, co = calcola(z, x, l, n, c); k = f"x{x}|{l}lati|{n}"; S[k] = s; S[k + "|coperta"] = co; R[k] = riga(s, f); R[k + "|coperta"] = riga(co, f)
                if k == "x0.005|2lati|200": print("V0 per lato pb:", (1e4 * f.groupby("lato").r.mean()).round(2).to_dict(), "| per anno %", (100 * s.groupby(s.index.year).sum()).round(1).to_dict())
    R = pd.DataFrame(R).T; R.to_csv(RIS / "varianti_sviluppo.csv"); pd.DataFrame(S).to_csv(RIS / "serie_sviluppo.csv"); pd.set_option("display.width", 230, "display.max_columns", 20); print(R.round(2).to_string())
