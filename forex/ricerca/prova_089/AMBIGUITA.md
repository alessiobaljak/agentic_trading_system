# Prova 89: letture delle regole chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 17:41 UTC (`date -u`), prima di qualunque calcolo di rendimento e prima dei controlli.

## Dati e orologio
1. Giorno di scambio: dalle 17:00 alle 17:00 di New York, lun-ven, senza 25 dicembre e 1° gennaio (le due sessioni di quei giorni non si simulano).
2. Istanti: 43 decisioni (18:10, 18:40, ... 15:10 di New York) più la chiusura delle 15:40.
3. "Prezzo a un istante T" = chiusura dell'ultimo minuto cominciato prima di T e non prima di T meno 5 minuti.
4. Movimento di una guida su 10 o 60 minuti: serve il prezzo a T e a T meno la finestra; se ne manca uno, la guida vale zero. Per la valuta, se manca a T
   non si decide niente sulle sue coppie (si tiene quello che c'è); se manca solo l'inizio della finestra, il movimento manca (segnali 7 e 8 spenti).
5. Dollaro comune: media delle sette principali che hanno il prezzo, esclusa la valuta stessa.
6. Controllo dell'orologio (punto 15.1), criteri fissati prima di guardare. Minuto più agitato: il minuto dell'ora locale della borsa con la mediana più alta
   di (massimo meno minimo) / chiusura, fra i minuti presenti in almeno metà dei giorni del gruppo; passa se è l'apertura, con un minuto di tolleranza.
   Petrolio e oro non hanno una borsa: per loro solo il legame. Legame: correlazione dei movimenti al minuto, in valore assoluto, ai ritardi
   -60, -30, -5, -2, -1, 0, 1, 2, 5, 30, 60 (positivo = la guida anticipa); passa se il massimo è a 0 o 1. Coppie vicine fissate prima: borsa americana e
   australiana e Hong Kong con australiano-yen, giapponese con dollaro-yen, tedesca con euro-yen, inglese con sterlina-yen, petrolio con il canadese
   contro dollaro, oro con l'australiano contro dollaro. Una guida passa in un anno solo se passa in tutte e tre le parti (estate, inverno, settimane fra i
   due cambi d'ora: le tre parti si dividono per tutte le guide con l'ora legale di New York e di Londra, perché è lì che l'orologio della fonte può sbagliare).

## Segnali
7. "Movimento tipico" ovunque = radice della media dei quadrati (senza togliere la media). Servono almeno 30 giorni validi su 60.
8. Regressione delle guide: senza termine fisso, sui 120 giorni di scambio prima, solo dove la valuta ha il movimento; senza 120 giorni di storia i segnali sono spenti.
9. Ampiezza di un segnale: media del valore assoluto dove è acceso (diverso da zero), 12 valute principali dell'elenco, 250 giorni prima (meno all'inizio della storia).
   Le sei valute delle letture accanto usano la stessa ampiezza e gli stessi pesi.
10. Segnali 13 e 14: finestre [cambio meno 120 minuti, cambio) e (cambio, cambio più 120 minuti]; più finestre sovrapposte contano una volta.
11. Segnale 15: ufficio = 9:00 compreso, 17:00 escluso, ora locale, lun-ven. Corone, zloty, fiorino, lira: Londra; dollaro di Hong Kong: Hong Kong.
12. Segnale 16: media del movimento fra T e l'istante dopo, stessa casella, 40 giorni prima, almeno 20 validi.
13. Segnale 11: "il giorno prima" = il giorno di scambio precedente (per lunedì, venerdì).
14. Segnale 12: movimento dalle 16:00 alle 16:00 di New York fra due giorni consecutivi del calendario; tipico = i 60 prima; il crollo del giorno d-1 vale
    nel giorno di scambio d, fra le 8:10 e le 14:40 di Tokyo.

## Pesi
15. Due serie di pesi, una per i 60 minuti e una per le 3 ore ("un peso solo per segnale" = uguale per tutte le valute). Nessun termine fisso.
16. Il movimento da prevedere parte dall'istante T (come è scritto), non dall'entrata.
17. Esempi: 12 valute principali, da luglio 2013; peso dell'esempio = 0,5 elevato a (giorni di calendario di distanza / 730,5). Penale = 1% della diagonale media.

## Quando si scambia
18. Se i 60 minuti e le 3 ore superano la soglia in versi opposti non si entra. Si gira solo quando vale la condizione di uscita (nessuna delle due previsioni
    dallo stesso lato) e l'altro lato supera la soglia.
19. Uscite da segnale: apertura del minuto hh:11 (o hh:41), come le entrate. Chiusura programmata: apertura del minuto 15:40.
20. Ordine dei posti: prima il rapporto più alto fra la previsione (la maggiore delle due dallo stesso lato) e la spesa stimata. Prima le uscite, poi le entrate.
21. "Esposizione su una valuta": netta (comprate meno vendute), al massimo 2 volte il conto.
22. Quota = 0,5 del conto di inizio giornata. Serie giornaliera = somma dei guadagni netti delle operazioni del giorno (il conto si compone di giorno in giorno).
23. Uscita slittata: alle 17:00 di New York si segna all'ultimo prezzo, il resto va al giorno in cui si esce; si paga la notte. Il posto resta occupato solo fino alla decisione di uscita.
24. Coppia da sola: 1 volta il conto, stessa regola, nessun tetto di posti. Le "altre 11" sono un conto a parte con le stesse regole.
25. "Entrata senza il minuto vuoto / con 5 minuti vuoti": cambia solo il minuto dell'entrata (hh:10 o hh:15); le uscite restano come in A.
26. 15 gennaio 2015: stessa regola sul 2015, guadagno con i soli prezzi.
27. Conto delle occasioni (15.4), coppie fissate prima di contare: USDJPY, EURJPY, GBPJPY, AUDJPY, NZDJPY, CADJPY, ZARJPY, AUDUSD, NZDUSD, USDCAD,
    USDNOK, EURNOK, USDMXN, USDZAR, EURAUD. Passa se il numero per anno sta fra 541 e 1.083 (812 più o meno un terzo).
