# Prova 076: risultati (2016-2024)

Calcolo del 2 gennaio 2027. Il 2025-2026 non è stato aperto.

## Riepilogo
**Esame intero: no**, in tutte e tre le versioni: guadagno netto negativo, anni in perdita, t e probabilità sotto le soglie.

La versione fissata (A) perde il 3,14% l'anno, con una discesa massima del 27,1%. Perde **prima** di ogni spesa (somma sul conto -14,6 punti) e le spese e gli interessi aggiungono altri -12,6 punti. Nella settimana dopo un segnale il franco, senza leva e senza spese, si muove contro in media dello 0,068% (favorevole nel 50% dei casi su 156 settimane-coppia). Le regole ipotizzavano +0,10%.

| Condizione (versione A) | Numero | Esito |
|---|---|---|
| Guadagno netto positivo | -24,9% in nove anni | no |
| Nessun anno in perdita | in perdita 2016, 2017, 2019, 2023, 2024; il 2018 è fermo | no |
| t robusto almeno 3 | -1,42 | no |
| Probabilità almeno 0,80 (tre versioni) | 0,04 | no |

Il 2018 è fermo (nessun segnale) e `esame.py` lo conta in perdita. Non è l'unico motivo del «no»: ci sono cinque anni in perdita con operazioni e le altre tre condizioni non passano.

## La prova come è scritta
Regole in `forex/ricerca/prova_076/REGOLE.md` (commit 59f131f7). Depositi a vista totali presso la banca centrale svizzera: se fra un venerdì e il precedente salgono di almeno la soglia, il martedì dopo alle 13:00 di Londra si vendono EURCHF e USDCHF, 1,5 volte il conto ciascuna, per una settimana, rinnovando senza toccare se il segnale resta acceso.

## Implementazione
File in `forex/ricerca/prova_076/`, non ancora salvati in git (commit di partenza 59f131f7).
* `comune.py` (dati e segnale), `controllo_dati.py`, `calcolo.py` (motore), `controllo_mano.py`, `esegui.py`.
* `AMBIGUITA.md`: letture scelte e posto di ogni spesa.
* Dati dei depositi in `forex/ricerca/dati/p076/` (0,5 MB).

### Controlli sui dati, prima di ogni rendimento
| Controllo | Esito |
|---|---|
| Ogni venerdì dal 25/12/2015 al 27/12/2024 ha il totale | superato: 471 su 471 (470 nel 2016-2024) |
| Otto valori delle agenzie entro 0,15 miliardi | superato: 8 su 8, scarto massimo 0,050 |
| Conta delle settimane con segnale | 78 (soglia 2) e 138 (soglia 1), uguali alle regole |
| Prezzo entro 5 minuti dalle 13:00 di Londra di martedì | mancano da 2 a 3 martedì su 470 per coppia; nessuna settimana con segnale saltata nel gruppo |
| Riunioni di banche centrali entro 5 minuti dalle 13:00 di un martedì | nessuna |

### Controllo a mano (tre operazioni a caso, seme 76, prima del calcolo intero)
Rifatte dai minuti in `controllo_mano.py`, con le notti contate una per una. Nessuna protezione nella prova.

| Coppia e lato | Venerdì del segnale (salita in miliardi) | Entrata e uscita, ora di Londra | Differenza | Scarto a ordine | Notti (giorni) | Interessi | Netto a mano | Netto del motore |
|---|---|---|---|---|---|---|---|---|
| EURCHF venduta | 17/03/2023 (4,349) | 21/03/2023 13:00 - 04/04/2023 13:00 | 0,0153% | 0,002% | 10 | -0,0903% | -0,0286% | -0,0286% |
| USDCHF venduta | 02/02/2024 (9,031) | 06/02/2024 13:00 - 13/02/2024 13:00 | 0,0163% | 0,002% | 5 | -0,0851% | -0,8574% | -0,8574% |
| CHFJPY comprata | 22/04/2022 (2,529) | 26/04/2022 13:00 - 03/05/2022 13:00 | 0,0244% | 0,002% | 5 | -0,0272% | +0,1514% | +0,1514% |

## Versioni provate
Tre (A, B, C), più le sette letture per coppia con la regola A. Registro: `forex/ricerca/prova_076/varianti.csv` (10 righe). Nessun errore e nessuna corsa interrotta nel calcolo intero.

