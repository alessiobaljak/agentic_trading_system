# Le spese sono reali? (domanda del proprietario, 2 gennaio 2027)

«Sei sicuro che queste spese siano reali? Non gonfiate da dove le prendi?»

**Risposta: una parte è misurata, una parte era una stima prudente, e in un punto gonfiata.** Su euro-dollaro un giro intero costava 0,0174% (1,8 centesimi di centesimo di dollaro, in gergo 1,8 pip):

| Pezzo (EURUSD, 3:00-12:00 di New York, 2016-2024) | Prima | Ora | Da dove |
|---|---|---|---|
| Differenza fra acquisto e vendita | 0,0030% | 0,0030% | misurata sugli archivi degli scambi di HistData, che hanno i due prezzi |
| Mai sotto la mediana degli anni | 0,0004% | 0,0004% | prudenza nostra |
| Commissione dell'intermediario | 0,0100% | **0,0070%** | prima stima da Swissquote; ora listino di Dukascopy Bank, 35 dollari per milione a ordine (30 da 10.000 dollari sul conto) |
| Scarto dei due ordini | 0,0040% | 0,0040% | stima prudente, si misura solo nel paper |
| **Totale** | **0,0174%** | **0,0144%** | il conto più economico possibile, senza scarto, è circa 0,010% |

**Il punto gonfiato**: nei minuti delle notizie forti le prove triplicavano anche la commissione. Le commissioni non si allargano con le notizie. Corretto in `spese.differenza(..., forti)`.

## Cosa cambia per le prove già fatte
`rifai.py`: ogni prova rifatta con le stesse operazioni e le spese di prezzo al 40% di quelle usate (su euro-dollaro 0,007%, quanto il conto più economico trovato e senza nessuno scarto) e a zero; gli interessi restano. `gruppi.csv`, `coppie.csv.gz`. Le prove 4, 7, 8, 23, 33 e 35 tengono le posizioni a lungo: la spesa di prezzo pesa poco e la loro riga non riproduce bene la serie (colonna `concordanza`), come le 2, 15, 26 e 31, rifatte a parte sul gruppo giusto (26: −3,9%, −0,2%, −3,1% l'anno al 40%; 31: 0,0%, −7,3%, +1,5%). Le 25, 27, 29, 36 e 37 non sono in tabella.
* Con le spese al **40%**: nessuna versione di gruppo passa l'esame, **tranne la B della prova 1**. Nessuna coppia da sola arriva a t 3 su 2.834 casi fra prove, versioni e coppie.
* Con **zero spese**, le prove sulle candele (9-19, 22, 26, 39-41): 29 versioni su 48 perdono comunque e nessuna arriva a t 3 (la più alta 2,44). Non erano le spese a farle perdere.

## La prova 1 (`prova_uno.py`, `prova_uno.csv`)
Scadenze giapponesi, dollaro contro yen, 5 volte il conto, 2016-2024:

| Spese | Versione A (fissata) | Versione B (con il ritorno dopo le 9:55) |
|---|---|---|
| come nella prova | +1,7% l'anno, in perdita 2016 e 2018 | +4,6%, in perdita 2018, t 1,62 |
| commissione vera, scarto 0,002% a ordine | +3,5%, in perdita 2018, t 1,57 | **+8,5%, in perdita 2018, t 2,80**, discesa 7,8% |
| commissione vera, scarto 0,001% a ordine | +4,3%, in perdita 2018, t 1,89 | +10,1%, in perdita 2018, t 3,31 |
| commissione vera, nessuno scarto | +5,1%, in perdita 2018, t 2,22 | +11,8%, nessun anno in perdita, t 3,82 |
| commissione vera e differenza del mercato doppia | +0,6% | +3,2%, in perdita 2018 e 2021, t 1,16 |

La prima riga differisce di poco dal registro (+1,43% e +4,25%) perché la differenza misurata del 2020 è stata corretta dopo la prova 1 (revisione del 1° gennaio). La versione che si giudicava era la A: **resta bocciata**. La B è stata notata dopo: per questo va prima alla verifica su anni mai visti (prova 42, 2000-2015), con i criteri già scritti.

**Esito della verifica (prova 42): non confermata.** Sul 2000-2015 la spinta prima delle spese c'era, ma ha 16 anni in perdita su 16 con le spese di allora, 6 su 16 con quelle di oggi, e nel 2014-2015 quasi sparisce.

## Cosa non è verificato
Lo scarto vero degli ordini; la differenza media di Dukascopy contro quella di HistData; se lo scarto è zero a queste ore. Si misurano con ordini veri o nel paper.

## Secondo controllo (2 gennaio 2027, mattina): i prezzi veri di un intermediario
L'archivio pubblico di FXCM dà vendita **e** acquisto minuto per minuto (`../seconda_fonte.py`). Due cose:
1. **La nostra differenza è quella giusta, FXCM è più stretto.** Su 25 coppie nel 2023 la nostra tabella è in media il doppio di FXCM (1,46 punti base contro 0,76, ore 3-15 di New York). Ma la commissione che usiamo è di Dukascopy, e gli scambi veri di Dukascopy negli stessi minuti (`dukascopy.py`, copia pubblica su Hugging Face) dicono:

| | Dukascopy | FXCM | la nostra |
|---|---|---|---|
| AUDUSD, agosto 2018 | 1,13 | 0,27 | 1,28 |
| EURUSD, agosto 2018 e aprile 2023 | 0,26 e 0,26 | 0,11 e 0,20 | 0,36 e 0,31 |
| GBPUSD, agosto 2018 e aprile 2023 | 0,55 e 0,74 | 0,24 e 0,38 | 0,65 e 0,75 |
| USDJPY, agosto 2018 | 0,22 | 0,15 | 0,47 |

Differenza e commissione vanno prese dallo stesso intermediario: **la tabella resta**, al massimo un po' prudente (molto su dollaro-yen). Non è confrontata sugli incroci, che la copia pubblica di Dukascopy non ha. Le prove 1-41 rifatte con le spese di prezzo al 40% coprono comunque anche il caso FXCM: nessuna passa tranne la B della 1.
2. **La prova 1 con i prezzi di FXCM al minuto esatto di ogni ordine, rifatta e corretta dal revisore** (`../../revisioni/2027-01-02-prova-001-B.md`, PASS). Il mio primo conto (`prova_uno_fxcm.py`, +8,8% l'anno, t 2,98) partiva dalle operazioni salvate e saltava 19 scadenze del 2023 in cui a HistData mancava il prezzo ma a FXCM no: **il numero giusto è +7,9% l'anno, t 2,64**. Versione B, 5 volte il conto, tutte le 643 scadenze con un prezzo:

| Scarto per ordine | L'anno | Anni in perdita | t |
|---|---|---|---|
| 0,002% (quello delle prove) | **+7,9%** | 2018 (−3,0%) | **2,64** |
| 0,001% | +9,7% | 2018 | 3,17 |
| nessuno | +11,4% | nessuno | 3,69 |

Per anno con lo scarto delle prove: +7,5, +15,6, −3,0, +8,0, +15,9, +5,6, +11,6, +0,8, +10,8%. **Non passa l'esame**: mancano un anno e il t. La versione che doveva decidere era la A (+3,2%, in perdita 2016 e 2018, t 1,44). Già con le spese corrette di stamattina la B dava +8,5%: era stata scartata per la verifica sul 2000-2015, anni che il proprietario ha detto di non usare. La scelta se aprire il 2025-2026 è sua (`domande/forex.json`, `scadenze-giapponesi`).
