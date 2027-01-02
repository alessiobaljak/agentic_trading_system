"""Prova 365: i casi del riquadro dei fondi e delle azioni. Solo conti di righe e di titoli, nessun rendimento."""
import sys
from pathlib import Path
import numpy as np, pandas as pd

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
FINE = pd.Timestamp("2024-12-31")
PAESI = "EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ EWS EWU EWW".split()
SETTORI = "XLB XLE XLF XLI XLK XLP XLU XLV XLY".split()
FILE = {s: f"p28_yahoo_{s}.csv" for s in PAESI}
FILE.update({s: f"p213/yahoo_{s}.csv" for s in SETTORI + "IYZ IYR IBB OIH SOXX IGV IYT VNQ KBE KIE XBI XHB IHI ITA ITB GDX KRE XME XOP XRT".split()})
FILE.update({s: f"p256/yahoo_{s}.csv" for s in ("DIA", "IWM")})
FILE.update({"SPY": "SPY.csv", "QQQ": "QQQ.csv", "IEF": "p224/p28_yahoo_IEF.csv", "TLT": "p224/p28_yahoo_TLT.csv", "RSP": "yahoo_RSP.csv",
             "GLD": "p28_yahoo_GLD.csv", "HYG": "p42_yahoo_HYG.csv", "DBC": "p224/p61_yahoo_DBC.csv"})
MERCATO = {"VIX": "p40c_yahoo_VIX.csv", "UUP": "p224/p61_yahoo_UUP.csv"}


def leggi(rel):
    d = pd.read_csv(D / rel)
    d.columns = [c.lower().replace(" ", "").replace("_", "") for c in d.columns]
    col = next((c for c in ("date", "data") if c in d.columns), d.columns[0])
    d["data"] = pd.to_datetime(d[col].astype(str).str[:10], errors="coerce")
    d = d[(d.data >= "1999-01-01") & (d.data <= FINE)].dropna(subset=["data"]).drop_duplicates("data").set_index("data").sort_index()
    return d


def fondi():
    cal = leggi("SPY.csv").index
    print("calendario", len(cal), "ricerca 1999-2011", int(((cal.year >= 1999) & (cal.year <= 2011)).sum()), "conferma 2012-2015",
          int(((cal.year >= 2012) & (cal.year <= 2015)).sum()), "esame 2016-2024", int((cal.year >= 2016).sum()))
    pieni = []
    V, mancanti, zero, piatti = {}, {}, {}, {}
    for s, f in FILE.items():
        d = leggi(f)
        assert {"open", "high", "low", "close", "adjclose", "volume"} <= set(d.columns), s
        V[s] = pd.Series(1.0, d.index).reindex(cal)
        att = cal[(cal >= d.index.min())]
        mancanti[s] = len(att.difference(d.index))
        zero[s] = int((d.volume == 0).sum())
        piatti[s] = int((d.high == d.low).sum())
        if d.index.max() < FINE:
            print("finisce prima", s, d.index.max().date())
    V = pd.DataFrame(V)
    n = V.notna().groupby(cal.year).max().sum(axis=1)
    print("fondi", len(FILE), "per anno:", {int(a): int(n[a]) for a in (1999, 2002, 2005, 2007, 2012, 2016, 2024)})
    v = V.notna()
    print("fondo-giorni ricerca+conferma", int(v[cal.year <= 2015].sum().sum()), "esame", int(v[cal.year >= 2016].sum().sum()))
    print("giorni mancanti:", {s: k for s, k in mancanti.items() if k})
    print("giorni a volume zero (primi 8):", dict(sorted(((s, k) for s, k in zero.items() if k), key=lambda x: -x[1])[:8]), "totale", sum(zero.values()))
    print("giorni con massimo uguale al minimo, totale", sum(piatti.values()))
    for s, f in MERCATO.items():
        d = leggi(f)
        print("mercato", s, len(d), d.index.min().date(), d.index.max().date())


def azioni():
    from stock.ricerca.serie_complete import attacca_serie
    b = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "data", "c_r", "dollari"])
    b = b[(b.data <= FINE) & (b.dollari > 0)].sort_values(["col", "data"])
    b["med"] = b.groupby("col").dollari.transform(lambda x: x.rolling(63, min_periods=63).median())
    fine_mese = b.groupby(b.data.dt.to_period("M")).data.max()
    u = b[b.data.isin(set(fine_mese)) & b.med.notna() & (b.c_r > 5)].copy()
    L = pd.read_parquet(D / "legame_tutte.parquet")
    L = L[L.tipo.isin(["forte", "confermato"])]
    u["cik"] = attacca_serie(u[["data", "col"]], L=L).set_index(u.index).cik if False else None
    z = attacca_serie(u[["data", "col"]].reset_index(drop=True), L=L)
    u = u.reset_index(drop=True)
    u["cik"] = z.cik.to_numpy()
    u = u[u.cik.notna()]
    u["posto"] = u.groupby("data").med.rank(ascending=False, method="first")
    u = u[u.posto <= 300]
    per_mese = u.groupby("data").size()
    print("azioni: mesi", len(per_mese), "titoli per mese min/mediana/max", int(per_mese.min()), int(per_mese.median()), int(per_mese.max()))
    print("titoli diversi mai entrati", u.col.nunique(), "per anno:", u.groupby(u.data.dt.year).col.nunique().to_dict())
    print("primo mese utile", per_mese.index.min().date(), "dieci di dicembre 2019:", u[u.data == u[u.data.dt.strftime("%Y-%m") == "2019-12"].data.max()].sort_values("posto").col.head(10).tolist())


if __name__ == "__main__":
    fondi()
    azioni()
