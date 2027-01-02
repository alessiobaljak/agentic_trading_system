"""Conta righe titolo-giorno, titoli e buchi dell'universo. Nessun rendimento calcolato."""
import re
import numpy as np, pandas as pd

D = "/home/user/agentic_trading_system/stock/ricerca/dati"
FONDO = re.compile(r"\b(?:ETF|ETN|ETP|Fund|Funds|Index|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|WisdomTree|VanEck|Global X|First Trust Exchange|Trust Units|Notes due|Warrants?|Rights?|Units?|Preferred|Depositary Shares each)\b", re.I)
PROVA = re.compile(r"^(CBX|IGZ|ZBZX)")

p = pd.read_parquet(f"{D}/barre_tutte.parquet").sort_values(["col", "data"]).reset_index(drop=True)
vol0 = p.dollari <= 0
p = p[~vol0]
N = pd.read_csv(f"{D}/titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
fondi_noti = "SPY QQQ IWM DIA XLF XLE XLK GLD SLV TLT HYG LQD EEM EFA VXX UVXY TQQQ SQQQ SOXL SMH XBI ARKK VOO IVV VTI".split()
presenti = sorted(set(fondi_noti) & set(p.simbolo.unique()))
nome = p.simbolo.map(N).fillna("")
via = p.simbolo.str.match(PROVA) | ((p.simbolo == "IBO") & (p.data < "2019-01-01")) | nome.str.contains(FONDO)
print("righe", len(p), "a volume zero tolte", int(vol0.sum()), "tolte come fondi o prove di borsa", int(via.sum()), "fondi noti ancora presenti prima del filtro", presenti)
p = p[~via].copy()
g = p.groupby("col", sort=False)
p["n_prima"] = g.cumcount()
p["med"] = g.dollari.transform(lambda s: s.rolling(63, min_periods=50).median())
cal = np.sort(p.data.unique())
p["t"] = np.searchsorted(cal, p.data.to_numpy())
fine_mese = pd.Series(cal).groupby(pd.Series(cal).dt.to_period("M")).max().to_numpy()
u = p[p.data.isin(fine_mese) & (p.c_r >= 5) & (p.n_prima >= 252) & p.med.notna()].copy()
u["posto"] = u.groupby("data").med.rank(ascending=False, method="first")
u = u[u.posto <= 1000]
mesi = u.data.dt.to_period("M")
print("fine mese con universo", mesi.nunique(), str(mesi.min()), str(mesi.max()), "titoli per mese min/med", int(u.groupby("data").size().min()), int(u.groupby("data").size().median()))
print("serie diverse mai nell'universo", u.col.nunique(), "di cui finite prima del 2024-12-20", int((p.groupby("col").data.max().reindex(u.col.unique()) < "2024-12-20").sum()))
print("scambi mediani del 1000esimo titolo (milioni), per anno", (u[u.posto == u.groupby("data").posto.transform("max")].groupby(u.data.dt.year).med.median() / 1e6).round(0).astype(int).to_dict())
# righe titolo-giorno: giorni del mese dopo la scelta
u["mese_uso"] = (u.data.dt.to_period("M") + 1)
p["mese_uso"] = p.data.dt.to_period("M")
r = p[["col", "data", "t", "mese_uso", "simbolo"]].merge(u[["col", "mese_uso"]], on=["col", "mese_uso"])
r = r[r.data <= "2024-12-31"]
print("righe titolo-giorno nell'universo", len(r), "per anno", r.data.dt.year.value_counts().sort_index().to_dict())
s = r.data.dt.year >= 2017
print("righe dal 2017", int(s.sum()), "a passo di 5 sedute", int((s & (r.t % 5 == 0)).sum()))
# buchi: sedute mancanti in mezzo, per le righe dell'universo
salto = p.groupby("col", sort=False).t.diff()
p["buco"] = (salto > 1)
b = p[["col", "data", "buco"]].merge(r[["col", "data"]], on=["col", "data"])
print("righe dell'universo subito dopo una seduta mancante", int(b.buco.sum()), "serie", b[b.buco].col.nunique())
h = pd.read_parquet(f"{D}/p176d_barre.parquet", columns=["simbolo", "data", "h_a", "c_r"]).drop_duplicates(["simbolo", "data"])
k = r[["simbolo", "data"]].merge(p[["col", "simbolo", "data", "c_r"]][["simbolo", "data", "c_r"]].drop_duplicates(["simbolo", "data"]), on=["simbolo", "data"], how="left")
k = k.merge(h.rename(columns={"c_r": "c2"}), on=["simbolo", "data"], how="left")
ok = k.h_a.notna() & ((k.c_r / k.c2 - 1).abs() < 0.01)
print("quota con massimo e minimo in p176d (stesso simbolo, giorno e prezzo)", round(float(ok.mean()), 4), "per anno", ok.groupby(k.data.dt.year).mean().round(3).to_dict())
r[["col", "data", "t"]].to_parquet(f"{D}/p368/tmp/universo_righe.parquet", index=False)
