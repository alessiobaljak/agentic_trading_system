"""Ricerca 73: le ricette con il motivo delle coperture: pesi, rischio, panieri; durata delle operazioni."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import riga, dati
B = rc.BASE; P = rc.PAESI; E = rc.EUROPA; tutte = P + ["USDDKK"]; T = ["USDSEK", "USDNOK", "USDSGD"]; V = {}
for x in (1.0, 1.5, 2.0):
    for s in (.35, .5): V[f"A B D{x} sorprese {s}"] = {**B, "coperture": x, "coppie": tutte, "sorprese": s}
    V[f"solo A e D{x}: tre e Europa"] = {**B, "sorprese": 0.0, "fuori": 0.0, "coperture": x, "paniere": T, "coppie": T + ["USDDKK", "USDPLN"]}
    V[f"solo A e D{x} neutro: sei ed Europa"] = {**B, "sorprese": 0.0, "coperture": x, "coppie": tutte}
    V[f"A B C D{x}"] = {**B, "fondi": .35, "coperture": x, "coppie": tutte}
V["A B C D1.5 rischio .2"] = {**B, "fondi": .35, "coperture": 1.5, "coppie": tutte, "rischio": .2}; V["A B D1.5 rischio .2"] = {**B, "coperture": 1.5, "coppie": tutte, "rischio": .2}; V["A B D1.5 rischio .12"] = {**B, "coperture": 1.5, "coppie": tutte, "rischio": .12}
V["solo A e D1.5: danese svedese norvegese SGD"] = {**B, "sorprese": 0.0, "fuori": 0.0, "coperture": 1.5, "paniere": T + ["USDDKK"], "coppie": T + ["USDDKK", "USDPLN"]}
for u in (.02, .05): V[f"A B D1.5 unita {u}"] = {**B, "coperture": 1.5 * u / .035, "coppie": tutte, "unita": u}
V["A B D1.5 Europa senza zloty"] = {**B, "coperture": 1.5, "coppie": tutte, "europa": E[:3]}; V["A B D1.5 Europa solo danese"] = {**B, "coperture": 1.5, "coppie": tutte, "europa": E[:1]}
print(pd.DataFrame({k: riga(c) for k, c in V.items()}).T.to_string())
for k in ("A B D1.5 sorprese 0.35", "solo A e D1.5: tre e Europa"):
    s, ops, *_ = rc.conto(V[k], dati(9, V[k]["coppie"]), dettaglio=True); o = ops[ops.fuori.notna()]; d = [int(((s.index >= a.normalize()) & (s.index < b.normalize())).sum()) for a, b in zip(o.dentro, o.fuori)]; print(k, "durate", pd.Series(d).describe().round(1).to_dict(), "sotto 3 giorni", int((np.array(d) < 3).sum()), "su", len(d))
