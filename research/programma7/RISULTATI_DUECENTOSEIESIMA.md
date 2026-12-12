# Risultati prova 206 (F5 con il lato venduto ridotto quando Bitcoin è sopra la media dei 100 giorni)

## Riepilogo
Non promettente: A e B falliscono più condizioni (cancello 0 passato; 3 varianti calcolate: F5, A, B). Solo periodo di sviluppo (4 gennaio 2021 - 2024, 208 settimane). Commit di partenza del calcolo: vedi registro; codice non ancora committato.

## La prova come è scritta e scala di tempo
Regole: `research/programma7/DUECENTOSEIESIMA.md`. R = 1 se la chiusura di Bitcoin della domenica è sopra la media delle ultime 100 chiusure (compresa); A: lato venduto x0,5 con R=1; B: lato venduto a zero con R=1. Scala: settimanale (lunedì a lunedì), ordini limite. Letture scelte: `risultati_duecentoseiesima/VERIFICA.md`.

## Implementazione
`research/programma7/duecentoseiesima.py` (motore della 174 via `conta`, come la 186). Non committato.

## Varianti provate
3 (riferimento F5, A, B), nessuna fallita. Registro: `research/trials/duecentoseiesima.csv`.

## Risultati (208 settimane; cancello 0: R=1 nel 56,7% dei lunedì; per anno 67%, 8%, 75%, 77%; cambi di regime l'anno 5, 4, 5, 8)
| | F5 | A | B |
|---|---|---|---|
| composto 4 anni | +982% | +1039% | +641% |
| annuo composto | 81,7% | 84,1% | 65,3% |
| discesa più grande | -26,7% | -26,8% | -60,4% |
| Sharpe 52 sett. | 2,10 | 1,82 | 1,08 |
| 2021 / 2022 / 2023 / 2024 | +217/+37/+34/+88% | +415/+8/+35/+52% | +582/-19/+27/+5% |
| guadagno medio sett. Bitcoin sopra +5% (52) | +0,9% | +4,5% | +8,1% |
| guadagno medio sett. Bitcoin sotto -5% (40) | +2,9% | -1,3% | -5,4% |
| guadagno medio sett. R=1 / R=0 | +1,7% / +0,7% | +1,8% / +0,7% | +1,9% / +0,7% |
| spese l'anno / funding l'anno | 3,1% / -20,4% | 2,6% / -11,4% | 2,1% / -2,5% |
| composto senza la settimana migliore | +812% | +820% | +413% |
| t robusto differenza con F5 | - | 0,17 | 0,17 |
| differenza annua con F5 2021/22/23/24 | - | +198/-29/+2/-35 punti | +365/-55/-7/-82 punti |
| esame in vigore (probabilità) | non promettente (0,56) | non promettente (0,38; t 2,76) | non promettente (0,05; t 1,79; 2022 negativo) |

Condizioni di «promettente» (tutte richieste): A: 1 no (Sharpe -0,27), 2 no (discesa -26,8% contro -26,7%), 3 sì, 4 no (sotto -5% da +2,9% a -1,3%), 5 sì, 6 no. B: 1 no, 2 no, 3 sì, 4 no, 5 no, 6 no.
Condizione 6 letta come: composto senza la settimana migliore sopra quello di F5 (come la 186) E senza la settimana di maggiore differenza, E differenza positiva in almeno 3 anni su 4. A: prima sì (8,20 contro 8,12), seconda no (8,85 contro 11,45), anni 2 su 4.

## Variante migliore e sensibilità
A è la migliore per composto (+1039% contro +982%) ma con Sharpe più basso, e la differenza con F5 viene quasi tutta dal 2021 (+198 punti); togliendo la settimana di maggiore differenza sta sotto F5. B peggiora ovunque tranne i rialzi. Le due varianti vicine (metà e zero) vanno nella stessa direzione: meno lato venduto = più guadagno con Bitcoin sopra +5% e perdita nei ribassi oltre il 5%.

## Anomalie e possibili errori di motore o dati
Nessuna. Il 2022 ha R=1 solo nell'8% dei lunedì (regime quasi sempre ribassista): il filtro lavora quasi solo nel 2021, 2023 e 2024. Controllo: il guadagno medio di F5 con Bitcoin sotto -5% (+2,9%) e sopra +5% (+0,9%) coincide con i numeri citati nelle regole (+2,75% e +0,51%, calcolati sul periodo 2020-2024, quindi leggermente diversi).

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna sull'esecuzione. Le letture scelte stanno in VERIFICA.md (n. 6, la condizione 6, è la più discrezionale; non cambia l'esito perché fallirebbero comunque le condizioni 1, 2 e 4).
