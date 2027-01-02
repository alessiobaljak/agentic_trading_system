# Prova 055: i mesi e i giorni del mese che si ripetono, 48 coppie

Calcolata il 2 gennaio 2027, solo 2016-2024. Conto 10.000 $.

## Riepilogo
**Esame intero: no.** La versione fissata (A) perde dopo le spese e perde già prima delle spese. Nessuna versione passa, nessuna delle 48 coppie da sola passa.

| Condizione (A) | Numero | Serve | Esito |
|---|---|---|---|
| Netto dopo tutte le spese | -10,91% l'anno, -64,59% in nove anni | positivo | no |
| Anni in perdita | 8 su 9 (solo il 2019 in guadagno) | nessuno | no |
| t robusto | -1,55 | da 3 | no |
| Probabilità che non sia fortuna (3 versioni) | 0,041 | da 0,80 | no |

Il 2025-2026 non si apre.

## La prova come è scritta
Regole: `forex/ricerca/prova_055/REGOLE.md` (salvataggio 37f40260, non modificate). Letture scelte: `forex/ricerca/prova_055/AMBIGUITA.md` (scritte alle 09:25 UTC, prima di scaricare i cambi e di ogni rendimento).

## Implementazione
File in `forex/ricerca/prova_055/`: `prepara.py` (cambi della banca centrale tagliati al 31/12/2024 appena letti, prezzo delle 15:00 di Francoforte), `motore.py` (segnale, notizie forti, conto), `controllo_mano.py`, `calcolo.py`, `controllo_dati_prova.py`. Salvataggio di partenza 7cd69185 (il ramo è avanzato durante il lavoro; i programmi di questa prova non sono salvati: niente commit da parte mia). Nessun seme: non c'è niente di casuale (il 55 sceglie solo le operazioni del controllo a mano).
Dati: `forex/ricerca/dati/p055/` (5,6 MB).

## Controllo a mano (prima del calcolo intero)
Tre operazioni scelte a caso fra quelle della versione A. Dettaglio con i prezzi in `forex/ricerca/dati/p055/controllo_mano.txt` (fuori dal repository).

| Caso | Punteggio a mano contro motore | Ora | Spesa a mano contro motore (frazione del conto) | Notte |
|---|---|---|---|---|
| NZDJPY, acquisto di chiusura, 30/8/2024 | uguali (20 settembre passati, ultimo mese usato agosto 2024) | 13:00 di Greenwich, 9:00 di New York, 15:00 di Francoforte | 0,000050621 = 0,000050621 | nessuna posizione |
| EURNOK, vendita (da comprata a venduta), 30/6/2023 | uguali | come sopra | 0,000008383 = 0,000008383 (solo scarto: chi vende non paga la differenza) | venerdì, venduta: -0,000002787 = -0,000002787, cambio in dollari del 29/6 |
| EURHUF, acquisto di chiusura, 29/7/2022 | uguali | come sopra | 0,000163477 = 0,000163477 | nessuna posizione |

In tutti e tre l'apertura del minuto letta a mano è uguale a quella del motore. Notti in più: USDTRY 6/3/2019 (dollaro davanti) ed EURUSD 7/3/2023 (dollaro dietro), nei due versi, uguali allo strumento. La mia prima riga a mano su USDTRY metteva la notte tripla di mercoledì: era sbagliata la riga a mano (per USDTRY è giovedì), corretta.

## Versioni provate
Tre: A (stesso mese, fissata), B (stessa parte del mese), C (A e B insieme). Registro in sola aggiunta: `forex/ricerca/prova_055/varianti.csv` (3 versioni, le loro letture accanto e le 48 coppie da sole). Nessuna esecuzione interrotta.

## Risultati per versione
| | A (fissata) | B | C |
|---|---|---|---|
| Rendimento l'anno | -10,91% | -8,73% | -7,87% |
| Sharpe | -0,52 | -0,43 | -0,57 |
| t robusto | -1,55 | -1,28 | -1,69 |
| Probabilità | 0,041 | 0,070 | 0,028 |
| Discesa più grande | -67,1% | -58,4% | -53,3% |
| Mesi in guadagno su 100 | 46,3 | 43,5 | 49,1 |
| Anni in perdita | 8 | 6 | 7 |
| Ordini l'anno | 306 | 1.275 | 1.537 |
| Posizioni aperte in 9 anni | 1.455 | 6.397 | 5.752 |
| Scambiato l'anno, volte il conto (un lato) | 65 | 285 | 157 |
| Leva massima | 3,58 | 3,41 | 3,23 |
| Per posizione, prima delle spese (% del suo valore) | -0,158 | +0,023 | -0,014 |
| Per posizione, dopo le spese | -0,302 | -0,053 | -0,101 |
| Esame | no | no | no |

