"""Solo conteggi: per quanti titoli di dimensione diversa FMP risponde, e da quando."""
import json
import time
import urllib.request

S = ["ODFL", "EOG", "PLD", "TXRH", "WSM", "DECK", "MTZ", "CRUS", "FIVE", "SAIA", "HUBS", "EXAS", "CFG", "NTNX",
     "ALK", "XEC", "CELG", "RHT", "MXIM", "SPLK"]
ok = []
for s in S:
    try:
        rich = urllib.request.Request("https://financialmodelingprep.com/stable/grades?symbol=" + s,
                                      headers={"User-Agent": "ricerca-azioni"})
        d = [x for x in json.load(urllib.request.urlopen(rich, timeout=30)) if x["date"] <= "2024-12-31"]
        ok.append((s, len(d), min((x["date"] for x in d), default="-")[:4]))
    except Exception as e:
        ok.append((s, str(getattr(e, "code", type(e).__name__)), ""))
    time.sleep(0.8)
print(ok)
