"""Solo conteggi: raggiungibilità di Yahoo (fondi di settore) e delle tavole BEA; nessun rendimento."""
import io
import urllib.request
import zipfile

import yfinance as yf

F = "XLK SMH XLE XOP OIH XME XLB ITB XHB XRT IYT XLI ITA KBE KRE KIE IAI XLV IBB IHI XLP PBJ XLY XLU IYZ IYR IGV PHO".split()
d = yf.download(F, start="2014-01-01", end="2025-01-01", progress=False, auto_adjust=True)["Close"]
primi = d.apply(lambda s: str(s.first_valid_index())[:10])
print("fondi", len(F), "con dati dal 2014-01:", int((primi <= "2014-01-10").sum()), "tardi:", primi[primi > "2014-01-10"].to_dict())
r = urllib.request.urlopen(urllib.request.Request("https://apps.bea.gov/industry/release/zip/SupplyUse.zip",
                                                  headers={"User-Agent": "ricerca-azioni contatto@example.com"}), timeout=60).read()
print("BEA byte", len(r), "file", zipfile.ZipFile(io.BytesIO(r)).namelist()[:8])
