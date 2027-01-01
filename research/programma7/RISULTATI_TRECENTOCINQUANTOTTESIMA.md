# Prova 358 — le monete sorelle dopo un annuncio di quotazione: risultati sul 2021-2024

## Riepilogo
Nessuna delle tre versioni passa l'esame: tutte in perdita (A -14,7%, B -19,9%, C -16,9% in quattro anni, conto composto), anche prima delle spese.
Il periodo 2025-2026 non è stato letto. Non c'è niente da aprire.
Accanto al verdetto, per la regola del controllo 6: la categoria o l'ora di apertura sono estratte male in più di un annuncio su dieci (2023 e 2024).

## La prova come è scritta
`TRECENTOCINQUANTOTTESIMA.md`, con «Chiuso prima del calcolo» (commit `3ca44ce9`). Dopo un annuncio di quotazione si comprano fino a 5 monete della stessa categoria
(10% del conto l'una), 5 minuti dopo la pubblicazione, con Bitcoin venduto per lo stesso valore. A: le 5 con volume più alto, uscita all'apertura della moneta nuova (al massimo 24 ore).
B: come A, uscita dopo 24 ore. C: le 5 con volume più basso, uscita come A.

## Implementazione
`research/programma7/trecentocinquantottesima.py` (non ancora salvato in git). File in `risultati_trecentocinquantottesima/`: `settimane_`, `giorni_`, `operazioni_`, `eventi_`, `caso_` per versione,
`conteggi.json`, `risultati.json`, `riletti.txt`, `scaricati.csv` (222 file al minuto, 11,2 megabyte, impronte; tutti fino al 2024; tenuti in `research/data/p358/`).
Tutto al minuto: conto, discesa e giorni peggiori. Dopo il calcolo è stata aggiunta solo la chiamata di controllo delle date (`vault.controlla_serie`), passata sui file salvati.
`tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 95 superati.

## Versioni provate
Tre (A, B, C), nessuna in più. Registro: `research/trials/trecentocinquantottesima.csv`.

## Conteggi rifatti (con i testi Launchpool)
| | 2021 | 2022 | 2023 | 2024 | totale |
|---|---|---|---|---|---|
| annunci che rispettano il titolo | 94 | 22 | 29 | 50 | 195 |
| eventi con moneta nuova e categoria | 54 | 13 | 16 | 33 | 116 |
| di cui con almeno una sorella | 45 | 13 | 15 | 33 | 106 |
| annunci con almeno un'operazione (A, B, C) | 40 | 11 | 13 | 31 | 95 |
| operazioni A e C | 117 | 43 | 48 | 151 | 359 |
| operazioni B | 111 | 43 | 48 | 151 | 353 |

Nessun anno ha meno di 30 operazioni; gli annunci distinti però sono pochi (11 nel 2022, 13 nel 2023).
A e C hanno in comune 201 operazioni su 359 (56%): sotto la soglia di quattro su cinque, restano due versioni.
Saltate (A): 24 sorelle già in posizione, 4 per posti pieni, 5 perché la copertura era sotto il minimo. Nessun minuto d'entrata mancante, nessun funding mancante.
La copertura, arrotondata in giù, lascia scoperto in media il 6,8% del valore comprato.

## Risultati per versione
| | A (principale) | B | C |
|---|---|---|---|
| netto composto | -14,7% | -19,9% | -16,9% |
| somma delle settimane | -15,2% | -20,7% | -15,4% |
| lordo, in USDT su 1.000 | -59 | -107 | -80 |
| spese, in USDT | -87 | -87 | -86 |
| funding, in USDT | -1 | -5 | -2 |
| netto medio per operazione | -0,42% | -0,58% | -0,50% |
| costo medio per operazione | 0,25% | 0,25% | 0,25% |
| quota vinte | 38% | 42% | 40% |
| vincita / perdita media | +3,7% / -3,0% | +5,0% / -4,6% | +3,1% / -2,9% |
| durata media, ore | 12,8 | 24,0 | 12,8 |
| uscite all'apertura / a 24 ore | 208 / 151 | 0 / 352 (più 1 rinviata) | 208 / 151 |
| peggiore operazione | -21,6% | -21,8% | -21,6% |
| discesa al minuto | -20,4% | -33,6% | -20,5% |
| discesa ai prezzi peggiori | -20,6% | -33,8% | -20,7% |
| Sharpe su 365 giorni / 52 settimane | -0,55 / -0,56 | -0,58 / -0,57 | -0,71 / -0,59 |
| t robusto (soglia 3) | -1,04 | -1,12 | -1,23 |
| probabilità che non sia fortuna (soglia 0,80) | 0,14 | 0,12 | 0,09 |
| netto positivo / ogni anno positivo | no / no | no / no | no / no |
| senza i 5 giorni migliori | -24,8% | -30,6% | -26,3% |
| senza la settimana migliore | -19,2% | -24,2% | -18,1% |

## Risultati per anno (netto composto; operazioni e USDT in `risultati.json`)
| | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| A | +1,5% | -0,6% | -4,8% | -11,1% |
| B | +9,6% | -2,7% | -5,4% | -20,6% |
| C | +0,0% | -0,3% | -3,3% | -13,8% |

Nel conto dell'esame (settimane assegnate all'anno del lunedì): A +1,6 / -0,6 / -4,9 / -11,3; B +9,5 / -2,7 / -5,4 / -22,2; C +0,2 / -0,3 / -3,3 / -12,1.

Anni in USDT (versione A): lordo +46, +4, -37, -72; spese 29, 11, 12, 35; funding -2, +0,5, +0,4, +0,3; netto +15, -6, -49, -107.

## Controlli scritti prima
**1. Monete a caso** (200 estrazioni, seme 358; stessi eventi, minuti e quote). Quota di estrazioni che le sorelle battono:

| | netto composto vero / caso medio / 95° | estrazioni battute |
|---|---|---|
| A | -14,7% / -16,4% / -6,1% | 68% |
| B | -19,9% / -13,0% / +0,5% | 18% |
| C | -16,9% / -16,4% / -6,1% | 48% |

Le sorelle non fanno meglio di monete qualunque in modo distinguibile dal caso.

**2, 3 e conto severo** (netto composto):

| | base | un minuto di ritardo | senza copertura | scarto 0,10% |
|---|---|---|---|---|
| A | -14,7% | -15,8% | -12,7% | -24,0% |
| B | -19,9% | -20,0% | -16,0% | -28,3% |
| C | -16,9% | -17,6% | -14,9% | -26,0% |

Senza copertura resta negativo in tutte le versioni (2021 e 2022 positivi, 2023 e 2024 negativi).

**4. Per categoria** (netto in USDT; operazioni e annunci della versione A):

| categoria | operazioni / annunci | A | B | C |
|---|---|---|---|---|
| finanza sulla catena | 240 / 57 | +33 | +114 | -16 |
| gioco | 53 / 19 | +16 | -11 | +19 |
| intelligenza artificiale | 3 / 3 | -14 | -15 | -14 |
| scherzo | 24 / 6 | -30 | -46 | -30 |
| reti | 39 / 10 | -152 | -241 | -128 |

Per evento: A ha 41 eventi positivi su 95, B 43, C 41. Senza i cinque eventi migliori: A -25,7%, B -33,0%, C -26,5%. I cinque sono in `risultati.json`.

**5. Movimento fra pubblicazione ed entrata** (sorella meno Bitcoin, dall'apertura del minuto di pubblicazione): media +0,06%, mediana +0,07%. La salita non avviene tutta nei primi minuti: non si vede nemmeno dopo.

**6. Rilettura** di 10 annunci per anno (`riletti.txt`; categoria e ora di apertura insieme; giudizio mio, non indipendente):
* 2021: 1 sbagliato su 10 (dYdX, una borsa di derivati, finisce in «reti»).
* 2022: 1 (ora non letta; dubbio in più MobileCoin, che prende la categoria dal testo di Nexo).
* 2023: 4 (Sui in finanza invece che reti; CyberConnect in finanza; ora scritta ma non letta in 3).
* 2024: almeno 5 (ora scritta ma non letta in 5; Manta e Scroll in finanza invece che reti).

**Dieci giorni peggiori al minuto** (non richiesti, nessuna versione passa): in `risultati.json`. A: -12,6% e -11,0% del conto nei due peggiori, entrambi nel 2024 (prezzi peggiori).

## Sensibilità alle versioni vicine
Il segno non cambia fra uscita all'apertura o a 24 ore, né fra sorelle a volume alto o basso.

## Anomalie e possibili errori
1. **La parola «yield» decide la categoria.** Nei testi Launchpool una sola parola del modello standard basta per «finanza sulla catena». Eventi in «finanza» con sorelle in cui l'unica parola trovata è «yield»: 8 su 30 nel 2021, 1 su 8 nel 2022, 3 su 8 nel 2023, 11 su 17 nel 2024. Vale anche per la categoria delle sorelle. È la regola come scritta, non un errore del programma.
2. **Ora di apertura non letta.** La forma «will then list … at» non è fra quelle della regola: fra gli eventi con sorelle senza ora, l'hanno scritta 4 su 5 nel 2021, 2 su 2 nel 2022, 5 su 8 nel 2023, 20 su 22 nel 2024. Lì A e C escono a 24 ore e somigliano a B.
3. I testi sono quelli di oggi; l'elenco delle categorie è stato scritto sapendo le mode del periodo (dichiarato nelle regole).
4. Il programma stampa avvisi di calcolo su serie vuote o di un solo valore (senza effetto: nessun valore mancante nei risultati).

## Versioni non previste che proporrei (non eseguite)
Nessuna. Correggere l'estrazione (ora «will then list», categoria senza il testo standard) sarebbe una versione scelta dopo aver visto i rendimenti.

## Domande aperte
Nessuna.

## Letture delle regole che ho dovuto scegliere
* Sigle dal titolo; «monete nominate» = tutte quelle fra parentesi. Categoria di una sorella = quella del suo primo annuncio, anche se quello non ne ha.
* Posti: 5 posizioni; sorella già in posizione o oltre i posti si salta senza sostituta.
* Copertura: un ordine per evento sulla somma delle sorelle, in giù a 0,001 Bitcoin; sotto 50 USDT o sotto un passo l'evento si salta. Si chiude con le sue sorelle, divisa in proporzione al valore.
* Funding dai regolamenti veri; prezzo = apertura del minuto del regolamento. Nella serie giornaliera il regolamento di mezzanotte sta nel giorno che finisce.
* Monete a caso: pescate solo fra quelle con entrambi i minuti; A e C hanno le stesse estrazioni perché hanno stessi eventi, minuti e numeri.
* Senza i cinque eventi migliori: il conto è rifatto senza quegli eventi.

## Fatti per la scheda
* Nei testi Launchpool di Binance l'ora di apertura è scritta di solito come «Binance will then list … at»; il modello standard di questi annunci contiene parole di finanza (per esempio «yield») che non descrivono il progetto.
* I testi degli annunci hanno spazi speciali (`&nbsp;`) che vanno convertiti prima di cercare date e parole.
