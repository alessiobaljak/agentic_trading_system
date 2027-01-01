# Prova 019: risultati (2016-2024)

## Riepilogo
**Esame intero: no**, in tutte e tre le durate e in tutti i gruppi. Nessuna delle 48 coppie passa da sola. La versione che decide (candele di 1 ora, 32 coppie) perde in tutti i nove anni: prima delle spese ogni operazione vale circa zero (-0,004%), le spese ne costano 0,039%.

## La prova come è scritta
`REGOLE.md` (salvata in git, ultimo salvataggio all'inizio del lavoro: 12734213). Rientro dentro le bande su candele di 1, 2 o 4 ore nei giorni senza tendenza, ingresso fra le 03 e le 12 di New York, chiusura entro le 16:00. Letture in `AMBIGUITA.md`, chiuse alle 13:21 UTC del 1° gennaio 2027, prima di ogni guadagno.

## Implementazione (non salvata in git)
`motore.py` (regole per coppia), `conti.py` (gruppi, coppie da sole, esame), `controllo.py` (controllo a mano), `buchi.py` (prezzi mancanti). Nessun seme: il calcolo non ha parti casuali (il seme 19 serve solo a scegliere le operazioni del controllo a mano).
Rifare: `python3 -m forex.ricerca.prova_019.conti`.

## Controllo a mano (prima del calcolo intero)
Operazioni rifatte partendo dai minuti, con un calcolo separato (candele, bande, filtro della tendenza, livelli, spese, interessi). Tutte uguali al motore.

| Coppia, candela | Ora del segnale (New York) | Lato | Uscita | Netto a mano = motore |
|---|---|---|---|---|
| EURUSD, 1 ora | 11 nov 2020, 11:00 (16:00 di Greenwich) | compra | fine giornata, 16:00 | +0,1727% |
| GBPJPY, 2 ore | 30 dic 2020, 09:00 (14:00) | vende | protezione, 10:53, toccata sul prezzo d'acquisto | -0,2477% |
| USDCAD, 4 ore | 8 giu 2018, 09:00 (13:00) | vende | obiettivo, 10:33 | +0,3085% |
| AUDNZD, 1 ora | 19 feb 2024, 05:00 (10:00) | compra | protezione, 08:55 | -0,1003% |
| EURHUF, 1 ora | 19 mag 2023, 05:00 (09:00) | vende | lunedì 22, 02:00: prezzi mancanti da venerdì, spese per 3 (7:00 di Londra) | +0,0695% più una notte |

Notte: venduto l'euro (tasso 3,25%) contro fiorino (13%), margine 2%: si incassa (13 - 3,25 - 2) / 360 = 0,0215%, uguale al motore. La notte tripla del mercoledì o giovedì non è stata controllata a mano.
Il primo avvio del controllo si è fermato per un errore di tipo nel programma, prima di ogni risultato (registrato).

## Versioni provate
Tre: A (1 ora, fissata), B (2 ore), C (4 ore). Registro `varianti.csv` (comprese le righe dei gruppi, delle coppie da sole, della differenza doppia e del controllo).

## Risultati per durata

### Le 32 coppie (la lettura che decide è la A)
| | A: 1 ora | B: 2 ore | C: 4 ore |
|---|---|---|---|
| Rendimento l'anno | -19,0% | -7,6% | -3,2% |
| Discesa più grande | -85,2% | -51,1% | -25,3% |
| Sharpe | -5,91 | -2,74 | -1,39 |
| t robusto (serve 3) | -16,7 | -8,1 | -4,2 |
| Probabilità (serve 0,80) | 0,00 | 0,00 | 0,00 |
| Netto positivo | no | no | no |
| Anni in perdita | 9 su 9 | 9 su 9 | 7 su 9 |
| Mesi in guadagno su 100 | 2,8 | 18,5 | 34,3 |
| Operazioni (in un anno) | 17.616 (1.960) | 8.420 (936) | 3.457 (384) |
| Operazioni in guadagno su 100 | 36,9 | 40,3 | 41,7 |
| Lordo medio per operazione | -0,004% | +0,007% | +0,004% |
| Differenza fra i prezzi, media | 0,034% | 0,036% | 0,033% |
| Scarto, media | 0,004% | 0,005% | 0,004% |
| Netto medio per operazione | -0,043% | -0,033% | -0,033% |
| Sul conto, somma 9 anni: lordo / differenza / scarto | -18% / -151% / -20% | +14% / -75% / -10% | +3% / -29% / -4% |
| Interessi: incassati / pagati (notti) | +0,016% / -0,018% (13) | +0,042% / -0,039% (37) | +0,007% / -0,030% (23) |
| Uscite: obiettivo / protezione / fine giornata | 26% / 52% / 21% | 21% / 40% / 39% | 16% / 33% / 50% |
| Rendimento l'anno con differenza doppia | -21,1% | -11,7% | -6,3% |
| Leva massima | 5,0 | 4,25 | 3,75 |
| Perdita peggiore dentro il giorno | -1,54% (11 feb 2016) | -1,72% (24 giu 2016) | -1,73% (24 giu 2016) |
| Giorno peggiore alle 17:00 | -1,22% (4 nov 2022) | -1,31% (20 dic 2022) | -1,13% (26 ott 2022) |

### Rendimento per anno, 32 coppie
| Anno | A | B | C |
|---|---|---|---|
| 2016 | -19,7% | -10,2% | -4,2% |
| 2017 | -21,7% | -10,7% | -3,4% |
| 2018 | -14,2% | -5,7% | -6,2% |
| 2019 | -16,5% | -7,5% | -0,0% |
| 2020 | -18,7% | -4,7% | -4,6% |
| 2021 | -23,9% | -6,0% | +0,3% |
| 2022 | -25,9% | -11,5% | -5,5% |
| 2023 | -12,7% | -2,9% | +1,8% |
| 2024 | -16,5% | -8,3% | -6,4% |

Il 2023 ha meno operazioni per i buchi dei prezzi.

### Altri gruppi (esame intero: no in tutti)
| Gruppo, durata | l'anno | Sharpe | t | prob. | anni in perdita | mesi in guadagno su 100 | lordo / netto per operazione |
|---|---|---|---|---|---|---|---|
| Altre 16, A (lettura 2) | -11,7% | -5,52 | -14,1 | 0,00 | 9 | 5,6 | -0,013% / -0,110% |
| Altre 16, B | -6,4% | -3,66 | -10,3 | 0,00 | 9 | 12,0 | -0,015% / -0,114% |
| Altre 16, C | -4,0% | -2,99 | -8,9 | 0,00 | 9 | 13,0 | -0,053% / -0,144% |
| Emergenti, A / B / C | -10,3% / -5,4% / -3,5% | -5,17 / -3,38 / -2,90 | -13,3 / -9,6 / -8,5 | 0,00 | 9 | 4,6 / 13,9 / 8,3 | netto -0,12% / -0,13% / -0,18% |
| Tutte 48, A / B / C | -28,4% / -13,4% / -7,0% | -7,41 / -3,89 / -2,45 | -19,5 / -11,0 / -7,3 | 0,00 | 9 | 0,0 / 13,9 / 21,3 | netto -0,055% / -0,049% / -0,058% |

Nelle altre 16 la differenza doppia perde un po' meno in A perché il filtro della distanza scarta più operazioni.

### Ogni coppia da sola (posizione 1 volta il conto, 2016-2024, guadagno composto)
| Durata | Coppie in guadagno su 48 | Con lordo medio positivo | Prime cinque | Ultime cinque |
|---|---|---|---|---|
| 1 ora | 0 | 16 | EURDKK 0,0% (nessuna operazione), USDHKD 0,0% (nessuna), USDCAD -5,9%, EURCZK -7,7%, USDJPY -10,7% | EURNOK -32,7%, USDNOK -34,2%, EURTRY -37,6%, USDZAR -51,0%, ZARJPY -56,9% |
| 2 ore | 1 | 29 | USDHKD +0,1% (2 operazioni), EURDKK 0,0% (nessuna), GBPAUD -0,0%, USDMXN -1,6%, EURSEK -2,6% | USDCZK -17,2%, USDPLN -18,7%, USDHUF -25,3%, USDZAR -27,3%, ZARJPY -31,7% |
| 4 ore | 3 | 20 | USDCAD +6,6%, USDCHF +1,6%, EURJPY +1,2%, EURDKK 0,0% (nessuna), USDHKD -0,1% | USDZAR -11,9%, USDTRY -12,0%, EURTRY -12,5%, USDHUF -12,5%, ZARJPY -26,6% |

Lettura 3 (solo 1 ora, 144 prove nella probabilità): nessuna passa, probabilità massima 0,00. La migliore in assoluto, USDCAD a 4 ore (t 2,28, probabilità 0,30, 99 operazioni, 2016 in perdita), è solo riportata.

### Accanto, senza decidere (32 coppie)
| Giorno | A | B | C |
|---|---|---|---|
| 15 gennaio 2015 | non è nei dati | | |
| 7 ottobre 2016 | -0,29% | -0,24% | +0,23% |
| 3 gennaio 2019 | +0,09% | +0,03% | +0,19% |
| 5 agosto 2024 | -0,07% | -0,16% | 0,00% |

Quota del guadagno da una sola valuta: non si applica, non c'è guadagno; togliendo una qualunque valuta il conto resta negativo.
Lira: l'interesse più alto di 20 punti non cambia niente (nessuna notte rilevante).

### Per ora di ingresso e per lato (32 coppie, A)
Il netto medio è negativo in tutte le ore (da -0,034% alle 12 a -0,078% alle 7) e nei due lati (compra -0,037%, vende -0,048%). Con la differenza doppia: 10.708 operazioni, netto medio -0,079%.

## Sensibilità alle versioni vicine
Candele più lunghe fanno meno operazioni e perdono meno in totale; il netto per operazione resta intorno a -0,03%. Nessuna durata copre le spese.

## Prezzi mancanti e conteggi
| | A | B | C |
|---|---|---|---|
| Giorni con segnale, 48 coppie (in un anno) | 39.339 (4.371) | 15.283 (1.698) | 5.172 (575) |
| Candele sottili nella finestra (48) | 8.298 | in `esami.json` | in `esami.json` |
| Senza prezzo entro 5 minuti nel 2023 (48) | 204 su 3.121 | 250 su 1.575 | 75 su 528 |
| Negli altri otto anni insieme | 7 | 2 | 1 |

I conteggi coincidono con le stime delle regole (4.400, 1.700, 590). Dettaglio in `giorni_saltati.csv`.

## Anomalie e possibili errori
1. Il filtro della distanza usa la tabella delle differenze (che contiene anni futuri), come chiede la regola e contro la scelta fissa del README. Effetto piccolo, e non salva il risultato.
2. 54 operazioni (A, 32 coppie) nascono già oltre la protezione e si chiudono nel primo minuto pagando le spese.
3. Chiusure di fine giornata arrivate tardi per buchi dei prezzi: 17 (A), 42 (B), 25 (C) nelle 32 coppie.
4. Un primo comando è stato fermato dal blocco delle prove indipendenti (elencava i file e leggeva le tabelle comuni, fra cui `controllo_dati.csv`). Non l'ho rifatto: il controllo dei dati comune non è stato letto. Tutti i prezzi richiesti si sono caricati senza errori.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Che cosa non è verificato
Il controllo comune dei dati (vedi sopra); la notte tripla a mano; le ore delle notizie senza calendario; lo scarto (stima); nessuna revisione indipendente del programma; test del repository non lanciati (nessun file comune toccato). Il 2025-2026 non è stato letto.

## Fatti per la scheda
1. Nel 2023, fra le 03 e le 12 di New York, alla fine di una candela di 1, 2 o 4 ore il prezzo manca entro 5 minuti da 6 a 16 volte su 100; negli altri anni quasi mai.
2. I buchi possono durare dal venerdì mattina al lunedì (EURHUF, 19-22 maggio 2023): anche una regola in giornata può pagare o incassare una notte.

## Letture delle regole
Tutte in `AMBIGUITA.md`.

## Nota della sessione principale (1° gennaio 2027)
Nella tabella delle coppie da sole i numeri sono il guadagno **di tutti i nove anni**, non di un anno: i rendimenti annui sono nella colonna `rendimento_annuo` di `per_coppia.csv` (il più alto con 4 ore è USDCAD, +0,71% l'anno; il più basso con 1 ora ZARJPY). Gli esiti non cambiano.
