# Prova 194: la notte scelta al netto della commissione per azione (26/12/2026). **Non passa** (2 condizioni su 5)
Regole: `REGOLE.md`, salvate prima del calcolo (217bed43). 30.000 $, azioni intere, 0,0043 $ per azione per lato, 0,01% di scarto. Codice `prova.py`, 4 test.

| | 2018-2024 l'anno | discesa | 2025-2026 l'anno | discesa | senza 2020-2021 | commissione l'anno |
|---|---|---|---|---|---|---|
| SPY | 13,5% | −33,8% | 11,9% | −18,8% | 9,9% | |
| 176 con commissione | 19,3% | −10,2% | 12,5% | −11,5% | 5,4% | 2.918 $ |
| **V0, scelta al netto** | **20,2%** | **−7,1%** | **13,0%** | **−9,8%** | **10,3%** | 1.399 $ |
| V1, solo posti che rendono | 21,9% | −7,1% | 15,4% | −9,6% | 9,5% | 1.237 $ |
| V2, solo titoli da 20 $ in su | 12,4% | −7,1% | 11,6% | −8,4% | 5,9% | 1.311 $ |
| V3, V0 a leva 1,5 | 30,8% | −10,5% | 17,9% | −14,9% | 14,3% | 2.112 $ |

## Le cinque condizioni della V0
| | Misura | Esito |
|---|---|---|
| 1. batte lo SPY con discesa non superiore nei due periodi | sì, sì | sì |
| 2. senza il 2020 e il 2021 rende più dello SPY | 10,3% contro 9,9% | sì |
| 3. meglio della 176 con commissione (t almeno 2 e 2025-2026 positivo) | t 0,43; +0,5 punti | **no** |
| 4. sopra lo SPY in almeno 4 anni su 7 | 3 | **no** |
| 5. probabilità almeno 0,80, due numeri | 0,96 e 0,40 | **no** |

V1: passa 1 e 4, non le altre (t 1,04; 0,97 e 0,49). V3: passa 1, 2 e 4 (t 0,54; 0,97 e 0,76). V2: nessuna.

## Cosa abbiamo capito
* Togliere la commissione dal punteggio la dimezza (da 2.918 a 1.399 $ l'anno), ma i titoli cari hanno anche notti meno ricche: quasi tutto il risparmio se ne va in guadagno lordo più piccolo. Resta soprattutto una discesa più piccola.
* La parte buona della notte sta nei titoli da pochi dollari: fuori da lì (V2) non batte lo SPY.
* Con 0,02% di scarto invece di 0,01% la V0 scende a 14,9% e 8,1%: un errore di esecuzione di un centesimo ogni cento dollari decide tutto. Prima di soldi veri serve la misura di ordini d'asta veri.
* **Corretto la sera del 26/12** (stessi due errori): V0 20,0% e 13,6%, V1 21,7% e 15,3%, V2 12,2% e 11,6%, V3 30,3% e 18,7%, 176 19,1% e 12,5%; senza il 2020 e il 2021 la V0 fa 10,0% e la 176 5,1% contro 9,9%. Le condizioni passate e mancate restano le stesse; `risultati/` ha i numeri corretti.
* La 176 resta com'è nel paper. Se un giorno si aprisse un conto con le aste, questa scelta (V0) sarebbe da rileggere sulle notti in avanti; oggi non ha il diritto di entrare.
