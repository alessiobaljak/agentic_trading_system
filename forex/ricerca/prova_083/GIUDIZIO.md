# Prova 83: giudizio sugli anni 2021-2024

## Controlli prima del lancio (2027-01-02 15:41, ora di Greenwich)
Fatti leggendo il codice e contando le date dei dati di ingresso; nessun rendimento del 2021-2024 ancora calcolato.

* **Impronta**: `ricette.py` ha sha256 `a0b46d20fc962ed1`, uguale a quella di `giudizi.json`; file e regole salvati in git e senza modifiche (salvataggio 2174c88e).
* **Riunioni della banca centrale americana**: 8 l'anno nel 2021-2024, date coerenti con il calendario pubblico come lo ricordo (non riscaricato). Il motivo A entra il giorno di scambio dopo la decisione e dura sette giorni.
* **Sorprese dei dati economici**: la dispersione usa solo le uscite precedenti, la norma è su finestre passate, il segnale è spostato di un giorno. Anche se il giorno del calendario fosse in anticipo di uno, i dati fuori dagli Stati Uniti escono prima delle 9:00 di New York. Arriva al 31 dicembre 2024.
* **Rapporto sulle posizioni**: fotografia del martedì usata dal martedì dopo; ritardi del 2018-2019 e del 2023 trattati in modo prudente. Serve solo alla ricetta 3.
* **Borsa americana del mese**: dalla fine del mese prima alla chiusura della sera prima dell'entrata, fissata all'entrata. Dati completi fino al 2024.
* **Calendario di fine mese e giorni in cui si decide**: usano solo date note in anticipo.
* **Covarianze, volatilità, conferma del prezzo**: solo chiusure fino al giorno prima. **Tassi**: noti il giorno prima.
* **Prezzo delle 9:00 e uscite**: si apre solo con un prezzo fra le 9:00 e le 9:05; si esce al primo prezzo dopo. Senza prezzo 9:00-9:05 nel 2023: da 58 a 69 giorni su 260 per coppia (negli altri anni 0 o 1).
* **Spese di `forex/README.md`**: differenza con commissione, scarto a ogni ordine, per 3 il rand di giovedì, interessi di ogni notte con il margine nei due versi e notte tripla, guadagno riportato in dollari, tetto di 5 volte, niente lira turca. Ci sono tutte.
* **Difetti trovati (piccoli, non corretti, non rendono falso il conto)**: le posizioni ancora aperte all'ultimo giorno non pagano la spesa di chiusura; il tetto di 5 volte si misura sul conto della sera prima; gli annunci di banche centrali senza orario nella scheda (per esempio la Polonia) non allargano la spesa.

## Lancio
Dopo i controlli qui sopra, il 2 gennaio 2027 alle 15:41 (ora di Greenwich), una volta ciascuna: `FOREX_GIUDIZIO=83 PYTHONPATH=. python3 -m forex.ricerca.prova_083.ricette N`, N = 1, 2, 3. Nessun errore, niente cambiato.

**2016-2020**: la serie nuova è identica a quella messa da parte (1.297 giorni su 1.297, differenza 0) per tutte e tre; identiche anche le operazioni chiuse prima del 28 dicembre 2020.

## Esito
Nessuna ricetta passa.

* Ricetta 1: `esame intero: no (anni in perdita 2021, 2022, 2024)`. Giudizio 2021-2024: `['anni in perdita 2021, 2022, 2024', 'probabilità 0,27 sotto 0,95']`.
* Ricetta 2: `esame intero: no (anni in perdita 2021, 2022, 2024; t robusto 2.54 sotto 3)`. Giudizio 2021-2024: `['anni in perdita 2021, 2022, 2024', 'probabilità 0,24 sotto 0,95']`.
* Ricetta 3: `esame intero: no (anni in perdita 2022, 2024)`. Giudizio 2021-2024: `['anni in perdita 2022, 2024', 'probabilità 0,30 sotto 0,95']`.

