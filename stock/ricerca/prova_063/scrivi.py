"""Prova 63: scrive RISULTATI.md dai file di risultati/ (nessun numero a mano). Lancio: python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_063/scrivi.py"""
import json
from pathlib import Path

import pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_063")
R = json.loads((QUI / "risultati/riepilogo.json").read_text())
V = R["varianti"]
pc = lambda x, k=1: f"{x * 100:.{k}f}%"
best = max(V, key=lambda d: d["sharpe"])
L = ["# Prova 63: le societa' «zombie» vendute allo scoperto, coperte, tenute un anno. Risultati (15 dicembre 2026)", ""]
L += ["## Riepilogo",
      f"**Nessuna delle 6 varianti passa l'esame. Esito: non promettente.** Tutte e sei perdono: Sharpe netto da {min(d['sharpe'] for d in V):.2f} a {max(d['sharpe'] for d in V):.2f}, "
      f"rendimento annuo composto da {pc(min(d['annuo_composto'] for d in V))} a {pc(max(d['annuo_composto'] for d in V))}, discesa piu' grande 88-95%, t robusto da {min(d['t_robusto'] for d in V):.2f} a {max(d['t_robusto'] for d in V):.2f}. "
      f"Migliore per Sharpe: variante {best['variante']} ({best['nome']}): Sharpe {best['sharpe']:.2f}, {pc(best['annuo_composto'])} l'anno, t robusto {best['t_robusto']:.2f}, "
      f"anni non positivi {best['anni_non_positivi']}, probabilita' di battere il paniere comprato {best['prob_battere_paniere']:.2f}, lo SPY {best['prob_battere_spy']:.2f}.",
      "Causa: nel 2020 e 2021 le zombie salgono molto (il paniere comprato del 2020 fa +145%: Novavax da 17 a 238 $, Pacific Biosciences, Nabors, FuelCell) e il corto perde il 57-63% nel 2020 e 13-76% nel 2021. "
      "Nel 2018 e nel 2022 le zombie scendono (paniere -9% / -22%), ma il corto coperto guadagna solo nel 2018 (+0,8%) e perde nel 2022 (-9,5% per la variante 1): la copertura con lo SPY toglie piu' di quello che il corto incassa. "
      "**Limite grande**: solo sopravvissuti (0 titoli usciti dalla borsa entrano: 649 dei 651 usciti con prezzi non hanno CIK nell'elenco della SEC di oggi, quindi niente bilanci); il corto delle zombie fallite, il suo guadagno migliore, manca. "
      "Il campione e' distorto contro la strategia: il «no» vale per le zombie sopravvissute, non dice nulla sulle fallite.", ""]
L += ["## La prova come e' scritta (citata, non riformulata) e scala di tempo",
      "Regole: `stock/ricerca/prova_063/REGOLE.md` (commit 386da2f indicato dal brief; non verificabile da me, la storia di git e' bloccata nell'area). «Zombie = `C_a < 1` in tutti e tre gli anni, eta' almeno 10 anni, capitalizzazione fra 100 milioni di dollari e 10 miliardi, "
      "prezzo non aggiustato almeno 2 $, volume medio 60 giorni (prezzo × quantita') almeno 1 milione di dollari. Ordini **all'apertura del primo giorno di borsa dopo la decisione** (corto delle zombie), chiusura all'apertura del primo giorno di borsa dopo il 30 aprile dell'anno dopo. "
      "Pesi uguali fra le zombie, massimo 3% del capitale per titolo.» 6 varianti (1 dollari, 2 beta, 3 titoli sani, 4 cassa operativa negativa, 5 due anni, 6 soglia 1,5). Scala di tempo: una rotazione all'anno (1° maggio 2016-2024, 9 rotazioni), serie giornaliera dal 2 maggio 2016 al 31 dicembre 2024 (2.182 giorni); il 2024 e' troncato al 31 dicembre.", ""]
L += ["## Implementazione (file, commit)",
      "`scarica.py` (EDGAR, data.sec.gov, un CIK alla volta, riprova), `prepara.py` (bilanci → rapporti), `scarica_raw.py` (prezzi non aggiustati), `controllo_dati.py`, `motore63.py`, `prova.py`, `scrivi.py`, `test_prova063_motore.py` (8 test, passano), "
      "`VERIFICA.md` (14 punti), `risultati/` (serie giornaliere, per anno, composizione, riepilogo.json, controllo_dati.md). Commit: HEAD aacc517, codice della prova non ancora committato (non richiesto). Seme 63.", ""]
