# Prova 195: comprare prima dei conti le società che in quel trimestre guadagnano di solito di più. Risultati

Calcolata il 26/12/2026, solo fino al 31/12/2024. Periodo giudicato 2017-2024 (8 anni, 2.012 sedute).

## Riepilogo
**La V0 non passa**: vale solo la condizione 5 su cinque. I 200 rimescolati passano la lettura 0 volte (limite 10, rispettato), ma la V0 **non supera il loro 95° centile**
(17,05% l'anno contro 17,86%; è sopra l'88,5% dei giri). Nessuna versione passa le cinque condizioni. Il periodo chiuso non è stato toccato.

## La prova come è scritta
`REGOLE.md` (con le «Precisazioni» in fondo, che prevalgono). Segnale: «i 20 utili trimestrali da t−23 a t−4 … si mettono in ordine dentro la società (20 = il più alto);
il punteggio è la media del posto dei 5 che sono lo stesso trimestre di t. Servono tutti i 20. "Alto" = sopra l'80° centile dei punteggi degli annunci attesi nei 12 mesi prima».
V0: entrata «chiusura 5 sedute prima della data attesa», uscita «chiusura della prima seduta dopo l'8-K 2.02 vero; senza annuncio, 10 sedute dopo la data attesa».
Ogni titolo 5% del conto, al massimo 20, il resto in SPY. Spese per lato 0,05% titoli, 0,02% SPY, tassa 0,00206% sulle vendite. Scala: un giorno.

## Implementazione
* `dati.py` (universo, annunci attesi, punteggi), `controlli.py` (copertura e controlli 1-3), `prova.py` (conto, esame, rimescolati), `test_prova195.py` (3 test, superati).
* Lettura e condizioni riusate da `prova_190/prova.py` (`valuta`, `per_giorno`), spese e `operazioni` da `prova_190/conto.py`. Il conto è riscritto perché l'uscita cambia da evento a evento.
* Seme 195. Regole pubblicate in 80e68fc0; il codice non è salvato in git (per richiesta). Impronte di regole e codice in `varianti.csv`.
* Dati intermedi in `ricerca/dati/p195/`.

## Controlli, prima dei rendimenti
1. **27 su 30** con l'ordine identico (soglia 27: passa al limite). I 3 altri: RRGB (trimestre di 16 settimane, il rifacimento era troppo stretto: con tolleranza di 31 giorni i 20 valori sono identici),
   PF (i trimestri del 2011 non sono in companyconcept), EIX (companyconcept ha un valore ripresentato nelle note: punteggio 8,8 contro 9,0). `controllo1.csv`.
2. Annunci veri entro 5 sedute dalla data attesa: **88,97%** (34.832 annunci; soglia 80%). Contando come mancati gli attesi senza annuncio: 88,15%.
3. Nessun dato con accettazione dopo la decisione (filtro nel codice, provato da un test) e nessuna decisione o prezzo dal 2025. Conteggi per anno e mese: `copertura.csv`, `conteggi_mesi.csv`.

Copertura (V0, soglie 50% e 100 scelti): nessun anno tolto.

| Anno | Attesi | Con punteggio | Quota | Scelti | di cui già usciti |
|---|---|---|---|---|---|
| 2017 | 4.408 | 3.523 | 80% | 698 | 19 |
| 2018 | 4.553 | 3.625 | 80% | 696 | 31 |
| 2019 | 4.442 | 3.645 | 82% | 684 | 22 |
| 2020 | 4.481 | 3.685 | 82% | 683 | 49 |
| 2021 | 4.228 | 3.489 | 83% | 676 | 38 |
| 2022 | 4.567 | 3.747 | 82% | 693 | 25 |
| 2023 | 4.762 | 3.994 | 84% | 717 | 28 |
| 2024 | 4.765 | 4.101 | 86% | 733 | 24 |

I mesi forti sono gennaio, febbraio, aprile, luglio, ottobre (da 70 a 225 scelti); gli altri 6-22.

### Simbolo riusato e valori assurdi (scritto prima dei rendimenti, `AMBIGUITA.md` punti 13 e 19)
* Tolte 20.681 righe di universo in 30 coppie simbolo-società (COR, AXON, DD, IR, TT, JCI, COHR, WTW...): `simboli_riusati_tolti.csv`.
* Valore di borsa (azioni del bilancio per prezzo): 82 righe fra le scelte sotto 50 milioni, nessuna sopra 3.500 miliardi, 1.823 senza numero di azioni. Sono errori di unità nel bilancio
  (KO, MCD, PCAR, ROP, FLIR...) più una società piccola vera (EDSA). Nessuno scartato.
