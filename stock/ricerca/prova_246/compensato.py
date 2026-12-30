"""Solo informazione, chiesta da stock/README.md (riga «Debito con una gamba corta»): V1 e V3 con il debito compensato dal ricavato dei corti. Fuori dall'esame e dal criterio.
Uso: python3 -m stock.ricerca.prova_246.compensato"""
import inspect, json, hashlib
from datetime import datetime, timezone
import numpy as np, pandas as pd
from stock.ricerca.prova_246 import prova as P

vecchio = "max(0.0, lunghi - E_prec)"
testo = inspect.getsource(P.conto); assert vecchio in testo
exec(testo.replace(vecchio, "max(0.0, lunghi - corti - E_prec)").replace("def conto(", "def conto_compensato("), P.__dict__)
cal, C, CR, EA, ER, med, _ = P.carica()
M = (cal, np.nan_to_num(C.ffill().to_numpy()), CR.ffill().to_numpy(), EA.to_numpy(), ER.to_numpy())
ris = json.loads((P.QUI / "risultati.json").read_text()); righe = []
for v, sett in (("V1", False), ("V3", True)):
    d = P.date_segnale(cal, sett); S, _k = P.segnali(cal, C, CR, med, d)
    x, st = P.conto_compensato(M, d, [P.quinti(s) for s in S], v); q = P.riassunto(x)
    ris.setdefault("informazione_debito_compensato", {})[v] = q; print(v, {k: round(a, 3) for k, a in q.items()})
    p = json.dumps({"versione": v, "debito": "compensato dal ricavato (solo informazione)", "capitale": P.CAPITALE, "seme": P.SEME}, sort_keys=True)
    righe.append({"ora_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), "prova": 246, "variante": v + "_info", "parametri": p, "impronta": hashlib.sha1(p.encode()).hexdigest()[:12], "scala": "settimana" if sett else "mese",
                  "seme": P.SEME, "giorni": len(x), "totale": round(q["totale"], 4), "discesa": round(q["discesa"], 4), "sharpe": round(q["sharpe"], 3), "t": None, "probabilita": None, "esito": "solo informazione, fuori dal criterio"})
(P.QUI / "risultati.json").write_text(json.dumps(ris, indent=1, default=str))
pd.DataFrame(righe).to_csv(P.QUI / "varianti.csv", mode="a", header=False, index=False)
