"""Prova 274: chi è in portafoglio a ogni fine mese (nessun rendimento) e i conteggi. Uso: python3 -m stock.ricerca.prova_274.membri"""
import numpy as np, pandas as pd
from stock.ricerca.prova_274 import pannello as P
from stock.ricerca.prova_274.segnali import settore

C = P.C
PRIMO, ULTIMO = pd.Period("2016-04", "M"), pd.Period("2024-11", "M")


def prepara():
    p, note = P.pannello()
    x = P.con_societa(p)
    x["mese"] = x.g.dt.to_period("M")
    x = x[(x.mese >= PRIMO) & (x.mese <= ULTIMO)]
    note["senza società nell'universo (quota)"] = round(float(x.cik.isna().mean()), 3)
    # una società una volta sola: la serie più scambiata quel mese
    U = x[x.cik.notna()].sort_values("dv", ascending=False).drop_duplicates(["mese", "cik"]).copy()
    U["cik"] = U.cik.astype("int64")
    return p, U, note


def fine_mese(p):
    g = pd.Series(np.sort(p.g.unique()))
    veri = {m: v for m, v in g.groupby(g.dt.to_period("M")).max().items()}
    for m in pd.period_range("2012-01", "2015-12", freq="M"):
        veri[m] = pd.bdate_range(m.start_time, m.end_time.normalize())[-1]
    return veri


def vivi(S, FM, H, dal):
    """Segnali vivi mese per mese: {mese: {cik: deposito del segnale più recente}}."""
    out = {m: {} for m in pd.period_range(PRIMO, ULTIMO, freq="M")}
    for r in S[S.aumento & (S.depositato >= dal)].sort_values("depositato").itertuples(index=False):
        m = r.depositato.to_period("M")
        if m not in FM:
            continue
        k0 = m if r.depositato < FM[m] else m + 1
        for i in range(H):
            if k0 + i in out:
                out[k0 + i][r.cik] = r
    return out


def lista(U, V):
    z = [(m, cik, r.depositato) for m, d in V.items() for cik, r in d.items()]
    return U.merge(pd.DataFrame(z, columns=["mese", "cik", "deposito"]), on=["mese", "cik"])


def rimescolabili(U, S):
    """A ogni fine mese: società dell'universo il cui ultimo bilancio (<= 456 giorni) ha spesa di ricerca e ricavi >= 25 milioni."""
    s = S.sort_values("depositato")[["cik", "depositato", "rs", "ricavi"]].copy()
    s["depositato"] = s.depositato.astype("datetime64[ns]")
    u = U.sort_values("g").copy(); u["g"] = u.g.astype("datetime64[ns]")
    z = pd.merge_asof(u, s, left_on="g", right_on="depositato", by="cik", allow_exact_matches=False, tolerance=pd.Timedelta(days=456))
    return z[(z.rs > 0) & (z.ricavi >= 25e6)]


if __name__ == "__main__":
    S = pd.read_parquet(C / "segnali.parquet")
    p, U, note = prepara()
    FM = fine_mese(p)
    fine = p.groupby("col").g.max()
    righe = []
    con_prezzi = set(P.attacca(p[p.g.isin(set(FM.values()))][["g", "sim"]]).cik.dropna())
    for nome, H, dal in (("V1", 12, "2015-01-01"), ("V2", 36, "2013-01-01")):
        M = lista(U, vivi(S, FM, H, dal))
        M["uscito"] = M.col.map(fine) < pd.Timestamp("2024-12-24")
        M.to_parquet(C / f"membri_{nome}.parquet", index=False)
        sett = M.sic.map(settore) if "sic" in M else None
        sic = S.drop_duplicates("cik", keep="last").set_index("cik").sic
        M["settore"] = M.cik.map(sic).map(settore)
        M.groupby(["mese", "settore"]).size().unstack(fill_value=0).assign(totale=lambda t: t.sum(axis=1)).to_csv(P.D.parent / "prova_274" / f"conteggi_{nome}.csv")
        n = M.groupby("mese").size()
        u = M.drop_duplicates("col")
        righe.append(f"{nome}: società per mese min {n.min()} mediana {n.median():.0f} max {n.max()}; mesi sotto 30: {int((n < 30).sum())}/{len(n)}; diverse {M.cik.nunique()}, con serie che finisce prima del 2025: {int(u.uscito.sum())}")
        righe.append(f"{nome} media per anno " + str(n.groupby(n.index.year).mean().round(0).astype(int).to_dict()))
        righe.append(f"{nome} settori (quota) " + str(M.settore.value_counts(normalize=True).round(2).to_dict()))
        A = set(S[S.aumento & (S.depositato >= dal)].cik)
        righe.append(f"{nome} società con segnale {len(A)}, mai nell'universo {len(A - set(M.cik))}, di cui senza nessuna serie con prezzi e legame: {len(A - con_prezzi)}")
    R = rimescolabili(U, S)
    R.to_parquet(C / "rimescolabili.parquet", index=False)
    righe.append(f"universo con ricerca per mese: min {R.groupby('mese').size().min()} max {R.groupby('mese').size().max()}")
    print("\n".join([str(note)] + righe))
