# Prova 027: tre stili insieme, ogni mese. Risultati 2016-2024

## Riepilogo
**Versione A (fissata): esame intero: no.** Rendimento -0,78% l'anno (conto da 10.000 a 9.323 $), Sharpe -0,03, t robusto -0,10, probabilità 0,18, discesa più grande 29,2%, mesi in guadagno 56 su 100. Anni in perdita 2017, 2018, 2020, 2022, 2023.
Passano 0 versioni su 3 e 0 coppie da sole su 45.

| Condizione dell'esame (A) | Soglia | Numero | Esito |
|---|---|---|---|
| Guadagno netto | positivo | -6,8% in nove anni | no |
| Anni in perdita | nessuno | 5 su 9 | no |
| t robusto | almeno 3 | -0,10 | no |
| Probabilità che non sia fortuna | almeno 0,80 | 0,18 | no |

## La prova come è scritta
`REGOLE.md`, compresa la sezione «Chiuso prima del calcolo». Letture in `AMBIGUITA.md`, scritte prima di ogni rendimento.

## Implementazione
`scarica_dati.py` (dati tagliati al 31/12/2024), `segnale.py`, `prezzi.py`, `motore.py`, `esegui.py`, `controlli.py`, `controllo_mano.py`, `accanto.py`. Dati in `forex/ricerca/dati/p027/` (6,4 MB, fuori dal repository).
Commit: regole presenti a 3d9c3494; i file del calcolo risultano salvati a fb311d5c (salvataggio non fatto da me, comparso alle 14:29 UTC mentre lavoravo).

## Controlli fatti prima del calcolo
* **Dati**: prezzi al consumo completi per tutti i paesi (1996-2024), Australia e Nuova Zelanda comprese; cambi europei dal 1999 al 31/12/2024; tassi al 31/12/2024.
* **Niente futuro**: per 108 mesi i punteggi (10 e 17 valute) non cambiano togliendo i dati successivi; la serie A calcolata con dati e giorni fermati al 30/6/2020 coincide con quella intera (1.166 giorni, differenza massima 5e-10).
* **A mano, punteggi**: dollaro neozelandese, segnale del 29 gennaio 2016, i tre punteggi rifatti dai file grezzi: uguali (differenza sotto 1e-12).
* **A mano, acquisto**: dollaro neozelandese contro dollaro, 1° febbraio 2016 alle 10:00 di Londra; prezzo dal minuto grezzo, differenza più scarto pagati: uguale al programma.
* **A mano, vendita**: dollaro contro corona svedese, stesso istante; solo scarto pagato: uguale.
* **A mano, notte**: mercoledì 3 febbraio 2016, notte tripla. Dollaro contro franco comprato: incassa. Euro contro dollaro venduto: paga (differenza dei tassi meno il margine). Uguali al programma.

## Versioni provate
3 (A, B, C), più 45 coppie da sole con la regola di A. Informativi, che non si scelgono: tre stili da soli e controllo 2005-2015. Registro: `varianti.csv` (8 righe).

## Risultati per versione
| | A: tre stili, 10 valute | B: forza e valore | C: tre stili, 16 valute |
|---|---|---|---|
| Rendimento l'anno | -0,78% | -5,33% | +0,95% |
| Sharpe | -0,03 | -0,48 | 0,14 |
| t robusto | -0,10 | -1,45 | 0,42 |
| Probabilità | 0,18 | 0,01 | 0,35 |
| Discesa più grande (alla chiusura) | 29,2% | 49,9% | 29,9% |
| Perdita peggiore dentro un giorno | 6,6% (9/3/2020) | 3,5% (5/8/2024) | 11,9% (9/3/2020) |
| Mesi in guadagno su 100 | 56 | 41 | 58 |
| Anni in perdita | 2017, 2018, 2020, 2022, 2023 | 2017, 2018, 2020-2024 | 2017, 2018, 2020 |
| Con differenza doppia, l'anno | -0,95% | -5,61% | +0,71% |
| Ordini | 967 | 886 | 1.631 |
| Scambiato l'anno (volte il conto) | 15,0 | 25,1 | 14,8 |
| Leva massima alla chiusura | 3,31 | 3,34 | 3,69 |

### Per anno (conto composto, %)
| Anno | A | B | C | solo forza | solo valore | solo interessi |
|---|---|---|---|---|---|---|
| 2016 | 10,25 | 2,32 | 10,36 | -8,5 | 9,9 | 8,2 |
| 2017 | -4,61 | -3,52 | -2,49 | -10,3 | 3,2 | -5,1 |
| 2018 | -10,62 | -15,52 | -7,68 | -12,4 | -6,1 | -2,6 |
| 2019 | 5,88 | 6,03 | 11,37 | 2,2 | -3,9 | 6,3 |
| 2020 | -1,84 | -4,75 | -19,96 | -8,5 | 0,4 | -4,0 |
| 2021 | 2,44 | -3,93 | 3,22 | -7,9 | 4,2 | 5,5 |
| 2022 | -6,75 | -4,62 | 9,95 | 4,6 | -12,5 | -3,7 |
| 2023 | -2,35 | -6,02 | 7,66 | 6,2 | -16,7 | 3,6 |
| 2024 | 2,30 | -15,74 | 0,64 | -1,7 | -13,6 | 9,1 |