| Condizione | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| 2016-2024: netto positivo | sì | sì | sì |
| 2016-2024: rendimento l'anno | 20,3% | 14,8% | 25,1% |
| 2016-2024: nessun anno in perdita | no | no | no |
| 2016-2024: t robusto (da 3) | 3,11 | 2,54 | 3,18 |
| 2016-2024: probabilità (da 0,80; 3 versioni) | 0,99 | 0,96 | 0,99 |
| 2016-2024: Sharpe su 260 giorni | 1,04 | 0,85 | 1,06 |
| 2016-2024: discesa più grande | -40,1% | -38,3% | -47,0% |
| 2021-2024: rendimento l'anno | -8,2% | -8,0% | -9,3% |
| 2021-2024: Sharpe | -0,30 | -0,35 | -0,26 |
| 2021-2024: probabilità (da 0,95) | 0,27 | 0,24 | 0,30 |

La discesa supera in tutte il 30% scritto nel terreno. I numeri del 2016-2020 sono quelli in cui la ricetta è stata scelta: il t e la probabilità su nove anni vengono da lì.

## Ricetta 1: anno per anno
| Misura | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| guadagno netto % | 21,2 | 29,0 | 74,0 | 72,2 | 58,4 | -1,8 | -17,7 | 3,9 | -15,3 |
| senza spese di scambio, interessi compresi % | 24,4 | 32,8 | 79,6 | 78,9 | 64,2 | 1,8 | -14,3 | 7,3 | -12,5 |
| dal solo prezzo (somma dei giorni) % | 24,6 | 28,4 | 60,1 | 58,3 | 52,6 | 4,9 | -12,3 | 8,6 | -11,8 |
| spese (somma) % | -2,7 | -2,9 | -3,1 | -3,9 | -3,6 | -3,6 | -4,1 | -3,2 | -3,3 |
| interessi incassati % | 0,7 | 2,8 | 1,8 | 2,5 | 1,2 | 1,0 | 1,7 | 1,4 | 1,2 |
| interessi pagati % | -1,5 | -1,5 | -1,4 | -1,6 | -1,8 | -2,0 | -1,2 | -1,2 | -1,2 |
| discesa % | -14,2 | -7,2 | -7,4 | -5,6 | -16,5 | -16,4 | -26,8 | -15,9 | -27,0 |
| mesi in guadagno su 100 | 58 | 83 | 58 | 92 | 67 | 50 | 42 | 58 | 33 |
| operazioni (per data di apertura) | 149 | 115 | 119 | 144 | 141 | 131 | 136 | 131 | 128 |
| medio per operazione prima delle spese, % del conto | 0,19 | 0,39 | 0,37 | 0,42 | 0,32 | 0,07 | -0,11 | 0,07 | -0,10 |
| medio per operazione dopo le spese, % del conto | 0,17 | 0,36 | 0,35 | 0,40 | 0,29 | 0,05 | -0,14 | 0,05 | -0,13 |
| differenza doppia, netto % | 20,0 | 28,2 | 71,7 | 68,3 | 54,6 | -3,5 | -19,5 | 2,7 | -16,6 |
| giorno peggiore (chiusura) % | -3,4 | -3,5 | -3,3 | -2,8 | -7,0 | -5,1 | -11,0 | -3,6 | -4,5 |
| perdita peggiore dentro il giorno % | -3,6 | -3,9 | -4,0 | -2,9 | -10,2 | -5,1 | -11,2 | -4,2 | -4,8 |
| leva media a fine giorno | 1,73 | 2,32 | 2,01 | 2,28 | 2,26 | 2,63 | 2,03 | 1,76 | 2,17 |
| leva massima a fine giorno | 4,66 | 4,74 | 4,88 | 4,96 | 4,83 | 4,98 | 5,55 | 4,89 | 5,01 |
| somma di tutti i giorni % | 21,1 | 26,8 | 57,3 | 55,4 | 48,4 | 0,3 | -15,9 | 5,6 | -15,2 |
| somma dei 10 giorni migliori % | 39,1 | 25,3 | 39,6 | 27,8 | 37,0 | 31,6 | 38,9 | 32,0 | 27,7 |
| netto senza i 10 giorni migliori % | -17,1 | 0,5 | 18,0 | 30,9 | 10,2 | -28,0 | -43,8 | -24,1 | -35,5 |
| uscite slittate | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 32 | 0 |
| netto di quelle operazioni (somma) % | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | -0,5 | 1,6 | 0,0 |

