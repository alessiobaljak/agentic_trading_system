"""Sezione F: la prova e il ricalcolo FXCM rieseguiti senza scrivere nelle loro cartelle.  FOREX_PREZZI=prima python3 -m forex.revisioni.repro.p001_rifai CARTELLA"""
import os, sys, types
os.environ["FOREX_PREZZI"] = "prima"; fuori = sys.argv[1]; sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
from forex.ricerca import spese, esame
R = "/home/user/agentic_trading_system/forex/ricerca/"
o = pd.read_csv(R + "prova_001/operazioni_B.csv", parse_dates=["giorno"]); s = pd.read_csv(R + "prova_001/serie_B.csv", index_col=0, parse_dates=True).netto
from forex.ricerca.prova_001 import prova as P
op, salt = P.operazioni("B", P.scadenze()); print("operazioni rifatte", len(op), "salvate", len(o), "| lordo: differenza massima", float((op.lordo - o.lordo).abs().max()), "| saltati", len(salt))
print("netto con le spese di oggi meno netto salvato, pb: media", round(float((op.netto - o.netto).mean() * 1e4), 3), "(la commissione è passata da 1,0 a 0,7 e la tabella del 2020 è cambiata)")
x = (1 + 5 * o.netto).groupby(o.giorno).prod() - 1; c = s.index; x = ((1 + x).groupby(c[c.searchsorted(x.index)]).prod() - 1).reindex(c, fill_value=0.); print("serie salvata contro operazioni salvate: differenza massima", float((x - s).abs().max()), "|", esame.esame(s, [esame.sharpe(pd.read_csv(R + f"prova_001/serie_{v}.csv", index_col=0).netto) for v in "ABC"])["scritta"])
z = np.where(o.lato > 0, 1, -1); atteso = o.lordo - o.differenza - o.scarto - o.netto + o.notte; print("lordo - differenza - scarto = netto: scarto massimo", float(atteso.abs().max()))
m = o.notizia.map({0: 1, 1: 3}); print("scarto a giro, pb:", (o.scarto * 1e4).groupby(o.notizia).agg(["min", "max"]).round(3).to_dict())
t = open(R + "controllo_spese/prova_uno_fxcm.py").read().replace("QUI = Path(__file__).parent", f"QUI = Path('{R}controllo_spese')").replace('t.to_csv(QUI / "prova_uno_fxcm.csv", index=False)', f't.to_csv("{fuori}/prova_uno_fxcm_rifatto.csv", index=False)').replace("print(t.T.to_string())", "")
os.chdir("/home/user/agentic_trading_system"); exec(compile(t, "fxcm", "exec"), {"__name__": "x", "__file__": R + "controllo_spese/prova_uno_fxcm.py"})
a, b = open(f"{fuori}/prova_uno_fxcm_rifatto.csv").read(), open(R + "controllo_spese/prova_uno_fxcm.csv").read(); print("prova_uno_fxcm.csv rifatto identico:", a == b)
