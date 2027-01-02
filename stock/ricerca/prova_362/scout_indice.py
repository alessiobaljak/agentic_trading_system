"""Prova 362, conteggio: indici SEC 2018T4-2020T1 e coppie di prospetti 424B della stessa società (nessun rendimento)."""
import sys, pandas as pd
from pathlib import Path

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p362/tmp")
DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
sys.path.insert(0, str(QUI))
from sec import prendi

R = []
for a, q in [(2018, 4), (2019, 1), (2019, 2), (2019, 3), (2019, 4), (2020, 1)]:
    f = QUI / f"master_{a}_{q}.idx"
    if not f.exists():
        f.write_bytes(prendi(f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/master.idx").content)
    for riga in f.read_text(encoding="latin-1").splitlines():
        p = riga.split("|")
        if len(p) == 5 and p[2] in ("424B5", "424B2", "424B4"):
            R.append((int(p[0]), p[2], p[3], p[4]))
F = pd.DataFrame(R, columns=["cik", "modulo", "data", "file"])
F["data"] = pd.to_datetime(F.data)
L = pd.read_parquet(DATI / "legame_tutte.parquet")
L = L[(L.da <= "2019-12-31") & (L.a >= "2019-01-01")]
F = F[F.cik.isin(set(L.cik.astype(int)))].sort_values(["cik", "data", "file"]).reset_index(drop=True)
g = F.groupby("cik").size()
print("prospetti di società con una serie nel 2019:", len(F), F.modulo.value_counts().to_dict())

# coppie candidate: un prospetto, e prima di lui (da 1 a 20 giorni di calendario) un altro della stessa società
C = []
for cik, x in F.groupby("cik"):
    if len(x) > 150:      # emittenti di obbligazioni strutturate (banche): fuori
        continue
    v = list(x.itertuples(index=False))
    for j, f in enumerate(v):
        prima = [p for p in v[:j] if 1 <= (f.data - p.data).days <= 20]
        if prima and pd.Timestamp("2019-01-01") <= f.data <= pd.Timestamp("2019-12-31"):
            p = prima[-1]
            C.append((cik, p.modulo, p.data, p.file, f.modulo, f.data, f.file))
C = pd.DataFrame(C, columns=["cik", "m0", "d0", "f0", "m1", "d1", "f1"])
C.to_parquet(QUI / "coppie.parquet", index=False)
print("coppie candidate nel 2019:", len(C), "società", C.cik.nunique())
print("per moduli:", C.groupby(["m0", "m1"]).size().to_dict())
print("società escluse con oltre 150 prospetti:", int((g > 150).sum()))
