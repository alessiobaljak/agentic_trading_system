"""Revisione della prova 210: ricerca indipendente (testo dei depositi SEC) di scambi di azioni madre -> controllata con precedenza sotto 100 azioni, 2006-2024."""
import json, re, time, urllib.parse
from pathlib import Path
import requests
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}; F = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p210_revisione/completezza.json")
Q = ['"split-off" "exchange ratio"', '"split-off" "proration"', '"exchange ratio" "upper limit" "proration"', '"calculated per-share value"', '"odd-lot" "exchange offer" "shares of common stock" "exchange ratio"', '"odd lot" "exchange ratio" "proration"',
     '"fewer than 100 shares" "exchange ratio"', '"less than 100 shares" "exchange ratio"', '"Reverse Morris Trust" "exchange offer"', '"terminated the exchange offer" "split-off"', '"withdraw the exchange offer" "split-off"', '"in exchange for shares of" "all of the shares of common stock of" "owned by" "exchange offer" "proration"']
def get(q, forme, a, b, da):
    u = f"https://efts.sec.gov/LATEST/search-index?q={urllib.parse.quote(q)}&forms={urllib.parse.quote(forme)}&dateRange=custom&startdt={a}&enddt={b}&from={da}"
    for _ in range(4):
        time.sleep(.6); r = requests.get(u, headers=UA, timeout=60)
        if r.status_code == 200: return r.json()["hits"]
        time.sleep(4)
    return {"hits": [], "total": {"value": -1}}
def cerca(Q, forme, F, anni=(("2006-01-01", "2010-12-31"), ("2011-01-01", "2015-12-31"), ("2016-01-01", "2024-12-31")), massimo=400):
    R = {}
    for q in Q:
        for a, b in (("2006-01-01", "2010-12-31"), ("2011-01-01", "2015-12-31"), ("2016-01-01", "2024-12-31")):
            da = 0; tot = None
            while True:
                h = get(q, forme, a, b, da); tot = h["total"]["value"] if tot is None else tot
                for x in h["hits"]:
                    s = x["_source"]; k = "; ".join(s.get("display_names", []))[:150]; e = R.setdefault(k, {"prima": s["file_date"], "ultima": s["file_date"], "q": []}); e["prima"] = min(e["prima"], s["file_date"]); e["ultima"] = max(e["ultima"], s["file_date"])
                    if q not in e["q"]: e["q"].append(q)
                da += len(h["hits"])
                if not h["hits"] or da >= min(tot, massimo): break
            print(q[:50], a[:4], tot, end=" | ", flush=True)
    F.write_text(json.dumps(R, indent=1, ensure_ascii=False)); print("\nsocieta'", len(R))
    return R

if __name__ == "__main__":
    cerca(Q, "SC TO-I,SC TO-I/A", F)
