# Prova 80, ricerca nei dati: dentro la giornata, su tutte le coppie

Terreno scritto dalla sessione principale il 2 gennaio 2027, prima di ogni calcolo. Non c'è un'idea da verificare: la regola la trova chi cerca, guardando i dati («l'obiettivo è trovare, non andare a indovinare ma a trovare», il proprietario, 2 gennaio 2027). Nessun risultato di altre prove in questo file.

## Dove si cerca
Dove si muovono i soldi dentro la giornata: candele da 1 minuto a 4 ore di tutte le 48 coppie, da sole e una contro l'altra; ore di Tokyo, Londra e New York; giorni del mese e della settimana; dati economici; decisioni delle banche centrali; borsa americana, oro e petrolio al minuto. Tenute da un minuto a un giorno, con o senza la notte.

## Gli anni
* **Ricerca**: 2016-2020. I dati si leggono solo con `forex/ricerca/anni_di_ricerca.py`, che si ferma al 31 dicembre 2020 (il 2013-2015 dà solo storia ai segnali).
* **Giudizio**: 2021-2024. Chi cerca non lo legge mai, nemmeno per contare. Lo calcola un altro ricercatore, una volta sola, con le ricette già salvate.
* Il 2025-2026 è chiuso come sempre.

## Che cosa può variare
Tutto: le coppie (una, poche, tutte), l'ora e la città, il fatto che fa partire l'operazione, i segnali e quanti insieme, pesi scelti a mano o da un modello che impara, comprare o vendere o tutti e due, ordini a mercato o in attesa, protezioni, obiettivi, uscite, durata, quote, quante posizioni, copertura, leva. Nessun tetto ai tentativi.

## Che cosa si cerca
La ricetta che fa crescere di più il conto dopo tutte le spese, con una discesa fino al 30% e al massimo 5 volte il conto. Deve poter chiudere ogni anno in guadagno. Si cercano guadagni grandi: almeno 10 punti l'anno se riesce.

## Spese e conto
Conto da 10.000 $. Spese, interessi, margine, orari e difetti dei dati come in `forex/README.md`, sempre accesi: `spese.differenza` all'ora in cui si compra, `spese.scarto` a ogni ordine, `spese.notte` per ogni notte. Un ordine in attesa è eseguito solo se il prezzo passa oltre il livello di almeno la differenza, mai al tocco. Un'uscita slittata per un buco nei prezzi si conta a parte.

## Che cosa si consegna
1. Il programma della ricerca e, in `varianti.csv`, una riga per ogni famiglia di tentativi con quante versioni ha.
2. **Da una a tre ricette congelate**, in ordine, in `ricette.py`: `PYTHONPATH=. python3 -m forex.ricerca.prova_080.ricette N` calcola la ricetta N dal 2016 a `anni_di_ricerca.FINE` e salva `serie_ricetta_N.csv` (un numero per ogni giorno di `calendario()`) e le operazioni. Legge i dati solo con `anni_di_ricerca`: così chi giudica lo lancia identico, e i dati arrivano da soli al 2024. Ogni scelta è scritta; per i modelli anche come e quando si riallenano, sempre solo col passato.
3. Quanto rendono negli anni di ricerca, anno per anno e pezzo per pezzo, prima e dopo le spese, e quanto rende una ricerca uguale su segnali mescolati.
4. Il perché che si vede nei dati: chi paga. Se non si capisce si scrive «non si capisce».

Se non c'è niente che valga la pena, lo si scrive e non si congela niente.

## Esame (`REGOLE_COMUNI.md` sezione 4)
L'esame del forex su tutto il 2016-2024: guadagno netto positivo, nessun anno in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 (`esame.esame`, contando le ricette congelate). In più, sul 2021-2024 da solo: ogni anno in guadagno e probabilità da 0,95 (`esame.giudizio`). Ogni ricetta fa l'esame da sola; se ne passa più d'una va avanti quella con il t più alto. Accanto, senza decidere: mesi in guadagno su 100, differenza doppia, perdita peggiore dentro il giorno, quota di guadagno da una sola valuta.

## 2025-2026 (solo se passa e col PASS del revisore)
Stesso programma: guadagno netto positivo, Sharpe almeno la metà di quello del 2021-2024, discesa non oltre 1,5 volte.

## Ricette congelate
Congelate il 2 gennaio 2027, prima che qualcuno legga il 2021-2024. Valgono per intero le regole scritte in testa a `ricette.py`, che non usa altri file della cartella e non si cambia più. Comando: `FOREX_GIUDIZIO=80 PYTHONPATH=. python3 -m forex.ricerca.prova_080.ricette N`.

1. **Ricetta 1**: A + B + C nello stesso conto.
2. **Ricetta 2**: solo A.
3. **Ricetta 3**: solo B.

Ora di Londra, ordini a mercato, 42 coppie (fuori i tre cambi legati e la lira turca).
* **A, cambio di Londra**: alle 16:01 si scambia contro il movimento di ogni coppia fra le 15:30 e le 16:00; quanto ne torna indietro si impara ogni 1° gennaio sui giorni dal 16 febbraio 2015, con un punto di partenza di un quinto che pesa 250 giorni. Si chiude alle 9:00 del giorno dopo.
* **B, fine mese**: se la borsa americana è salita nel mese, alle 16:01 del terzultimo e del penultimo giorno si vendono dollari; alle 16:01 dell'ultimo si gira e si chiude alle 14:50 del primo giorno nuovo. Borsa scesa: il contrario.
* **C, vigilia della banca centrale americana**: dollari venduti dalle 16:01 del giorno prima alle 18:45 del giorno della riunione.
* **Quote**: il massimo di attesa meno spese meno rischio; somma delle posizioni fino a 5 volte il conto, nessuna valuta (dollaro escluso) oltre 3.

Il numero di ricette contate nell'esame è 3.
