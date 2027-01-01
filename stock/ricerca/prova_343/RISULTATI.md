# Prova 343: il giorno delle scorte di petrolio. Risultati (2016-2024)

## Riepilogo
**La versione fissata non passa la lettura scritta prima. Esame intero: no.** Perde il 3,3% l'anno (lo SPY degli stessi giorni rende il 14,4%), 8 anni su 9 in perdita oltre gli interessi (solo il 2022 in guadagno). La mossa dell'ultima mezz'ora va in media nel verso contrario a quello del segnale, anche prima delle spese (-0,061% sul fondo a leva per operazione). Il 2025-2026 non si apre; nessun dato dopo il 31/12/2024 è stato usato.

Nessuna delle informazioni (prestito zero o cinque volte, solo acquisti, contanti senza interesse, margine) cambia l'esito.

## La prova come è scritta
`REGOLE.md`: segnale dal rendimento di USO 10:30-11:00 nei mercoledì delle scorte, entrata 15:30, uscita all'asta di chiusura. Tre versioni, la 1 fissata. Letture scelte in `AMBIGUITA.md`, scritte prima di ogni rendimento.

## Implementazione
Lo scarico di barre e aste Alpaca (riprende da dove si è fermato) è in `stock/ricerca/dati/p343/tmp/scarica.py`: il comando che lo copiava qui e cancellava la cartella `tmp` è stato fermato dal blocco delle prove indipendenti e non l'ho rifatto per altra via, quindi `tmp` (`scarica.py`, `scarica.log`) è ancora lì. File in `stock/ricerca/prova_343/`: `prova.py` (conti), `esiti.json` (tutti i numeri), `operazioni_v1.csv`, `varianti.csv`. Dati in `stock/ricerca/dati/p343/` (36 MB). Nessun salvataggio in git (non è compito mio). Seme 343.

Rifare: `python3 stock/ricerca/dati/p343/tmp/scarica.py`, poi `python3 -m stock.ricerca.prova_343.prova volume` e `... conto`.

