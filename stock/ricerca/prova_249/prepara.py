"""Prova 249, preparazione senza rendimenti di strategia. Uso: python3 -m stock.ricerca.prova_249.prepara universo|copertura"""
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.legame import attacca, legame
from stock.ricerca.dati_comuni import FONDI
from stock.ricerca.prova_249.scarica import D, DATI, candidati
from stock.ricerca.rettifiche import correggi

QUI = Path(__file__).parent
CAMPI = ["o", "c", "v", "vw"]


def calendario():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    s = vault.taglia(s)
    return s[s.index >= "2016-01-01"]


def lungo(S, agg):
    """Barre giornaliere dei simboli: file per simbolo gia' in casa, il resto da p249. Volume zero buttato."""
    P = []
    resto = set(S)
    for s in S:
        f = DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{agg}.csv.gz"
        if f.exists():
            resto.discard(s)
            try:
                d = pd.read_csv(f, usecols=["ora", "Open", "Close", "Volume"])
            except (ValueError, pd.errors.EmptyDataError):
                continue
            P.append(pd.DataFrame({"sim": s, "g": pd.to_datetime(d.ora.astype(str).str[:10]), "o": d.Open, "c": d.Close, "v": d.Volume}))
    n_casa = len(S) - len(resto)
    b = [pd.read_parquet(f) for f in sorted(glob.glob(str(D / f"barre_{agg}" / "*.parquet")))]
    if b:
        b = pd.concat(b)
        P.append(b[b.sim.isin(resto)][["sim", "g", "o", "c", "v"]])
    d = pd.concat(P, ignore_index=True)
    d = d[(d.v > 0) & (d.c > 0) & (d.g >= "2016-01-01") & (d.g <= "2024-12-31")].drop_duplicates(["sim", "g"])
    print(agg, "simboli con barre", d.sim.nunique(), "file gia' in casa", n_casa, flush=True)
    return d


def matrici():
    S = candidati()
    cal = calendario().index
    M = {}
    for agg, k in (("raw", "r"), ("all", "a")):
        d = lungo(S, agg)
        fuori = d[~d.g.isin(cal)].g.nunique()
        print("giorni fuori dal calendario SPY:", fuori)
        for c in ("o", "c") + (("v",) if agg == "raw" else ()):
            M[c + k] = d.pivot(index="g", columns="sim", values=c).reindex(cal).astype("float64")
    col = sorted(set(M["cr"].columns) & set(M["ca"].columns))
    print("simboli solo grezzi o solo corretti:", len(set(M["cr"].columns) ^ set(M["ca"].columns)))
    M = {k: x.reindex(columns=col) for k, x in M.items()}
    M["ca"], M["oa"] = correggi(M["ca"], M["oa"])
    for k, x in M.items():
        x.to_parquet(D / f"m_{k}.parquet")
    return M


def sic_noti():
    s = pd.concat([pd.read_parquet(f, columns=["cik", "sic", "filed"]).drop_duplicates() for f in sorted(glob.glob(str(DATI / "conti" / "*.parquet")))])
    s["filed"] = pd.to_datetime(s.filed.astype(str), format="%Y%m%d")
    s["sic"] = pd.to_numeric(s.sic, errors="coerce")
    return s.dropna().drop_duplicates(["cik", "filed"]).sort_values("filed")


def date_segnale(cal):
    fine = pd.Series(cal, index=cal).groupby(cal.to_period("M")).max()
    return [g for g in fine if (cal <= g).sum() >= 63 and g < pd.Timestamp("2024-12-01")]


