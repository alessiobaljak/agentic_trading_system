# Prova 339: comprare chi ha ricevuto una proposta di acquisto non ancora vincolante

Scritta il 1° gennaio 2027 dallo scout delle azioni, prima di ogni calcolo. Nessun rendimento guardato: solo contati i depositi.

## Perché dovrebbe funzionare
Quando il socio di controllo o un compratore esterno mette un prezzo per azione «non vincolante» (o non richiesto), molti azionisti vendono subito per
non rischiare che salti, e i fondi che fanno arbitraggio sulle fusioni entrano poco finché non c'è un contratto firmato. Chi compra si prende quel
rischio. Il primo prezzo è spesso un punto di partenza: il consiglio tratta, o arriva un secondo compratore.

Fonti (lette solo nei riassunti della ricerca web, salvo dove detto):
* Bates, Lemmon, Linck, «Shareholder wealth effects and bid negotiation in freeze-out deals», Journal of Financial Economics 81, 2006
  (papers.ssrn.com/sol3/papers.cfm?abstract_id=660422): i soci di minoranza hanno un forte potere di trattativa dopo la proposta.
* Lauterbach e Mugerman, ECGI, documento 576/2018: anche le proposte respinte, in media, battono il mercato da annuncio a sei mesi dopo il rifiuto.
* Woeber (Barclays), «Unsolicited M&A: Not as hostile as it sounds», 2026, letta: dal 2010, su quasi 500 offerte non richieste in USA, fra quelle con
  esito noto il 58% finisce in acquisto (42% al primo offerente, 16% a un altro).
* Contro: Harford, Stanfield, Zhang (JFE 2019), i soci di controllo scelgono momenti di prezzi bassi; e nessuno studio letto dice quanto guadagna chi
  compra DOPO il salto dell'annuncio. Quel numero è la scommessa della prova.

## Doppioni
Parenti per nome: 66, 70, 77, 144 (comprano dopo un accordo firmato per contanti); 318 (la società dice che cerca un compratore: vende); 27 (attivisti).
Domanda diversa: esiste un compratore e un prezzo, ma non ancora un contratto.

## Dati
* Eventi: ricerca a testo intero della SEC (efts.sec.gov/LATEST/search-index), gratuita. Provata il 1/1/2027: risponde per il 2016-2024; il suo
  robots.txt non è leggibile (errore 403), www.sec.gov non vieta quelle pagine. Massimo 1 richiesta ogni 2 secondi; a volte errore 500, si ritenta.
* Frasi, fissate: «non-binding proposal», «unsolicited proposal», «non-binding offer», ciascuna con «per share» e «acquire»; moduli 8-K, SC 13D, SC 13D/A
  (allegati compresi).
* Conteggio di prova (dati/p339/tmp/conta.py): 1.611 righe; società con simbolo, al primo deposito in 365 giorni: 2016 25, 2017 32, 2018 30, 2019 35,
  2020 37, 2021 55, 2022 62, 2023 65, 2024 88. Sono righe grezze: dentro ci sono falsi positivi; la regola sotto ne toglierà una parte.
* Prezzi: `dati/barre_tutte.parquet` e `legame_tutte.parquet` (`serie_complete.py`, `correggi()`, via le barre a volume zero); SPY totale da `dati/SPY.csv`.

## Regola del caso (tutta meccanica, nessuna scelta a mano)
1. Il bersaglio è la società «oggetto» del deposito (nei 13D non chi deposita).
2. Nello stesso paragrafo della frase, o in quello prima o dopo, c'è un prezzo per azione in dollari. Si scarta se il paragrafo parla di proposte dei
   soci per l'assemblea (14a-8) o dell'acquisto di una divisione o di beni.
