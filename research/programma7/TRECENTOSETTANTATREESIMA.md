# Prova 373 — le rimaste indietro dopo una giornata di salita larga, contro il Bitcoin (idea 362)

Regole scritte da strategy-scout il 2 gennaio 2027, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non apre risultati di altre. Dove non è scritto altro vale `METODO_PROVE.md`.

## Fonte e perché
«Tokenomics in the Metaverse: understanding the lead–lag effect among emerging crypto tokens», Financial Innovation 10, 2024 (https://link.springer.com/article/10.1186/s40854-023-00594-z): fra i gettoni di un settore
quelli molto scambiati si muovono prima, quelli poco scambiati seguono. Letto solo il riassunto trovato dalla ricerca, non il testo. Portarlo a tutto il mercato e a una giornata larga è **nostro**: chi compra a pacchetti arriva
sulle monete secondarie il giorno dopo. Dall'altra parte: chi vende la moneta ferma pensando che sia debole.

## Parenti (solo nomi) e domanda diversa
Prova 195 (il ritardo di prezzo fra le monete), prova 330 (le sorelle di chi esplode), prova 329 (l'accensione della marea), prova 336 (il giorno nero, lo specchio in discesa), scheda J-002.
Qui: dopo **una giornata** in cui sale quasi tutto, comprare chi è rimasto più indietro.

## Dati e disponibilità
In casa: `lettori.giornaliere()`. Segnale noto alle 00:00 di d+1.

## Universo
Le 100 del metodo fino a d−1.

## Segnale
Giornata larga: almeno l'85% delle monete dell'universo in salita nel giorno d (chiusura su chiusura) **e** mediana dei rendimenti almeno +3%. Rimaste indietro: le 10 col rendimento più basso del giorno.

## Ordini: entrata, uscita, tipo di ordine, spese
A mercato all'apertura di d+1. Spese e funding come da metodo.

## Quote, posti, copertura
Metà del conto sulle comprate (un ventesimo ciascuna), vendita di Bitcoin per lo stesso valore.

## Versioni (fisse; la principale è A)
* **A**: fra tutte le 100, uscita dopo un giorno. Se anche il giorno dopo è largo vale il punto 36 del metodo: le uscenti escono e non si rientra sulle stesse monete; le altre nuove entrano.
* **B**: come A, ma scelte fra le 50 meno scambiate dell'universo (la lettura più vicina allo studio).
* **C**: come A, tenute 3 giorni, con un terzo della quota (un sessantesimo del conto per moneta) per ogni segnale; i gruppi si sommano.

## Casi contati (giornate con segnale, 2021 / 2022 / 2023 / 2024)
73 / 58 / 38 / 61, uguali per le tre versioni.

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
Controllo a caso (punto 47: stesse giornate, 10 monete a caso); lato comprato e copertura separati; ritardo di un'ora.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, regola 12.

## Che cosa la farebbe fallire
Chi resta indietro ha un motivo (notizia cattiva, sblocco) e continua a restare indietro; oppure il recupero è più piccolo delle spese dei due lati.

## Adottata dalla sessione principale (2 gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo (sessione principale, 2 gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **C, stessa moneta in più gruppi**: il punto 36 del metodo non vale. Ogni segnale apre un lotto di un sessantesimo che esce dopo 3 giorni; se nello stesso istante un lotto esce e uno entra sulla stessa moneta, un ordine solo sulla differenza. Un'operazione va da quando la moneta passa da zero a comprata a quando torna a zero.
2. **Copertura**: a ogni mezzanotte con un'entrata o un'uscita il Bitcoin venduto si porta al valore, all'apertura, delle monete rimaste comprate, un ordine solo sulla differenza, in giù a 0,001. Negli altri giorni non si tocca.
3. **Bitcoin fra le rimaste indietro**: resta in classifica, posizione unica netta (metodo, punto 28).
4. **Limite del 100% in C**: si riducono in proporzione solo gli acquisti nuovi, senza ridistribuire; si conta.
5. **Giorni larghi di fila in A**: la classifica delle 10 si fa con tutte; quelle in uscita che sono fra le 10 escono senza rientrare e senza sostitute, il loro ventesimo resta in contanti.
6. **Segnale**: contano le monete con volume sopra zero e chiusura in d−1 e in d; «in salita» strettamente sopra zero; quota da 0,85 e mediana da 0,03, 12 decimali; sempre su tutto l'universo, anche per B; a parità l'ordine alfabetico.
7. **B**: le ultime 50 per mediana del volume fino a d−1; se sono 50 o meno, tutte.
8. **Primo e ultimo segnale**: d dal 31 dicembre 2020 al 30 dicembre 2024; i casi si contano nell'anno d'entrata; alla fine si chiude all'ultima chiusura del 31 dicembre 2024.
9. **Controllo a caso**: 200 estrazioni, seme 373, tante monete quante la strategia ne ha aperte davvero, fra quelle con il segnale calcolabile (le 100 per A e C, le 50 per B), tolte in A quelle in uscita; in C per ogni lotto; la copertura segue.
10. **Lati separati**: due contributi dentro lo stesso conto.
11. Minuti: scarico autorizzato solo per i dieci giorni peggiori di una versione che passa, solo 2021-2024.
