# Prova 115: aste del Tesoro americano, fondi su titoli di Stato (regole commit 06ea4c7; scarico del 19/12/2026; codice non committato)
**Cosa può sbagliare**: (1) i costi (0,14% a giro) sono più grandi dell'effetto: senza costi la V1 fa già Sharpe -0,46; (2) Yahoo e non Alpaca per i prezzi (ordine del brief); (3) le posizioni dei grandi operatori sono i dati di oggi (corretti dopo l'uscita), non quelli del giorno; (4) V5 usa un pezzo unito di due serie (vedi scelte); (5) il conto dei corti e il netto fra finestre opposte (V2) sono scelte mie.
**Esito: non promettente.** Nessuna delle 5 candidate passa l'esame. Giudizio 2016-2024, oltre i contanti, costi pieni a mercato. SPY tenuto: Sharpe 0,73.
| Var | Finestre | Sharpe | t robusto | Anni non positivi | Annuo composto | Discesa | Esito |
|---|---|---|---|---|---|---|---|
| V1 dopo, tutte | 706 | -1,72 | -5,94 | tutti e 9 | -10,8% | -65% | no |
| V2 prima e dopo | 1412 | -2,16 | -6,72 | tutti e 9 | -13,3% | -73% | no |
| V3 solo lunghe | 274 | -1,24 | -4,28 | tutti e 9 | -8,2% | -55% | no |
| V4 lunghe, asta debole | 131 | -1,11 | -3,64 | tutti e 9 | -4,8% | -36% | no |
| V5 inventario operatori | 175 | +0,09 | +0,27 | 2017, 2021 (nessuna posizione), 2023, 2024 | +0,3% | -16% | no |
| V6 date spostate +10 | 272 | -0,86 | -2,79 | 7 su 9 | -5,9% | -48% | controllo |
| V7 a caso (200) | 274 | -1,01 (media serie) | -3,24 | 8 su 9 | -3,9% | -32% | controllo |
**Controlli**: V3 (-1,24) è sotto il 95° percentile di V7 (-0,13): anzi sotto tutte le 200 estrazioni. V6 (-0,86) è più alta della V3, non «circa zero» né molto più bassa. Lordo per asta lunga (chiusura t a t+3): -12,6 punti base contro 14 richiesti; per durata (dopo/prima, bp): 2a +5/+2, 3a +2/-3, 5a +12/-1, 7a +13/+1, 10a -1/-17, 20a -32/-30, 30a -14/-16 (`risultati/lordo_per_asta.csv`). V5: 177 settimane accese (soglia 10 superata).
**Accanto (senza giudicare)**: beta verso SPY tra -0,04 e 0 (V5 -0,01); V1 giorni in posizione 1229 su 2264, 78 giri l'anno; V2 solo la parte «prima» Sharpe -1,05; metà costi (limite): V1 -1,19, V2 -1,33, V3 -0,98, V4 -0,91, V5 +0,14; 2016-2019 contro 2020-2024: V3 -1,24/-1,36, V5 +0,85/-0,26; rendimento oltre i contanti per anno in `risultati/riepilogo.json`; il 2020 e il 2022 sono negativi in V1-V4 (2022: V3 -28%); V5 2022 +0,3%. Sharpe SPY sugli stessi giorni in posizione: V1 0,95, V2 0,65, V3 0,66, V4 -0,11, V5 1,39. Probabilità non fortuna: 0,00 per V1-V4, 0,61 per V5 (battere lo SPY 0,02); con N = 5 dalle nostre 5 candidate: V5 0,00 (le versioni con le prove vicine e N = tutte non si possono fare senza leggere i risultati di altre prove: le calcola la sessione principale).
**Aste Note e Bond a tasso fisso non TIPS (senza Bill e tasso variabile) per anno**: 2016: 72, 2017: 72, 2018: 72, 2019: 73, 2020: 80, 2021: 85, 2022: 84, 2023: 84, 2024: 84 (più 6 a dicembre 2015 solo per la media delle 8).
**File**: `scarica.py`, `prova.py`, `test_prova115_regole.py` (8 test passano), `varianti.csv` (7 righe), `risultati/serie_V1..V7.csv` (V7 = media delle 200 estrazioni), `v7_estrazioni.csv`, `lordo_per_asta.csv`, `riepilogo.json`; dati in `dati/` (data scarico 20261219).

## Scelte minori fatte (letture delle regole)
1. **Uscita delle posizioni (verificato)**: la New York Fed scrive «aggiornato il giovedì alle 16:15 circa con i dati della settimana precedente»; l'ultimo mercoledì in archivio il 19/12 è il 9/12. Quindi i dati del mercoledì W escono il giovedì W+8 giorni, ordine all'apertura del venerdì W+9 (primo giorno di borsa dal venerdì); vendita 5 giorni di borsa dopo, all'apertura.
2. Fascia oltre 11 anni: le chiavi `G11L21` e `G21` esistono solo dal 5/1/2022; prima uso `G11` (stessa fascia, fino al 29/12/2021); passaggio continuo (85.300 poi 77.659 milioni sul totale). z con deviazione a n-1 sulle 52 settimane precedenti.
3. Solo aste a tasso fisso: filtro su `floating_rate` e `inflation_index_security` = No (senza, entrano TIPS e variabili). Tutte le aste chiudono entro le 13:00 (campo `closing_time_comp`: 11:30 o 13:00). Riaperture assegnate alla durata nominale più vicina (9 anni 10 mesi = 10).
4. Pezzi di giornata (notte e giorno) per ordini alla chiusura e all'apertura; apertura aggiustata = Open × Adj Close / Close (Yahoo, senza ritocchi).
5. Peso = 100% diviso i fondi con posizione in quel pezzo; più finestre dello stesso verso si uniscono, di verso opposto si compensano (V2); ribilanciamento quando cambia il numero di fondi, con costi sul movimento.
6. Contanti: la parte non lunga guadagna il tasso dei contanti (DTB3 di casa) di notte; il corto paga il prestito 3%/252 per notte di borsa; il ricavo del corto non rende. Margine controllato alla chiusura (30% corti, 25% lunghi): mai scattato sui dati veri (0 chiusure forzate).
7. Finestre solo intere dentro il 4/1/2016 - 31/12/2024 (scartate le altre). V7: stesso fondo di ogni finestra V3, giorno a caso senza asta, 200 estrazioni (seme 115). Il costo medio per finestra in `riepilogo.json` è approssimato.
8. Prima esecuzione = unica registrata; dopo ho corretto solo il caso del conto a zero (0/0 nel rendimento), che non è mai capitato sui dati veri.
