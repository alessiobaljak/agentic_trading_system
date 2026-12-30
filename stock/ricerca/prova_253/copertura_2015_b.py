"""Ricontrollo: la bassa copertura di Yahoo è vera o è un limite di richieste? Si richiedono di nuovo, a gruppi piccoli e con pause, i simboli mancanti."""
import logging, time
import pandas as pd, yfinance as yf
logging.getLogger("yfinance").setLevel(logging.CRITICAL)
D = "stock/ricerca/dati/p253/"
y = pd.read_parquet(D + "classifica_2016.parquet"); y = y[y.posizione <= 3000]
A = pd.read_parquet(D + "azioni.parquet"); y = y[y.cik.isin(set(A.cik[A.accettato < "2015-05-29 16:00"]))]
d = pd.read_parquet(D + "yahoo_2015.parquet"); hanno = set(d.sim.str.replace("-", ".", regex=False))
mancano = [s.replace(".", "-") for s in y.sim if s not in hanno]
P = [d]
for i in range(0, len(mancano), 50):
    x = yf.download(mancano[i:i + 50], start="2015-05-29", end="2015-05-30", auto_adjust=False, progress=False, threads=False)
    if len(x):
        v = x["Close"].iloc[0].dropna()
        P.append(pd.DataFrame({"sim": v.index, "chiusura": v.values}))
    time.sleep(1)
d = pd.concat(P).drop_duplicates("sim"); d.to_parquet(D + "yahoo_2015.parquet")
hanno = set(d.sim.str.replace("-", ".", regex=False)); n = int(y.sim.isin(hanno).sum())
print("mancavano", len(mancano), "ora con prezzo", n, "su", len(y), "quota", round(n / len(y), 4))
pd.DataFrame([dict(classificate_2016_nelle_3000=3000, con_deposito_prima_del_29_5_2015=len(y), con_prezzo_yahoo=n, quota=round(n / len(y), 4), soglia=0.90)]).to_csv("stock/ricerca/prova_253/copertura_2015.csv", index=False)