### Ricetta 1: pezzi
| Misura | 2016-2024 | 2021-2024 | 2021-2022 | 2023-2024 |
|---|---|---|---|---|
| guadagno netto % | 427,8 | -28,9 | -19,2 | -12,0 |
| senza spese di scambio, interessi compresi % | 615,2 | -18,0 | -12,7 | -6,1 |
| dal solo prezzo (somma dei giorni) % | 213,4 | -10,6 | -7,4 | -3,3 |
| spese (somma) % | -30,3 | -14,2 | -7,7 | -6,5 |
| interessi incassati % | 14,3 | 5,4 | 2,7 | 2,6 |
| interessi pagati % | -13,5 | -5,6 | -3,2 | -2,4 |
| discesa % | -40,1 | -40,1 | -26,8 | -33,9 |
| mesi in guadagno su 100 | 60 | 46 | 46 | 46 |
| operazioni (per data di apertura) | 1194 | 526 | 267 | 259 |
| medio per operazione prima delle spese, % del conto | 0,18 | -0,02 | -0,02 | -0,01 |
| medio per operazione dopo le spese, % del conto | 0,15 | -0,04 | -0,05 | -0,04 |
| differenza doppia, netto % | 357,6 | -33,4 | -22,3 | -14,3 |
| giorno peggiore (chiusura) % | -11,0 | -11,0 | -11,0 | -4,5 |
| perdita peggiore dentro il giorno % | -11,2 | -11,2 | -11,2 | -4,8 |
| leva media a fine giorno | 2,13 | 2,15 | 2,33 | 1,97 |
| leva massima a fine giorno | 5,55 | 5,55 | 5,55 | 5,01 |
| somma di tutti i giorni % | 183,8 | -25,1 | -15,6 | -9,5 |
| somma dei 10 giorni migliori % | 57,9 | 46,3 | 42,3 | 36,2 |
| netto senza i 10 giorni migliori % | 201,0 | -54,8 | -46,6 | -38,3 |
| uscite slittate | 33 | 33 | 1 | 32 |
| netto di quelle operazioni (somma) % | 1,2 | 1,2 | -0,5 | 1,6 |
| rendimento l'anno % | 20,3 | -8,2 | -10,1 | -6,2 |
| Sharpe | 1,04 | -0,30 | -0,33 | -0,27 |
| differenza doppia, rendimento l'anno % | 18,4 | -9,7 | -11,8 | -7,4 |
| differenza doppia, Sharpe | 0,96 | -0,38 | -0,41 | -0,34 |

