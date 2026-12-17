# Prova 97: inversione in giornata fra azioni (15:30 - chiusura), 2016-2024 (17 dicembre 2026)
**Cosa può sbagliare**: (1) V3 usa solo gli slot 0, 1, 7, 11 per il volume della mattina; (2) corti solo se vendibili oggi; (3) beta a 252 giorni; (4) il segnale usa solo barre fino allo slot 11, l'entrata è all'apertura dello slot 12.
Esito secondo l'esame: **non promettente** (nessuna variante passa; il lordo è piccolo e i costi lo mangiano).
| Var | Sharpe oltre contanti (lordo) | annuo composto oltre | discesa | t robusto | prob. sconto N=10 | batte SPY | anni negativi |
|---|---|---|---|---|---|---|---|
| V1 quintili | -27,44 (2,24) | -31,8% | -97% | -54,1 | 0,00 | 0,00 | tutti (2016-2024) |
| V2 decili | -20,59 (1,88) | -32,1% | -97% | -41,0 | 0,00 | 0,00 | tutti |
| V3 volume | -22,21 (1,86) | -30,6% | -96% | -45,9 | 0,00 | 0,00 | tutti |
| V4 SPY calmo | -23,83 (2,01) | -28,0% | -95% | -40,2 | 0,00 | 0,00 | tutti |
| V5 uscita dopo | -8,97 (-0,64) | -36,0% | -98% | -22,8 | 0,00 | 0,00 | tutti |
SPY tenuto: Sharpe oltre contanti 0,74, annuo oltre 12,4%, discesa -34%.
* Lordo contro costi (V1): guadagno lordo 3,0% l'anno; costi 40,1% + prestito 1,1%. Per valore scambiato: 1,0 punti base di guadagno contro 16,1 di costo. Lordo positivo in 8 anni su 9 (2024: -0,2%). Con ordine limite Sharpe -15,4; prestito 0% -26,7, 3% -27,8: decidono i costi, non il prestito.
* V2 lordo 3,5%, V3 2,9%, V4 2,1%, V5 -3,2% l'anno (V5 perde 30% lordo nel 2020). Beta con lo SPY circa 0 per tutte.
* 2018, 2020, 2022 (V1 oltre i contanti): -28%, -32%, -33%.
* Controllo a caso (1.000 estrazioni, seme 7): Sharpe mediano -64,5, 95° percentile -57,4; V1 rango 1,00; la migliore (V5, -8,97) sta sopra il 95° percentile, ma l'esame è già fallito. C'è un segnale lordo piccolo, non utilizzabile.
* Correlazione V1 con prova 4: -0,04 (2.254 giorni); con prova 14: 0,03 (2.245 giorni).
* Dati: 2.264 giorni, 1.468 simboli, 28 giorni con meno di 100 titoli validi (fermi), 4 rendimenti slot 12 oltre il 50%.
* Registro: `varianti.csv` (6 righe, copia in `risultati/varianti.csv`); dettagli `risultati/varianti.json`, serie `risultati/rendimenti_giornalieri.csv`. Test: 7 passati. Nessun commit.
