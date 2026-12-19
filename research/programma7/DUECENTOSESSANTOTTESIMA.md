# Prova 268 (FXC): il funding fra Binance e Bybit come compagna di F5 e G1 (la regola delle compagne)

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
La prova 264 (A e B, il funding fra Binance e Bybit preso senza rischio di prezzo) ha Sharpe 3,7, discesa sotto l'8% e l'esame sopra le soglie
(probabilità 0,97 e 0,98), ma un anno negativo (2023: −3,2% e −1,4%), quindi «no» per le sue regole. Il proprietario, 15 dicembre 2026 (la regola
delle compagne, `docs/decisioni_del_proprietario.md`): «una strategia che non è profittevole tutti gli anni non è da buttare se per gli anni che
perde abbiamo un'altra strategia che vince». La sua correlazione con F5 è 0,10: è la candidata giusta per quella regola.

## Le regole
Quelle della prova 224 (`research/programma7/DUECENTOVENTIQUATTRESIMA.md`) **così come sono scritte**, senza cambiare niente: le basi F5 e G1 e i
loro riferimenti con il 20% di Bitcoin dei file che usa la 224, la miscela 80% base + 20% candidata ribilanciata ogni lunedì (70/30 solo come
sensibilità), i cinque criteri sul 2021-2024 (criterio 5 con 200 giri e seme 224), per le candidate 264 A e 264 B
(`risultati_duecentosessantaquattresima/settimane_A.csv.gz` e `settimane_B.csv.gz`). Il codice riusa quello della 224.
Si scrive anche, per capire: la miscela 50/50, e cosa dice il criterio 5 quando il vantaggio della candidata viene dalla correlazione bassa e non
dal momento in cui guadagna (il caso mescola le settimane e la correlazione resta bassa anche nel caso).

## Il periodo chiuso
La 264 è una prova dalla 184: il 2025-2026 è chiuso e qui non si apre (regola della 224: «passano la scelta, conferma da fare»; l'apertura dopo
aver mostrato i risultati al proprietario e dopo la revisione di backtest-auditor).

## Cosa si consegna
`research/programma7/duecentosessantottesima.py`, `RISULTATI_DUECENTOSESSANTOTTESIMA.md`, `risultati_duecentosessantottesima/` con le serie
`miscela_<base>_<candidata>.csv.gz` (nome `miscela_`: miscele di serie già nel conto). Conto delle prove: nessuna variante nuova.
