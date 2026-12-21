# Prova 125: CPPI e TIPP con leva, 2016-01-04 / 2024-12-31 (2264 giorni), regole ae91471, letture in AMBIGUITA.md
**Cosa può sbagliare**: il salto notturno oltre il pavimento (nessuna variante lo ha toccato: 0 tocchi); V5 usa una serie già netta con ordini a chiusura (lievemente favorevole); V3 senza rientro dopo il tocco (mai scattato); esecuzione all'apertura nei crolli; SSO dopo il 2024; il confronto SPY qui è senza costi.
SPY tenuto (stessi giorni): annuo +14,6%, discesa -33,7%, Sharpe 0,75, t 2,53. Leva fissa 1,5: +17,5% / -47,8%; leva fissa 2: +19,5% / -57,9% (non varianti). Riportati dalla 118 (periodo dal 28/11/2016, non rifatti): A base 1 Sharpe 1,33, +21,5%; C base 1 1,27, +17,2%; A base 2 1,14, +20,3%; C base 2 1,26, +19,8%.
| V | annuo conto | discesa | Sharpe | t rob. | anni negativi | quota media | giorni a quota zero (bloccati) | criterio proprietario | esame (probabilità vs SPY) | controllo blocchi (rango annuo / discesa) |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 | +13,5% | -19,0% | 0,87 | 2,86 | 2018, 2022 | 0,94 | 0 (0) | no (annuo sotto lo SPY) | no (0,65) | no (0,67 / 0,96) |
| V2 | +16,4% | -23,4% | 0,80 | 2,61 | 2018, 2020, 2022 | 1,38 | 0 (0) | **sì** | no (0,57) | no (0,63 / 1,00) |
| V3 | +9,2% | -16,2% | 0,76 | 2,48 | 2018, 2022 | 0,64 | 0 (0) | no | no (0,52) | no (0,25 / 0,26) |
| V4 | +9,1% | -11,8% | 0,82 | 2,63 | 2018, 2020, 2022 | 0,63 | 0 (0) | no | no (0,60) | no (0,43 / 1,00) |
| V5 | +15,4% | -12,8% | 1,08 | 3,69 | 2018, 2022 | 0,94 | 0 (0) | **sì** | no (0,87; anni negativi) | no (0,55 / 0,995) |
| V6 | +16,1% | -24,5% | 0,80 | 2,55 | 2018, 2020, 2022 | 0,66 | 0 (0) | **sì** | no (0,57) | no (0,47 / 0,99) |
Il pavimento non è mai stato toccato in nessuna variante: nessun blocco; il guadagno dipende dalla quota (V2 1,38). Discesa sempre meno profonda dei mescolati (rango 0,96-1,00 salvo V3), annuo no: l'ordine degli anni conta poco per il rischio, non regala il rendimento.
Esame (Sharpe, t da 3, ogni anno positivo, probabilità 0,80): nessuna passa; V5 ha Sharpe e t sopra, ma 2018 e 2022 negativi. Il controllo non è passato da nessuna (annuo vero sotto il 95° percentile dei mescolati).
**Periodo chiuso** (aperto una volta, V2, `CHIUSO_2025_2026.md`): annuo +3,0%, discesa -18,8%, Sharpe 0,05 contro SPY +10,8% / -18,8%: criterio non passato.
File: `prova.py`, `varianti.csv` (6 + 3 accanto), `verifiche_prova125.py` (7 passati), `risultati/`, `AMBIGUITA.md`, `chiuso_2025_2026.py`. Non committato; credibilità non giudicata.
