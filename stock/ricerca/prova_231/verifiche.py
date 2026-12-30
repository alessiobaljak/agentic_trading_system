"""Verifiche indipendenti (nessuna variante nuova): segnale rifatto da f(d) come nelle regole, conto A rifatto a mano senza spese d'asta, errore della stima delle 15:45."""
import json
import numpy as np, pandas as pd
import dati, prova as P

y, m, _ = dati.carica()
q = pd.read_csv(P.RIS / "quote_decise.csv", index_col=0, parse_dates=True)
x = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
r, rs, g, gs = P.segnali(y, m)
_, _, _, w = P.volatilita_pesata(y)
f = w.shift(2) - w.shift(3)
ses = r.index
diff = 0
for t in q.index:                                        # quota A rifatta con f(d) scritto nelle regole
    i = ses.get_loc(t)
    arrivo = w.iloc[i - 1] - w.iloc[i - 2] <= -0.05 or gs.iloc[i] <= -0.05
    recente = (f.iloc[i - 4:i + 1] <= -0.05).any()
    att = 0.5 if arrivo else (1.5 if recente else 1.0)
    diff += att != q.loc[t, "A"]
h = q["A"].shift(1).iloc[1:]
cal = pd.Series(q.index, index=q.index).diff().dt.days.iloc[1:]
tot = y["Adj Close"].pct_change().loc[h.index]
a_mano = h * tot + (1 - h).clip(lower=0) * x["contanti"] - (h - 1).clip(lower=0) * 0.0675 * cal / 360
e = np.log(y["Close"].loc[m.index] / m["p1545_grezzo"])
err = (gs - g).loc["2016":]
o = {"giorni_con_quota_A_diversa": int(diff), "annuo_A_rifatto_senza_spese_asta": P.annuo(a_mano), "scarto_massimo_giornaliero_col_conto": float((a_mano - x["A"]).abs().max()),
     "ultimo_quarto_ora_rendimento": {"medio": float(e.mean()), "deviazione": float(e.std()), "massimo": float(e.abs().max())},
     "errore_stima_flusso": {"mediano_assoluto": float(err.abs().median()), "p90": float(err.abs().quantile(.9)), "massimo": float(err.abs().max())}}
(P.RIS / "verifiche.json").write_text(json.dumps(o, indent=1))
print(o)
