# Prova 11: la tendenza fra settori. Risultati (12 dicembre 2026)

## Riepilogo
Esito secondo l'esame scritto prima: **nessuna delle 3 varianti passa** (non promettente). Tutte e tre hanno rendimento netto negativo sul periodo Yahoo
1999-2024 (da -2,6% a -1,0% l'anno), t robusto fra -1,55 e -0,38, molti anni negativi. Il beta verso lo SPY è fra -0,08 e -0,07 (neutra al mercato), ma
lo Sharpe resta sotto quello dello SPY. Il punto 1 di VERIFICA.md (periodo del verdetto) non cambia l'esito: sia 1999-2024 sia 2016-2024 (Yahoo e Alpaca) bocciano
tutte le varianti. Non giudico la credibilità.

## La prova come è scritta e scala di tempo
Regole: `prova_011/REGOLE.md` (non riformulate): ogni fine mese lunghi i 3 fondi col segnale più alto e corti i 3 più bassi su 12 fondi, peso 1/6,
entrata all'apertura del giorno dopo, uscita all'apertura del primo giorno del mese dopo. Scala di tempo: un giro al mese, serie di giorni di borsa (252 l'anno).
Scelte di lettura: `prova_011/VERIFICA.md` (scritto prima del calcolo).

## Implementazione
`prova_011/prova.py` (usa `giornalieri_yahoo`, `barre_alpaca`, `vault.controlla_serie`, `prova_001/esame.py` importato e non modificato). Commit: non fatto da me
(l'area non permette di leggere la storia di git; lo salva la sessione principale). Serie dei rendimenti netti: `risultati/serie_variante_{1,2,3}.csv`; tutto: `risultati/risultati.json`.

## Varianti provate
3 varianti × 3 letture dei dati (Yahoo 1999-2024 = verdetto; Yahoo 2016-2024; Alpaca 2016-2024) = 9 righe, nessuna fallita, in `prova_011/varianti.csv`.

## Risultati (Yahoo 1999-2024, verdetto; rendimento annuo composto netto)
| Variante | giorni | annuo | Sharpe | discesa | t rob. | prob. non fortuna | Sharpe SPY (stessi giorni) | beta | alfa annua (t rob.) | giorni in guadagno | costo medio/mese | anni non positivi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 ultimo mese | 6503 | -2,6% | -0,26 | -59% | -1,55 | 0,06 | 0,50 | -0,08 | -1,5% (-1,05) | 49,8% | 1,6 punti base | 17 su 25 |
| 2 da 126 a 21 | 6396 | -1,0% | -0,07 | -43% | -0,38 | 0,35 | 0,49 | -0,08 | +0,2% (0,11) | 50,3% | 0,8 punti base | 15 su 25 |
| 3 da 252 a 21 | 6269 | -1,6% | -0,14 | -41% | -0,78 | 0,22 | 0,49 | -0,07 | -0,6% (-0,40) | 51,3% | 0,6 punti base | 14 su 25 |

Probabilità di battere lo SPY: 0,00 per tutte. Con tutte le 10 famiglie (non ufficiale): 0,00 / 0,03 / 0,01.
I 5 anni peggiori (rendimento composto): v1 2001 -18,6%, 2015 -11,3%, 2019 -9,0%, 2016 -7,2%, 2017 -5,9%; v2 2009 -10,0%, 2021 -9,3%, 2023 -8,4%, 2010 -8,1%, 2012 -7,2%;
v3 2021 -11,7%, 2016 -10,5%, 2006 -10,4%, 2009 -10,3%, 2023 -8,2%.
Ultimi 5 anni (2020-2024), Sharpe: v1 0,34, v2 -0,05, v3 0,03.
Lordo dei costi lo Sharpe è -0,24 / -0,06 / -0,13: la perdita non viene dai costi.

Altre letture (Sharpe, t robusto): Yahoo 2016-2024: v1 -0,10 (-0,32), v2 -0,04 (-0,13), v3 -0,17 (-0,58), SPY 0,84; Alpaca 2016-2024: v1 -0,19 (-0,61),
v2 -0,04 (-0,14), v3 -0,02 (-0,06), SPY 0,84-0,90. Tutte bocciate. Le due fonti dicono la stessa cosa.

## Variante migliore e sensibilità
Nessuna passa. La «migliore» per Sharpe è la 2 (-0,07, quasi zero): le tre varianti stanno tutte fra -0,26 e -0,07, cioè nessun segno di tendenza fra settori sui dati.

## Anomalie e possibili errori
* Controlli Yahoo: nessuna apertura a zero o vuota; buchi oltre 4 giorni di calendario solo il 17/09/2001, 03/01/2007, 31/10/2012 (chiusure note della borsa), uguali per tutti i fondi;
  date identiche fra i 13 fondi. Salti oltre 15% in un giorno: XLE (2008, 2020), XLF (2008-2009), XLK e QQQ (3 gennaio 2001): giornate note, tenuti.
* Alpaca ha le barre solo dal 4 gennaio 2016 (anche chiedendo dal 2015): le serie Alpaca partono dopo le prime settimane (2225, 2119, 1992 giorni contro 2264).
* Non ho potuto verificare con git che REGOLE.md sia committato (blocco dell'area).

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: il segnale non mostra niente nemmeno lordo dei costi.

## Domande aperte
1. Il periodo del verdetto: 1999-2024 (scelto) o solo 2016-2024? Non cambia l'esito.
2. Il conto «con tutte le famiglie» l'ho fatto con una mia formula (VERIFICA.md punto 13), da confermare.
