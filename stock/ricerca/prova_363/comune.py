"""Prova 363: percorsi, correzioni degli scorpori, indicatori (le formule di dati/p363/tmp/conta.py)."""
import contextlib, io, re, sys
from pathlib import Path
import numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.serie_complete import attacca_serie

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
T = D / "p363" / "tmp"
P = D / "p363"
FINE = pd.Timestamp("2024-12-31")
ANNI = range(2016, 2025)


def fattori():
    """Fattore di correzione (col, data) dalle rettifiche, calcolato su tutta la storia della serie."""
    f = T / "fattori.parquet"
    if f.exists():
        return pd.read_parquet(f)
    sim = sorted(set(pd.read_csv(ELENCO).simbolo))
    b = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "simbolo", "data", "o_a", "c_a"], filters=[("simbolo", "in", sim)])
    b = b[(b.data <= FINE) & (b.c_a > 0)].sort_values(["col", "data"])
    righe = []
    for col, g in b.groupby("col"):
        s = g.simbolo.iloc[0]
        C = pd.DataFrame({s: g.c_a.to_numpy()}, index=pd.DatetimeIndex(g.data))
        O = pd.DataFrame({s: g.o_a.to_numpy()}, index=C.index)
        with contextlib.redirect_stdout(io.StringIO()):
            C2, O2 = correggi(C, O)
        k = (C2[s] / C[s]).to_numpy()
        m = np.abs(k - 1) > 1e-9
        righe.append(pd.DataFrame({"col": col, "data": C.index[m], "f": k[m]}))
    r = pd.concat(righe, ignore_index=True)
    r.to_parquet(f, index=False)
    return r


def casa(da, a, cols=None):
    """Barre di casa corrette, senza volume zero, fino al 31/12/2024."""
    filtri = [("data", ">=", pd.Timestamp(da)), ("data", "<=", min(pd.Timestamp(a), FINE))]
    if cols is not None:
        filtri.append(("col", "in", sorted(cols)))
    p = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"], filters=filtri)
    p = p[(p.dollari > 0) & (p.c_a > 0)].sort_values(["col", "data"]).reset_index(drop=True)
    p = p.merge(fattori(), on=["col", "data"], how="left")
    p["c_a_orig"] = p.c_a
    p["o_a"] = p.o_a * p.f.fillna(1.0)
    p["c_a"] = p.c_a * p.f.fillna(1.0)
    return p.drop(columns="f")


def rsi(x, col, n):
    d = x.groupby(col).diff()
    su = d.clip(lower=0).groupby(col).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().droplevel(0)
    giu = (-d.clip(upper=0)).groupby(col).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().droplevel(0)
    tot = su + giu
    return (100 * su / tot.where(tot > 0)).reindex(x.index).fillna(50.0)


def indicatori(p):
    col = p["col"]
    ret = p.groupby("col").c_a.pct_change()
    segno = np.sign(ret.fillna(0))
    blocco = ((segno != segno.shift()) | (col != col.shift())).cumsum()
    fila = (segno.groupby(blocco).cumcount() + 1) * segno
    r = np.full(len(p), np.nan)
    v = ret.to_numpy()
    for _, i in p.groupby("col", sort=False).indices.items():
        if len(i) < 102:
            continue
        w = sliding_window_view(v[i[1:]], 101)
        r[i[101:]] = 100 * (w[:, :100] < w[:, 100:101]).sum(1) / 100
    p["crsi"] = (rsi(p.c_a, col, 3) + rsi(fila, col, 2) + r) / 3
    p["vol100"] = np.log1p(ret).groupby(col).rolling(100).std().droplevel(0) * np.sqrt(252)
    p["azioni21"] = (p.dollari / p.c_r).groupby(col).rolling(21).mean().droplevel(0)
    p["dol21"] = p.dollari.groupby(col).rolling(21).mean().droplevel(0)
    return p


def universo(p):
    """Colonna `ok`: societa' nel legame, non fondo, non titolo di prova."""
    p = p[~p.simbolo.isin(["CBX", "IGZ", "ZBZX"]) & ~((p.simbolo == "IBO") & (p.data < "2019-01-01"))].reset_index(drop=True)
    t = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    fondi = re.compile(r"\b(ETF|ETN|Fund|Trust|ProShares|Direxion|iShares|Index|Daily|Bull|Bear|2X|3X|SPDR|VanEck|Invesco|Portfolio|Notes)\b", re.I)
    nome = p.simbolo.map(t.nome).fillna("")
    fondo = nome.str.contains(fondi) & ~nome.str.contains(r"Common Stock|Ordinary Share", case=False)
    p = attacca_serie(p, L=pd.read_parquet(D / "legame_tutte.parquet"))
    p["ok"] = p.cik.notna() & ~fondo.to_numpy()
    return p