## Ricetta 2: anno per anno
| Misura | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| guadagno netto % | 17,6 | 26,1 | 55,9 | 48,2 | 40,9 | -4,6 | -14,0 | 1,8 | -14,4 |
| senza spese di scambio, interessi compresi % | 20,4 | 29,6 | 60,1 | 52,9 | 44,8 | -1,7 | -11,0 | 4,5 | -12,0 |
| dal solo prezzo (somma dei giorni) % | 21,7 | 26,2 | 48,1 | 42,4 | 39,1 | 1,3 | -9,6 | 5,6 | -11,2 |
| spese (somma) % | -2,3 | -2,7 | -2,7 | -3,2 | -2,7 | -3,0 | -3,4 | -2,6 | -2,8 |
| interessi incassati % | 0,6 | 2,8 | 1,6 | 2,1 | 1,2 | 1,0 | 1,5 | 1,2 | 0,9 |
| interessi pagati % | -1,5 | -1,7 | -1,0 | -1,2 | -1,6 | -2,0 | -1,0 | -1,1 | -1,2 |
| discesa % | -12,5 | -7,4 | -7,4 | -6,9 | -14,9 | -14,7 | -24,5 | -15,8 | -26,3 |
| mesi in guadagno su 100 | 42 | 75 | 75 | 75 | 67 | 58 | 25 | 50 | 25 |
| operazioni (per data di apertura) | 122 | 95 | 105 | 119 | 106 | 96 | 114 | 105 | 92 |
| medio per operazione prima delle spese, % del conto | 0,23 | 0,39 | 0,34 | 0,31 | 0,34 | 0,04 | -0,06 | 0,03 | -0,11 |
| medio per operazione dopo le spese, % del conto | 0,21 | 0,36 | 0,32 | 0,29 | 0,31 | 0,01 | -0,09 | 0,01 | -0,14 |
| differenza doppia, netto % | 16,6 | 23,7 | 53,5 | 46,0 | 38,8 | -6,2 | -15,5 | 0,5 | -15,7 |
| giorno peggiore (chiusura) % | -6,9 | -3,5 | -3,4 | -2,9 | -5,0 | -4,5 | -8,1 | -5,5 | -4,6 |
| perdita peggiore dentro il giorno % | -7,4 | -3,8 | -4,1 | -3,0 | -5,9 | -5,3 | -7,9 | -5,5 | -4,8 |
| leva media a fine giorno | 1,60 | 2,33 | 1,76 | 1,91 | 1,91 | 2,46 | 1,70 | 1,51 | 1,91 |
| leva massima a fine giorno | 5,36 | 4,74 | 4,89 | 4,97 | 4,87 | 4,84 | 4,97 | 4,91 | 5,02 |
| somma di tutti i giorni % | 18,5 | 24,6 | 46,0 | 40,1 | 36,0 | -2,7 | -12,6 | 3,2 | -14,3 |
| somma dei 10 giorni migliori % | 41,8 | 25,7 | 34,4 | 25,3 | 30,8 | 31,3 | 32,7 | 27,2 | 25,7 |
| netto senza i 10 giorni migliori % | -21,7 | -2,1 | 11,2 | 15,5 | 4,1 | -29,9 | -37,7 | -22,1 | -33,6 |
| uscite slittate | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 27 | 0 |
| netto di quelle operazioni (somma) % | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | -0,5 | 4,3 | 0,0 |

### Ricetta 2: pezzi
| Misura | 2016-2024 | 2021-2024 | 2021-2022 | 2023-2024 |
|---|---|---|---|---|
| guadagno netto % | 245,2 | -28,5 | -18,0 | -12,8 |
| senza spese di scambio, interessi compresi % | 345,0 | -19,6 | -12,6 | -8,0 |
| dal solo prezzo (somma dei giorni) % | 163,5 | -14,0 | -8,3 | -5,6 |
| spese (somma) % | -25,3 | -11,7 | -6,4 | -5,3 |
| interessi incassati % | 12,9 | 4,6 | 2,5 | 2,2 |
| interessi pagati % | -12,3 | -5,3 | -3,0 | -2,3 |
| discesa % | -38,3 | -38,3 | -24,5 | -33,3 |
| mesi in guadagno su 100 | 55 | 40 | 42 | 38 |
| operazioni (per data di apertura) | 954 | 407 | 210 | 197 |
| medio per operazione prima delle spese, % del conto | 0,17 | -0,02 | -0,01 | -0,04 |
| medio per operazione dopo le spese, % del conto | 0,15 | -0,05 | -0,04 | -0,06 |
| differenza doppia, netto % | 201,2 | -32,8 | -20,7 | -15,3 |
| giorno peggiore (chiusura) % | -8,1 | -8,1 | -8,1 | -5,5 |
| perdita peggiore dentro il giorno % | -7,9 | -7,9 | -7,9 | -5,5 |
| leva media a fine giorno | 1,90 | 1,90 | 2,08 | 1,71 |
| leva massima a fine giorno | 5,36 | 5,02 | 4,97 | 5,02 |
| somma di tutti i giorni % | 138,8 | -26,4 | -15,3 | -11,1 |
| somma dei 10 giorni migliori % | 56,4 | 39,2 | 37,4 | 31,4 |
| netto senza i 10 giorni migliori % | 99,9 | -51,3 | -43,2 | -36,0 |
| uscite slittate | 28 | 28 | 1 | 27 |
| netto di quelle operazioni (somma) % | 3,8 | 3,8 | -0,5 | 4,3 |
| rendimento l'anno % | 14,8 | -8,0 | -9,4 | -6,6 |
| Sharpe | 0,85 | -0,35 | -0,36 | -0,34 |
| differenza doppia, rendimento l'anno % | 13,1 | -9,5 | -11,0 | -8,0 |
| differenza doppia, Sharpe | 0,76 | -0,43 | -0,44 | -0,43 |

