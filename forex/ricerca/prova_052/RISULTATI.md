# Prova 52: il cambio fissato dalla Cina e dollaro australiano e neozelandese

## Riepilogo
**Esame intero: no.** Versione fissata A, AUDUSD e NZDUSD, 2016-2024.

| Condizione dell'esame | Richiesto | Versione A | Esito |
|---|---|---|---|
| Guadagno netto dopo le spese | positivo | -19,1% l'anno composto | no |
| Nessun anno in perdita | 0 | 9 anni su 9 in perdita (2016-2024) | no |
| t robusto | almeno 3 | -5,21 | no |
| Probabilità che non sia fortuna (3 versioni) | almeno 0,80 | 0,00 | no |

Mesi in guadagno su 100: 25,9. Già prima delle spese il risultato è negativo (-0,025% medio per operazione).

## La prova come è scritta
File `/home/user/agentic_trading_system/forex/ricerca/prova_052/REGOLE.md` (salvataggio di riferimento c2f36927). Sorpresa del cambio fissato rispetto al movimento del dollaro della notte; yuan più debole: si vendono dollaro australiano e neozelandese; entrata alle 9:20 e uscita alle 16:30 di Pechino; 1,5 volte il conto per coppia; nessuna protezione. Letture in `AMBIGUITA.md` (chiuse prima di ogni rendimento).

## Implementazione
File nella cartella della prova, non salvati in git (nessun commit): `motore.py` (segnale, operazioni, spese), `controlli.py` (dati e controllo a mano), `calcolo.py` (calcolo intero). Strumenti comuni usati senza modifiche: `dati.py`, `spese.py`, `esame.py`.

