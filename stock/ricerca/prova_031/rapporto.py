"""Genera la tabella e le statistiche di RISULTATI.md da risultati/risultati.json. Lancio: python3 -m stock.ricerca.prova_031.rapporto"""
import json
import numpy as np, pandas as pd
from pathlib import Path
QUI = Path(__file__).parent
d = json.loads((QUI / "risultati/risultati.json").read_text())["variabili"]
nomi = {k: k for k in d}
rows = []
for k, m in d.items():
    nm = k if m["H"] else k
    rows.append({"variante": (f"{m['nome']}|tenuta={m['H']}" if m["H"] else k), "famiglia": m["famiglia"], "sharpe": m["sharpe"], "rend_annuo": m["annuo_composto"],
                 "discesa": m["discesa_max"], "t_rob": m["t_robusto"], "anni_neg": len(m["anni_non_positivi"]), "beta": m["beta"],
                 "costo_bp": m["costo_bp_giorno"], "sharpe_vecchio": m["sharpe_vecchio"], "diff": m["differenza"], "p234": m["p_234"], "p117": m["p_117"],
                 "p_spy": m["p_batte_spy"], "giorni": m["giorni"], "cand": m["candidata"], "motivi": "; ".join(m["motivi"])})
t = pd.DataFrame(rows).sort_values("sharpe", ascending=False).reset_index(drop=True)
t.to_csv(QUI / "risultati/tabella_117.csv", index=False)
f = lambda x: f"{x:.2f}"
L = ["| # | variante | Sharpe | rend. annuo | discesa | t rob. | anni neg. | beta | costo bp/giorno | Sharpe vecchio | diff | p(234) |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for i, r in t.iterrows():
    L.append(f"| {i+1} | {r.variante} | {f(r.sharpe)} | {r.rend_annuo:.1%} | {r.discesa:.0%} | {f(r.t_rob)} | {r.anni_neg} | {f(r.beta)} | {f(r.costo_bp)} | {f(r.sharpe_vecchio)} | {r['diff']:+.2f} | {r.p234:.3f} |")
open(QUI / "risultati/tabella_117.md", "w").write("\n".join(L) + "\n")
dif = t["diff"]
fam = t.groupby("famiglia").agg(n=("sharpe", "size"), migliorano=("diff", lambda x: int((x > 0).sum())), mediana_diff=("diff", "median"), sharpe_max=("sharpe", "max"))
s = [f"Sharpe nuovi: min {t.sharpe.min():.2f}, mediana {t.sharpe.median():.2f}, max {t.sharpe.max():.2f}; positivi {(t.sharpe>0).sum()} su 117; anni tutti positivi: {(t.anni_neg==0).sum()}.",
     f"Differenza nuovo-vecchio: mediana {dif.median():+.2f}, media {dif.mean():+.2f}; migliorano {(dif>0).sum()} su 117; parte A {int((dif[t.famiglia!='13 combinazione']>0).sum())}/111, parte B {int((dif[t.famiglia=='13 combinazione']>0).sum())}/6.",
     f"Costo medio {t.costo_bp.mean():.2f} bp/giorno (min {t.costo_bp.min():.2f}, max {t.costo_bp.max():.2f}); t robusto massimo {t.t_rob.max():.2f}; p(234) massima {t.p234.max():.3f}; p(117) massima {t.p117.max():.3f}; candidate {int(t.cand.sum())}."]
open(QUI / "risultati/statistiche.md", "w").write("\n".join(s) + "\n\n```\n" + fam.round(2).to_string() + "\n```\n")
print("\n".join(s)); print(fam.round(2).to_string())
print(t.head(10)[["variante","sharpe","rend_annuo","discesa","t_rob","anni_neg","beta","costo_bp","diff","p234"]].round(3).to_string())
