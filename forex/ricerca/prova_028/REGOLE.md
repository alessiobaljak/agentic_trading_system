# Prova 028: contro il dollaro nel giorno della decisione della banca centrale americana (a eventi)

Scritta il 1° gennaio 2027, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
Prima della decisione americana c'è incertezza. Chi in quel giorno tiene valute estere invece di dollari si prende un rischio e viene pagato: le valute estere tendono a salire contro il dollaro, sia prima sia dopo l'annuncio, qualunque sia la decisione. Paga chi vuole stare in dollari in quel momento.
Fonte: P. Mueller, A. Tahbaz-Salehi, A. Vedolin, «Exchange rates and monetary policy uncertainty», Journal of Finance, 2017: 14,47 centesimi di punto nei giorni di annuncio contro 1,73 negli altri (vendere dollari contro le valute principali), di più dove il tasso è più alto di quello americano. Campione vecchio (circa 1994-2013): il 2016-2024 è quasi tutto dopo.
Parente nel registro: 21 (si segue la direzione dopo la decisione di otto banche). Qui il verso è fisso, la banca è una sola e si entra il giorno prima.

## Dati
Date e ore in `banche_centrali.csv` (Stati Uniti, solo riunioni programmate); prezzi a un minuto; tassi. Nessun dato nuovo. Una riunione cancellata o straordinaria non si scambia.

## Gruppo, deciso prima
Euro, sterlina, yen, franco, dollaro canadese, australiano, neozelandese, corona svedese e norvegese contro dollaro (9 coppie). Accanto, una per una (posizione 1 volta il conto): tutte le coppie delle 48 che contengono il dollaro. Le coppie senza dollaro non hanno la regola: il perché riguarda il dollaro.

## Entrata e uscita
Si vendono dollari (si compra la valuta estera) alle **16:00 di New York del giorno di scambio prima** della decisione; si esce alle **16:00 di New York del giorno della decisione**. Nessuna protezione né obiettivo. Entrata entro 5 minuti, altrimenti quella coppia si salta; uscita al primo prezzo dopo. La notte fra i due giorni si paga o si incassa.

## Quote e leva
Somma **3 volte il conto**, in parti uguali (un terzo per coppia con 9 coppie). È **una sola scommessa sul dollaro** a 3 volte: si scrive la perdita peggiore dentro il giorno.

## Spese
`spese.differenza` all'ora in cui si compra (per le coppie con il dollaro davanti vendere dollari vuol dire vendere la coppia: si compra all'uscita e conta quell'ora), `scarto` per ordine, per 3 se un ordine cade entro 5 minuti da un annuncio, `spese.notte`.

## Versioni
| | cosa |
|---|---|
| **A (fissata)** | 9 coppie, uscita alle 16:00 del giorno della decisione |
| B | solo le valute con tasso ufficiale più alto di quello americano il giorno dell'entrata: 3 volte il conto in parti uguali fra loro, al massimo 1 volta per coppia; se nessuna, niente |
| C | 9 coppie, uscita alle 13:55 di New York (solo prima dell'annuncio) |

## Conto a mente
Circa 8 giorni l'anno (con 9 coppie circa 72 operazioni). Studio: circa 14 centesimi di punto lordi a giorno; spesa e notte circa 3 (stima: differenza 0,02-0,05%). Netto circa 11 centesimi × 3 × 8 = **+2,8% l'anno** se lo studio ha ragione ancora. Ogni anno in guadagno: difficile, sono solo 8 giorni l'anno e un annuncio brutto cancella l'anno. Probabilità stimata di passare l'esame: **3 su 100**. Serve come strategia piccola e diversa dalle altre per tempi.

## Esame (2016-2024)
Serie giornaliera su `dati.calendario()` (0 nei giorni fermi), `esame.esame` con i tre Sharpe. Guadagno netto positivo, **nessun anno in perdita**, t robusto almeno 3, probabilità almeno 0,80. Accanto, senza decidere: la stessa entrata e uscita in tutti gli altri giorni (per vedere se è il giorno o solo il dollaro), mesi con operazioni in guadagno, differenza doppia, 5 agosto 2024 e gli altri giorni difficili.

## 2025-2026
Solo se passa: stesso codice, versione A. Guadagno netto positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita (il 2022 dei rialzi forti è il banco di prova); media a giorno di annuncio non diversa dagli altri giorni.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Dove le regole qui sopra non dicono altro valgono le «Scelte fisse» di `forex/README.md`. Accanto all'esame, `mesi_in_guadagno`. I rendimenti delle coppie da sole si scrivono **all'anno**, non sui nove anni.
* **Coppia da sola**: versione A, `sharpe_versioni` = gli Sharpe di tutte le coppie calcolate nelle tre versioni; `per_coppia.csv`.
* **Secondo controllo, che informa e non decide**: la stessa versione A sul 2013-2015 con i prezzi a un minuto già presenti e le differenze medie del 2016-2024; le date delle riunioni americane di quegli anni dal sito della banca.

## Aggiunta del 2 gennaio 2027: cosa deve succedere nel 2025-2026 se il proprietario lo fa aprire
Scritta prima di scaricare qualunque prezzo del 2025-2026. La versione A resta bocciata; nel 2016-2024 la **versione B** (solo le valute con il tasso più alto di quello americano) non ha anni in perdita e le manca un criterio solo, il t robusto da 3 (2,43 con la commissione vera). Togliere un criterio lo può fare solo il proprietario.
* **Decide la B**, con lo stesso codice (`motore.py`, `calcolo.py`) e le spese vere dal 2 gennaio 2027 (commissione 0,007% a giro). La A si riporta accanto.
* **Riunioni**: le 15 programmate e tenute dal 28-29 gennaio 2025 al 27-28 ottobre 2026, dal sito della banca (`federalreserve.gov/monetarypolicy/fomccalendars.htm`, letto il 2 gennaio 2027); il voto per iscritto del 22 agosto 2025 non è una riunione e resta fuori.
* **Passa** solo se, dal 1° gennaio 2025 al 30 ottobre 2026: guadagno netto positivo; **né il 2025 né il 2026 in perdita**; Sharpe almeno 0,40 (la metà di 0,81); discesa non oltre 7,5% (una volta e mezza 5,0%). Se ne manca uno: «2025-2026: non passa» e l'idea si chiude.
* Detto prima: 15 riunioni sono poche. Un passaggio non prova molto, una bocciatura nemmeno; conta che nessuno ha ancora visto quegli anni.
* Un anno senza nessuna operazione, quindi a zero, vale come in perdita: è la convenzione dell'esame (`esame.esame`).
* Calcolo: `chiuso_028.py`, calendario `calendario_2025_2026.csv`. La prova generale sul 2016-2024 rifà i numeri della B e della A (2 gennaio 2027).
