# Prova 045: la valuta del paese la cui borsa è salita di più negli ultimi 12 mesi

Scritte il 2 gennaio 2027, prima di ogni calcolo. Di questa idea non è stato guardato nessun rendimento: contati solo i cambi di posto fra le borse.

## Perché dovrebbe funzionare
Chi investe segue le borse che sono andate meglio, porta lì i soldi poco alla volta e compra quella valuta. Fonte: D. Turkington e A. Yazdani, «The Equity Differential Factor in Currency Markets», Financial Analysts Journal 76(2), 2020
(https://rpc.cfainstitute.org/research/financial-analysts-journal/2020/ip-the-equity-differential-factor-in-currency-markets). Letto solo il riassunto: la classifica e i pesi qui sotto sono una nostra versione semplice.
Fonte che dubita: Cenedese, Payne, Sarno, Valente, «What do stock markets tell us about exchange rates?», Review of Finance 2016.
Chi paga: chi vende la valuta del mercato forte per ragioni non legate al rendimento (importatori, coperture, banche centrali).

Parenti: prove 30 e 31 (borse e valute). Domanda diversa: lì il distacco è di giorni o di un mese e serve a prevedere le coperture; qui è di 12 mesi, si segue la borsa forte e si tiene a mesi.

## Dati
* Indici di borsa, chiusure giornaliere, Yahoo: `https://query1.finance.yahoo.com/v8/finance/chart/<simbolo>?period1=1414800000&period2=1735689600&interval=1d` (User-Agent generico, una richiesta ogni 1,5 secondi). Controllati il 2 gennaio 2027: rispondono tutti da novembre 2014.
  USD ^GSPC, EUR ^STOXX50E, GBP ^FTSE, JPY ^N225, CHF ^SSMI, AUD ^AXJO, NZD ^NZ50, CAD ^GSPTSE, SEK ^OMX, NOK OBX.OL, MXN ^MXX, SGD ^STI, ZAR ^J200.JO; solo per la lettura per coppia anche DKK ^OMXC25 (parte il 19 dicembre 2016), HKD ^HSI, TRY XU100.IS.
* La data di ogni chiusura è quella del fuso della borsa. Nessun dato dal 2025.
* Prezzi delle coppie (`forex/ricerca/dati.py`), spese (`spese.py`), dal 2016.

## Segnale
A ogni fine mese, per ogni valuta: rendimento dell'indice = ultima chiusura con data entro l'ultimo giorno del mese / ultima chiusura entro l'ultimo giorno dello stesso mese di un anno prima, meno 1. Indice in valuta locale, senza conversioni.
Noto alla chiusura dell'ultima borsa dell'ultimo giorno del mese. Classifica dal più alto al più basso; a pari merito, ordine alfabetico. Primo segnale: fine dicembre 2015.

## Gruppo, deciso prima
Dieci valute: USD, EUR, GBP, JPY, CHF, AUD, NZD, CAD, SEK, NOK.

## Entrata, uscita, quote
* Si scambia il primo giorno del mese in `dati.calendario()` alle **11:00 di New York**. Se per una coppia manca il prezzo entro 30 minuti, per quella coppia al primo giorno dopo in cui c'è (intanto resta la posizione vecchia).
* Comprate le **3 valute** con la borsa migliore, peso +1/3 ciascuna; vendute le 3 peggiori, peso -1/3. Il peso di una valuta si esegue sulla sua coppia col dollaro (peso per conto del giorno); il dollaro, se è fra le sei, è il resto e non ha un ordine.
* Somma massima delle posizioni: 2 volte il conto. Ogni mese ogni posizione torna al peso per il conto di quel giorno. Nessuna protezione. L'ultima posizione si chiude all'ultimo giorno del 2024.

## Spese
Differenza fra acquisto e vendita (`spese.differenza` all'ora dello scambio) sulla sola quantità comprata (anche per ricoprire); `spese.scarto` su ogni quantità scambiata; `spese.notte` ogni notte su ogni posizione, con il suo lato (margine 0,75% l'anno per verso; 2% e 4% le emergenti nelle versioni che le hanno).
Posizioni valutate ogni giorno alle 17:00 di New York. Per la lira, se presente, anche il conto con l'interesse più alto di 20 punti quando è venduta.

## Versioni (tre, fissata la A)
* **A (fissata)**: quella descritta.
* **B**: tredici valute (più MXN, SGD, ZAR), 4 comprate e 4 vendute a 1/4.
* **C**: le dieci valute, tutte, con pesi secondo il posto: posti 1-5 comprati con 4,5/12,5, 3,5/12,5, 2,5/12,5, 1,5/12,5, 0,5/12,5; posti 6-10 venduti in modo speculare.

Cambi di posto contati (somma delle entrate e uscite dalla terna o quaterna, 2016-2024): A circa 30 l'anno, B circa 39.

## Lettura accanto, per coppia
Tutte le coppie fra le 16 valute con un indice (42 delle 48: restano fuori le sei con zloty, fiorino, corona ceca): comprata se la borsa della prima valuta ha reso più di quella della seconda, venduta al contrario; 1 volta il conto; rivista ogni mese.
Una coppia da sola passa solo contando nella probabilità tutte le coppie provate (`sharpe_versioni` = gli Sharpe di tutte).

## Conto a mente
Il riassunto dello studio non dà un numero che abbiamo potuto leggere: **ipotesi nostra** 4% l'anno lordo per 1 volta comprata e 1 venduta. Spese di scambio: circa 5 volte il conto comprato l'anno per 0,015% = 0,1%. Margine notturno: 2 volte il conto per 0,75% = 1,5%. Resta circa **+2,4% l'anno**, più o meno la differenza dei tassi.
Per chiudere ogni anno in guadagno: serve che il premio superi il margine anche negli anni in cui le borse cambiano classifica di colpo; con uno scambio al mese è improbabile. Probabilità di passare l'esame stimata: 3 su 100.

## Esame (2016-2024)
Guadagno netto positivo dopo tutte le spese; nessun anno in perdita; t robusto da 3; probabilità che non sia fortuna da 0,80 sulla sola serie della strategia, contando solo le tre versioni (`ricerca/esame.py`). Serie: netto del conto in frazione, un numero per ogni giorno di `calendario()`.
Accanto, senza decidere: mesi in guadagno su 100; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (e 15 gennaio 2015 non c'è: la prova parte dal 2016); quota di guadagno da una sola valuta; conto con differenza doppia; perdita peggiore dentro il giorno.

## 2025-2026 (solo se passa e con PASS del revisore)
Stesso codice, versione A, 10.000 $: guadagno netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita; t sotto 3; guadagno che sparisce con differenza doppia; guadagno fatto quasi tutto da una valuta si scrive in cima.
