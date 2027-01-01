"""Prova 324: per ogni evento, i minimi delle sedute prima dell'entrata (regola 201) e le aste di entrata e uscita. Alpaca, sola lettura, al massimo 20 richieste al minuto, fino al 31/12/2024.
  python3 -m stock.ricerca.prova_324.prezzi   ->  dati/p324/minimi.csv e aste.csv   (riprende da dove era)"""
import csv, time
import pandas as pd, requests
from stock.ricerca.prova_324.comune import CAL, P, QUI

ULTIMA = [0.0]


def chiedi(url, par):
    for k in range(20):
        time.sleep(max(0, 3.1 - (time.time() - ULTIMA[0]))); ULTIMA[0] = time.time()
        try: r = requests.get(url, params=par, timeout=90)
        except requests.RequestException: time.sleep(10); continue
        if r.status_code == 200: return r.json()
        if r.status_code == 429 or r.status_code >= 500: time.sleep(5 + k); continue
        print("stato", r.status_code, par.get("symbols"), flush=True); return {}
    raise RuntimeError("troppi tentativi")


def scegli(L):
    L = [x for x in (L or []) if x.get("p", 0) > 0]
    return max(L, key=lambda z: z.get("s", 0))["p"] if L else ""


def main():
    E = pd.read_csv(QUI / "eventi.csv", parse_dates=["entrata"])
    F = P / "prezzi_fatti.txt"; gia = set(F.read_text().split()) if F.exists() else set()
    for n, r in enumerate(E.itertuples()):
        if r.fn in gia: continue
        s = r.col.split("~")[0]; i = int(r.i)
        j = chiedi("https://data.alpaca.markets/v2/stocks/bars", dict(symbols=s, timeframe="1Day", start=str(CAL[max(0, i - 5)].date()), end=str(CAL[i - 1].date()), adjustment="raw", feed="sip", limit=100))
        righe = [(r.fn, b["t"][:10], b["l"], b["c"]) for b in (j.get("bars") or {}).get(s, []) if b["v"] > 0]
        A, tok = [], None
        while True:
            par = dict(symbols=s, start=str(CAL[i].date()), end=str(CAL[min(len(CAL) - 1, i + 63)].date()) + "T23:59:00Z", feed="sip", limit=10000)
            if tok: par["page_token"] = tok
            j = chiedi("https://data.alpaca.markets/v2/stocks/auctions", par)
            for a in (j.get("auctions") or {}).get(s, []):
                A.append((r.fn, a["d"], scegli(a.get("o")), scegli([x for x in (a.get("c") or []) if x["t"][:10] == a["d"]])))
            tok = j.get("next_page_token")
            if not tok: break
        with open(P / "minimi.csv", "a", newline="") as f: csv.writer(f).writerows(righe)
        with open(P / "aste.csv", "a", newline="") as f: csv.writer(f).writerows(A)
        with open(F, "a") as f: f.write(r.fn + "\n")
        if n % 100 == 0: print("prezzi", n, len(E), flush=True)
    print("FINITO prezzi", flush=True)


if __name__ == "__main__":
    main()
