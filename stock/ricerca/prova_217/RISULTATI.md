# Prova 217: il regista delle 12 strategie del paper (29 dicembre 2026, con la commissione per azione)

**Limite (REGOLE.md sezione 1)**: le 12 sono state scelte per il paper da chi conosceva il loro passato. Il confronto con lo SPY e' quindi gonfiato; il confronto piu' pulito e' regista contro 12 sempre accese.

**Correzione (dopo i primi risultati)**: alle serie 13 e 176 mancava la commissione di 0,0043 $ per azione per lato (`stock/README.md`). **I numeri buoni sono questi**; i primi sono in `risultati_senza_commissione/`, superati.

## Riepilogo
**La versione A (fissata) non passa la lettura.** Periodo 2/2/2017 - 31/12/2024, 1991 giorni.

| Condizione (A) | numeri | esito |
|---|---|---|
| 1. criterio del proprietario | 14,15% l'anno contro 14,62% dello SPY; discesa -20,5% contro -33,7% | **falsa** |
| 2. meglio delle 12 sempre accese | 14,15% contro 14,09%; Sharpe 0,95 contro 0,94; discesa -20,5% contro -19,0% | **falsa** (discesa peggiore) |
| 3a. probabilita' di battere lo SPY | 0,746 (serve 0,80) | **falsa** |
| 3b. probabilita' sulla serie differenza | 0,169 | **falsa** |
| 4. esame intero | esame intero: no (t robusto 2,74 sotto 3; 2 anni in perdita: 2018, 2022); probabilita' con sconto 0,994 | **falsa** |
| 5. decisioni rimescolate | tutte vere 1, 2, 3 in 0 giri su 100 | vera, ma vuota (la 3b non riesce in nessun giro) |

Il 2025-2026 non si apre.

## Prima e dopo la commissione
| | l'anno prima / dopo | discesa | Sharpe oltre i contanti | 3a | 3b | esame intero |
|---|---|---|---|---|---|---|
| A | 16,40% / 14,15% | -17,4% / -20,5% | 1,13 / 0,95 | 0,879 / 0,746 | 0,315 / 0,169 | no / no |
| C | 19,45% / 16,73% | -13,4% / -12,4% | 1,38 / 1,12 | 0,975 / 0,894 | 0,533 / 0,372 | passa (2018) / passa (2022) |
| 12 sempre accese, rischio SPY | 15,93% / 14,09% | -17,7% / -19,0% | 1,07 / 0,94 | | | |

