"""Quante barre hanno massimo o minimo molto lontani da apertura e chiusura (possibili scambi sbagliati), e il caso visto su NVDA."""
import comune as K
import numpy as np, pyarrow.parquet as pq

f = K.D + "p176d_barre.parquet"
u = sorted(set(np.load(K.P + "vero/tavole.npz")["colonne"].tolist()))
t = pq.read_table(f, columns=["col", "data", "o_a", "h_a", "l_a", "c_a"], filters=[("col", "in", u), ("v_a", ">", 0)]).to_pandas()
su = t.h_a > 1.3 * np.maximum(t.o_a, t.c_a); giu = t.l_a < 0.7 * np.minimum(t.o_a, t.c_a)
print("barre delle serie dell'universo:", len(t), "| massimo oltre +30%:", int(su.sum()), "| minimo oltre -30%:", int(giu.sum()))
n = t[(t.col.str.startswith("NVDA~")) & su]
print(n[["data", "o_a", "h_a", "c_a"]].to_string(index=False))
