# Prova 319: vendere allo scoperto chi si accorge di un'indagine della SEC e lo dice

Regole scritte il 31 dicembre 2026 da strategy-scout-azioni, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
Quando una società scrive per la prima volta di avere ricevuto una richiesta formale di documenti (subpoena) dalla SEC, il calo del primo giorno è piccolo, ma il titolo continua a scendere per mesi, anche quando alla fine non arriva nessuna accusa. La notizia sta spesso dentro una nota di un documento lungo: pochi la leggono, chi la legge non ne sa la gravità.
Fonti: David Solomon e Eugene Soltes, studio sulle indagini della SEC per frode sui conti (scheda lawcat.berkeley.edu/record/1129102): chi rende nota l'indagine fa 12,7 punti peggio nell'anno di chi tace, anche senza accuse, di più se la nota è in vista. Blackburne, Kepler, Quinn e Taylor, «Undisclosed SEC Investigations» (Management Science, 2021): il calo è una deriva lenta, non un salto. Letti i riassunti, non i testi interi.
Chi perde: chi tiene o compra il titolo senza pesare l'indagine.

## Parenti nel registro (solo nomi)
azioni 27 (allarmi nei documenti), 300 (lettere di domande della SEC, pubblicate dopo), 309 (svalutazioni). Domanda diversa: la prima volta che la società stessa dice di avere una richiesta formale della divisione che punisce.

## Dati (controllati il 31 dicembre 2026, solo per contare)
* Ricerca nel testo della SEC (`efts.sec.gov/LATEST/search-index`, gratuita, dal 2001): «received a subpoena» con «Securities and Exchange Commission» nel 2016: 31 documenti 8-K e 381 relazioni 10-Q e 10-K (molte ripetizioni della stessa società, da togliere). Il servizio a volte risponde con un errore: si riprova dopo una pausa.
* Ora del deposito: `acceptanceDateTime` in `submissions`.
* Prezzi e società: `barre_tutte.parquet`, `legame_tutte.parquet`, `attacca_serie()`, `correggi()`; IWM da Alpaca con i dividendi.
Una richiesta ogni 2 secondi, nome generico.

## Segnale
Ricerche (moduli 8-K, 10-Q, 10-K con allegati), tutte con «Securities and Exchange Commission»: «received a subpoena», «issued a subpoena», «formal order of investigation».
Il documento si scarica e vale solo se la frase è in un paragrafo che nomina la SEC (o «Commission» o «Division of Enforcement») e la società stessa («the Company», «we») come destinataria; si scarta se il paragrafo dice che l'indagine è chiusa («no further action», «closed its investigation», «terminated»).
Evento = primo documento così di quella società: nessun documento precedente dal 2012 con una delle tre frasi.
Controllo a mano di 50 eventi a caso prima di ogni rendimento: almeno 40 veri, altrimenti ci si ferma.

## Universo
NYSE, Nasdaq, NYSE American; alla vigilia prezzo non corretto almeno 5 $ e scambi mediani di 20 sedute almeno 2 milioni di dollari al giorno; senza fondi e società veicolo.

## Entrata, uscita, quote, spese
* Entrata: asta di chiusura della prima seduta intera che comincia dopo il deposito; regola SEC 201 attiva: si rimanda, al massimo tre sedute, poi si salta.
* Uscita: dopo 126 sedute in asta di chiusura; uscita dal listino: ultima chiusura (se comprata, al prezzo pagato).
* Quote: 4% a titolo, al massimo 25; solo quote intere.
* Copertura: IWM comprato per il valore venduto, riportato a pari il venerdì; esposizione al massimo 200%.
* Spese di `stock/README.md` tutte: tasse sulle vendite, 0,05% per lato (0,02% IWM), 0,0043 $ per azione alle aste, prestito 3% l'anno (accanto: zero, 15%, senza i titoli oggi non facili), dividendi, margine dei corti, interessi sui contanti, debito 6,75%.
Conto 10.000 $: si dice quante posizioni non si aprono.

## Versioni (tre, fissata la V1)
* **V1 (fissata)**: come sopra.
* V2: tenuta 252 sedute.
* V3: solo eventi trovati in relazioni 10-Q e 10-K (la nota poco in vista).

## Conto a mente
Se le società nuove sono 100-200 l'anno: 25 posti × 2 giri = 50 operazioni × 4% × circa 7 punti di calo relativo in sei mesi = circa 14 punti, meno circa 3 di costi, più gli interessi. È al limite della borsa media: passa solo se l'effetto è pieno. Sta dopo la 318 nella fila.
Anno di borsa in forte calo: coperta, il guadagno viene dalla differenza con IWM.

## Lettura scritta prima
1. Criterio del proprietario: la V1 rende più dello SPY degli stessi giorni (2016-2024) con discesa peggiore non superiore.
2. Due probabilità di battere lo SPY almeno 0,80 (Sharpe sopra lo SPY; serie differenza con lo sconto): `stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. Esame intero con `stock/ricerca/giudizio.py`: nessun anno del 2016-2024 in perdita oltre gli interessi, t robusto almeno 3, probabilità almeno 0,80.
4. Segnale rimescolato: 200 giri, stesse date e titoli a caso della stessa fascia di scambi; il criterio 1 passa al massimo in 5 giri su 100.

## Secondo periodo
Solo dopo tutto passato e il PASS del revisore: stesso codice dal 1° gennaio 2025; passa se rende più dello SPY con discesa peggiore non superiore.

## Cosa la fa fallire
Frasi generiche scambiate per indagini vere; effetto già nel prezzo al deposito; società piccole non prestabili; un anno in perdita.
