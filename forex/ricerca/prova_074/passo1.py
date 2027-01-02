"""Mattine e segnali di tutte le 48 coppie e controlli sui dati 1 e 2. Nessun prezzo di uscita, nessun rendimento."""
from comune import DAT, GRUPPO, TUTTE, mattine, segnale
import json

(DAT / "mattine").mkdir(exist_ok=True)
out = {}
for c in TUTTE:
    m = mattine(c)
    m.to_parquet(DAT / "mattine" / f"{c}.parquet")
    r = {"mattine": len(m), "con_prezzo": float(m["adesso"].notna().mean())}
    for v, s in (("s2", 2.0), ("s15", 1.5)):
        x = segnale(m, s)
        r[v] = int(x.sum())
        r[v + "_op"] = int((x & m["entra"]).sum())
        r[v + "_giorni"] = [str(d.date()) for d in m.loc[x, "T"]]
    r["rif_vecchio"] = int((segnale(m, 2.0) & ((m["T"] - m["rif_giorno"]).dt.days > 5)).sum())
    out[c] = r
json.dump(out, open(DAT / "passo1.json", "w"))
for c in GRUPPO:
    print(c, f"prezzo delle 8: {out[c]['con_prezzo']:.4f}", "segnali 2s", out[c]["s2"], "op", out[c]["s2_op"], "segnali 1,5s", out[c]["s15"], "op", out[c]["s15_op"])
for v in ("s2", "s15"):
    print(v, "segnali", sum(out[c][v] for c in GRUPPO), "operazioni", sum(out[c][v + "_op"] for c in GRUPPO),
          "mattine", len(set().union(*(out[c][v + "_giorni"] for c in GRUPPO))))
import collections
a = collections.Counter(d[:4] for c in GRUPPO for d in out[c]["s2_giorni"])
print("per anno 2s", sorted(a.items()))
print("lunedì 2s", sum(__import__("datetime").date.fromisoformat(d).weekday() == 0 for c in GRUPPO for d in out[c]["s2_giorni"]))