### Da dove viene il risultato (media l'anno in % del conto)
| | A | B | C |
|---|---|---|---|
| Movimento dei prezzi (prima di spese e interessi) | -5,09 | +3,21 | -1,00 |
| Differenza fra i prezzi (con commissione) | -1,21 | -5,04 | -2,77 |
| Scarto | -0,38 | -1,42 | -0,79 |
| Interessi incassati | +3,55 | +3,21 | +2,45 |
| Interessi pagati | -6,62 | -7,51 | -5,22 |
| Interessi netti | -3,07 | -4,30 | -2,78 |
| di cui margine dell'intermediario | -4,20 | -3,98 | -3,16 |
| di cui differenza fra i tassi | +1,14 | -0,32 | +0,39 |
| **Netto** | **-9,75** | **-7,55** | **-7,33** |

Queste sono medie semplici; il rendimento composto della prima tabella è diverso.

## Per anno (%)
| Anno | A | B | C |
|---|---|---|---|
| 2016 | -13,36 | -38,73 | -25,07 |
| 2017 | -13,68 | -2,74 | -6,56 |
| 2018 | -10,73 | -1,16 | -3,85 |
| 2019 | +13,68 | +2,67 | +10,42 |
| 2020 | -18,52 | -0,30 | -7,74 |
| 2021 | -22,13 | +2,84 | -8,69 |
| 2022 | -5,98 | -21,16 | -12,56 |
| 2023 | -2,26 | +5,23 | +3,47 |
| 2024 | -19,96 | -14,49 | -15,49 |

## Sensibilità (non decidono)
| Lettura | A: l'anno / t / anni in perdita | B | C |
|---|---|---|---|
| Differenza doppia | -12,01% / -1,74 / 8 | -13,24% / -2,13 / 9 | -10,40% / -2,33 / 7 |
| Lira, 20 punti in più | -12,59% / -1,85 / 8 | -11,33% / -1,77 / 6 | -9,38% / -2,07 / 7 |
| Senza spese né interessi | -6,65% / -0,81 / 7 | +1,64% / +0,54 / 3 | -1,84% / -0,23 / 6 |
| Parte delle 28 (principali e incroci) | -4,63% / -1,03 / 6 | 0,00% / +0,20 / 3 | -1,57% / -0,40 / 5 |
| Parte delle altre 20 | -6,12% / -1,59 / 7 | -8,51% / -2,66 / 8 | -6,22% / -2,55 / 8 |

La lira non cambia l'esito.

## Coppia per coppia (A, ogni coppia da sola, 1 volta il conto)
**11 su 48** in guadagno; 0 passano l'esame; 0 senza anni in perdita; t più alto 1,17; probabilità più alta 0,29 (contando le 48). Mediana -1,56% l'anno. 24 su 48 hanno il movimento dei prezzi positivo prima di spese e interessi. Dentro il gruppo, 14 coppie danno un netto positivo. File: `forex/ricerca/prova_055/per_coppia.csv`.

| Prime cinque | l'anno | t | anni in perdita | Ultime cinque | l'anno | t | anni in perdita |
|---|---|---|---|---|---|---|---|
| USDSEK | +3,56% | 1,17 | 2 | USDMXN | -5,28% | -0,94 | 6 |
| USDCHF | +1,86% | 0,86 | 3 | USDCZK | -5,33% | -1,65 | 4 |
| ZARJPY | +1,46% | 0,51 | 4 | AUDUSD | -6,30% | -1,75 | 7 |
| GBPCHF | +1,45% | 0,63 | 4 | EURTRY | -8,26% | -1,12 | 7 |
| USDZAR | +0,99% | 0,42 | 5 | USDTRY | -10,14% | -1,31 | 5 |

## Accanto, senza decidere
**Per valuta** (metà di ogni coppia a ciascuna, somma dei giorni 2016-2024 in % del conto; il totale di A è -87,74):
* A: positive solo ZAR +3,2, SEK +1,8, DKK +0,4; peggiori TRY -19,1, USD -17,7, EUR -14,9, GBP -10,8.
* B: positive GBP +5,1, CAD +4,8, CHF +1,5, AUD +1,1, SGD +1,0; peggiori USD -26,8, ZAR -14,0.
* C: positive CAD +1,3, CHF +1,0, SEK +0,4; peggiori USD -19,4, TRY -11,6, EUR -10,3.