### Controlli dei dati
* Cambi fissati: 2.188 giorni nel 2016-2024, come nelle regole; nessun doppione, nessun fine settimana. Quattro date note coincidono con i valori che ricordo (non è una seconda fonte).
* Conteggio dei segnali della versione B per anno: 162, 93, 140, 85, 160, 109, 148, 79, 105, uguale a quello delle regole.
* Versione A, segnali per anno: 154, 96, 147, 93, 154, 106, 144, 87, 90 (1.071 giorni, circa 119 l'anno).
* Movimento del dollaro mancante in 6 giorni (25-26 dicembre 2017, 27-28 maggio 2019, 7 e 10 aprile 2023).
* Legame fra variazione del cambio fissato e movimento del dollaro: positivo ogni anno, fra 0,36 e 0,74.
* Operazioni saltate per prezzo mancante: 2 (versione B, le due coppie, 25 dicembre 2017).
* Uscite in ritardo nel gruppo: versione A 6 (25 dicembre 2019, 30 novembre 2020, 31 maggio 2021), B 2, C 1 di meno di 5 minuti. Quelle lunghe pagano la notte.

### Controllo a mano di tre operazioni (seme 52), prima del calcolo intero
| Coppia e giorno | Lato | Ore di Greenwich | Spesa per 3 | Notte | Guadagno netto a mano e dal motore |
|---|---|---|---|---|---|
| AUDUSD 28 dicembre 2020 | comprata | 01:20-08:30 | no | 0 | +0,1484% uguale |
| NZDUSD 23 aprile 2018 | venduta | 01:20-08:30 | sì all'uscita (9:30 di Londra) | 0 | +0,0686% uguale |
| NZDUSD 27 ottobre 2020 | venduta | 01:20-08:30 | no | 0 | -0,0884% uguale |

Verificati ora di New York e di Londra, prezzo di entrata e uscita, differenza all'ora in cui si compra, scarto sui due ordini. Il controllo a mano usa le stesse funzioni delle spese (`spese.differenza`) e delle ore per 3 (`motore.forti`), di cui ha controllato l'esito. Nessuna protezione esiste in questa prova; nessuna delle tre ha una notte, quindi il segno degli interessi è controllato a parte: AUDUSD comprata e EURAUD venduta di mercoledì (notte tripla) coincidono con il conto dai tassi.

## Versioni provate
Tre, quelle dichiarate: **A** (fissata), **B** (variazione grezza), **C** (uscita alle 10:20 di Pechino). Registro: `varianti.csv` (20 righe: le tre versioni, lo stesso con differenza doppia, le letture a 10 e 12 coppie, le 12 coppie da sole).

## Risultati per versione (AUDUSD e NZDUSD)

| | A | B | C |
|---|---|---|---|
| Operazioni | 2.142 | 2.160 | 2.142 |
| Rendimento l'anno | -19,1% | -19,7% | -10,5% |
| Discesa più grande | -85,5% | -86,6% | -63,7% |
| Sharpe (260 giorni) | -1,78 | -1,84 | -2,01 |
| t robusto | -5,21 | -5,50 | -6,04 |
| Probabilità | 0,00 | 0,00 | 0,00 |
| Mesi in guadagno su 100 | 25,9 | 24,1 | 22,2 |
| Anni in perdita | tutti | tutti | tutti |
| Esame | no | no | no |
| Medio per operazione prima delle spese | -0,025% | -0,026% | -0,003% |
| Medio per operazione dopo le spese | -0,057% | -0,059% | -0,031% |
| Somma prima delle spese, conto l'anno | -8,8% | -9,5% | -1,1% |
| Differenza fra i prezzi, conto l'anno | 9,8% | 9,9% | 8,4% |
| Scarto, conto l'anno | 1,8% | 1,8% | 1,4% |
| Somma netta, conto l'anno | -20,5% | -21,2% | -11,0% |
| Interessi pagati, 9 anni, sul conto | 0,050% (6 operazioni) | 0,006% (2) | 0 |
| Interessi incassati | 0 | 0 | 0 |
| Con differenza doppia, l'anno | -26,7% | -27,3% | -17,8% |
| Leva massima | 3 | 3 | 3 |
| Peggiore dentro il giorno | -8,7% (20 marzo 2020) | -9,3% (9 marzo 2020) | -3,8% (20 marzo 2020) |
| Peggiore giorno chiuso | -5,5% | -5,5% | -3,2% |

### Per anno (conto composto)
| Anno | A | B | C | Altre 10 (A) | Tutte le 12 (A) |
|---|---|---|---|---|---|
| 2016 | -32,9% | -20,6% | -11,5% | -48,9% | -48,9% |
| 2017 | -7,2% | -13,8% | -7,5% | -16,2% | -15,5% |
| 2018 | -31,5% | -25,2% | -18,1% | -48,0% | -47,8% |
| 2019 | -8,9% | -12,5% | -4,3% | -22,5% | -21,2% |
| 2020 | -12,0% | -26,8% | -8,4% | -22,3% | -21,9% |
| 2021 | -16,0% | -14,8% | -10,4% | -22,7% | -23,2% |
| 2022 | -21,0% | -26,3% | -15,4% | -34,5% | -34,3% |
| 2023 | -16,9% | -11,4% | -8,6% | -13,7% | -16,0% |
| 2024 | -20,9% | -23,8% | -9,7% | -29,0% | -29,6% |

### I due versi (senza decidere)
| | A comprate | A vendute | B comprate | B vendute | C comprate | C vendute |
|---|---|---|---|---|---|---|
| Operazioni | 1.096 | 1.046 | 1.048 | 1.112 | 1.096 | 1.046 |
| Lordo medio | -0,000% | -0,050% | -0,008% | -0,044% | +0,003% | -0,010% |
| Netto medio | -0,029% | -0,087% | -0,036% | -0,080% | -0,024% | -0,038% |

### Giorni scelti, netto del gruppo (il 15 gennaio 2015 è prima del segnale)
| Giorno | A | B | C |
|---|---|---|---|
| 7 ottobre 2016 | nessuna operazione | nessuna | nessuna |
| 3 gennaio 2019 | nessuna operazione | -1,69% | nessuna |
| 5 agosto 2024 | +1,39% | -1,55% | -0,02% |

### Per coppia e per valuta
Non c'è guadagno da attribuire. La perdita della versione A viene per 53 su 100 da AUDUSD (dollaro australiano) e per 47 su 100 da NZDUSD; B 52 e 48; C 53 e 47.
Agosto 2019 è positivo (A +3,8% in somma, B +3,0%, C +1,5%): il guadagno di quel mese non cambia l'esito. Senza i 10 giorni migliori la somma peggiora da -184% a -218% (A).

## Altre letture (versione A, non decidono)
| | Operazioni | Lordo medio | Netto medio | Rendimento l'anno | Sharpe | t | Discesa | Mesi su 100 | Esame |
|---|---|---|---|---|---|---|---|---|---|
| Altre 10 (0,5 volte ciascuna) | 10.710 | -0,018% | -0,057% | -29,8% | -2,22 | -6,14 | -96,1% | 20,4 | no |
| Tutte le 12 (5/12 ciascuna) | 12.852 | -0,019% | -0,057% | -29,8% | -2,18 | -6,05 | -96,1% | 22,2 | no |

## Coppie da sole (1 volta il conto, 12 Sharpe)
**Chiudono in guadagno da sole: 0 su 12.** Nessuna passa. Dettaglio in `per_coppia.csv`.

| Coppia | Rendimento l'anno | Coppia | Rendimento l'anno |
|---|---|---|---|
| AUDUSD | -7,1% | EURNZD | -5,7% |
| NZDUSD | -6,2% | GBPAUD | -7,5% |
| AUDCAD | -6,8% | GBPNZD | -7,2% |
| AUDCHF | -8,3% | NZDCAD | -6,4% |
| AUDJPY | -5,8% | NZDCHF | -7,6% |
| EURAUD | -6,3% | NZDJPY | -5,1% |

AUDJPY ha un anno non in perdita (2022); le altre perdono tutti gli anni.

## Sensibilità alle versioni vicine
B (senza togliere la parte del dollaro) è come A. C (un'ora sola) perde meno in conto perché prima delle spese è quasi a zero, ma le spese restano intere: t più basso di tutte.

## Anomalie e possibili errori
* Nessun errore trovato negli strumenti comuni.
* In tre giorni di festa (25 dicembre 2019, 30 novembre 2020, 31 maggio 2021) c'è il prezzo di entrata ma non quello di uscita: uscita fra le 22:04 e le 00:00 di Greenwich, con una notte.
* Il primo comando della sessione è stato fermato dal blocco delle prove indipendenti: oltre alla scheda, alle regole e ai file miei conteneva la lettura degli strumenti comuni e l'elenco delle cartelle della ricerca e dei dati. L'elenco non l'ho ripetuto; ho riletto solo i miei file e gli strumenti comuni con lo strumento di lettura.

## Cosa non è verificato
* Il cambio fissato non è confrontato con una seconda fonte in modo sistematico (le regole citano solo i primi giorni del 2016).
* L'ora di pubblicazione (9:15) è presa dalle regole: la fonte dà solo la data.
* Lo scarto è una stima; la differenza fra i prezzi viene dai mesi a campione.
* Il controllo a mano non copre un'operazione con la notte né un incrocio.
* Nessuna revisione indipendente; il 2025-2026 non è stato né scaricato né letto.

## Versioni non previste che proporrei (non eseguite)
Nessuna. Il segno negativo prima delle spese non è un motivo per provare il verso contrario: sarebbe scelto dopo aver visto il risultato.

## Domande aperte
Nessuna che blocchi la chiusura.

## Fatti per la scheda
* La variazione del cambio fissato dalla Cina segue il movimento del dollaro nelle 24 ore prima (dalle 9:00 alle 9:00 di Pechino): legame positivo ogni anno 2016-2024, fra 0,36 e 0,74.
* Le 16:30 di Pechino sono le 9:30 di Londra con l'ora legale britannica: fino al 2019 in quei mesi la spesa va per 3.
* Il 25 dicembre 2019, il 30 novembre 2020 e il 31 maggio 2021 AUDUSD e NZDUSD hanno prezzi alle 9:20 di Pechino ma non alle 16:30: il primo dopo arriva fra le 22:00 e le 00:00 di Greenwich.

## Letture delle regole che ho scelto
Sono le undici di `AMBIGUITA.md`. Le principali: prezzo delle 9:00 preso alla chiusura del minuto delle 8:59; il cambio fissato non triplica le spese dell'entrata; le altre 10 coppie a 0,5 volte ciascuna; letture a 10, 12 coppie e coppie da sole solo per la versione A.
