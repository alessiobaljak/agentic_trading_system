# Prova 362 — la quota del volume su Coinbase che cresce: risultati sul 2021-2024

## Riepilogo
**Nessuna versione passa l'esame.** Alla principale (A) e alla C manca un solo criterio, il t robusto da 3 (A 2,75; C 1,49). B ne manca tre. Periodo chiuso non toccato.

| Esame | A | B | C |
|---|---|---|---|
| netto positivo (somma delle settimane) | sì, +108,2% | sì, +50,0% | sì, +73,6% |
| ogni anno positivo | sì (+30,5% / +29,5% / +36,2% / +15,6%) | no (+69,8% / -16,3% / +28,6% / -24,1%) | sì (+40,8% / +20,0% / +11,7% / +12,1%) |
| t robusto da 3 | no, 2,75 | no, 0,76 | no, 1,49 |
| probabilità da 0,80 | sì, 0,998 | no, 0,779 | sì, 0,960 |
| esito | non passa | non passa | non passa |

Gli anni dell'esame sono la media delle settimane per 52, con l'anno del lunedì. Le tabelle sotto usano i giorni veri.

## La prova come è scritta
`research/programma7/TRECENTOSESSANTADUESIMA.md`, con le chiusure della sessione principale (salvataggio b10ea05b). Nessun numero cambiato.

## Implementazione
`research/programma7/trecentosessantaduesima.py` (scarico, conteggi, segnale) e `trecentosessantaduesima_conto.py` (conto, esame, controlli). Non ancora salvati in git. Comandi: `scarica`, `conta`, `calcola`. Seme 362. Dati Coinbase in `research/data/p362/` (1.243 richieste, impronte in `impronte.csv`).

## Versioni provate
Tre, quelle dichiarate: A, B, C. Registro `research/trials/trecentosessantaduesima.csv`. I controlli senza IOTX non sono versioni nuove e non sono nel registro.

## Risultati per versione
| misura | A | B | C |
|---|---|---|---|
| rendimento composto 2021-2024 | +172,2% | +37,7% | +88,3% |
| somma delle settimane | +108,2% | +50,0% | +73,6% |
| conto finale da 1.000 USDT | 2722 | 1377 | 1883 |
| discesa più grande (a mezzanotte) | -31,9% | -36,8% | -36,3% |
| discesa ai prezzi peggiori del giorno | -88,3% | -42,5% | -97,7% |
| Sharpe su 52 settimane | 1,36 | 0,41 | 0,79 |
| Sharpe su 365 giorni | 1,00 | 0,42 | 0,64 |
| operazioni | 2209 | 1095 | 1025 |
| durata media (giorni) | 13,3 | 13,5 | 26,4 |
| quota vinte | +51,6% | +42,9% | +51,6% |
| spese (USDT) | 273 | 116 | 123 |
| funding pagato (USDT, negativo = incassato) | 67 | -21 | 170 |
| costo medio per lato | 0,070% | 0,069% | 0,070% |
| senza i 5 giorni migliori | +71,2% | -2,4% | -1,9% |
| senza la settimana migliore | +144,5% | +18,7% | +44,7% |
| monete comprate, media | 10,4 | 10,4 | 9,9 |
| monete vendute, media | 10,4 | 1,0 | 10,0 |
| peso massimo di una moneta | +55,8% | +66,3% | +65,6% |
| sbilancio medio fra i due lati | +2,5% | +3,0% | +2,3% |
| sbilancio massimo | +45,7% | +17,5% | +57,9% |
| esposizione massima | +194,7% | +123,3% | +211,2% |

Ordini saltati: A: 17 aperture e 670 ritocchi sotto il minimo; B: 0 aperture e 445 ritocchi sotto il minimo; C: 15 aperture e 1016 ritocchi sotto il minimo. Nessuna moneta ferma, nessun funding stimato.

## Risultati per anno
### A
|  | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| netto (somma dei giorni) | +28,6% | +39,0% | +35,1% | +15,6% |
| composto | +28,3% | +31,8% | +40,2% | +14,8% |
| lordo | +32,9% | +45,3% | +38,5% | +21,2% |
| spese | +3,4% | +3,7% | +3,9% | +4,2% |
| funding pagato | +0,9% | +2,5% | -0,6% | +1,4% |
| lato comprato | +58,6% | -55,9% | +76,6% | +13,4% |
| lato venduto | -30,0% | +95,0% | -41,5% | +2,2% |
| discesa | -13,9% | -31,9% | -9,5% | -12,4% |
| entrate | 343 | 580 | 689 | 597 |
| durata media (giorni) | 12,9 | 13,8 | 13,3 | 12,9 |
| quota vinte | +53,1% | +53,4% | +50,1% | +50,7% |
| vincita media (sul valore) | +19,0% | +15,9% | +13,5% | +15,6% |
| perdita media | -19,4% | -15,2% | -11,9% | -13,8% |
| operazione peggiore | -162,2% | -88,4% | -94,3% | -89,1% |
| uscite di lunedì | 302 | 516 | 647 | 544 |
| cambi di lato | 24 | 55 | 44 | 54 |
| monete sparite | 0 | 0 | 0 | 1 |
| uscite di fine periodo | 0 | 0 | 0 | 22 |

