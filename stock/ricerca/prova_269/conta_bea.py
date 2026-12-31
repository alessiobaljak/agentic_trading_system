"""Trova il file BEA delle tavole di impiego (solo raggiungibilità) e conta i fondi di settore con dati."""
import re
import urllib.request

import yfinance as yf

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}


def leggi(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=50).read()


try:
    p = leggi("https://www.bea.gov/industry/input-output-accounts-data").decode("utf-8", "ignore")
    print(sorted(set(re.findall(r'href="([^"]+\.(?:zip|xlsx))"', p)))[:8])
except Exception as e:
    print("BEA pagina", type(e).__name__, e)
F = "XLK SMH XLE XOP OIH XME XLB ITB XHB XRT IYT XLI ITA KBE KRE KIE IAI XLV IBB IHI XLP PBJ XLY XLU IYZ IYR IGV PHO".split()
d = yf.download(F, start="2014-01-01", end="2025-01-01", progress=False, auto_adjust=True)["Close"]
primi = d.apply(lambda s: str(s.first_valid_index())[:10])
print("fondi", len(F), "con dati dal 2014-01:", int((primi <= "2014-01-10").sum()),
      "altri:", primi[~(primi <= "2014-01-10")].to_dict())
