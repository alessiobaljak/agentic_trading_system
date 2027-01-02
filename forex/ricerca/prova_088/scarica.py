"""Scarica i dati del punto 4. Tutto cio' che arriva oltre il 31/12/2024 si taglia nella riga in cui si legge; gli originali non si salvano."""
import io, subprocess, time, urllib.request, zipfile
import pandas as pd
C = "/home/user/agentic_trading_system/forex/ricerca/dati/p088/cache/"
def rete(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (ricerca)"}), timeout=120).read()

def bce():
    z = zipfile.ZipFile(io.BytesIO(rete("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip")))
    d = pd.read_csv(z.open(z.namelist()[0]), index_col=0, parse_dates=True, na_values="N/A").sort_index().loc[:"2024-12-31"]
    d.dropna(axis=1, how="all").to_parquet(C + "bce.parquet"); print("bce", len(d), d.index[0].date(), d.index[-1].date())

def fred():
    out = {}
    for s in "DEXJPUS DEXSZUS DEXUSUK DEXCAUS DEXUSAL DEXUSNZ DEXSDUS DEXNOUS DEXSIUS DEXSFUS DEXMXUS".split():
        u = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=1971-01-01&coed=1998-12-31"
        t = subprocess.run(["curl", "-sS", "--max-time", "90", u], capture_output=True, check=True).stdout
        d = pd.read_csv(io.BytesIO(t), index_col=0, parse_dates=True, na_values=".").loc[:"1998-12-31"]
        out[s] = d.iloc[:, 0].astype(float); print(s, out[s].first_valid_index().date(), out[s].last_valid_index().date(), int(out[s].count())); time.sleep(1.5)
    pd.DataFrame(out).to_parquet(C + "fred.parquet")

def prezzi():
    z = zipfile.ZipFile(io.BytesIO(rete("https://data.bis.org/static/bulk/WS_LONG_CPI_csv_flat.zip")))
    d = pd.read_csv(z.open(z.namelist()[0]), dtype=str).pipe(lambda d: d.rename(columns={k: k.split(":")[0] for k in d.columns})).query("TIME_PERIOD <= '2024-12'")
    d = d[d.FREQ.str.startswith("M") & d.UNIT_MEASURE.str.startswith("628") & d.REF_AREA.str[:2].isin("US XM GB JP CH AU NZ CA SE NO SG PL MX ZA CZ HU TR DK HK".split())]
    p = d.assign(a=d.REF_AREA.str[:2], v=pd.to_numeric(d.OBS_VALUE, errors="coerce")).pivot(index="TIME_PERIOD", columns="a", values="v")
    p.to_parquet(C + "prezzi.parquet"); print("prezzi", list(p.columns), p.index.min(), p.index.max())
    print({a: p[a].first_valid_index() for a in p}); print("ultimo", {a: p[a].last_valid_index() for a in p})

def tassi_2014():
    m = dict(US="USD", XM="EUR", GB="GBP", JP="JPY", CH="CHF", AU="AUD", NZ="NZD", CA="CAD", SE="SEK", NO="NOK", PL="PLN", MX="MXN", ZA="ZAR")
    out = {}
    for a, v in m.items():
        t = pd.read_csv(io.BytesIO(rete(f"https://stats.bis.org/api/v1/data/WS_CBPOL/D.{a}?startPeriod=2014-09-01&endPeriod=2014-12-31&format=csv"))).dropna(subset=["OBS_VALUE"])
        out[v] = float(t.sort_values("TIME_PERIOD").OBS_VALUE.iloc[-1]); time.sleep(1)
    pd.Series(out).to_frame("tasso").to_parquet(C + "tassi_fine_2014.parquet"); print("tassi fine 2014", out)

if __name__ == "__main__":
    import sys
    for f in sys.argv[1:]: globals()[f]()