Perdite peggiori: ETCUSDT 2021-05-03 (venduta) -162,2%, -194 USDT; ENSUSDT 2024-11-25 (venduta) -89,1%, -125 USDT; MKRUSDT 2024-10-28 (venduta) -71,0%, -101 USDT; COMPUSDT 2021-04-19 (venduta) -58,3%, -72 USDT; UNFIUSDT 2022-05-30 (venduta) -88,4%, -68 USDT.

### B
|  | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| netto (somma dei giorni) | +59,0% | -14,2% | +28,2% | -24,8% |
| composto | +69,2% | -15,8% | +29,4% | -25,4% |
| lordo | +64,5% | -14,4% | +26,2% | -21,2% |
| spese | +1,8% | +1,9% | +2,0% | +2,2% |
| funding pagato | +3,7% | -2,0% | -4,0% | +1,4% |
| lato comprato | +60,3% | -56,1% | +76,9% | +11,3% |
| lato venduto | -1,3% | +41,9% | -48,7% | -36,1% |
| discesa | -20,3% | -22,4% | -28,2% | -36,8% |
| entrate | 172 | 283 | 336 | 304 |
| durata media (giorni) | 12,7 | 14,5 | 13,6 | 12,7 |
| quota vinte | +48,2% | +44,2% | +43,3% | +38,6% |
| vincita media (sul valore) | +21,5% | +11,4% | +13,6% | +15,4% |
| perdita media | -11,6% | -10,1% | -9,0% | -10,8% |
| operazione peggiore | -34,6% | -41,9% | -42,4% | -38,1% |
| uscite di lunedì | 164 | 278 | 337 | 304 |
| cambi di lato | 0 | 0 | 0 | 0 |
| monete sparite | 0 | 0 | 0 | 1 |
| uscite di fine periodo | 0 | 0 | 0 | 11 |

Perdite peggiori: SKLUSDT 2021-05-17 (comprata) -33,0%, -41 USDT; ADAUSDT 2021-10-04 (comprata) -34,6%, -33 USDT; COMPUSDT 2021-05-10 (comprata) -22,6%, -32 USDT; GALAUSDT 2022-03-21 (comprata) -41,9%, -32 USDT; RENUSDT 2021-10-04 (comprata) -32,6%, -31 USDT.

### C
|  | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| netto (somma dei giorni) | +31,6% | +31,6% | +11,6% | +11,8% |
| composto | +30,1% | +18,6% | +10,7% | +10,2% |
| lordo | +36,4% | +35,5% | +18,8% | +15,4% |
| spese | +1,6% | +2,0% | +2,1% | +2,3% |
| funding pagato | +3,2% | +1,9% | +5,0% | +1,3% |
| lato comprato | +31,1% | -54,0% | +62,2% | +21,1% |
| lato venduto | +0,5% | +85,6% | -50,6% | -9,4% |
| discesa | -20,0% | -35,7% | -15,5% | -23,0% |
| entrate | 134 | 277 | 329 | 285 |
| durata media (giorni) | 24,8 | 27,5 | 26,7 | 25,6 |
| quota vinte | +53,8% | +51,9% | +50,9% | +51,3% |
| vincita media (sul valore) | +26,1% | +20,9% | +18,0% | +22,9% |
| perdita media | -19,4% | -21,0% | -19,8% | -20,6% |
| operazione peggiore | -77,4% | -111,3% | -262,2% | -131,2% |
| uscite di lunedì | 116 | 267 | 325 | 280 |
| cambi di lato | 1 | 3 | 5 | 6 |
| monete sparite | 0 | 0 | 0 | 0 |
| uscite di fine periodo | 0 | 0 | 0 | 22 |

Perdite peggiori: TRBUSDT 2023-09-04 (venduta) -262,2%, -174 USDT; 1000SHIBUSDT 2024-02-26 (venduta) -131,2%, -95 USDT; BALUSDT 2021-05-10 (comprata) -71,6%, -94 USDT; OMGUSDT 2021-07-26 (venduta) -77,4%, -87 USDT; GALAUSDT 2022-03-28 (comprata) -111,3%, -76 USDT.

In B il lato venduto è il Bitcoin di copertura. 1-3 gennaio 2021 e 30-31 dicembre 2024 insieme: -0,06% (le sole spese di chiusura).

## Controlli scritti prima (informano, non bloccano)
Composto / Sharpe / discesa.

