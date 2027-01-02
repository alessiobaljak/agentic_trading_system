"""Cinque immagini a occhio: a sinistra il punto per punto salvato, a destra un disegno fatto a parte dai prezzi letti da p176d_barre.parquet."""
import comune as K
import numpy as np, pandas as pd, pyarrow.parquet as pq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S = np.load(K.P + "vero/S.npz"); T = np.load(K.P + "vero/tavole.npz")
col, g, serie, giorni = T["colonne"], S["g"], S["serie"], T["giorni"]
casi = []
for simbolo, data in (("AAPL", "2020-03-20"), ("MSFT", "2017-06-09"), ("TSLA", "2023-01-27"), ("XOM", "2022-03-11"), ("NVDA", "2024-06-14")):
    s = [i for i, c in enumerate(col) if c.split("~")[0] == simbolo]
    i = np.flatnonzero(np.isin(serie, s) & (S["data"] == np.datetime64(data)))[0]
    casi.append((simbolo, data, col[serie[i]], i))
fig, assi = plt.subplots(5, 2, figsize=(14, 17))
scarti = []
for n, (simbolo, data, c, i) in enumerate(casi):
    t = pq.read_table(K.D + "p176d_barre.parquet", columns=["col", "data", "o_a", "h_a", "l_a", "c_a", "v_a"], filters=[("col", "=", c)]).to_pandas()
    t = t[(t.v_a > 0)].sort_values("data").reset_index(drop=True)
    t["m"] = t.c_a.rolling(20).mean()
    u = t[t.data <= data].tail(20).reset_index(drop=True)
    k = u.c_a.iloc[0]
    img = np.unpackbits(S["img"][i]).reshape(64, 60)
    assi[n, 0].imshow(img, cmap="gray", interpolation="nearest"); assi[n, 0].set_title(f"{simbolo} {data} (immagine salvata)")
    a = assi[n, 1]
    for j, r in u.iterrows():
        a.plot([3 * j + 1] * 2, [r.l_a / k, r.h_a / k], "k"); a.plot([3 * j, 3 * j + 1], [r.o_a / k] * 2, "k"); a.plot([3 * j + 1, 3 * j + 2], [r.c_a / k] * 2, "k")
    a.plot(3 * np.arange(20) + 1, u.m / k, "r")
    b = a.twinx(); b.bar(3 * np.arange(20) + 1, u.v_a, width=1, alpha=.3); b.set_ylim(0, u.v_a.max() * 5)
    a.set_title(f"dai prezzi: {u.data.iloc[0]:%d/%m} - {u.data.iloc[-1]:%d/%m}, chiusura finale / iniziale {u.c_a.iloc[-1] / k:.3f}")
    # riga della chiusura di ogni giorno, rifatta dai prezzi letti a parte
    basso = min(u.l_a.min(), u.m.min(), u.o_a.min(), u.c_a.min()); alto = max(u.h_a.max(), u.m.max(), u.o_a.max(), u.c_a.max())
    attese = 50 - np.rint((u.c_a - basso) / (alto - basso) * 50).astype(int)
    vol = np.rint(u.v_a / u.v_a.max() * 12).astype(int)
    scarti.append((simbolo, sum(not img[attese[j], 3 * j + 2] for j in range(20)), sum(int(img[52:, 3 * j + 1].sum()) != vol[j] for j in range(20))))
plt.tight_layout(); plt.savefig(K.P + "tmp/cinque.png", dpi=70)
print("per caso: giorni con la chiusura fuori posto, giorni con il volume diverso:", scarti)
