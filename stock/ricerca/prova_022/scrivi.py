"""Scrive RISULTATI.md della prova 22 (legge risultati/risultati.json). Lancio: python3 -m stock.ricerca.prova_022.scrivi"""
import json
from pathlib import Path

import pandas as pd

QUI = Path(__file__).parent
o = json.loads((QUI / "risultati" / "risultati.json").read_text(encoding="utf-8"))
d = pd.DataFrame(o["variabili"]).T
num = ["sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "beta", "sharpe_senza_costi", "costo_bp_giorno", "p_sconto", "p_sconto_n",
       "p_famiglie", "p_batte_spy", "giorni", "esposizione", "sharpe_spy", "giorni_senza_posizione", "giorni_con_posizione"]
for c in num:
    d[c] = d[c].astype(float)
d["candidata"] = d["candidata"].astype(float) > 0
d["sig"] = [n.split("|")[0] for n in d.index]
d = d.sort_values("sharpe", ascending=False)
cand = d[d["candidata"]]
cop = o["copertura"]


def riga(vn, m):
    anni = ",".join(str(a) for a in m["anni_non_positivi"]) or "nessuno"
    return (f"| {vn} | {m['inizio']} | {int(m['giorni'])} | {int(m['giorni_senza_posizione'])} | {m['sharpe']:.2f} | {m['annuo_composto'] * 100:.1f}% | "
            f"{m['discesa_max'] * 100:.0f}% | {m['t_robusto']:.2f} | {m['p_sconto']:.3f} | {m['p_batte_spy']:.2f} | {anni} | {m['beta']:+.2f} | "
            f"{m['sharpe_senza_costi']:.2f} | {m['costo_bp_giorno']:.2f} |")