| controllo | A | B | C |
|---|---|---|---|
| come scritto | +172,2% / 1,36 / -31,9% | +37,7% / 0,41 / -36,8% | +88,3% / 0,79 / -36,3% |
| entrate e uscite alle 01:00 | +169,0% / 1,33 / -31,2% | +34,3% / 0,39 / -36,7% | +85,0% / 0,74 / -36,6% |
| conto severo (scarto 0,10%) | +127,6% / 1,13 / -32,0% | +18,8% / 0,29 / -38,2% | +71,0% / 0,69 / -38,1% |
| senza IOTX | +160,4% / 1,32 / -31,9% | +25,0% / 0,33 / -37,2% | +91,8% / 0,81 / -35,7% |

Senza IOTX, esame: A t 2,70, probabilità 0,997; B t 0,62, probabilità 0,733; C t 1,54, probabilità 0,965. Nessun verdetto cambia.

Controllo a caso (200 estrazioni, seme 362):

|  | A | B | C |
|---|---|---|---|
| composto a caso, mediana | -26,4% | -33,5% | -23,7% |
| composto a caso, 95° su 100 | +34,8% | -1,1% | +35,8% |
| estrazioni sotto la strategia (composto) | +100,0% | +100,0% | +99,5% |
| estrazioni sotto la strategia (Sharpe) | +100,0% | +100,0% | +98,5% |

Sguardo nel futuro: tutti i lunedì rifatti con il pannello tagliato alla domenica danno lo stesso universo e lo stesso segnale (0 diversi). Le operazioni sommano esattamente al conto finale.

## Sensibilità alle versioni vicine
Solo il confronto fra le tre. Con finestre 28 e 90 (C) il t scende da 2,75 a 1,49. Con il solo lato comprato coperto in Bitcoin (B) due anni sono in perdita. I valori vicini a 7 e 60 non sono stati provati (li prova il revisore).

## Anomalie e possibili errori
1. **Liquidazione non simulata.** Il 7 giugno 2022 UNFIUSDT, venduta allo scoperto in A e C, sale da 3,4 a 43,9 in giornata (Coinbase: massimo 41,9, quindi il dato è vero). Ai prezzi peggiori il conto scende dell'88% (A, restano circa 180 USDT) e del 98% (C, restano circa 30 USDT), con esposizione vicina a due volte o più. In C la liquidazione è probabile, e allora il risultato di C non è valido; in A non è esclusa. Il calcolo al minuto con il prezzo di riferimento non è stato fatto (il metodo lo chiede per chi passa l'esame).
2. Vendite che perdono più del 100% del loro valore: ETC (maggio 2021, A), TRB (settembre 2023, C), SHIB (febbraio 2024, C). Il peso di una moneta arriva al 56-66% del conto.
3. Con 1.000 USDT molti ritocchi restano sotto il minimo di 5 USDT: le quote si allontanano un poco dal peso voluto.
4. Il Bitcoin in A e C si apre solo quando la quota supera 50 USDT.
5. IOTX: prezzi distanti fra le due borse per 528 giorni; il controllo senza IOTX è sopra.
6. Funding: 785 regolamenti senza la candela oraria, di cui 16 in giorni con scambi (usata la chiusura precedente); gli altri non contano.
7. L'elenco dei prodotti di Coinbase è quello di oggi: le coppie cancellate non si vedono.
8. Per il periodo chiuso il programma non è ancora pronto così com'è: le date (`LUNEDI`, `FINE`, inizio e fine del conto) e lo scarico di Coinbase sono fermi al 2024 e andrebbero resi parametri prima di un'apertura.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. A manca un solo criterio (t 2,75 contro 3): secondo le regole del proprietario l'idea resta aperta e si chiede a lui?
2. Prima di quella domanda, rileggere al minuto il 7 giugno 2022 con il prezzo di riferimento, per sapere se A sarebbe stata liquidata? È fuori da quanto scritto per una versione che non passa.

## Letture delle regole che ho scelto
* Senza IOTX: tolta dal segnale dopo l'universo, senza sostituti; quinto e soglia di 25 sulle monete rimaste.
* Ritardo: quota sul conto valutato alle 00:00, quantità al prezzo delle 01:00.
* Controllo a caso: seme 362 per ogni versione; monete ammesse = quelle con il segnale quel lunedì.
* Conto severo: lo scarto diventa 0,10%, la commissione resta.
* B: le spese dell'ordine netto sul Bitcoin vanno alla copertura; nelle operazioni la copertura è divisa in proporzione al valore. Il minimo di 50 USDT vale sulla differenza netta.
* Esame: le tre versioni insieme; quelle senza IOTX in una chiamata a parte.
* Funding al prezzo di apertura dell'ora del regolamento.
* Esposizione tagliata al 100% solo quando si apre o si ritocca; dopo segue i prezzi.
* 2018-2020: non si fanno, come scritto.

## Fatti per la scheda
* Il 7 giugno 2022 il perpetuo UNFIUSDT è salito in giornata da 3,4 a 43,9 (confermato da Coinbase, massimo 41,9).
* Le candele giornaliere di Coinbase in dollari coprono 183 delle sigle del pannello fra luglio 2020 e dicembre 2024; per IOTX il prezzo si stacca da Binance per mesi.
