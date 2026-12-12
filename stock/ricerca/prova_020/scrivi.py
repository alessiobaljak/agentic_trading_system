"""Scrive RISULTATI.md della prova 20 da risultati/risultati.json e varianti.csv. Lancio: python3 -m stock.ricerca.prova_020.scrivi"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).parent
o = json.loads((QUI / "risultati" / "risultati.json").read_text(encoding="utf-8"))
reg = pd.read_csv(QUI / "varianti.csv")
par = {r["variante"]: json.loads(r["parametri"]) for _, r in reg.iterrows() if isinstance(r["parametri"], str)}
d = pd.DataFrame(o["variabili"]).T
for k in d.columns:
    if k not in ("anni_non_positivi", "motivi"):
        d[k] = pd.to_numeric(d[k], errors="coerce")
d["famiglia"] = [par[n]["famiglia"] for n in d.index]
for k in ("candidata", "candidata_2018", "candidata_senza_salti", "controllo_a", "controllo_b", "controllo_c", "misurabile"):
    d[k] = d[k] > 0
d = d.sort_values("sharpe", ascending=False)
cand = d[d["candidata"]]
ok = lambda b: "si" if b else "NO"


def riga(n, m):
    anni = ",".join(str(a) for a in m["anni_non_positivi"]) or "-"
    return (f"| {n} | {int(m['eventi'])} | {m['bp_per_evento_netto']:.1f} | {m['costo_bp_per_evento']:.1f} | {m['sharpe']:.2f} | {m['t_robusto']:.2f} | "
            f"{m['probabilita']:.2f} | {m['p_sconto']:.3f} | {m['p_batte_spy']:.2f} | {anni} | {m['beta']:+.2f} | "
            f"{ok(m['controllo_a'])}/{ok(m['controllo_b'])}/{ok(m['controllo_c'])} | {m['sharpe_senza_salti']:.2f} |")


INT = ("| variante | eventi | netto per evento (punti base) | costo per evento (punti base) | Sharpe | t robusto | prob. senza sconto | prob. con sconto | prob. di battere lo SPY "
       "| anni non positivi | beta | controlli a/b/c | Sharpe senza salti >100% |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
L, a = [], None
a = L.append
a("# Prova 20: la fabbrica a eventi, risultati (12 dicembre 2026)\n")
a("## Riepilogo")
a(f"* **Candidate: {len(cand)}** su {len(d)} varianti calcolate ({o['n_fallite']} fallite). Esito secondo l'esame scritto prima: "
  f"**{'promettente per ' + ', '.join(cand.index) if len(cand) else 'non promettente: nessuna candidata'}**.")
q = d["sharpe"].quantile([0, .1, .25, .5, .75, .9, 1]).round(2).tolist()
a(f"* Distribuzione degli Sharpe netti (minimo, 10%, 25%, mediana, 75%, 90%, massimo): {q}. Sharpe dello SPY sul periodo: {d['sharpe_spy'].median():.2f}.")
a(f"* Varianti con Sharpe > 0: {(d['sharpe'] > 0).sum()}; con prob. senza sconto ≥ 0,80: {(d['probabilita'] >= .8).sum()}; con prob. con sconto (N = 556) ≥ 0,80: "
  f"{(d['p_sconto'] >= .8).sum()}; che passano `esame.py` con il confronto con lo SPY: "
  f"{int(((d['probabilita'] >= .8) & (d['t_robusto'] >= 3) & (d['p_batte_spy'] >= .8) & (d['sharpe'] > d['sharpe_spy'])).sum())} (senza contare gli anni).")
a(f"* Famiglie per correlazione (conto non ufficiale): {o['gruppi']}. Candidate se N = 10 (non ufficiale): "
  f"{int(((d['p_sconto_10'] >= .8) & (d['probabilita'] >= .8) & (d['p_batte_spy'] >= .8)).sum())} (solo probabilità, senza altri controlli).")
a("* Non giudico la credibilità: questo lo fa backtest-auditor; la promozione la decide il proprietario.\n")
a("## La prova come è scritta e scala di tempo")
a("Regole: `stock/ricerca/prova_020/REGOLE.md` (commit fe1282b) e `griglia.py` (non modificato): 10 famiglie di eventi, 556 varianti; barre giornaliere, entrata e uscita alla chiusura di un giorno di borsa "
  "(scala: giorni di borsa, 252 l'anno); periodo 2016-2024 (periodo di sviluppo). Le letture scelte sono in `VERIFICA.md` (scritto prima del calcolo).\n")
a("## Implementazione")
a("`prova.py` (eventi, gambe, simulazione con `prova_018/fabbrica.simula` non modificata, esame con `prova_001/esame.py` non modificato, sconto con `prova_018/conto.py`), `scarica.py` (barre raw e split), `scrivi.py` (questo rapporto). "
  "Dati nuovi: `stock/ricerca/dati/p20_raw_universo.csv.gz`, `p20_split_universo.csv.gz`. Commit: vedi `varianti.csv` (campo commit; il codice della prova è committato dalla sessione principale dopo il lancio).\n")
a("## Varianti provate")
cnt = d.groupby("famiglia").size().to_dict()
a(f"Totale {len(d)} calcolate + {o['n_fallite']} fallite = 556. Per famiglia: {cnt}. Registro: `stock/ricerca/prova_020/varianti.csv` (anche le non misurabili). "
  f"Non misurabili (sotto 30 eventi): {int((~d['misurabile']).sum())}.\n")
a("Calendari trovati (eventi prima dello scarto per sovrapposizione): " + json.dumps(o["conteggi_calendari"], ensure_ascii=False) +
  f"; frazionamenti diretti riconosciuti nel pannello: {o['n_split']}; righe di date fra pannello e SPY in più/in meno: {o['date_fuori_spy_nel_pannello']}.\n")
a("## Risultati: le prime 10 per Sharpe netto\n")
a(INT)
for n, m in d.head(10).iterrows():
    a(riga(n, m))
a("\n## Risultati: le candidate\n")
if len(cand):
    a(INT)
    for n, m in cand.iterrows():
        a(riga(n, m) + f"  (candidata senza salti: {ok(m['candidata_senza_salti'])}; sul 2018-2024: {ok(m['candidata_2018'])})")
else:
    a("Nessuna.")
a("\n### Sulla stessa lista: le prime 10 per probabilità con sconto\n")
a(INT)
for n, m in d.sort_values("p_sconto", ascending=False).head(10).iterrows():
    a(riga(n, m))
a("\n### Per famiglia: migliore Sharpe, mediana, quante con Sharpe > 0\n")
a("| famiglia | varianti | migliore (Sharpe) | mediana | con Sharpe > 0 | con prob. senza sconto ≥ 0,80 |\n|---|---|---|---|---|---|")
for f, g in d.groupby("famiglia"):
    a(f"| {f} | {len(g)} | {g['sharpe'].max():.2f} | {g['sharpe'].median():.2f} | {(g['sharpe'] > 0).sum()} | {(g['probabilita'] >= .8).sum()} |")
a("\nQuota di eventi (famiglie 1 e 2) in giorni con volume ≥ 3 volte la mediana dei 60 giorni prima (approssimazione dell'insieme della prova 3, vedi VERIFICA.md punto 21): "
  + ", ".join(f"{f}: {g['quota_volume3'].median():.2f}" for f, g in d.groupby("famiglia") if g["quota_volume3"].notna().any()) + ".\n")
a("## Variante migliore e sua sensibilità alle varianti vicine")
b = d.index[0]
a(f"Migliore per Sharpe netto: **{b}** (Sharpe {d.iloc[0]['sharpe']:.2f}, {int(d.iloc[0]['eventi'])} eventi, candidata: {ok(d.iloc[0]['candidata'])}).")
pb = par[b]
vic = []
for n, pv in par.items():
    if n == b or n not in d.index or pv["famiglia"] != pb["famiglia"]:
        continue
    dif = [k for k in pb if k != "nome" and pb[k] != pv.get(k)]
    if len(dif) == 1:
        vic.append((dif[0], pv[dif[0]], d.loc[n, "sharpe"], d.loc[n, "annuo_composto"]))
a("Vicine (cambia un solo parametro): " + ("; ".join(f"{k}={v}: Sharpe {s:.2f}" for k, v, s, _ in vic) if vic else "nessuna") + ".\n")
a("## Tabella delle 556 varianti ordinate per Sharpe netto\n")
a("Tutte le varianti calcolate, nell'ordine dello Sharpe (completo, anche per le non misurabili: `eventi` sotto 30).\n")
a(INT)
for n, m in d.iterrows():
    a(riga(n, m))
if o["falliti"]:
    a("\n## Varianti fallite\n" + "\n".join(f"* {n}" for n in o["falliti"]))
a("\n## Anomalie e possibili errori di motore o dati\n(riempire dopo la lettura dei risultati: vedi sotto)\n")
(QUI / "RISULTATI.md").write_text("\n".join(L), encoding="utf-8")
print("scritto", len(d), "varianti,", len(cand), "candidate")