**Quota da una sola valuta**: con il totale negativo la quota non ha il senso voluto. Nella versione A la valuta con le coppie migliori è ZAR (+6,5% del conto in somma) e la peggiore TRY (-38,3%), su un totale di -87,7%.

**Esposizione netta massima per valuta** (volte il conto): A dollaro 2,50, yen 1,92, sterlina 1,56; B dollaro 2,82, yen 1,88; C dollaro 2,25, yen 1,42.

**Giorni difficili** (netto del giorno / minimo dentro il giorno contro la chiusura precedente, sui prezzi di chiusura di ogni minuto):
| | A | B | C |
|---|---|---|---|
| Perdita peggiore dentro il giorno (24/6/2016) | -14,72% | -21,81% | -17,73% |
| Peggior giorno a chiusura (24/6/2016) | -9,62% | -14,19% | -11,58% |
| 7/10/2016 | -0,25 / -0,58 | +1,67 / -0,07 | +0,72 / -0,07 |
| 3/1/2019 | -0,65 / -1,12 | -0,03 / -3,45 | -0,34 / -0,45 |
| 5/8/2024 | +3,11 / -0,13 | +1,19 / -0,51 | +2,17 / 0,00 |

## Anomalie e possibili errori
* Il conto a mente delle regole torna sulle quantità (circa 32 volte il conto andata e ritorno in A, margine 4,2% contro 4,1% previsto; differenza e scarto 1,6% contro 1,3%): il rendimento lordo ipotizzato (+9,6%) non c'è, è -5,1%.
* Ordini eseguiti oltre 5 minuti dopo le 15:00: 219 in A, 666 in B (mediana 60 minuti, 158 oltre due ore, massimo 7.742 minuti per la settimana mancante di febbraio 2017; 546 nel 2023). 154 ordini di B sono finiti in un giorno diverso da quello deciso.
* Coppie-giorno senza nessun prezzo: 59 su 112.128 (chiusura ripetuta, interessi contati).
* Nelle settimane in cui l'ora legale di Stati Uniti ed Europa non coincide le 15:00 di Francoforte sono le 10:00 di New York: la spesa va per 3 (applicato).
* Nessun difetto trovato negli strumenti comuni. Nessun comando fermato dai blocchi. Non ho aperto file di altre prove (in un `git status` sono comparsi solo i nomi dei file non salvati di un'altra cartella di prova).

## Versioni non previste che proporrei (non eseguite)
Nessuna. Girare il verso dopo aver visto il risultato sarebbe adattamento, e per quell'idea il 2016-2024 non sarebbe più pulito.

## Domande aperte
Nessuna che cambi l'esito.

## Che cosa non è verificato
* Nessuna revisione indipendente.
* La corrispondenza fra i cambi della banca centrale e i prezzi a un minuto non l'ho ricontrollata (vale il controllo del README).
* La perdita dentro il giorno usa le chiusure dei minuti, non i massimi e minimi; nei buchi del 2023 non si vede.
* 15 gennaio 2015: non calcolato, è fuori dal periodo.
* Che la fonte scientifica non parli di valute: ripreso dalle regole, non confermato.

## Fatti per la scheda
1. Cambi giornalieri della Banca centrale europea: la lira turca comincia il 3 gennaio 2005 e il peso messicano il 2 gennaio 2008; le altre 16 valute delle 48 coppie dal 1999 al 2024 non hanno buchi.
2. Nelle settimane in cui l'ora legale di Stati Uniti ed Europa non coincide (marzo, e fine ottobre) le 15:00 di Francoforte sono le 10:00 di New York: lì la spesa va per 3.
3. Il margine dell'intermediario su 3,2 volte il conto tenuto ogni notte su coppie miste, emergenti comprese, costa circa il 4% l'anno.

## Letture delle regole che ho dovuto scegliere
Tutte in `forex/ricerca/prova_055/AMBIGUITA.md`. Le principali: la fine del mese o della parte che cade il giorno di decisione è nella finestra; B ha un minimo di 60 mesi; "le 28" e "le altre 20" sono la parte di quelle coppie dentro la stessa strategia, non una nuova classifica; il valore nuovo è 0,2 per il conto della chiusura precedente e si riporta a quel valore a ogni data di ribilancio.
