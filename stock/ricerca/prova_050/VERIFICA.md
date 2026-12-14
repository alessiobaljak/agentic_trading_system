# Prova 50: verifica delle regole prima del calcolo (14 dicembre 2026)

Regole lette: `REGOLE.md` (11 varianti: A1-A6, B1-B5). Non ho potuto controllare con `git log` che le regole siano committate (il blocco dell'area sulla storia di git lo vieta);
`git status` non mostra modifiche alla cartella e mi fido del commit 5727c66 scritto nel brief.
Dati scaricati con `scarica.py` (cdn.cboe.com, rinvio 307 seguito, risposta 200), tagliati al 31/12/2024 prima di salvare (`dati/p50_*`). Controllo dei dati fatto
solo su buchi, doppioni e valori impossibili, prima di calcolare i rendimenti delle varianti.
Codice riusato senza modifiche: `prova_036/prova.py` (voti e V1 per la correlazione di B3, `p_con`), `prova_001/esame.py`, `prova_018/conto.py`, `vault.py`.

## Controllo dei dati (sulle date dello SPY 2006-2024)
* Tutte e 11 le serie Cboe e il rapporto put/call scaricati, fine 31/12/2024. Nessun valore mancante nelle colonne. Il rapporto put/call (equitypc) va dal 1/11/2006 al 4/10/2019.
* VVIX: il 2006 è sparso (59 giorni dello SPY mancano, valori 71,7 poi 15,7 poi 27,9): si scarta il 2006 come dice la regola; dal 2007 mancano 1 giorno nel 2010 e 1 nel 2013.
* CLL: dal 26/8/2008; mancano 44 giorni dello SPY (21 nel 2013, 8 nel 2014) e ci sono 3 date extra (festivi: 22/11/2018, 25/12/2018, 25/12/2019); dal 2015 al 2019 ogni anno 6-12 giorni con rendimento zero
  (livello fermo): probabile dato non aggiornato. WPUT: 49 giorni con rendimento zero in 19 anni. Sono dati della Cboe: si segnalano, non si correggono.
* SKEW 5 giorni mancanti, COR3M 15, BXM/WPUT/PPUT/CNDR/BFLY 3, PUT e VIX9D nessuno. VIX9D +214% il 5/2/2018 (fatto vero, 13,9 → 59,3).
* Differenza dalla regola: PUT parte dal 1991 (non 1986, in questo file); non serve (si usa dal 2006).
* **PUTW: Yahoo risponde «non trovato» (404) il 14/12/2026**: scarico dal caricatore ufficiale `barre_alpaca` (giornaliere, aggiustate, 24/2/2016 – 31/12/2024). Differenza dalla regola (che dice Yahoo).

## Le letture che scelgo (nessuna cambia varianti, parametri, periodo o soglie)
| # | Ambiguità | Come la chiudo |
|---|---|---|
| 1 | Parte A: scala di tempo e Sharpe | Rendimenti **giornalieri** dell'indice (variazione dei livelli Cboe riportati sulle date dello SPY, ultimo livello noto fino a 5 giorni), Sharpe su 252 giorni (come tutte le prove delle azioni), esame con `esame.py`. Il costo di 0,10% è tolto **nell'ultimo giorno di borsa di ogni mese** (calendario dello SPY), per ogni mese di calendario con almeno un giorno nel periodo (si stampa il numero di mesi). Nessun costo di entrata (come lo SPY di confronto). |
| 2 | Parte A: periodo | Dal primo giorno disponibile nel 2006 fino al 31/12/2024: PUT, CNDR, BFLY dal 3/1/2006; WPUT dal 31/1/2006 (primo dato); BXM dal 22/3/2002 (sua partenza, come scritto); CLL dal 26/8/2008. Lo SPY di confronto sugli stessi giorni. Il 2008 di CLL e il 2002 di BXM sono anni parziali: contano come anni per «ogni anno positivo» (come fa `esame.py`). |
| 3 | A: «premio per unità di rischio, con differenza dei rendimenti mensili» | Condizione ufficiale = quella di `esame.py` (Sharpe più alto dello SPY e probabilità di battere lo SPY ≥ 0,80). Accanto, non ufficiale: differenza dei rendimenti mensili netti (variante meno SPY), media, t semplice e t robusto (Newey-West, 6 ritardi). |
| 4 | B: periodo | Da quando il segnale esiste (252 sedute di storia) fino al 31/12/2024: B1 dal 2008 (VVIX dal 2007), B2 dal 1994 (SKEW dal 1990; lo SPY di Yahoo dal 1993), B3 dal 2012 (VIX9D dal 2011, 252 sedute), B4 dal 2007, B5 2007-2019 (z da novembre 2007; fine 8/10/2019, ultimo segnale 4/10/2019 + ritardo). Accanto, non ufficiale: stessa variante ristretta al 2008-2024 dove i dati ci sono (stessa finestra della 36) — è la stessa variante vista da un'altra data di partenza, non una variante nuova. |
| 5 | Segnali con buchi | Serie portate sulle date dello SPY con ultimo valore noto (fino a 5 giorni), poi z su 252 sedute **che finiscono in t** (media e deviazione n−1, richiesti tutti i 252 valori). z non calcolabile → il giorno non ha posizione e non si valuta (l'inizio sopra). |
| 6 | Posizione e tempi | Come la 36: decisione alla chiusura di t, ordine all'asta di chiusura di t+1, il peso vale dal rendimento di t+2 (`shift(2)`). Costo 1,5 punti base per lato (0,00015) sul valore cambiato, tassa SEC 0,00206% sulle vendite; nessun costo sulla posizione iniziale. |
| 7 | B1/B2/B3 | Fuori se la condizione è vera (z > 1 stretto; VIX9D > VIX stretto), altrimenti SPY. B4/B5: SPY solo se z > 0 stretto, altrimenti fuori. |
| 8 | B5 | Rapporto «P/C Ratio» delle azioni (equitypc); media a 10 giorni su 10 sedute di borsa; z su 252 sedute della media a 10 giorni; SPY se z > 0. |
| 9 | B3 «correlazione dei voti con V1» | Correlazione di Pearson fra il peso di B3 (1 se VIX9D ≤ VIX, 0 altrimenti, a chiusura di t) e il peso di V1 della 36 (media dei 17 voti, `peso_segnale`) sui giorni in comune; accanto anche con V2. Sopra 0,9 → «stessa famiglia» (lo scrivo, non cambia l'esame). |
| 10 | N = 44 e dispersione V | N = 44 = 11 + 33. Le 33 varianti delle prove 34-42 le leggo come quelle con serie giornaliera sullo SPY che hanno un `risultati.json` con gli Sharpe netti: 18 (34) + 2 (36) + 4 (40) + 5 (41) + 4 (42) = 33; le prove 35, 37, 38, 39 non entrano nella dispersione perché non danno 33 numeri con quella forma (e 37-39 sono operazioni su singole azioni). **V ufficiale = dispersione dei 44 Sharpe (33 + 11 miei).** Accanto: V dei soli 11 e N = 100. Come la 36/42 (`p_con`, `conto.sharpe_corretto`). |
| 11 | Condizioni di «passa» | Probabilità con sconto N = 44 ≥ 0,80; t robusto ≥ 3; ogni anno solare con media positiva (secondo `esame.py`; accanto il composto); battere lo SPY con probabilità ≥ 0,80 e Sharpe più alto. Per A, 2008 e 2022 quasi certi negativi: registrato lo stesso. La discesa minore dello SPY non è condizione (non scritta nelle regole). |
| 12 | Accanto | Beta sullo SPY; discesa massima nel 2008 (anno solare) e nel 2020 (anno solare) con quella dello SPY; PUTW meno PUT (rendimento annuo composto, correlazione giornaliera, errore di replica) dal 25/2/2016; correlazione dei rendimenti netti giornalieri con V1, V2 (36) e X1-X4 (40) sui giorni in comune. |
| 13 | Registro | `varianti.csv`, 11 righe (più eventuali righe FALLITA), in sola aggiunta, con impronta dei parametri, commit attuale con avviso «codice non ancora committato», seme 0. |
| 14 | Periodo chiuso | Non si apre. Seme 0 (nessuna casualità). |

Esito: nessuna ambiguità rende la prova ineseguibile. La 10 (da dove la dispersione V) è la sola che potrebbe cambiare l'esito: controllata dopo il calcolo con le letture accanto.

## Aggiunte dopo i primi controlli sul codice (14 dicembre 2026, prima del calcolo ufficiale)
* **PUT**: nel file della Cboe ha una riga al giorno solo dal 3/1/2007 (prima: 1 riga nel 2001, 1 nel 2004): la variante A1 parte dal 2007, non dal 2006 come scrive la regola. Dato assente, non scelta.
* **B3** non usa lo z: parte dal primo giorno di VIX9D (4/1/2011) con ritardo di 2 giorni, non dal 2012 come ho scritto sopra (lettura 4).
* **SKEW** ha un buco di 8 giorni di borsa nel settembre 2000 (oltre i 5 giorni di riporto del valore): lo z riparte da zero. B2 si valuta nell'**ultimo tratto continuo** (da 252 sedute dopo il buco). Lettura mia, scritta prima di vedere i rendimenti di B2 (che non si è calcolata: la prima prova a secco si è fermata su questo buco).
* Parte A: nei buchi dei dati (CLL 2013-2014 soprattutto) il livello resta fermo e il rendimento arriva quando il dato torna (nessun rendimento perso); la parte B riporta il valore al massimo 5 giorni.
* Prova a secco del codice (prima del lancio ufficiale, su file di appoggio fuori dal registro): ha mostrato i rendimenti delle varianti, usati solo per scoprire gli errori sopra; nessun parametro è cambiato dopo averli visti.
* **Errore mio trovato dopo il primo lancio ufficiale** (A1_PUT partiva dal 2006 con livello fermo dal 2004 fino al 3/1/2007, quindi un anno di rendimenti zero): ho fissato la partenza di A1 al 2007 (primo dato giornaliero), ho riportato in `varianti.csv` una riga «ANNULLATE» per le 11 righe del primo lancio (non cancellate) e ricalcolato tutte e 11 (`--riesegui`), perché la dispersione V dello sconto include lo Sharpe di A1. Le altre 10 varianti non cambiano come regole né come parametri.
