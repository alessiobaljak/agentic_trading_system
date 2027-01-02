"""Prova 081, quarantatreesimo giro: modello di solo prezzo che dimentica (metà del peso in un anno): riallenamento, orizzonte, freno, e somma con le famiglie."""
import pandas as pd
from forex.ricerca.prova_081 import ricette as rc
from forex.ricerca.prova_081.esplora_41 import mod, val, P
R = []; fam = rc.fra_valute(sum(rc.fra_valute(f) for f in (rc.fondi(), rc.ritorno(P), rc.fiducia())))
for d in (2014, 2015):
    for m in (1, 2, 3, 6, 12): R.append(val(f"dal {d}, ogni {m} mesi", mod(10, dal=d, meta=1, mesi=m)))
for a in (3, 5, 21): R.append(val(f"orizzonte {a}", mod(a, meta=1)))
for f in (.1, .3, 3.0, 10.0): R.append(val(f"freno {f}", mod(10, meta=1, freno=f)))
for h in (.5, .75): R.append(val(f"metà in {h} anni", mod(10, meta=h)))
m3 = sum(mod(a, meta=1, mesi=m) for a in (5, 10, 21) for m in (1, 3, 6)); R.append(val("media di nove (5, 10, 21 giorni; 1, 3, 6 mesi)", m3)); m3 = rc.fra_valute(m3); R.append(val("famiglie + media di nove", fam + m3)); R.append(val("famiglie + 2 media di nove", fam + 2 * m3))
m4 = rc.fra_valute(sum(mod(a, meta=1, mesi=m, vecchio=1.0) for a in (5, 10, 21) for m in (1, 3, 6))); R.append(val("media di nove col passato lungo", m4)); R.append(val("famiglie + media di nove col passato lungo", fam + m4))
print(pd.DataFrame(R).set_index("nome").round(2).to_string())