Controllo dei dati: 397 mercoledì scelti (42-46 l'anno); il volume di USO 10:30-11:00 supera quello della mezz'ora prima in 361 (91%, soglia 80%). Tolti: 1 senza segnale, 9 con segnale zero, 2 giornate corte, e i giorni senza barra delle 15:30. Operazioni della versione 1: 352, di cui 5 uscite alla barra delle 15:59 per asta mancante.

## Versioni provate
Tre, tutte in `varianti.csv` insieme al segnale rimescolato e alle righe di sola informazione. Nessuna versione in più.

## Le condizioni della lettura (versione 1)
| Condizione | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -3,3% contro 14,4% l'anno; discesa -29,2% contro -33,7% | no (rendimento) |
| 2a. Probabilità di battere lo SPY (Sharpe) | 0,00 | no |
| 2b. Probabilità sulla serie differenza, 3 versioni | 0,00 (0,00003) | no |
| 3. Segnale rimescolato, al massimo 5 su 100 | 0 su 100 passano | sì, ma senza significato: la vera è peggio di 99 giri su 100 |

## Esame intero
| | v1 | v2 | v3 |
|---|---|---|---|
| Anni in perdita oltre gli interessi (somma e composto uguali) | 8 (tutti tranne il 2022) | 9 (tutti) | 2 (2018, 2022) |
| t robusto (soglia 3) | -5,07 | -7,22 | 1,42 |
| t con i giorni efficaci al massimo 2264 | -5,02 | -6,42 | 1,28 |
| Probabilità con lo sconto (soglia 0,80) | 0,00 | 0,00 | 0,01 |
| Giorni efficaci contati dall'esame (veri 2264) | 2316 | 2862 | 2792 |

Esame intero: no per tutte e tre. Con i giorni efficaci limitati l'esito non cambia (la probabilità con lo sconto è già calcolata così; quella di battere lo SPY è 0,00, 0,00 e 0,18).

## Risultati per versione
| | Operazioni | L'anno | Discesa | Sharpe (252) | Mesi in guadagno su 100 | Spese in 9 anni | Conto finale da 10.000 $ |
|---|---|---|---|---|---|---|---|
| SPY degli stessi giorni | - | 14,4% | -33,7% | 0,84 | 71 | 0 | 33.525 $ |
| 1 (fissata), UCO o SCO | 352 | -3,3% | -29,2% | -1,05 | 39 | 2.162 $ (2,9% l'anno) | 7.383 $ |
| 2, USO comprato o venduto | 382 (201 acquisti, 181 vendite) | -2,0% | -21,9% | -1,09 | 41 | 2.675 $ (3,4% l'anno) | 8.305 $ |
| 3, SPY più la 1 | 352 | 8,4% | -36,1% | 0,54 | 67 | 3.663 $ | 20.696 $ |

Lo Sharpe della tabella è quello del conto; oltre gli interessi: SPY 0,73, versioni -1,67, -2,14, 0,43. Quota media del conto investita nell'operazione: 99,8%.

## Per anno (guadagno del conto, %)
| Anno | SPY | v1 | v2 | v3 | Contanti | v1 oltre i contanti | v1 operazioni | v1 lordo medio | v1 netto medio | v1 giuste |
|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | 12,0 | -6,2 | -5,5 | 4,7 | 0,3 | -6,5 | 38 | -0,098% | -0,176% | 37% |
| 2017 | 21,7 | -0,6 | -2,0 | 19,9 | 0,9 | -1,5 | 35 | 0,027% | -0,043% | 46% |
| 2018 | -4,6 | -2,1 | -2,4 | -8,3 | 1,9 | -4,0 | 39 | -0,030% | -0,103% | 44% |
| 2019 | 31,2 | -3,6 | -3,3 | 24,0 | 2,1 | -5,6 | 37 | -0,075% | -0,152% | 41% |
| 2020 | 18,3 | -14,0 | -5,6 | 1,4 | 0,4 | -14,4 | 42 | -0,281% | -0,363% | 33% |
| 2021 | 28,7 | -5,1 | -4,4 | 22,1 | 0,0 | -5,2 | 43 | -0,052% | -0,123% | 44% |
| 2022 | -18,2 | 2,2 | 1,3 | -18,1 | 2,0 | 0,2 | 42 | 0,078% | 0,006% | 50% |
| 2023 | 26,2 | -0,0 | 2,1 | 20,0 | 5,2 | -5,2 | 40 | -0,056% | -0,125% | 35% |
| 2024 | 24,9 | 0,5 | 1,9 | 19,4 | 5,1 | -4,6 | 36 | -0,051% | -0,123% | 44% |

Nel verso del segnale, USO da 15:30 alla chiusura fa in media -0,013% (t -0,9; senza il 2020 -0,006%). Il 2020 pesa di più sui fondi a leva, ma anche senza di lui non c'è guadagno.

## Sensibilità alle versioni vicine (solo informazione)
| Variante | L'anno | Discesa |
|---|---|---|
| v2 prestito zero / cinque volte | -1,9% / -2,7% | -21,1% / -25,2% |
| v2 con i soli acquisti (oggi USO non si può vendere allo scoperto) | -0,0% | -9,1% |
| v1 / v2 senza interesse sui contanti | -5,2% / -4,0% | -38,1% / -30,5% |
| v3 con UCO o SCO al 50% | 11,4% | -34,9% |
| v1 nei giovedì e venerdì senza scorte (655 operazioni) | -4,3% | -36,9% |
| solo giovedì / solo venerdì | -1,1% / -1,3% | -17,7% / -20,9% |

Per operazione, nei giovedì e venerdì il lordo medio è -0,01% contro -0,061% del mercoledì: nei giorni della notizia non è andata meglio. Nessuna soglia o orario diverso è stato provato.

## Anomalie e possibili errori
* **Alto**: la versione 3 come scritta oggi non si può aprire su Alpaca: UCO e SCO chiedono un margine del 100%, e con lo SPY al 100% il totale richiesto è 130%. Non cambia l'esito (v3 non è la fissata e non passa neanche al 50%).
* **Alto**: Alpaca segna oggi USO non vendibile allo scoperto: metà della versione 2 non si potrebbe fare. Non cambia l'esito.
* Medio: il legame fra UCO o SCO e USO nella mezz'ora è più debole nel 2020 (correlazione 0,89 su tutto il periodo, 0,96 senza il 2020; pendenza 1,57 e 1,78 invece di circa 2). Il motivo non è stato verificato.
* Medio: l'esame conta più giorni efficaci di quelli veri; il conto limitato è sopra.
* Basso: la regola 201 usa prezzi non rettificati; nel giorno del raggruppamento di USO (fine aprile 2020) e in quello dopo un divieto vero poteva sfuggire. Riguarda solo la versione 2.
* Basso: SCO ha 59 giorni con barre ma senza asta di chiusura; sulle operazioni della versione 1 le uscite di riserva sono 5.
* `stock/README.md` e `stock/INCARICHI.md` sono cambiati sul disco durante il lavoro; ho riguardato le righe nuove in coda e la parte del ricercatore.

## Versioni non previste che proporrei
Nessuna. Girare il verso dopo aver visto il risultato sarebbe adattamento ai dati.

## Domande aperte
Nessuna.

## Non verificato
Esecuzione sul conto demo; prestabilità e margini degli anni passati; testo intero dello studio; tasse di vendita ai valori storici (usati quelli di oggi); le date di eventuali rinvii nei 36 mercoledì senza salto di volume (lasciati dentro, come dicono le regole). Nessuna revisione indipendente.

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md` (17 voci). Le principali: quote intere anche in acquisto; i contanti fermi rendono il tasso dei buoni del Tesoro (senza, la versione 1 va peggio); 0,0043 $ per azione solo sul lato in asta; prestito di un giorno anche sulle vendite chiuse in giornata; versione 3 con la 1 al 100% sopra lo SPY; XLE non scaricato perché nessuna versione lo usa.

## Fatti per la scheda
* Al 1° gennaio 2027 Alpaca segna USO e UCO non vendibili allo scoperto, SCO sì; UCO e SCO chiedono un margine di mantenimento del 100%.
* Nei mercoledì delle settimane senza festa federale fra lunedì e mercoledì (2016-2024) il volume di USO 10:30-11:00 supera quello della mezz'ora prima 361 volte su 397.
* Nelle aste storiche di Alpaca l'ora è scritta a volte con le frazioni di secondo e a volte senza: va letta con il formato ISO8601 generico.
