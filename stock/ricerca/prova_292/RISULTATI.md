# Prova 292: le matricole grandi comprate fra il primo e il quinto giorno (2016-2024)

## Riepilogo
**Esame intero: no** (versione fissata V1: t robusto 2,80 sotto 3; anni in perdita 2016, 2022, 2023). Anche il criterio 2 della lettura non passa (la seconda probabilità è 0,41).
Il 2025-2026 non è stato guardato.

| Condizione scritta prima (V1) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 314,8% contro 235,3%; discesa -23,4% contro -33,7% | sì |
| 2a. Probabilità che lo Sharpe sia sopra quello dello SPY, almeno 0,80 | 0,821 | sì |
| 2b. Serie differenza con lo sconto per 3 versioni, almeno 0,80 | 0,406 | **no** |
| 3. Rimescolato: criterio 1 al massimo 5 volte su 100 | 0 su 100 (mediana del guadagno 75%; nessun giro sopra V1) | sì |
| 4. t robusto almeno 3 | 2,80 (giorni efficaci 1.755 su 2.264) | **no** |
| 4. Probabilità almeno 0,80 con lo sconto | 0,998 | sì |
| 4. Nessun anno in perdita oltre gli interessi | 2016, 2022, 2023 (uguale col guadagno composto) | **no** |

## La prova come è scritta
`REGOLE.md` (con la nota della sessione principale). Letture scelte in `AMBIGUITA.md`, chiuse prima di ogni rendimento.

## Implementazione (file, nessun salvataggio in git fatto da me)
`indice.py` (indice della SEC, 4.942 moduli 424B4) - `candidati.py` - `sec.py` (storia dei depositi e testi) - `eventi.py` e `recupero.py` (azioni in circolazione) -
`azioni_a_mano.csv` - `aste292.py` - `conto.py` (conto, esame, rimescolato; seme 292). Risultati: `risultati.json`, `serie_giornaliere.csv.gz`.
Dati in `dati/p292/` (7 MB). I testi dei prospetti (circa 170 MB) sono cancellati: per rifare `eventi.py` vanno riscaricati con `sec.py`; `conto.py` si rifà dai file rimasti.
Il secondo giro di `conto.py` ha dato numeri identici al primo.

## Versioni provate
Tre (V1 fissata, V2, V3). `varianti.csv` ha 6 righe: il secondo giro serviva a correggere solo un conteggio stampato (giorni di IWM senza asta).

## Gli eventi
Quotazioni vere: 678; grandi (almeno 1 miliardo): 402. Per anno le grandi: 20, 33, 41, 38, 78, 150, 8, 12, 22. Escluse fra le candidate: 492 senza società col 424B4
(quasi tutte società già quotate), 16 quote di accomandita, 4 ricevute estere, 13 senza numero di azioni. Senza barra al giorno 2: 2. Senza asta di chiusura (si usa la barra): 25 prezzi.
90 quotazioni hanno il valore fra 0,8 e 1,25 miliardi, cioè vicino alla soglia.

## Risultati per versione (conto da 10.000 $, SPY sugli stessi giorni)
| | Operazioni | Totale | L'anno | Discesa | Sharpe oltre contanti | Spese $ | t | 2a | 2b |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 395 | 314,8% | 17,2% | -23,4% | 1,06 | 4.231 | 2,80 | 0,82 | 0,41 |
| V2 | 395 | 242,0% | 14,7% | -15,6% | 1,08 | 959 | 2,997 | 0,85 | 0,29 |
| V3 | 390 | 583,2% | 23,9% | -33,7% | 1,11 | 6.958 | 2,76 | 0,84 | 0,69 |
| SPY | - | 235,3% | 14,4% | -33,7% | 0,73 | - | - | - | - |

Nessuna versione passa l'esame intero. V2: anni in perdita 2022 e 2023. V3: 2016, 2022, 2023. Coi giorni efficaci mai sopra i veri i numeri non cambiano.
Posizioni non aperte per le quote intere: V1 7, V2 7, V3 12; IWM non aperto: V1 6, V2 5. Massimo 9 posizioni insieme; nessuna chiusura forzata.
Interessi sui contanti incassati (V1): 5.252 $.

## Per anno
| Anno | V1 | V2 | V3 | Contanti | SPY | V1: media netta per evento |
|---|---|---|---|---|---|---|
| 2016 (senza regola dell'indice) | -0,9% | 3,8% | -0,6% | 0,3% | 12,0% | -0,3% |
| 2017 | 9,9% | 11,8% | 11,0% | 0,9% | 21,7% | 1,9% |
| 2018 | 13,7% | 10,0% | 13,9% | 1,9% | -4,6% | 1,9% |
| 2019 | 22,3% | 26,3% | 31,0% | 2,1% | 31,2% | 3,3% |
| 2020 | 85,2% | 38,5% | 177,7% | 0,4% | 18,3% | 6,0% |
| 2021 | 41,1% | 40,2% | 49,6% | 0,0% | 28,7% | 2,2% |
| 2022 | -1,8% | -0,5% | -1,8% | 2,0% | -18,2% | -3,2% |
| 2023 | -2,1% | -0,8% | -7,6% | 5,2% | 26,2% | -3,7% |
| 2024 | 9,1% | 10,8% | 10,1% | 5,1% | 24,9% | 1,3% |

Media netta per evento, V1 (al netto di spese e IWM): grandi +2,55% (mediana 1,66%, 402 casi), piccole -1,25% (mediana -0,97%, 274). Solo informazione.
Guadagno lordo medio delle grandi 2,9%; senza i 10 casi migliori 1,7% (il migliore: Robinhood 2021, +102%).

## Sensibilità alle versioni vicine
Entrare alla chiusura del giorno 2 (V2) rende meno con meno discesa; togliere IWM (V3) rende di più con la discesa dello SPY. Il guadagno è concentrato nel 2020-2021.

## Anomalie e possibili errori
- **Alto (da controllare dal revisore)**: il numero di azioni è letto da un programma. Il confronto col frontespizio (possibile su circa tre quarti) ha trovato letture sbagliate; 17 numeri sono letti a mano dallo stesso prospetto. Le circa 125 grandi senza frontespizio non sono verificate.
- Medio: la finestra del 424B4 è in giorni di borsa (cambiata da calendario prima di ogni rendimento: Uber e Chewy uscivano).
- Medio: 353 eventi su 678 usano le azioni dell'ultimo S-1, perché il 424B4 è arrivato dopo il giorno 1.
- Medio: serie con il simbolo di oggi diverso da quello di allora legate per società o nome (45 casi con legame non dato dal simbolo del prospetto).
- Medio: non ho contato le quotazioni vere che non hanno una serie di prezzi (simbolo riusato o mancante in Alpaca). Le quotazioni dirette restano fuori.
- Basso: settore e nome della società sono quelli di oggi (servono solo a escludere veicoli e fondi).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. «Da 3 giorni prima a 2 giorni dopo»: giorni di borsa (scelta mia) o di calendario? Di calendario escono molte quotazioni del venerdì.
2. Il revisore serve comunque, anche se l'esame non passa?

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-17).
