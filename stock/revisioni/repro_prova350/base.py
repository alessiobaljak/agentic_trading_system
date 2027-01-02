"""Revisione della prova 350: conto rifatto da zero, senza importare nulla di prova_350, prova_348, prova_176 o prova_172.
Solo giorni fino al 31/12/2024. Uso: dagli altri file di questa cartella."""
from pathlib import Path
import math
import numpy as np
import pandas as pd

RADICE = Path("/home/user/agentic_trading_system/stock/ricerca")
DATI = RADICE / "dati"
TMP = DATI / "rev350"
TMP.mkdir(exist_ok=True)
CONTO = 10_000.0


def titoli():
    """I 50 titoli di ogni notte, scritti da capo dalle regole. Salva una copia piccola."""
    f = TMP / "titoli.parquet"
    if f.exists():
        return pd.read_parquet(f)
    z = pd.read_parquet(DATI / "p176d" / "tavola.parquet")
    assert z.g.max() <= pd.Timestamp("2024-12-31")
    lk = (z.sim == "LK") | z.sim.str.startswith("LK~")
    z.loc[lk & (z.g == "2020-04-06"), "y"] = -0.43
    lontana = ((z.ch / z.P1 - 1).abs() > 0.15) | z.ch.isna() | z.P1.isna()
    z["asta_sostituita"] = lontana
    z.loc[lontana, "ch"] = z.loc[lontana, "P1"]
    med = z.groupby("g").V2.transform("median")
    diversi = (z.y - z.yb).abs() > 0.05
    alto = z.V2 > med
    z["y0"] = z.y
    z.loc[diversi & alto, "y"] = z.loc[diversi & alto, ["y", "yb"]].min(axis=1)
    z.loc[diversi & ~alto, "y"] = z.loc[diversi & ~alto, ["y", "yb"]].max(axis=1)
    z["prezzo_peggiore"] = diversi
    z.loc[(z.sim == "BHVN") & (z.g == "2022-10-03"), ["y", "yb"]] = 0.0
    doppio = z.duplicated(["g", "P1", "ch"], keep="first") & z.ch.notna()
    z = z[~doppio & (z.g < "2024-12-31")]
    z = z[z.P1 * 1.01 <= 200.0]
    z = z[z.V2.notna()]
    R = []
    for g, d in z.groupby("g", sort=True):
        if len(d) < 70:
            print("notte con pochi titoli", g, len(d)); continue
        v = d.V2.to_numpy()
        su = np.argsort(-v, kind="stable")[:25]
        poss = np.where(~(d.giu.to_numpy() < -0.07))[0]
        giu = poss[np.argsort(v[poss], kind="stable")[:25]]
        assert not set(su) & set(giu)
        a = d.iloc[su].assign(lato=1); b = d.iloc[giu].assign(lato=-1)
        R.append(pd.concat([a, b]))
    r = pd.concat(R, ignore_index=True)
    r.to_parquet(f)
    return r


def vix():
    v = pd.read_csv(DATI / "p34_yahoo_VIX.csv", parse_dates=["Date"])
    v = v[(v.Date >= "2000-01-01") & (v.Date <= "2024-12-31")].dropna(subset=["Close"])
    return v.set_index("Date").Close


def somma_v0(notti, ritardo=1, inizio="2000-01-01", tetto=1.9, pavimento=1.0, scala=1.0, finestra=None):
    """m della V0: un ciclo semplice, sera per sera, con le sole chiusure prima della sera (ritardo=1)."""
    v = vix(); v = v[v.index >= inizio]
    date, val = v.index.values, v.to_numpy()
    out, dat = [], []
    for g in notti:
        n = int(np.searchsorted(date, np.datetime64(g), side="left")) - (ritardo - 1)   # chiusure con data < g
        passato = val[:n] if finestra is None else val[max(0, n - finestra):n]
        m = scala * passato[-1] / float(np.median(passato))
        out.append(min(tetto, max(pavimento, m))); dat.append(pd.Timestamp(date[n - 1]))
    return pd.Series(out, index=notti), pd.Series(dat, index=notti)