## Ricetta 3: anno per anno
| Misura | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| guadagno netto % | 25,2 | 43,5 | 77,7 | 73,0 | 101,0 | 1,9 | -27,7 | 8,3 | -15,2 |
| senza spese di scambio, interessi compresi % | 29,4 | 48,9 | 84,3 | 81,3 | 110,1 | 6,2 | -23,8 | 12,7 | -11,9 |
| dal solo prezzo (somma dei giorni) % | 29,6 | 40,2 | 63,0 | 59,8 | 78,5 | 9,9 | -22,5 | 14,2 | -10,9 |
| spese (somma) % | -3,3 | -3,7 | -3,6 | -4,7 | -4,4 | -4,2 | -5,3 | -3,9 | -3,8 |
| interessi incassati % | 0,9 | 3,8 | 2,3 | 3,1 | 1,5 | 1,4 | 2,5 | 1,8 | 1,7 |
| interessi pagati % | -1,7 | -2,0 | -1,8 | -1,9 | -2,3 | -2,4 | -1,6 | -1,5 | -1,5 |
| discesa % | -19,4 | -8,6 | -9,8 | -9,3 | -13,9 | -18,8 | -35,9 | -17,7 | -31,1 |
| mesi in guadagno su 100 | 33 | 83 | 58 | 83 | 75 | 42 | 50 | 50 | 25 |
| operazioni (per data di apertura) | 159 | 118 | 138 | 147 | 137 | 126 | 137 | 147 | 132 |
| medio per operazione prima delle spese, % del conto | 0,21 | 0,54 | 0,30 | 0,42 | 0,52 | 0,12 | -0,19 | 0,12 | -0,11 |
| medio per operazione dopo le spese, % del conto | 0,18 | 0,51 | 0,27 | 0,38 | 0,48 | 0,09 | -0,23 | 0,10 | -0,14 |
| differenza doppia, netto % | 22,4 | 38,8 | 75,2 | 69,4 | 96,3 | 0,2 | -30,1 | 6,2 | -17,1 |
| giorno peggiore (chiusura) % | -4,6 | -4,0 | -3,3 | -3,6 | -6,3 | -5,1 | -10,7 | -4,6 | -4,6 |
| perdita peggiore dentro il giorno % | -4,9 | -4,5 | -4,0 | -3,9 | -10,3 | -5,5 | -10,8 | -6,1 | -4,9 |
| leva media a fine giorno | 2,11 | 2,97 | 2,34 | 2,63 | 2,77 | 3,23 | 2,67 | 2,14 | 2,66 |
| leva massima a fine giorno | 5,17 | 4,93 | 4,89 | 4,98 | 5,17 | 5,11 | 5,35 | 5,02 | 5,11 |
| somma di tutti i giorni % | 25,5 | 38,2 | 59,8 | 56,3 | 73,3 | 4,7 | -26,9 | 10,6 | -14,6 |
| somma dei 10 giorni migliori % | 47,5 | 32,0 | 42,8 | 29,5 | 44,8 | 34,5 | 48,2 | 38,2 | 33,1 |
| netto senza i 10 giorni migliori % | -20,8 | 4,7 | 16,8 | 29,4 | 29,7 | -27,4 | -54,9 | -25,5 | -38,7 |
| uscite slittate | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 30 | 0 |
| netto di quelle operazioni (somma) % | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | -0,7 | 6,3 | 0,0 |

