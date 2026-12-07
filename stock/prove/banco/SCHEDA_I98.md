# Scheda I98 — chi si copre nei future delle materie prime

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I98 di
`REGISTRO.md`, lotto 5 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Chi si copre («commercial») compra e vende per bisogno, non per informazione; gli speculatori gli danno liquidità e chiedono un prezzo.
Le materie prime comprate di più da chi si copre nell'ultima settimana salgono nelle settimane dopo.

* Kang, Rouwenhorst e Tang, «A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets», *Journal of Finance*
  75 (2020); versione di lavoro del 4 dicembre 2016 (copia libera, non SSRN), letta: equazione 2 (Q = variazione della posizione netta
  lunga in una settimana / contratti aperti all'inizio della settimana) e tabella 4: ogni martedì 26 materie prime in quinti per la Q di chi
  si copre; il quinto con la Q più alta batte il più basso di 0,30% nei giorni 5-10 (t 3,62) e di 0,15% nei giorni 11-20 (t 1,23).

## 2. La forma

**D** (rotazione fra fondi), **k = 2** (il quinto più alto di 12 fondi, arrotondato in giù come i quinti di 5 dello studio), con il passo
**settimanale** (come la forma A permette alle schede con un segnale settimanale): la Q cambia ogni settimana.

## 3. Il segnale esatto

* **I fondi e i mercati della CFTC** (rapporto «Legacy, futures only»; codici da controllare sul nome del mercato nel file prima del
  calcolo): GLD 088691 oro, SLV 084691 argento, PPLT 076651 platino, PALL 075651 palladio, USO 067651 petrolio WTI, UNG 023651 gas, UGA
  111659 benzina, CPER 085692 rame, CORN 002602 mais, WEAT 001602 grano, SOYB 005602 soia, CANE 080732 zucchero.
* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni settimana, se il rapporto di quella settimana è uscito (di norma il venerdì
  alle 15:30 di New York). Una settimana senza rapporto nuovo (feste, chiusura del governo): nessun cambio.
* **Il segnale:** Q = (posizione netta lunga dei «commercial» dell'ultimo rapporto − quella del rapporto prima) / contratti aperti del
  rapporto prima.
* Si comprano i **2 con la Q più alta**, pesi uguali, 98% del conto, ordini all'apertura del primo giorno di borsa della settimana dopo;
  si tiene una settimana (circa i giorni 4-9 dopo il martedì del rapporto).

## 4. I dati

* **Caricatore nuovo:** i file annuali della CFTC «Legacy, futures only» (`deacotAAAA.zip`), gratis, lo stesso della I93.
* Chiusure rettificate di Alpaca dei 12 fondi; DTB3 di FRED. Decisioni dalla prima settimana del 2016 all'ultima del 2024.

## 5. La famiglia

**Nuova: «posizioni nei future (CFTC)»**, con la I93.

## 6. La previsione scritta prima (non decide)

Nessun t stimato. Il revisore del 5 dicembre l'aveva scartata così: la parte usabile (giorni 5-20) vale 0,45% ogni 4 settimane fra i quinti
estremi di 26 future; con 6 fondi scende a circa 0,21% ogni 2 settimane, mangiato dai costi.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il passo settimanale** invece del mese della forma D: la tabella dello studio mette quasi tutto nelle prime due settimane dopo il
  rapporto; un mese ne perderebbe la parte grande.
* **12 fondi e non 26 future**: tutti i fondi su una sola materia prima esistenti nel 2016 con un mercato della CFTC; le note quotate (ETN)
  e i fondi a paniere restano fuori.
* **Solo il quinto più alto comprato**, contro il lungo-corto dello studio.
* **I fondi e non i future:** i rinnovi dei fondi non sono quelli dello studio.