INT = ("| variante | inizio | giorni | giorni senza posizione | Sharpe | rendimento annuo composto | discesa più grande | t robusto | prob. con sconto "
       "| prob. di battere lo SPY | anni non positivi | beta | Sharpe senza costi | costo (punti base al giorno) |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
sh = d["sharpe"]
q = sh.quantile([0, .1, .25, .5, .75, .9, 1]).round(2).tolist()
L, a = [], None
a = L.append
a("# Prova 22: dati che i prezzi non hanno, risultati (12 dicembre 2026)\n")
a("## Riepilogo")
a(f"* **Candidate: {len(cand)}.** Esito secondo l'esame scritto prima: **{'promettente per: ' + ', '.join(cand.index) if len(cand) else 'non promettente'}** "
  f"({len(d)} varianti calcolate su 108, fallite {len(o['falliti'])}).")
a(f"* Sharpe netti: minimo {q[0]}, 25% {q[2]}, mediana {q[3]}, 75% {q[4]}, massimo {q[6]} ({d.index[0]}); positivi {int((sh > 0).sum())} su {len(sh)}; "
  f"positivi senza costi {int((d['sharpe_senza_costi'] > 0).sum())}. Soglia dello sconto (N = 108, V di tutte): Sharpe annuo circa {o['soglia_sharpe_ufficiale']:.2f}.")
a(f"* Quota di azioni-giorno dell'universo con CIK e dati SEC: **{cop['quota_azioni_giorno_con_cik'] * 100:.1f}%**"
  f"{' (SOTTO IL 70%: limite grave)' if cop['quota_azioni_giorno_con_cik'] < 0.70 else ''}. Azioni con almeno un comunicato 2.02: {cop['azioni_con_almeno_un_202']}.")
a("* Non ho giudicato la credibilità.\n")
a("## La prova come è scritta e scala di tempo")
a("Regole: `stock/ricerca/prova_022/REGOLE.md` (commit e665a82, non modificate). Segnali con documenti pubblici SEC (date dei comunicati degli utili, EPS, "
  "bilanci, azioni, riacquisti) e vendite allo scoperto FINRA (2018-2024), sulle 500 azioni più scambiate del mese prima (Alpaca 2016-2024), come la prova 18: "
  "quota 10% o 20%, copertura «pari» o «spy», tenuta 21 e 63 giorni (FINRA 10 e 21), costi 0,02% (primi 100) o 0,05%, tassa SEC 0,00206%, prestito 3%. "
  "Premio prima degli utili: 4 varianti, nessuna classifica. Scala di tempo: giorni di borsa, 252 l'anno. Esame: `prova_001/esame.py` più il conto delle prove "
  "di `prova_018/conto.py` con N = 108.\n")
a("## Implementazione")
a("* `scarica_sec.py` e `scarica_finra.py` (scaricamento con ripresa; EDGAR a 2 richieste al secondo, intestazione `ricerca-azioni/1.0`; dati in "
  "`stock/ricerca/dati/p22_sec/` e `p22_finra/`, ignorati da git), `segnali22.py` (i segnali, con il controllo a campione della data di deposito), `prova.py` "
  "(la prova, usa il motore della prova 18 senza toccarlo; la gamba SPY è una funzione in `prova.py` con la stessa contabilità), `scrivi.py` (questo rapporto), "
  "`test_prova22.py` (6 test: giorno di reazione, valore mai prima del deposito, scadenza, quarto trimestre, flussi, SUE).")
a("* Commit di partenza: vedi `varianti.csv`; il codice della prova non è ancora committato. Seme 18 (parità spezzate), nessun'altra casualità.\n")
a("## Varianti provate")
a(f"* Totale **{int(o['n_varianti'])}** su 108, fallite {len(o['falliti'])}. Elenco: `griglia.py` (16 EAR, 16 SUE, 24 bilanci, 16 riacquisti ed emissioni, 24 FINRA, 8 combinazione, "
  "4 premio). Registro in sola aggiunta: `stock/ricerca/prova_022/varianti.csv`. Serie giornaliere: `risultati/serie_nette.csv.gz`.\n")
a("## Risultati")
a("Tutte le varianti ordinate per Sharpe netto (252 giorni l'anno; «prob. con sconto»: N = 108, V di tutti gli Sharpe).\n")
a(INT)
for vn, m in d.iterrows():
    a(riga(vn, m))
a("")
a("### Per segnale (media e massimo degli Sharpe netti delle sue varianti)")
a("| segnale | varianti | media | massimo | minimo |\n|---|---|---|---|---|")
for s, g in d.groupby("sig"):
    a(f"| {s} | {len(g)} | {g['sharpe'].mean():.2f} | {g['sharpe'].max():.2f} | {g['sharpe'].min():.2f} |")
a("")
a("### Le prime 10 per Sharpe netto")
a(INT)
for vn, m in d.head(10).iterrows():
    a(riga(vn, m))
a("")
a(f"Conto accanto, non ufficiale: miglior probabilità con sconto N = {int(o['n_varianti'])}: {d['p_sconto_n'].max():.3f}; con le famiglie ({o['gruppi']} gruppi per "
  f"correlazione, V simmetrica su {len(o['v_gruppi'])}): {d['p_famiglie'].max():.3f}.\n")
a("### Candidate")
a("Nessuna." if not len(cand) else "\n".join(f"* {v}" for v in cand.index))
a("")
a("## Variante migliore e sua sensibilità alle varianti vicine")
b = d.iloc[0]
a(f"Migliore per Sharpe netto: **{d.index[0]}**: Sharpe {b['sharpe']:.2f}, rendimento annuo composto {b['annuo_composto'] * 100:.1f}%, discesa più grande "
  f"{b['discesa_max'] * 100:.0f}%, t robusto {b['t_robusto']:.2f}, anni non positivi {b['anni_non_positivi']}, beta {b['beta']:+.2f}, costo {b['costo_bp_giorno']:.2f} punti base al giorno, "
  f"Sharpe senza costi {b['sharpe_senza_costi']:.2f}. Le vicine (stesso segnale, altri parametri):\n")
a(INT)
for vn, m in d[d["sig"] == b["sig"]].iterrows():
    a(riga(vn, m))
a("")
a("## Copertura dei dati")
for k, v in cop.items():
    if k.startswith("segnale"):
        a(f"* quota di azioni-giorno ammesse con {k[8:]}: {v * 100:.1f}%")
a(f"* Comunicati con voce 2.02 per azione e anno (media sulle azioni con dati SEC): {cop['comunicati_202_per_azione_e_anno']}")
a(f"* Quota di titoli FINRA abbinati: vedi «Anomalie».")
a(f"* Giorni senza posizione: nella tabella (colonna «giorni senza posizione»).\n")
a("## Anomalie e possibili errori di motore o dati\n(riempito a mano dopo il calcolo, sotto)\n")
a("## Varianti non previste che proporrei (non eseguite)\n(sotto)\n")
a("## Domande aperte\n(sotto)\n")
(QUI / "RISULTATI.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print(len(L), "righe scritte")
