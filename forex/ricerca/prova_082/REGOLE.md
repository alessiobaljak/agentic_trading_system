# Prova 82, ricerca nei dati: candele da 1 a 4 ore di tutte le coppie, tenute da poche ore a due settimane

Terreno scritto dalla sessione principale il 2 gennaio 2027, prima di ogni calcolo. Non c'è un'idea da verificare: la regola la trova chi cerca, guardando i dati («l'obiettivo è trovare, non andare a indovinare ma a trovare», il proprietario, 2 gennaio 2027). Nessun risultato di altre prove in questo file.

## Dove si cerca
Candele da 1 e da 4 ore di tutte le 48 coppie («candele da 1 ora a 4», «tutti i tipi di pair e monete», «prova tutti gli indicatori tecnici tra di loro», il proprietario). Tutto ciò che si può ricavare dalle candele: indicatori di ogni famiglia da soli e insieme, forma delle candele, massimi e minimi, ampiezza, numero di scambi al minuto dove c'è; la stessa misura su orologi diversi; una coppia letta insieme alle altre; il momento del mercato (calmo, agitato, in tendenza, fermo). Accanto, se serve, borsa americana, oro, petrolio, tassi e calendario. Tenute da poche ore a due settimane.

## Gli anni
* **Ricerca**: 2016-2020. I dati si leggono solo con `forex/ricerca/anni_di_ricerca.py`, che si ferma al 31 dicembre 2020 (il 2013-2015 dà solo storia ai segnali).
* **Giudizio**: 2021-2024. Chi cerca non lo legge mai, nemmeno per contare. Lo calcola un altro ricercatore, una volta sola, con le ricette già salvate.
* Il 2025-2026 è chiuso come sempre.

## Che cosa può variare
Tutto: le coppie (una, poche, tutte), la candela, gli indicatori e quanti insieme, il fatto che fa partire l'operazione, pesi scelti a mano o da un modello che impara (rette, alberi, reti), comprare o vendere o tutti e due, ordini a mercato o in attesa, protezioni, obiettivi, uscite, durata, quote, quante posizioni, copertura, leva. Nessun tetto ai tentativi.

## Che cosa si cerca
La ricetta che fa crescere di più il conto dopo tutte le spese, con una discesa fino al 30% e al massimo 5 volte il conto. Deve poter chiudere ogni anno in guadagno. Si cercano guadagni grandi: almeno 10 punti l'anno se riesce.

## Spese e conto
Conto da 10.000 $. Spese, interessi, margine, orari e difetti dei dati come in `forex/README.md`, sempre accesi: `spese.differenza` all'ora in cui si compra, `spese.scarto` a ogni ordine, `spese.notte` per ogni notte. Un ordine in attesa è eseguito solo se il prezzo passa oltre il livello di almeno la differenza, mai al tocco. Un'uscita slittata per un buco nei prezzi si conta a parte.

## Che cosa si consegna
1. Il programma della ricerca e, in `varianti.csv`, una riga per ogni famiglia di tentativi con quante versioni ha.
2. **Da una a tre ricette congelate**, in ordine, in `ricette.py`: `PYTHONPATH=. python3 -m forex.ricerca.prova_082.ricette N` calcola la ricetta N dal 2016 a `anni_di_ricerca.FINE` e salva `serie_ricetta_N.csv` (un numero per ogni giorno di `calendario()`) e le operazioni. Legge i dati solo con `anni_di_ricerca`: così chi giudica lo lancia identico, e i dati arrivano da soli al 2024. Ogni scelta è scritta; per i modelli anche come e quando si riallenano, sempre solo col passato.
3. Quanto rendono negli anni di ricerca, anno per anno e pezzo per pezzo, prima e dopo le spese, e quanto rende una ricerca uguale su segnali mescolati.
4. Il perché che si vede nei dati: chi paga. Se non si capisce si scrive «non si capisce».

Se non c'è niente che valga la pena, lo si scrive e non si congela niente.

## Esame (`REGOLE_COMUNI.md` sezione 4)
L'esame del forex su tutto il 2016-2024: guadagno netto positivo, nessun anno in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 (`esame.esame`, contando le ricette congelate). In più, sul 2021-2024 da solo: ogni anno in guadagno e probabilità da 0,95 (`esame.giudizio`). Ogni ricetta fa l'esame da sola; se ne passa più d'una va avanti quella con il t più alto. Accanto, senza decidere: mesi in guadagno su 100, differenza doppia, perdita peggiore dentro il giorno, quota di guadagno da una sola valuta.

## 2025-2026 (solo se passa e col PASS del revisore)
Stesso programma: guadagno netto positivo, Sharpe almeno la metà di quello del 2021-2024, discesa non oltre 1,5 volte.

## Ricette congelate
Congelate il 2 gennaio 2027, prima che qualcuno legga il 2021-2024. Valgono per intero le regole scritte in testa a `ricette.py`, che non usa altri file della cartella e non si cambia più. Comando: `FOREX_GIUDIZIO=82 PYTHONPATH=. python3 -m forex.ricerca.prova_082.ricette N`.

1. **Ricetta 1**: A + 0,8 G + 0,4 B nello stesso conto.
2. **Ricetta 2**: A + 0,8 G + 0,4 B + 0,4 D + 0,25 E.
3. **Ricetta 3**: A + 0,8 G.

Candele di un'ora, ora di New York, ordini a mercato al sesto minuto dell'ora dopo il segnale.
* **A, il dollaro continua**: 7 coppie maggiori col dollaro, dalle 8 alle 16, solo con le ultime 48 ore mosse. Un movimento di 24-72 ore oltre 2 volte il normale, non già in corsa da dieci giorni, si segue per 36-60 ore.
* **G, lo strappo nella calma**: 7 coppie delle emergenti, dalle 3 alle 11, solo con le ultime 48 ore calme. Un movimento di 4-12 ore oltre 2 volte il normale si segue per 72-120 ore.
* **B, gli incroci simili tornano indietro**: ogni lunedì alle 8, su 10 incroci, posizione contro il movimento di 1440-2880 ore.
* **D, la corona norvegese segue il dollaro australiano**: dopo un movimento di 24-72 ore dell'australiano oltre 1,75 volte il normale, per 48-72 ore.
* **E, nella calma il dollaro torna indietro**: 7 maggiori, contro il movimento di 96-168 ore oltre il normale, per 96-120 ore.
* **Quote**: a rischio uguale, al massimo 2,5 volte il conto per coppia e 5 in tutto.

Il numero di ricette contate nell'esame è 3.