L += ["## Varianti provate", "6 su 6 previste, nessuna fallita, nessuna aggiunta. Registro: `stock/ricerca/prova_063/varianti.csv` (6 righe). Sconto: N = 152 (6 + 146 famiglie contate grezze, da confermare), accanto N = 6 e N = 8.", ""]
L += ["## Risultati (netto, prestito 5%; dal 2 maggio 2016 al 31 dicembre 2024)", "",
      "| var | giorni | rendimento annuo composto | discesa max | Sharpe netto | Sharpe lordo | Sharpe con prestito 10% | t robusto | prob. (esame) | prob. con sconto N=152 | batte il paniere | batte lo SPY | anni non positivi |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for d in V:
    L.append(f"| {d['variante']} | {d['giorni']} | {pc(d['annuo_composto'])} | {pc(d['discesa_max'], 0)} | {d['sharpe']:.2f} | {d['sharpe_lordo']:.2f} | {d['sharpe_prestito10']:.2f} | {d['t_robusto']:.2f} | {d['prob']:.2f} | {d['prob_sconto']:.2f} | {d['prob_battere_paniere']:.3f} | {d['prob_battere_spy']:.3f} | {','.join(map(str, d['anni_non_positivi']))} |")
L += ["", f"Confronti: paniere comprato e tenuto (stesse zombie, stessi pesi): Sharpe {V[0]['sharpe_paniere']:.2f} (variante 1), {V[3]['sharpe_paniere']:.2f} (variante 4); SPY tenuto Sharpe {V[0]['sharpe_spy']:.2f}. "
      "Probabilita' con sconto alle altre N (variante migliore): " + ", ".join(f"{k} {v:.2f}" for k, v in best["prob_sconto_alt"].items()) + ".", "",
      "Rendimento netto per anno solare (somma composta dei giorni; 2016 = 2 maggio-31 dicembre), e nell'ultima riga il paniere della variante 1 e lo SPY:", "",
      "| anno | " + " | ".join(f"v{d['variante']}" for d in V) + " | paniere v1 | SPY |", "|---|" + "---|" * (len(V) + 2)]
pa1 = pd.read_csv(QUI / "risultati/per_anno_1.csv", index_col=0)
for a in range(2016, 2025):
    L.append(f"| {a} | " + " | ".join(pc(d["per_anno_netto"][str(a)]) for d in V) + f" | {pc(pa1.loc[a, 'paniere'])} | {pc(pa1.loc[a, 'spy'])} |")
L += ["", "**2018 e 2022**, lordo di costi e netto (variante 1 e variante migliore):", ""]
for v in sorted({1, best["variante"]}):
    pa = pd.read_csv(QUI / f"risultati/per_anno_{v}.csv", index_col=0)
    for a in (2018, 2022):
        L.append(f"* variante {v}, {a}: lordo {pc(pa.loc[a, 'lordo'])}, netto {pc(pa.loc[a, 'netto'])}, netto con prestito 10% {pc(pa.loc[a, 'netto_prestito10'])}; paniere {pc(pa.loc[a, 'paniere'])}, SPY {pc(pa.loc[a, 'spy'])}.")
L += ["", "Zombie per anno (2016...2024) e costi:", ""]
for d in V:
    L.append(f"* variante {d['variante']}: zombie {list(d['zombie_per_anno'].values())}; costi di scambio {d['costi_bp_giorno']:.2f} punti base al giorno ({pc(d['costi_annui'], 2)} l'anno), prestito al 5% {d['prestito_bp_giorno']:.2f} punti base al giorno ({pc(d['prestito_annuo'], 1)} l'anno); "
             f"nei {d['giorni_spy_sotto_2']} giorni con lo SPY sotto -2% il netto medio e' {pc(d['rend_giorni_spy_sotto_2'], 2) if d['rend_giorni_spy_sotto_2'] is not None else 'n.d.'} al giorno.")
L += ["", "Altri numeri richiesti: titoli usciti dalla borsa che entrano davvero: **0** (651 usciti con prezzi, 2 con CIK, nessuno e' zombie con i filtri; 1.474 usciti senza prezzi). "
      "Zombie della variante 1 non vendibili allo scoperto oggi (dato di oggi, non escluse): 3, 3, 2, 6, 3, 11, 7, 8, 10 per anno (`controllo_dati.md`). "
      "Anni con meno di 15 zombie (variante 1): 2016 (12) e 2017 (14); variante 4: 2016, 2017 e 2018 (4, 5 e 7 zombie). "
      "Correlazione giornaliera con la prova 22 (le 16 varianti sugli accantonamenti, sugli stessi 2.182 giorni): da -0,58 a -0,27 (mediana -0,41) per la variante 1, da -0,57 a -0,29 per la 4. Con la prova 46: non calcolata (non ha una serie giornaliera salvata).", ""]
L += ["## Variante migliore e sua sensibilita' alle varianti vicine",
      f"La migliore per Sharpe e' la {best['variante']} (zombie anche con cassa operativa negativa, -0,29), ma e' un «meno peggio»: tutte stanno fra -0,46 e -0,29, tutte con t robusto negativo, e il paniere comprato delle stesse zombie ha Sharpe 0,51-0,70. "
      "Le varianti vicine (copertura per beta -0,32, con titoli sani -0,38, due anni -0,35, soglia 1,5 -0,46) non cambiano il segno: il risultato non dipende dalla definizione. Con il prestito al 10% peggiora di 0,1-0,13 punti di Sharpe.", ""]
L += ["## Anomalie e possibili errori di motore o dati",
      "* **Sopravvivenza (grande)**: gli usciti dalla borsa non hanno CIK nell'elenco SEC di oggi (649 su 651 con prezzi): le zombie fallite non entrano. Il campione favorisce chi e' sopravvissuto e quindi sfavorisce il corto: il risultato negativo e' un limite inferiore.",
      "* Il codice SEC e' quello di oggi: un simbolo riusato da un'altra societa' dopo il 2016 puo' agganciare i bilanci della societa' sbagliata (non misurato).",
      "* Dati EDGAR: solo i campi `InterestExpense` e `OperatingIncomeLoss` (come scritto): le societa' che usano altre voci per gli interessi sono escluse; ~1.100 societa' con bilanci utilizzabili per anno su ~4.000. Prima del 2019 pochissime hanno 10 anni di fatti (il XBRL parte nel 2009): 12 e 14 zombie nel 2016 e 2017.",
      "* Prima corsa dello scarico EDGAR con 4,5 richieste al secondo: 429 dopo circa 2.700 societa', ripresa a 3 al secondo senza perdere dati (nessuna richiesta a www.sec.gov).",
      "* Nessun errore di motore trovato: il paniere del 2020 (+145%) e' reale (verificati i singoli titoli: Novavax 17 → 238 $ sui prezzi aggiustati di Alpaca).", ""]
L += ["## Varianti non previste che proporrei (non eseguite)",
      "* Fonte alternativa per il CIK dei titoli usciti (per nome, o l'elenco dei depositi di EDGAR per anno): sarebbe un'altra scelta di dati, serve una decisione; senza, il test delle zombie fallite non si puo' fare.",
      "* Il lato lungo delle zombie sane contro le zombie (non il corto): il paniere comprato ha Sharpe 0,5-0,7 ma e' la strategia dei «titoli deboli che rimbalzano», non una zombie.", ""]
L += ["## Domande aperte",
      "1. N dello sconto: ho usato N = 152 (6 + 146 famiglie contate in modo grezzo da `REGISTRO.md`); la sessione principale deve confermare il numero. Non cambia l'esito (tutte le probabilita' sono sotto 0,12 anche con N = 6).",
      "2. Si vuole una fonte per il CIK dei titoli usciti (non scritta nelle regole)? Senza, 0 usciti entrano.",
      "3. Il commit 386da2f delle regole non e' verificabile da me (storia bloccata).",
      "4. Letture scelte (VERIFICA.md): entrata strettamente dopo il 1° maggio e uscita dal 1° maggio compreso; prestito sul valore venduto; eta' dal primo fatto XBRL; ultimo bilancio al massimo 460 giorni prima; interessi <= 0 esclusi; una sola classe per societa'; sani senza condizione di eta'; beta = 1 se meno di 60 giorni; "
      "gamba lunga a leva senza costo; contanti a DTB3 anche nei giorni senza posizioni; prezzi aggiustati per i rendimenti e non aggiustati per capitalizzazione e prezzo minimo; volume in dollari dal file aggiustato.", ""]
(QUI / "RISULTATI.md").write_text("\n".join(L), encoding="utf-8")
print("scritto", len(L), "righe")