### Ricetta 3: pezzi
| Misura | 2016-2024 | 2021-2024 | 2021-2022 | 2023-2024 |
|---|---|---|---|---|
| guadagno netto % | 650,2 | -32,4 | -26,4 | -8,2 |
| senza spese di scambio, interessi compresi % | 987,2 | -19,6 | -19,0 | -0,7 |
| dal solo prezzo (somma dei giorni) % | 261,9 | -9,3 | -12,6 | 3,3 |
| spese (somma) % | -37,0 | -17,3 | -9,5 | -7,8 |
| interessi incassati % | 18,9 | 7,4 | 3,9 | 3,5 |
| interessi pagati % | -16,7 | -7,0 | -4,0 | -3,0 |
| discesa % | -47,0 | -47,0 | -35,9 | -36,8 |
| mesi in guadagno su 100 | 56 | 42 | 46 | 38 |
| operazioni (per data di apertura) | 1241 | 542 | 263 | 279 |
| medio per operazione prima delle spese, % del conto | 0,21 | -0,01 | -0,04 | 0,01 |
| medio per operazione dopo le spese, % del conto | 0,18 | -0,05 | -0,08 | -0,01 |
| differenza doppia, netto % | 510,3 | -38,4 | -30,0 | -12,0 |
| giorno peggiore (chiusura) % | -10,7 | -10,7 | -10,7 | -4,6 |
| perdita peggiore dentro il giorno % | -10,8 | -10,8 | -10,8 | -6,1 |
| leva media a fine giorno | 2,61 | 2,68 | 2,95 | 2,40 |
| leva massima a fine giorno | 5,35 | 5,35 | 5,35 | 5,11 |
| somma di tutti i giorni % | 227,0 | -26,2 | -22,2 | -4,0 |
| somma dei 10 giorni migliori % | 68,8 | 55,0 | 51,2 | 42,3 |
| netto senza i 10 giorni migliori % | 286,9 | -60,4 | -55,3 | -39,3 |
| uscite slittate | 31 | 31 | 1 | 30 |
| netto di quelle operazioni (somma) % | 5,6 | 5,6 | -0,7 | 6,3 |
| rendimento l'anno % | 25,1 | -9,3 | -14,2 | -4,2 |
| Sharpe | 1,06 | -0,26 | -0,39 | -0,09 |
| differenza doppia, rendimento l'anno % | 22,3 | -11,4 | -16,3 | -6,2 |
| differenza doppia, Sharpe | 0,96 | -0,35 | -0,47 | -0,19 |