def contanti(notti):
    d = pd.read_csv(DATI / "fred_DTB3.csv") if (DATI / "fred_DTB3.csv").exists() else pd.read_csv(DATI / "p61_fred_DTB3.csv")
    d.columns = ["d", "t"]; d["d"] = pd.to_datetime(d.d); d["t"] = pd.to_numeric(d.t, errors="coerce"); d = d[d.d <= "2024-12-31"].dropna()
    dt, tv = d.d.values, d.t.to_numpy()
    return pd.Series([tv[np.searchsorted(dt, np.datetime64(g), side="left") - 1] / 100 / 252 for g in notti], index=notti)


def rifai(t, m, c, extra=0.0, asta=0.0043, sec=20.6e-6, finra=0.000166, prestito=0.03, debito=0.0675, conto=CONTO, tetto=2.0, y="y", interessi_contanti=True, maschera=None):
    """Conto notte per notte: m = Serie per notte. extra = scarto per lato (frazione)."""
    fetta = conto / 50.0
    mm = t.g.map(m).to_numpy()
    q = np.floor(mm * fetta / (t.P1.to_numpy() * 1.01))
    if maschera is not None:
        q = np.where(maschera, q, 0.0)
    d = pd.DataFrame({"g": t.g.to_numpy(), "val": q * t.ch.to_numpy(), "q": q})
    lordo = d.groupby("g").val.sum()
    oltre = lordo[lordo > tetto * conto]
    if len(oltre):
        k = d.g.map(tetto * conto / oltre).fillna(1.0).to_numpy()
        q = np.where(k < 1, np.floor(q * k), q); d["q"] = q; d["val"] = q * t.ch.to_numpy()
    lato = t.lato.to_numpy(); yy = t[y].fillna(0).to_numpy(); gg = t.giorni.to_numpy()
    d["guadagno"] = d.val * lato * yy
    d["sec"] = d.val * sec
    d["prestito"] = np.where(lato < 0, d.val * prestito / 360 * gg, 0.0)
    d["scarto"] = d.val * 2 * extra
    d["com"] = 2 * asta * q + np.minimum(finra * q, 8.30)
    d["lunghi"] = np.where(lato > 0, d.val, 0.0)
    s = d.groupby("g")[["guadagno", "sec", "prestito", "scarto", "com", "lunghi", "val", "q"]].sum()
    s["giorni"] = t.groupby("g").giorni.first()
    s["debito"] = debito / 360 * s.giorni * (s.lunghi - conto).clip(lower=0)
    m = m.reindex(s.index)
    s["contanti"] = (c.reindex(s.index) * (1 - m / 2).clip(lower=0) * conto) if interessi_contanti else 0.0
    s["netto"] = s.guadagno - s.sec - s.prestito - s.scarto - s.com - s.debito + s.contanti
    s["m"] = m
    s["tagliata"] = s.index.isin(oltre.index)
    return s.netto / conto, s


def annuo(x): return float(np.exp(np.log1p(x).sum() * 252 / len(x)) - 1)
def discesa(x):
    v = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x))]); return float((v / np.maximum.accumulate(v) - 1).min())
def sharpe(x): x = np.asarray(x); return float(x.mean() / x.std(ddof=1) * math.sqrt(252))
def anni(x): return {int(a): 100 * float(np.prod(1 + v) - 1) for a, v in x.groupby(x.index.year)}


def nw(x, L):
    u = np.asarray(x, float); u = u - u.mean(); n = len(u)
    s = (u @ u) / n + sum(2 * (1 - k / (L + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, L + 1))
    return s


def t_robusto(x, L=20):
    """t = media / errore standard di Newey-West (rifatto da zero)."""
    x = np.asarray(x, float); return float(x.mean() / math.sqrt(nw(x, L) / len(x)))


def spy(notti):
    y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date"); y = y[y.index <= "2024-12-31"]
    return (y["Adj Close"].shift(-1) / y["Adj Close"] - 1).reindex(notti)
