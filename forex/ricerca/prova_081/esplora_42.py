"""Prova 081, quarantaduesimo giro: memoria che sfuma nel modello di solo prezzo, con inizio dell'allenamento e freno diversi; e accanto alle famiglie."""
import pandas as pd
from forex.ricerca.prova_081 import ricette as rc
from forex.ricerca.prova_081.esplora_41 import mod, val, P
R = []; fam = rc.fra_valute(sum(rc.fra_valute(f) for f in (rc.fondi(), rc.ritorno(P), rc.fiducia())))
for d in (2014, 2015):
    for h in (1, 1.5, 2, 3): R.append(val(f"10 dal {d}, metà in {h}", mod(10, dal=d, meta=h)))
for h in (1, 2): R.append(val(f"10 passato lungo, metà in {h}", mod(10, vecchio=1.0, meta=h)))
for a in (5, 21): R.append(val(f"{a} dal 2015, metà in 2", mod(a, meta=2))); R.append(val(f"{a} dal 2014, metà in 2", mod(a, dal=2014, meta=2)))
for f in (.3, 3.0): R.append(val(f"10 dal 2015, metà in 2, freno {f}", mod(10, meta=2, freno=f)))
for m in (3, 12): R.append(val(f"10 dal 2015, metà in 2, ogni {m} mesi", mod(10, meta=2, mesi=m)))
R.append(val("famiglie", fam)); R.append(val("famiglie + 10 metà in 2", fam + mod(10, meta=2))); R.append(val("famiglie + 10 passato lungo metà in 2", fam + mod(10, vecchio=1.0, meta=2)))
print(pd.DataFrame(R).set_index("nome").round(2).to_string())
