"""Perche' la 20 e la 88 non danno correlazione 1: la 20 salvata conta il guadagno del giorno sul prezzo d'ENTRATA (motore della prova 18), la 88 salvata e' oltre i contanti."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura")
import numpy as np
import pandas as pd
import conto_mio as M
D = M.dati(); P, info = M.posizioni(D); cal = D["cal"]
C = cal[(cal >= M.INI) & (cal <= M.FIN)]
a = pd.read_csv(M.DATI / "alpaca_SPY_1Day_2016-01-01_2026-12-12_all.csv.gz", index_col=0)
a.index = pd.DatetimeIndex(pd.to_datetime(a.index, utc=True).tz_convert("America/New_York").tz_localize(None)).normalize()
c = a["Close"]
s = pd.read_csv(M.RIC / "prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", index_col=0, parse_dates=True)["netto"].reindex(C)
x = pd.Series(0.0, index=c.index)
for e, v, u in info["20"]:
    g = c.index[(c.index > e) & (c.index <= u)]
    x[g] += c.diff()[g] / c[e]
    x[e] -= 2e-4
    x[u] -= (2e-4 + 2.06e-5) * c[u] / c[e]
print("20: scarto massimo con il guadagno contato sul prezzo d'entrata:", f"{(x.reindex(C) - s).abs().max():.1e}", "correlazione", round(np.corrcoef(x.reindex(C), s)[0, 1], 8))
w = pd.Series(P["88"]["IEF"][1], index=cal); r = D["ch"]["IEF"].pct_change(); dv = w.shift(-1).fillna(w) - w
y = (w * (r - D["c"]) - 1e-4 * dv.abs() - 2.06e-5 * (-dv).clip(lower=0)).reindex(C)
z = pd.read_csv(M.RIC / "prova_088/risultati/chiuso_2025_2026_giornaliero.csv", index_col=0, parse_dates=True)["netto"].reindex(C)
print("88: scarto massimo togliendo i contanti nei giorni dentro:", f"{(y - z).abs().max():.1e}")