* Dopo i rendimenti: le operazioni della V0 oltre il 50% sono 4 (CAR 2021 +113%, FOSL 2018 +107%, AAOI 2024 +78%, EAT 2020 +66%).

## Versioni provate: 4 (più 200 giri rimescolati, che non sono versioni)
Registro: `stock/ricerca/prova_195/varianti.csv` (204 righe).

## Risultati, 2017-2024

| | V0 (fissata) | V1 | V2 | V3 | SPY |
|---|---|---|---|---|---|
| Rendimento l'anno | 17,05% | 15,92% | 14,08% | 18,94% | 14,55% |
| Discesa più grande | -38,3% | -36,4% | -43,2% | -35,9% | -33,8% |
| Rendimento l'anno con 0,15% | 13,32% | 9,99% | 12,02% | 16,03% | 14,55% |
| Sharpe oltre i contanti (252) | 0,772 | 0,748 | 0,631 | 0,874 | 0,724 |
| t robusto | 2,21 | 2,15 | 1,82 | 2,60 | |
| Anni sopra lo SPY (su 8) | 5 | 4 | 5 | 6 | |
| Probabilità di battere lo SPY, Sharpe, con sconto | 0,44 | 0,41 | 0,29 | 0,55 | |
| Stessa, serie differenza | 0,58 | 0,49 | 0,28 | 0,81 | |
| In più l'anno / senza il 2020 (punti) | 2,5 / 2,8 | 1,4 / 0,2 | -0,5 / 2,0 | 4,4 / 3,6 | |
| Operazioni (segnali) | 2.599 (5.344) | 4.199 (4.807) | 1.466 (5.387) | 1.980 (2.621) | |
| Durata media, sedute | 7,0 | 2,0 | 19,8 | 6,9 | |
| Capitale in titoli, media | 45% | 21% | 72% | 34% | |
| Giorni con 20 posti pieni | 21% | 4% | 31% | 10% | |
| Condizioni 1-2-3-4-5 | no no no no sì | no no no no no | no no no no no | no sì no no sì | |

Le spese si leggono nelle due righe del rendimento (0,05% e 0,15% per lato).

### Condizioni della V0, una per una
1. Rende più dello SPY con discesa non peggiore: **no** (17,05% contro 14,55%, ma -38,3% contro -33,8%).
2. In più in almeno 6 anni su 8: **no** (5: 2018, 2019, 2020, 2022, 2024).
3. Probabilità almeno 0,80, due numeri: **no** (0,44 e 0,58).
4. Con 0,15% batte lo SPY: **no** (13,32% contro 14,55%).
5. Senza il 2020 resta almeno metà del di più: **sì** (2,8 contro 2,5 punti).

Esame intero accanto: non passa (anni non positivi 2017 e 2022, t robusto 2,21 sotto 3).

### Anno per anno (%)

| Anno | V0 | V1 | V2 | V3 | SPY |
|---|---|---|---|---|---|
| 2017 | -0,1 | 5,5 | 14,6 | 1,3 | 20,9 |
| 2018 | 0,4 | 1,5 | -2,7 | 3,0 | -5,0 |
| 2019 | 32,3 | 27,9 | 35,5 | 40,4 | 31,1 |
| 2020 | 18,6 | 28,3 | 1,2 | 28,4 | 18,5 |
| 2021 | 27,5 | 20,3 | 29,4 | 34,9 | 28,6 |
| 2022 | -8,5 | -15,1 | -8,8 | -11,8 | -18,2 |
| 2023 | 21,3 | 20,4 | 21,4 | 25,6 | 26,2 |
| 2024 | 58,0 | 50,8 | 30,6 | 42,2 | 24,9 |

Dalla tabella annuale: sul solo 2017-2023 la V0 rende circa 12,1% l'anno contro 13,1% dello SPY. Il di più sull'intero periodo viene dal 2024.

### Guadagno per operazione oltre lo SPY (media ed errore, raggruppati per giorno di entrata; punti percentuali)

| | Prima delle spese | Dopo le spese sul titolo | t dopo | Mediana dopo | Vinte |
|---|---|---|---|---|---|
| V0 | 0,31 ± 0,17 | 0,21 ± 0,17 | 1,25 | 0,04 | 50,3% |
| V1 | 0,20 ± 0,10 | 0,10 ± 0,10 | 1,03 | 0,02 | 50,3% |
| V2 | 0,18 ± 0,28 | 0,08 ± 0,28 | 0,29 | 0,05 | 50,3% |
| V3 | 0,47 ± 0,19 | 0,37 ± 0,19 | 1,90 | 0,19 | 51,3% |

