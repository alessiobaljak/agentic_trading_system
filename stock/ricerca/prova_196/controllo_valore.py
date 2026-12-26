"""Controllo 2: valore di borsa di 30 società a fine 2019 contro la copertina dell'ultimo bilancio (dei:EntityCommonStockSharesOutstanding, companyconcept della SEC) per la chiusura grezza.
Scelta delle 30, fissata prima di guardare la fonte: le prime 30 per scambi mediani al 31/12/2019 fra quelle legate a una società."""
import json, time
from pathlib import Path
import pandas as pd, requests

Q = Path("/home/user/agentic_trading_system/stock/ricerca/prova_196"); D = Q.parent / "dati" / "p196"
u = pd.read_parquet(D / "tavola.parquet", columns=["g", "g1", "sim", "cik", "prezzo", "valore", "assurdo", "scambi", "utili_valore", "patrimonio_valore"])
u = u[u.g == u.g[u.g >= "2020-01-01"].min()]
assert (u.g1 == pd.Timestamp("2019-12-31")).all()
x = u[u.cik >= 0].sort_values("scambi", ascending=False)
R = []
for r in x.itertuples():
    if sum(bool(z["usato"]) for z in R) == 30: break      # 30 con un valore usato; quelle vuote restano nell'elenco
    j = requests.get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{r.cik:010d}/dei/EntityCommonStockSharesOutstanding.json", headers={"User-Agent": "ricerca-azioni contatto@example.com"}, timeout=60)
    time.sleep(0.7)
    v = [a for a in j.json()["units"]["shares"] if a["filed"] <= "2019-12-31"] if j.ok else []
    if v:
        a = max(v, key=lambda a: (a["filed"], a["end"]))
        stesso = [b["val"] for b in v if b["accn"] == a["accn"] and b["end"] == a["end"]]
        pub = a["val"] * r.prezzo
        ultimo_anno = a["filed"] >= "2019-01-01"
    else:
        a, pub, ultimo_anno = {"val": None, "filed": None, "end": None}, None, False
    if not ultimo_anno:
        R.append(dict(sim=r.sim, cik=r.cik, mio=r.valore, pubblicato=None, scarto=None, assurdo=r.assurdo, nota="copertina assente o vecchia: non contata", conta=False)); 
        R.pop(); continue
    R.append(dict(sim=r.sim, cik=r.cik, mio=r.valore, pubblicato=pub, scarto=r.valore / pub - 1, assurdo=r.assurdo, azioni_copertina=a["val"], deposito=a["filed"], usato=not r.assurdo and r.valore == r.valore, conta=True))
R = pd.DataFrame(R); R.to_csv(Q / "controllo_valore.csv", index=False)
usati = R[R.usato]
print("scelte", len(R), "con valore usato", len(usati),"entro 10%", int((usati.scarto.abs() <= 0.10).sum()), "| vuoti o scartati come assurdi", int((~R.usato).sum()))
print(R[["sim", "mio", "pubblicato", "scarto", "assurdo"]].to_string(index=False))
