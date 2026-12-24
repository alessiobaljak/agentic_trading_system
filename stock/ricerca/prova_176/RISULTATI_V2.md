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

[Tabella di prima, senza le società uscite dalla borsa: quella buona è il conto finale in fondo.]

**Definizione di «vincente» scritta all'inizio della giornata**: sviluppo passato (60,3% di giorni, 78,6% di mesi, ogni anno in guadagno); 2025-2026: due anni su due in guadagno e sopra gli interessi, **ma i giorni buoni sono 54,5% contro i 55,3% chiesti: un punto su cinque manca di 0,8 punti**. Criterio del proprietario (più dello SPY con discesa non peggiore): passato nei due
periodi a leva 1 e 1,5; **a leva 2 no** (con 0,01% di scarto per lato il 2025-2026 scende del 19,7%, lo SPY del 18,8%) [corretto dopo la revisione dei conti finali].
**Prezzi in diretta gratuiti** (`iex.py`): con la sola borsa IEX alle 15:45 (99% e 98% dei titoli, scarto mediano 1-1,7 punti base) il modello della 175-176 rende uguale: 18,4% contro 18,7% nel 2025-2026. Non serve un abbonamento.
**Da non dimenticare**: nessun ordine d'asta vero è mai stato fatto; 0,065% di scarto per lato azzera tutto; il 2020 pesa molto; il 2025-2026 è stato letto anche con le versioni sorelle. Attesa per il futuro ben sotto questi numeri (vedi revisione).

## Dopo la revisione (`stock/revisioni/2026-12-24-prova-176-v2.md`: PASS sui numeri; la lettura non passa per 4 notti in guadagno su 487)
* **Società mancanti** (`completo.py`): aggiunte 241 società uscite dalla borsa o rinominate che l'elenco non dava (circa 54 al giorno in più), il 2025-2026 passa da 28,0% a **27,4%** l'anno (t 2,59, stessi mesi buoni): il risultato non dipende da loro. [Stesso periodo dal 10/1/2025; il 2018-2024 è rifatto qui sotto.]
* **Prezzi in diretta gratuiti** (`iex_v2.py`): decidendo con la sola IEX 27,4% contro 29,5%, titoli uguali al 95%.
* **Mercato**: beta con la notte dello SPY 0,13 e 0,51; tolto il mercato 31,4% e 24,6% l'anno (t 8,5 e 2,5).
* **Uscite mancate**: se il 10% delle uscite manca l'asta e si esce dopo, 25,5% e 22,7%; con in più 0,01% di scarto per lato 21,0% e 18,2%.
* **Attesa onesta del revisore a leva 1**: 15-20% l'anno prima dello scarto, 10-15% con 0,01% per lato.
* **Decisione della sessione (24/12)**: nel paper dal 24 dicembre, senza ritocchi, con la lettura in avanti scritta prima (`stock/paper/LETTURA_NOTTE.md`). Demo e leva: decide il proprietario.

## Elenchi completi anche nel 2018-2024 e conto finale (24/12/2026, `completo_sviluppo.py`, `completo_conto.py`, `conto_finale.py`)
Aggiunte 873 società uscite dalla borsa o rinominate (circa 185 al mese, 15% delle posizioni), stessi modelli già salvati, nessuna scelta nuova.

| Leva 1, oltre gli interessi, 2018-2024 | anno | Sharpe | giorni | mesi | discesa |
|---|---|---|---|---|---|
| Elenco di prima | 32,8% | 3,32 | 60,3% | 78,6% | −8,4% |
| Elenco completo | 33,7% (6,5 / 14,9 / 85,0 / 53,8 / 23,5 / 23,5 / 28,5) | 3,29 | **59,5%** | 81,0% | −8,7% |
| Completo, prezzo peggiore fra asta e barra dove distano oltre il 5% (42 posizioni su 88.050) | 33,2% | 3,25 | 59,4% | 81,0% | −8,7% |

