# Prova 079: risultati (2 gennaio 2027, solo 2016-2024)

## Riepilogo
**Versione A (fissata): esame intero: no.** Perde 5,65% l'anno dopo le spese e 3,47% l'anno anche contando il solo movimento dei prezzi. Perdono anche B e C. Il periodo 2025-2026 non è stato guardato.

| Condizione dell'esame (versione A) | Numero | Esito |
|---|---|---|
| Guadagno netto positivo | -5,65% l'anno (10.000 $ diventano circa 5.930 $) | no |
| Nessun anno in perdita | in perdita 2016, 2017, 2021, 2022, 2023, 2024 | no |
| t robusto da 3 | -0,98 | no |
| Probabilità da 0,80 (tre versioni) | 0,11 | no |

Cosa la fa fallire, dalla lista delle regole: anni in perdita (sei su nove). Non c'è un guadagno da attribuire agli interessi o a una sola valuta: perdono tutte e sei.

## La prova come è scritta
Regole in `forex/ricerca/prova_079/REGOLE.md` (commit 67ec8200), letture in `forex/ricerca/prova_079/AMBIGUITA.md` (scritte prima di scaricare le merci). Nessuna regola cambiata.

## Implementazione
File in `forex/ricerca/prova_079/`, non ancora salvati in git: `dati_merci.py` (scarico e controlli), `prova.py` (calcolo), `controllo_mano.py`, `pesi_2014.csv`, `varianti.csv`, `riassunto.json`, `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `serie_coppie_A.csv.gz`, `per_coppia.csv`, `operazioni_A.csv.gz`, `operazioni_B.csv.gz`, `operazioni_C.csv.gz`. Dati scaricati in `forex/ricerca/dati/p079/` (meno di 1 MB), solo fino al 31 dicembre 2024. Nessuna parte a caso nel calcolo (il seme 79 serve solo a scegliere le operazioni del controllo a mano).

## Controlli sui dati, prima di ogni rendimento
1. **Quote 2014: passato.** Merci con valore maggiore di zero: Australia 18 (minimo 6), Canada 18 (8), Norvegia 16 (4), Nuova Zelanda 16 (4), Sudafrica 18 (5), Messico 17 (4).
2. **Prezzi mensili: passato.** 20 serie (19 delle merci più l'oro), nessun mese mancante fra dicembre 2010 e novembre 2024, nessun riempimento. Nessuna serie ha mesi identici al precedente, salvo il gas europeo (6) e quello asiatico (1). I salti più grandi sono del gas e del carbone nel 2021-2023. Oro: da 257 a 260 giorni l'anno, nessun mese con meno di 15 giorni. Indice della paura: 180 mesi su 180.
3. **Operazioni a mano: passato.** Cinque operazioni scelte a caso (le tre chieste più due con il dollaro davanti), rifatte dai file grezzi senza il simulatore, prima del calcolo intero. Segnale, verso, ora, prezzi, spese e interessi coincidono; differenza sul totale sotto 0,0000002.

| Coppia, mese di entrata | Verso, z | Apertura - chiusura (ora di Greenwich) | Differenza, scarto (punti base) | Notti (triple contate) | Prezzo netto di spese | Interessi | Totale |
|---|---|---|---|---|---|---|---|
| NZDUSD 2016-12 | comprata, +0,106 | 7 dic 2016 16:00 - 7 mar 2017 16:00 | 2,24; 0,2 | 90 (13) | -2,51% | +0,10% | -2,41% |
| NZDUSD 2024-06 | venduta, -0,401 | 7 giu 2024 15:00 - 5 lug 2024 15:00 | 2,22; 0,2 | 28 (4) | -0,24% | -0,07% | -0,31% |
| AUDUSD 2023-12 | comprata, +0,112 | 7 dic 2023 16:00 - 7 feb 2024 16:00 | 2,33; 0,2 | 58 (8) | -0,96% | -0,29% | -1,25% |
| USDCAD 2016-08 | comprata, -0,588 | 5 ago 2016 15:00 - 7 set 2016 15:00 | 1,51; 0,2 | 31 (4) | -2,15% | -0,08% | -2,23% |
| USDZAR 2024-11 | venduta, +0,995 | 7 nov 2024 16:00 - 6 dic 2024 16:00 | 4,71; 1,0 | 29 (4) | -3,96% | +0,10% | -3,86% |

Non c'è una protezione in questa prova, quindi non c'è da controllarne una.

### Latte e platino, che restano fuori
| Paese | Latte, uova, miele (codice 04) sul totale esportato | Platino (7110) sul totale | Il paniere della tabella sul totale |
|---|---|---|---|
| Nuova Zelanda | 29,4% (1,14 volte il paniere) | 0% | 25,7% |
| Sudafrica | 0,3% | 7,0% (0,26 volte il paniere) | 27,4% |

## Versioni provate
Tre (A fissata, B, C), in `forex/ricerca/prova_079/varianti.csv`, insieme alle 13 letture accanto. Nessun giro interrotto.

## Risultati per versione
| | A | B | C |
|---|---|---|---|
| Operazioni | 269 (135 comprate, 134 vendute) | 290 | 160 |
| Rendimento l'anno | -5,65% | -3,10% | -3,72% |
| Discesa più grande (chiusure) | -48,6% | -37,4% | -39,5% |
| Perdita peggiore dentro il giorno | -6,2% (9 novembre 2016) | -3,0% (9 marzo 2020) | -4,8% (21 dicembre 2020) |
| Sharpe | -0,34 | -0,45 | -0,27 |
| t robusto | -0,98 | -1,34 | -0,77 |
| Probabilità | 0,11 | 0,06 | 0,16 |
| Mesi in guadagno su 100 | 44 | 48 | 28 (41 mesi su 108 fermi) |
| Leva massima | 2,27 | 2,17 | 2,26 |
| Esame | no | no: anni in perdita 2016, 2017, 2018, 2020, 2021, 2022, 2024 | no: anni in perdita 2016, 2018, 2021, 2022, 2023, 2024 |

Tutte e tre hanno netto non positivo, t sotto 3 e probabilità sotto 0,80.

### Guadagno prima e dopo le spese (somma annua in % del conto, media sui nove anni)
| | A | B | C |
|---|---|---|---|
| Movimento dei prezzi | -2,55 | -0,33 | -1,81 |
| Differenza fra acquisto e vendita (con commissione) | -0,30 | -0,32 | -0,19 |
| Scarto degli ordini | -0,10 | -0,09 | -0,06 |
| Interessi incassati (differenza dei tassi) | +2,22 | +2,06 | +1,08 |
| Interessi pagati (differenza dei tassi) | -1,73 | -1,90 | -0,90 |
| Margine dell'intermediario sugli interessi | -2,35 | -2,35 | -1,25 |

Rendimento composto di A: solo movimento -3,47%; senza spese né margine (interessi dei tassi compresi) -3,00%; con tutto -5,65%. Nessun ordine è caduto entro 5 minuti da un dato forte o da una riunione.

### Per anno
| Anno | A | B | C |
|---|---|---|---|
| 2016 | -19,76% | -5,54% | -9,95% |
| 2017 | -3,39% | -12,01% | +1,72% |
| 2018 | +8,74% | -11,06% | -1,25% |
| 2019 | +4,00% | +3,38% | +1,95% |
| 2020 | +4,82% | -6,41% | +5,92% |
| 2021 | -6,82% | -2,55% | -6,82% |
| 2022 | -12,79% | -3,33% | -12,79% |
| 2023 | -16,32% | +13,30% | -4,42% |
| 2024 | -5,09% | -1,25% | -6,24% |

### A per anno e per voce (somma in % del conto)
| Anno | Prezzi | Differenza | Scarto | Incassati | Pagati | Margine |
|---|---|---|---|---|---|---|
| 2016 | -19,12 | -0,29 | -0,09 | 3,05 | -1,56 | -2,35 |
| 2017 | -0,70 | -0,27 | -0,10 | 2,62 | -2,02 | -2,38 |
| 2018 | 11,04 | -0,34 | -0,10 | 2,47 | -1,76 | -2,31 |
| 2019 | 7,03 | -0,34 | -0,12 | 2,35 | -2,21 | -2,35 |
| 2020 | 8,70 | -0,25 | -0,08 | 1,73 | -1,42 | -2,27 |
| 2021 | -4,75 | -0,18 | -0,05 | 2,07 | -0,59 | -2,28 |
| 2022 | -9,51 | -0,36 | -0,10 | 1,94 | -1,83 | -2,37 |
| 2023 | -13,66 | -0,33 | -0,10 | 1,85 | -2,33 | -2,42 |
| 2024 | -1,96 | -0,33 | -0,12 | 1,88 | -1,83 | -2,36 |

### Per coppia e per valuta (dollari guadagnati in nove anni dentro il gruppo)
| Coppia (valuta) | A | B | C |
|---|---|---|---|
| AUDUSD | -876 | -1.467 | -383 |
| NZDUSD | -302 | +819 | -497 |
| USDCAD | -931 | +144 | -567 |
| USDNOK | -549 | +826 | -273 |
| USDZAR | -235 | -936 | -54 |
| USDMXN | -1.177 | -1.846 | -1.114 |

In A la parte più grande della perdita è del peso messicano (29%), ma nessuna valuta guadagna.

## Letture accanto (non decidono)
**Ogni coppia da sola** (versione A, 1 volta il conto, probabilità contata su 9 coppie). Nessuna passa.

| Coppia | Rendimento l'anno | Discesa | t robusto | Probabilità | Anni in perdita |
|---|---|---|---|---|---|
| AUDUSD | -3,41% | -31% | -0,89 | 0,01 | 2016, 2017, 2021, 2022, 2024 |
| NZDUSD | -1,20% | -27% | -0,22 | 0,05 | 2016, 2020-2024 |
| USDCAD | -3,75% | -33% | -1,51 | 0,00 | 2016, 2017, 2018, 2020-2023 |
| USDNOK | -2,68% | -41% | -0,52 | 0,03 | 2016, 2017, 2021, 2022, 2023 |
| USDZAR | -1,41% | -31% | -0,04 | 0,07 | 2016, 2017, 2019, 2022, 2023, 2024 |
| USDMXN | -5,39% | -46% | -1,07 | 0,01 | 2016, 2018, 2019, 2021-2024 |
| AUDCAD | -5,65% | -45% | -2,31 | 0,00 | 2016-2019, 2021, 2022, 2024 |
| AUDNZD | +0,88% | -11% | 0,55 | 0,19 | 2016, 2018, 2019, 2021 |
| NZDCAD | +0,72% | -13% | 0,39 | 0,15 | 2017, 2018, 2022 |

**Spese doppie** (differenza e scarto): -6,03% l'anno, t -1,06. Con anche il margine doppio: -8,25% l'anno, t -1,54.

**Giorni da ricordare** (rendimento del giorno, A): 7 ottobre 2016 -0,04%; 3 gennaio 2019 -0,80%; 5 agosto 2024 +1,01%. Il 15 gennaio 2015 è fuori dal periodo. I tre giorni peggiori di A: 4 novembre 2022 (-4,66%), 9 novembre 2016 (-4,10%), 5 maggio 2022 (-3,88%).

## Sensibilità alle versioni vicine
Il segno non cambia togliendo il dollaro (B), filtrando con l'indice della paura (C), raddoppiando le spese o azzerandole. I due incroci in leggero guadagno hanno t sotto 0,6 e quattro o tre anni in perdita.

## Anomalie e possibili errori
* Il verso cambia molto più del previsto: 263 cambi su 642 passaggi da un mese al successivo (le regole a mente ne immaginavano forse 30). La durata mediana di un'operazione in A è 60 giorni.
* Nei buchi del 2023 (rand, peso e corona norvegese non hanno la seconda fonte) alcune chiusure arrivano ore dopo le 11:00, per esempio il 7 marzo 2023. Operazioni con apertura in un giorno diverso dal quinto feriale: 4 in A, 4 in B, 2 in C. Chiusure fuori dall'ora fissata: 3, 4, 3.
* La fonte dei prezzi delle merci chiude la linea se la richiesta porta il nome di programma usato per HistData; senza quel nome risponde.
* Nessun errore trovato negli strumenti comuni. La somma dei giorni coincide con il conto finale del simulatore.
* Il blocco delle prove non ha fermato nessun comando.

## Cosa non è verificato
* **Quando i prezzi delle merci erano davvero pubblici.** Si usano i valori di oggi, con le correzioni successive. Diverse serie (legname, tronchi, salmone, lana, ferro, agnello) sono medie di rilevazioni: la loro presenza al quinto giorno feriale del mese dopo non è controllata.
* Prezzi delle merci e indice della paura non confrontati con una seconda fonte. Oro 2010-2015: l'orologio della fonte non è controllato in modo indipendente (incide poco su una media del mese).
* Le quote 2014 sono quelle di oggi nella banca dati delle Nazioni Unite.
* Lo scarto di ogni ordine è una stima della scheda del mercato.
* Nessun revisore ha ancora guardato il codice.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Fatti per la scheda
1. La banca dati delle Nazioni Unite sul commercio dà gratis e senza chiave il valore delle esportazioni per paese, anno e codice doganale (`comtradeapi.un.org/public/v1/preview`, provata sul 2014 per sei paesi, 2 gennaio 2027).
2. I prezzi mensili delle merci del Fondo monetario su FRED (petrolio, gas, carbone, metalli, cibi, legno, lana) sono completi da dicembre 2010 a novembre 2024; FRED chiude la linea a certi nomi di programma, per esempio «Mozilla/5.0 (ricerca-forex)» (2 gennaio 2027).
3. Nel 2014 latte, uova e miele erano il 29% delle esportazioni della Nuova Zelanda e il platino il 7% di quelle del Sudafrica: nessuno dei due ha un prezzo in quelle serie (2 gennaio 2027).

## Letture scelte
Quelle di `forex/ricerca/prova_079/AMBIGUITA.md`. Nessuna aggiunta dopo aver visto un risultato.
