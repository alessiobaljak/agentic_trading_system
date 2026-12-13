"""Prova 32: scrive le tabelle di RISULTATI.md da risultati/risultati.json (nessun calcolo nuovo) in risultati/tabelle.md.
Lancio: python3 -m stock.ricerca.prova_032.scrivi"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

QUI = Path(__file__).parent
o = json.loads((QUI / "risultati" / "risultati.json").read_text(encoding="utf-8"))
V = o["variabili"]
ordine = sorted(V, key=lambda k: -V[k]["sharpe"])
pc = lambda x: f"{x * 100:.1f}%"
nm = lambda n: n.replace("|", " / ")


def riga(n):
    m = V[n]
    return (f"| {nm(n)} | {m['eventi']} | {m['giorni']} | {m['sharpe']:.2f} | {pc(m['annuo_composto'])} | {pc(m['discesa_max'])} | {m['t_robusto']:.1f} | "
            f"{len(m['anni_non_positivi'])} | {m['beta']:.2f} | {m['costo_bp_giorno']:.2f} | {m['p_sconto']:.2f} | {m['p_batte_spy']:.2f} | "
            f"{pc(m['eccesso_su_spy'])} | {m['sharpe_senza_costi']:.2f} | {m['sharpe_costi_misurati']:.2f} | {pc(m['quota_investita'])} |")


T = ["| Variante | Eventi | Giorni | Sharpe | Rend. composto annuo | Discesa max | t robusto | Anni non positivi | Beta | Costo (punti base/giorno) | Prob. con sconto | Prob. batte SPY | Eccesso su SPY (annuo) | Sharpe senza costi | Sharpe costi misurati | Giorni investiti |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
tab = "\n".join(T + [riga(n) for n in ordine])
sh = np.array([V[n]["sharpe"] for n in ordine])
dist = (f"min {sh.min():.2f}, mediana {np.median(sh):.2f}, max {sh.max():.2f}; sopra 0: {int((sh > 0).sum())}; sopra 0,5: {int((sh > 0.5).sum())}; "
        f"sopra 0,8: {int((sh > 0.8).sum())}; Sharpe dello SPY sugli stessi giorni: {o['sharpe_spy']:.2f}")


def perche(n):
    m = V[n]
    mot = list(m["motivi"])
    if m["p_sconto"] < 0.8:
        mot.append(f"con lo sconto {m['p_sconto']:.2f} sotto 0,80")
    if m["p_batte_spy"] < 0.8:
        mot.append(f"batte lo SPY con probabilità {m['p_batte_spy']:.2f}")
    if not -0.3 <= m["beta"] <= 0.3:
        mot.append(f"beta {m['beta']:.2f}")
    if m["eventi"] < 150:
        mot.append(f"poco materiale ({m['eventi']} eventi)")
    return "; ".join(mot) if mot else "passa tutto"


tab_perche = "\n".join(["| # | Variante | Sharpe | Perché non candidata |", "|---|---|---|---|"] +
                       [f"| {i + 1} | {nm(n)} | {V[n]['sharpe']:.2f} | {perche(n)} |" for i, n in enumerate(ordine)])
anni = sorted({int(a) for d in o["eventi_per_anno"].values() for a in d})
tab_anni = "\n".join(["| Variante | " + " | ".join(map(str, anni)) + " | Ritardo mediano operazione-pubblicazione (giorni) |", "|---|" + "---|" * (len(anni) + 1)] +
                     [f"| {nm(n)} | " + " | ".join(str(o["eventi_per_anno"][n].get(str(a), 0)) for a in anni) + f" | {o['ritardo_mediano_giorni'][n]:.0f} |" for n in ordine])
conti = (f"Candidate: ufficiale (V di tutte le varianti calcolate, N = 18) {sum(m['candidata'] for m in V.values())}; con V simmetrica "
         f"{sum(m['candidata_v_simm'] for m in V.values())}; con famiglie per correlazione ({o['gruppi']}) {sum(m['candidata_gruppi'] for m in V.values())}. "
         f"Sharpe di confronto dello sconto: {o['soglia_sharpe_ufficiale']:.2f} (V di tutte).")
(QUI / "risultati" / "tabelle.md").write_text("\n\n".join(["## Tabella delle varianti (ordinata per Sharpe netto)", tab, "Distribuzione degli Sharpe: " + dist, conti,
                                                          "## Perché non sono candidate", tab_perche, "## Eventi per anno e ritardo", tab_anni]) + "\n", encoding="utf-8")
print("scritto risultati/tabelle.md")
