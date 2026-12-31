"""3. Le operazioni che fanno il risultato: per anno di entrata, senza le cinque migliori, senza il 2021, concentrazione su giorni e mesi."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285")
import numpy as np, pandas as pd
import motore as M

e, B, A, f, S = M.prepara()
r, info, ops = M.conto(f, S)
ops["entrata"] = M.K[ops.i]; ops["uscita"] = M.K[ops.x]; ops["resa"] = ops.pnl / ops.noz
nomi = f.set_index("cik").nome
ops["nome"] = ops.cik.map(nomi).str.slice(0, 26)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
if len(sys.argv) > 1:
    print(ops.sort_values("pnl", ascending=False)[["sim", "nome", "entrata", "uscita", "noz", "pnl", "resa", "mot"]].round(2).to_string())
    raise SystemExit
print("per anno di entrata"); g = ops.groupby(ops.entrata.dt.year)
print(pd.DataFrame(dict(n=g.size(), pnl=g.pnl.sum().round(0), in_utile=g.pnl.apply(lambda x: (x > 0).mean()).round(2), resa_media=g.resa.mean().round(2), resa_mediana=g.resa.median().round(2))).to_string())
print("in tutto", len(ops), round(ops.pnl.sum()), "| le cinque migliori", ops.nlargest(5, "pnl")[["sim", "pnl"]].round(0).values.tolist(), "quota", round(ops.nlargest(5, "pnl").pnl.sum() / ops.pnl.sum(), 3))
print("le cinque peggiori", ops.nsmallest(5, "pnl")[["sim", "pnl", "resa"]].round(2).values.tolist())


def riga(nome, r):
    a = M.sintesi(r); b = M.sintesi(M.SPY_R)
    print(f"{nome:58s} {a['annuo']*100:6.2f} {a['discesa']*100:7.2f} {a['sharpe']:.2f} | SPY {b['annuo']*100:.2f} {b['discesa']*100:.2f} | più dello SPY {a['annuo']>b['annuo']} discesa non peggiore {a['discesa']>=b['discesa']}")


anno = pd.Series(M.K[f.i].year, index=f.index)
migliori = set(ops.nlargest(5, "pnl").cik); dieci = set(ops.nlargest(10, "pnl").cik)
vere = f[f.cik.isin(ops.cik)]
for p in (.03, .20):
    print("--- prestito", p)
    riga("com'è", M.conto(f, S, prestito=p)[0])
    # due modi: le stesse operazioni meno quelle tolte (nessuno prende il posto), oppure i saltati prendono il posto
    k = dict(prestito=p)
    riga("senza le 5 migliori, posto vuoto", M.conto(vere[~vere.cik.isin(migliori)], S, tetto=9, **k)[0])
    riga("senza le 5 migliori, il posto va ai saltati", M.conto(f[~f.cik.isin(migliori)], S, **k)[0])
    riga("senza le 10 migliori, posto vuoto", M.conto(vere[~vere.cik.isin(dieci)], S, tetto=9, **k)[0])
    for a in range(2017, 2025):
        riga(f"senza le entrate del {a}", M.conto(f[anno != a], S, **k)[0])
    riga("solo entrate del 2021-2022", M.conto(f[anno.isin([2021, 2022])], S, **k)[0])
    riga("solo entrate fuori dal 2021-2022", M.conto(f[~anno.isin([2021, 2022])], S, **k)[0])
r, info, ops = M.conto(f, S)
d = r - M.SPY_R
print("rendimento meno SPY per anno (punti, composto)", {int(a): round(((1 + r[x.index]).prod() - (1 + x).prod()) * 100, 1) for a, x in M.SPY_R.groupby(M.SPY_R.index.year)})
print("somma delle differenze giornaliere", round(d.sum() * 100, 1), "punti | cinque giorni migliori", round(d.nlargest(5).sum() * 100, 1), [str(x.date()) for x in d.nlargest(5).index], "| tre mesi migliori", d.groupby(d.index.to_period("M")).sum().nlargest(3).mul(100).round(1).to_dict())
for a, z in (("2016-2020", d[:"2020"]), ("2021-2022", d["2021":"2022"]), ("2023-2024", d["2023":]), ("senza 2022", d[d.index.year != 2022]), ("senza 2021-2022", d[~d.index.year.isin([2021, 2022])])):
    print("  differenza", a, "annua", round(z.mean() * 252 * 100, 2), "t", round(z.mean() / z.std() * len(z) ** .5, 2))
# da dove viene: corti da soli, copertura, interessi
r0 = M.conto(f, S, copertura=False)[0]
riga("senza copertura (solo SPY e corti)", r0)
sp = M.SPY_R; e200 = (M.SPY.c > M.SPY.c.rolling(200, min_periods=1).mean()).shift(1).reindex(sp.index).fillna(True).astype(bool)
for nome, m in (("SPY sopra la media di 200 sedute il giorno prima", e200), ("SPY sotto", ~e200)):
    print("  clima:", nome, int(m.sum()), "giorni, differenza annua", round(d[m].mean() * 252 * 100, 2), "| SPY", round(sp[m].mean() * 252 * 100, 2), "| V1", round(r[m].mean() * 252 * 100, 2))
