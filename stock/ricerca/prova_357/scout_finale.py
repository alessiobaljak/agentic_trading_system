"""Prova 357: conteggio finale e dieci casi da leggere (nessun rendimento)."""
import gzip
from pathlib import Path
import pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p357/tmp")
u = pd.read_parquet(QUI / "universo.parquet")
o = pd.read_csv(QUI / "otc.csv")
o["chiave"] = o.chiave.astype(str)
u["chiave"] = [f"{r.cik}_{r.otto:%Y%m%d}" for r in u.itertuples()]
u = u.merge(o[["chiave", "otc", "stato"]], on="chiave", how="left")
fondi = set()
for f in QUI.glob("master_*.gz"):
    for l in gzip.open(f, "rt", encoding="latin-1"):
        z = l.rstrip("\n").split("|")
        if len(z) == 5 and z[2] in ("N-54A", "N-2"):
            fondi.add(int(z[0]))
print("universo", len(u), "| otc", u.otc.value_counts(dropna=False).to_dict(), "| fondi e BDC", int(u.cik.isin(fondi).sum()))
v = u[(u.otc == 1) & ~u.cik.isin(fondi)]
print("casi", len(v), v.groupby(v.primo.dt.year).size().to_dict())
print("2 milioni", int((v.dol >= 2).sum()), "| prezzo 5", int((v.chiusura5 >= 5).sum()))
v.to_parquet(QUI / "casi.parquet", index=False)
for r in v.sample(10, random_state=357).sort_values("primo").itertuples():
    print(r.sim, r.cik, str(r.otto)[:10], str(r.primo)[:10], round(r.chiusura1, 2), round(r.dol, 1), r.nome[:30])
print("no:", " ".join(u[u.otc != 1].sim.head(40)))
