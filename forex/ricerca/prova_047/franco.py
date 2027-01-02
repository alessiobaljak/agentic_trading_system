"""Solo accanto, fuori dallo sviluppo: il 15 gennaio 2015, gruppo giudicato, versione B, con la storia dei mesi prima e le differenze di gennaio 2016."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system")
import pandas as pd
from forex.ricerca.prova_047 import analisi, motore

GIORNO = pd.Timestamp("2015-01-15")

if __name__ == "__main__":
    cal = pd.bdate_range("2014-10-01", GIORNO); cal = cal[~(((cal.month == 12) & (cal.day == 25)) | ((cal.month == 1) & (cal.day == 1)))]
    ops, senza = [], []
    for c in analisi.GRUPPO:
        try:
            cp = motore.Coppia(c, anni=[2014, 2015])
            o = motore.tutto(cp, versioni=("B",), calendario=cal)[0]
            ops.append(o[o.giorno == GIORNO])
        except Exception as e:
            senza.append((c, type(e).__name__, str(e)[:80]))
    o = pd.concat(ops, ignore_index=True).sort_values(["entrata", "coppia"]).reset_index(drop=True)
    o, massimo = analisi.tetto(o); p = o[o.eseguita]
    print("operazioni", len(p), "saltate", int((~o.eseguita).sum()), "leva", round(massimo, 2), "netto del conto %", round(float((p.netto * p.peso).sum()) * 100, 4), "notti", int(p.notti.sum()))
    print("peggiori", (p.set_index("coppia").netto * p.set_index("coppia").peso * 100).sort_values().head(3).round(4).to_dict())
    print("CHF", p[p.coppia.str.contains("CHF")][["coppia", "lato", "motivo", "netto", "peso"]].assign(ora=p.entrata.dt.strftime("%H:%M")).to_string(index=False))
    print("senza", senza)
