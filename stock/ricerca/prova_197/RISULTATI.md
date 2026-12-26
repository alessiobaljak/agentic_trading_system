# Prova 197: la notte con 10 titoli per lato e le spese vere (26/12/2026). **La versione fissata non passa: 6 condizioni su 7**
Regole: `REGOLE.md`, pubblicate prima del calcolo (953957d2). 30.000 $, azioni intere, leva 1, 0,0043 $ per azione per lato, 0,01% di scarto. Codice `prova.py`, 2 test (con 25 per lato rifà la 194).

| | 2018-2024 l'anno | discesa | 2025-2026 l'anno | discesa | senza 2020-2021 |
|---|---|---|---|---|---|
| SPY | 13,5% | −33,8% | 11,9% | −18,8% | 9,9% |
| 176, 25 per lato | 19,3% | −10,2% | 12,5% | −11,5% | 5,4% |
| **V0, 10 per lato** | **37,9%** | **−12,4%** | **23,2%** | **−16,2%** | **15,6%** |
| V1, 10 per lato, tolta la commissione dal punteggio | 39,2% | −8,6% | 27,7% | −11,5% | 19,3% |
| V2, 15 per lato | 26,7% | −10,6% | 17,0% | −12,8% | 8,4% |
| V3, 5 per lato | 60,9% | −15,9% | 36,8% | −18,8% | 27,1% |

## Le condizioni
| | V0 (fissata) | V1 | V2 | V3 |
|---|---|---|---|---|
| 1. batte lo SPY, discesa non superiore, due periodi | sì | sì | sì | **no** (−18,83% contro −18,75%) |
| 2. senza 2020-2021 sopra lo SPY | sì | sì | no | sì |
| 3. meglio della 176 (t; 2025-2026) | sì (4,91; +9,7 punti) | sì (5,15; +13,3) | sì (3,39; +4,2) | sì (5,35; +21,1) |
| 4. anni sopra lo SPY su 7 | sì (5) | sì (5) | sì (4) | sì (6) |
| 5. due probabilità almeno 0,80 | **no: 0,98 e 0,7988** | sì (1,00 e 0,86) | no (0,92 e 0,53) | sì (0,99 e 0,96) |
| 6. non vive di pochi casi | sì (senza 10 notti 28,1%; primo titolo 5,5%; notte peggiore −8,9%) | sì (29,8%; 4,3%; −3,8%) | sì | sì (43,1%; 5,2%; −9,5%) |
| 7. punteggio rimescolato | sì (0 su 200; 95° centile −7,6%) | non chiesta | non chiesta | non chiesta |

**La V0 manca la condizione 5 per 0,0012.** La soglia era scritta prima e non si sposta: non passa. La V1 passa tutte quelle che le toccano, ma non era la versione fissata: sceglierla adesso sarebbe sceglierla dopo aver visto.

## Accanto
| V0 | 2018-2024 | 2025-2026 |
|---|---|---|
| 0,02% di scarto per lato | 31,3% / −13,3% | 17,4% / −17,2% |
| 0,03% | 25,0% / −15,9% | 11,8% / −18,2% |
| 100.000 $ | 38,5% / −12,3% | 23,6% / −16,7% |
| Piano gratuito, 10.000 $, uscita al prezzo ufficiale d'apertura (a) | 42,5% / −11,7% | 24,4% / −15,5% |
| Piano gratuito, 10.000 $, uscita al primo denaro o lettera (b) | −7,0% / −57,9% | −18,4% / −37,5% |

## Cosa abbiamo capito
* Con spese fisse in proporzione al capitale girato, il guadagno per posizione decide tutto: dai 25 ai 10 titoli più sicuri il guadagno netto quasi raddoppia e la discesa resta sotto quella dello SPY.
* L'ordine del modello è vero fino in cima: 5 meglio di 10, 10 meglio di 15, 15 meglio di 25, nei due periodi. Togliere la commissione dal punteggio con 25 titoli non serviva (194); con 10 sì.
* **Il piano gratuito è la differenza fra guadagnare e perdere**, e dipende da un fatto solo: a che prezzo Alpaca esegue un ordine in coda prima dell'apertura. Le sue pagine si contraddicono.

## Limiti
* Periodi già visti dalla famiglia (10 e 25 per lato calcolati il 24/12): nessuna conferma. Vale solo quello che succede da qui in avanti.
* Lo scarto alle 15:58 del piano gratuito (0,044%) è misurato sui 25 per lato del 2025-2026, non sui 10 e non sugli anni prima; il prestito dei titoli venduti è contato al 3% per tutti.
* La V3 supera la discesa dello SPY nel 2025-2026 per pochissimo.