28. Guide mescolate (15.5): il controllo si fa sui segnali che dipendono solo dalle guide (1-6 e 12), perché gli altri guardano la valuta vera e possono
    guadagnare anche con guide a caso; passa se la media del guadagno prima delle spese delle 50 mescolate non si distingue da zero (t sotto 3 in valore
    assoluto). La versione intera con guide mescolate si riporta accanto, senza decidere.

## Spese: dove sta ciascuna (file di questa cartella)
29. Differenza fra i prezzi: `spese.differenza` all'ora in cui si compra, dentro i prezzi, una per giro (`motore.spese_di`).
30. Commissione 0,007% a giro: già dentro `spese.differenza`.
31. Scarto: `spese.scarto` a ogni ordine, due a giro (`motore.spese_di`).
32. Spesa per 3: differenza del mercato e scarto, per ogni ordine entro 5 minuti (prima o dopo) da una riunione di `banche_centrali.csv`, per tutte le coppie;
    e per gli ordini dentro i 5 minuti che cominciano alle ore fisse di ogni giorno della scheda (`motore.forti`). Per costruzione le ore fisse non si toccano (controllo 15.7).
33. Interessi della notte: `spese.notte`, solo per le uscite slittate (`motore.spese_di`). Lira venduta: accanto, interesse più alto di 20 punti.
34. Valuta del guadagno: convertita in dollari al cambio dell'entrata e dell'uscita (`motore.spese_di`).
35. La spesa per decidere è la tabella fissa del punto 8 delle regole, non `differenze.csv`.

## Esito dei controlli (2 gennaio 2027)
* 17:52 UTC, controllo 15.1 (orologio): NON superato per la borsa americana negli anni 2013, 2014, 2016-2022 e 2024 (criterio del punto 6). Per la regola 15.1 la prova si ferma qui.
* 17:52 UTC, controllo 15.2 (minuti): scritto in controllo_minuti.csv.
* Controlli 15.3-15.7: non eseguiti. Nessun rendimento calcolato.
* Il punto 6 non è stato cambiato dopo aver visto i dati.

## Aggiunte dopo la modifica del controllo 15.1, scritte alle 17:58 UTC, prima di ogni rendimento e prima del conto delle occasioni
36. Guide spente dal nuovo controllo 15.1 (solo legame): giapponese nel 2022, inglese nel 2017 (dal file controllo_orologio.csv).
37. Conto delle occasioni: decide il conto su tutte le finestre di 10 minuti di fila (ogni 10 minuti dalle 18:10 alle 15:10); accanto quello sui soli istanti di decisione.
    Coefficienti: quelli del giorno, stimati come per i segnali.
38. Guide mescolate: si mescola fra i giorni anche il dollaro comune (è la nona guida).

## Esito dei controlli dopo la modifica (2 gennaio 2027, scritto alle 18:13 UTC)
* 15.1 (solo legame, come riscritto dalla sessione principale): superato dalla borsa americana; spente la giapponese nel 2022 e l'inglese nel 2017.
* 15.2: controllo_minuti.csv (17:52).
* 15.3 (18:00): superato, scarto zero in segnali, pesi, previsioni su dieci istanti.
* 15.4 (17:59 e 18:00): NON superato. Con le nove guide 2.894 occasioni l'anno contando ogni 10 minuti (punto 37), 1.124 sui soli istanti di decisione; l'intervallo era 541-1.083.
* 15.5 (18:12): superato sul criterio del punto 28 (t 0,75), ma debole: 30 giri su 50 senza operazioni.
* 15.6 (18:00): superato. 15.7 (17:59): superato.
* La prova si ferma al 15.4. Nessun rendimento delle versioni calcolato. Il punto 37 non è stato cambiato dopo il conto.

## Dopo la ripresa
39. Controllo 15.4 accettato dalla modifica della sessione principale, scritta nelle regole alle 18:14 e salvata prima dei rendimenti delle versioni (tre guide, istanti di decisione: 841 contro 812).

## Scritte DOPO i rendimenti: come sono state fatte le misure accanto (nessuna tocca le versioni né l'esame)
40. Letture accanto: nella probabilità le tre versioni più la lettura; "altre 11" con le 48 coppie da sole più il conto stesso.
41. Perdita dentro il giorno: posizioni segnate ogni minuto sul prezzo di vendita, spese dell'operazione tolte dall'entrata, senza il cambio del momento finché è aperta.
42. Entrata a hh:10 con uscite a hh:11: nei rigiri la vecchia e la nuova posizione si sovrappongono per un minuto (massimo aperte 17 in quella lettura).
43. Segnale più pesante: quello con il contributo più grande, nel verso dell'operazione, alla previsione che l'ha aperta.