def universo():
    M = matrici()
    cr, v = M["cr"], M["vr"]
    cal = cr.index
    doll = (cr * v).fillna(0.0).rolling(63).mean()
    G = date_segnale(cal)
    A = pd.read_csv(D / "attivita_tutte.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.astype(str)
    largo = set(A[A.str.contains(r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|\b[23]X\b|Leveraged|Ultra|\bIndex\b|Select Sector|VelocityShares|\bTrust Series\b|iPath|ETRACS|MicroSectors|VanEck|WisdomTree|Gold Trust|Silver Trust", case=False, regex=True)].index)
    netto = set(A[A.str.contains(r"\bETF\b|\bETN\b|iShares|SPDR|ProShares|Direxion", case=False, regex=True)].index)
    F = set(FONDI)
    P = []
    for g in G:
        ok = (cr.loc[g] >= 5) & (doll.loc[g] > 0)
        s = doll.loc[g][ok]
        s = s[~s.index.isin(F)].sort_values(ascending=False).head(3500)
        P.append(pd.DataFrame({"g": g, "sim": s.index, "dollari": s.to_numpy(), "prezzo": cr.loc[g, s.index].to_numpy()}))
    u = pd.concat(P, ignore_index=True)
    u = attacca(u, legame())
    S = sic_noti()
    primo = S.drop_duplicates("cik").set_index("cik").sic
    u["cik"] = u.cik.astype("float64")
    S["cik"] = S.cik.astype("float64")
    u = pd.merge_asof(u.sort_values("g"), S.rename(columns={"filed": "g"}), on="g", by="cik")
    u["sic"] = u.sic.fillna(u.cik.map(primo))
    # stessa serie sotto due simboli (nome vecchio e nuovo): stesso prezzo grezzo e scambi entro l'1%; resta quella con la societa' riconosciuta.
    # Si fa PRIMA di togliere i settori, altrimenti il nome vecchio di una banca resterebbe.
    u = u.assign(_p=u.prezzo.round(3), _senza=u.cik.isna()).sort_values(["g", "_p", "dollari"])
    nuovo = (u.g != u.g.shift()) | (u._p != u._p.shift()) | (u.dollari / u.dollari.shift() > 1.01)
    u = u.assign(_n=nuovo.cumsum()).sort_values(["_n", "_senza", "dollari"], ascending=[True, True, False])
    u = u[~u._n.duplicated()].drop(columns=["_p", "_n"])
    # fondi quotati: per nome, ma una societa' con numero SEC e settore non si toglie mai per il nome
    u = u[~((u.sim.isin(largo) & (u.cik.isna() | u.sic.isna())) | (u.sim.isin(netto) & u.cik.isna()))]
    u = u[~(((u.sic >= 6000) & (u.sic <= 6999)) | ((u.sic >= 4900) & (u.sic <= 4999)))]
    u = u.sort_values(["g", "dollari", "_senza"], ascending=[True, False, True]).drop(columns="_senza")
    u = u[u.cik.isna() | ~u.duplicated(["g", "cik"])]
    u = u.groupby("g").head(1000).reset_index(drop=True)
    u.to_parquet(D / "universo.parquet")
    cik = sorted(int(x) for x in u.cik.dropna().unique())
    (D / "cik.txt").write_text("\n".join(map(str, cik)))
    n = u.groupby("g").size()
    print("mesi", len(G), str(G[0])[:10], str(G[-1])[:10], "| societa' per mese", n.min(), n.max(), "| senza societa' riconosciuta in media", round(u.cik.isna().groupby(u.g).sum().mean(), 1),
          "| senza SIC", round(u.sic.isna().groupby(u.g).sum().mean(), 1), "| numeri di societa' da chiedere", len(cik))


def punteggi(u, d):
    """Per ogni (mese, societa'): l'ultima data di bilancio con tutte e due le voci depositate fino al giorno del segnale, non piu' vecchia di 200 giorni."""
    d = d.dropna(subset=["end", "filed", "val"]).copy()
    d["end"], d["filed"] = pd.to_datetime(d.end), pd.to_datetime(d.filed)
    d = d.sort_values(["filed", "accn"])
    per = {c: x for c, x in d.groupby("cik")}
    R = []
    for r in u.itertuples():
        x = per.get(r.cik) if np.isfinite(r.cik) else None
        val = (np.nan, pd.NaT, pd.NaT)
        if x is not None:
            y = x[(x.filed <= r.g) & (x.end >= r.g - pd.Timedelta(days=200)) & (x.end <= r.g)]
            if len(y):
                z = y.drop_duplicates(["tag", "end"], keep="last").pivot(index="end", columns="tag", values="val")
                if {"Assets", "LongTermDebtCurrent"} <= set(z.columns):
                    z = z.dropna()
                    z = z[(z.Assets > 0) & (z.LongTermDebtCurrent >= 0)]
                    if len(z):
                        e = z.index.max()
                        val = (z.LongTermDebtCurrent[e] / z.Assets[e], e, y[y.end == e].filed.max())
        R.append(val)
    return u.assign(punteggio=[a for a, _, _ in R], bilancio=[b for _, b, _ in R], deposito=[c for _, _, c in R])


def luce(G):
    import yfinance as yf
    P = {}
    for s in ("HYG", "IEF"):
        f = D / f"yahoo_{s}.csv"
        if not f.exists():
            d = yf.download(s, start="2015-01-01", end="2025-01-01", progress=False, auto_adjust=False)
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            vault.taglia(d).to_csv(f)
        P[s] = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True))["Adj Close"]
    cal = calendario().index
    j = pd.concat(P, axis=1).dropna()
    assert j.index.min() < pd.Timestamp("2015-02-01") and not set(cal) - set(j.index), "HYG/IEF: giorni mancanti " + str(sorted(set(cal) - set(j.index))[:5])
    q = j.HYG / j.IEF
    m = q.rolling(126).mean()
    return pd.Series({g: bool(q[g] < m[g]) for g in G}), pd.Series({g: float(q[g] / m[g] - 1) for g in G})


def copertura():
    u = pd.read_parquet(D / "universo.parquet")
    d = pd.read_parquet(D / "debito.parquet")
    p = punteggi(u, d)
    p.to_parquet(D / "punteggi.parquet")
    g = p.groupby("g")
    n = g.punteggio.count()
    acc, dist = luce(list(n.index))
    t = pd.DataFrame({"mese_segnale": n.index, "societa": g.size().to_numpy(), "con_societa_riconosciuta": g.cik.count().to_numpy(), "con_dato": n.to_numpy(),
                      "con_dato_maggiore_di_zero": g.punteggio.apply(lambda x: int((x > 0).sum())).to_numpy(), "luce_accesa": acc.to_numpy(), "rapporto_meno_media": dist.round(5).to_numpy()})
    t.to_csv(QUI / "copertura.csv", index=False)
    print("con dato in media", round(n.mean(), 1), "min", n.min(), "max", n.max(), "| maggiore di zero in media", round(t.con_dato_maggiore_di_zero.mean(), 1))
    print("per anno (media):", t.groupby(t.mese_segnale.dt.year).con_dato.mean().round(0).astype(int).to_dict())
    print("mesi con la luce accesa", int(acc.sum()), "su", len(acc), "| per anno di segnale", acc.groupby(pd.DatetimeIndex(acc.index).year).sum().to_dict())
    print("punteggi oltre 1:", int((p.punteggio > 1).sum()), "| oltre 0,5:", int((p.punteggio > 0.5).sum()), "di", int(p.punteggio.count()))


if __name__ == "__main__":
    {"universo": universo, "copertura": copertura}[sys.argv[1]]()
