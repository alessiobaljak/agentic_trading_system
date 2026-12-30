"""Cerca i comunicati di FTSE Russell sulla ricostituzione su prnewswire (solo lettura, niente file)."""
import re, sys, time, requests
UA = {"User-Agent": "Mozilla/5.0 (compatible; ricerca-azioni)"}
visti = set()
for k in sys.argv[1:]:
    for p in (1, 2, 3):
        t = requests.get("https://www.prnewswire.com/search/news/", params={"keyword": k, "page": p, "pagesize": 100}, headers=UA, timeout=40).text
        for u in re.findall(r'href="(/news-releases/[^"]*(?:russell|reconstitution)[^"]*)"', t, flags=re.I):
            if u not in visti and re.search(r"reconstitution|rank-day|newly-reconstituted", u): visti.add(u); print(u)
        time.sleep(1)
    if len(visti) > 40: break
