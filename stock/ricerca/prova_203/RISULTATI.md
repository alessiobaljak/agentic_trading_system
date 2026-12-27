# Prova 203: risultati (27/12/2026; dati solo fino al 31/12/2024)

### Riepilogo
La V0 **non passa**: condizioni 1-4 non soddisfatte, condizione 5 soddisfatta. Dal 2019 al 2024 rende 2,9% l'anno contro 17,1% dello SPY, con discesa -25,2% contro -33,7%, sopra lo SPY 1 anno su 6 (2020).
Nessuna delle quattro versioni rende più dello SPY.

### La prova come è scritta e scala di tempo
Regole in `REGOLE.md` (commit aa33071d), citate: «Il 1° gennaio di ogni anno dal 2019 al 2024: per ogni colonna lo Sharpe oltre i contanti dal primo giorno del 2016 al 31 dicembre dell'anno prima.
In ogni prova resta solo la colonna migliore; fra le prove si prendono le prime N con Sharpe positivo.» «Pesi: inversi all'oscillazione delle ultime 252 sedute, somma 1, fissi per l'anno.»
«Leva sul tutto: oscillazione dello SPY diviso quella della miscela [...] mai sopra 2. Sulla parte oltre 1 si paga il debito al 6,75% l'anno; i contanti rendono come sempre.»
Scelta una volta l'anno, conto giorno per giorno.

### Implementazione
`universo.py`, `prova.py`, `test_prova203.py` (4 test, superati), letture in `AMBIGUITA.md` (scritte prima di ogni classifica). Riusate le funzioni della 119 (SPY), della 118 (debito), l'esame della 001 e la soglia della 018.
Niente salvato in git. Scritto solo in questa cartella (più file temporanei di lavoro nella cartella temporanea della sessione).

### Universo
95 prove, 1.602 colonne (1.124 già oltre i contanti, 478 sul conto). Per prova: `risultati/conteggi_per_prova.csv`; riga per riga con il motivo: `universo.csv`.
Le più grandi: 20 (508 colonne), 19 (304), 28 (102), 31 (78), 18 (78). Poiché conta una colonna per prova, il numero di colonne non dà più posti.

Fuori per nome del file (le regole elencano i nomi): 4, 6, 7, 10, 11, 14, 16, 17, 25, 63, 70, 72, 84, 114, 156 (la 6 è fuori anche perché solo alle aste).

### Controlli
1. Sharpe rifatto contro quello scritto (tolleranza 0,03). 20 colonne a caso: 16 tornano sul 2016-2024 dopo il tipo, 2 solo senza togliere i contanti, 2 sul periodo intero della prova senza togliere i contanti.
   Tutte le 1.507 con uno Sharpe scritto: 1.254 tornano, 65 sul periodo intero, 182 (102 + 80) solo senza togliere i contanti (20, 26, 28, 34, 35, 36, 40, 41, 42, 49, 50: prove vecchie che scrivevano lo Sharpe senza toglierli; e 1 colonna della 149),
   6 non tornano con la riga letta: 4 della 149 (letta la riga del primo calcolo: il valore rifatto coincide con la riga «2° calcolo, raggruppamenti corretti») e 2 della 8 (letta la riga con uscita alle 15:59: coincide con la riga «chiusura ufficiale»).
   Per le prove vecchie questo controllo conferma la serie, non il tipo. File: `risultati/controllo_sharpe_20.csv`, `controllo_sharpe_tutte.csv`.
2. Dati dal 1° gennaio in poi sostituiti con numeri a caso: scelta e pesi identici per le 4 versioni e i 6 anni (controllo dentro la corsa e test).
3. Conteggi: sopra e in `risultati/scelte.csv`.

### Risultati (2019-2024, stessi giorni dello SPY, 1.509-1.510 sedute)
| Versione | annuo | SPY | discesa | SPY | anni sopra | Sharpe oltre i contanti (SPY 0,78) | prob. con sconto (due numeri) | leva media |
|---|---|---|---|---|---|---|---|---|
| V0 (10) | 2,9% | 17,1% | -25,2% | -33,7% | 1/6 | 0,10 | 0,02 / 0,00 | 1,99 |
| V1 (5) | 4,5% | 17,1% | -22,1% | -33,7% | 1/6 | 0,23 | 0,04 / 0,00 | 1,93 |
| V2 (20) | 4,8% | 17,1% | -22,6% | -33,7% | 1/6 | 0,26 | 0,05 / 0,00 | 2,00 |
| V3 (SPY + 10) | 11,9% | 17,1% | -39,4% | -33,7% | 1/6 | 0,50 | 0,12 / 0,00 | 1,00 (più SPY) |

| Anno | V0 | V1 | V2 | V3 | SPY |
|---|---|---|---|---|---|
| 2019 | 5,1% | 8,6% | 5,0% | 27,6% | 31,2% |
| 2020 | 25,8% | 22,6% | 27,1% | 19,7% | 18,3% |
| 2021 | 5,5% | 4,1% | 8,7% | 26,1% | 28,7% |
| 2022 | -21,6% | -19,4% | -19,7% | -27,2% | -18,2% |
| 2023 | -0,7% | 9,3% | 3,2% | 17,4% | 26,2% |
| 2024 | 9,2% | 6,6% | 10,2% | 19,5% | 24,9% |

