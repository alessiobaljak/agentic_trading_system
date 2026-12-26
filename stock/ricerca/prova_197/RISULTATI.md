# Prova 197: la notte con 10 titoli per lato e le spese vere (26/12/2026). **Sul filo: nel paper solo come misura**
Regole: `REGOLE.md`, pubblicate prima del calcolo (953957d2). 30.000 $, azioni intere, leva 1, 0,0043 $ per azione per lato, 0,01% di scarto. Codice `prova.py`, 2 test (con 25 per lato rifà la 194).

**Revisore** (`revisioni/2026-12-26-prova-197.md`): PASS sui numeri, rifatti da zero. Ha trovato due errori nei dati, corretti in `prova_176/conto_finale.py` (`pulita()`): un guadagno falso su BHVN il 3/10/2022 (società comprata in contanti, simbolo passato alla nuova) e 34 società presenti con due simboli nel 2025-2026. **I numeri qui sotto sono quelli corretti**; prima della correzione la V0 faceva 37,9% e 23,2%, la V1 39,2% e 27,7%, e la V0 mancava la condizione 5 per meno di un millesimo.

| | 2018-2024 l'anno | discesa | 2025-2026 l'anno | discesa | senza 2020-2021 |
|---|---|---|---|---|---|
| SPY | 13,5% | −33,8% | 11,9% | −18,8% | 9,9% |
| 176, 25 per lato | 19,1% | −10,3% | 12,5% | −11,5% | 5,1% |
| **V0, 10 per lato** | **37,7%** | **−12,4%** | **23,7%** | **−16,2%** | **15,5%** |
| V1, 10 per lato, tolta la commissione dal punteggio | 38,3% | −8,6% | 26,5% | −11,5% | 18,3% |
| V2, 15 per lato | 26,8% | −10,6% | 18,4% | −12,8% | 8,4% |
| V3, 5 per lato | 60,7% | −15,9% | 39,8% | −18,8% | 27,1% |

## Le condizioni
| | V0 (fissata) | V1 | V2 | V3 |
|---|---|---|---|---|
| 1. batte lo SPY, discesa non superiore, due periodi | sì | sì | sì | **no** (−18,83% contro −18,75%) |
| 2. senza 2020-2021 sopra lo SPY | sì | sì | no | sì |
| 3. meglio della 176 (t; 2025-2026) | sì (4,96; +10,1 punti) | sì (5,08; +12,3) | sì (3,55; +5,4) | sì (5,36; +23,3) |
| 4. anni sopra lo SPY su 7 | sì (5) | sì (5) | sì (4) | sì (6) |
| 5. due probabilità almeno 0,80 | **sul filo: 0,98 e 0,8007** (0,77 contando 8 versioni) | sì (1,00 e 0,85; 0,82 con 8) | no (0,92 e 0,54) | sì (0,99 e 0,96) |
| 6. non vive di pochi casi | sì (senza 10 notti 28,0%; primo titolo 5,5%; notte peggiore −8,9%) | sì (29,4%; 4,4%; −3,8%) | sì | sì (42,8%; 5,3%; −9,5%) |
| 7. punteggio rimescolato | sì (0 su 200; 95° centile −8,4%) | non chiesta (il revisore: 0 su 200) | non chiesta | non chiesta |

**Come si legge.** Con i dati corretti la V0 passa alla lettera 7 condizioni su 7, ma la 5 per meno di un millesimo; il revisore conta almeno 8 versioni viste e non 6, e così scende a 0,77. Un millesimo non decide in nessun verso. La V1 regge meglio, ma non era la versione fissata. Decisione della sessione: **V0 e V1 solo come misura in avanti nel paper**, con la lettura scritta prima (`paper/LETTURA_NOTTE.md`); nessuna promozione, nessun altro numero di titoli su questi periodi.

## Cosa può farla cadere (revisore)
* **I titoli venduti.** Nel 2025-2026 il vantaggio sullo SPY dipende dai più difficili da prendere in prestito: se i primi 10 della classifica non si trovano la V0 fa 9,9% e la V1 10,0% (SPY 11,9%). Il vantaggio si azzera se il prestito costa il 24-29% l'anno invece del 3%. Dal 28/12 il paper salva ogni pomeriggio l'elenco dei non prestabili (`non_prestabili_sera.csv`). Senza nessun venduto batte ancora lo SPY: 39,8% e 14,5% (V0).
* **L'esecuzione alle aste**, mai provata: ogni 0,01% per lato toglie 5,5-6,5 punti l'anno; il pareggio con lo SPY è a 0,050% e 0,031% per lato.
* **Pochi anni e pochi titoli**: il 2020 e il 2021 fanno il 68% del guadagno del 2018-2024; nel 2025-2026 i primi 10 titoli fanno l'81% (V0) e il 63% (V1). Dal 4/9/2026 è in discesa e all'11/12 non aveva recuperato.

## Accanto
| V0 | 2018-2024 | 2025-2026 |
|---|---|---|
| 0,02% di scarto per lato | 31,2% / −13,3% | 17,8% / −17,2% |
| 0,03% | 24,9% / −16,0% | 12,2% / −18,2% |
| 100.000 $ | 38,4% / −12,3% | 24,1% / −16,7% |
| Piano gratuito, 10.000 $, uscita al prezzo ufficiale d'apertura (a) | 42,4% / −11,7% | 24,9% / −15,5% |
| Piano gratuito, 10.000 $, uscita al primo denaro o lettera (b) | −7,1% / −58,2% | −18,1% / −38,7% |

## Cosa abbiamo capito
* Con spese fisse in proporzione al capitale girato, il guadagno per posizione decide tutto: dai 25 ai 10 titoli più sicuri il guadagno netto quasi raddoppia e la discesa resta sotto quella dello SPY.
* L'ordine del modello è vero fino in cima: 5 meglio di 10, 10 meglio di 15, 15 meglio di 25, nei due periodi. Togliere la commissione dal punteggio con 25 titoli non serviva (194); con 10 sì.
* **Il piano gratuito è la differenza fra guadagnare e perdere**, e dipende da un fatto solo: a che prezzo Alpaca esegue un ordine in coda prima dell'apertura. Le sue pagine si contraddicono.

## Limiti
* Periodi già visti dalla famiglia (10 e 25 per lato calcolati il 24/12): nessuna conferma. Vale solo quello che succede da qui in avanti.
* Lo scarto alle 15:58 del piano gratuito (0,044%) è misurato sui 25 per lato del 2025-2026, non sui 10 e non sugli anni prima; il prestito dei titoli venduti è contato al 3% per tutti.
* La V3 supera la discesa dello SPY nel 2025-2026 per pochissimo.
