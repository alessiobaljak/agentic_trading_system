"""Rifà le due tabelle piccole salvate nel repository: differenze.csv (da dati/differenze/) e tassi.csv (banche centrali).
  python3 -m forex.ricerca.prepara_tabelle differenze | tassi"""
import io, sys, urllib.request, zipfile
from pathlib import Path
import pandas as pd
QUI = Path(__file__).parent
AREE = dict(US="USD", GB="GBP", JP="JPY", CH="CHF", AU="AUD", NZ="NZD", CA="CAD", SE="SEK", NO="NOK", DK="DKK", PL="PLN", HU="HUF", CZ="CZK", MX="MXN", ZA="ZAR", TR="TRY", HK="HKD")


def _dove(prova):
    """Nel repository per il 2016-2024; il 2025-2026 di una prova aperta resta in dati/chiuso/ (mai nel repository)."""
    if prova is None: return QUI
    from forex.ricerca.vault import PeriodoChiuso, aperta
    if not aperta(prova): raise PeriodoChiuso(f"la prova {prova} non è aperta (forex/VAULT.md)")
    return QUI / "dati" / "chiuso"


def differenze(prova=None):
    righe = []; fuori = _dove(prova)
    for f in sorted((QUI / "dati" / ("differenze" if prova is None else "chiuso/differenze")).glob("*.csv")):
        d = pd.read_csv(f); c, am = f.stem.split("_"); d.insert(0, "mese", int(am[4:])); d.insert(0, "anno", int(am[:4])); d.insert(0, "coppia", c); righe.append(d)
    t = pd.concat(righe); t = t[t["minuti"] >= 30]
    t[["coppia", "anno", "mese", "giorno", "ora", "media"]].to_csv(fuori / "differenze.csv", index=False, float_format="%.4g")
    print(t["coppia"].nunique(), "coppie", t.groupby(["coppia", "anno", "mese"]).ngroups, "mesi", len(t), "righe")


def tassi(prova=None):
    """Tassi ufficiali al giorno dalla Banca dei regolamenti internazionali; euro = tasso sui depositi della Banca centrale europea (dal suo sito).
    L'ultima riga è sempre l'ultimo giorno coperto: oltre, `spese.notte` si ferma con un errore."""
    fuori = _dove(prova); da, a = ("2015-06-01", "2024-12-31") if prova is None else ("2024-06-01", "2026-12-31")
    leggi = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ricerca-forex"}), timeout=120).read()
    z = zipfile.ZipFile(io.BytesIO(leggi("https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip"))); u = []
    for c in pd.read_csv(z.open(z.namelist()[0]), usecols=["FREQ:Frequency", "REF_AREA:Reference area", "TIME_PERIOD:Time period or range", "OBS_VALUE:Observation Value"], chunksize=500000, dtype=str):
        c.columns = ["f", "a", "d", "v"]; u.append(c[c.f.str.startswith("D") & (c.d >= da) & (c.d <= a)])
    d = pd.concat(u); d["a"] = d["a"].str[:2].map(AREE); d["v"] = pd.to_numeric(d["v"], errors="coerce")
    p = d.dropna().pivot_table(index="d", columns="a", values="v"); p.index = pd.to_datetime(p.index)
    e = pd.read_csv(io.BytesIO(leggi(f"https://data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.4F.KR.DFR.LEV?format=csvdata&startPeriod={da}&endPeriod={a}")))
    p["EUR"] = pd.Series(e["OBS_VALUE"].to_numpy(float), index=pd.to_datetime(e["TIME_PERIOD"]))
    fine = min(pd.Timestamp(a), p["USD"].last_valid_index()) if prova is not None else pd.Timestamp(a)
    p = p.reindex(pd.date_range(da, fine)).ffill()
    if prova is None:                                     # la fonte non ha lo yen prima di settembre 2016: quasi zero, poi -0,10% dal 16 febbraio 2016 (Banca del Giappone)
        p.loc[p["JPY"].isna() & (p.index < "2016-02-16"), "JPY"] = 0.05; p["JPY"] = p["JPY"].fillna(-0.10)
    p["SGD"] = (p["USD"] - 0.75).clip(lower=0.1)          # Singapore non ha un tasso ufficiale: stima
    p = p[p.index >= ("2015-12-28" if prova is None else "2024-12-31")]; cambia = (p != p.shift()).any(axis=1); cambia.iloc[-1] = True; p = p[cambia]
    assert not p.isna().any().any() and len(p.columns) == 19
    p.rename_axis("giorno").round(4).to_csv(fuori / "tassi.csv"); print(p.iloc[[0, -1]].T, len(p))


if __name__ == "__main__": {"differenze": differenze, "tassi": tassi}[sys.argv[1]]()
