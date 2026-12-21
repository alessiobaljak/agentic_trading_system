# Prova 120: miscela a leva delle 20 serie, 28/11/2016 - 31/12/2024 (2036 giorni, seme 120)
**Cosa può sbagliare**: (1) l'elenco è scelto sugli stessi anni che si giudicano (circolare): i pesi inversi alla volatilità battono il caso solo sullo Sharpe, non sul rendimento (controlli sotto); (2) la leva «a volatilità SPY» è di fatto fissa 2: la volatilità della miscela è circa 5% contro 17% dello SPY, il rapporto supera 2 nel 97% dei giorni (V1 quasi uguale a V5); (3) costi d'asta della 13 e della 69 (put calcolate, −44% da sola) non rimisurati; (4) la 19 dentro la giornata e venti strumenti su 1.000 €: non provati con ordini veri; (5) lorda scritta 1 dove non c'è; (6) il 2025-2026 non è pulito.
**Controllo a leva 1**: 20 serie su 20 tornano con ELENCO_PROVE.md (`risultati/controllo_leva1.csv`); le sette della 118 a leva 2 tornano (19,8%, −24,6%).
**Esito**: nessuna delle 6 passa l'esame, solo per l'anno non positivo (2022 per tutte); t robusto 3,4-4,6 e probabilità contro lo SPY 0,89-0,99 sono sopra soglia. Tutte e 6 soddisfano il criterio del proprietario (annuo sopra 14,7% e discesa meno di −33,7%).
| Var | Sharpe | t rob. | Annuo sul conto | Discesa | Prob. SPY (Šidák 6 / 336) | 1.000 € | Leva media | Costo annuo |
|---|---|---|---|---|---|---|---|---|
| V1 inv. vol, 20, leva SPY | 1,49 | 4,55 | 17,1% | −14,2% | 0,99 (0,93 / 0,01) | 3.578 | 1,97 | 0,0% |
| V2 inv. vol, 19 | 1,38 | 4,21 | 16,9% | −15,2% | 0,97 (0,85 / 0,00) | 3.528 | 1,97 | 0,1% |
| V3 uguali, 20 | 1,22 | 3,55 | 21,8% | −22,8% | 0,92 (0,60 / 0,00) | 4.933 | 1,91 | 1,6% |
| V4 uguali, 19 | 1,16 | 3,38 | 21,4% | −23,6% | 0,89 (0,50 / 0,00) | 4.794 | 1,88 | 1,9% |
| V5 inv. vol, 20, leva 2 | 1,52 | 4,64 | 17,4% | −14,2% | 0,99 (0,94 / 0,03) | 3.665 | 2,00 | 0,0% |
| V6 inv. vol, 19, leva 2 | 1,40 | 4,30 | 17,2% | −15,2% | 0,98 (0,87 / 0,00) | 3.611 | 2,00 | 0,1% |
| SPY stessi giorni | 0,73 | - | 14,7% | −33,7% | - | 3.038 | - | - |
Accanto: V1/V2 a leva 1: 9,1% / 9,0% (−7,2% / −7,7%, Sharpe 1,40 / 1,30); V1 senza la 69: 16,5%, −13,7%; sette della 118 a leva 2: 19,8%, −24,6%, Sharpe 1,11. Giorno peggiore −4,2% (V1) / −7,0% (V4); nessun conto sotto zero; leva massima 2.
**Variante migliore**: per Sharpe V5 (1,52) e V1 (1,49, 17,1%); per rendimento V3 (21,8%, discesa −22,8%). Vicine: V1 e V2 quasi uguali (la 13 aggiunge 0,1 di Sharpe); i pesi uguali alzano il rendimento di 4,7 punti e la discesa di 8,6.
**Pesi a caso (1.000, seme 120)**: V1 al 98° percentile sullo Sharpe ma allo 0° sull'annuo (pesi a caso: Sharpe mediano 1,21, annuo 21,6%); V2 99° / 0°; V3 56° / 60°; V4 55° / 58°: nessuna sopra il 95° su entrambi. I pesi inversi alla volatilità danno più Sharpe e meno rendimento; i pesi uguali non valgono più del caso.
**Elenco a caso (1.000 da 97 serie)**: V1 al 98° percentile sullo Sharpe (mediano 0,74) e al 100° sull'annuo: la scelta «Sharpe sopra lo SPY» vale più del caso, ma l'elenco è scelto sugli stessi anni (circolare).
**2025-2026 solo riportato (senza 60 e 62; 85 fuori da dicembre 2026; 488 giorni)**: SPY 0,46 / 11,1% / −18,8%; V1 e V5 0,49 / 8,5% / −10,3%; V2 e V6 0,36 / 7,1%; V3 0,64 / 13,8% / −18,4%; V4 0,53 / 11,7%. Solo V3 e V4 battono lo SPY in rendimento. `riportato_2025_2026.csv`.
**Anomalie**: tetto 25% scattato in 8 ribilanci su 98 (V1); 1 giorno tagliato a lorda 2 (V5); nessun errore di motore o dati visto.
**Scelte di lettura (oltre a AMBIGUITA.md)**: serie 20 = colonna SPY; 55 e 62 entrano al primo ribilancio con 126 giorni di storia (13 e 22, già nate al via, hanno peso pari alla media prima dei 126 giorni); mancanti sporadici = zero (contati); periodo e calendario di V2/V4/V6 uguali a V1; pesi a caso = un vettore Dirichlet fisso per estrazione, rinormalizzato sulle presenti; elenco a caso: 97 serie (89 non salvata); la 88 come nella 118; C1: lunga 1 e lorda 1 nei giorni non fermi (nessun giorno fermo per 60, 62, 64); 2025-2026: miscela rifatta dal 2016 senza 60 e 62 (17 serie a fine 2026).
File: `prova.py`, `motore.py`, `serie.py`, `varianti.csv` (6 + 4 accanto), `verifiche_prova120.py` (6 passati), `risultati/`, `riportato_2025_2026.csv`, `VERIFICA.md`, `AMBIGUITA.md`. Non giudico la credibilità.
