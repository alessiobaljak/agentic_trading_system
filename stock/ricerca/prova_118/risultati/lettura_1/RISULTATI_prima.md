# Prova 118: gestione (leva, stop sul conto, volatilità, presa di profitto) sopra le serie promosse, 2016-11-28 / 2024-12-31 (2036 giorni)
**Cosa può sbagliare**: (1) i contanti: la regola dà L × (serie + contanti), così a leva 2 i contanti rendono doppio; con i contanti una volta sola la base 1 A fa 18,9% (non 21,5%) e 2019 e 2023 negativi (sotto); (2) il debito sulla parte lunga è solo sopra il 100%, la lettura prudente (L−1) taglia quasi tutto (base 1 A: Sharpe 0,83, 13,4%); (3) costi d'asta non rimisurati (con ×1,5: base 1 A 20,5%); (4) base 2: pesi uguali senza costi di ribilanciamento, esposizione delle parti senza posizioni approssimata; (5) 2016-2024 stessi giorni delle basi, 2025-2026 non provato.
**Controllo delle basi a leva 1**: coincidono tutte con ELENCO_PROVE (13: 1,17 / 10,5%; 20: 0,91 / 9,9%; 50: 0,74 / 10,3%; 56: 0,74 / 12,3%; 88: 1,00 / 4,4%; 96: 0,91 / 12,4%; 116: 0,79 / 14,1%; SPY 0,73 / 14,4% / −33,7%): `risultati/controllo_basi_leva1.csv`.
Tutte le 8 varianti: **non passano l'esame, solo per gli anni** (t robusto 3,2-4,1 e probabilità contro lo SPY 0,84-0,97 sono sopra soglia); **tutte e 8 soddisfano la regola del proprietario** (sopra 14,7% e discesa meno di −33,7%). Nessun conto sotto zero, nessuna chiusura forzata (giorno peggiore −6,4%), leva massima 2.
| Variante | Sharpe oltre contanti | t | Anni non positivi (oltre contanti) | Annuo sul conto | Discesa | 1.000 € diventano |
|---|---|---|---|---|---|---|
| Base 1 (la 13) senza gestione | 1,17 | 3,52 | 2019, 2023 | 10,5% | −9,1% | 2.238 |
| 1A leva 2 fissa | 1,33 | 4,01 | 2023 | 21,5% | −17,7% | 4.820 |
| 1B leva 2 con stop 10% | 1,43 | 3,98 | 2023 | 20,0% | −14,0% | 4.375 |
| 1C volatilità 15% | 1,27 | 4,04 | 2023 | 17,2% | −13,2% | 3.597 |
| 1D C + presa di profitto | 1,26 | 4,08 | 2023 | 17,1% | −13,2% | 3.575 |
| Base 2 (sette) senza gestione | 1,10 | 3,36 | 2022 | 10,9% | −12,3% | 2.304 |
| 2A leva 2 fissa | 1,14 | 3,49 | 2022 | 20,3% | −24,4% | 4.455 |
| 2B stop 10% | 1,06 | 3,23 | 2022 | 14,9% | −17,5% | 3.073 |
| 2C volatilità 15% | 1,26 | 3,82 | 2016, 2022 | 19,8% | −18,8% | 4.304 |
| 2D C + presa di profitto | 1,23 | 3,76 | 2016, 2022 | 19,4% | −18,8% | 4.176 |
| SPY stessi giorni | 0,73 | - | - | 14,7% | −33,7% | 3.038 |
**Migliore e vicine**: per Sharpe 1B (1,43; ma l'unico episodio di stop dura 443 giorni a leva 1), per rendimento 1A; nessuna è stata scelta per questo, sono 8 varianti scritte. Il controllo a caso batte la C vera sulla base 1 (σ a caso: Sharpe 1,34, 20,7%, contro 1,27, 17,2%; A con leva 1,85: 1,32, 19,8%): la leva per volatilità non vale più della leva media; sulla base 2 invece sì (1,25 contro 1,10 a caso e 1,16 con leva media). D: 3 scatti nel 2021 sulla base 1, 1 nel 2024 sulla base 2: il risultato è quasi uguale a C.
**Anomalie**: la 116 ha il prestito al 3% dentro la serie (non 6,75% come dice REGOLE.md); la 88 sul conto è la colonna `V3_sul_conto`. Base 2: 0 giorni mancanti, 55 giorni con lorda >1, tagliati dal limite di 2: 43 (A), 22 (B), 23 (C e D).
**Anni della 13 rifatta** (oltre contanti, somma): 2019 −0,9%, 2023 −3,3% (come la 117; ELENCO li dà positivi sul conto: +1,1% e +1,7%, ma sono sul conto con i contanti dentro).
**Varianti non previste che proporrei (non eseguite)**: leva fissa 1,5 sulla base 1; stop con soglia diversa; nessuna eseguita.
**Domande aperte**: (1) i contanti con la leva si contano doppi (come scritto) o una volta sola? cambia 2,6 punti l'anno sulla base 1 A e fa risultare 2019 negativo; (2) il prestito è davvero 3% nella serie della 116?; (3) con quantità doppie un conto di 1.000 € ha ordini troppo piccoli per titoli costosi (non provato).
File: `prova.py`, `varianti.csv` (8 righe), `risultati/` (riepilogo.csv, risultati.json con letture e controlli, serie_*.csv, scatti_D.csv, episodi_stop_B.csv), `VERIFICA.md`, `verifiche_prova118.py` (4 passati).
Scelte minori: deviazione standard con n−1; primo giorno senza costo di cambio; giorni di calendario del debito = giorni dal giorno di borsa prima; lunga/lorda della 13 = 0/1, delle parti senza posizioni = 1 nei giorni con rendimento diverso da zero; esame con `contanti=`, SPY da `dati/SPY.csv` Adj Close; commit delle regole ff1fac3 non verificato da me (git log bloccato dall'hook); le letture accanto (contanti una volta, debito prudente) usano la stessa leva della variante.
