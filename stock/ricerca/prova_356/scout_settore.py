"""Legge il settore dall'intestazione di ogni deposito dei 67 programmi nuovi (e la copertina, per scartare i titoli privilegiati), poi riconta con tutti i filtri delle regole."""
import time, re, html, urllib.request
from pathlib import Path
import numpy as np, pandas as pd

T = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p356/tmp")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
n = pd.read_csv(T / "nuovi2019.csv")
sic, priv = [], []
for x in n.itertuples():
    for prova in range(3):
        try:
            g = urllib.request.urlopen(urllib.request.Request("https://www.sec.gov/Archives/" + x.file, headers=UA), timeout=60).read(200_000).decode("latin-1")
            break
        except Exception as e:
            print("errore", x.simbolo, str(e)[:50])
            time.sleep(15)
            g = ""
    k = re.search(r"STANDARD INDUSTRIAL CLASSIFICATION:[^\[\n]*\[(\d{4})\]", g)
    sic.append(int(k.group(1)) if k else np.nan)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", g))).lower()
    priv.append("liquidation preference" in t[:6000])
    time.sleep(2.5)
n["sic"], n["priv"] = sic, priv
print("senza settore:", int(n.sic.isna().sum()), "privilegiati:", n[n.priv].simbolo.tolist())
fuori = n.sic.between(6000, 6999) | n.sic.between(4900, 4999)
print("finanza, immobiliare, servizi pubblici:", int(fuori.sum()))
v = n[~fuori & ~n.priv].copy()
v["data"] = pd.to_datetime(v.data)
print("casi 2019 con tutti i filtri:", len(v), "per trimestre:", v.data.dt.quarter.value_counts().sort_index().to_dict())
print("di cui farmaci (2833-2836, 8731):", int((v.sic.between(2833, 2836) | (v.sic == 8731)).sum()), "prezzo mediano", round(float(v.c_r.median()), 2), "scambi mediani milioni", round(float(v.dv.median()) / 1e6, 1))
g = pd.bdate_range("2019-07-01", "2019-12-31")
for t in (63, 126):
    ap = np.array([((v.data <= d) & (v.data > d - pd.Timedelta(int(t * 365 / 252), "D"))).sum() for d in g])
    print("aperte insieme, tenuta", t, "mediana", int(np.median(ap)), "massimo", int(ap.max()))
v.to_csv(T / "casi2019.csv", index=False)
