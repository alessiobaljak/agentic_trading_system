# Prova 349 — i gettoni che entrano nei portafogli di Binance, fra le monete (idea 221)

Scritta da strategy-scout il 1° gennaio 2027, giro delle 20:20, prima di ogni calcolo di rendimento. Dove tace vale `METODO_PROVE.md`.

## Fonte e perché
Chi porta un gettone sul conto di una borsa lo fa di solito per venderlo; chi lo porta via lo tiene. Il saldo dei portafogli è pubblico sulla catena e pochi lo seguono moneta per moneta.
Chi, Chu e Hao, «Return and Volatility Forecasting Using On-Chain Flows in Cryptocurrency Markets», arXiv 2411.06327 (2024, rivisto nel 2025): gli afflussi netti di Ether nelle borse anticipano rendimenti negativi, su orizzonti di 1-6 ore, 2017-2023.
**Lo studio riguarda Bitcoin, Ether e Tether dentro la giornata. Estenderlo ai gettoni, a un giorno o a una settimana, è una scelta nostra.**

## Parenti (solo nomi) e domanda diversa
Prova 226 (idea 221, regole del 15 dicembre 2026, `DUECENTOVENTISEIESIMA.md`, non aperta da chi ha scritto questo file): **stessa idea**. La sessione principale sceglie quale regola vale e non le calcola tutte e due; se la 226 ha già un verdetto, questa non si calcola.
Altre: idea 154 (arrivi prima della quotazione), prova 100 (monete stabili sulle catene). Qui conta quanto entra e quanto esce, moneta per moneta, fra monete già quotate.

## Dati e disponibilità
* `lettori.saldi_ethereum()`: 200 gettoni, alle 00:00 UTC di ogni giorno, dal 1° luglio 2019. Il valore delle 00:00 di d **si usa dalle 01:00 di d**.
* `lettori.giornaliere()`, `lettori.ore`, `lettori.funding`. Niente da scaricare.
* Riserve da dichiarare nel risultato: l'elenco dei portafogli e quello dei 200 gettoni sono di oggi; non è provato che la copertura fosse la stessa nel 2021.

## Universo
Le 100 monete del metodo, ristrette a quelle con la serie del saldo. Abbinamento gettone-contratto: `GETTONEUSDT`, poi `1000GETTONEUSDT`, poi `1000000GETTONEUSDT` (il prezzo di una moneta è la chiusura del contratto divisa per il multiplo). Le rinominate restano serie separate.
**Fuori**: BTC, ETH, BCH, BNB, DOT, FIL, TRX, ARB, SLP, REEF, AXS, LOOM, USDC, USDT, PAXG (metodo, parte 3, punto 13; Bitcoin fa da copertura).

## Segnale
Flusso su n giorni del giorno d = (saldo alle 00:00 di d − saldo alle 00:00 di d−n) × chiusura di d−1 / mediana del volume in USDT dei 30 giorni fino a d−1.
Servono i due saldi maggiori di zero. Positivo: monete entrate nella borsa. Classifica sul flusso; parità come da metodo.

## Ordini: entrata, uscita, tipo di ordine, spese
A mercato, all'apertura della candela delle **01:00** del giorno della decisione; alla decisione dopo si scambia la differenza, alla stessa ora. Spese del metodo, funding vero. Ultima uscita: versioni a settimana il 30 dicembre 2024 alle 01:00; versione a giorni all'ultima chiusura del 31 dicembre 2024.

## Quote, posti, copertura
Quinti per difetto, almeno 5 per lato (altrimenti in contanti). A e B: 50% del conto comprato (flusso più basso: escono di più), 50% venduto (flusso più alto), pesi uguali. Nessuna copertura.

## Versioni
* **A (principale)**: n = 7, decisione il lunedì, tenuta una settimana.
* **B**: n = 1, decisione ogni giorno, tenuta un giorno (lo studio guarda orizzonti brevi).
* **C**: come A, solo il lato venduto (50% del conto), con Bitcoin comprato per lo stesso valore.

## Casi contati (solo conteggi, 2021-2024)
Gettoni con un perpetuo dopo le esclusioni: 176. Monete ammesse per settimana (mediana): 45, 50, 49, 43 nel 2021, 2022, 2023, 2024 (minimo 29). Settimane con almeno 5 per lato: tutte.
Posti (due lati, monete per settimane), A: 858, 1.006, 980, 844; C la metà. B (monete per giorni): 5.958, 7.110, 6.888, 5.900; giorni con 5 per lato: 362, 365, 365, 365.

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
Lato comprato e lato venduto da soli; netto senza i cinque giorni migliori; entrata un'ora più tardi; 200 classifiche a caso (seme 349); quota del netto fatta dalle cinque monete più ricche; netto togliendo le settimane-moneta con |flusso| sopra 1 (spostamenti interni o cambi di contratto).

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, parte 1, punto 12.

## Che cosa la farebbe fallire
I saldi riflettono spostamenti interni della borsa e non depositi dei clienti; chi vende è già passato prima delle 00:00; il ricambio mangia il vantaggio (soprattutto B).

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio. La 226 non è mai stata calcolata: questa prende il suo posto.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Esclusi**: i gettoni «fuori» occupano il loro posto fra le 100, come Bitcoin ed Ether, senza sostituti.
2. **TLM** prima del 29 marzo 2023 è dentro (colonna `TLMUSDT_prima_del_2023-03-29`): A nel 2021 e 2022 diventa 860 e 1.024.
3. **BABYDOGE** resta fuori (ha solo il contratto con `1M`).
4. **XRP fuori** anche lui: il suo saldo su Ethereum è quello di una copia, non della moneta vera, come per BCH o DOT. Deciso qui, prima di ogni rendimento; i conteggi si rifanno.
5. **Primo e ultimo giorno di B**: decisioni dal 1° gennaio 2021 al 31 dicembre 2024 compreso, chiusura finale all'ultima chiusura del 31.
6. **|flusso| sopra 1**: il risultato di quelle posizioni, spese e funding compresi, va a zero senza rifare la classifica.
7. **Lati da soli**: un conto per lato, al 50%, senza copertura.
8. **200 classifiche a caso**: a ogni decisione si rimescola il flusso fra le ammesse, stesso numero per lato; per C vendite a caso con la stessa copertura.
9. 2018-2020: non si fa (tutte le versioni usano la candela delle 01:00). Le altre monete con una rete propria (BAND, IOTX, WAXP, FLUX) restano e si dichiarano fra le riserve; `NEIRO` come da regola.
