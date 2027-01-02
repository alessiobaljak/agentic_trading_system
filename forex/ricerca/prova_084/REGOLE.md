# Prova 84, ricerca nei dati: le offerte di chi compra e di chi vende, con le quantità

Terreno scritto dalla sessione principale il 2 gennaio 2027, prima di ogni calcolo. Non c'è un'idea da verificare: la regola la trova chi cerca, guardando i dati («l'obiettivo è trovare, non andare a indovinare ma a trovare», il proprietario, 2 gennaio 2027). Nessun risultato di altre prove in questo file.

## Dove si cerca
Un dato mai usato qui: **ogni cambio di offerta** in acquisto e in vendita di un intermediario svizzero (Dukascopy), con la quantità offerta, ridotto al minuto da `forex/ricerca/offerte.py`. Che cosa dicono, prima o meglio del prezzo, la quantità offerta da una parte e dall'altra, lo squilibrio, il numero di cambi, il flusso che si aggiunge o si toglie, la differenza vera fra i due prezzi, di un mercato solo o di più mercati insieme. Da soli o accanto a tutto il resto: prezzi al minuto di tutte le 48 coppie, orari, calendario, borsa americana, oro, petrolio, tassi. Tenute da pochi minuti a due settimane.

I dati delle offerte ci sono per euro-dollaro, sterlina-dollaro, oro e argento (2016-2024) e per dollaro-yen solo fino a ottobre 2022: **dollaro-yen serve a controllare un'idea, mai dentro una ricetta**. Non sono scambi eseguiti: sono le offerte di un solo intermediario. Si può comprare e vendere qualunque delle 48 coppie, non l'oro e l'argento.

## Gli anni
* **Ricerca**: 2016-2020. I dati si leggono solo con `forex/ricerca/anni_di_ricerca.py` e `forex/ricerca/offerte.py`, che si fermano al 31 dicembre 2020 (il 2013-2015 dà solo storia ai segnali; le offerte cominciano nel 2016). Nel giudizio le offerte finiscono al 13 dicembre 2024: la ricetta deve sapersi fermare quando mancano.
* **Giudizio**: 2021-2024. Chi cerca non lo legge mai, nemmeno per contare. Lo calcola un altro ricercatore, una volta sola, con le ricette già salvate.
* Il 2025-2026 è chiuso come sempre.

## Che cosa può variare
Tutto: le coppie (una, poche, tutte), la candela, gli indicatori e quanti insieme, il fatto che fa partire l'operazione, pesi scelti a mano o da un modello che impara (rette, alberi, reti), comprare o vendere o tutti e due, ordini a mercato o in attesa, protezioni, obiettivi, uscite, durata, quote, quante posizioni, copertura, leva. Nessun tetto ai tentativi.

## Che cosa si cerca
La ricetta che fa crescere di più il conto dopo tutte le spese, con una discesa fino al 30% e al massimo 5 volte il conto. Deve poter chiudere ogni anno in guadagno. Si cercano guadagni grandi: almeno 10 punti l'anno se riesce.

## Spese e conto
Conto da 10.000 $. Gli ordini si eseguono ai prezzi di `anni_di_ricerca.minuti`, al più presto al minuto dopo quello del segnale, e pagano le spese comuni: la differenza misurata dentro `offerte.py` può fare da segnale, mai da spesa. Spese, interessi, margine, orari e difetti dei dati come in `forex/README.md`, sempre accesi: `spese.differenza` all'ora in cui si compra, `spese.scarto` a ogni ordine, `spese.notte` per ogni notte. Un ordine in attesa è eseguito solo se il prezzo passa oltre il livello di almeno la differenza, mai al tocco. Un'uscita slittata per un buco nei prezzi si conta a parte.

## Che cosa si consegna
1. Il programma della ricerca e, in `varianti.csv`, una riga per ogni famiglia di tentativi con quante versioni ha.
2. **Da una a tre ricette congelate**, in ordine, in `ricette.py`: `PYTHONPATH=. python3 -m forex.ricerca.prova_084.ricette N` calcola la ricetta N dal 2016 a `anni_di_ricerca.FINE` e salva `serie_ricetta_N.csv` (un numero per ogni giorno di `calendario()`) e le operazioni. Legge i dati solo con `anni_di_ricerca` e `offerte`: così chi giudica lo lancia identico, e i dati arrivano da soli al 2024. Ogni scelta è scritta; per i modelli anche come e quando si riallenano, sempre solo col passato.
3. Quanto rendono negli anni di ricerca, anno per anno e pezzo per pezzo, prima e dopo le spese, e quanto rende una ricerca uguale su segnali mescolati.
4. Il perché che si vede nei dati: chi paga. Se non si capisce si scrive «non si capisce».

Se non c'è niente che valga la pena, lo si scrive e non si congela niente.

## Esame (`REGOLE_COMUNI.md` sezione 4)
L'esame del forex su tutto il 2016-2024: guadagno netto positivo, nessun anno in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 (`esame.esame`, contando le ricette congelate). In più, sul 2021-2024 da solo: ogni anno in guadagno e probabilità da 0,95 (`esame.giudizio`). Ogni ricetta fa l'esame da sola; se ne passa più d'una va avanti quella con il t più alto. Accanto, senza decidere: mesi in guadagno su 100, differenza doppia, perdita peggiore dentro il giorno, quota di guadagno da una sola valuta.

## 2025-2026 (solo se passa e col PASS del revisore)
Stesso programma: guadagno netto positivo, Sharpe almeno la metà di quello del 2021-2024, discesa non oltre 1,5 volte.

## Ricette congelate
Congelate il 2 gennaio 2027, prima che qualcuno legga il 2021-2024 e prima di scaricare le offerte di quegli anni. Valgono per intero le regole scritte in testa a `ricette.py`; i file che contano sono quattro, `ricette.py`, `motore84.py`, `segnale84.py` e `base.py`, e non si cambiano più. Comando: `FOREX_GIUDIZIO=84 PYTHONPATH=. python3 -m forex.ricerca.prova_084.ricette N`.

1. **Ricetta 1**: media dei punti della 2 e della 3, sette valute (i due dollari oceanici con metà dei punti della 3).
2. **Ricetta 2**: i minuti poco liquidi li sceglie il voto delle offerte di euro-dollaro e sterlina-dollaro; euro, sterlina, yen, franco, dollaro canadese.
3. **Ricetta 3**: solo orologio, dalle 15:00 alle 20:00 di New York con il mercato di casa della valuta chiuso; sette valute; non usa le offerte.

Un'idea sola: quando le offerte sono poche, sottili e distanti il prezzo si sposta e torna indietro nei due giorni dopo.
* **Segnale**: ogni giorno alle 19:00 di New York, quanto si è mossa ogni valuta contro la media delle otto principali nei soli minuti poco liquidi delle ultime 48 e 72 ore di mercato; si sta dalla parte opposta.
* **Ordini**: all'apertura del minuto delle 19:01, rifatti ogni giorno, per le coppie che costano meno, a lotti di 1.000 unità.
* **Quote**: 1,25% del conto per punto (punti fra -3 e +3), diviso il movimento tipico di un giorno e la radice del numero di valute; al massimo 1,5 volte il conto per valuta e 5 in tutto.
* **Senza offerte** nelle ultime 24 ore le ricette 1 e 2 chiudono tutto e aspettano.

Il numero di ricette contate nell'esame è 3.
