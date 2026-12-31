"""1. La versione fissata rifatta con il motore del revisore, contro le serie della prova. Anche ora dei depositi e filtro."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285")
import numpy as np, pandas as pd
import motore as M

e, B, A, f, S = M.prepara()
# l'ora di accettazione è davvero in tempo universale? dopo le 17:30 di New York la SEC mette la data del giorno di borsa dopo
t = e.ora_ny.dropna()
ore = t.dt.hour + t.dt.minute / 60
stesso = pd.Series([x.date() == d.date() for x, d in zip(t, e.data[t.index])], index=t.index)
print("depositi letti in ora di New York: fino alle 17:30 stessa data", int(stesso[ore <= 17.5].sum()), "su", int((ore <= 17.5).sum()), "| dopo le 17:30 stessa data", int(stesso[ore > 17.5].sum()), "su", int((ore > 17.5).sum()))
print("depositi dalle 16 in poi", int((ore >= 16).sum()), "| prima delle 9:30", int((ore < 9.5).sum()), "| ora più bassa e più alta", round(ore.min(), 2), round(ore.max(), 2), "| senza ora", int(e.ora_ny.isna().sum()))
F = pd.read_csv(M.D / "filtro.csv", parse_dates=["entrata"], keep_default_na=False, na_values=[""])
F = F[F.passa]
print("eventi che passano: revisore", len(f), "prova", len(F), "stesse società", set(f.cik) == set(F.cik))
j = f.merge(F[["cik", "entrata", "prezzo", "dollari"]], on="cik", suffixes=("", "_p"))
print("entrata uguale", bool((M.K[j.i] == pd.DatetimeIndex(j.entrata)).all()), "scarto massimo prezzo", float((j.prezzo - j.prezzo_p).abs().max()), "dollari", float((j.dollari / j.dollari_p - 1).abs().max()))
s = pd.read_csv(M.D / "risultati" / "serie.csv", index_col=0, parse_dates=True)
print("SPY uguale", float((s.SPY - M.SPY_R).abs().max()), "contanti", float((s.contanti - M.contanti()).abs().max()))
print("SPY", {k: round(v, 5) for k, v in M.sintesi(M.SPY_R).items()})
for nome, kw in (("V1", {}), ("V2", dict(tenuta=126)), ("V3", dict(peso=.02, tetto=.20))):
    for p in (0.03, 0.20, 0.0, 0.50):
        r, info, ops = M.conto(f, S, prestito=p, **kw)
        q = s[f"{nome}_{int(p * 100)}"]
        a, b = M.sintesi(r), M.sintesi(q)
        print(f"{nome} {p:.0%} revisore {a['annuo']*100:.2f} {a['discesa']*100:.2f} {a['sharpe']:.3f} | prova {b['annuo']*100:.2f} {b['discesa']*100:.2f} {b['sharpe']:.3f} | aperte {info['aperte']} tetto {info['tetto']}"
              f" rientri {info['rientri']} forzate {info['forzate']} finale {info['finale']:.0f} | scarto massimo di un giorno {float((r - q).abs().max()):.2e} corr {r.corr(q):.6f}")
        if nome == "V1" and p == 0.03:
            O = pd.read_csv(M.D / "risultati" / "operazioni_V1.csv")
            print("   operazioni uguali:", set(zip(O.cik, O.i, O.x)) == set(zip(ops.cik, ops.i, ops.x)), "| guadagno dei corti", round(ops.pnl.sum()), "prova", round(O.pnl.sum()), "| in utile", round((ops.pnl > 0).mean(), 3),
                  "| max corti", round(info["max_corti"], 3), "max lunghi", round(info["max_lunghi"], 3), "| prestito", round(info["prestito"]), "debito", round(info["debito"]))
