**Esito secondo la lettura fissata: NON interessante.** V1 non passa il criterio, la parte aggiunta è negativa in tutte e due le metà e batte solo il 29% dei rimescolamenti; solo il controllo V6 «non guadagna».

Entrate in S&P 400 e 600, 2017-2024; conto da 10.000 $, netto di costi e debito. SPY negli stessi giorni: 14,72% l'anno, discesa -33,7%. Letture in `AMBIGUITA.md`, dati in `VERIFICA.md`.

| V | eventi | conto annuo | discesa | parte aggiunta l'anno | 2017-20 / 2021-24 (somma) | netto a evento | criterio |
|---|---|---|---|---|---|---|---|
| V1 pure, coperte | 294 | 12,64% | -33,7% | -1,75 | -3,3 / -10,7 | -0,38% | no |
| V2 senza copertura | 327 | 12,19% | -44,8% | -1,86 | +2,0 / -16,9 | -0,28% | no |
| V3 migrazioni in giù | 156 | 14,98% | -33,7% | +0,31 | +2,6 / -0,1 | +0,27% | no |
| V4 tutte | 427 | 9,16% | -37,9% | -4,84 | -10,2 / -28,4 | -0,81% | no |
| V5 alla chiusura dopo A | 294 | 11,77% | -33,7% | -2,56 | -6,2 / -14,2 | -0,60% | no |
| V6 controllo, 20 sedute dopo E | 279 | 13,86% | -34,5% | -0,70 | -3,1 / -2,4 | -0,12% | non guadagna |

* **Lettura, punto per punto**: (1) criterio no; (2) 2017-2020 positiva no; (3) 2021-2024 positiva no; (4) sopra il 95° percentile no (V1 -14,0 punti sommati; 95° +8,2; mediana -8,4); (5) V6 non guadagna sì (netto; lordo a evento +0,14%).
* **Caso**: 1.000 rimescolamenti, il criterio passa 84 volte, la lettura intera 21 volte (25 con la V6 vera).
* **Esame** (oltre i contanti): nessuna variante passa. V1 Sharpe 0,61 contro 0,72, t 1,84, probabilità di battere lo SPY 0,37; 2018 e 2022 negativi in tutte. La migliore è V3: 0,72, pari allo SPY (probabilità di batterlo 0,50).
* **V1 per anno, parte aggiunta**: 2017 -2,5; 2018 -7,8; 2019 -3,0; 2020 +10,0; 2021 +6,2; 2022 -15,2; 2023 -0,7; 2024 -1,0.
* **Per indice** (netto a evento, V1): 400 -1,11% (168), 600 +0,61% (126). **Per classe** (V4): pure -0,54%, in giù +0,19%, in su -4,14% (54).
* **Accanto, V1** (parte aggiunta l'anno): senza costi né debito -0,37; scarto 0,10% -2,32; conto 100.000 $ o quote frazionate -1,72. Costi 0,97% e interessi 0,35% l'anno.
* **Verifiche** (`verifiche_prova157.py`): nessun dato dal 2025, nessun ordine prima della data d'annuncio usata, conto rifatto a mano uguale, lordo per evento rifatto.
* **Cosa può sbagliare**: date prese da Wikipedia di oggi; 31 eventi persi perché la data d'annuncio coincide o segue l'ingresso (soprattutto 400 del 2019-2020); la data di LGND 2018 sembra sbagliata; 67 eventi senza conferma dal volume del giorno dopo l'annuncio.
* **Difetto nella lettura delle date della 78** (non toccata): `date=` può precedere di 11-15 giorni l'annuncio vero (MRCY 2023, AHCO 2022). Qui vale la data più tarda; nella 78 quelle due righe erano già escluse (il titolo tolto era stato acquisito), le altre non le ho controllate.
* **Varianti**: 6, più 24 misure accanto e il giro dei rimescolamenti (31 righe in `varianti.csv`, nessun fallito). Nessun calcolo rifatto dopo aver visto i numeri (corretto solo un errore di unità nel conto a mano di verifica).
