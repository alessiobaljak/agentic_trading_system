"""Prova 28: scrive le tabelle di RISULTATI.md da risultati/risultati.json (nessun calcolo nuovo). Lancio: python3 -m stock.ricerca.prova_028.scrivi"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

QUI = Path(__file__).parent
o = json.loads((QUI / "risultati" / "risultati.json").read_text(encoding="utf-8"))
V, N9 = o["variabili"], o["nove_anni"]
ordine = sorted(V, key=lambda k: -V[k]["sharpe"])
pc = lambda x: f"{x * 100:.1f}%"
nm = lambda n: n.replace("|", " / ")


def riga(n):
    m = V[n]
    return (f"| {nm(n)} | {m['inizio']} | {m['giorni']} | {m['sharpe']:.2f} | {pc(m['annuo_composto'])} | {pc(m['discesa_max'])} | {m['t_robusto']:.1f} | "
            f"{len(m['anni_non_positivi'])} | {m['beta']:.2f} | {m['costo_bp_giorno']:.2f} | {m['p_sconto']:.2f} | {m['p_batte_spy']:.2f} | "
            f"{pc(m['eccesso_su_spy'])} | {m['sharpe_senza_costi']:.2f} | {pc(m['quota_investita'])} |")


T = ["| Variante | Inizio | Giorni | Sharpe | Rend. composto annuo | Discesa max | t robusto | Anni negativi | Beta | Costo (punti base/giorno) | Prob. con sconto | Prob. batte SPY | Eccesso su SPY (annuo) | Sharpe senza costi | Giorni investiti |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
tab102 = "\n".join(T + [riga(n) for n in ordine])
sh = np.array([V[n]["sharpe"] for n in ordine])
dist = (f"min {sh.min():.2f}, 10% {np.percentile(sh, 10):.2f}, mediana {np.median(sh):.2f}, 90% {np.percentile(sh, 90):.2f}, max {sh.max():.2f}; "
        f"sopra 0: {int((sh > 0).sum())}; sopra 0,5: {int((sh > 0.5).sum())}; sopra 0,8: {int((sh > 0.8).sum())}; Sharpe di SPY sullo stesso periodo "
        f"(1996-03-18 / 2024-12-31): {o['sharpe_spy_periodo_comune']:.2f}")
# per famiglia
fam = {}
for n in ordine:
    fam.setdefault(n.split("|")[0], []).append(V[n]["sharpe"])
tab_fam = "\n".join(["| Famiglia | Varianti | Sharpe min | mediana | max | Sharpe della media della famiglia |", "|---|---|---|---|---|---|"] +
                    [f"| {f} | {len(s)} | {min(s):.2f} | {np.median(s):.2f} | {max(s):.2f} | {o['sharpe_famiglie'][f]:.2f} |" for f, s in fam.items()])
# prime 10: perche' non candidata
def perche(n):
    m = V[n]; mot = list(m["motivi"])
    if m["p_sconto"] < 0.8: mot.append(f"con lo sconto {m['p_sconto']:.2f} sotto 0,80")
    if m["p_batte_spy"] < 0.8: mot.append(f"batte lo SPY con probabilità {m['p_batte_spy']:.2f}")
    if m["usa_beta"] and not -0.3 <= m["beta"] <= 0.3: mot.append(f"beta {m['beta']:.2f}")
    return "; ".join(mot) if mot else "passa tutto"
tab10 = "\n".join(["| # | Variante | Sharpe | Sharpe 1996-2007 | Sharpe 2008-2024 | Perché non candidata |", "|---|---|---|---|---|---|"] +
                  [f"| {i + 1} | {nm(n)} | {V[n]['sharpe']:.2f} | {V[n]['sharpe_96_07']:.2f} | {V[n]['sharpe_08_24']:.2f} | {perche(n)} |" for i, n in enumerate(ordine[:10])])
# 9 anni
o9 = sorted(N9, key=lambda k: -N9[k]["sharpe"])
tab9 = "\n".join(["| Variante | Sharpe 2016-2024 | Rend. composto annuo | Discesa max | t robusto | Anni non positivi | Prob. con sconto | Prob. batte SPY | Candidata |", "|---|---|---|---|---|---|---|---|---|"] +
                 [f"| {nm(n)} | {N9[n]['sharpe']:.2f} | {pc(N9[n]['annuo_composto'])} | {pc(N9[n]['discesa_max'])} | {N9[n]['t_robusto']:.1f} | {len(N9[n]['anni_non_positivi'])} | {N9[n]['p_sconto']:.2f} | {N9[n]['p_batte_spy']:.2f} | {'si' if N9[n]['candidata'] else 'no'} |" for n in o9[:20]])
solo_anni = sum(1 for n in N9 if not N9[n]["anni_non_positivi"])
solo_t = sum(1 for n in N9 if N9[n]["t_robusto"] >= 3)
sopra80 = sum(1 for n in N9 if N9[n]["p_sconto"] >= 0.8)
gm = o["giorni_mancanti"]
tab_gm = "\n".join(["| Fondo | Prima data | Giorni | Senza prezzo dopo la nascita | Volume zero | Volume sotto 1.000 | Quota volume sotto 1.000 |", "|---|---|---|---|---|---|---|"] +
                   [f"| {s} | {d['prima_data']} | {d['giorni']} | {d['senza_prezzo_dopo_nascita']} | {d['volume_zero']} | {d['volume_sotto_1000']} | {pc(d['quota_volume_sotto_1000'])} |" for s, d in gm.items()])
conti = {"ufficiale (N = 102, V simmetrica)": sum(m["candidata"] for m in V.values()), "V di tutte le 102": sum(m["candidata_v_tutte"] for m in V.values()),
         f"famiglie per correlazione ({o['gruppi']})": sum(m["candidata_gruppi"] for m in V.values()), "10 famiglie dichiarate": sum(m["candidata_10_famiglie"] for m in V.values())}
tab_conti = "\n".join(["| Conto dello sconto | Candidate |", "|---|---|"] + [f"| {k} | {v} |" for k, v in conti.items()])
sogli = (f"Sharpe di confronto dello sconto (annuo): {o['soglia_sharpe_ufficiale']:.2f} (V simmetrica, {o['n_in_v']} varianti in V) contro {o['soglia_sharpe_v_tutte']:.2f} (V di tutte le 102).")
# sensibilita' della migliore: le varianti vicine
best = ordine[0]; fb = best.split("|")[0]
vicine = [n for n in ordine if n.split("|")[0] == fb]
tab_vic = "\n".join(["| Variante della stessa famiglia | Sharpe | t robusto | Anni negativi | Prob. con sconto |", "|---|---|---|---|---|"] +
                    [f"| {nm(n)} | {V[n]['sharpe']:.2f} | {V[n]['t_robusto']:.1f} | {len(V[n]['anni_non_positivi'])} | {V[n]['p_sconto']:.2f} |" for n in vicine])
(QUI / "risultati" / "tabelle.md").write_text(
    "## T102\n" + tab102 + "\n\n## FAM\n" + tab_fam + "\n\n## T10\n" + tab10 + "\n\n## T9\n" + tab9 + f"\n\nSenza sconto: {solo_anni} varianti con ogni anno positivo, {solo_t} con t robusto da 3, {sopra80} con probabilità con sconto da 0,80 (su {len(N9)}).\n\n## GM\n" + tab_gm +
    "\n\n## CONTI\n" + tab_conti + "\n\n" + sogli + "\n\n## DIST\n" + dist + "\n\n## VIC\n" + tab_vic + "\n", encoding="utf-8")
print("tabelle scritte; migliore:", best, "| 9 anni: anni ok", solo_anni, "t>=3", solo_t, "p>=0.8", sopra80)
print(dist); print(tab_conti)