## Risultati per versione
| | A (soglia 2) | B (soglia 1) | C (soglia 2 fino al 16/09/2022) |
|---|---|---|---|
| Operazioni (una per coppia e per serie di settimane) | 78 | 102 | 42 |
| Settimane in posizione | 78 | 138 | 53 |
| Rendimento l'anno | -3,14% | -3,70% | -1,09% |
| Guadagno totale | -24,9% | -28,7% | -9,4% |
| Discesa più grande | -27,1% | -31,1% | -20,9% |
| Sharpe | -0,47 | -0,43 | -0,19 |
| t robusto | -1,42 | -1,30 | -0,57 |
| Probabilità che non sia fortuna | 0,04 | 0,05 | 0,17 |
| Mesi in guadagno su 100 (tutti i 108 mesi) | 14,8 | 23,1 | 10,2 |
| Mesi in guadagno / mesi con posizione | 16 / 45 | 25 / 67 | 11 / 27 |
| Media a settimana in posizione, sul conto, prima delle spese | -0,187% | -0,087% | -0,056% |
| Media a settimana in posizione, sul conto, dopo tutto | -0,349% | -0,234% | -0,172% |
| Media a operazione, sulla posizione, prima / dopo | -0,125% / -0,233% | -0,078% / -0,211% | -0,047% / -0,145% |
| Movimento di prezzo (somma sul conto, punti) | -14,61 | -11,98 | -2,95 |
| Differenza fra i prezzi (punti) | -1,99 | -2,61 | -1,10 |
| Scarto (punti) | -0,47 | -0,61 | -0,25 |
| Interessi, differenza dei tassi (punti) | -6,76 | -11,00 | -2,50 |
| Interessi, margine dell'intermediario (punti) | -3,41 | -6,04 | -2,32 |
| Notti pagate / incassate (punti) | -10,17 / 0 | -17,03 / 0 | -4,82 / 0 |
| Leva massima | 3,0 | 3,0 | 3,0 |
| Peggior giorno alle 17:00 di New York | -2,56% (19/08/2020) | -3,07% (22/09/2022) | -2,56% (19/08/2020) |
| Peggior perdita dentro il giorno | -3,06% (21/09/2023) | -5,97% (22/09/2022) | -2,93% (10/03/2020) |
| Con differenza doppia: rendimento l'anno, t | -3,35%, -1,52 | -3,98%, -1,41 | -1,22%, -0,64 |
| Scritta dell'esame | no | no | no |

Le somme in punti non sono composte: per questo la loro somma (A: -27,2) non coincide con il guadagno composto (-24,9%).

### Per anno
| Anno | A | B | C |
|---|---|---|---|
| 2016 | -11,12% | -18,58% | -11,12% |
| 2017 | -6,27% | -0,65% | -6,27% |
| 2018 | fermo | +0,36% | fermo |
| 2019 | -3,59% | +2,33% | -3,59% |
| 2020 | +5,06% | +2,89% | +5,06% |
| 2021 | +0,28% | -0,48% | +0,28% |
| 2022 | +7,06% | -0,49% | +7,06% |
| 2023 | -4,93% | -4,77% | fermo |
| 2024 | -12,81% | -11,59% | fermo |

Anni fermi: A il 2018; B nessuno; C il 2018, il 2023 e il 2024. In C i fermi non sono l'unico motivo del «no» (2016, 2017, 2019 in perdita, netto negativo).

### Per coppia e per valuta (versione A, somma dei guadagni giornalieri in punti)
| Anno | EURCHF | USDCHF |
|---|---|---|
| 2016 | -2,91 | -8,72 |
| 2017 | -4,21 | -2,10 |
| 2018 | 0 | 0 |
| 2019 | +0,23 | -3,79 |
| 2020 | -2,36 | +7,75 |
| 2021 | -0,25 | +0,58 |
| 2022 | +5,86 | +1,20 |
| 2023 | -1,62 | -3,13 |
| 2024 | -4,67 | -8,72 |
| Totale | -9,93 | -16,92 |

Non c'è un guadagno da dividere fra le valute. Il franco sta in tutte e due le coppie; della perdita, USDCHF fa circa due terzi ed EURCHF un terzo. Dettaglio in `per_coppia.csv`.

