"""Prova 302, controlli dopo il calcolo: 300 operazioni di V1 rifatte dai file di Alpaca per simbolo; guadagno oltre IWM per operazione, a finestra aperta e chiusa; tabella per anno."""
import json
from pathlib import Path
import numpy as np, pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_302")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
o = pd.read_csv(D / "p302" / "operazioni.csv", parse_dates=["data_entrata"]).query("versione == 'V1' and data_uscita != 'aperta'").copy()
o["data_uscita"] = pd.to_datetime(o.data_uscita)
iwm = pd.read_csv(D / "p302" / "IWM.csv", parse_dates=["Date"]).set_index("Date").Adj
o["oltre"] = o.pnl / o.valore - (iwm.reindex(o.data_uscita).to_numpy() / iwm.reindex(o.data_entrata).to_numpy() - 1)
giorni = np.searchsorted(iwm.index.to_numpy(), o.data_uscita.to_numpy()) - np.searchsorted(iwm.index.to_numpy(), o.data_entrata.to_numpy())
print("oltre IWM per operazione: media", round(o.oltre.mean(), 4), "mediana", round(o.oltre.median(), 4), "giorni medi", round(giorni.mean(), 1), "per seduta", round(o.oltre.sum() / giorni.sum() * 1e4, 2), "punti base")
diff = []
for r in o.sample(min(300, len(o)), random_state=302).itertuples():
    f = D / f"alpaca_{r.simbolo}_1Day_2015-01-01_2024-12-31_all.csv.gz"
    if not f.exists():
        continue
    x = pd.read_csv(f, usecols=["ora", "Close"]); x = x.set_index(pd.to_datetime(x.ora.str[:10])).Close
    if r.data_entrata in x.index and r.data_uscita in x.index:
        diff.append(r.pnl / r.valore - (x[r.data_uscita] / x[r.data_entrata] - 1))
diff = np.abs(diff)
print("rifatte", len(diff), "scarto mediano", round(float(np.median(diff)), 5), "oltre 1%:", int((diff > .01).sum()), "oltre 5%:", int((diff > .05).sum()))
e = json.loads((D / "p302" / "esiti.json").read_text())["versioni"]
print("anno  " + " ".join(f"{k:>7s}" for k in ("SPY", "V1", "V2", "V3", "chiusa")) + " | oltre interessi V1 V2 V3")
for a in e["V1"]["per_anno"]:
    print(a, " ".join(f"{100 * e[k]['per_anno'][a]:7.1f}" for k in ("SPY", "V1", "V2", "V3", "chiusa")), "|", " ".join(f"{100 * e[k]['oltre_interessi_per_anno'][a]:6.1f}" for k in ("V1", "V2", "V3")))
