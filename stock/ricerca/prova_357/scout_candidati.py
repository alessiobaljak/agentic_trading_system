"""Prova 357: 8-A12B di società che depositavano già bilanci da almeno un anno, con il simbolo dai moduli 3/4/5. Solo conteggi."""
import gzip, io, zipfile, re
from pathlib import Path
import pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p357/tmp")

righe = []
for f in sorted(QUI.glob("master_*.gz")):
    for l in gzip.open(f, "rt", encoding="latin-1"):
        z = l.rstrip("\n").split("|")
        if len(z) == 5 and z[2] in ("8-A12B", "10-K", "10-Q", "10-12B", "10-12G", "424B4", "S-1"):
            righe.append((int(z[0]), z[1], z[2], z[3], z[4]))
d = pd.DataFrame(righe, columns=["cik", "nome", "modulo", "giorno", "file"])
d["giorno"] = pd.to_datetime(d.giorno)
bil = d[d.modulo.isin(["10-K", "10-Q"])].groupby("cik").giorno.min()
a = d[(d.modulo == "8-A12B") & (d.giorno >= "2016-01-01") & (d.giorno <= "2024-12-31")].sort_values("giorno")
print("8-A12B 2016-2024", len(a), "| società", a.cik.nunique())
a = a[(a.giorno - a.cik.map(bil)).dt.days >= 365]
# un evento per società: più moduli entro 90 giorni sono lo stesso
a = a[~(a.groupby("cik").giorno.diff().dt.days < 90)]
print("con bilanci da almeno 365 giorni", len(a))

sim = []
for f in sorted(QUI.glob("f345_*.zip")):
    with zipfile.ZipFile(f) as z:
        t = pd.read_csv(io.BytesIO(z.read("SUBMISSION.tsv")), sep="\t", dtype=str, usecols=["FILING_DATE", "ISSUERCIK", "ISSUERTRADINGSYMBOL"])
    sim.append(t)
s = pd.concat(sim).dropna()
s["cik"] = s.ISSUERCIK.astype(int)
s["g"] = pd.to_datetime(s.FILING_DATE, format="%d-%b-%Y")
G = {c: x for c, x in s.groupby("cik")}


def pulito(x):
    x = str(x).upper().split(":")[-1]
    x = re.sub(r"\b(NYSE|NASDAQ|AMEX|OTC|OTCQB|OTCQX|NONE|N/A|NA)\b", " ", x)
    x = re.split(r"[,;/ ]+", re.sub(r"[()\[\]\"']", " ", x).strip())[0]
    return re.sub(r"[^A-Z0-9.]", "", x)


def simbolo(c, g):
    x = G.get(c)
    if x is None:
        return ""
    y = x[(x.g >= g - pd.Timedelta(30, "D")) & (x.g <= g + pd.Timedelta(270, "D"))]
    if not len(y):
        y = x[(x.g >= g - pd.Timedelta(540, "D")) & (x.g < g)]
    v = [pulito(q) for q in y.ISSUERTRADINGSYMBOL]
    v = [q for q in v if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", q)]
    if not v:
        return ""
    return pd.Series(v).mode().iloc[0]


a["sim"] = [simbolo(c, g) for c, g in zip(a.cik, a.giorno)]
# simbolo OTC di cinque lettere che finisce per D, F, Q: nell'elenco restano, decide il prezzo
a.to_parquet(QUI / "candidati.parquet", index=False)
print("con simbolo", int((a.sim != "").sum()), "di", len(a))
print(a.groupby(a.giorno.dt.year).size().to_dict())