### Ogni coppia col franco da sola (regola A, quota 1, probabilità contando le sette)
| Coppia | Rendimento l'anno | Movimento di prezzo (punti) | Netto (punti, non composto) | t | Probabilità | Anni in perdita (il 2018 è fermo) |
|---|---|---|---|---|---|---|
| EURCHF | -0,75% | -3,36 | -6,65 | -1,06 | 0,01 | 2016, 2017, 2018, 2020, 2021, 2023, 2024 |
| USDCHF | -1,31% | -6,37 | -11,51 | -1,20 | 0,00 | 2016, 2017, 2018, 2019, 2023, 2024 |
| GBPCHF | -0,35% | +2,63 | -2,40 | -0,17 | 0,08 | 2017, 2018, 2019, 2023, 2024 |
| AUDCHF | -1,12% | -4,25 | -9,69 | -0,65 | 0,03 | 2016, 2017, 2018, 2019, 2020, 2022 |
| CADCHF | -0,62% | +0,26 | -5,20 | -0,44 | 0,03 | 2016, 2018, 2019, 2022, 2024 |
| NZDCHF | +0,82% | +14,33 | +7,78 | 0,65 | 0,22 | 2016, 2018, 2019 |
| CHFJPY | +2,36% | +23,27 | +21,30 | 1,71 | 0,60 | 2018, 2019 |

In guadagno da sole 2 su 7 (NZDCHF e CHFJPY); nessuna passa l'esame.

### Movimento lordo nella settimana dopo un segnale (senza leva, senza spese, segno a favore di chi compra franchi)
* Gruppo: media -0,068%, mediana -0,002%, favorevoli 50 su 100, 156 settimane-coppia.
* Per coppia: EURCHF -0,045%, USDCHF -0,092%, GBPCHF +0,030%, AUDCHF -0,065%, CADCHF -0,006%, NZDCHF +0,176%, CHFJPY +0,307%.
* Gruppo per anno: 2016 -0,40%, 2017 -0,18%, 2019 -0,35%, 2020 +0,11%, 2021 +0,07%, 2022 +0,33%, 2023 -0,06%, 2024 -0,26%.

## Giorni da ricordare
* 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024: nessuna posizione aperta in nessuna versione, risultato 0.
* 15 gennaio 2015: è fuori dal periodo. A 3 volte il conto, dalla parte del franco comprato, quel giorno sarebbe stato un guadagno; un movimento contrario della stessa misura azzererebbe il conto.

## Sensibilità alle versioni vicine
Soglia più bassa (B) e periodo tagliato (C) restano negative, prima e dopo le spese. C perde meno perché si ferma prima del 2023-2024.

## Anomalie e possibili errori
* Nessun errore trovato negli strumenti comuni o nei prezzi; nessun comando fermato dal blocco.
* Il file dei depositi porta la data di pubblicazione 28/12/2026: sono i valori di oggi.
* Nella cartella dei dati della prova c'era già una sottocartella `tmp`: non è stata aperta.

## Versioni non previste che proporrei (non eseguite)
Nessuna. Il verso è fissato dalle regole e non si rovescia.

## Domande aperte
Nessuna.

## Che cosa non è verificato
* Che i depositi letti oggi siano uguali a quelli pubblicati allora (controllate solo otto date).
* L'ora di uscita del dato il lunedì (si entra comunque il martedì).
* Lo scarto di 0,002% è una stima; gli interessi usano i tassi ufficiali, non quelli di mercato.
* Il motore è controllato a mano su tre operazioni, con le stesse tabelle di spese e tassi; non c'è un secondo calcolo indipendente dell'intera serie.
* Il guadagno di CHFJPY da sola non è stato confrontato con il tenere CHFJPY sempre: non si sa quanto venga dal segnale.

## Fatti per la scheda
1. Depositi a vista presso la banca centrale svizzera: portale `data.snb.ch`, cubo `snbgwdchfsgw`, gratis senza registrazione; totale `TG` in milioni di franchi su ogni venerdì dal 2015 al 2024 senza buchi; è la versione di oggi, che su otto date coincide entro 0,05 miliardi con i valori usciti allora sulle agenzie (2 gennaio 2027).
2. Con `spese.notte`, chi è venduto in EURCHF o USDCHF non ha incassato nessuna notte nel 2016-2024: paga circa 1,0-1,1% l'anno su EURCHF fino al 2022 e 2,5-3,2% nel 2023-2024; su USDCHF da 1,6% a 4,6% (2 gennaio 2027).

## Letture delle regole che ho dovuto scegliere
Sono tutte in `forex/ricerca/prova_076/AMBIGUITA.md` (16 punti, chiusi prima di ogni rendimento).
