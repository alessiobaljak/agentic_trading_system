"""Solo conteggi: contenuto del file BEA e giorni disponibili dei fondi di settore; nessun rendimento."""
import io
import urllib.request
import zipfile

import yfinance as yf

r = urllib.request.urlopen("https://apps.bea.gov/industry/iTables%20Static%20Files/AllTablesSUP.zip", timeout=80).read()
print("BEA", len(r), [n for n in zipfile.ZipFile(io.BytesIO(r)).namelist() if "Use" in n][:8])
F = "MOO XOP OIH XME XLU ITB SMH XLI CARZ ITA PBJ XLB XLE XRT IYT IGV IYZ XLK KBE IAI KIE IYR IHF PEJ".split()
d = yf.download(F, start="2015-01-01", end="2025-01-01", progress=False)["Close"]
n = d.notna().sum()
print("fondi", len(F), "giorni attesi", len(d), "meno di tutti:", n[n < len(d) - 3].to_dict())
