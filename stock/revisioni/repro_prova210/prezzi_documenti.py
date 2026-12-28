"""Revisione della prova 210: prezzi di chiusura citati nei prospetti contro i prezzi usati (Yahoo rimesso al valore di allora, Alpaca grezzo)."""
import re, pandas as pd, rifai as R, precedenza as p
M = "January February March April May June July August September October November December".split()
for n in p.N:
    o = R.carica(n); t = p.testo(n); ok = no = 0; es = []; vis = set()
    for m in re.finditer(rf"({'|'.join(M)}) (\d{{1,2}}), (20\d\d)([^$]{{0,260}}?)\$ ?(\d+\.\d\d)\b", t):
        if not re.search(r"clos|last (?:reported )?sale", m[4] + t[max(0, m.start()-160):m.start()], re.I): continue
        g = pd.Timestamp(int(m[3]), M.index(m[1]) + 1, int(m[2])); x = float(m[5])
        if (g, x) in vis or g not in R.CAL: continue
        vis.add((g, x)); mad = o["m"].get(g); ric = (o["v"] / R.OFF[n][7]).get(g); ric = ric + (R.OFF[n][8][0] if R.OFF[n][8] and g < pd.Timestamp(R.OFF[n][8][1]) else 0) if ric is not None else None
        if any(v is not None and v == v and abs(x / v - 1) < .0015 for v in (mad, ric)): ok += 1; es.append(f"{g.date()} {x}")
        elif mad is not None and mad == mad and any(v is not None and abs(x / v - 1) < .15 for v in (mad, ric)): no += 1; es.append(f"DIVERSO {g.date()} {x} contro {mad:.2f}/{ric if ric is None else round(ric,2)}")
    print(n, "coincidono", ok, "diversi", no, es[:3] if not no else [e for e in es if "DIV" in e][:3])
