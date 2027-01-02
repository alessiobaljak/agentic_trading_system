# Prova 83, ricerca nei dati: valute emergenti e scandinave, prezzo e interessi insieme, tenute da tre giorni a sei mesi

Terreno scritto dalla sessione principale il 2 gennaio 2027, prima di ogni calcolo. Non c'è un'idea da verificare: la regola la trova chi cerca, guardando i dati («l'obiettivo è trovare, non andare a indovinare ma a trovare», il proprietario, 2 gennaio 2027). Nessun risultato di altre prove in questo file.

## Dove si cerca
Le coppie con almeno una valuta fra corona svedese, norvegese e danese, zloty, fiorino, corona ceca, lira turca, rand, peso messicano, dollaro di Singapore e di Hong Kong, da sole, fra loro e accanto alle principali (che si possono usare anche come copertura). Conta tutto quello che entra nel conto: il prezzo e gli interessi di ogni notte, incassati e pagati, con il margine vero. Tutti i dati in casa: prezzi da un minuto a un mese, tassi ufficiali e loro cambi, titoli di Stato, borse dei paesi, oro e petrolio, dati economici, posizioni dei fondi dove ci sono, decisioni delle banche centrali, calendario. Tenute da tre giorni a sei mesi.

## Gli anni
* **Ricerca**: 2016-2020. I dati si leggono solo con `forex/ricerca/anni_di_ricerca.py`, che si ferma al 31 dicembre 2020 (il 2013-2015 dà solo storia ai segnali).
* **Giudizio**: 2021-2024. Chi cerca non lo legge mai, nemmeno per contare. Lo calcola un altro ricercatore, una volta sola, con le ricette già salvate.
* Il 2025-2026 è chiuso come sempre.

## Che cosa può variare
Tutto: le coppie (una, poche, tutte), i dati e i segnali e quanti insieme, il fatto che fa entrare e uscire, pesi scelti a mano o da un modello che impara (rette, alberi, reti), comprare o vendere o tutti e due, ordini a mercato o in attesa, protezioni, obiettivi, uscite, durata, quote, quante posizioni, copertura, leva. Nessun tetto ai tentativi.

## Che cosa si cerca
La ricetta che fa crescere di più il conto dopo tutte le spese, con una discesa fino al 30% e al massimo 5 volte il conto. Deve poter chiudere ogni anno in guadagno. Si cercano guadagni grandi: almeno 10 punti l'anno se riesce.

## Spese e conto
Conto da 10.000 $. Spese, interessi, margine, orari e difetti dei dati come in `forex/README.md`, sempre accesi: `spese.differenza` all'ora in cui si compra, `spese.scarto` a ogni ordine, `spese.notte` per ogni notte. Un ordine in attesa è eseguito solo se il prezzo passa oltre il livello di almeno la differenza, mai al tocco. Un'uscita slittata per un buco nei prezzi si conta a parte.

## Che cosa si consegna
1. Il programma della ricerca e, in `varianti.csv`, una riga per ogni famiglia di tentativi con quante versioni ha.
2. **Da una a tre ricette congelate**, in ordine, in `ricette.py`: `PYTHONPATH=. python3 -m forex.ricerca.prova_083.ricette N` calcola la ricetta N dal 2016 a `anni_di_ricerca.FINE` e salva `serie_ricetta_N.csv` (un numero per ogni giorno di `calendario()`) e le operazioni. Legge i dati solo con `anni_di_ricerca`: così chi giudica lo lancia identico, e i dati arrivano da soli al 2024. Ogni scelta è scritta; per i modelli anche come e quando si riallenano, sempre solo col passato.
3. Quanto rendono negli anni di ricerca, anno per anno e pezzo per pezzo, prima e dopo le spese, e quanto rende una ricerca uguale su segnali mescolati.
4. Il perché che si vede nei dati: chi paga. Se non si capisce si scrive «non si capisce».

Se non c'è niente che valga la pena, lo si scrive e non si congela niente.

## Esame (`REGOLE_COMUNI.md` sezione 4)
L'esame del forex su tutto il 2016-2024: guadagno netto positivo, nessun anno in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 (`esame.esame`, contando le ricette congelate). In più, sul 2021-2024 da solo: ogni anno in guadagno e probabilità da 0,95 (`esame.giudizio`). Ogni ricetta fa l'esame da sola; se ne passa più d'una va avanti quella con il t più alto. Accanto, senza decidere: mesi in guadagno su 100, differenza doppia, perdita peggiore dentro il giorno, quota di guadagno da una sola valuta.

## 2025-2026 (solo se passa e col PASS del revisore)
Stesso programma: guadagno netto positivo, Sharpe almeno la metà di quello del 2021-2024, discesa non oltre 1,5 volte.

## Ricette congelate
Congelate il 2 gennaio 2027, prima che qualcuno legga il 2021-2024. Valgono per intero le regole scritte in testa a `ricette.py`, che non usa altri file della cartella e non si cambia più. Comando: `FOREX_GIUDIZIO=83 PYTHONPATH=. python3 -m forex.ricerca.prova_083.ricette N`.

1. **Ricetta 1**: A + B + D + E nello stesso conto.
2. **Ricetta 2**: A + B + D.
3. **Ricetta 3**: A + B + C + D + E, con un terzo di rischio in più.

Valute contro dollaro, ordini a mercato alle 9:00 di New York, con dati noti la sera prima.
* **A, dopo la banca centrale americana**: dal giorno dopo la riunione si compra dollaro per sette giorni; nel resto del tempo una piccola quota opposta.
* **B, sorprese di crescita fuori dagli Stati Uniti**: uscito meno previsto, sommato su 20-90 giorni; il peso raddoppia se il prezzo è d'accordo.
* **C, gestori contro fondi a leva**: si seguono i gestori quando i due gruppi si spostano in versi opposti.
* **D, fine mese**: dal quartultimo all'ultimo giorno si comprano le valute europee se la borsa americana è salita nel mese, si vendono se è scesa.
* **E, ritorno**: dall'ultimo giorno del mese al sesto del mese dopo, il contrario di D.
* **Panieri**: A, B, C su corona svedese e norvegese, zloty, rand, peso e Singapore; D, E su corona danese, svedese e norvegese e zloty. Pesi inversi alla volatilità, al massimo 5 volte il conto.

Il numero di ricette contate nell'esame è 3.

**Imprecisioni note del rapporto della ricerca, non corrette nei file** (dette da chi ha cercato; non toccano `ricette.py`): in `varianti.csv` manca la riga di `ricerca_79` (528 versioni); in `RISULTATI.md` le famiglie sono 36 e le versioni circa 66.600, e di E torna indietro circa metà della spinta, non un terzo; in `AMBIGUITA.md` la tenuta massima è 58 giorni di scambio, non 33.
