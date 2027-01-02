# Prova 077: la differenza dei tassi nelle settimane pari del ciclo americano. Risultati 2016-2024

Calcolo del 2 gennaio 2027, 11:20-11:24 UTC. Nessun dato del 2025-2026 usato.

## Riepilogo
**Esame intero: no**, per tutte e due le versioni. La versione fissata (A) perde il 3,8% l'anno, con otto anni su nove in perdita. Perde già prima delle spese. Gli stessi tassi tenuti nei giorni **fuori** dalle finestre chiudono invece in guadagno (ma non passano l'esame): il contrario di quello che l'idea prevede.

| Condizione | A (fissata) | B |
|---|---|---|
| Netto dopo le spese (l'anno, composto) | -3,78%: no | -1,32%: no |
| Anni in perdita | 2017-2024: no | 2017, 2019, 2020, 2021, 2022: no |
| t robusto (soglia 3) | -1,54: no | -0,70: no |
| Probabilità che non sia fortuna (soglia 0,80; due versioni) | 0,03: no | 0,16: no |
| Sharpe su 260 giorni | -0,52 | -0,23 |
| Discesa più grande | 35,8% | 19,4% |
| Peggiore perdita dentro un giorno, minuto per minuto | -3,9% (16/03/2020) | -3,4% (05/08/2024) |
| Mesi in guadagno su 100 | 45 | 49 |
| Operazioni | 1.148 | 735 |
| Con la differenza fra i prezzi doppia | -5,21% l'anno, Sharpe -0,73 | -2,26% l'anno, Sharpe -0,42 |

## La prova come è scritta
Regole: `REGOLE.md` (salvate in git prima del calcolo). Dieci valute, ordinate per tasso all'entrata di ogni finestra; comprate le prime tre e vendute le ultime tre contro il dollaro, 0,5 volte il conto ciascuna, nelle settimane 0, 2, 4, 6 (A) o 0 e 2 (B) contate dalle riunioni americane; entrata e uscita alle 16:00 di New York. Letture scelte: `AMBIGUITA.md`.

## Implementazione
`finestre.py` (calendario e ordine), `motore.py` (prezzi, spese, interessi, conto), `esegui.py` (calcolo), `controllo_a_mano.py`. File non ancora salvati in git (niente commit da parte mia). Seme usato solo per scegliere le tre operazioni del controllo: 77.

Uscite: `serie_A.csv`, `serie_B.csv`, `serie_coppie_A.csv.gz` (48 coppie da sole), `per_coppia.csv`, `operazioni_A.csv.gz`, `operazioni_B.csv.gz`, `esiti.json`, `controllo_a_mano.csv`, `varianti.csv`.

## Controllo a mano (prima del calcolo intero)
Tre operazioni scelte a caso, rifatte dai file grezzi senza il motore: finestra, ora, differenza fra i prezzi, scarto, notti (la tripla del mercoledì compresa), interessi con il margine, guadagno netto.

| Coppia e lato | Finestra (riunione, giorni) | Entrata e uscita, New York | Differenza | Scarto per ordine | Notti | Interessi | Netto |
|---|---|---|---|---|---|---|---|
| AUDUSD comprata | 27/04/2016, giorni 19-23 | 23/05/2016 e 30/05/2016, 16:00 | 0,022% | 0,002% | 7 | +0,012% | -0,544% |
| EURUSD venduta | 22/09/2021, giorni -1-3 | 20/09/2021 e 27/09/2021, 16:00 | 0,011% | 0,002% | 7 | -0,002% | +0,253% |
| USDCHF comprata | 15/12/2021, giorni 9-13 | 27/12/2021 e 03/01/2022, 16:00 | 0,020% | 0,002% | 7 | +0,002% | +0,137% |

Le prime due coincidono con il motore; la terza differisce di 0,0000015 punti percentuali perché il motore converte i franchi con l'ultima chiusura nota e non con l'apertura dello stesso minuto. L'ordine dei tassi e il lato sono coerenti in tutti e tre i casi. Non ci sono protezioni né ordini in attesa.

## Versioni provate
Due, le due dichiarate. Registro: `varianti.csv` (anche le letture e la riga di avvio).

## Risultati per versione e per anno
| Anno | A | B | Fuori dalle finestre | Tenuta sempre |
|---|---|---|---|---|
| 2016 | +1,0% | +1,0% | +2,9% | +7,0% |
| 2017 | -6,9% | -3,4% | -5,1% | -7,1% |
| 2018 | -3,3% | +4,8% | -1,1% | -1,8% |
| 2019 | -7,4% | -3,2% | +9,2% | +5,7% |
| 2020 | -9,4% | -5,2% | +0,3% | -6,1% |
| 2021 | -0,8% | -2,3% | +4,3% | +7,1% |
| 2022 | -1,5% | -4,9% | -4,5% | -2,7% |
| 2023 | -3,8% | +1,5% | +2,2% | +0,9% |
| 2024 | -1,3% | +0,3% | +6,3% | +11,2% |

### Finestre, prima e dopo le spese (in per cento del conto, per finestra)
| | A | B | Fuori |
|---|---|---|---|
| Finestre con operazioni | 219 | 140 | 219 tratti |
| Solo movimento dei prezzi | -0,104 | -0,030 | +0,118 |
| Con la differenza dei tassi, prima delle spese | -0,035 | +0,033 | +0,181 |
| Dopo tutte le spese e il margine | -0,149 | -0,077 | +0,071 |
| Finestre in guadagno su 100 | 47 | 49 | 57 |

Per singola operazione (frazione del valore della posizione): A -0,040% di solo prezzo, -0,013% prima delle spese, -0,057% dopo; B -0,011%, +0,012%, -0,029%.

A ha circa 25 finestre unite l'anno (23-26), B circa 16.

### Spese e interessi (per cento del conto l'anno, media dei nove anni, senza comporre)
| | A | B | Fuori | Sempre |
|---|---|---|---|---|
| Movimento dei prezzi | -2,53 | -0,47 | +2,89 | +0,40 |
| Interessi incassati (solo differenza dei tassi) | +1,74 | +1,01 | +1,56 | +3,26 |
| Interessi pagati (solo differenza dei tassi) | -0,06 | -0,03 | -0,05 | -0,05 |
| Margine dell'intermediario | -1,03 | -0,60 | -0,93 | -1,97 |
| Differenza fra i prezzi e commissione | -1,50 | -0,95 | -1,48 | -0,07 |
| Scarto sugli ordini | -0,26 | -0,16 | -0,25 | -0,01 |
| **Netto** | **-3,63** | **-1,21** | **+1,73** | **+1,56** |

### I giorni fuori dalle finestre
| | A | Fuori | Sempre |
|---|---|---|---|
| Rendimento l'anno | -3,78% | +1,52% | +1,39% |
| Sharpe | -0,52 | +0,26 | +0,19 |
| t robusto | -1,54 | 0,77 | 0,57 |
| Probabilità (contate le due letture) | non confrontabile | 0,75 | 0,69 |
| Anni in perdita | 2017-2024 | 2017, 2018, 2022 | 2017, 2018, 2020, 2022 |
| Discesa più grande | 35,8% | 13,1% | 21,7% |

Nelle finestre (1.210 giorni di scambio su 2.336) il premio non c'è. «Sempre» ha 35 operazioni perché cambia solo ciò che è diverso.

### Per coppia e per valuta (dollari sul conto di 10.000, versione A)
Totale -2.924 $. AUD +591, JPY +423, GBP +109, NZD -96, NOK -334, CAD -494, SEK -680, EUR -1.089, CHF -1.355. Ogni valuta ha una sola coppia (AUDUSD, USDJPY, GBPUSD, NZDUSD, USDNOK, USDCAD, USDSEK, EURUSD, USDCHF). Il totale è una perdita: la quota di guadagno di una sola valuta non ha senso.

B, totale -1.127 $: JPY +437, NZD +408, AUD +296, GBP +209, NOK +51, CAD -130, SEK -537, EUR -709, CHF -1.153.

### Giorni da ricordare (rendimento del conto nel giorno)
| Giorno | A | B |
|---|---|---|
| 07/10/2016 | -0,67% | -0,67% |
| 03/01/2019 | +0,17% | +0,17% |
| 05/08/2024 | -1,84% | -1,78% |
| Peggiore di tutti | -3,53% (16/03/2020) | -2,45% (11/06/2020) |

15/01/2015: fuori dal periodo, nessun numero.

Leva massima all'apertura 3,0 (A e B; 3,19 nella lettura «sempre»). Dollaro netto massimo 0,5 volte il conto (1,0 in «fuori» e «sempre»).

### Le 48 coppie da sole (quota 1 volta il conto, finestre di A)
12 in guadagno su 48, **nessuna passa** contando tutte le 48. Due non operano mai (EURDKK, USDSGD: differenza sempre sotto 1 punto).

| Gruppo (media a parti uguali) | Rendimento l'anno | Sharpe | t | Probabilità (tre gruppi) | Anni in perdita |
|---|---|---|---|---|---|
| 28 principali e incroci | -1,13% | -0,58 | -1,65 | 0,02 | 2017-2024 |
| Altre 20 | -0,87% | -0,36 | -1,07 | 0,08 | 2017-2021, 2024 |
| Tutte le 48 | -1,02% | -0,57 | -1,68 | 0,02 | 2017-2024 |

| Prime cinque | Rendimento l'anno | Operazioni | t | Probabilità | Anni in perdita |
|---|---|---|---|---|---|
| USDMXN | +2,96% | 214 | 1,04 | 0,18 | 2018, 2019, 2024 |
| USDZAR | +1,18% | 215 | 0,48 | 0,05 | 2018, 2019, 2020, 2024 |
| ZARJPY | +1,15% | 212 | 0,46 | 0,05 | 2018, 2019, 2020 |
| NZDUSD | +1,13% | 34 | 1,02 | 0,14 | 2018, 2020-2024 |
| USDNOK | +0,92% | 60 | 0,73 | 0,10 | 2016, 2017, 2019-2022, 2024 |

| Ultime cinque | Rendimento l'anno | Operazioni | t | Anni in perdita |
|---|---|---|---|---|
| GBPCHF | -3,74% | 177 | -1,99 | 2016, 2018-2024 |
| AUDCHF | -4,10% | 181 | -1,96 | 2016, 2018-2024 |
| NZDCHF | -4,32% | 219 | -1,85 | 2017-2024 |
| USDTRY | -6,85% | 195 | -1,61 | 2016-2023 |
| EURTRY | -8,51% | 189 | -1,96 | 2016-2023 |

La regola non vende mai lire: il conto con 20 punti in più non serve.

## Sensibilità alle versioni vicine
Solo B, dichiarata: perde meno, resta in perdita. Togliere le settimane 4 e 6 non cambia l'esito.

## Anomalie e possibili errori
* **05/08/2024, USDJPY senza prezzi fra le 16:00 e le 17:00 di New York** anche nei file grezzi (le altre tre coppie guardate, EURUSD, USDCHF, AUDUSD, hanno 60 minuti). L'uscita è slittata alle 17:00 con una notte in più. Il movimento fra l'ultimo prezzo prima del buco e l'uscita è 0,27% a favore (circa 0,13% del conto): non cambia l'esito. Non confrontato con la seconda fonte.
* Uscite in ritardo di oltre 5 minuti: A 12 (al massimo 4 ore; cinque il 31/05/2021, giorno quasi vuoto), B 6. La somma dei loro guadagni netti è -3,5% del conto in A, quasi tutta dall'operazione su USDJPY del 5 agosto 2024 (-8,8% del valore della posizione, movimento vero di due settimane).
* Entrate saltate per prezzo mancante: A 7 (5 il 26/12/2016, cioè una finestra intera; una nel 2023, una nel 2024), B 6, fuori 12, sempre 1; coppie da sole 258, soprattutto sulle lire.
* Sere valutate con un prezzo più vecchio di un'ora: 23 in A, 12 in B (tocca solo la valutazione di quel giorno).
* Nessuna entrata o uscita entro 5 minuti da un annuncio delle banche centrali: la spesa per 3 non scatta mai.
* La cartella del codice ha un numero di salvataggio diverso fra la riga di avvio e le altre del registro: altre sessioni salvavano mentre girava; il file di regole non è cambiato.

## Versioni non previste che proporrei (non eseguite)
Nessuna. Rovesciare la finestra dopo aver visto il confronto «fuori» sarebbe scegliere a posteriori, e comunque «fuori» non passa l'esame.

## Domande aperte
Nessuna che cambi l'esito.

## Non verificato
Lo studio di partenza non è stato letto (come dicono le regole). Date delle riunioni prese dal file comune senza ricontrollarle. Perdita dentro il giorno sulle chiusure di ogni minuto, non su massimi e minimi. Nessuna revisione di un'altra mano.

## Fatti per la scheda
1. Il 5 agosto 2024 HistData non ha prezzi di USDJPY fra le 16:00 e le 17:00 di New York, mentre EURUSD, USDCHF e AUDUSD li hanno tutti.

## Letture delle regole che ho scelto
Le dodici di `AMBIGUITA.md`. Quella che pesa di più sulla forma: due finestre che si toccano si riordinano al punto di contatto e si cambia solo ciò che è diverso (in A e B l'ordine non è mai cambiato dentro una finestra unita, quindi non sposta niente). Nessun comando è stato fermato dal blocco.
