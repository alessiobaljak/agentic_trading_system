# Prova 318 — la tendenza a sette giorni pesata per il volume (316 B) come compagna di F5 e di G1

Regole scritte dalla sessione principale il 30 dicembre 2026, **prima di calcolare la miscela**. Si applica la regola del proprietario del 15 dicembre 2026 («una strategia che non è profittevole tutti gli anni non è da buttare [...]»); `research/VAULT.md` ammette la base F5 o G1
quando si prova una compagna.

## Perché proprio questa
La 316 B da sola non passa l'esame (`RISULTATI_TRECENTOSEDICESIMA.md`): tre anni su quattro positivi, il 2024 negativo, t robusto sotto 3. È il caso previsto dalla regola delle compagne. **Detto chiaro**: i risultati della 316 B da sola erano già noti quando si scrive questa pagina; per questo quote e criteri
non si scelgono qui, sono quelli della prova 224, senza modifiche.

## Regole
1. **Serie**: settimane della 316 B come salvate (`risultati_trecentosedicesima/settimane_B.csv.gz`), nessun ritocco, 208 lunedì dal 4 gennaio 2021 al 23 dicembre 2024.
2. **Basi**: F5 (`risultati_duecentocinquantasettesima/base_F5.csv.gz`), F5 con la tendenza (`risultati_duecentottantanovesima/confronto_T1s_F5.csv.gz`), G1 (`risultati_duecentocinquantasettesima/base_G1.csv.gz`), tutte al 300% con lo stop.
3. **Miscela**: 80% base e 20% compagna, riportata ogni lunedì. Accanto, solo da leggere, 70/30.
4. **Criteri**, tutti e cinque, funzione `compagna` della prova 305: Sharpe almeno +0,10 sulla base; discesa non peggiore; non più anni negativi; Sharpe e discesa meglio della base con il 20% di Bitcoin; guadagno di Sharpe sopra il 95° percentile di 1.000 mescolamenti delle settimane.
5. **Esito**: «passa» se i cinque criteri reggono con F5 o con F5 con la tendenza o con G1, detto per ciascuna. Se passa: revisione di backtest-auditor, il calcolo rifatto con i giorni riempiti del 2022 (backlog P72), poi il 2025-2026 una volta sola, e i risultati al proprietario prima di ogni decisione.
6. **Da dire comunque**: con 1.000 USDT il 20% sono 200 USDT su circa 36 posizioni, sotto il minimo di Binance per molte; una miscela così vuole un conto più grande o meno monete.

## Cosa si consegna
`trecentodiciottesima.py`, `RISULTATI_TRECENTODICIOTTESIMA.md`, una riga per base in `research/trials/`. Solo 2021-2024.
