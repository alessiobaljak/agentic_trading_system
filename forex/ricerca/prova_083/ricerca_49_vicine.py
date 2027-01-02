"""Ricerca 49: le versioni vicine alla ricetta 1 sul conto esatto, 2016-2020."""
import pickle, numpy as np, pandas as pd
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.base import TMP
from forex.ricerca.prova_083.lab import stat
def dati(ora, cop):
    f = TMP / f"tmp/prezzi_ricette_{ora}_{rc.ar.FINE.year}.pkl"; D = pickle.loads(f.read_bytes()) if f.exists() else {}
    m = [p for p in cop if p not in D]
    for p in m: D[p] = rc.prezzi(p, ora)
    if m: f.write_bytes(pickle.dumps(D))
    return D
def riga(C, **k):
    C = C if set(C["paniere"]) <= set(C["coppie"]) else {**C, "paniere": C["coppie"]}
    s, ops, tot, perc, lev, seg = rc.conto(C, dati(C["ora"], C["coppie"]), dettaglio=True, **k); return {**stat(s), "ops": len(ops), "leva": round(lev.mean(), 2), "max": round(lev.max(), 1), **(tot.sum() / 5 * 100).round(1).to_dict()}
if __name__ == "__main__":
    B = rc.RICETTE[1]; P = rc.PAESI; U = lambda x: list(dict.fromkeys(x + rc.EUROPA)); V = {"base": {}}
    for x in (0, .15, .37): V[f"fuori {x}"] = dict(fuori=x)
    for x in (3, 10): V[f"ogni {x}"] = dict(ogni=x)
    for x in (0, .15, .25, .5, .75): V[f"sorprese {x}"] = dict(sorprese=x)
    for x in (0, 1.0, 1.5, 2.5, 3.0): V[f"fed {x}"] = dict(fed=x)
    for x in (0, .5): V[f"conferma {x}"] = dict(conferma=x)
    for x in (0, 1.0, 3.0): V[f"interessi {x}"] = dict(interessi=x)
    for x in ((1, 6), (1, 7), (1, 9), (1, 10), (2, 8)): V[f"dopo {x}"] = dict(dopo=x)
    for x in ((20, 40), (60, 90), (60, 90, 120), (90,), (40,), (30, 60, 120)): V[f"memorie {x}"] = dict(memorie=x)
    for x in ((20, 60), (20, 40, 60), (10, 20, 40), (60, 120)): V[f"tendenze {x}"] = dict(tendenze=x)
    for x in (0, .75, 1.0, 2.0): V[f"coperture {x}"] = dict(coperture=x)
    for x in (0, .5, 1.5, 2.0): V[f"ritorno {x}"] = dict(ritorno=x)
    for x in (4, 5, 7, 8, 9): V[f"ritorno fino al {x}"] = dict(ritorno_a=(-1, x))
    for x in ((-5, -1), (-6, -1)): V[f"coperture {x}"] = dict(finestra=x)
    for x in (.02, .05): V[f"unita' borsa {x}"] = dict(unita=x)
    for n, x in {"solo danese": ["USDDKK"], "danese svedese norvegese": rc.EUROPA[:3], "con fiorino e ceca": rc.EUROPA + ["USDHUF", "USDCZK"]}.items(): V[f"Europa: {n}"] = dict(europa=x, coppie=list(dict.fromkeys(P + x)))
    for x in (.1, .5): V[f"fascia {x}"] = dict(fascia=x)
    for x in (.10, .20, .25): V[f"rischio {x}"] = dict(rischio=x)
    for x in (3, 7, 8, 11, 13): V[f"ora {x}"] = dict(ora=x)
    for n, x in {"senza rand": P[:3] + P[4:], "senza peso": P[:4] + P[5:], "senza SGD": P[:5], "senza zloty": P[:2] + P[3:], "senza scandinave": P[2:], "scandinave SGD": P[:2] + P[5:], "con fiorino e corona ceca": P + ["USDHUF", "USDCZK"]}.items(): V[n] = dict(coppie=U(x), paniere=x)
    o = {k: riga({**B, **v}) for k, v in V.items()}; o["differenza doppia"] = riga(B, differenza=2.0); d = pd.DataFrame(o).T; d.to_csv(rc.QUI / "vicine.csv"); print(d.to_string())