## Le versioni e i confronti (dopo)
| | l'anno | discesa | Sharpe | 1 | 2 | 3a | 3b | esame intero |
|---|---|---|---|---|---|---|---|---|
| A (252, rischio SPY) | 14,15% | -20,5% | 0,95 | no | no | 0,746 | 0,169 | no (2018, 2022; t 2,74) |
| B (252, m=1) | 11,68% | -12,2% | 1,11 | no | no | 0,870 | 0,067 | no (2018, 2022) |
| C (63, rischio SPY) | 16,73% | -12,4% | 1,12 | si' | si' | 0,894 | 0,372 | passa (in perdita solo 2022) |
| D (inverso volatilita') | 11,85% | -19,0% | 0,91 | no | no | 0,721 | 0,074 | no (2018, 2022; t 2,76) |
| 12 sempre accese, rischio SPY | 14,09% | -19,0% | 0,94 | | | | | |
| 12 sempre accese, m=1 | 11,93% | -11,4% | 1,13 | | | | | |
| SPY | 14,62% | -33,7% | 0,71 | | | | | |

C non passa la 3b e comunque non puo' prendere il posto di A (REGOLE.md sezione 6).

## La prova come e' scritta, e scala di tempo
`REGOLE.md` (congelato) e `STRATEGIE.md`; letture e correzione in `AMBIGUITA.md`. Giorni di borsa di SPY; decisione a fine mese con dati fino a D-1, quote dal secondo giorno di borsa del mese dopo.

## Implementazione
`commissione.py` (13 e 176), `dati.py`, `motore.py`, `prova.py`, `controllo.py`, `test_prova217.py` (5 test, passano). Codice non salvato in git. Seme 217. Ordine di lancio: controllo, commissione, prova (`controllo` legge le serie 13 e 176 gia' rifatte: la prima volta si lancia dopo `commissione`).

## Varianti provate
4 (A, B, C, D). `varianti.csv`: 4 righe di prima (intatte), 4 righe che le segnano «senza la commissione per azione: superate», 4 nuove. Controlli (non versioni): 100 giri rimescolati, A e C senza una strategia.

## La commissione
Le serie 13 e 176, rifatte senza commissione, coincidono con i file a 1e-16.

| da sole, sul periodo giudicato | l'anno prima | dopo | discesa prima / dopo | commissione, punti l'anno |
|---|---|---|---|---|
| 13 | 7,95% | 1,84% | -9,1% / -16,7% | 5,9 |
| 176 (dal 2/1/2018) | 32,51% | 19,97% | -9,1% / -11,7% | 9,9 |

* Prezzi: 13, 203.600 posizioni, 21.383 con il prezzo dell'asta di chiusura (manca la barra grezza) e 29 con 5 $ (prudente). 176, 88.050 posizioni, 27 senza asta (prezzo delle 15:45), 4 con asta lontana oltre il 15%.
* Le altre dieci: la commissione al prezzo minimo dal 2016 vale SPY 0,24, QQQ 0,45, IEF 0,48, TLT 0,52, GLD 0,42, DBC 4,10, UUP 1,86 punti base; lo scarto gia' nelle serie (almeno 1, 2, 1, 5, 5, 5, 5) la copre. Niente da aggiungere (`risultati/commissione_etf.csv`).

## Risultati
Per anno (%, totale):

| anno | A | B | C | D | uguali SPY | uguali m=1 | SPY | contanti |
|---|---|---|---|---|---|---|---|---|
| 2017 (da febbraio) | 17,8 | 13,5 | 18,0 | 13,3 | 16,3 | 13,2 | 19,5 | 0,9 |
| 2018 | -2,5 | 0,4 | 2,0 | -3,3 | -3,5 | -0,1 | -4,6 | 1,9 |
| 2019 | 21,8 | 15,6 | 22,4 | 20,6 | 21,0 | 16,4 | 31,2 | 2,1 |
| 2020 | 28,9 | 21,5 | 38,5 | 26,6 | 31,2 | 23,1 | 18,3 | 0,4 |
| 2021 | 26,7 | 20,2 | 28,8 | 20,6 | 26,2 | 19,6 | 28,7 | 0,0 |
| 2022 | -14,4 | -6,9 | -4,0 | -11,6 | -13,8 | -7,2 | -18,2 | 2,0 |
| 2023 | 20,3 | 14,8 | 11,8 | 17,0 | 20,5 | 16,1 | 26,2 | 5,2 |
| 2024 | 20,9 | 16,5 | 20,3 | 16,2 | 21,2 | 16,5 | 24,9 | 5,1 |

| | A | B | C | D | uguali SPY | uguali m=1 |
|---|---|---|---|---|---|---|
| cambi l'anno | 10,8 | 10,8 | 25,7 | 10,8 | 0,25 | 0,25 |
| capitale scambiato l'anno (per la leva), volte | 5,2 | 3,0 | 11,2 | 6,4 | 0,75 | 0,51 |
| spese, punti l'anno | 0,26 | 0,15 | 0,56 | 0,32 | 0,04 | 0,03 |
| prestito, punti l'anno | 3,69 | 0,00 | 3,59 | 4,61 | 3,30 | 0,00 |
| contanti medi (negativo = debito) | -54% | 1% | -52% | -67% | -48% | 0% |
| m medio / massimo | 1,57 / 2,53 | 1 / 1 | 1,70 / 7,60 | 1,70 / 2,53 | 1,48 / 1,50 | 1 / 1 |
| mesi (su 95) in cui il tetto ha ridotto m | 80 | 0 | 76 | 95 | 87 | 0 |
| giorni di riduzione giornaliera | 0 | 0 | 0 | 0 | 0 | 0 |
| leva massima (sulle L) | 1,96 | 1,38 | 1,98 | 1,95 | 1,96 | 1,33 |

Versione A, strategia per strategia (tutte le versioni in `risultati/per_strategia.csv`):

| strategia | mesi disponibile | mesi accesa | quota media (w) | contributo, punti l'anno |
|---|---|---|---|---|
| 13 | 85 | 44 | 5,0% | -0,20 |
| 20 | 95 | 86 | 9,5% | 1,53 |
| 35 | 95 | 91 | 11,1% | 2,20 |
| 50 | 95 | 80 | 8,6% | 1,69 |
| 56 | 95 | 81 | 8,6% | 1,61 |
| 60 | 95 | 74 | 7,6% | 1,24 |
| 61 | 95 | 61 | 6,0% | 0,94 |
| 88 | 95 | 83 | 10,3% | 0,81 |
| 96 | 95 | 78 | 8,3% | 1,51 |
| 116 | 95 | 79 | 8,2% | 1,99 |
| 153 | 95 | 81 | 8,5% | 1,72 |
| 176 | 71 | 56 | 7,1% | 2,94 |

**Senza una** (`risultati/senza_una.csv`, `senza_una_C.csv`). A, gia' sotto lo SPY con tutte e 12: resta sotto in quasi tutti i casi; torna sopra senza la 13 (15,83%), la 61 (14,94%) o la 88 (15,31%); senza la 176 scende a 11,74% (discesa -24,4%). C: sotto lo SPY senza la 176 (14,00%, discesa -17,8%) e senza la 35 (14,54%, discesa -18,4%); sopra negli altri dieci casi (16,3% - 19,6%).

Rimescolate: Sharpe sopra quello vero in 21 giri su 100, rendimento sopra in 31; mediane 13,2% e Sharpe 0,85; condizione 1 vera in 19 giri, 2 in 15, 3a in 14, 3b in 0.

Correlazione fra le 12: `risultati/correlazione.csv` (media circa 0,28; le piu' alte 116-153 e 61-153 intorno a 0,9).

## Variante migliore e sensibilita'
C e' la migliore nei numeri (16,73%, discesa -12,4%). Da 252 a 63 giorni il rendimento sale di 2,6 punti; i pesi per volatilita' lo fanno scendere di 2,3. E' una sola finestra vista dopo i risultati: non si puo' scegliere.

## Anomalie, problemi e cose non verificate
* **Alto**: A e C dipendono dalla 176: senza, A fa 11,74% e C 14,00% l'anno contro 14,62% dello SPY.
* **Alto**: le serie 13 e 176 erano senza la commissione per azione (corretto qui); vale la pena controllare chi altro usa quelle serie.
* **Medio**: il tetto del 25% vale sulla quota prima del moltiplicatore: con pochissime accese in C una sola strategia arriva a 1,9 volte il conto (m fino a 7,6). E' come scritto nelle regole.
* **Medio**: il prestito del 6,75% si paga anche per fette ferme senza interessi (fuori mercato o solo di notte): lettura prudente.
* **Medio**: costi di scarto o commissione di alcune serie piu' alti del README (la 96 di piu'): lasciati, a sfavore.
* **Basso**: il file della 50 comincia il 6/1/2011, la scheda dice 9/10/2001; nessun effetto.
* **Non verificato**: le serie sono usate come sono (rifatte e coincidenti solo 13, 60, 61, 116, 176); la leva L e' quella scritta, senza controllare di quanto le posizioni interne scivolino sopra; regole controllate come salvate solo con `git status`; nessun revisore.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi il verdetto.

## Letture scelte
`AMBIGUITA.md`: punti 1-12, la tabella delle 12 serie e la correzione.
