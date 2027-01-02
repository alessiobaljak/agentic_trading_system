# Prova 067: le feste giapponesi (lo yen si muove con pochi scambi e torna indietro quando Tokyo riapre)

Scritta il 2 gennaio 2027 dal cercatore di idee del forex, prima di ogni calcolo. Guardati solo i conteggi (giorni, prezzi presenti, differenza fra i prezzi), fino al 31/12/2024. Nessun movimento di prezzo e nessun rendimento.

## Perché dovrebbe funzionare
* **Idea nostra.** Nei giorni di festa in Giappone banche e borsa di Tokyo sono chiuse: manca la controparte naturale dello yen (esportatori, importatori, assicurazioni, banche). Chi deve convertire proprio allora paga un prezzo peggiore per farlo e sposta il cambio più del giusto. Quando Tokyo riapre, la controparte torna e lo spinge indietro. Chi paga: chi converte mentre manca la controparte.
* **Studi**: cercati il 2 gennaio 2027, non trovato uno studio che misuri il ritorno indietro dopo le feste giapponesi. Materiale vicino, che non è una prova: articoli di mercato sullo yen con pochi scambi nelle feste (per esempio [investinglive](https://investinglive.com/forex/japan-market-holidays-this-week-raise-speculation-of-intervention-to-prop-up-the-yen/)); Ito e Yamada, «Puzzles in the Forex Tokyo Fixing», NBER 22820, che segnala solo che nelle feste non c'è il cambio di riferimento di Tokyo. Video su YouTube: solo notizie, nessuna regola.
* **Contro**: in alcune feste il governo è intervenuto sullo yen (per esempio il 29 aprile 2024): lì il movimento non nasce da una controparte che manca. La regola **non** esclude quei giorni. Il ritorno potrebbe anche avvenire già a Londra o a New York il giorno di festa.

## Parenti e domanda diversa
forex 36 (valuta mossa con pochi scambi, misurati con i volumi) e forex 1 e 42 (cambio di Tokyo nei giorni delle scadenze). Qui il giorno è noto dal calendario con un anno d'anticipo, vale solo per lo yen e solo per le feste del Giappone.

## Dati
* Prezzi a un minuto di HistData, 2016-2024 (`ricerca/dati.py`), ora di Greenwich. Tokyo non ha ora legale: 9:00 di Tokyo = 00:00 di Greenwich; 15:00 = 06:00.
* **Calendario delle feste**: ufficio di gabinetto del Giappone, `https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv` (gratis, senza registrazione, codifica cp932, dal 1955; scaricato e controllato il 2 gennaio 2027; copia in `ricerca/dati/p067/tmp/syukujitsu.csv`). A questo si aggiungono le chiusure delle banche del [Banco del Giappone](https://www.boj.or.jp/en/about/outline/holi.htm): 31 dicembre, 2 e 3 gennaio. Le feste sono annunciate con mesi di anticipo: non si guarda avanti.
* **Giorno di festa**: un lunedì-venerdì che è nel file o è 31 dicembre, 2 o 3 gennaio. Il 1° gennaio è fuori (non ci sono prezzi). **Blocco**: feste e fine settimana di fila con almeno una festa feriale. **Rientro**: primo giorno lavorativo giapponese dopo il blocco.
* Conteggi 2016-2024: 141 feste feriali, **109 rientri** (fra 10 e 14 l'anno, 19 di lunedì), tutti con il prezzo di entrata in tutte le coppie con lo yen.

## Universo, deciso prima
* **Gruppo giudicato (7)**: USDJPY, EURJPY, GBPJPY, AUDJPY, NZDJPY, CADJPY, CHFJPY. Il perché riguarda solo lo yen: è **una scommessa sola**, non sette.
* Calcolate e scritte a parte, senza decidere: SGDJPY e ZARJPY; ognuna delle 9 coppie da sola; **controllo**: la stessa regola (versione A) sulle 21 coppie fra euro, sterlina, franco, dollaro americano, australiano, neozelandese e canadese, dove non dovrebbe succedere niente.

## La regola
**Segnale** (coppia per coppia), versione A: per ogni giorno di festa del blocco, movimento nelle ore di Tokyo = (ultimo prezzo prima delle 15:00 di Tokyo, dalle 14:30) diviso (primo prezzo dalle 9:00, entro le 9:30) meno 1. Si sommano i movimenti del blocco. Noto alle 15:00 di Tokyo dell'ultima festa.
**Entrata**: alle **9:00 di Tokyo del giorno di rientro** (le 19:00 o 20:00 di New York della sera prima), a mercato, **contro** il segno della somma: coppia salita si vende, coppia scesa si compra. Somma uguale a zero: niente.
**Uscita**: alle **14:50 di Tokyo** dello stesso giorno, a mercato (prima delle 7:00 di Londra estiva, dove la spesa va per 3). Nessuna protezione e nessun obiettivo. Nessuna notte, quindi nessun interesse.

## Tre versioni
| Nome | Segnale | Uscita |
|---|---|---|
| **A (fissata)** | movimento delle ore di Tokyo delle feste | 14:50 di Tokyo del rientro |
| B | tutto il movimento della chiusura: dall'ultimo prezzo prima delle 15:00 di Tokyo dell'ultimo giorno lavorativo prima del blocco all'ultimo prezzo prima delle 8:55 di Tokyo del rientro | 14:50 di Tokyo |
| C | come A | 16:50 di New York dello stesso giorno di scambio (comprende Londra e New York, senza notte) |

## Se manca un prezzo
Un giorno di festa senza prezzo alle 9:00 o alle 15:00 non entra nella somma; se mancano tutti, niente operazione. Niente prezzo entro 5 minuti dalle 9:00 del rientro: niente operazione. Uscita mancante: primo prezzo dopo; se passano le 17:00 di New York si conta la notte. Per la versione B vale lo stesso sui due prezzi del segnale (il primo entro 30 minuti). I casi saltati si contano nei risultati.

## Quote, leva, spese
* Conto 10.000 $. Ogni coppia del gruppo vale **0,5 volte il conto** al momento dell'apertura: al massimo 3,5 volte. Esposizione: yen 3,5 volte, ogni altra valuta 0,5. Coppia da sola: 1 volta il conto.
* `spese.differenza` all'ora in cui si compra (l'entrata se si compra, l'uscita se si era venduto), per 3 nelle ore fisse del README; `spese.scarto` su tutti e due gli ordini; commissione già dentro. `spese.notte` solo nei casi di uscita rimandata.
* Accanto, senza decidere: lo stesso conto con la differenza doppia; 3 gennaio 2019 e 5 agosto 2024 (e 15 gennaio 2015 e 7 ottobre 2016: fuori dalle operazioni o fuori dal periodo, si dice).

## Il conto a mente
12 operazioni l'anno (blocchi), 7 coppie, 3,5 volte il conto in tutto. Spesa di un giro: differenza mediana 0,012-0,023% più 0,004% di scarto, circa **0,022%**. Nessuno studio dà un guadagno medio: è un'**ipotesi**. Con 0,05% lordo per operazione restano 0,028%, cioè circa **1,2% l'anno**; con 0,10% lordo circa 3% l'anno; se non c'è ritorno, circa -0,9% l'anno. Per un t di 3 con 109 operazioni serve un guadagno netto medio pari a 0,29 volte la sua variazione tipica: molto.
**Come può chiudere in guadagno ogni anno**: solo se il ritorno c'è in quasi tutti i blocchi; con 10-14 scommesse l'anno sulla stessa valuta un anno storto è probabile.
**Stima nostra**: probabilità di passare l'esame 5 su 100; se passa, 1-4% l'anno.

## Esame (2016-2024)
Sulla serie della versione A, gruppo di 7, tutti i giorni di `dati.calendario()` (0 nei giorni fermi): guadagno netto positivo, **nessun anno in perdita**, t robusto da 3, probabilità che non sia fortuna da 0,80 contando le tre versioni (`ricerca/esame.py`). Una coppia da sola passa solo contando nella probabilità tutte le coppie provate. Il controllo sulle coppie senza yen non decide; se però guadagna quanto lo yen, si scrive in cima che il perché non regge.

## Il 2025-2026
Solo se passa e con il PASS del revisore, stesso codice: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte. Circa 22 rientri attesi.

## Cosa la farebbe fallire
Lordo medio sotto la spesa; ritorno già avvenuto fra Londra e New York del giorno di festa; un intervento o una notizia mondiale nella festa che continua invece di tornare; guadagno concentrato in una o due feste; un anno in perdita.
