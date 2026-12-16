# Risultati della prova 233 (GF: il rango di g dentro 5 fasce di b)

## Riepilogo
Cancello 0 passato (A, B, C). Regole chiuse in 0d7da4a (banda per fascia, pesi sull'unione dei lati). Calcolo sul solo sviluppo (29 gennaio 2023 - 29 dicembre 2024). **NON promettente**: A, B, C falliscono il punto 1, 2 e 5.

## Implementazione e varianti
`duecentotrentatreesima.py` (`calcolo`), 3 varianti calcolate + controlli, registro `research/trials/duecentotrentatreesima.csv`. Serie: `risultati_duecentotrentatreesima/settimane_A/B/C/F5/G1.csv.gz`, numeri completi in `risultati.json`. F5 e G1 ricalcolati con i motori (ordini limite) dal 29 gennaio 2023 senza storia prima; controllo del motore veloce contro `cinquantaseiesima.spese_a_limite` registrato.

## Risultati (Sharpe a 52 settimane)
| | A (giorno, N 7) | B (lunedì, N 7) | C (lunedì, N 28) |
|---|---|---|---|
| Sharpe / annuo / discesa | 0,24 / +6,1% / −23,9% | −0,24 / −6,4% / −32,2% | −0,22 / −6,5% / −35,7% |
| 2023 / 2024 (annuo) | +16% / −3% | +10% / −22% | −10% / −3% |
| spese annue, giro medio a settimana | 9,6%, 4,10 | 3,6%, 1,60 | 2,9%, 1,06 |
| base sugli stessi giorni (Sharpe) | G1 1,38 | F5 1,75 | F5 1,75 |
| correlazione F5 / G1 / BTC | −0,17 / −0,18 / 0,27 | −0,23 / −0,20 / 0,22 | −0,22 / −0,11 / 0,19 |

Punti del «promettente»: (1) esame in vigore NON PROMETTENTE per tutte (t robusto 0,34, −0,33, −0,31; probabilità 0,01, 0,00, 0,00; 2024 non positivo); (2) Sharpe sopra la base di 0,10: no; (3) correlazione sotto 0,5 e cancello: sì; (4) sopra il 95° del caso e diretto non migliore: A sì (0,24 contro p95 −0,78, ma il caso è molto negativo per le spese del giro giornaliero), B e C no (p95 0,70 e 1,00; diretto 0,11 e −0,01); (5) compagne: no per tutte.
Caso (200 giri, semi 233+i): percentile della variante A 99,5, B 49,0, C 50,5. Verso diretto: Sharpe −0,66 (A), 0,11 (B), −0,01 (C). Senza le 5 monete che pesano di più: A −0,20, B −0,87, C −1,08 (TRX, SHIB, APE, AVAX, MTL / SHIB, GRT, AVAX, BLUR, APE / SHIB, GRT, GMT, APE, BLUR).
Compagne (F5 + quota GX, quote 90/10, 80/20, 70/30 contro F5 e F5 + 20% Bitcoin, Sharpe 2,44 e discesa −16,0%): la miscela 80/20 con A ha Sharpe 1,83 (F5 1,75) ma resta sotto il riferimento con il Bitcoin; con B 1,74 e con C 1,74 sotto F5.

## Anomalie
Nessuna. Nota: il guadagno di A (long +41%, short −36% l'anno) è piccolo rispetto alle spese (9,6%).

## Domande aperte
Vedi il rapporto alla sessione principale.

## Chiuso prima del calcolo
Letture della 231 e 232; banda e pesi come 0d7da4a; quota e punteggio del cancello sulle liste senza banda; il controllo «a caso» mescola g dentro il giorno tra le monete con segnale e volatilità valida, b fisso; il controllo «senza le 5 monete» toglie le 5 con il contributo lordo (peso per rendimento meno funding) più alto e rifà il calcolo; verso diretto = ordine di g invertito dentro la fascia.