## Per coppia (contro dollaro; somma dei contributi giornalieri, %)
| Ricetta, periodo | SEK | NOK | PLN | ZAR | MXN | SGD | DKK |
|---|---|---|---|---|---|---|---|
| 1, 2016-2024 | 47,9 | 42,2 | 27,7 | 11,3 | 6,6 | 22,2 | 25,9 |
| 1, 2021-2024 | -6,6 | -7,7 | -7,6 | -4,2 | -7,8 | -2,4 | 11,3 |
| 1, 2021-2022 | -0,9 | 0,0 | -3,9 | -6,7 | -6,1 | -6,9 | 8,8 |
| 1, 2023-2024 | -5,8 | -7,7 | -3,7 | 2,5 | -1,7 | 4,4 | 2,5 |
| 2, 2016-2024 | 33,5 | 23,6 | 20,1 | 14,7 | 9,7 | 25,2 | 11,9 |
| 2, 2021-2024 | -7,0 | -10,6 | -2,9 | -3,1 | -5,5 | -2,1 | 4,8 |
| 2, 2021-2022 | -0,4 | -2,9 | -0,1 | -6,3 | -5,3 | -6,8 | 6,6 |
| 2, 2023-2024 | -6,6 | -7,7 | -2,8 | 3,2 | -0,2 | 4,7 | -1,7 |
| 3, 2016-2024 | 57,6 | 49,3 | 33,2 | 14,6 | 13,8 | 26,3 | 32,1 |
| 3, 2021-2024 | -6,8 | -8,7 | -9,7 | -5,9 | -8,4 | -2,0 | 15,2 |
| 3, 2021-2022 | -0,4 | -0,8 | -6,9 | -11,3 | -7,1 | -7,8 | 11,9 |
| 3, 2023-2024 | -6,5 | -7,9 | -2,8 | 5,4 | -1,3 | 5,7 | 3,3 |
La valuta che pesa di più nel 2016-2024 è la corona svedese: circa un quarto del guadagno (26%, 24%, 26% nelle tre ricette). Nel 2021-2024 perdono tutte tranne la corona danese. Tutte le posizioni sono contro dollaro, e le valute di un paniere hanno lo stesso verso: la scommessa è sul dollaro.

## I motivi da soli (misura accanto, non sono ricette)
Gli altri motivi azzerati nella configurazione della ricetta; cambiano anche i giorni in cui si decide, quindi non si sommano. Guadagno netto %.

**Ricetta 1**

| Motivo | 2016-2020 | 2021 | 2022 | 2023 | 2024 | 2021-2022 | 2023-2024 | 2021-2024 | Sharpe 16-24 | Sharpe 21-24 |
|---|---|---|---|---|---|---|---|---|---|---|
| A, banca centrale americana | 163,5 | 5,3 | -22,6 | 14,7 | -8,7 | -18,5 | 4,7 | -14,7 | 0,65 | -0,16 |
| B, sorprese di crescita | 24,0 | -7,3 | -0,5 | -4,2 | -9,1 | -7,8 | -12,9 | -19,7 | 0,03 | -0,75 |
| D, fine mese | 44,0 | 2,3 | 13,9 | -10,6 | -3,8 | 16,5 | -14,0 | 0,2 | 0,52 | 0,05 |
| E, ritorno | 95,0 | 4,8 | -5,6 | 0,1 | 3,5 | -1,1 | 3,6 | 2,5 | 0,82 | 0,11 |

**Ricetta 2**

| Motivo | 2016-2020 | 2021 | 2022 | 2023 | 2024 | 2021-2022 | 2023-2024 | 2021-2024 | Sharpe 16-24 | Sharpe 21-24 |
|---|---|---|---|---|---|---|---|---|---|---|
| A, banca centrale americana | 163,5 | 5,3 | -22,6 | 14,7 | -8,7 | -18,5 | 4,7 | -14,7 | 0,65 | -0,16 |
| B, sorprese di crescita | 24,0 | -7,3 | -0,5 | -4,2 | -9,1 | -7,8 | -12,9 | -19,7 | 0,03 | -0,75 |
| D, fine mese | 44,0 | 2,3 | 13,9 | -10,6 | -3,8 | 16,5 | -14,0 | 0,2 | 0,52 | 0,05 |

**Ricetta 3**

| Motivo | 2016-2020 | 2021 | 2022 | 2023 | 2024 | 2021-2022 | 2023-2024 | 2021-2024 | Sharpe 16-24 | Sharpe 21-24 |
|---|---|---|---|---|---|---|---|---|---|---|
| A, banca centrale americana | 189,1 | 4,1 | -29,5 | 20,7 | -10,7 | -26,6 | 7,9 | -20,8 | 0,58 | -0,20 |
| B, sorprese di crescita | 32,3 | -10,0 | -0,1 | -5,2 | -12,3 | -10,1 | -16,8 | -25,2 | 0,04 | -0,73 |
| C, gestori contro fondi | 29,5 | 3,0 | -6,2 | 7,2 | -2,8 | -3,4 | 4,2 | 0,7 | 0,44 | 0,06 |
| D, fine mese | 60,5 | 3,5 | 16,7 | -13,4 | -4,9 | 20,8 | -17,7 | -0,6 | 0,56 | 0,05 |
| E, ritorno | 127,2 | 5,5 | -9,4 | 0,1 | 4,2 | -4,4 | 4,3 | -0,3 | 0,78 | 0,07 |

