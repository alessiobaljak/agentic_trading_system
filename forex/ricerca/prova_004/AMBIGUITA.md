# Prova 004: letture scelte prima di ogni rendimento

Chiuse il 2027-01-01 alle 10:50 UTC. Nessun rendimento era ancora stato calcolato.

## Controlli dei dati fatti prima
* 14 coppie, 2016-2024 presenti; salti oltre il 5% solo in giorni di fatti veri noti (24 giugno 2016, 9 novembre 2016, marzo 2020). Passa.
* Manca la settimana 20-24 febbraio 2017 per USDMXN, USDZAR, USDPLN, USDHUF, USDCZK (più 26 dicembre 2016 per MXN e ZAR, 7 aprile 2023 per PLN; 3 giorni di NOK). Non è fra i difetti noti del README: lo segnalo, non lo riempio.
* Buchi del 2023 noti: valgono le regole del prezzo mancante; i casi si contano nei risultati.
* Tassi: nessun buco; valori di sei date letti e coerenti con i tassi ufficiali. La tabella tiene le date di cambio, le altre si riportano in avanti.

## Letture
1. **Composizione**: comprate le prime 4 ordinando per (tasso decrescente, nome), vendute le prime 4 ordinando per (tasso crescente, nome). Il dollaro è in classifica; se scelto non si scambia e la sua quota non si ridistribuisce (lordo 2,625 invece di 3).
2. **Quote**: a ogni ordine (composizione o riapertura) ogni valuta scelta torna a 0,375 x conto di quel momento; si paga solo sulla quantità che cambia. Fra un ordine e l'altro quantità ferme. Nelle settimane di apertura senza composizione né cambio del freno nessun ordine.
3. **Freno**: variazione = |chiusura di oggi / chiusura del giorno di calendario prima - 1| del valore in dollari; una valuta senza una delle due chiusure non entra nella media di quel giorno. Media di 20 valori giornalieri; il lunedì si usa quella dell'ultimo giorno di calendario precedente; soglia = 75° percentile (lineare) dei massimo 250 valori precedenti, quello corrente escluso; serve «strettamente maggiore»; sotto 60 valori precedenti è spento. «Primo giorno della settimana» = primo giorno di calendario() della settimana.
4. **Versione B**: «stesso freno» = lo stesso segnale di A (14 valute), non ricalcolato sulle 9.
5. **Ora**: apertura del primo minuto fra le 10:00 e le 10:05 di New York comprese. Se manca: ciò che chiude o riduce si esegue al primo minuto disponibile dopo; ciò che apre o aumenta si riprova solo il giorno di calendario dopo, fra 10:00 e 10:05; se manca ancora, niente fino al prossimo ordine. Un cambio di lato è un'uscita più un'entrata. Un ordine nuovo cancella quelli in sospeso.
6. **Tariffa per 3**: differenza e scarto x3 per ogni ordine di un giorno di composizione (anche se è lunedì, anche se è una chiusura del freno, anche il suo tentativo del giorno dopo). Lunedì normali: semplice, come scritto nelle regole, anche quando cade un dato alle 10:00.
7. **Banche centrali entro 5 minuti delle 10:00**: l'unica è la Banca del Canada (10:00 fino al 2023), di mercoledì. Nessun ordine regolare cade di mercoledì se non di composizione (già x3); un tentativo del giorno dopo su USDCAD di mercoledì paga x3. Nessun calendario delle riunioni è stato usato.
8. **Fine**: il 31 dicembre 2024 si chiude tutto alla chiusura delle 17:00, con differenza e scarto delle 10:00, tariffa semplice.
9. **Interessi**: per ogni giorno lun-ven (anche 25 dicembre e 1° gennaio, sommati al giorno di calendario dopo) sulla quantità tenuta alle 17:00, sul valore in dollari a quella chiusura (se manca il prezzo, l'ultimo). Pagato/incassato = segno della notte di ogni posizione.
10. **Valuta del guadagno**: ogni posizione è una quantità della valuta non dollaro valutata in dollari (prezzo, oppure 1/prezzo per USDXXX): coincide con il guadagno della coppia riportato in dollari al cambio del momento.
11. **Senza decidere**: «differenza doppia» raddoppia la differenza (non lo scarto); «margini doppi» raddoppia MARGINE e MARGINE_BASE solo in memoria. Si registrano in varianti.csv come controlli, non contano come versioni.

## Dove sta ogni spesa del README (motore.py)
* Differenza per coppia, anno, giorno e ora: spese.differenza, metà per ordine sulla quantità che cambia.
* Ricarico 0,01% a giro: già dentro spese.differenza.
* Scarto 0,002% / 0,01%: spese.scarto per ogni ordine.
* Per 3 su notizie e composizione: letture 6 e 7.
* Interessi della notte, margine nei due versi, notte tripla (mercoledì; giovedì USDCAD): spese.notte.
* Prezzo di vendita di HistData: il costo dell'acquisto è nella mezza differenza per ordine.
* Interessi sui contanti: non contati. Lira turca e Singapore: non presenti.
* Ordini in attesa: non presenti.

## Aggiunta dopo il calcolo (10:55 UTC), senza cambiare nessuna lettura
Nessuna scelta modificata dopo aver visto i rendimenti. A motore.py sono state aggiunte solo colonne al registro interno degli ordini, per la seconda contabilità; le versioni rifatte coincidono giorno per giorno.
