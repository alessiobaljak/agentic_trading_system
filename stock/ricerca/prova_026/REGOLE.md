# Prova 26: il momento del comunicato degli utili (ritardo, venerdì, dopo la chiusura) (regole scritte prima del calcolo, 12 dicembre 2026)

## Idea e fonte
Le imprese con brutte notizie le annunciano più tardi, in giorni e ore in cui si guarda meno. Studi: Johnson e So 2018, «Time will tell: information in the timing of scheduled earnings news»,
*JFQA* (un comunicato più tardi del solito dice notizie peggiori e il prezzo lo recepisce piano); DellaVigna e Pollet 2009, «Investor inattention and Friday earnings announcements», *JF* (il venerdì la risposta
è più lenta e la deriva più lunga); Michaely, Rubin e Vedrashko 2016 *JFE* (giorni e ore dei comunicati); Bagnoli, Kross e Watts 2002 *JAR* («a day late, a penny short»); Kothari, Shu e Wysocki 2009 *JAR* (le brutte notizie
si ritardano). Chi perde: chi non nota che il comunicato è arrivato a un orario o in un giorno strano. **Diverso dalle prove già fatte**: la prova 5 e il «premio» della 22 usavano la data attesa per comprare **prima** degli utili;
la 22 (EAR) usava il rendimento attorno al comunicato; nessuna ha usato il **ritardo** né l'**ora** né il giorno della settimana (cercato nel registro: «ritardo», «venerdì», «Johnson», «DellaVigna»: nessuno).
Stima nostra, non misura: 5-8% l'anno se regge, probabilità 0,10 (gli studi sono sul 1990-2012; il lato corto di titoli grandi costa poco). Guadagna anche nei ribassi (lato corto).

## Dati e peso: già in casa, niente da scaricare
`stock/ricerca/dati/p22_sec/sub_*.json.gz` (1.292 società): per ogni 8-K i campi voci (`items`), data di deposito (`filingDate`) e **ora di accettazione** (`acceptanceDateTime`, UTC, con millesimi). Comunicato degli utili = 8-K con voce **2.02**.
Il giorno di reazione r è come nella prova 22: accettato prima delle 9:30 o durante la seduta (9:30-16:00, ora di New York, con il passaggio all'ora legale), r = quel giorno; dopo le 16:00 o in giorno non di borsa, r = il primo giorno di borsa dopo.
Se due 8-K 2.02 cadono a meno di 20 giorni uno dall'altro si tiene il primo. Prezzi e universo: come la 18. Le società uscite dalla borsa senza CIK (6,9% delle righe) restano fuori (limite; la copertura migliora se la prova 23(a) è già fatta, non è condizione).
**Regola d'oro**: il segnale entra alla chiusura di r (per il comunicato dopo le 16:00 è la chiusura del giorno dopo, perché la reazione è lì); mai prima.

## Segnali (definiti ora)
* **Ritardo sull'anno**: giorni di calendario fra r e r dello stesso trimestre dell'anno prima (comunicato più vicino a r − 364 giorni, entro ±30 giorni); positivo = in ritardo.
* **Ritardo sulla media**: giorni di calendario di r meno la media dei giorni degli stessi 3 trimestri precedenti (stessa distanza dal giorno 1 del trimestre fiscale, cioè stesso numero d'ordine del comunicato nell'anno solare); servono i 3 anni.
* Eventi: **IN_RITARDO** (ritardo sull'anno ≥ 7 giorni), **IN_ANTICIPO** (≤ −7), **VENERDI** (comunicato accettato di venerdì, a qualunque ora, nell'ora di New York; r come sopra), **VENERDI_SERA** (accettato di venerdì dopo le 16:00 di New York, quindi r = lunedì: entrata alla chiusura del lunedì).

## Come si opera
Classifiche (ritardo sull'anno e sulla media): fra i titoli con segnale valido (63 giorni dalla chiusura di r), il 10% o 20% con più ritardo venduto, il 10% o 20% con meno ritardo comprato (in pari) o SPY; tenuta 21 o 63 giorni; minimo 50 titoli.
Eventi: i titoli con evento attivo (da r per H giorni di borsa, H = 5, 21 o 63): lato indicato (corto o lungo) a pesi uguali contro SPY per lo stesso valore; la variante «due lati» ha lunghi gli IN_ANTICIPO e corti gli IN_RITARDO (a pesi uguali, valori uguali sui due lati). Meno di 10 titoli attivi in un giorno: posizione ferma a zero, si contano i giorni.
Entrata e uscita all'asta di chiusura; costi: 0,02% sulle 100 più scambiate, 0,05% sulle altre, 0,01% su SPY, tassa SEC 0,00206% sulle vendite, prestito 3%.

## Varianti (contate da `griglia.py`, `python3 -I stock/ricerca/prova_026/griglia.py`)
**31 varianti in 3 famiglie**: ritardo in classifica 16 (2 segnali × tenuta 21/63 × quota 10/20% × in pari/SPY), ritardo a eventi 9 (IN_RITARDO, IN_ANTICIPO e «due lati» × tenuta 5/21/63), venerdì e sera 6 (VENERDI e VENERDI_SERA × tenuta 5/21/63). Tutte in `varianti.csv`.

## L'esame (come la prova 18)
`prova_001/esame.py` e `prova_018/conto.py`: **N = 31**, famiglie con `gruppi` (taglio 0,5), V simmetrica e settimane efficaci; candidata solo se probabilità con sconto almeno 0,80, ogni anno 2016-2024 positivo, t robusto almeno 3, beta fra −0,3 e +0,3, batte lo SPY con
probabilità 0,80. Variante di eventi con meno di 100 eventi in tutto: «pochi eventi», non candidata. Accanto, non ufficiale: Sharpe senza costi, costo al giorno, correlazione con la prova 22 (EAR) e con le candidate delle altre. Le candidate a backtest-auditor, poi il periodo chiuso.

## Periodo chiuso
Calcolo al 31 dicembre 2024; i `sub` oltre il 31 dicembre 2024 non si scaricano. Dal 2025: `scarica_sec.py` senza il taglio per i 8-K 2.02 del 2025-oggi, prezzi Alpaca 2025-oggi e SPY, stesso codice. Condizioni scritte ora: rendimento netto positivo, Sharpe almeno metà dello sviluppo, discesa più grande non oltre 1,5 volte, batte lo SPY.

## Limiti dichiarati prima
Il trimestre fiscale non è noto dalle voci 8-K: si usa il numero d'ordine del comunicato nell'anno; l'ora di accettazione non è l'ora di diffusione al pubblico (di solito la precede di poco); società con più comunicati 2.02 nello stesso trimestre (rettifiche) conservano il primo; il quarto trimestre si annuncia più tardi per natura: si confronta sempre con lo stesso trimestre dell'anno prima.
