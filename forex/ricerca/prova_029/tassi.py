"""Tassi ufficiali 1999-2012 (stesse fonti di prepara_tabelle.tassi), in forex/ricerca/dati/p029/.
Euro: tasso principale fino al 31 ottobre 2008, poi sui depositi. Yen senza tasso obiettivo: 0."""
import io, urllib.request, zipfile
import pandas as pd
from forex.ricerca.prepara_tabelle import AREE

F = "forex/ricerca/dati/p029/tassi_2000_2012.csv"
da, a = "1999-10-01", "2012-12-31"
leggi = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ricerca-forex"}), timeout=120).read()
z = zipfile.ZipFile(io.BytesIO(leggi("https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip"))); u = []
for c in pd.read_csv(z.open(z.namelist()[0]), usecols=["FREQ:Frequency", "REF_AREA:Reference area", "TIME_PERIOD:Time period or range", "OBS_VALUE:Observation Value"], chunksize=500000, dtype=str):
    c.columns = ["f", "a", "d", "v"]; u.append(c[c.f.str.startswith("D") & (c.d >= da) & (c.d <= a)])
d = pd.concat(u); d["a"] = d["a"].str[:2].map(AREE); d["v"] = pd.to_numeric(d["v"], errors="coerce")
p = d.dropna().pivot_table(index="d", columns="a", values="v"); p.index = pd.to_datetime(p.index)
p = p.reindex(pd.date_range(da, a))
grezzo = p.copy()


def bce(serie):
    e = pd.read_csv(io.BytesIO(leggi(f"https://data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.4F.KR.{serie}.LEV?format=csvdata&startPeriod={da}&endPeriod={a}")))
    return pd.Series(e["OBS_VALUE"].to_numpy(float), index=pd.to_datetime(e["TIME_PERIOD"])).reindex(p.index)


fisso, minimo, depositi = bce("MRR_FR"), bce("MRR_MBR"), bce("DFR")
principale = minimo.combine_first(fisso).ffill()
p["EUR"] = principale.where(p.index <= "2008-10-31", depositi.ffill())
p.loc[(p.index >= "2001-04-01") & (p.index <= "2006-02-28") & grezzo["JPY"].isna(), "JPY"] = 0.0
p.loc[:p["JPY"].first_valid_index() - pd.Timedelta(days=1), "JPY"] = 0.0     # all'inizio la fonte non ha un obiettivo (politica a tasso zero)
valute = ["USD", "EUR", "GBP", "JPY", "CHF", "CAD", "AUD", "NZD", "SEK", "NOK"]
print("primo giorno dello yen alla fonte:", grezzo["JPY"].first_valid_index().date())
print("giorni senza dato alla fonte (prima di trascinare):", {k: int(grezzo[k].isna().sum()) for k in valute if k != "EUR"})
p = p[valute].ffill()
assert not p.isna().any().any(), p.isna().sum().to_dict()
p.rename_axis("giorno").round(4).to_csv(F)
print(p.loc[["1999-12-31", "2000-07-03", "2001-04-02", "2006-03-01", "2006-07-17", "2008-10-31", "2008-11-03", "2012-12-31"]].to_string())
