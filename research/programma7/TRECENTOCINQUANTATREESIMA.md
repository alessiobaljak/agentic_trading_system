# Prova 353 — il tasso dei prestiti in dollari digitali come misura della leva (idea 401)

Scritta da strategy-scout il 1° gennaio 2027, giro delle 20:20, prima di ogni calcolo di rendimento. Dove tace vale `METODO_PROVE.md`.

## Fonte e perché
Chi prende in prestito dollari digitali su Compound o Aave lo fa soprattutto per comprare crypto a debito: quando il tasso è alto rispetto al suo solito la domanda di leva è tanta, e un calo costringe a vendere. Paga chi viene chiuso per forza. Dato mai usato (tasso letto sulla catena). Il meccanismo della leva cara prima dei crolli è quello di Schmeling, Schrimpf e Todorov, «Crypto carry», BIS Working Paper 1087, 2023, che però lo misura sui contratti a scadenza: l'estensione ai prestiti sulla catena è nostra.

## Parenti (solo nomi) e domanda diversa
Prova 180 (tasso di prestito delle monete su OKX), prova 236 (prestito in dollari di Bitfinex), prova 351 (stessa domanda con il contratto a tre mesi: dato diverso). Qui il tasso è quello dei mercati di prestito di Ethereum.

## Dati e disponibilità
`lettori.tassi_ethereum()`: colonne che finiscono in `USDC` e `USDT` (Compound e Aave), lette alle 00:00 UTC di d: **si usano dalle 01:00 di d**. `lettori.ore` e `lettori.funding` di `BTCUSDT` ed `ETHUSDT`. Niente da scaricare.

## Universo
BTCUSDT ed ETHUSDT.

## Segnale
T(d) = mediana dei tassi presenti quel giorno; M(d) = media di T dei 7 giorni fino a d. Il lunedì d: **alto** se M(d) sta sopra il suo 80° percentile degli ultimi 90 giorni (d compreso, almeno 60 validi); **basso** se sta sotto il 20°.

## Ordini: entrata, uscita, tipo di ordine, spese
Lunedì all'apertura delle 01:00, a mercato; resta fino al lunedì in cui il segnale cambia. Spese del metodo, funding vero.

## Quote, posti, copertura
50% del conto per moneta, stesso segnale, pesi rifatti ogni lunedì. Senza segnale in contanti.

## Versioni
* **A (principale)**: venduto quando alto, altrimenti contanti.
* **B**: venduto quando alto, comprato quando basso, altrimenti contanti.
* **C**: comprato quando non è alto, contanti quando alto (freno).

## Casi contati (solo conteggi, 2021-2024)
Settimane con tasso alto: 18, 9, 29, 14; basso: 14, 21, 1, 14. Entrate nello stato «alto» (operazioni di A, per moneta): 4, 2, 6, 6. **Pochi casi in tutti gli anni.**

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
200 estrazioni spostando il segnale nel tempo (seme 353); C contro il comprato sempre (metodo, punto 58); netto senza i cinque giorni migliori; solo USDC.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, parte 1, punto 12.

## Che cosa la farebbe fallire
Il tasso si muove per i premi in gettoni dei protocolli e non per la leva; è alto proprio quando il mercato sale forte; pochissimi episodi.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio. 
## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Colonne**: le sei che finiscono in USDC o USDT, Aave versione 3 compresa (dal 2023), senza DAI; mediana di quelle presenti quel giorno.
2. **Media e percentili**: media solo con tutti e 7 i giorni (d−6…d); percentili sui valori della media da d−89 a d, almeno 60, interpolazione lineare; «sopra» e «sotto» in senso stretto.
3. **Ogni lunedì** vale lo stato di quel giorno (alto, basso, nessuno dei due) e decide la posizione; se esce da «alto», A va in contanti. A parità di stato si riporta il peso al 50% per moneta.
4. **Segnale non calcolabile**: in contanti anche in C (nel 2021-2024 non dovrebbe succedere).
5. **Primo e ultimo lunedì**: prima decisione il 4 gennaio 2021 alle 01:00, prima in contanti; tutto chiuso il 30 dicembre 2024 alle 01:00, senza nuove aperture.
6. 2018-2020: non si fa (entrata alle 01:00, tassi da luglio 2019).
7. **Comprato sempre** (confronto con C): 50% e 50%, pesi rifatti ogni lunedì alle 01:00, stesse spese, funding e date.
8. **200 estrazioni**: per ogni versione gli stati dei lunedì ruotati di un numero di settimane a caso diverso da zero, uguale per le due monete, seme 353; si confrontano netto composto e t.
9. **Solo USDC**: stesso calcolo con le tre colonne USDC, per le tre versioni; è un controllo, non una versione del registro.
