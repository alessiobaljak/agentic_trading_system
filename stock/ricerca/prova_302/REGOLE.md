# Prova 302: la finestra in cui le società possono ricomprare le proprie azioni

Scritta il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare, e la fonte
Idea nostra. Le società che ricomprano azioni proprie si fermano per abitudine nelle settimane prima dei conti e ripartono pochi giorni dopo il comunicato. Quando la finestra è aperta c'è un compratore grosso che compra qualunque sia la notizia e
non guarda il prezzo: chi gli vende incassa un prezzo un po' più alto del giusto. Comprando appena la finestra si apre, e uscendo prima che si chiuda, si sta davanti a quel compratore.
Contro, detto prima: Bartolini e Kaplanian (State Street Global Advisors, «Buyback Blackout Periods Do Not Negatively Impact Performance», https://www.ssga.com/library-content/pdfs/etf/us/b27-buyback-blackout-periods-do-not-negatively-impact-performance.pdf)
non trovano differenze per l'indice delle società che ricomprano preso tutto insieme. Qui la domanda è titolo per titolo, al calendario di ciascuno.

Parenti (solo nomi): 22, 23, 261. Domanda diversa: non chi ricompra in generale, ma quando può comprare.

## Dati e disponibilità (gratuiti)
* Soldi spesi in riacquisti: voce `PaymentsForRepurchaseOfCommonStock` in `stock/ricerca/dati/conti_voci/` (dal 2012). È dall'inizio dell'anno: il trimestre è la differenza col deposito prima. Si usa solo dopo `accettato`.
* Valore di borsa: `stock/ricerca/dati/azioni_frontespizio.parquet` (dopo `depositato`), dove manca le voci di `dati/conti/`; valgono le avvertenze di `stock/README.md`.
* Comunicati dei conti: 8-K voce 2.02 da `https://data.sec.gov/submissions/` con l'ora (controllato il 31 dicembre 2026: risponde).
* Prezzi e società: `stock/ricerca/serie_complete.py`, `rettifiche.py`; barre a volume zero buttate. Periodo: 2016-2024.

## Universo e segnale
Le 1.000 azioni più scambiate (mediana del valore scambiato, 63 sedute), prezzo almeno 5 $, niente fondi.
**Intensità** = riacquisti dell'ultimo trimestre depositato diviso il valore di borsa; la società è «ricompratrice» se l'intensità è almeno 1%. È nota alla chiusura del giorno di entrata.

## Entrata, uscita, quote
* Entrata: asta di chiusura della **seconda seduta intera dopo** il comunicato dei conti (se il comunicato esce dopo le 16:00 il conto parte dalla seduta dopo).
* Uscita: asta di chiusura dell'ultima seduta prima del giorno 15 del terzo mese del trimestre fiscale in corso (la chiusura tipica della finestra). Se l'entrata cade dopo quella data, l'evento si salta.
* Al massimo 40 posizioni insieme, ognuna 2,5% del conto per lato pieno; se ci sono più candidati entrano quelli con l'intensità più alta; nessuna sostituzione prima dell'uscita.

## Versioni (tre; **fissata la V1**)
* **V1 (fissata)**: lunghe le ricompratrici (fino a 100%), venduto allo scoperto IWM per lo stesso valore delle posizioni aperte.
* V2: come V1 con 5% per posizione (fino a 200% per lato; il margine di Alpaca si controlla ogni giorno).
* V3: lunghe le ricompratrici, corte (stesso numero, stesse date di entrata e uscita) le società con riacquisti zero nell'ultimo trimestre, scelte fra le più scambiate con comunicato negli stessi giorni.

Con 10.000 $ una posizione corta di V3 è di 250 $: si contano quelle non apribili a quote intere.

Misura di controllo, fuori dall'esame: le stesse società comprate dal giorno di uscita al giorno di entrata successivo (finestra chiusa), coperte allo stesso modo.

## Spese (`stock/README.md`)
Commissione 0; tassa SEC 20,60 $ per milione venduto e tassa FINRA; 0,0043 $ per azione per lato alle aste; prestito dei corti 3% l'anno (accanto, informazione, prestito zero); dividendi; interesse 6,75% l'anno su 360 giorni sui lunghi oltre il 100%;
margine con chiusura forzata; contanti secondo `stock/ricerca/contanti.py`.

## La lettura, scritta prima
Sulla V1, sul 2016-2024, tutte insieme:
1. Criterio del proprietario: rende più dello SPY degli stessi giorni con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: l'etichetta «ricompratrice» assegnata a caso fra le società con comunicato nello stesso mese, stesso numero (100 giri, seme 302): il criterio 1 passa al massimo 5 volte.
4. Esame intero (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti; t robusto almeno 3; probabilità almeno 0,80. Accanto, gli anni col guadagno composto e i giorni efficaci mai sopra i veri.

Nessun modello stimato.

## Secondo periodo, solo se passa tutto e c'è il PASS del revisore
Dal 1° gennaio 2025, stesso codice, V1: rende più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la farebbe fallire
Il flusso è già nel prezzo perché il calendario è noto a tutti; guadagno troppo piccolo per battere lo SPY; la copertura con le piccole società che da sola fa il risultato (lo dice il controllo a finestra chiusa); un anno in perdita.

## Nota della sessione (31 dicembre 2026, prima di ogni calcolo)
* **Quote**: il numero che conta è il conto da 10.000 $, comprati con le frazioni, venduti allo scoperto a quote intere (arrotondate per difetto); la copertura si calcola sulle posizioni che si aprono davvero. Accanto, come informazione, le frazioni anche per i corti.
* **Inizio**: conto e SPY partono dalla stessa seduta, la prima in cui un segnale è possibile; il 2016 si giudica su quei mesi.
* **Fine trimestre fiscale**: dalla data di fine dell'ultimo bilancio depositato più tre mesi; il «giorno 15 del terzo mese» è quello del trimestre che contiene l'entrata.
* **Controllo a finestra chiusa**: si riporta accanto al risultato, con gli stessi titoli e la stessa copertura; se rende uguale o più della finestra aperta, si scrive in cima al rapporto.