**Le cinque condizioni della V0**
1. Più dello SPY con discesa non peggiore: **no** (2,9% contro 17,1%; la discesa è migliore).
2. Sopra lo SPY in almeno 4 anni su 6: **no** (1).
3. Probabilità almeno 0,80 con lo sconto: **no** (0,023 e 0,001; senza sconto 0,06).
4. Senza il 2020 resta almeno metà del rendimento in più: **no** (in più -14,2 punti, senza il 2020 -18,1).
5. La scelta conta: **sì**. Nessuna delle 200 miscele a caso soddisfa la 1 né la 2; la V0 sta sopra tutte per rendimento annuo e per Sharpe.

**200 miscele a caso** (seme 203): annuo mediano -9,3%, 95° centile -0,4%; Sharpe mediano -1,50, 95° centile -0,27; discesa mediana -49,5%; leva media 2,00.

**Legame fra Sharpe del passato e Sharpe dell'anno dopo, tutte le colonne**
| Anno | colonne | correlazione | sui ranghi |
|---|---|---|---|
| 2019 | 1.578 | 0,93 | 0,62 |
| 2020 | 1.577 | 0,87 | 0,48 |
| 2021 | 1.577 | 0,88 | 0,61 |
| 2022 | 1.574 | 0,84 | 0,12 |
| 2023 | 1.563 | 0,28 | 0,62 |
| 2024 | 1.576 | 0,39 | 0,63 |

Fatti utili a leggerlo: sul 2016-2024 solo 616 colonne su 1.602 hanno Sharpe positivo, 224 sotto -1, mediana -0,21. Il legame è calcolato su tutte, comprese quelle che perdono con regolarità; non è stato misurato sulle sole colonne positive.

**Sharpe delle 10 scelte dalla V0 (media)**
| Anno | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|
| nel passato | 1,58 | 1,60 | 1,46 | 1,41 | 1,10 | 1,06 |
| nell'anno | 1,21 | 1,33 | 1,05 | -0,60 | 0,30 | 0,85 |

**Prove scelte più spesso** (anni su 6). V0: 20, 88, 142 (6), 98 (5), 28, 34, 69, 113 (3). V1: 142 (5), 20, 88 (4), 91 (3). V2: 20, 28, 88, 98, 142 (6), 19, 41, 91 (5). V3: 28, 88, 98 (6), 19, 20, 91, 148 (5). Ogni anno per esteso: `risultati/scelte.csv`.

Doppioni saltati dalla V0: tre (2019 la 152 uguale alla 151; 2023 e 2024 la 34 uguale alla 125).

### Variante migliore e sensibilità alle vicine
Fra le miscele a leva la V2 (20) ha rendimento e Sharpe più alti, di poco sopra V1 e V0: fra N = 5, 10 e 20 l'annuo va da 2,9% a 4,8%. La V3 rende di più (11,9%) perché ha lo SPY intero, con discesa peggiore dello SPY.

### Come si arriva al 2,9% della V0 (scomposizione, non è una variante)
Rendimento annuo oltre i contanti della miscela prima della leva: 2019 5,0%, 2020 15,4%, 2021 6,2%, 2022 -9,2%, 2023 0,7%, 2024 5,6%. La leva è al tetto (2) quasi sempre e il debito costa circa 6,8 punti l'anno.
La regola del debito si applica anche alle serie di lunghi e corti in pari (la 119 per quelle non contava debito): qui vale il testo della 203.

### Anomalie e possibili errori
* `prova_076/universo.csv` segna 54 e 57 «sul conto» e 64, 66, 67 «già oltre i contanti», l'opposto del «Controllo dei tipi» usato dalla 119. Qui si è seguito il secondo; il controllo 1 torna. La 76 non è stata riletta.
* Le prove 71, 73, 74, 80 e una colonna della 97 finiscono il 30/12/2024: ammesse (ultimo giorno = fermo).
* Nessun errore di motore o di dati trovato. L'universo è pensato nel dicembre 2026 (difetto già dichiarato nelle regole).
* Limiti: la deriva dei pesi dentro l'anno è ignorata; 142 V2 entra tutti gli anni con peso 0,6-1,6% (molto oscillante); nella V0 la serie 88 arriva al 44% del peso (2021).

### Varianti provate
4 (V0-V3) più un controllo (200 miscele a caso): 5 righe in `varianti.csv`. Nessuna corsa fallita registrata; prima della corsa ci sono state solo interruzioni nel costruire l'universo e nel controllo 1 (nomi di colonna), senza rendimenti di strategia o classifiche.

### Varianti non previste che proporrei (non eseguite)
* Leva fissa a 1 (senza debito): separa la qualità della scelta dal costo del debito.
* Universo largo, con le 14 prove escluse solo per il nome del file.
* Legame passato-futuro sulle sole colonne con Sharpe passato positivo.
Sarebbero prove nuove, da scrivere prima del calcolo; la prima e la terza nascono dopo aver visto i risultati.

### Domande aperte
1. Nomi dei file: le prove 4, 7, 10, 11, 14, 16, 17, 25, 63, 70, 72, 84, 114, 156 hanno serie nette con un altro nome (per esempio `serie_variante_2.csv`, `serie.csv.gz`) e sono rimaste fuori. È quello che si voleva?
2. Il debito al 6,75% sulla parte oltre 1 doveva valere anche per le serie di lunghi e corti in pari?

### Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-20).