3. Prezzo proposto diviso chiusura di 6 sedute prima del deposito fra 1,00 e 2,50.
4. Nessun contratto di fusione già firmato dal bersaglio (8-K voce 1.01 con «Agreement and Plan of Merger») nei 12 mesi prima.
5. Universo: azioni ordinarie di NYSE, Nasdaq, NYSE American; prezzo almeno 5 $; mediana degli scambi delle 20 sedute prima di d-5 almeno 1 milione di $.
6. La notizia si è vista: rendimento da chiusura di d-6 a chiusura di d, meno IWM, almeno +5%. d è la prima seduta in cui il deposito è noto (ora di
   accettazione prima delle 15:30 = quel giorno, altrimenti la seduta dopo).
7. Una società conta una volta ogni 365 giorni (primo deposito valido).

Prima dei rendimenti il ricercatore estrae a caso 40 casi e controlla sul testo che siano proposte di acquisto dell'intera società: se meno di 32 lo
sono, la prova si ferma (controllo dei dati fallito). Se restano meno di 150 casi in tutto, la prova è «non misurabile».

## Entrata, uscita, quote
* Segnale noto alla chiusura di d. Entrata alla chiusura di d+1.
* Uscita alla chiusura, la prima di: seduta dopo la firma del contratto (8-K 1.01 del bersaglio); 126 sedute; ultimo prezzo se il titolo sparisce.
* Nessuno stop. Il ritiro della proposta non fa uscire (non si legge in modo meccanico).
* Spese (`stock/README.md`): 0,02% per lato su IWM e le 100 azioni più scambiate, 0,05% sulle altre; tasse SEC e FINRA; dividendi; prestito IWM 3%
  l'anno; debito 6,75% sopra il 100% di comprato; margine del 30% sui fondi; comprato più venduto mai oltre il 200%; tutte e due le gambe riportate al
  peso ogni fine mese; contanti che rendono gli interessi come in `prova_001/esame.py`.
* Conto da 10.000 $: la gamba venduta è solo IWM; si riporta quanto è venduta davvero a quote intere. Nessuna posizione dovrebbe restare non apribile.

## Versioni (3, contate tutte)
* **V1 (fissata)**: 8% del conto per caso, al massimo 15 insieme (120% comprato); IWM venduto per il 50% del comprato. A pieno carico 180%. Se i posti
  sono pieni il caso si salta.
* V2: 10% per caso, al massimo 10, senza copertura.
* V3: come V1 con uscita a 63 sedute invece di 126.

## Come può guadagnare in un anno di borsa che scende
Metà del comprato è coperta con IWM e i titoli con un prezzo proposto si muovono meno del mercato; il resto lo devono fare i rialzi del prezzo offerto.

## Il conto a mente
Circa 40 casi l'anno x 8% del conto x 5% di guadagno medio oltre la borsa = circa 16%; spese circa 0,3%, prestito di IWM circa 2%: circa 14% più la
parte di borsa non coperta. Con circa 13 posizioni aperte insieme il conto è investito quasi tutto. Il 5% per caso NON viene da uno studio: se è il 2%,
non batte lo SPY. Probabilità stimata di passare tutto: bassa, circa 10-15%.

## Lettura, scritta prima (2016-2024, versione fissata)
1. Rende più dello SPY degli stessi giorni con una discesa peggiore non superiore (criterio del proprietario).
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: stesse date, stesse durate, stessa copertura, società prese a caso dallo stesso universo con scambi simili; 100 giri: il criterio
   1 passa al massimo in 5.

**Esame intero, obbligatorio** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita (oltre gli interessi sui contanti), t robusto almeno 3,
probabilità almeno 0,80. Si riporta anche l'esito senza i 5 casi migliori (solo informazione).

## 2025-2026
Solo se passa lettura, esame e revisione: stesso codice, una volta. Passa se rende più dello SPY degli stessi giorni con discesa peggiore non superiore.

## Cosa la fa fallire
Il salto dell'annuncio prende già tutto; le proposte ritirate costano più di quanto rendono quelle alzate; troppi falsi positivi nel testo; il prezzo
dell'offerta si conosce solo nel 13D arrivato giorni dopo la notizia.
