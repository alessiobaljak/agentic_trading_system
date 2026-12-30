"""Raggruppa i moduli 425 in episodi (coppia di societa', o societa' sola; nuovo episodio dopo 270 giorni di silenzio)."""
from pathlib import Path
import pandas as pd
D = Path(__file__).resolve().parents[1] / "dati" / "p247"
d = pd.read_parquet(D / "indice.parquet")
a = d[d.form == "425"].groupby("acc").agg(c=("cik", lambda x: tuple(sorted(set(x)))), data=("data", "min"), file=("file", "first")).reset_index()
a["data"] = pd.to_datetime(a.data)
E = []
for c, x in a.groupby("c"):
    x = x.sort_values(["data", "acc"]); k = (x.data.diff().dt.days > 270).cumsum()
    for _, y in x.groupby(k): E.append(dict(ciks=c, n=len(c), da=y.data.iloc[0], a=y.data.iloc[-1], quanti=len(y), file=list(y.file[:12]), date=list(y.data[:12].astype(str))))
E = pd.DataFrame(E)
# societa' sola: si tiene se nessun episodio a coppia la contiene negli stessi giorni e se c'e' un S-4/F-4/DEFM14A/PREM14A sua o almeno 2 moduli
P = E[E.n == 2]; occ = {}
for r in P.itertuples():
    for c in r.ciks: occ.setdefault(c, []).append((r.da - pd.Timedelta(30, "D"), r.a + pd.Timedelta(30, "D")))
F = d[d.form != "425"].copy(); F["data"] = pd.to_datetime(F.data); F = F.groupby("cik").data.apply(list).to_dict()
def serve(r):
    if r.n == 2: return True
    if r.n != 1: return False
    c = r.ciks[0]
    if any(u <= r.da <= v for u, v in occ.get(c, [])): return False
    return any(-30 <= (t - r.da).days <= 400 for t in F.get(c, []))
E = E[E.apply(serve, axis=1)].reset_index(drop=True)
E.to_parquet(D / "episodi.parquet"); print(len(E), E.n.value_counts().to_dict(), E.groupby(E.da.dt.year).size().to_dict())
