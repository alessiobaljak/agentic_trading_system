"""Prova 297: pannello dei prezzi, giorni previsti e casi. Nessun rendimento qui. Uso: python3 -m stock.ricerca.prova_297.casi (scrive dati/p297/casi.parquet)"""
import contextlib, io, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import serie_complete as S
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import controlla_serie

R = Path("/home/user/agentic_trading_system/stock/ricerca"); D = R / "dati/p297"; FINE = pd.Timestamp("2024-12-31")


def calendario():
    s = pd.read_csv(R / "dati/SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2015-01-01") & (s.index <= FINE)]


class Pannello:
    def __init__(self):
        spy = calendario(); spy = spy[spy.index >= "2016-01-01"]; self.K = spy.index
        self.spy_a, self.spy_r = spy["Adj Close"].to_numpy(float), spy["Close"].to_numpy(float)
        p = S.barre(); p = p[p.data <= FINE]; controlla_serie(pd.DatetimeIndex(p.data.unique()), prova=297)
        self.cols = pd.Index(sorted(p.col.unique())); self.sim = p.groupby("col").simbolo.first().reindex(self.cols)
        i = self.K.get_indexer(p.data); j = self.cols.get_indexer(p.col); assert (i >= 0).mean() > .9999
        ok = i >= 0; i, j = i[ok], j[ok]
        def tav(v):
            a = np.full((len(self.K), len(self.cols)), np.nan, "float64"); a[i, j] = p[v].to_numpy(float)[ok]; return a
        self.c, o, self.cr, dol = tav("c_a"), tav("o_a"), tav("c_r"), tav("dollari"); del p
        el = set(pd.read_csv(ELENCO, keep_default_na=False).simbolo); n = 0
        with contextlib.redirect_stdout(io.StringIO()):
            for k, s in enumerate(self.sim):
                if s not in el: continue
                C = pd.DataFrame({s: self.c[:, k]}, index=self.K); O = pd.DataFrame({s: o[:, k]}, index=self.K)
                X, _ = correggi(C, O); n += int((~np.isclose(X[s], C[s], equal_nan=True)).any()); self.c[:, k] = X[s].to_numpy()
        self.rettificate = n
        self.med = pd.DataFrame(dol).rolling(60, min_periods=20).median().to_numpy()
        t = pd.read_csv(R / "dati/titoli_alpaca.csv", keep_default_na=False)
        fondi = set(t.simbolo[t.nome.str.contains(r"\b(?:ETF|ETFs|ETN|ETNs|Fund|Trust)\b", case=False, regex=True)])
        self.fondo = self.sim.isin(fondi).to_numpy()
        L = pd.read_parquet(S.LEGAME); L["col"] = self.cols.get_indexer(L.col); L = L[L.col >= 0]
        self.legame = {c: list(zip(x.col, x.da, x.a)) for c, x in L.groupby("cik")}


def visti():
    """(cik, giorno, D, persone) con D = stesso giorno un anno dopo (poi la seduta seguente), contando solo i moduli depositati prima dell'entrata."""
    m = pd.concat([pd.read_parquet(f) for f in sorted(D.glob("f_*.parquet"))]).drop_duplicates(["acc", "giorno", "persona"])
    K = calendario().index; K = K[K >= "2016-01-01"]
    m = m[(m.giorno >= "2015-01-01") & (m.giorno <= "2023-12-31")]
    dopo = m.giorno + pd.DateOffset(years=1); dopo = dopo.where(~((m.giorno.dt.month == 2) & (m.giorno.dt.day == 29)), dopo + pd.Timedelta(1, "D"))
    i = K.searchsorted(dopo); ok = (i >= 2) & (i < len(K)) & (dopo >= "2016-01-01").to_numpy()
    m, i = m[ok].assign(i=i[ok]), i[ok]
    m = m[m.deposito.to_numpy() < K[i - 1].to_numpy()]
    firme = m.groupby("acc").persona.nunique(); m["congiunto"] = m.acc.map(firme) > 1
    g = m.groupby(["cik", "giorno", "i"]).agg(persone=("persona", "nunique"), moduli=("acc", "nunique"), congiunti=("congiunto", "sum")).reset_index()
    g = g[g.persone >= 3].sort_values(["cik", "i", "persone"], ascending=[True, True, False]).drop_duplicates(["cik", "i"])
    return g.reset_index(drop=True)


