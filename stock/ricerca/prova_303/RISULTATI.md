# Prova 303: i settori dentro il mese. Risultati sul 2016-2024

## Riepilogo
**La versione fissata (V1) non passa. Esame intero: no** (anni in perdita 2016, 2018, 2019, 2024). Nessuna delle tre versioni passa. Il periodo chiuso non è stato letto.

V1: conto da 10.000 $ a 13.228 $ (3,16% l'anno), SPY negli stessi giorni a 34.001 $ (14,60% l'anno). Discesa più grande -18,1% contro -33,7%.

| Condizione scritta prima (V1) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 3,16% contro 14,60%; -18,1% contro -33,7% | no (rende meno) |
| 2a. Probabilità di battere lo SPY (rapporto rendimento/oscillazione) | 0,038 (0,042 con i giorni veri) | no |
| 2b. Probabilità sulla differenza con lo SPY, scontata per 3 versioni | 0,021 | no |
| 3. Ordine dei settori rimescolato | criterio 1 passa 0 volte su 100 (massimo 5) | sì, ma dice poco: nessun giro si avvicina allo SPY |
| 4. Nessun anno in perdita oltre gli interessi | 4 anni in perdita | no |
| 4. t robusto almeno 3 | 0,52 (0,50 con i giorni veri) | no |
| 4. Probabilità che non sia fortuna almeno 0,80 (3 versioni) | 0,228 | no |

## La prova come è scritta
`REGOLE.md`, compresa la nota della sessione. Le letture chiuse prima di ogni rendimento sono in `AMBIGUITA.md` (ora 15.22.28 del 31 dicembre 2026, tempo universale), con il posto di ogni costo.

## Implementazione
* `scarica.py` (dati), `controlli.py` (controlli dei dati), `prova.py` (conto ed esame). Dati in `stock/ricerca/dati/p303/`.
* **Non salvati in git** (il ricercatore non salva). L'impronta del codice usato è nella colonna `codice` di `varianti.csv`.
* Uscite: `esiti.json`, `serie.csv`, `rimescolato.csv`, `varianti.csv`.
* Si rifà con `python3 -m stock.ricerca.prova_303.prova` (seme 303). Ogni esecuzione aggiunge righe a `varianti.csv`.

### Controlli dei dati (prima dei rendimenti)
* Dal 2016: 2.264 sedute, stesse date in Yahoo e Alpaca, nessun buco.
* 50 sedute a caso sulle aste ufficiali di Alpaca, 500 confronti: scarto mediano 0,000%, massimo 0,225%.
* Yahoo contro le barre corrette di Alpaca: 72 rendimenti diversi oltre lo 0,3%, tutti ricontrollati sulle aste. Ne restano 2: XLF il 19 settembre 2016 (distribuzione delle azioni immobiliari: Alpaca non la corregge, Yahoo sì) e XLB il 18 marzo 2016 (0,35%, giorno intorno a un dividendo, causa non accertata). Si usa Yahoo, come da regole.

## Versioni provate
Tre, tutte registrate in `varianti.csv`, con 6 righe di sola informazione (prestito zero, corti con le frazioni) e 1 riga per il rimescolato. Nessuna esecuzione interrotta.

## Risultati per versione (2016-01-04 / 2024-12-31, 2.263 rendimenti)
| | V1 (fissata) | V2 (corto SPY) | V3 (solo A e B) | SPY |
|---|---|---|---|---|
| Gambe aperte (ordini) | 322 (3.222) | 322 (2.469) | 214 (1.926) | 1 |
| Rendimento l'anno | 3,16% | 1,61% | 7,25% | 14,60% |
| Capitale finale ($) | 13.228 | 11.544 | 18.743 | 34.001 |
| Discesa più grande | -18,1% | -9,6% | -8,1% | -33,7% |
| Rapporto rendimento/oscillazione, 252 giorni (contanti compresi) | 0,37 | 0,32 | 1,23 | 0,85 |
| Spese di scambio ($) | 1.140 | 649 | 909 | 0 |
| Prestito dei corti ($) | 1.201 | 1.145 | 575 | 0 |
| Interessi sul debito ($) | 9 | 7 | 2 | 0 |
| Interessi sui contanti incassati ($) | 1.367 | 1.252 | 2.413 | 0 |
| Probabilità 2a (battere lo SPY) | 0,038 | 0,008 | 0,678 (0,675 giorni veri) | |
| Probabilità 2b (differenza) | 0,021 | 0,008 | 0,051 | |
| Probabilità che non sia fortuna | 0,228 | 0,086 | 0,929 | |
| t robusto (con i giorni veri) | 0,52 (0,50) | -0,12 (-0,12) | 2,72 (2,66) | |
| Criterio 1 | no | no | no | |
| Anni in perdita oltre gli interessi | 2016, 2018, 2019, 2024 | 2016, 2018, 2019, 2023, 2024 | 2019, 2024 | |
| Esame intero | no | no | no | |

