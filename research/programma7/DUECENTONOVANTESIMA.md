# Prova 290 — SC: smettere di aspettare il prezzo quando scappa (gli ordini del lunedì di F5)

Regole della sessione principale, 22 dicembre 2026, 08:22 UTC, **scritte prima di ogni calcolo delle varianti**. Idea 296 (backlog P53; il proprietario, 22 dicembre: «stavamo parlando di spese
aspettando prezzo vs comprando subito»). Misura dell'esecuzione, non una strategia nuova.

## Cosa si sa già (visto)
`research/miglioramenti/misure_f5/f5_limite_o_mercato.py`, 311 lunedì dal 2021 al 14 dicembre 2026, al 300%: con la regola di oggi (ordine limite al prezzo dell'apertura per 60 minuti, poi a
mercato) F5 spende il 30,0% del conto in tutto, a mercato subito il 44,3%. Il 2% degli ordini che non si eseguono fa 16,7 punti su 30. Visti anche i totali del 2025-2026 della regola di oggi e
la spesa di lunedì 21 dicembre 2026 (71,78 dollari contro 16,30); **nessuna soglia e nessuna attesa più corta è stata calcolata**.

## Perché può funzionare e perché può non funzionare
* Se nell'ora dopo la mezzanotte (il regolamento del funding, tanti ordini nello stesso verso) i prezzi che scappano continuano a scappare, comprare prima costa meno.
* **Contro, scritto subito**: in un prezzo che si muove a caso fermarsi prima non cambia la spesa media: toglie solo i lunedì peggiori e rinuncia agli ordini che il prezzo sarebbe tornato a
  prendere. Se torna indietro, costa di più. Quindi il guadagno atteso è piccolo: circa 14 USDT l'anno su 1.000 se la spesa dei mancati si dimezza, probabilità 0,2; atteso circa 3 USDT l'anno.

## Dati
Le variazioni di peso del lunedì di F5 al 300% (stessa funzione della misura sopra), dal 4 gennaio 2021 al **30 dicembre 2024**. Per ogni ordine le candele da 1 minuto dell'archivio pubblico di Binance
(`data/futures/um/daily/klines/<S>/1m/`) dalle 00:00 alle 01:00 UTC del lunedì. Si scaricano solo dove servono: una soglia può scattare solo se nell'ora il prezzo è andato contro almeno della soglia più
piccola (dalle candele da 1 ora che abbiamo); per le attese più corte serve ogni ordine. Se scaricarli tutti occupa troppo, lo si dice in verifica con i numeri. Dell'ora si tengono solo le 61
righe in un archivio compatto fuori da git (`research/data/`), e il file scaricato si cancella.

## La regola di oggi e le varianti (fissate qui)
Base: limite al prezzo p0 dell'apertura delle 00:00; eseguito quando il minimo (compra) o il massimo (vende) di un minuto va oltre p0: costo 0,02%; altrimenti alle 01:00 a mercato (0,05% + scarto, più il
movimento contro).
* **S25, S50, S100**: come la base, ma se alla chiusura di un minuto l'ordine non è eseguito e il prezzo è andato contro di almeno 0,25%, 0,50% o 1,00% da p0, si esegue a mercato all'apertura
  del minuto dopo;
* **A15, A30**: come la base, ma l'attesa finisce dopo 15 o 30 minuti.
Accanto: a mercato subito. In un minuto in cui il prezzo tocca sia p0 sia la soglia vale l'esecuzione a p0 solo se la chiusura del minuto non è oltre la soglia.

## Esame
La variante si sceglie sul 2021 (la spesa più bassa) e si giudica sul 2022-2024 (157 lunedì). Passa se valgono tutti:
1. la spesa totale è più bassa della base di almeno il 15%;
2. è più bassa in ognuno dei tre anni;
3. resta più bassa togliendo i 5 lunedì in cui fa risparmiare di più;
4. il t della differenza per lunedì è almeno 2;
5. con lo scarto triplo negli ordini a mercato resta più bassa;
6. sugli stessi lunedì, con gli ordini di F5 con la tendenza e il tetto al 50% (la candidata per il conto vero), la spesa è più bassa della base anche lì.
Accanto, senza peso: il lunedì peggiore, la spesa dei mancati, quanti ordini scattano e quanti di questi il prezzo sarebbe tornato a prendere, e tutte le varianti sul 2022-2024.
Il cancello di partenza: la base con le candele da 1 minuto deve dare, dal 2021 al 2024, la stessa spesa totale di quella con le candele da 1 ora entro il 5%.

## Cosa succede dopo
Se passa: revisore; poi, prima del bot, il codice degli ordini (paper e demo) con live-path-reviewer e l'ok del proprietario per il riavvio. Il periodo 2025-2026 si apre una volta sola con lo stesso codice
(`research/VAULT.md`). Se non passa la regola resta quella di oggi. Conta 0 varianti nel mazzo (misura dell'esecuzione, come la 283).

## Consegna
`research/programma7/duecentonovantesima.py`, `RISULTATI_DUECENTONOVANTESIMA.md`, `risultati_duecentonovantesima/`, `research/trials/duecentonovantesima.csv`.

## Chiuso prima del calcolo (sessione principale, 22 dicembre 2026, 08:32 UTC; verifica in `verifica_duecentonovantesima.md`)
Le undici scelte della verifica sono accettate tutte, prima di vedere qualunque spesa delle varianti. Le principali: tutti gli ordini a 1 minuto (nessun filtro), con il lunedì 30 dicembre 2024; nessuno stop;
F5 con la tendenza e il tetto è la serie B della prova 282; eseguito se il prezzo va oltre p0 in senso stretto; soglia se la chiusura del minuto è contro di almeno la soglia (anche nel minuto che tocca
entrambi); a mercato all'apertura del minuto dopo; file assente: a mercato a p0 per base e varianti, contato; la scelta sul 2021 è la spesa più bassa di F5; se il cancello del 5% non passa ci si ferma.
I dati: `research/programma7/minuti_lunedi.py` (12.757 file da 1 minuto, scaricati dalla sessione principale), letti da `research/data/minuti_lunedi/minuti_2021-01-04_2024-12-30.npz`.