def spesa():
    d = pd.read_parquet(D / "spesa.parquet"); d = d[d.val > 0].assign(y=d.fine.dt.year)
    d = d.sort_values(["cik", "y", "pri", "fine"], ascending=[True, True, True, False]).drop_duplicates(["cik", "y"])
    return {(c, y): v for c, y, v in zip(d.cik, d.y, d.val)}


def filtra(P, g, sp, grandezze=None, conta=None):
    """g: tabella con cik e i (seduta di D). Applica universo (dati fino a D-2), grandezza e distanza di 15 sedute. grandezze: se data, non si ricalcola (rimescolato)."""
    out, c = [], {"previsti": len(g), "senza_serie": 0, "fondo": 0, "prezzo_o_scambi": 0, "senza_spesa": 0, "piccoli": 0, "vicini": 0}
    cik, ii = g.cik.to_numpy(), g.i.to_numpy()
    for n in range(len(g)):
        i = int(ii[n]); j = i - 2; t = P.K[j]; E = P.K[i - 1]
        cols = [k for k, da, a in P.legame.get(cik[n], ()) if da <= t <= a and not np.isnan(P.cr[j, k])]
        if not cols: c["senza_serie"] += 1; continue
        cols = [k for k in cols if not P.fondo[k]]
        if not cols: c["fondo"] += 1; continue
        k = max(cols, key=lambda k: np.nan_to_num(P.med[j, k], nan=-1))
        med = P.med[j, k]
        if not (P.cr[j, k] >= 5 and med >= 5e6): c["prezzo_o_scambi"] += 1; continue
        if grandezze is None:
            y = E.year - 1 if E.month >= 5 else E.year - 2
            v = sp.get((cik[n], y))
            if v is None: c["senza_spesa"] += 1; continue
            gr = v / 4 / med
            if gr < 0.25: c["piccoli"] += 1; continue
        else: gr = grandezze[n]
        out.append((int(cik[n]), i, int(k), gr, n))
    d = pd.DataFrame(out, columns=["cik", "i", "k", "grandezza", "riga"]).sort_values(["cik", "i"])
    tieni, ultimo = [], {}
    for r in d.itertuples():
        if r.i - ultimo.get(r.cik, -10**9) >= 15: tieni.append(r.Index); ultimo[r.cik] = r.i
    c["vicini"] = len(d) - len(tieni); d = d.loc[tieni].sort_values(["i", "grandezza"], ascending=[True, False]).reset_index(drop=True)
    d["top100"] = [int((P.med[i - 2] > P.med[i - 2, k]).sum()) < 100 for i, k in zip(d.i, d.k)]
    if conta is not None: conta.update(c, casi=len(d))
    return d


if __name__ == "__main__":
    P = Pannello(); g = visti(); c = {}; d = filtra(P, g, spesa(), conta=c)
    d["visto"] = g.giorno.to_numpy()[d.riga]; d["persone"] = g.persone.to_numpy()[d.riga]; d["congiunti"] = g.congiunti.to_numpy()[d.riga]
    d["data"] = P.K[d.i]; d["simbolo"] = P.sim.to_numpy()[d.k]; d["col"] = P.cols[d.k]
    d.to_parquet(D / "casi.parquet", index=False)
    print(c); print(d.data.dt.year.value_counts().sort_index().to_dict()); print("serie rettificate", P.rettificate, "grandezza mediana", round(d.grandezza.median(), 2))
