# Misura 211: gli scambi con lo sconto sopra il gruppo del secondo demo (28/12/2026, 14:23 UTC, prima del calcolo; l'ora 15:00 scritta all'inizio era sbagliata, corretta dopo)
**È una misura, non una prova**: usa le operazioni già calcolate della 210 (versione V0) e la serie già calcolata del gruppo 20, 50, 88 e 96 a leva 2 (`revisioni/capitale_20261228/conti.py`), scelto dopo averlo visto. Non può promuovere niente. 2025-2026 non aperto.

**Domanda.** La 210 rende di più dello SPY ma scende di più solo perché nel marzo 2020 tolse soldi a uno SPY già in caduta per metterli in McKesson. Se i soldi vengono dal gruppo del demo, che scende meno, l'obiettivo del proprietario (più dello SPY, discesa non peggiore) è rispettato?

**Conto.** Nei giorni di ogni offerta la quota impegnata (colonna `quota_del_conto` della V0) esce dal gruppo e rende quanto l'offerta; il resto resta nel gruppo. Fuori dalle offerte, solo gruppo. Rendimento del giorno = (1 − q) × gruppo + [V0 − (1 − q) × SPY]. Periodo 2016-2024.
**Accanto**: gruppo da solo; SPY; V0; senza McKesson; senza Ecolab e Lockheed.
**Limite**: le quote sono quelle del conto della 210, non rifatte sul conto del gruppo.