## Giorni particolari (netto del giorno %; fra parentesi le posizioni in multipli del conto, col segno meno se si è venduto dollaro)
| Giorno | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| 2016-10-07 | -0,06 (esposizione -2,4) | -0,08 (esposizione -1,9) | -0,09 (esposizione -4,7) |
| 2019-01-03 | 1,26 (esposizione -4,3) | 0,08 (esposizione -0,4) | 1,32 (esposizione -4,6) |
| 2024-08-01 | 1,07 (esposizione 4,4) | 1,01 (esposizione 4,5) | 1,11 (esposizione 4,7) |
| 2024-08-02 | -3,69 (esposizione 4,4) | -3,81 (esposizione 4,5) | -3,85 (esposizione 4,6) |
| 2024-08-05 | 0,28 (esposizione 4,6) | 0,30 (esposizione 4,7) | 0,31 (esposizione 4,8) |
| 2024-08-06 | -1,06 (esposizione 4,5) | -1,06 (esposizione 4,7) | -1,18 (esposizione 4,8) |
Il 15 gennaio 2015 è fuori dal periodo.

**5 agosto 2024**: tutte e tre erano comprate di dollaro per 4,5-4,8 volte il conto (motivo A, dopo la riunione del 31 luglio). Il danno è venuto il venerdì 2 agosto (-3,7%, -3,8%, -3,9%). Il 5 il giorno chiude a +0,3% (guadagno sulla corona norvegese, perdita su Singapore e Svezia), con -1,8%, -1,8%, -1,9% toccato dentro il giorno. Agosto 2024 intero: -7,2%, -7,5%, -10,7%.

## Scandinave senza prezzo nel 2023
| Coppia | giorni senza prezzo 9:00-9:05 | di cui con posizione aperta (ricette 1, 2, 3) | operazioni con uscita slittata (1, 2, 3) |
|---|---|---|---|
| USDSEK | 58 | 44, 48, 42 | 7, 6, 7 |
| USDNOK | 62 | 53, 56, 53 | 6, 5, 5 |
| USDDKK | 58 | 16, 3, 16 | 3, 0, 3 |
Le uscite slittate sono quasi tutte del 2023. Il numero in tabella è il netto dell'operazione intera, non il solo effetto del ritardo, che non ho isolato. Il guadagno del 2023 è piccolo (3,9%, 1,8%, 8,3%) e quelle operazioni sommano 2%, 4%, 6%: nella ricetta 2 più del guadagno dell'anno, quindi il segno del 2023 non è sicuro.

## Che cosa si vede
* Il 2021-2024 perde anche prima delle spese di scambio: le spese (circa 3-5 punti l'anno) peggiorano, non sono la causa.
* Il motivo B perde in tutti gli anni dal 2021 al 2024. A guadagna nel 2021 e 2023 e perde molto nel 2022 e 2024. D ed E stanno intorno a zero su 2021-2024.

## Limiti e cose non verificate
* La perdita dentro il giorno è approssimata: posizioni del giorno, prezzi a un minuto, senza spese e senza il prezzo medio di carico.
* Le date delle riunioni e il giorno dei dati economici non sono stati ricontrollati su una seconda fonte; il peso di importanza del calendario è quello della copia di oggi; i dati sulle posizioni sono quelli rivisti di oggi.
* Con il 2021-2024 non ho rifatto il controllo sui segnali mescolati.
* Nessuna variante nuova, nessuna ricetta aggiustata. Il 2025-2026 non è stato letto. Numeri completi in `giudizio.csv`.
