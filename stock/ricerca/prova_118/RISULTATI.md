# Prova 118: gestione (leva, stop sul conto, volatilità, presa di profitto) sopra le serie promosse, 2016-11-28 / 2024-12-31 (2036 giorni)
**Correzione di contabilità del 21/12 decisa dalla sessione principale**: i contanti si contano UNA VOLTA SOLA (la prima lettura «L × (serie + contanti)» li doppiava a leva 2). Formule: gamba oltre i contanti (13, 88): conto = contanti + L × (serie oltre i contanti), senza debito; parti lunghe (20, 50, 56, 96, 116): L × rendimento − debito 6,75%/360 sulla parte lunga oltre il 100% (uguale a (L−1) per le parti investite al 100%); contanti di 96 e 116 una volta sola sulla parte non investita. Numeri della prima lettura: `risultati/lettura_1/` (es. base 1 A: 21,5% l'anno, Sharpe 1,33; 1B 20,0%; 1C 17,2%; 2A 20,3%; 2C 19,8%).
**Cosa può sbagliare**: (1) debito della 88 posto a zero (il suo costo è il tasso dei contanti); (2) lettura prudente (debito su L−1) dà base 1 A 13,4% (in `risultati.json`); (3) costi d'asta non rimisurati (×1,5: base 1 A 17,9%); (4) base 2 a pesi uguali senza costi di ribilanciamento, esposizione delle parti senza posizioni approssimata; (5) ordini piccoli su un conto di 1.000 € con quantità doppie: solo un limite; (6) 2025-2026 non provato.
**Controllo delle basi a leva 1**: coincidono tutte con ELENCO_PROVE (13 1,17 / 10,5%; 20 0,91 / 9,9%; 50 0,74 / 10,3%; 56 0,74 / 12,3%; 88 1,00 / 4,4%; 96 0,91 / 12,4%; 116 0,79 / 14,1%; SPY 0,73 / 14,4%): `risultati/controllo_basi_leva1.csv`.
**Esito**: nessuna delle 8 passa l'esame, solo per gli anni non positivi (t robusto 3,2-3,7 e probabilità contro lo SPY 0,83-0,93 sono sopra soglia); tutte e 8 soddisfano la regola del proprietario (sopra 14,7%, discesa meno di −33,7%). Nessun conto sotto zero, giorno peggiore −6,4%, leva massima 2.
| Variante | Sharpe | t | Anni non positivi | Annuo sul conto | Discesa |
|---|---|---|---|---|---|
| Base 1 (la 13) leva 1 | 1,17 | 3,52 | 2019, 2023 | 10,5% | −9,1% |
| 1A leva 2 | 1,17 | 3,52 | 2019, 2023 | 18,9% | −17,7% |
| 1B stop 10% | 1,21 | 3,34 | 2019, 2023 | 16,8% | −14,0% |
| 1C volatilità 15% | 1,09 | 3,48 | 2019, 2023 | 14,9% | −13,3% |
| 1D C + presa di profitto | 1,09 | 3,51 | 2019, 2023 | 14,8% | −13,3% |
| Base 2 (sette) leva 1 | 1,10 | 3,36 | 2022 | 10,9% | −12,3% |
| 2A / 2B | 1,11 / 1,05 | 3,41 / 3,20 | 2022 / 2022 | 19,8% / 14,8% | −24,6% / −17,5% |
| 2C / 2D | 1,23 / 1,21 | 3,74 / 3,68 | 2016, 2022 | 19,4% / 19,0% | −18,8% / −18,8% |
| **Solo riportato: senza la 13** (sei parti) leva 1 / A / C | 0,97 / 0,93 / 1,08 | 2,95 / 2,85 / 3,31 | 2022 / 2022 / 2016, 2022 | 10,9% / 18,6% / 17,9% | −15,5% / −30,3% / −18,9% |
| SPY stessi giorni | 0,73 | - | - | 14,7% | −33,7% |
**Controlli**: C a caso (seme 118) batte la C vera sulla base 1 (1,18 e 18,4% contro 1,09 e 14,9%; A con leva media 1,85: 1,17, 17,6%); sulla base 2 no (C 1,23 contro 1,08 a caso e 1,14). D: 3 scatti nel 2021 (base 1), 1 nel 2024 (base 2): quasi uguale a C. Senza la 13: probabilità contro lo SPY 0,77 / 0,73 / 0,86 (senza la 13 non passa lo 0,80 a leva 1 e con A), regola del proprietario: leva 1 no, A e C sì (solo letture).
**Anomalie**: la 116 ha il prestito al 3% dentro la serie (non 6,75% come dice REGOLE.md): tolto e rimesso al 6,75%; base 2: 55 giorni con lorda sopra 1, leva tagliata a 2/lorda in 43 (A), 22 (B), 23 (C, D) giorni; il commit ff1fac3 delle regole non verificato (git log bloccato).
**Varianti non previste che proporrei (non eseguite)**: nessuna.
**Domande aperte**: nessuna dopo le risposte della sessione principale (contanti una volta, prestito 116, ordini piccoli come limite).
File: `prova.py`, `varianti.csv` (8 righe prima lettura + 8 «_corretta» + 3 «senza13», in sola aggiunta), `risultati/` (riepilogo.csv, risultati.json, serie_*.csv, lettura_1/), `VERIFICA.md`, `verifiche_prova118.py` (4 passati).
## 2025-2026, solo riportato (2 gen 2025 - 11 dic 2026, 488 giorni; non entra nell'esame, non è una prova pulita: periodo già aperto per le basi)
Stesso codice corretto (`riportato.py`), serie salvate del periodo chiuso, contanti di `chiuso_g1.py`; 96: giorni fuori = serie uguale ai contanti. Controllo: SPY 0,46 / 2025 +17,7% / 2026 +4,2% torna; la 13 a leva 1 torna (1,04, 23,5%). File: `risultati/riportato_2025_2026.csv`.
| Riga | Sharpe | Annuo sul conto | Discesa | 2025 | 2026 |
|---|---|---|---|---|---|
| SPY | 0,46 | 11,1% | −18,8% | +17,7% | +4,2% |
| Base 1 leva 1 / A / B / C | 1,04 / 1,04 / 0,76 / 1,63 | 23,5 / 41,8 / 21,4 / 34,3% | −10,7 / −21,4 / −16,7 / −9,3% | +20,1 / +36,3 / +21,9 / +42,2% | +25,2 / +44,4 / +19,5 / +24,6% |
| Base 2 leva 1 / A / C | 0,98 / 1,04 / 0,88 | 13,3 / 24,0 / 17,5% | −7,3 / −14,7 / −12,0% | +18,1 / +34,6 / +28,2% | +7,9 / +12,8 / +6,7% |
| Senza la 13 leva 1 / A / C | 0,81 / 0,84 / 0,59 | 11,6 / 19,3 / 12,5% | −7,4 / −14,7 / −12,7% | +17,6 / +32,4 / +23,1% | +5,2 / +6,3 / +2,0% |

Scelte minori: deviazione standard con n−1; primo giorno senza costo di cambio; giorni di calendario del debito = giorni dal giorno di borsa prima; esposizioni delle parti senza posizioni = 1 nei giorni con rendimento diverso da zero; senza la 13 sugli stessi giorni (dal 28/11/2016).
