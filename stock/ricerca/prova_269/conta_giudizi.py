"""Solo conteggi: quanti giudizi degli analisti dà FMP per anno (nessun prezzo, nessun rendimento)."""
import collections
import json
import time
import urllib.request

for s in ["AAPL", "JPM", "TWTR", "ATVI", "SIVB", "XLNX", "FB"]:
    try:
        rich = urllib.request.Request("https://financialmodelingprep.com/stable/grades?symbol=" + s,
                                      headers={"User-Agent": "ricerca-azioni"})
        r = json.load(urllib.request.urlopen(rich, timeout=30))
        d = [x for x in r if x["date"] <= "2024-12-31"]
        y = collections.Counter(x["date"][:4] for x in d)
        print(s, len(d), min((x["date"] for x in d), default=None), "2013", y["2013"], "2016", y["2016"],
              "2019", y["2019"], "2024", y["2024"],
              "case 2024", len({x["gradingCompany"] for x in d if x["date"][:4] == "2024"}))
    except Exception as e:
        print(s, type(e).__name__, str(e)[:100])
    time.sleep(1.5)