L'esame conta più giorni efficaci di quelli veri (2.408, 2.358 e 2.367 contro 2.263). Con i giorni veri nessun esito cambia. Gli anni in perdita sono gli stessi contati sulla somma o sul guadagno composto.

## Per anno (percentuali)
| Anno | SPY | V1 | V1 oltre gli interessi | V2 | V2 oltre | V3 | V3 oltre |
|---|---|---|---|---|---|---|---|
| 2016 | 13,6 | -8,3 | -8,6 | -4,5 | -4,8 | 2,9 | 2,5 |
| 2017 | 21,7 | 9,0 | 8,0 | 2,4 | 1,5 | 4,8 | 3,8 |
| 2018 | -4,6 | -1,7 | -3,6 | 1,6 | -0,3 | 4,5 | 2,5 |
| 2019 | 31,2 | 1,0 | -1,0 | 1,9 | -0,2 | -0,6 | -2,7 |
| 2020 | 18,3 | 10,8 | 10,4 | 7,5 | 7,1 | 20,3 | 19,9 |
| 2021 | 28,7 | 11,3 | 11,3 | 5,9 | 5,8 | 14,8 | 14,7 |
| 2022 | -18,2 | 10,7 | 8,5 | 8,2 | 6,0 | 10,0 | 7,8 |
| 2023 | 26,2 | 5,7 | 0,5 | 0,1 | -4,9 | 13,5 | 7,9 |
| 2024 | 24,9 | -7,7 | -12,2 | -7,4 | -11,9 | -2,8 | -7,5 |

### Le tre gambe della V1 (scomposizione, non una versione)
| Gamba | Volte | Media senza spese, a volta | Volte in guadagno | Somma senza spese | Somma nel conto, dopo spese e prestito |
|---|---|---|---|---|---|
| A (ultima chiusura del mese, un giorno) | 107 | 0,256% | 64% | 27,4% | 23,8% |
| B (due giorni dopo, al contrario) | 107 | 0,308% | 57% | 33,0% | 25,2% |
| C (da D-10 a D-5) | 108 | -0,167% | 48% | -18,0% | -27,7% |

La colonna senza spese viene da un rifacimento separato, scritto senza il codice del conto; la differenza con l'ultima colonna corrisponde a spese e prestito. I giorni fuori dalle gambe rendono 10,9% (interessi).

## Sensibilità alle versioni vicine
* Togliere la gamba C (V3) porta da 3,16% a 7,25% l'anno: resta la metà dello SPY e non passa.
* Coprire con lo SPY (V2) rende meno: 1,61%.
* Prestito zero: V1 4,41%, V2 2,80%, V3 7,74% l'anno. Nessuna si avvicina allo SPY.
* Corti con le frazioni: V1 3,17%, V2 1,55%, V3 7,24%. Le quote intere non contano: con 3 corti la copertura è in media il 99% dei lunghi (minimo 97%), con lo SPY il 98% (minimo 95%).

## Anomalie e possibili errori
* Posizioni lorde fino al 200% del conto: è il limite di Alpaca per tenere di notte, senza alcun cuscinetto. Con il conto vero un ordine potrebbe essere rifiutato. Nessuna chiusura forzata, nessuna posizione non aperta.
* L'ordine all'asta di chiusura va mandato prima di conoscere il prezzo: le quote sono calcolate sul prezzo di chiusura, con una piccola approssimazione.
* Lo SPY di confronto è senza spese.
* Il 19 settembre 2016 di XLF (sopra): chi rifà i conti con le barre di Alpaca trova un crollo finto del 19%.
* L'endpoint delle aste di Alpaca restituisce righe senza chiusura e righe doppie: la prima stesura del controllo segnava 210 confronti mancanti; corretta prima di ogni rendimento.

## Versioni non previste che proporrei (non eseguite)
Nessuna. Qualunque variante scelta adesso nascerebbe dopo aver visto questi risultati.

## Domande aperte
Nessuna sulle regole.

## Cosa non è verificato
* Nessuna revisione indipendente.
* Prestabilità reale dei fondi e accettazione degli ordini all'asta sul conto demo.
* Tariffe di borsa e tasse prese da `stock/README.md`, non ricontrollate.
* Il 2025 e il 2026 non sono stati letti. Se mai servissero, l'autore della fonte li ha già visti: va scritto nel registro.

## Letture delle regole scelte
Elenco intero in `AMBIGUITA.md`. Le principali: inizio il 4 gennaio 2016; gamba A di dicembre 2024 non aperta; la gamba B usa lo stesso ordine della gamba A; un ordine a caso per ogni ciclo mensile nel rimescolato; la seconda probabilità è quella della serie differenza.
