"""Rilancia il codice della prova 210 e della misura 211 senza scrivere niente nelle loro cartelle, e confronta con i risultati salvati."""
import json, sys
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from stock.ricerca.prova_210 import prova as V, motore as M
from stock.ricerca.prova_211 import misura as X
from stock.revisioni.capitale_20261228 import conti as C
O = M.offerte(); J = json.load(open(V.RIS / "misure.json"))
co = {v: V.corsa(O, p["entrata"], p["quota"]) for v, p in V.VERSIONI.items()}; S = {v: V.sintesi(k) for v, k in co.items()}
PR = V.probabilita({v: pd.concat([k[1][0], k[2][0]]) for v, k in co.items()})
print("versioni, scarto massimo", max(abs(S[v][k] - J["versioni"][v][k]) for v in S for k in S[v]), "probabilita'", max(abs(PR[v][k] - J["probabilita"][v][k]) for v in PR for k in ("prob_sharpe", "prob_differenza", "prob_sharpe_senza_sconto")))
cas, _ = V.caso(O); q = cas.groupby("periodo").annuo.quantile(.95); print("95esimo centile", q.to_dict(), J["q95"])
for n, kw in (("consegna_3", dict(attesa=3)), ("consegna_10", dict(attesa=10)), ("conto_30000", dict(iniziale=30000.)), ("senza_100", dict(spesa=0.)), ("senza_2_per_periodo", dict(senza=tuple(J["senza_2"])))):
    s = V.sintesi(V.corsa(O, **kw)); print(n, "scarto", max(abs(s[k] - J["accanto"][n][k]) for k in s))
# 211
C.QUI_DATI = {C.PER[0]: C.dati(C.PER[0])}; g = C.gruppo(C.PER[0], [20, 50, 88, 96], "deb")
s = pd.read_csv(X.R210 / "serie.csv.gz", parse_dates=["Date"]); s = s[s.Date >= "2016-01-01"].set_index("Date"); g = g.reindex(s.index).fillna(0.)
o = pd.read_csv(X.R210 / "offerte_V0.csv", parse_dates=["entrata", "uscita"]); o = o[(o.periodo == 2) & (o.presa.astype(str) == "True")]
T = {"SPY": s.SPY, "SPY + scambi (210 V0)": s.V0, "gruppo del demo, leva 2": g, "gruppo + scambi": X.insieme(g, s.SPY, s.V0, o)[0], "gruppo + scambi, senza McKesson": X.insieme(g, s.SPY, s.V0, o[o.nome != "MCK20"])[0],
     "gruppo + scambi, senza Ecolab e Lockheed": X.insieme(g, s.SPY, s.V0, o[~o.nome.isin(["ECL20", "LMT16"])])[0]}
t = pd.read_csv(X.QUI / "risultati" / "tabella.csv", index_col=0)
for n, x in T.items(): print("211", n, round(X.ann(x), 3), round(X.dis(x), 3), "salvati", t.loc[n, "annuo"].round(3), t.loc[n, "discesa"].round(3))
pd.DataFrame({"gruppo": g, "V0": s.V0, "SPY": s.SPY}).to_csv("/home/user/agentic_trading_system/stock/ricerca/dati/p210_revisione/serie_211.csv")
