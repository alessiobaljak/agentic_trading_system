"""Prova 61, controllo 2 sul calendario: ampiezza dei 15 minuti dalle 8:30 di New York nel giorno dell'uscita contro i 5 giorni prima e 5 dopo.
Si guarda solo l'ampiezza, mai il verso."""
import sys
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system")
sys.path.insert(0, "/home/user/agentic_trading_system/forex/ricerca/prova_061")
from forex.ricerca import dati
from controllo_primi import campione

righe = []
for valuta, coppia in (("USD", "EURUSD"), ("CAD", "USDCAD")):
    m = dati.minuti(coppia)
    ny = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    minuto = ny.hour * 60 + ny.minute
    x = m[(minuto >= 510) & (minuto < 525)]
    g = ny[(minuto >= 510) & (minuto < 525)].normalize()
    amp = (x.h.groupby(g).max() - x.l.groupby(g).min()) / x.o.groupby(g).first()
    amp = amp[amp.index.dayofweek < 5]
    c = campione()
    for giorno in c[c.Currency == valuta].giorno:
        if giorno not in amp.index:
            righe.append((valuta, giorno.date(), float("nan"), 0)); continue
        i = amp.index.get_loc(giorno)
        vicini = pd.concat([amp.iloc[max(i - 5, 0):i], amp.iloc[i + 1:i + 6]])
        righe.append((valuta, giorno.date(), float(amp.iloc[i] / vicini.median()), int((vicini > amp.iloc[i]).sum()) + 1))
out = pd.DataFrame(righe, columns=["valuta", "giorno", "volte_la_mediana", "posto_fra_11"])
out.to_csv("/home/user/agentic_trading_system/forex/ricerca/prova_061/controllo_giorni.csv", index=False, float_format="%.2f")
print(out.to_string(index=False, float_format="%.2f"))
