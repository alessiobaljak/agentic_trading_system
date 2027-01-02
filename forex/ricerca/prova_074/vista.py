"""Prova 074: vista a schermo delle coppie da sole e verifiche sulle tre operazioni del controllo a mano."""
from comune import DAT, QUI, TUTTE
import pandas as pd

p = pd.read_csv(QUI / "per_coppia.csv")
for v in ("A", "B", "C"):
    x = p[p.versione == v].sort_values("rendimento_annuo", ascending=False)
    print(v, "positive", int((x.rendimento_annuo > 0).sum()), "su", len(x), "passano", int(x.passa.sum()), "senza operazioni", int((x.operazioni == 0).sum()))
    f = lambda y: "; ".join(f"{r.coppia} {r.rendimento_annuo * 100:.2f}% (op {r.operazioni}, t {r.t_robusto:.2f})" for r in y.itertuples())
    print("  prime", f(x.head(5)))
    print("  ultime", f(x.tail(5)))
o = pd.read_parquet(DAT / "operazioni_intere.parquet")
for c, T in (("USDJPY", "2017-11-20"), ("ZARJPY", "2024-06-05"), ("GBPJPY", "2019-05-14")):
    r = o[(o.versione == "A") & (o.coppia == c) & (o["T"] == pd.Timestamp(T))].iloc[0]
    print(c, T, f"lordo {r.lordo * 100:.4f}% netto {r.netto * 100:.4f}%")
