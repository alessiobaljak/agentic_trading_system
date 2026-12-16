# Prova 75 risultati (16 dicembre 2026): SPY secondo la direzione dei tassi della Fed, 2016-2024 oltre i contanti. NON PROMETTENTE
Regole `REGOLE.md` (commit 36342fc), letture in `VERIFICA.md`, codice `prova.py` (non committato), 8 test `test_prova075_regole.py` passati. Registro `varianti.csv`: 6 varianti, 0 fallite. Dati: FRED DFF/DTB3/DGS10 e IEF fino al 31/12/2024 (periodo chiuso non letto). Prima decisione comune: 31/8/2007. Dimensionamento: quote obiettivo giornaliere, costi 0,07% per lato sul valore scambiato.
Esame: `esame.py` con `contanti=`, sconto N=8 (accanto N=6 e N=75), t robusto da 3, battere lo SPY (probabilita' 0,80 oppure Sharpe sopra e discesa 8 punti meno), anni tutti positivi, battere il placebo (V6). **Nessuna variante passa.**
| var | cambi tot. | Sharpe | annuo oltre / conto | discesa | t | p N=8 (6/75) | p batte SPY | p batte placebo | anni non positivi |
|---|---|---|---|---|---|---|---|---|---|
| SPY | - | 0,73 | 12,2% / 14,4% | -34% | - | - | - | - | - |
| 1 base L=126 | 6 | 0,55 | 6,7% / 8,8% | -34% | 1,84 | 0,91 (0,91/0,87) | 0,27 | 0,58 | 2018 2022 2023 |
| 2 L=63 | 8 | 0,66 | 8,7% / 10,8% | -34% | 2,20 | 0,95 (0,95/0,93) | 0,40 | 0,70 | 2022 |
| 3 quote+leva | 11 | 0,61 | 10,6% / 12,8% | -48% | 2,01 | 0,93 (0,94/0,90) | 0,34 | 0,65 | 2018 2022 |
| 4 IEF | 6 | 0,50 | 6,4% / 8,5% | -34% | 1,67 | 0,88 (0,89/0,84) | 0,22 | 0,53 | 2018 2022 2023 |
| 5 tre orizzonti | 14 | 0,57 | 6,8% / 9,0% | -34% | 1,89 | 0,92 (0,92/0,88) | 0,30 | 0,60 | 2022 |
| 6 placebo | 6 | 0,48 | 4,9% / 6,9% | -25% | 1,62 | 0,87 | controllo | - | 2019 2022 2024 |
Migliore: **variante 2 (L=63)**: Sharpe 0,66 contro 0,73 dello SPY, 3,5 punti l'anno sotto lo SPY, t robusto 2,20, probabilita' di battere lo SPY 0,40, solo il 2022 negativo (-4,3% oltre i contanti contro -18,2% dello SPY; la lettura larga lo ammetterebbe). Falliscono comunque t, SPY e placebo.
Anni (oltre i contanti, variante 1 / 2 / 3 / SPY): 2018 0,0% / +0,3% / -0,4% / -4,6%; 2022 -4,3% / -4,3% / -16,1% / -18,2%; 2023 0,0% / +4,2% / +9,8% / +26,2%. Fuori mercato: tutto il 2018 e il 2023 nella 1 (quote ferme a contanti: rendimento oltre i contanti 0 per costruzione). Il 2018 fuori mercato salva solo -4,6 punti, il 2023 ne costa 26.
Cambi: 0,7-1,6 l'anno, tenuta media 377 giorni (1), 281 (2); guadagno medio per cambio contro lo SPY -9% (1), -4% (2), -2% (3), -3% (5): ogni cambio in media costa. Quota di giorni sotto il 100% nello SPY: 56% (1), 45% (2), 43% (3), 69% (5).
Colonna 2008-2015 (variante 1): Sharpe 0,38 contro 0,38 dello SPY, discesa -53% contro -53%: la regola non evita il 2008 (la Fed taglia gia' da settembre 2007). Placebo 2008-2015: Sharpe 0,41 (meglio della base).
Sensibilita' (variante 1, non giudicata, `risultati/sensibilita.csv`): L=84 Sharpe 0,66, t 2,21, anni 2022 e 2023 negativi; L=168 Sharpe 0,60, t 1,98, anni 2018 2022 2023. Vicine alla 2: il risultato non e' un picco isolato, ma resta sotto lo SPY.
Lettura larga degli anni negativi (accanto, non decide): tutte le varianti 2, 3, 5 passerebbero «perde meno dello SPY», la 1 e la 4 no (2023); non cambia l'esito: restano t, SPY e placebo.
**Esito: non promettente.** Lezione: i tassi in rialzo ti tengono fuori dal 2022 (e dal 2018), ma anche dal 2023 e da lunghi tratti rialzisti; il placebo sfasato di un anno rende quasi quanto la regola (0,48 contro 0,55): l'effetto e' piu' vicino alla media del periodo che a un segnale.
