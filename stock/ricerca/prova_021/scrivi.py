"""Scrive RISULTATI_tabelle.md dalla prova 21 (legge risultati/risultati.json). Lancio: python3 -m stock.ricerca.prova_021.scrivi"""
import json
from pathlib import Path

import pandas as pd

QUI = Path(__file__).parent
o = json.loads((QUI / "risultati" / "risultati.json").read_text(encoding="utf-8"))
d = pd.DataFrame(o["variabili"]).T
num = ["sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "beta", "sharpe_senza_costi", "sharpe_senza_salti", "costo_bp_giorno",
       "lordo_bp_giorno", "p_252", "p_famiglie", "p_363", "p_sconto", "p_batte_spy", "giorni", "sharpe_spy", "c_f0", "c_f1", "c_f2", "c_spy", "c_sec", "c_prestito"]
for c in num:
    d[c] = d[c].astype(float)
for c in ("candidata", "candidata_solo_252", "candidata_solo_famiglie", "pre_sensibilita", "dipende_dai_salti"):
    d[c] = d[c].astype(float) > 0
d = d.sort_values("sharpe", ascending=False)
cand = d[d["candidata"]]
L = []
a = L.append


def riga(vn, m):
    anni = ",".join(str(x) for x in m["anni_non_positivi"]) or "nessuno"
    return (f"| {vn} | {m['inizio']} | {int(m['giorni'])} | {m['sharpe']:.2f} | {m['annuo_composto'] * 100:.1f}% | {m['discesa_max'] * 100:.0f}% | "
            f"{m['t_robusto']:.2f} | {m['p_252']:.3f} | {m['p_famiglie']:.3f} | {m['p_batte_spy']:.2f} | {anni} | {m['beta']:+.2f} | "
            f"{m['sharpe_senza_costi']:.2f} | {m['sharpe_senza_salti']:.2f} | {m['costo_bp_giorno']:.2f} |")


INT = ("| variante | inizio | giorni | Sharpe | rendimento annuo composto | discesa più grande | t robusto | prob. con sconto (N=252) | prob. con sconto (famiglie) "
       "| prob. di battere lo SPY | anni non positivi | beta | Sharpe senza costi | Sharpe senza salti >100% | costo (punti base al giorno) |\n"
       "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
q = d["sharpe"].quantile([0, .1, .25, .5, .75, .9, 1]).round(2).tolist()
a("## Riepilogo (numeri)")
a(f"* Candidate: {len(cand)} ({', '.join(cand.index) if len(cand) else 'nessuna'}). Varianti calcolate {int(o['n_varianti'])} su 252, fallite {len(o['falliti'])}.")
a(f"* Candidate con solo lo sconto N = 252: {int(d['candidata_solo_252'].sum())}; solo lo sconto per famiglie: {int(d['candidata_solo_famiglie'].sum())} "
  f"(decide il più severo dei due). Famiglie per correlazione: {o['gruppi']}.")
a(f"* Sharpe delle 252 varianti: minimo {q[0]}, 10% {q[1]}, 25% {q[2]}, mediana {q[3]}, 75% {q[4]}, 90% {q[5]}, massimo {q[6]}. "
  f"Con Sharpe netto positivo: {int((d['sharpe'] > 0).sum())}.")
a(f"* Salti sopra +100% in un giorno fra le coppie ammesse: {o['salti_100']} (sopra +50%: {o['salti_50']}) su {o['coppie_ammesse']} coppie. "
  f"Varianti il cui Sharpe senza salti è meno della metà dell'ufficiale: {int(d['dipende_dai_salti'].sum())}.\n")
a("### Le candidate\n")
if len(cand):
    a(INT)
    for vn, m in cand.iterrows():
        a(riga(vn, m))
    a("\nSensibilità delle candidate (Sharpe netto): " + "; ".join(
        f"{vn}: scarti +0,05 {m['sens']['scarti_piu_alti']:.2f}, non prestabile 50% {m['sens']['prestabile_50']:.2f}, 0% {m['sens']['prestabile_0']:.2f}" for vn, m in cand.iterrows()))
else:
    a("Nessuna.")
a("\n### Le prime 10 per Sharpe netto\n")
a(INT)
for vn, m in d.head(10).iterrows():
    a(riga(vn, m))
a("\n### Distribuzione degli Sharpe per famiglia\n")
a("| famiglia | varianti | Sharpe mediano | Sharpe massimo |\n|---|---|---|---|")
for f, g in d.groupby("famiglia"):
    a(f"| {f} | {len(g)} | {g['sharpe'].median():.2f} | {g['sharpe'].max():.2f} |")
a("\n### Parte dei guadagni lordi mangiata dai costi, per fascia (punti base al giorno, varianti con lordo positivo)\n")
pos = d[d["lordo_bp_giorno"] > 0]
a("| gruppo | n | lordo | fascia 501-1000 | fascia 1001-1500 | fascia 1501-2000 | SPY | tassa | prestito | costo totale / lordo |\n|---|---|---|---|---|---|---|---|---|---|")
for nome, g in (("tutte", pos), ("copertura pari", pos[pos["copertura"] == "pari"]), ("copertura spy", pos[pos["copertura"] == "spy"]), ("prime 10", d.head(10))):
    if len(g):
        a(f"| {nome} | {len(g)} | {g['lordo_bp_giorno'].mean():.2f} | {g['c_f0'].mean():.2f} | {g['c_f1'].mean():.2f} | {g['c_f2'].mean():.2f} | "
          f"{g['c_spy'].mean():.2f} | {g['c_sec'].mean():.2f} | {g['c_prestito'].mean():.2f} | {g['costo_bp_giorno'].mean() / max(g['lordo_bp_giorno'].mean(), 1e-9) * 100:.0f}% |")
a("\n### Segnali: giorni in cui si opera (almeno 300 ammessi con segnale)\n")
a("| segnale | primo giorno | giorni con cohorte / totali | ammessi medi con segnale |\n|---|---|---|---|")
for k, s in o["segnali"].items():
    a(f"| {s['nome']} | {s['primo_giorno']} | {s['giorni_con_cohorte']} / {s['giorni_totali']} | {s['ammessi_medi_con_segnale']:.0f} |")
a("\n### Tutte le 252 varianti per Sharpe netto\n")
a(INT)
for vn, m in d.iterrows():
    a(riga(vn, m))
a("\nConto accanto, non ufficiale: con N = 252 + 111 passerebbero lo sconto (prob. ≥ 0,80, senza guardare gli altri criteri) "
  f"{int((d['p_363'] >= 0.8).sum())} varianti.\n")
(QUI / "tabelle.md").write_text("\n".join(L), encoding="utf-8")
print("scritto tabelle.md", len(cand))
