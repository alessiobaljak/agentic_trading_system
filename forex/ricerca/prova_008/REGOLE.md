# Prova 008: la tendenza dell'economia (inflazione e disoccupazione) fra dieci valute

Scritta il 1° gennaio 2027 (strategy-scout-forex), prima di ogni calcolo. Nessun rendimento guardato. Nessun risultato di altre strategie aperto.

## Perché dovrebbe funzionare
Quando in un paese la disoccupazione scende e l'inflazione sale da mesi, la banca centrale tende ad alzare i tassi, ma il mercato aggiorna le attese piano. Chi paga: chi guarda l'ultimo dato e non la tendenza di un anno, e chi converte valuta per obbligo senza guardare l'economia.

Fonte: Magnus Dahlquist e Henrik Hasseltoft, «Economic momentum and currency returns», Journal of Financial Economics 136 (2020), pagine 152-167. Rapporto fra guadagno e oscillazione di circa 0,70 secondo il riassunto di Alpha Architect (2020), non controllato sul testo. Lo studio usa più indicatori e dati con le date di pubblicazione vere; qui ne usiamo due, scelti perché si rivedono poco. È una scelta nostra.

## Dati (gratuiti, senza chiave) — **NON ancora controllati**
La richiesta di controllo del 1° gennaio 2027 è stata fermata dal blocco delle prove indipendenti e non è stata ripetuta in altro modo. Chi calcola controlla i dati **prima di ogni rendimento**:
* prezzi al consumo, indice non destagionalizzato: Banca dei regolamenti internazionali, serie lunga dei prezzi al consumo (`stats.bis.org`);
* tasso di disoccupazione: OCSE (`sdmx.oecd.org`), mensile; Nuova Zelanda trimestrale.

Se manca una delle dieci valute per uno dei due indicatori fra il 2014 e il 2024, ci si ferma e la prova si segna «dato mancante». I file si tagliano al 31 dicembre 2024 appena letti.

## Gruppo (deciso prima)
Dieci valute: USD, EUR (area dell'euro), GBP, JPY, CHF, AUD, NZD, CAD, SEK, NOK. Nove coppie contro il dollaro.

## Segnale
* Si calcola al primo giorno di `calendario()` di ogni mese.
* **Ritardo di pubblicazione**: un dato mensile del mese m si usa dal primo giorno del mese m+3; un dato trimestrale dal quarto mese dopo la fine del trimestre. La tabella si costruisce con queste date, mai con la data del periodo.
* Inflazione = indice su indice di 12 mesi prima, meno 1. Tendenza = variazione dell'inflazione su 1, 3, 6, 12 mesi. Disoccupazione: stessa cosa sul tasso, col segno rovesciato (scende = buono).
* Per ogni indicatore e ogni finestra: le dieci valute si mettono in ordine; peso = posto in ordine meno il posto medio, diviso per la somma dei valori assoluti.
* Versione fissata: media di tutti i pesi (2 indicatori × 4 finestre).

## Entrata, uscita, quote
* Primo giorno di `calendario()` del mese, alle **10:00 di New York**; si scambia solo la differenza col mese prima. Posizioni valutate ogni giorno alle 17:00 di New York.
* Il dollaro è il resto delle altre nove. Somma dei valori assoluti delle nove posizioni: **4 volte** il conto di 10.000 $.
* Prezzo mancante alle 10:00 (primo minuto entro 15 minuti): quella coppia resta com'era fino al mese dopo.
* Nessuno stop, nessun obiettivo.

## Spese
`spese.differenza`, `spese.scarto` (per 3 entro 5 minuti da un dato forte), `spese.notte` per ogni notte. Accanto: differenza doppia.

## Versioni
* **A (fissata)**: inflazione e disoccupazione insieme.
* B: solo inflazione.
* C: solo disoccupazione.

Decide la A.

## Il conto a mente
* 12 ribilanciamenti l'anno; posizioni sempre aperte.
* Se lo studio ha ragione: 0,70 per un'oscillazione di circa il 12% (stima mia, leva 4) = circa 8% l'anno; meno il margine 3%, meno differenza e scarto circa 0,3%. Resta circa **5% l'anno**. Con l'effetto dimezzato: 1-2%.
* Come può chiudere in guadagno ogni anno: le tendenze dell'economia sono lente e diverse fra dieci paesi, quindi qualcosa da ordinare c'è sempre; ma il 2020 (disoccupazione che salta) e i nove anni richiesti sono un ostacolo serio, e 0,70 è sotto quello che serve per t 3 (circa 1).
* Probabilità di passare l'esame: **circa 3%**.

## Esame (scritto per esteso)
Sul 2016-2024, serie giornaliera netta su tutti i giorni di `calendario()`: 1) guadagno netto positivo dopo tutte le spese; 2) **nessun anno in perdita**; 3) t robusto almeno 3; 4) probabilità che non sia fortuna almeno 0,80, contando le tre versioni di questa prova. Accanto, senza decidere: 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, guadagno per valuta, parte del cambio e parte degli interessi, differenza doppia.

## 2025-2026 (solo dopo esame e revisione)
Stessa versione A, stesso codice: guadagno netto positivo, rapporto fra guadagno e oscillazione almeno la metà di quello del 2016-2024, discesa massima non oltre 1,5 volte.

## La fa fallire
Un anno in perdita; t sotto 3; un dato usato prima della sua data di pubblicazione; guadagno da una sola valuta. Limite noto: la disoccupazione viene rivista e qui si usa la serie di oggi; se la prova passa, prima di aprire il 2025-2026 il revisore chiede la versione con i dati com'erano allora, o la B da sola come controllo.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Il primo giorno lavorativo del mese alle 10:00 di New York esce un dato americano forte: gli ordini di quel giorno pagano differenza e scarto **per 3**.
* Prima di ogni rendimento si controllano i dati: copertura 2015-2024 di ogni serie, buchi, unità, date. Se una serie manca ci si ferma e si scrive quale.
* A parità di posto in ordine si dà il posto medio. Un dato trimestrale resta valido finché non c'è il successivo; un dato mensile vecchio più di 6 mesi toglie la valuta da quell'indicatore.
