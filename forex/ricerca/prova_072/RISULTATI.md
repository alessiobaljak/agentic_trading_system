# Prova 72: vendere la valuta nei giorni delle cedole più grosse

2 gennaio 2027. Solo 2016-2024.

## Riepilogo
* **A (fissata): esame intero: no** (anni in perdita 2017, 2019, 2020, 2021, 2024; t robusto 1,27 sotto 3). B: no. C: no.
* Il primo controllo 4 era fallito (2023: 17 entrate mancate su 34) per le ore mancanti nei prezzi di HistData; la sessione principale le ha riempite con una seconda fonte per 28 coppie (la corona svedese resta com'era), con la stessa soglia il controllo ora passa.
* A: 2,22% l'anno, discesa massima 14,4%, guadagno concentrato nell'euro (80%) e in gran parte dal dollaro contro tutte le valute (76% del guadagno prima delle spese).

## La prova come è scritta
`forex/ricerca/prova_072/REGOLE.md`, con l'aggiunta (salvataggio `9d25438b`). Letture scelte prima di ogni rendimento e posto di ogni spesa in `AMBIGUITA.md`.

## Controlli sui dati (`controlli.txt`; il primo giro in `primo_controlli.txt`)
| Controllo | Soglia | Franco | Corona svedese | Euro | Esito |
|---|---|---|---|---|---|
| 1. Simboli scaricati | almeno 85% | 20/20 | 25/25 | 44/44 | passa |
| 2. Segnali in primavera (A) | 60% / 55% / 50% | 92,4% | 81,5% | 82,2% | passa |
| 3. Anno con meno segnali (A) | almeno 8 | 10 | 11 | 12 | passa |
| 5. Un pagamento per paese | | Svizzera | Svezia | Germania, Francia, Spagna, Italia | nessun errore trovato |

| 4. Entrate mancate (tre valute insieme) | A | B | C | Soglia |
|---|---|---|---|---|
| 2016-2022 e 2024 | 0% | 0% | 0% | 8% |
| 2023, primo giro | 50,0% | 41,0% | 33,3% | 35% |
| 2023, prezzi riempiti | 21,7% (5 su 23) | 17,9% (5 su 28) | 16,7% (2 su 12) | 35% |

Le 5 mancate della A sono tutte della corona (5 su 9 tentate, 55,6%). Conteggi dei segnali identici alle regole (131, 124, 146; al percentile 90 244, 248, 255).

Controllo 5, 2019, ore di Greenwich (società, stacco, pagamento, segnale, entrata): NESN 15/4, 17/4, sì, 15:00. VOLV-B 4/4, 10/4, sì, 15:00. SIE 31/1, 4/2, sì, 16:00. TTE 19/3, 21/3, no, 16:00. IBE 9/1, 11/1, no, 16:00. ENI 20/5, 22/5, sì, 15:00.

## Controllo a mano di tre operazioni (`controllo_mano.txt`, prima del calcolo intero)
Una per valuta, a caso (seme 72), rifatte dai file dei prezzi, cedola per cedola e dalla tabella dei tassi. Il netto coincide con quello del programma in tutte e tre (scarto sotto 0,000001 punti base).

| Coppia | Lato | Segnale | Entrata e uscita (Greenwich) | Differenza | Scarto per ordine | Notti | Interessi |
|---|---|---|---|---|---|---|---|
| USDCHF | compra | 3/5/2016 | 3/5 15:00, 5/5 15:00 | 1,60 | 0,20 | 4 | +0,42 |
| USDSEK | compra | 5/4/2022 | 5/4 15:00, 8/4 15:00 | 5,36 | 0,20 | 5 | -0,52 |
| EURUSD | vende | 8/5/2023 | 8/5 15:00, 12/5 15:00 | 1,01 | 0,20 | 6 | +2,22 |

Spese e interessi in punti base.

## Implementazione
`segnale.py`, `controlli.py`, `entrate.py`, `dato_2023.py`, `mano.py`, `calcola.py`, `conti_in_piu.py` in `forex/ricerca/prova_072/`; non salvati in git. Numeri in `risultati.json`, `per_coppia.csv`, `serie_*.csv`, `serie_coppie_A.csv.gz`, `operazioni_*.csv.gz`.

## Versioni provate
Tre (A, B, C) più la lettura sulle 21 coppie. Registro `varianti.csv` (le prime tre righe sono il giro fermato al controllo 4).

## Risultati per versione
| | A (fissata) | B | C |
|---|---|---|---|
| Esame | no | no | no |
| Operazioni (giri) | 167 | 267 | 102 |
| Rendimento l'anno | 2,22% | 3,50% | 1,45% |
| Discesa più grande | -14,4% | -22,9% | -23,2% |
| Sharpe (260 giorni) | 0,44 | 0,45 | 0,21 |
| t robusto | 1,27 | 1,28 | 0,62 |
| Probabilità che non sia fortuna | 0,83 | 0,83 | 0,60 |
| Mesi in guadagno su 100 (su tutti i 108) | 26,9 | 42,6 | 30,6 |
| Mesi in guadagno fra quelli con posizione | 29 su 54 | 46 su 80 | 33 su 59 |
| Medio per giro prima delle spese (punti base) | 9,8 | 10,0 | 10,1 |
| Medio spese per giro | 2,3 | 2,3 | 2,4 |
| Medio interessi per giro | +0,8 | +0,9 | +3,1 |
| Medio netto per giro | 8,4 | 8,5 | 10,8 |
| Giri in guadagno su 100 | 54 | 54 | 50 |
| Guadagno prima delle spese, somma sul conto | 24,6% | 39,9% | 15,5% |
| Differenza, scarto e commissione pagati | 5,7% | 9,4% | 3,7% |
| Interessi incassati / pagati | 2,3% / 0,2% | 3,9% / 0,3% | 5,2% / 0,4% |
| Netto, somma | 21,0% | 34,1% | 16,5% |
| Franco, somma (quota) | 2,2% (11%) | 5,6% (16%) | 18,5% (112%) |
| Corona, somma (quota) | 2,0% (9%) | 18,1% (53%) | -3,0% (-18%) |
| Euro, somma (quota) | 16,8% (80%) | 10,5% (31%) | 1,0% (6%) |
| Parte del dollaro / resto (prima delle spese) | 18,8% / 5,8% | 35,4% / 4,6% | 14,4% / 1,1% |
| Marzo-maggio / altri mesi (netto) | 20,7% / 0,3% | 26,9% / 7,2% | 18,4% / -1,9% |
| Perdita peggiore dentro il giorno | -4,6% (3/5/2024) | -4,6% | -4,6% |
| Leva massima | 4,5 | 4,5 | 4,5 |
| Differenza doppia: rendimento l'anno | 1,69% | 2,61% | 1,10% |
| Uscite slittate | 3 | 4 | 1 |

Le spese e gli interessi «medi per giro» sono in frazione della posizione, le somme sul conto a 1,5 volte per valuta. La perdita dentro il giorno somma i minimi delle coppie, quindi è un po' pessimista.

Giorni estremi: il 7 ottobre 2016, il 3 gennaio 2019 e il 5 agosto 2024 nessuna versione aveva posizioni. Il 14 e 15 gennaio 2015 (fuori serie) non c'era segnale.

## Per anno (%)
| Anno | A | B | C |
|---|---|---|---|
| 2016 | 1,52 | 14,36 | 1,06 |
| 2017 | -1,41 | -6,46 | -7,66 |
| 2018 | 10,67 | 20,75 | 10,36 |
| 2019 | -2,45 | -4,16 | 5,03 |
| 2020 | -8,05 | -12,77 | -11,33 |
| 2021 | -1,10 | -4,04 | -7,45 |
| 2022 | 15,06 | 27,65 | 16,52 |
| 2023 | 8,47 | 5,24 | 8,58 |
| 2024 | -0,66 | -2,12 | 1,36 |
| Operazioni per anno | 15-21 | 23-33 | 9-15 |

## Le 21 coppie da sole (regola A, 1 volta il conto, letture in più)
8 chiudono in guadagno; nessuna passa. Rendimento l'anno: EURUSD 1,24% (probabilità 0,59 contando 24 prove; 2 anni in perdita), EURJPY 0,90%, EURCAD 0,53%, AUDCHF 0,25%, EURCHF 0,20%, USDCHF 0,15%, USDSEK 0,13%, EURNZD 0,03%. In perdita: EURAUD -0,04%, GBPCHF -0,08%, EURSEK -0,08%, EURNOK -0,26%, EURDKK -0,26%, NZDCHF -0,28%, CADCHF -0,33%, EURPLN -0,39%, EURCZK -0,44%, CHFJPY -0,60%, EURGBP -0,73%, EURHUF -0,83%, EURTRY -2,00%. Le altre 27 coppie non hanno segnale.

## Sensibilità alle versioni vicine
Il percentile 90 dà lo stesso guadagno medio per giro e lo stesso Sharpe, con più giri; cambia molto quale valuta lo porta (euro nella A, corona nella B). Tenere fino al quinto giorno (C) dimezza lo Sharpe; il guadagno viene quasi solo dal franco.

## Anomalie e possibili errori
* Le regole dicono 45 società dell'euro, l'elenco ne ha 44.
* L'aggiunta alle regole è datata 10:36 UTC ma è salvata alle 10:33. Al momento della richiesta di ripartire non era ancora salvata; ho calcolato i rendimenti solo dopo averla vista in git.
* L'aggiunta parla di «euro e franco»; `dati.minuti` riempie le 28 principali e incroci. Restano i buchi su USDSEK, EURSEK e le emergenti: la corona nel 2023 è giudicata con meno entrate e uscite in ritardo.
* Uscite slittate della A: 3, tutte nel 2023, insieme +1,3% del conto sul 21,0% totale.
* Nessun comando fermato dal blocco. Nel primo giro ho visto i soli nomi dei programmi di altre prove che chiamano `spese.notte`, senza aprirli.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Cosa non è verificato
Date di pagamento vere e cedole di Yahoo contro una seconda fonte; elenco delle società di oggi (chi è sparito manca); la seconda fonte dei prezzi (presa dallo strumento comune, non ricontrollata qui); nessuna revisione indipendente.

## Fatti per la scheda
* Fra marzo e maggio 2023, alle 16:00 di Londra, USDSEK non ha il prezzo entro 5 minuti in 59 giorni su 100; negli altri anni del 2016-2024 al massimo 1,5 (la seconda fonte non copre questa coppia).
* Yahoo (`chart`, `events=div`) dà la data di stacco e non quella di pagamento; 89 società svizzere, svedesi e dell'euro provate rispondono (Roche come `RO.SW`).

## Letture delle regole
Tutte in `AMBIGUITA.md` (17 punti).