V0 per anno (dopo le spese): 2017 -1,10; 2018 +0,41; 2019 +0,09; 2020 +0,21; 2021 -0,15; 2022 +0,81; 2023 -0,15; 2024 +1,46.

### Segnale rimescolato (200 giri, V0)
Lettura 1-5 passata **0 volte**. Rendimento l'anno: minimo 7,3%, mediana 14,3%, media 14,0%, 95° centile 17,9%, massimo 20,9%. V0 17,05%: **sotto il 95° centile** (sopra l'88,5% dei giri).
Condizioni passate dai rimescolati: 1 in 25 giri, 2 in 5, 3 in 0, 4 in 3, 5 in 15.

## Variante migliore e vicine
La V3 (soglia al 90° centile) è la migliore in rendimento e Sharpe, ma non sostituisce la V0 e non passa le condizioni 1, 3 e 4: rende più dello SPY (18,94% contro 14,55%, con 0,15% il 16,03%)
ma con discesa peggiore (-35,9%, con 0,15% -36,0%, contro -33,8%); la probabilità sullo Sharpe è 0,55 (serie differenza 0,81). V1 e V2, che spostano le date, rendono meno della V0.

## Cinque operazioni della V0 rifatte a mano (prezzi dai file, date degli 8-K dai depositi)
| Titolo | Attesa | Entrata (chiusura) | Uscita (chiusura) | 8-K 2.02 | Titolo | SPY | Dopo spese meno SPY |
|---|---|---|---|---|---|---|---|
| DLB | 25/4/2018 | 18/4 60,77 | 25/4 54,75 | 24/4 16:15 | -9,91% | -2,49% | -7,51% |
| COTY | 7/2/2020 | 31/1 10,15 | 5/2 12,05 | 5/2 07:12 | +18,72% | +3,45% | +15,15% |
| ADM | 5/2/2019 | 29/1 34,95 | 6/2 33,10 | 5/2 11:36 | -5,29% | +3,53% | -8,92% |
| FIVE | 21/3/2017 | 14/3 38,32 | 23/3 42,25 | 22/3 16:30 | +10,26% | -0,84% | +10,98% |
| HD | 15/8/2017 | 8/8 121,44 | 15/8 118,92 | 15/8 06:08 | -2,07% | -0,30% | -1,87% |

Coincidono con il file delle operazioni; entrata 5 sedute prima dell'attesa in tutte e cinque.

## Anomalie e possibili errori nei dati
* **Alto**: il 16,4% delle righe di universo non si collega a una società (regola della 184: simbolo dei moduli 3/4/5 di allora contro il simbolo delle tavole). Chi ha cambiato simbolo dopo resta fuori
  dall'universo e **non entra nel denominatore della copertura** (l'80-86% è sulle società collegate). Effetto sui rendimenti non misurato.
* **Medio**: il controllo 1 passa esattamente alla soglia (27 su 30); i tre casi sono spiegati sopra, nessuno è un dato dal futuro.
* **Medio**: il filtro del simbolo riusato usa un fatto successivo (serve solo a scartare prezzi di un'altra società) e vede solo i cambi di nome; un valore di borsa verosimile ma sbagliato non si vede.
* **Medio**: con 20 posti si fa circa metà dei segnali della V0 (2.599 su 5.344): il risultato del conto dipende anche dall'ordine di arrivo.
* **Basso**: azioni scritte in migliaia o milioni in alcuni bilanci; 20 giorni di prezzo resi neutri da `correggi()`.

## Varianti non previste che proporrei
Nessuna. La V3 non va promossa a principale dopo aver visto i numeri.

## Domande aperte
1. «La tabella dei simboli collegati lascia fuori chi ha cambiato simbolo dopo (16,4% delle righe di universo): va costruito un collegamento simbolo-società che segua i cambi di nome, per questa e per le prossime prove sugli eventi?»

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (20 punti). Le principali: un annuncio atteso ogni 45 giorni al massimo; fine del trimestre presa dai bilanci (115 giorni prima dell'8-K); quarto trimestre = anno del 10-K meno i tre;
soglia sui 365 giorni prima, strettamente sopra; «già usciti» = 8-K fra 10 giorni prima della fine del trimestre e la chiusura di entrata; universo del giorno del calcolo del punteggio; nel 2016 solo i 500 grandi;
simbolo riusato tolto (soglia corretta da 2 a 5 moduli prima dei rendimenti, perché con 2 toglieva Ford, Agilent e Philip Morris per errori di battitura).
