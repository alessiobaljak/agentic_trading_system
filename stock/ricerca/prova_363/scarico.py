"""Passo 2: barre giornaliere di Alpaca (sip, all) solo per le serie con buchi di massimo e minimo in p176d. Sola lettura, al massimo 40 richieste al minuto.
Riprendibile: un file per anno e gruppo di 25 simboli in dati/p363/tmp/alp/; quelli gia' fatti si saltano."""
import json, time
from pathlib import Path
import pandas as pd, requests

T = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p363/tmp")
FINE = pd.Timestamp("2024-12-31")
n = 0


def giro(gruppo, Y, righe):
    global n
    pagina = None
    while True:
        par = {"symbols": ",".join(gruppo), "timeframe": "1Day", "start": f"{Y-1}-08-01",
               "end": str(min(pd.Timestamp(f"{Y+1}-01-31"), FINE).date()), "limit": 10000, "adjustment": "all", "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        time.sleep(1.7)
        n += 1
        try:
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        except requests.RequestException:
            time.sleep(20)
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(30)
            continue
        if r.status_code == 400 and not pagina:
            if len(gruppo) > 1:
                m = len(gruppo) // 2
                giro(gruppo[:m], Y, righe)
                giro(gruppo[m:], Y, righe)
            return
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            righe.extend((s, b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bb)
        pagina = j.get("next_page_token")
        if not pagina:
            return


(T / "alp").mkdir(exist_ok=True)
for Y, simboli in json.load(open(T / "manca.json")).items():
    Y = int(Y)
    for i in range(0, len(simboli), 25):
        f = T / "alp" / f"{Y}_{i:05d}.parquet"
        if f.exists():
            continue
        righe = []
        giro(simboli[i:i + 25], Y, righe)
        d = pd.DataFrame(righe, columns=["simbolo", "data", "o", "h", "l", "c", "v"])
        d["data"] = pd.to_datetime(d.data)
        d[d.v > 0].to_parquet(f, index=False)
        print(Y, i, len(d), "richieste", n, flush=True)
print("FINITO richieste", n, flush=True)
