# Prova 065: ambiguità chiuse prima di ogni rendimento

Regole: `/home/user/agentic_trading_system/forex/ricerca/prova_065/REGOLE.md` (salvate in git prima del calcolo). Chiuse il 2 gennaio 2027 alle 09:53 UTC, prima di ogni calcolo. Nessuna cambia la domanda.

## Posizioni degli speculatori
1. Un rapporto con data D si usa dal primo lunedì dopo il venerdì della sua settimana (martedì: D+6; lunedì di festa: D+7). L'indice conta le righe dei rapporti (ultimi 156, almeno 104), scaricati dal 2012 al 31/12/2024.
2. Nelle settimane di festa la pubblicazione può scivolare al lunedì alle 15:30: la decisione d'entrata e d'uscita è alle 16:00, quindi il dato è già noto quando si decide.
3. Periodi dei rapporti in ritardo, lettura larga: dal 1° dicembre 2018 all'8 marzo 2019 compresi e dal 31 gennaio al 21 marzo 2023 compresi. Niente entrate nuove, niente uscite per posizioni.

## Notizia fallita
4. Giorno di scambio: dalle 17:00 alle 17:00 di New York, i giorni di `dati.giorni(coppia)`; si scambia solo nei giorni di `calendario()`.
5. "Ultimo prezzo prima di T" = chiusura del minuto più recente che comincia fra T−5 e T−1. Il "prezzo delle 15:59" è la chiusura del minuto 15:59 (il prezzo delle 16:00 meno un istante), con la stessa tolleranza. La "chiusura di ieri" è l'ultimo prezzo del giorno di scambio precedente.
6. "Stessa ora dell'orologio": il movimento di 30 minuti che comincia alla stessa ora di New York, calcolato su tutti i giorni di scambio. Per gli annunci la storia è quella dell'ora di New York in cui cade quell'annuncio.
7. Storia del percentile e del massimo dei 20 giorni: si usano anche i prezzi del 2015 (scheda del mercato: prima del 2016 solo storia per i segnali). Le entrate cominciano il 1° gennaio 2016.
8. Annunci ignorati: quelli fra le 15:00 (escluse) e le 17:00 di New York. Quelli della sera (Giappone, Australia) appartengono al giorno di scambio dopo e contano.
9. Le ore degli annunci sono quelle del file, anche quella fissa del Giappone (si segnala nei risultati, non si corregge).
10. Versione B: "massimo del giorno" = dalle 17:00 di ieri alle 15:59; "quello dei 20 giorni prima" = il più alto dei massimi dei 20 giorni di scambio interi precedenti (servono tutti e 20).

## Entrata, protezione, uscita
11. Entrata: apertura del primo minuto fra le 16:00 e le 16:04.
12. Protezione di chi vende: massimo di vendita × (1 + differenza all'entrata), confrontato con il prezzo d'acquisto (vendita × (1 + differenza di quel minuto, per 3 nella parte di mercato nelle ore di notizia)). Di chi compra: minimo di vendita, confrontato con il prezzo di vendita. Si guarda dal minuto d'entrata compreso; se il minuto apre già oltre, si esce all'apertura.
13. Distanza = |prezzo a cui si è entrati davvero (con differenza e scarto) − livello di protezione| / prezzo d'entrata.
14. "Conto" per la quantità e per il limite di 5 volte: il conto valutato alle 17:00 del giorno prima. Le posizioni già aperte pesano per il loro valore in dollari di quella sera. Le uscite per posizioni delle 16:00 liberano spazio prima delle entrate delle 16:00.
15. Uscita per posizioni: primo giorno di scambio dopo l'entrata in cui l'indice usabile soddisfa la condizione, alle 16:00; se manca il prezzo, al primo prezzo dopo.
16. Fine: al 31/12/2024 si chiude all'ultimo prezzo prima delle 17:00.
17. Guadagno in dollari al cambio del minuto di uscita; posizioni aperte al cambio delle 17:00.

## Dove sta ogni spesa (`conto.py` e `segnali.py` in questa cartella)
18. Differenza fra acquisto e vendita, con la commissione 0,007% dentro: `spese.differenza` all'ora d'entrata, una per giro (chi compra la paga entrando, chi vende la paga uscendo). La regola di questa prova dice "all'ora d'entrata" e vale sulla scelta fissa della scheda.
19. Scarto di ogni ordine: `spese.scarto`, all'entrata e all'uscita (0,002%, 0,01% per USDMXN).
20. Notizie forti: per 3 la differenza di mercato e lo scarto (non la commissione) sulle protezioni toccate entro 5 minuti da: 8:30, 10:00, 14:00 di New York; 7:00 (dal 2020) o 9:30 (prima) e 12:00 di Londra; 13:45 (fino a giugno 2022) o 14:15 di Francoforte; annunci delle banche centrali di una delle due valute. La differenza del giro diventa la più larga fra quella dell'entrata e quella per 3 del momento della protezione. Le entrate delle 16:00 non cadono in queste ore (gli annunci sono prima).
21. Allargamento fra le 16:55 e le 17:00: dentro `spese.differenza`, usata minuto per minuto per il prezzo d'acquisto.
22. Interessi della notte con margine (0,75% l'anno; 2% per il peso): `spese.notte`, una per ogni giorno di calendario la cui chiusura delle 17:00 passa a posizione aperta (mercoledì tre, giovedì per USDCAD), sul valore in dollari di quella sera. Niente Natale e Capodanno.
23. Lira turca e cambi legati: non ci sono nel gruppo. Notte tripla e valuta a un giorno: dentro `spese.notte`.

## Conti a parte
24. "Coppia da sola": la stessa regola di quantità della prova (0,75% a protezione, al massimo 1 volta il conto), perché le regole la dicono e vale sopra la scelta fissa della scheda. La probabilità conta le 29 coppie.
25. Valuta del guadagno: ogni operazione si attribuisce per intero a tutte e due le sue valute (lettura che fa scattare prima l'avviso del 60%).
26. "Spese doppie": versione A rifatta con la differenza raddoppiata; non è una versione in più.
27. Perdita peggiore dentro il giorno: sui prezzi di chiusura di ogni minuto, contro il conto della sera prima.

## Aggiunta delle 09:59 UTC (dopo il controllo a mano, prima del conto)
28. "Distanza mai sotto 0,25%": è il numero che serve alla quantità; la protezione resta sull'estremo del giorno come dice la sua sezione. Con il massimo di 1 volta il conto il limite dello 0,25% non cambia nessuna quantità. La lettura opposta (allargare la protezione) non è provata.
29. Se all'entrata il prezzo è già oltre la protezione, si entra e si esce subito all'apertura di quel minuto (si pagano le spese).
30. "Spese doppie": stesse uscite della versione A e una differenza in più sottratta a ogni operazione.