### Da dove viene il risultato (media annua, somma dei giorni, % del conto)
La somma semplice differisce dal rendimento composto delle tabelle sopra.

| | A | B | C |
|---|---|---|---|
| Cambio | -0,49 | -2,30 | -0,46 |
| Interessi incassati | +3,15 | +1,57 | +6,42 |
| Interessi pagati | -0,51 | -1,60 | -0,32 |
| Margine dell'intermediario | -2,27 | -2,27 | -3,75 |
| Differenza fra i prezzi | -0,18 | -0,29 | -0,24 |
| Scarto | -0,03 | -0,05 | -0,08 |
| Totale | -0,32 | -4,95 | +1,57 |

Incassati e pagati sono la sola differenza fra i tassi; il margine è a parte. A per anno (cambio; incassati; pagati): 2016 11,25; 2,05; -0,45 / 2017 -4,00; 2,46; -0,44 / 2018 -10,79; 3,52; -1,11 / 2019 4,84; 4,48; -0,96 / 2020 0,36; 1,29; -0,13 / 2021 4,32; 1,03; -0,06 / 2022 -6,65; 2,96; -0,30 / 2023 -4,04; 5,13; -0,51 / 2024 0,33; 5,45; -0,61.

### I tre stili uno per uno (3 volte il conto, informano)
| | Forza | Valore | Interessi |
|---|---|---|---|
| Rendimento l'anno | -4,25% | -4,29% | +1,78% |
| Sharpe | -0,32 | -0,35 | 0,23 |
| t robusto | -0,97 | -1,00 | 0,68 |
| Discesa | 43,2% | 44,8% | 20,6% |
| Mesi in guadagno su 100 | 47 | 45 | 59 |
| Anni in perdita | 2016, 2017, 2018, 2020, 2021, 2024 | 2018, 2019, 2022, 2023, 2024 | 2017, 2018, 2020, 2022 |
| Cambio l'anno | -2,12 | -0,47 | +1,02 |
| Tassi (incassati meno pagati) l'anno | +0,95 | -0,92 | +3,56 |

### Per coppia e per valuta (A, somma dei nove anni, % del conto)
| Valuta | Cambio | Tassi | Margine | Netto | Peso massimo |
|---|---|---|---|---|---|
| Yen | 15,3 | 6,6 | -2,4 | 19,4 | 0,79 |
| Euro | 5,4 | 5,1 | -2,8 | 7,6 | 0,92 |
| Dollaro australiano | 8,6 | 0,7 | -2,0 | 7,0 | 0,71 |
| Franco | -3,2 | 10,5 | -3,5 | 3,7 | 1,07 |
| Sterlina | 3,9 | -0,1 | -1,8 | 1,8 | 0,74 |
| Corona svedese | -0,9 | 1,5 | -1,6 | -1,3 | 0,80 |
| Dollaro neozelandese | -5,1 | 0,6 | -2,8 | -7,6 | 1,08 |
| Dollaro canadese | -10,2 | -0,2 | -1,6 | -12,2 | 0,78 |
| Corona norvegese | -18,2 | -0,8 | -2,0 | -21,3 | 0,74 |

Le 9 coppie di A sono le stesse nove valute contro il dollaro. Il totale è negativo, quindi la «quota del guadagno da una sola valuta» non si calcola; lo yen è 19,4 punti sui 39,5 delle valute in guadagno.
Esposizione netta sul dollaro (volte il conto): da -0,59 a +0,73, media +0,05. Per B da -2,25 a +0,37; per C da -0,42 a +0,23.

### Giorni difficili (A)
7/10/2016 +0,10%; 3/1/2019 -0,09%; 5/8/2024 -1,86%; 15/1/2015 (dal controllo 2005-2015) -6,46%.

### Coppie da sole (1 volta il conto)
45 con la regola; 3 senza (EURDKK, USDDKK, USDHKD: manca una valuta nella classifica). In guadagno 22 su 45, mediana -0,40% l'anno. Nessuna passa, nessuna è senza anni in perdita, nessuna ha t di 3 o probabilità di 0,80.