* **Un prezzo d'asta sbagliato trovato** (PDCE, 13/3/2020: asta 18,00 $, barra 9,50 $): regalava 2 punti al 2020. Per questo il conto finale usa sempre il prezzo peggiore per noi quando asta e barra distano oltre il 5%.
* Con l'elenco completo anche i **giorni buoni del 2018-2024 scendono appena sotto il 60% chiesto** (59,4-59,5%).

**Conto finale: 10.000 $, azioni intere, interessi compresi, composto, elenchi completi, prezzo peggiore** (fra parentesi con 0,01% di scarto per lato, il caso che consideriamo normale)

| | 2018-2024 | discesa | 10/1/2025 - 11/12/2026 | discesa |
|---|---|---|---|---|
| Leva 1 | 36,4% (30,4%) | −8,3% (−8,6%) | 25,9% (20,5%) | −7,0% (−7,7%) |
| Leva 1,5 | 58,2% (47,7%) | −12,3% (−12,7%) | 40,8% (31,5%) | −13,7% (−14,6%) |
| Leva 2 | 83,5% (67,2%) | −15,5% (−16,1%) | 52,5% (39,1%) | −18,5% (−19,7%) |
| SPY tenuto | 13,5% | −33,8% | 11,9% | −18,8% |

Anno per anno, leva 1 con 0,01% di scarto per lato, contro lo SPY: 2018 0,6 / −5,6; 2019 10,3 / 32,3; 2020 98,5 / 15,7; 2021 56,3 / 31,2; 2022 19,8 / −19,0; 2023 22,4 / 26,0; 2024 26,5 / 25,3; 2025 28,1 / 19,1; 2026 11,5 / 4,0: sempre in guadagno, sopra lo SPY 7 anni su 9.
Con 0,02% per lato il 2018 va in perdita (−3,7%) e il 2025-2026 scende a 15,2%.

**Revisione dei conti finali** (`stock/revisioni/2026-12-24-prova-176-v2-conti-finali.md`): **PASS**, nessun Bloccante. Conti rifatti uguali giorno per giorno; elenco e punteggi rifatti senza sguardo nel futuro. Corretti subito due difetti piccoli (Luckin Coffee sospesa, −43%, contata a zero; la grandezza della posizione PDCE
calcolata sull'asta sbagliata): il 2018-2024 passa da 36,6% a 36,4%. **La definizione di «vincente» scritta stamattina manca nei due periodi per la sola quota di giorni buoni**: 1.048 giorni su 1.761 (ne servivano 1.057) e 54,9% contro 55,3%. Tutto il resto della definizione è passato. Non si ritocca la definizione dopo aver visto i numeri.
**Tasse di vendita arrotondate al centesimo** (domanda 1 del revisore): la documentazione attuale di Alpaca (docs.alpaca.markets, «Regulatory Fees», letta il 24/12/2026 dal motore di ricerca) dice che si sommano e si arrotondano una volta a fine giornata, non per ordine: al massimo 1 centesimo al giorno, trascurabile. Pagine d'aiuto più vecchie dicono per ordine:
da confermare con gli ordini di prova.

**Più giorni buoni in cambio di meno guadagno** (`regolarita.py`: quota fissa del conto nella strategia, resto a interesse, 0,01% di scarto per lato, azioni non intere; non è una scelta, è la misura dello scambio)

| Quota del conto | 2018-2024: anno, giorni, mesi buoni, discesa | 2025-2026 |
|---|---|---|
| 5% | 3,8%, 75%, 95%, −0,4% | 5,4%, 70%, 96%, −0,2% |
| 20% | 8,0%, 62%, 89%, −1,8% | 8,6%, 58%, 92%, −1,9% |
| 50% | 16,9%, 59%, 80%, −4,6% | 15,1%, 55%, 83%, −5,6% |
| 100% | 33,2%, 58%, 79%, −9,0% | 26,3%, 55%, 79%, −11,6% |
| Solo interessi | 2,4% | 4,3% |

Con 10.000 $ e azioni intere le quote piccole non si possono fare (200 $ per titolo a conto pieno): servono 50.000 $ o più.
