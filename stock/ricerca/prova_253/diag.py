"""Serie identiche (stessa società con due simboli) nella finestra di classifica: quante sono, anche fra le classificate. Nessun rendimento."""
import pandas as pd
D = "stock/ricerca/dati/p253/"
for anno in range(2016, 2025):
    b = pd.read_parquet(D + f"grezze_{anno}.parquet"); d = pd.read_csv("stock/ricerca/prova_253/date.csv", parse_dates=["classifica"]).set_index("anno").classifica[anno]
    b = b[b.g <= d].sort_values(["sim", "g"])
    imp = b.groupby("sim").apply(lambda z: hash(tuple(zip(z.g.tail(15), z.c.tail(15), z.v.tail(15)))), include_groups=False)
    doppie = imp[imp.duplicated(keep=False)]
    y = pd.read_parquet(D + f"classifica_{anno}.parquet"); q = y[y.sim.isin(set(doppie.index))]
    g = q.groupby(q.sim.map(imp)).sim.apply(list); g = g[g.str.len() > 1]
    print(anno, "serie doppie", len(doppie), "gruppi con due classificate", len(g), [x for x in g][:5])
