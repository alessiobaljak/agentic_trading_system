# Il banco di prova: le regole comuni per provare in serie le idee della coda

Regole scritte il 7 dicembre 2026 **prima di qualsiasi calcolo**, dopo la decisione del proprietario dello stesso giorno: «i dati devono
dirci se una strategia è valida oppure no» (`METODO.md`, sezione 6). Servono a provare le 67 idee della coda (`REGISTRO.md`, «La coda
della prova sui dati») con lo stesso programma (`prove/banco.py`) e gli stessi conti. Ogni idea ha poi **una scheda** in
`prove/banco/SCHEDA_Ixxx.md`, scritta e committata prima del suo calcolo, con: il segnale esatto, la forma (A, B, C, D o E qui sotto), i
dati, il verso atteso (chi si compra), la previsione scritta prima (la stima dello scettico, dove c'è) e i punti che la forma lascia
aperti. **Una sola variante per idea**: niente parametri scelti sui dati. Ogni idea conta come **2 prove** (da sola e nella miscela),
come le prove dalla 54. Valgono le regole di `METODO.md`.

## Le quattro forme

**A. Un segnale per titolo, comprati e venduti (come la prova 70).**
* Titoli: l'S&P 500 del giorno della decisione (composizione storica, cambi di simbolo, come le prove 11, 31 e 70).
* Ogni mese, alla chiusura dell'ultimo giorno di borsa, il segnale della scheda per ogni titolo, con i soli dati pubblici a quell'ora.
* Comprato il 20% con il segnale migliore (il verso della scheda) e venduto allo scoperto il 20% peggiore, al massimo 50 per lato, a
  pari valore in ordine alfabetico; con meno di 100 titoli con il segnale il mese resta in contanti.
* 50% del conto nei comprati e 50% nei venduti, pesi uguali, ordini a mercato all'apertura del primo giorno di borsa del mese dopo, tenuti
  un mese; il limite di un conto con margine (2 volte), prima le vendite. Le schede con un segnale settimanale o giornaliero lo dicono
  e cambiano solo il passo (ogni venerdì alla chiusura, o ogni giorno), non il resto.
* I titoli che spariscono come la prova 70 (`liquida_dopo` 5).

**B. L'indice dentro o fuori secondo una variabile (come le prove 15, 16, 49, 50 e 69).**
* Quando il segnale della scheda è acceso, lo SPY per il 98% del conto; spento, contanti al tasso dei buoni del Tesoro.
* Il segnale si legge con i dati pubblici alla chiusura del giorno (o alla data di pubblicazione, per i dati mensili e trimestrali);
  l'ordine va all'apertura del giorno di borsa dopo.

**B, due allargamenti (7 dicembre 2026, prima di qualsiasi calcolo, per le schede del lotto 4).** (1) La scheda può nominare un
fondo diverso dallo SPY (per esempio IWM, SVXY, SHY) e una quota che cambia con il segnale (per esempio legata al VIX), sempre entro
il 98% del conto. (2) Il passo «notte»: si compra all'asta di chiusura e si vende all'asta di apertura del giorno dopo, con i costi
di due ordini a mercato. Dove lo studio usa una regressione per accendere il segnale, la scheda usa la regola della prova 69
(dentro o fuori secondo la mediana delle 60 fine mese prima), scritta nella scheda.

**C. Un evento, il titolo seguito per N giorni, coperto con lo SPY.**
* All'apertura del primo giorno di borsa dopo che l'evento è pubblico (data e ora della pubblicazione: se arriva prima delle 9:30, la
  stessa mattina) si compra il titolo (o si vende allo scoperto, se la scheda dice così) per il 2% del conto e si vende lo SPY allo
  scoperto per lo stesso valore; si chiude tutto all'apertura dopo N giorni di borsa (N nella scheda).
* La copertura con lo SPY di tutti gli eventi dello stesso giorno va in un solo ordine (come la prova 58), non uno per evento
  (precisazione del 7 dicembre 2026, prima di qualsiasi calcolo).
* Al massimo 40 eventi aperti insieme: oltre, gli eventi nuovi si saltano e si contano. Titoli: l'S&P 500 del giorno dell'evento, se la
  scheda non dice altro.

**D. Rotazione fra fondi.**
* Ogni mese, alla chiusura dell'ultimo giorno di borsa, fra i fondi dell'elenco della scheda (fissato prima, fondi esistenti nel
  2016) si comprano i k con il segnale migliore (k nella scheda), a pesi uguali, per il 98% del conto; si tiene un mese.

**E. Coppie (aggiunta il 7 dicembre 2026, prima di qualsiasi calcolo, per le idee I71 e I103).** Come la forma C, ma la copertura è
l'altra azione della coppia (o l'altra classe della stessa azienda) invece dello SPY: si compra quella scesa troppo rispetto all'altra e
si vende l'altra per lo stesso valore, con l'apertura, la chiusura, la taglia e il numero massimo di coppie aperte scritti nella
scheda. Costi, prestito, contanti ed esame come le altre forme.

## I costi (come la prova 70)

* `p011.costi_per` per ogni titolo e fondo: metà della mediana dello scarto misurato più 0,5 punti base dove c'è, altrimenti 5 punti base
  più 2 di slittamento; commissioni di Interactive Brokers «fisso».
* Prestito dei titoli venduti allo scoperto 0,5% l'anno, ogni notte; contanti al tasso dei buoni del Tesoro (DTB3 di FRED).
* Versione con tutti i costi raddoppiati (prestito all'1%).
* Le posizioni aperte il 31 dicembre 2024 si chiudono a quella chiusura pagando i costi d'uscita.

## Il periodo e i dati

* Dal 2016 al 31 dicembre 2024; i dati dal 2 gennaio 2025 si tolgono appena letti. Prezzi di Alpaca nel lavoro di GitHub (mai nel
  repository), dati gratuiti (SEC, FRED, CBOE, Yahoo, French) dove la scheda li chiede.
* Un segnale che chiede più storia di quella che c'è (per esempio 12 mesi di prezzi dal 2016) comincia quando la storia basta, come la
  prova 13; i mesi prima stanno in contanti.

## L'esame (uguale alla prova 70, oltre i contanti)

**Da sola**: Sharpe oltre i contanti con i costi più alto dello SPY sugli stessi giorni; Sharpe corretto almeno 0,80 con tutte le serie
del conto; Sharpe oltre i contanti con i costi doppi sopra zero; almeno il 60% dei trimestri in guadagno oltre i contanti.

**Per entrare nella miscela**: costi doppi sopra zero; correlazione con la miscela della prova 25 sotto 0,3; miscela nuova (tre quarti
la miscela, un quarto la parte) più alta della miscela e dello SPY; t della parte almeno 1,3, anche senza marzo 2020; 80% dei 2.000
campionamenti.

**Accanto, senza cambiare l'esito**: l'alfa contro lo SPY con il suo t e il beta; i due lati da soli; anno per anno; i costi pagati; lo
Sharpe corretto contato anche come le crypto dal 27 novembre 2026 (dispersione simmetrica: fuori dalla varianza anche i gruppi con il t
sopra +3; il t con l'errore di Newey e West), finché il proprietario non decide se quel conto diventa la regola anche qui.

**Se una idea passa uno dei due esami:** revisore separato sui conti, poi il periodo chiuso (2 gennaio 2025 - 30 settembre 2026), una
volta per famiglia; poi la proposta al proprietario per il demo.

## Le famiglie

L'asticella conta le famiglie di prove simili, non le prove una per una. Ogni scheda dice in quale famiglia sta (una di quelle già nel
registro, o una nuova).