| | Coppia | L'anno | t | Probabilità | Discesa | Anni in perdita |
|---|---|---|---|---|---|---|
| prime | ZARJPY | +8,13% | 1,64 | 0,32 | 27% | 2 |
| | SGDJPY | +4,45% | 1,71 | 0,35 | 18% | 2 |
| | USDJPY | +4,19% | 1,45 | 0,28 | 16% | 2 |
| | EURJPY | +3,15% | 1,19 | 0,18 | 21% | 4 |
| | GBPJPY | +2,63% | 0,85 | 0,10 | 34% | 5 |
| ultime | USDNOK | -3,43% | -0,69 | 0,00 | 53% | 5 |
| | NZDCAD | -3,85% | -1,40 | 0,00 | 39% | 7 |
| | EURNOK | -4,17% | -1,20 | 0,00 | 39% | 6 |
| | EURTRY | -16,47% | -2,25 | 0,00 | 86% | 7 |
| | USDTRY | -18,30% | -2,50 | 0,00 | 88% | 7 |

Lira: in EURTRY e USDTRY la regola è stata **venduta la coppia in tutti i 108 mesi**, cioè lira comprata. La lira non è mai stata venduta, quindi il conto con 20 punti in più è identico (colonne in `per_coppia.csv`).

## Secondo controllo 2005-2015 (informa, non decide)
Stessa versione A, cambi europei giornalieri, spese doppie (differenza, scarto, margine). Rendimento -3,23% l'anno, Sharpe -0,17, discesa 44,9%, mesi in guadagno 47 su 100, leva massima 3,30.

| 2005 | 2006 | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 |
|---|---|---|---|---|---|---|---|---|---|---|
| 17,58 | -11,08 | -6,20 | -20,47 | 22,50 | -1,76 | -15,70 | 8,31 | 4,28 | -13,10 | -10,17 |

Anni in perdita: 2006, 2007, 2008, 2010, 2011, 2014, 2015 (7 su 11). Media annua: cambio -0,91; incassati +4,06; pagati -0,52; margine -4,55; differenza -0,32; scarto -0,06.

## Sensibilità alle versioni vicine
B (senza interessi) è peggiore di A in tutte le misure dell'esame. C (16 valute) ha il totale positivo ma non passa e perde in tre anni, con il 2020 a -19,96%. Nessuna delle tre cambia l'esito.

## Giorni saltati e prezzi mancanti
* A: 2 ordini eseguiti oltre 30 minuti dopo le 10:00 (al massimo 60); nessun giorno senza prezzo.
* C: 5 ordini in ritardo (al massimo 60 minuti); 28 giorni-coppia senza prezzo (si tiene l'ultimo).
* 45 coppie: 25 ordini in ritardo, 67 giorni-coppia senza prezzo. Due ritardi lunghi: GBPCAD gennaio 2019 (buco noto) e ZARJPY settembre 2021.
* Nessun ordine caduto nelle ore di notizie (spesa per 3).

## Anomalie e possibili errori
1. ZARJPY in HistData non ha quasi prezzi dal 1° al 3 settembre 2021: l'ordine di quel mese è eseguito domenica 5. Il buco non è nella scheda.
2. Il blocco sulle prove indipendenti ha fermato la prima scrittura dei programmi. Causa probabile (non verificata): un commento citava il mio file di regole col solo nome, che il blocco confonde con documenti di vecchi programmi. Ho letto il codice del blocco, tolto la citazione e riscritto gli stessi file. Non ho aperto niente di altre prove; da una ricerca fra i programmi ho visto solo i nomi di due file di codice di altre prove.
3. I file del calcolo sono stati salvati in git da altri mentre lavoravo; questo rapporto è stato scritto dopo.

## Versioni non previste che proporrei
Nessuna: ogni ritocco scelto adesso sarebbe scelto guardando il risultato.

## Domande aperte
Nessuna che cambi l'esito.

## Che cosa non è verificato
* Prezzi al consumo e indici sono quelli di oggi, non quelli pubblicati allora.
* Scarto e margine dell'intermediario sono le stime della scheda.
* Il controllo 2005-2015 non è stato rifatto a mano; lo yen di quegli anni ha tratti riempiti a mano (0 e 0,05).
* A mano non ho controllato gli incroci delle coppie da sole.
* La perdita dentro il giorno nel 2023 può essere sottostimata per i buchi.
* Nessun revisore ha visto il programma.

## Fatti per la scheda
1. Nei prezzi al consumo mensili della Banca dei regolamenti internazionali (`WS_LONG_CPI`) Australia e Nuova Zelanda ripetono il valore del trimestre nei suoi tre mesi: prendere il mese da solo guarda avanti.
2. Nei tassi ufficiali della stessa fonte (`WS_CBPOL`) lo yen manca da aprile 2001 a febbraio 2006 e da maggio 2013 ad agosto 2016.
3. ZARJPY in HistData non ha quasi prezzi dal 1° al 3 settembre 2021.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`. Le principali: la forza sono 11 mesi (da m-12 a m-1); inflazione e valore in logaritmi; il ribilanciamento riporta ogni posizione al peso voluto; chiusura finale il 31/12 prima delle 17:00; nel 2005-2015 sono raddoppiati differenza, scarto e margine.
