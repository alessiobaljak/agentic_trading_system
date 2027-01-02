# Prova 077: la differenza dei tassi tenuta solo nelle settimane pari del ciclo della banca centrale americana

Scritta il 2 gennaio 2027, prima di ogni calcolo. Nessun prezzo guardato.

## Perché dovrebbe funzionare
Cieslak, Morse e Vissing-Jorgensen, «Stock Returns over the FOMC Cycle» (Journal of Finance, 2019; copia: https://www.stern.nyu.edu/sites/default/files/assets/documents/cycle_paper_cieslak_morse_vissingjorgensen.pdf): il premio per il rischio si concentra nelle settimane 0, 2, 4 e 6 contate dalla riunione americana, quando le informazioni della banca arrivano al mercato; sulle valute il motivo a due settimane compare ordinandole per differenza di tasso con gli Stati Uniti, non nel dollaro in sé (letto nel riassunto di una ricerca il 2 gennaio 2027; il testo intero non è stato aperto). Parente: Mueller, Tahbaz-Salehi e Vedolin (Journal of Finance, 2017) sul giorno della decisione. Chi paga: chi si libera del rischio prima e durante le settimane di informazione e lo riprende dopo; chi lo tiene in quelle settimane incassa il premio.

Parente nel registro: azioni 83 (la stessa finestra sulle azioni). Domanda diversa: il premio fra valute ad alto e basso tasso si concentra nelle settimane pari? Lo studio usa dati fino a circa il 2016: il 2016-2024 è quasi tutto dopo.

## Calendario
* Riunioni: le righe `banca = FED` di `forex/ricerca/banche_centrali.csv` (71 riunioni programmate 2016-2024; le straordinarie non ci sono; il 18/03/2020, cancellata, non c'è). Le date programmate sono pubbliche un anno prima: nessuno sguardo avanti.
* Giorni di scambio: il calendario di `dati.calendario()` (lunedì-venerdì, feste americane comprese). Il giorno 0 è il giorno dell'annuncio (data di New York).
* Settimane pari: 0 = giorni da −1 a 3; 2 = da 9 a 13; 4 = da 19 a 23; 6 = da 29 a 33. Dal giorno −1 della riunione dopo comincia il ciclo nuovo. Oltre il giorno 33 si sta fermi.
* Per ogni finestra si entra alle **16:00 di New York del giorno prima del primo giorno** (−2, 8, 18, 28) e si esce alle 16:00 di New York dell'ultimo (3, 13, 23, 33). Due finestre che si toccano o si sovrappongono fanno una finestra sola: si cambia solo ciò che è diverso.
* Prima della riunione del 27/01/2016 si sta fermi (a parte la sua finestra 0).

## Gruppo e segnale (versione A)
* Dieci valute: USD, EUR, GBP, JPY, CHF, AUD, NZD, CAD, SEK, NOK.
* All'entrata di ogni finestra si ordinano per tasso di `spese.tassi()` alla data di quel giorno (già noto il giorno prima). A parità vale l'ordine dell'elenco qui sopra (chi viene prima sta più in alto).
* Si **comprano le prime 3 e si vendono le ultime 3**, ciascuna contro il dollaro (EURUSD, GBPUSD, AUDUSD, NZDUSD dirette; USDJPY, USDCHF, USDCAD, USDSEK, USDNOK rovesciate). Se il dollaro è fra le sei, quel posto resta in contanti.
* Quota: 0,5 volte il conto per valuta, calcolata sul conto all'apertura; al massimo 3 volte in tutto. Nessun ribilanciamento dentro la finestra, nessuna protezione, nessun obiettivo.
* Nella stessa valuta l'esposizione è al più 0,5 volte; sul dollaro fino a 1,5 volte (si scrive il massimo raggiunto).

## Prezzo mancante
Entrata solo se c'è un prezzo entro 5 minuti dalle 16:00, coppia per coppia; altrimenti quella coppia salta la finestra. Uscita al primo prezzo dopo, contando le notti.

## Spese
`spese.differenza` all'ora in cui si compra, `spese.scarto` su ogni ordine, commissione già dentro, `spese.notte` per ogni notte (tripla il mercoledì, il giovedì per USDCAD). Spese per 3 solo se l'entrata o l'uscita cade entro 5 minuti da un annuncio in `banche_centrali.csv` (`forti`).

## Versioni (due)
* **A (fissata)**: finestre 0, 2, 4, 6.
* **B**: solo finestre 0 e 2 (le più vicine alla riunione).

## Altre letture (informano, non sono versioni)
* Tutte le 48 coppie, ognuna da sola, quota 1 volta il conto, nelle finestre della versione A: si compra la valuta con il tasso più alto delle due se la differenza è almeno 1 punto, altrimenti fermi. Gruppi: 28 principali e incroci, le altre 20, tutte le 48. Una coppia da sola passa solo contando nella probabilità tutte le 48. Con la lira turca nessuna aggiunta: la regola la compra, non la vende (se una volta la vende, riportare il conto con 20 punti in più).
* La stessa regola A tenuta solo nei giorni fuori dalle finestre e quella tenuta sempre (stesse date di cambio): servono a dire se il premio sta davvero nelle settimane pari.

## Esame
Quello del forex: netto positivo dopo tutte le spese, nessun anno del 2016-2024 in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 contando le due versioni. Accanto: mesi in guadagno su 100, giorni peggiori (7/10/2016, 3/01/2019, 5/08/2024; per il 15/01/2015 solo una nota), quota di guadagno per valuta, conto con differenza doppia.

## 2025-2026 (solo se passa)
Stesso codice, versione A, calendario delle riunioni del 2025-2026 aggiunto dall'apertura. Passa se: netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Guadagno nelle settimane pari non diverso da quello fuori; il premio sparito dopo la pubblicazione; crolli della differenza dei tassi (marzo 2020, agosto 2024) dentro le finestre; anni con tassi tutti vicini a zero (2020-2021), in cui l'ordine conta poco.

## Conto a mente
Circa 28 finestre l'anno. Ipotesi (non è un numero dello studio, che non è stato letto per intero): premio della differenza dei tassi di 3 punti l'anno per unità comprata e venduta, tutto nelle settimane pari; con 1,5 volte per parte = circa 4,5% l'anno. Spese: differenza media alle 16:00 di New York 0,012-0,06% a giro (più larga su corone svedese e norvegese), circa 0,025% × 28 × 3 = 2%; margine sugli interessi 0,75% × metà anno × 3 = 1,1%. Resta circa 1,5% l'anno. **Come può chiudere in guadagno ogni anno**: solo se stare fuori nelle settimane dispari evita i crolli che di solito rovinano gli anni di questa scommessa. Probabilità di passare: circa 0,02.
