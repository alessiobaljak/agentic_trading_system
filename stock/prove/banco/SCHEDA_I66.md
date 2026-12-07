# Scheda I66 — le tre parti deboli sui conti delle aziende insieme

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I66 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Tre segnali sui conti delle aziende, ognuno debole da solo e poco legati fra loro, possono sommarsi: la redditività lorda (prova 31),
l'emissione netta di azioni (prova 39) e il cambio del testo dei bilanci (prova 41). Unire i segnali in un punteggio solo riduce anche il
giro e quindi i costi.

* Le regole delle tre parti: `prove/P031_redditivita_lorda.md`, `prove/P039_emissione_netta.md`, `prove/P041_lazy_prices.md`.
* DeMiguel, Martín-Utrera, Nogales e Uppal, «A Transaction-Cost Perspective on the Multitude of Firm Characteristics», *Review of
  Financial Studies* 33 (2020) (copia libera non controllata in questo giro).

## 2. La forma

**A**, passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Le tre parti**, calcolate come nelle loro prove: (1) redditività lorda dell'esercizio chiuso almeno 120 giorni prima di D (prova 31);
  (2) emissione netta di un anno, dall'ultimo deposito prima di D (prova 39); (3) somiglianza dell'ultimo bilancio depositato prima di D e
  non più di 4 mesi prima, classificata dentro il tipo di bilancio (prova 41).
* **Chi:** i membri con **tutte e tre** le parti; escluse le finanziarie (non hanno la redditività lorda, prova 31).
* **Il punteggio:** per ogni parte, il rango percentuale fra questi membri (da 0 a 1), messo nel verso della sua prova: redditività alta
  = 1, emissione bassa = 1, somiglianza alta = 1. **Punteggio = media dei tre ranghi.**
* **Il verso:** si compra il 20% con il punteggio **più alto**, si vende allo scoperto il 20% **più basso**; al massimo 50 per lato.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo** (due revisori separati sul lotto 2): la redditività
  lorda **non viene più** dal file della prova 31, ma dai fatti della SEC con la data di deposito (`stock/dati/fatti_sec.py`): il **primo
  valore depositato** di ogni esercizio, con il **codice SEC di allora** del simbolo (come l'emissione e la somiglianza). Utile lordo =
  `GrossProfit`; senza, ricavi meno costo del venduto (le voci e l'ordine della prova 31; con tutti e due, il primo depositato); diviso il
  totale dei beni (`Assets`) alla fine dell'esercizio. Un esercizio entra solo se il suo 10-K è **depositato prima di D**, se è chiuso
  almeno 120 giorni prima e **non più di 495 giorni prima** di D; altrimenti il titolo resta fuori. Finanziarie dal SIC di oggi della SEC
  (un SIC mancante non esclude).

## 4. I dati

* `prove/dati/P031_redditivita.csv.gz`, `P039_azioni.csv.gz`, `P039_codici.csv.gz`, `P041_somiglianze.csv.gz`: già nel repository.
  Nessun caricatore nuovo per il 2016-2024.
* Le prove 39 e 41 partono a gennaio 2017: decisioni da fine **gennaio 2017** a fine novembre 2024.
* **Per il periodo chiuso** servono i conti 2025-2026 dalla SEC, che chiede l'indirizzo di contatto (`SEC_CONTATTO`): è il motivo per cui
  l'idea era ferma.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: per la redditività serve il caricatore dei fatti
  della SEC del lotto 2 (`stock/dati/fatti_sec.py`, voci utile lordo, ricavi, costo del venduto e beni) e quindi `SEC_CONTATTO` anche per
  il 2016-2024; il file `P031_redditivita.csv.gz` non si usa più.

## 5. La famiglia

**«conti delle aziende»** (prove 31, 39 e 41).

## 6. La previsione scritta prima (non decide)

Nessuna stima numerica nella riga. Le tre parti, prima dei costi: +2,9% l'anno (t 1,06), +0,14% al mese (t 0,53), +0,17% al mese
(t 0,79); la terza dal 2020 +0,02% (t 0,06).

## 7. I punti che la forma lascia aperti, chiusi prima

* **Nata dopo aver visto le tre parti** (riga del registro): sul 2016-2024 il risultato dice poco, perché le parti erano già note; la
  decisione vera è il periodo chiuso della famiglia, una volta sola (la I66 l'ha prenotato).
* **Media dei ranghi a pesi uguali:** nessun peso scelto sui risultati delle tre prove.
* **Tutte e tre le parti richieste:** senza una parte il titolo resta fuori (lettura prudente: nessun punteggio fatto con due).
* **I dati della prova 31** sono le «cornici» della SEC (ultimo valore depositato): si tengono come nella prova 31, il limite resta scritto.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: i dati della prova 31 avevano tre difetti, trovati
  dai revisori: un solo codice SEC per simbolo (FTI nel 2016 usava i conti di TechnipFMC, depositati nel 2017-2018), nessun limite d'età
  (AT&T a fine 2024 con l'esercizio 2014) e gli ultimi valori depositati (bilanci rifatti, anche nel 2025-2026). Si passa ai fatti della
  SEC con la data di deposito (sezione 3). La prima parte non è più la prova 31 tale e quale.
