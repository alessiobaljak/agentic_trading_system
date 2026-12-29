# Prova 216: le frazioni pagate in contanti nei raggruppamenti di chi lascia la borsa. Risultati

29 dicembre 2026. Periodo 4 gennaio 2016 - 31 dicembre 2024. Nessun dato dal 2025.

## Riepilogo
**La versione fissata V1 NON passa la lettura** (passa solo il punto 1). **Con 7 casi (meno di 10) la prova non può dire se è fortuna.**

| Condizione (scritta prima) | Numero di V1 | Esito |
|---|---|---|
| 1. rende più dello SPY, discesa non peggiore | 247,59% contro 236,75%; discesa -33,19% contro -33,79% | sì |
| 2a. probabilità che lo Sharpe sia sopra quello dello SPY, almeno 0,80 | 0,534 (Sharpe 0,773 contro 0,747) | no |
| 2b. probabilità della serie differenza, scontata per 2 versioni, almeno 0,80 | 0,698 (senza sconto 0,776; Sharpe 0,19; t 0,72) | no |
| 3. segnale rimescolato: il punto 1 passa al massimo in 5 giri su 100 | passa in 29 giri; 35 giri su 100 rendono almeno quanto V1 | no |

## La prova come è scritta, e scala di tempo
«La versione fissata V1 passa solo se: 1. rende più dello SPY degli stessi giorni e la discesa peggiore non è superiore; 2. le due probabilità di battere lo SPY sono tutte e due almeno 0,80; 3. segnale rimescolato [...] il punto 1 passa al massimo in 5 giri.» Testo intero in `REGOLE.md`. Scala: giornaliera, entrata all'asta di chiusura.

