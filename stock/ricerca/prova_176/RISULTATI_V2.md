# Prova 176, versione V2: il modello su tutti i 1.500 titoli (24/12/2026)
**Cosa fa**: ogni giorno alle 15:45 di New York ordina 1.500 azioni americane con un modello allenato solo sugli anni passati; compra le 25 migliori e vende allo scoperto le 25 peggiori **all'asta di chiusura**, e chiude tutto **all'asta d'apertura** del giorno dopo. Di giorno non ha niente in mano. Soli corti facili da prendere in prestito, nessun corto sui
titoli scesi oltre il 7%. Rendimenti oltre gli interessi, leva 1, aste ufficiali.

| | 2018-2024 | 2025 - 10/12/2026 |
|---|---|---|
| Rendimento annuo | 32,8% (10,0 / 14,9 / 90,0 / 46,2 / 23,7 / 13,4 / 31,0) | **29,8% (33,1 e 24,6)** |
| Sharpe, t | 3,32, 8,8 | 2,02, 2,8 |
| Giorni, settimane, mesi buoni | 60,3%, 68,9%, 78,6% | 54,5%, 60,8%, 83,3% |
| Discesa peggiore, notte peggiore | −8,4%, −5,1% | −10,8%, −4,2% |
| +0,01 / +0,02 / +0,05% di scarto per lato | 27,8 / 22,7 / 7,6% | 24,8 / 19,8 / 4,7% |

**Sul conto da 10.000 $, azioni intere, interessi compresi (composto)**

| | 2018-2024 | discesa | 2025-2026 | discesa |
|---|---|---|---|---|
| Leva 1 | 35,7% l'anno | −7,7% | 28,3% | −6,8% |
| Leva 1,5 | 56,8% | −11,7% | 44,3% | −12,7% |
| Leva 2 | 81,7% | −15,2% | 59,8% | −17,7% |
| SPY tenuto | 13,5% | −33,8% | 11,3% | −18,8% |

**Definizione di «vincente» scritta all'inizio della giornata**: sviluppo passato (60,3% di giorni, 78,6% di mesi, ogni anno in guadagno); 2025-2026: due anni su due in guadagno e sopra gli interessi, **ma i giorni buoni sono 54,5% contro i 55,3% chiesti: un punto su cinque manca di 0,8 punti**. Criterio del proprietario (più dello SPY con discesa non peggiore): passato nei due
periodi, anche a leva 2 con 10.000 $.
**Prezzi in diretta gratuiti** (`iex.py`): con la sola borsa IEX alle 15:45 (99% e 98% dei titoli, scarto mediano 1-1,7 punti base) il modello della 175-176 rende uguale: 18,4% contro 18,7% nel 2025-2026. Non serve un abbonamento.
**Da non dimenticare**: nessun ordine d'asta vero è mai stato fatto; 0,065% di scarto per lato azzera tutto; il 2020 pesa molto; il 2025-2026 è stato letto anche con le versioni sorelle. Attesa per il futuro ben sotto questi numeri (vedi revisione).
