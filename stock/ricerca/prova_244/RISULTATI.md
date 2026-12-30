# Prova 244: risultati (30 dicembre 2026, 2016-2024, conto di 10.000 $)

## Riepilogo
**La lettura non passa** (cadono i punti 2, 3 e 4; passa il punto 1). **Esame intero: no** (V1: t robusto 2,98 sotto 3; 2 anni in perdita, 2018 e 2022). Con i giorni efficaci mai sopra i veri il t di V1 è 2,52 (non 2,98).
Il 2025-2026 non è stato guardato.

## La prova come è scritta
`REGOLE.md`: «100% SPY, cestino corto, più IWM comprato per lo stesso valore del cestino (copertura), aggiornato a fine settimana» (V1); V2 senza IWM; V3 uscita dopo 20 sedute. Corti al 2% del conto, massimo 25, entrata nella prima asta d'apertura
dopo l'accettazione del modulo, uscita nell'asta della 60ª seduta. Scala giornaliera. Letture scelte in `AMBIGUITA.md`.

## Implementazione
Nessun salvataggio in git. `casi.py` (indici SEC), `scarica.py`, `intestazioni.py`, `universo.py`, `controlli.py`, `aste244.py`, `conto.py`, `prova.py`, `caso.py`. Dati in `stock/ricerca/dati/p244/` (165 MB).

## Conteggio dei casi (fatto prima dei rendimenti)
Primi avvisi 2016-2024: 6.192. Senza società nel legame 2.064; nessuna barra di Alpaca 1.311; sotto il filtro largo di prezzo o scambi 2.010; codice 6770 92, 6221 2; prezzo sotto 5 $ 52; scambi sotto 1 milione 41; senza chiusura prima 1.
**Universo: 619** (NT 10-K 364, NT 10-Q 255). Per anno di entrata 2016-2024: 61, 66, 47, 78, 54, 115, 69, 66, 63. Dettaglio in `conteggio_casi.csv`.

## Varianti provate
Tre versioni (V1, V2, V3), più i casi accanto (sospesi +30%, debito compensato, apertura della barra) e il controllo a caso. Registro: `varianti.csv`.

## Risultati
| | Totale | L'anno | Discesa | Sharpe (oltre i contanti) | t (t con tetto) | Batte SPY (a) | Differenza (b) | Operazioni |
|---|---|---|---|---|---|---|---|---|
| SPY | +235% | 14,4% | -33,7% | 0,73 | | | | |
| **V1** | +294% | 16,5% | -30,8% | 0,84 | 2,98 (2,52) | 0,646 | 0,634 | 423 |
| V2 | +281% | 16,1% | -21,5% | 0,99 | 3,47 (2,95) | 0,808 | 0,325 | 423 |
| V3 | +212% | 13,5% | -30,9% | 0,70 | 2,41 (2,08) | 0,447 | 0,077 | 532 |

Probabilità che non sia fortuna, con lo sconto per 3 versioni: 0,983 / 0,995 / 0,954. Anni in perdita oltre gli interessi: 2018 e 2022 in tutte e tre, sia sommando i giorni sia col guadagno composto.

Lettura su V1: (1) passa: +294% contro +235%, discesa -30,8% contro -33,7%. (2) non passa: 0,646 e 0,634, sotto 0,80. (3) non passa: il punto 1 passa in 8 giri su 100 (massimo 5); totale mediano a caso +195% (dal 5° al 95° percentile +154% / +240%),
con l'apertura della barra V1 fa +297%. (4) non passa.

Accanto: sospesi con +30% contro, V1 +292%; debito compensato dal ricavato, V1 +344%, V2 +282%, V3 +228%.

V1 per anno (strategia / SPY): 2016 8,5/12,0; 2017 27,8/21,7; 2018 -3,8/-4,6; 2019 37,8/31,2; 2020 12,0/18,3; 2021 27,2/28,7; 2022 -12,3/-18,2; 2023 34,7/26,2; 2024 27,6/24,9.

V1: 423 posizioni aperte, 180 saltate per i 25 posti, 1 non apribile con 10.000 $, 3 uscite da sospese, 0 chiusure forzate, 14 aperte a fine 2024. Valore corto medio 20% del conto (massimo 53%). Vincenti 55%, guadagno netto medio 10,9 $.
Spese in 9 anni: 3.790 $ (debito 2.507, prestito 1.118, ordini circa 165), circa 9 $ per posizione.

## Variante migliore e vicine
V2 ha lo Sharpe più alto e la discesa più piccola, ma non passa (2 anni in perdita; t 2,95 col tetto; differenza con lo SPY 0,325). V1 e V3 differiscono solo per la durata: a 20 sedute il vantaggio sullo SPY sparisce (+212% contro +235%).

## Anomalie e possibili errori
* **Alto. Casi mancanti.** Fra i 2.064 senza legame e i 1.311 senza barre, 48 e 66 hanno un prezzo di almeno 5 $ scritto dagli amministratori nell'anno prima: fino a circa 114 casi contro i 619 dell'universo (una parte è fuori listino).
  Esempio: John Wiley 2021 (il legame ha solo il simbolo di oggi, allora era JW.A).
* **Alto. Prestito.** La facilità di prestito di allora non si conosce; delle 423 posizioni di V1, oggi 267 sono facili, 51 no, 105 non sono nell'elenco di Alpaca. Il 3% l'anno è probabilmente poco per queste società.
* Medio. L'esame conta 3.145 giorni efficaci su 2.264 veri (V1).
* Identità delle serie: controllabili 396 casi su 619 coi prezzi degli amministratori, combaciano al 96%; 10 sotto la metà (`dati/p244/identita_dubbia.csv`).
* Aste: 1.829 su 1.842 trovate; 2 lontane oltre il 5% dall'apertura della barra, nessuna oltre il 20%.
* Il controllo a caso usa l'apertura della barra, non l'asta.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
Nessuna revisione indipendente; prestito di allora; identità di 223 casi su 619; commissioni e tasse di Alpaca (valori del README, segnati lì da ricontrollare).
