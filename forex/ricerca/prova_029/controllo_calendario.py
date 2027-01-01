"""Tre date a caso (seme 29) più quella con il comunicato di altra data, controllate contro una seconda pagina: l'indice annuale dei comunicati o i verbali."""
import random, re, time, urllib.request
import pandas as pd

d = pd.read_csv("forex/ricerca/prova_029/calendario.csv", keep_default_na=False)
scelte = sorted(random.Random(29).sample(list(d.data), 3)) + ["2007-06-28"]
for x in scelte:
    g = x.replace("-", "")
    prove = [f"https://www.federalreserve.gov/fomc/minutes/{g}.htm", f"https://www.federalreserve.gov/monetarypolicy/fomcminutes{g}.htm"]
    for u in prove:
        try:
            t = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ricerca-forex"}), timeout=60).read().decode("utf-8", "replace")
        except Exception as e:
            print(x, u, "errore", repr(e)[:60]); continue
        s = re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&nbsp;", " ", t))
        m = re.search(r"(meeting of the Federal Open Market Committee.{0,400})", s, re.I)
        print(x, u, "|", (m[1] if m else s[:200])[:330])
        time.sleep(2); break
