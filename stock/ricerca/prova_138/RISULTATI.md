# Prova 138: la fine del blocco delle vendite (180 giorni dalla quotazione), risultati del 22 dicembre 2026

## Riepilogo
* **Nessuna delle 6 varianti passa l'esame. Nessuna passa il criterio del proprietario** (rendere più dello SPY con discesa non peggiore).
* La versione fissata per il periodo chiuso, **V1, fallisce** (+0,5% l'anno contro +14,7% dello SPY). Il periodo chiuso (2025-2026) **non è stato aperto**.
* La più vicina è V3 (venduto allo scoperto nei 20 giorni **prima** della scadenza): +13,7% l'anno, discesa -22,4%, contro SPY +14,7% e -33,8%.
  Manca il rendimento di 1 punto; l'esame la boccia per tre anni non positivi oltre i contanti (2020, 2023, 2024).

## La prova come è scritta e scala di tempo
«E = primo giorno di borsa da 180 giorni dopo il debutto. Ogni evento 5% del conto venduto allo scoperto, al massimo 20 insieme, coperto con IWM
lungo per lo stesso valore. Prestito 3% base, controlli 10% e 30%.» Varianti: V1 E-5 → E+10; V2 E-1 → E+3; V3 E-20 → E; V4 come V1 solo i titoli
saliti dalla prima chiusura; V5 SPY 100% più V1; V6 SPY 100% più V4. Giornaliero, ordini alle chiusure, giudizio 2017-2024 (2012 sedute).

## Implementazione
`scarica.py`, `completa.py` (dati), `prova.py` (conti, controlli, correlazioni), `verifiche_prova138.py` (11 verifiche, passano). Letture scelte in
`AMBIGUITA.md` (31 punti, chiuse prima di ogni rendimento). Controllo dei dati in `VERIFICA.md`. Commit al momento del calcolo: 8b79c93 (i file
della prova non sono committati). Seme 138.

## Varianti provate
6 varianti (`varianti.csv`, un solo giro di calcolo, nessuna fallita per errore). Nello stesso registro, dichiarate prima: 30 righe «accanto»
(prestito 10% e 30%, debito compensato, solo prestabili oggi, senza il filtro del volume del primo giorno) e 1 riga del controllo a caso.

## Risultati (2017-2024)
SPY negli stessi giorni: +14,66% l'anno, discesa -33,8%, Sharpe oltre i contanti 0,73.

| V | eventi | netto per evento | costo per evento | conto l'anno | discesa | Sharpe oltre contanti | t robusto | prob. batte SPY | beta | esame | criterio |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | 505 | -0,37% | 0,32% | +0,47% | -26,9% | -0,18 | -0,53 | 0,00 | -0,02 | no | no |
| V2 | 512 | -1,09% | 0,19% | -1,48% | -25,8% | -0,94 | -2,28 | 0,00 | -0,01 | no | no |
| V3 | 495 | +3,72% | 0,38% | +13,66% | -22,4% | 1,05 | 3,01 | 0,82 | -0,02 | no | no |
| V4 | 269 | +0,75% | 0,32% | +3,27% | -13,6% | 0,23 | 0,66 | 0,07 | 0,00 | no | no |
| V5 | 443 | -0,02% | 0,32% | +13,04% | -36,7% | 0,63 | 1,87 | 0,38 | 0,98 | no | no |
| V6 | 260 | +0,85% | 0,32% | +15,28% | -36,5% | 0,74 | 2,21 | 0,51 | 1,00 | no | no |

«Netto per evento» è titolo più IWM meno costi e prestito, sul valore venduto. V6 rende più dello SPY ma scende di più (-36,5% contro -33,8%).

### Anni (rendimento sul conto, %)
| | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| V1 | -0,3 | 4,5 | 7,9 | 4,2 | -2,8 | -12,0 | 7,0 | -3,2 |
| V2 | 4,1 | 0,3 | -2,3 | 1,5 | -15,0 | -7,0 | 6,4 | 1,9 |
| V3 | 4,8 | 17,7 | 8,8 | -4,8 | 78,8 | 16,3 | 1,8 | 2,7 |
| V4 | 2,3 | 3,1 | 10,1 | 6,7 | -2,5 | 1,1 | 7,1 | -1,2 |
| V5 | 19,0 | -3,7 | 37,4 | 18,6 | 32,5 | -27,2 | 28,4 | 15,0 |
| V6 | 22,5 | -4,6 | 40,7 | 24,1 | 25,0 | -19,2 | 28,6 | 17,4 |
| SPY | 21,7 | -5,0 | 31,1 | 18,5 | 28,6 | -18,2 | 26,2 | 24,9 |

* Nei 78 giorni con lo SPY sotto -2% (media -3,11%): V1 -0,02%, V2 +0,04%, V3 -0,06%, V4 -0,04%, V5 -3,14%, V6 -3,17%.
* Margine: nessuna chiusura forzata, conto mai azzerato. Somma di lunghi e corti al massimo 2,0 volte. Posti pieni: V1 6 eventi saltati, V3 16.
  In V5 il tetto di 2 volte salta 69 eventi. Debito in V5 e V6: 15,6% e 9,7% del conto di partenza in interessi; con il debito compensato dal
  ricavato dei corti (solo informazione) V5 +14,3%, V6 +16,0%.

### Controllo a caso (solo V1, 1.000 giri, stesse società, giorno finto fra il 60° e il 400°)
V1 non è meglio di una data a caso: conto l'anno mediano del caso +2,0% (5°-95° percentile da -1,8% a +5,6%), V1 +0,47% (25° percentile);
rendimento lordo per evento del caso +0,48% (da -0,69% a +1,64%), V1 -0,05% (23° percentile). **Alla scadenza e subito dopo non si vede il calo atteso.**

## Variante migliore e sensibilità
V3 (E-20 → E). Non è la versione fissata e le vicine sono deboli (V1 circa zero, V2 negativa): il calo, se c'è, arriva tutto prima della scadenza.
* **Un anno fa quasi metà del risultato**: senza il 2021 il conto di V3 fa circa +6,5% l'anno (SPY senza 2021: +12,8%). Netto per evento senza il 2021:
  +1,65% contro +3,72%. Senza i 10 eventi migliori: +2,85%.
* **Prestito**: 10% → +11,8% (discesa -23,0%); 30% → +6,4% (Sharpe 0,43). I titoli al blocco sono spesso cari da prendere in prestito: non è verificabile.
* Solo i titoli prestabili oggi (guarda avanti, solo informazione): V3 +11,2%, V1 -1,0%. 198 eventi di V1 su 505 oggi non sono prestabili.
* Senza il filtro del volume del primo giorno: V3 +12,6%, V1 +0,37%.
* Controllo a caso non fatto su V3 (non previsto).

## Correlazione con le promosse (rendimenti giornalieri 2017-2024, `risultati/correlazioni.csv`)
V1-V4: fra -0,10 e +0,02 con tutte (13, 20, 50, 56, 88, 96, 116). V5 e V6 sono in pratica lo SPY: 0,87-0,90 con la 116, 0,74-0,78 con la 56,
0,59-0,62 con la 50 e la 96, 0,46-0,48 con la 20, circa 0 con la 13 e la 88.

## Anomalie e possibili errori nei dati
1. **Controllo dei 50 casi al limite**: 40 quotazioni vere su 50 (80%, soglia 80%). Restano scorpori, ritorni dal fallimento, fusioni con società
   veicolo, nuove capogruppo e società già quotate altrove. In V3 la perdita peggiore (-129% su un evento) è Score Media, già quotata in Canada;
   la seconda è Nuvei, stesso caso.
2. **Elenco di Alpaca incompleto** (trappola 47): cercati anche tutti i simboli di 1-4 lettere; quelli di 5 lettere fuori elenco no.
3. **Errore nel mio filtro sui nomi**, trovato e corretto prima di ogni rendimento (toglieva UiPath, American Vanguard e simili).
4. 500 serie doppie (stesso titolo sotto due simboli) tolte.
5. Controllo con Yahoo dei 25 giorni sospetti nelle finestre: 15 confermati, 10 senza serie su Yahoo (società uscite), nessuna correzione.
6. Solo 10 eventi nel 2023 (poche quotazioni sopra i filtri fra metà 2022 e metà 2023).
7. Qualche caso non è una società ordinaria in senso stretto (Corporate Capital Trust, una società di credito quotata come fondo).
8. La scadenza vera del blocco (documenti SEC) non è nota: 180 giorni sono un'approssimazione, errore dichiarato nelle regole.
Nessun errore di contabilità trovato dopo aver visto i numeri; `varianti.csv` non ha righe rifatte.

## Varianti non previste che proporrei (non eseguite)
* V3 con il suo controllo a date a caso, come prova nuova scritta prima: senza, non si sa se il +3,7% per evento viene dalla scadenza o dal fatto che
  le quotazioni recenti dopo 4-5 mesi scendono comunque.

## Domande aperte
1. V3 manca lo SPY di 1 punto ma dipende dal 2021 e dal costo del prestito: vale una prova nuova con regole scritte prima, sapendo che il periodo
   2017-2024 è già visto e che resterebbe solo il 2025-2026 per confermarla?
2. Esiste una fonte gratuita che dica, salvata nel suo giorno, quali titoli erano prestabili e a che prezzo? Senza, nessun corto su quotazioni
   recenti è verificabile.
3. Esiste un elenco delle quotazioni vere (con la data del collocamento) raggiungibile? SEC è bloccata e il calendario di Nasdaq non risponde.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`, punti 1-31.