## Implementazione
`scarica.py` (ricerca e documenti SEC) → `filtra.py` (candidati) → `casi.py` (letti a mano, `casi.csv`, 7 dentro e 87 fuori con il motivo, scritto prima dei prezzi) → `prezzi.py` → `universo.py` → `prova.py`. Letture in `AMBIGUITA.md`. Dati in `stock/ricerca/dati/p216/`. Nessun salvataggio in git; il commit delle regole non è stato controllato (l'incarico vieta di leggere la storia).

Controlli fatti: il prezzo di prima del documento combacia con il premio dichiarato in Ashford (2,22 $, +125,2%) ed è sotto il prezzo offerto negli altri casi in cui il documento parla di premio; il legame fra simbolo e società torna in 6 casi su 7 (Reliv non c'è nella tabella, il simbolo è sulla copertina dell'8-K); la somma dei guadagni dei casi torna con la serie giornaliera (640,34 $); un giorno di entrata senza asta leggibile (0,10%).

## Varianti provate
Ufficiali 2: V1 (premio almeno 3%) e V2 (almeno 8%). Informazioni: V1 con 38 $ per operazione, V1 con 100.000 $, lettura opposta su Parker, 100 giri rimescolati. Un primo avvio interrotto da un errore di programma. Registro: `varianti.csv`.

## Risultati contro lo SPY
| Versione | casi | rendimento (SPY 236,75%) | annuo (SPY 12,25%) | discesa (SPY -33,79%) | 2a | 2b | guadagno dei casi | oltre lo SPY |
|---|---|---|---|---|---|---|---|---|
| V1 | 7 | 247,59% | 12,65% | -33,19% | 0,534 | 0,698 | 640 $ | 455 $ |
| V2 | 4 | 249,75% | 12,72% | -33,19% | 0,535 | 0,774 | 506 $ | 528 $ |
| V1 con 38 $ (cifra ipotetica) | 7 | 238,55% | | -33,44% | 0,513 | 0,489 | 374 $ | 189 $ |
| V1 con 100.000 $ | 7 | 238,76% | | -33,73% | 0,511 | 0,539 | 2.331 $ | 720 $ |
| V1, Parker solo dal DEF 14A | 7 | 250,20% | | -33,19% | 0,541 | 0,779 | 708 $ | 390 $ |

Casi per anno: V1 2019: 2, 2020: 2, 2023: 1, 2024: 2 (2016-2018, 2021, 2022: nessuno). V2 2019: 2, 2020: 1, 2023: 1.

### Esame intero (oltre i contanti)
V1: t robusto 2,57 (con 65 ritardi 3,09), anni negativi 2018 e 2022 (negativi anche per lo SPY), probabilità 0,994 (0,989 con lo sconto): **non passa** (t sotto 3, anni negativi). V2: t 2,58, stessi motivi. Questi numeri sono quasi per intero lo SPY.

| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 13,00% | 21,75% | -4,96% | 31,53% | 21,67% | 28,43% | -18,18% | 26,13% | 25,35% |
| V2 | 13,00% | 21,75% | -4,96% | 31,53% | 22,22% | 28,60% | -18,18% | 26,13% | 25,38% |
| SPY | 13,00% | 21,75% | -4,96% | 31,14% | 18,45% | 28,60% | -18,18% | 26,18% | 24,89% |

### Guadagno per caso (V1, conto 10.000 $)
| Titolo | entrata | prezzo | azioni | premio | guadagno | SPY stessi giorni | oltre lo SPY |
|---|---|---|---|---|---|---|---|
| Dynasil | 02/05/2019 | 1,05 | 952 | 9,5% | 94 $ | 9 $ | 85 $ |
| Parker | 11/09/2019 | 18,98 | 52 (poi 4) | 58% | -23 $ | -146 $ | 123 $ |
| Westell | 13/07/2020 | 1,06 | 943 | 40% | 392 $ | 108 $ | 284 $ |
| Reliv | 19/10/2020 | 3,57 | 280 | 5,0% | 49 $ | 113 $ | -64 $ |
| Safeguard | 06/10/2023 | 1,11 | 49 | 49% | 43 $ (17 $ di dividendo) | 8 $ | 35 $ |
| Ashford | 02/04/2024 | 4,75 | 210 | 5,3% | 52 $ | 31 $ | 21 $ |
| Psychemedics | 15/08/2024 | 2,27 | 440 | 3,5% | 33 $ | 63 $ | -30 $ |

## Variante migliore e sensibilità
V2 (annuo 12,72%), di pochissimo su V1 (12,65%); nessuna passa. **Un solo caso, Westell, fa 284 dei 455 $ oltre lo SPY di V1.** In media circa 0,4 punti l'anno sopra lo SPY.

## Problemi e anomalie
**Bloccanti:** nessuno trovato da chi ha calcolato.

**Alti:**
1. **Pagamento non garantito a chi compra tramite un intermediario.** I sette documenti non dicono che non paga, ma Safeguard tratta ogni banca o intermediario come un solo intestatario, Reliv scrive che chi non sposta le azioni a proprio nome può non essere pagato, e gli altri avvertono che gli intermediari possono avere procedure diverse. Il calcolo suppone il pagamento in tutti i casi.
2. **L'universo dei titoli a caso manca di società uscite dalla borsa**: nessuno dei sette casi è nell'elenco di Alpaca (`dati/titoli_alpaca.csv`). Il numero 29 del punto 3 non è esatto, probabilmente sfavorevole alla strategia; i punti 2a e 2b non ne dipendono. Lo stesso elenco comune può pesare su altre prove che lo usano: da guardare a parte.
3. **Elenco dei casi non dimostrato completo.** «fractional» e «cash» non sono stati scaricati per intero; la scelta dei candidati è fatta con modelli di testo, poi lettura a estratti. Il controllo con sei frasi in più non ha trovato altri casi, ma usa gli stessi modelli.

Medi: Parker dipende dalla lettura scelta (soglia cambiata dopo il segnale); Parker esce dal listino il 29/1/2020 e le barre finiscono il 7/2/2020 (l'ultimo valore pesa solo sulle 4 azioni, pagate a 30 $). Nella serie con conto fisso il guadagno in dollari entra come percentuale di 10.000 $ e poi si compone con lo SPY: per questo la differenza finale in punti (10,8) è più grande di 455 $ su 10.000.

## Cosa non è verificato
Che Alpaca paghi le frazioni (va chiesto); la spesa vera dell'intermediario (38 $ è ipotetica); le date di efficacia di Safeguard e Ashford (presa quella scritta, senza l'ora); il dividendo di Safeguard a chi è stato liquidato; la lettura indipendente dei documenti; la capacità di comprare all'asta fino a circa 950 azioni di titoli poco scambiati senza muovere il prezzo.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
1. Alpaca paga il contante a chi ha meno della soglia, o somma i conti dei clienti?
2. L'elenco dei titoli di Alpaca senza molte società uscite dalla borsa va controllato per le altre prove che lo usano?

## Letture delle regole scelte
Elenco completo con l'ora in `AMBIGUITA.md` (punti 1-21).

## Correzione della sessione principale (29 dicembre 2026)
La colonna «annuo» (12,65%, 12,72%, SPY 12,25%) è la somma dei rendimenti giornalieri **oltre i contanti** divisa per gli anni, non il rendimento composto. Il rendimento composto, dai totali della
tabella su nove anni, è 14,8% l'anno per V1, 14,9% per V2 e 14,4% per lo SPY. L'esito non cambia.
L'elenco `titoli_alpaca.csv` senza molte società uscite è un difetto già noto; per le prove nuove c'è `simboli_noti()` in `ricerca/simboli.py`.
