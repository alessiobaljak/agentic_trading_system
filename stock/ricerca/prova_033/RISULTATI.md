# Prova 33: le coppie di azioni, risultati (13 dicembre 2026)

## Riepilogo
**Esito secondo l'esame scritto prima: non promettente.** 20 varianti su 20 calcolate (nessuna fallita), **0 candidate**. Nessuna ha Sharpe netto positivo: il migliore è -0.22 (B residuo|F=252|P=20|K=1.5|tutte), il peggiore -1.61. Lo SPY nello stesso periodo ha Sharpe 0.85. Senza costi alcune varianti A con filtro «stesso settore» arrivano a 0,4-0,7 (K = 2,0 e F = 126), ma i costi (circa 0,13-0,18 punti base al giorno sul capitale di riferimento) e la quota alta di chiusure per perdita (54-70% delle aperture alla soglia A K=1,5/2,0) le portano sotto zero. Operazioni: da circa 250 a 830 aperture di coppia all'anno (quattro ordini ciascuna). Non si giudica la credibilità (compito del revisore).

## La prova come è scritta e scala di tempo
Regole: `stock/ricerca/prova_033/REGOLE.md` (commit 2911fa4 dal brief; non verificato con git log, bloccato nell'area). «Ogni mese (primo giorno di borsa) parte un gruppo di coppie scelte con i F giorni di borsa precedenti; il gruppo vive 126 giorni (sei gruppi sovrapposti, ognuno con 1/6 del capitale)»; A distanza (16 varianti) e B residuo (4 varianti); costi come la prova 18; esame come la 18 con N = 20 in 2 famiglie. Scala di tempo: giorni di borsa; segnale alla chiusura di s, ordine alla chiusura di s+1; periodo 3 gennaio 2017 - 31 dicembre 2024 (2012 giorni), 96 gruppi.

## Implementazione
`griglia.py` (congelato), `coppie.py` (scelta delle coppie, macchina a stati, posizioni), `prova.py` (esecuzione, registro, esame), `test_prova033_futuro.py` (5 controlli su dati finti: scelta e posizioni non dipendono dal futuro, ordine al giorno dopo, perdita, riapertura, test di stazionarietà). Il simulatore dei costi è `prova_018/fabbrica.simula` (non modificato), l'esame `prova_001/esame.py` (non modificato), lo sconto `prova_018/conto.py`. Commit del codice: non ancora committato al momento del calcolo (lo fa la sessione principale). Seme 33 (nessuna parte casuale). Tempo di calcolo circa 75 secondi.

## Varianti provate
20 (16 A distanza + 4 B residuo), nessun'altra. Registro in sola aggiunta: `stock/ricerca/prova_033/varianti.csv` (20 righe, tutte «calcolata»). Serie nette giornaliere: `risultati/serie_nette.csv.gz`; tutte le misure: `risultati/risultati.json`. Le letture delle regole sono in `VERIFICA.md`. La seconda lettura con i costi misurati non c'è: `prova_030/risultati/costi_per_fascia.csv` non esiste.

## Risultati
Ordinate per Sharpe netto (252 giorni l'anno). Rendimento = annuo composto sul capitale di riferimento con lordo del gruppo al massimo 100% (VERIFICA punto 2: scala piccola perché il capitale a vuoto resta fermo e sei gruppi dividono 1/6 ciascuno). Costo = punti base al giorno (costi, tassa e prestito). Ap/anno = aperture di coppia all'anno (ordini = 4 volte). Per/inc/sca = quota di chiusure per perdita, incrocio, scadenza. Anni neg = numero di anni con rendimento non positivo su 8.

| Variante | Sharpe netto | Sharpe senza costi | Rend. annuo | Discesa max | t robusto | Prob. con sconto | Beta | Costo bp/g | Ap/anno | Durata mediana | Per/inc/sca | Anni neg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B residuo|F=252|P=20|K=1.5|tutte | -0.22 | 0.16 | -0.27% | -4.9% | -0.66 | 0.002 | 0.006 | 0.18 | 336 | 9 | 0.48/0.48/0.04 | 4 |
| B residuo|F=252|P=20|K=2.0|tutte | -0.25 | 0.13 | -0.24% | -4.3% | -0.79 | 0.001 | 0.004 | 0.14 | 289 | 7 | 0.63/0.34/0.03 | 5 |
| A distanza|F=126|P=20|K=2.0|stesso_settore | -0.70 | 0.69 | -0.17% | -1.5% | -1.96 | 0.000 | -0.000 | 0.13 | 287 | 7 | 0.67/0.30/0.03 | 8 |
| B residuo|F=252|P=50|K=1.5|tutte | -0.76 | -0.30 | -0.73% | -5.8% | -2.29 | 0.000 | 0.004 | 0.18 | 825 | 9 | 0.50/0.46/0.04 | 7 |
| A distanza|F=126|P=50|K=2.0|stesso_settore | -0.84 | 0.68 | -0.18% | -1.5% | -2.43 | 0.000 | 0.001 | 0.13 | 709 | 7 | 0.69/0.28/0.03 | 7 |
| B residuo|F=252|P=50|K=2.0|tutte | -0.94 | -0.46 | -0.68% | -5.5% | -2.80 | 0.000 | 0.003 | 0.14 | 707 | 7 | 0.66/0.30/0.04 | 7 |
| A distanza|F=126|P=20|K=1.5|stesso_settore | -0.97 | 0.38 | -0.28% | -2.3% | -2.64 | 0.000 | 0.000 | 0.16 | 312 | 9 | 0.54/0.43/0.03 | 8 |
| A distanza|F=126|P=50|K=1.5|stesso_settore | -1.06 | 0.46 | -0.27% | -2.2% | -3.11 | 0.000 | 0.001 | 0.15 | 772 | 10 | 0.56/0.41/0.03 | 8 |
| A distanza|F=252|P=20|K=1.5|stesso_settore | -1.18 | -0.04 | -0.46% | -3.8% | -3.43 | 0.000 | 0.001 | 0.18 | 284 | 14 | 0.54/0.38/0.08 | 7 |
| A distanza|F=252|P=20|K=2.0|stesso_settore | -1.19 | -0.05 | -0.37% | -3.1% | -3.17 | 0.000 | 0.002 | 0.14 | 254 | 10 | 0.67/0.25/0.07 | 7 |
| A distanza|F=252|P=20|K=2.0|tutte | -1.23 | -0.03 | -0.35% | -2.9% | -3.23 | 0.000 | 0.001 | 0.14 | 258 | 9 | 0.67/0.28/0.06 | 6 |
| A distanza|F=126|P=20|K=1.5|tutte | -1.27 | 0.12 | -0.33% | -2.6% | -3.47 | 0.000 | 0.001 | 0.15 | 310 | 7 | 0.54/0.44/0.02 | 8 |
| A distanza|F=126|P=50|K=1.5|tutte | -1.28 | 0.36 | -0.27% | -2.2% | -3.58 | 0.000 | 0.001 | 0.14 | 776 | 8 | 0.57/0.41/0.02 | 8 |
| A distanza|F=126|P=50|K=2.0|tutte | -1.41 | 0.20 | -0.26% | -2.1% | -3.86 | 0.000 | 0.001 | 0.12 | 713 | 5 | 0.70/0.28/0.02 | 8 |
| A distanza|F=252|P=50|K=2.0|stesso_settore | -1.42 | -0.22 | -0.42% | -3.3% | -4.18 | 0.000 | 0.002 | 0.14 | 627 | 12 | 0.68/0.24/0.08 | 7 |
| A distanza|F=252|P=50|K=2.0|tutte | -1.44 | -0.10 | -0.36% | -3.0% | -3.88 | 0.000 | 0.001 | 0.14 | 665 | 9 | 0.69/0.26/0.05 | 7 |
| A distanza|F=252|P=50|K=1.5|tutte | -1.45 | -0.11 | -0.44% | -3.6% | -4.05 | 0.000 | 0.002 | 0.16 | 735 | 12 | 0.56/0.39/0.06 | 7 |
| A distanza|F=252|P=20|K=1.5|tutte | -1.57 | -0.39 | -0.55% | -4.4% | -4.19 | 0.000 | 0.000 | 0.17 | 286 | 12 | 0.54/0.40/0.06 | 8 |
| A distanza|F=252|P=50|K=1.5|stesso_settore | -1.59 | -0.35 | -0.56% | -4.4% | -4.76 | 0.000 | 0.003 | 0.17 | 695 | 16 | 0.54/0.37/0.09 | 8 |
| A distanza|F=126|P=20|K=2.0|tutte | -1.61 | -0.25 | -0.37% | -3.1% | -4.14 | 0.000 | 0.001 | 0.13 | 284 | 6 | 0.67/0.30/0.02 | 7 |

Distribuzione degli Sharpe netti delle 20: minimo -1.61, mediana -1.21, massimo -0.22; media A -1.26, media B -0.54. Soglia dello Sharpe di confronto dello sconto (N = 20): 0.77. Gruppi per correlazione delle 20 serie: 5 (conto a famiglie, non ufficiale); nessuna variante supera 0,80 con nessuno dei due conti. Lo Sharpe senza salti oltre il 100% è uguale a quello netto (nessun salto assurdo nelle posizioni tenute).

## Variante migliore e sensibilità
Migliore per Sharpe netto: **B residuo|F=252|P=20|K=1.5|tutte** (-0.22, t robusto -0.66, probabilità con sconto 0.002). Le varianti vicine (K, P, F) stanno tutte fra circa -0,7 e -1,6 nella famiglia A: il risultato è negativo in modo uniforme, non c'è una zona buona. Il filtro «stesso settore» migliora in media lo Sharpe di circa 0,3 rispetto a «tutte» con F = 126 ma non con F = 252. Il residuo con P = 20 è il meno peggio fra le coppie senza filtro (circa -0,2), con P = 50 peggiora (le coppie in più sono meno cointegrate). Nessuna variante ha anni tutti positivi.

## Anomalie e possibili errori di motore o dati
- Nessun errore del motore trovato. Il segno delle posizioni è controllato dal fatto che gli Sharpe senza costi stanno intorno a zero (non simmetrici sul segno opposto).
- Le chiusure forzate per perdita sono molte (54-70% per la famiglia A con K = 1,5; fino al 70% con K = 2,0): la deviazione standard della formazione sottostima quella fuori campione, quindi 3σ si tocca spesso. Non è un errore, è il risultato con la regola scritta.
- Nelle coppie «tutte» compaiono quasi certamente doppioni di classi della stessa società (non contati: la regola non li toglie).
- Prezzi aggiustati (non aggiustati non disponibili) per il filtro dei 5 $; settore di oggi sul passato (limiti nella VERIFICA).
- La statistica Dickey-Fuller è scritta a mano (statsmodels assente), con valore critico fisso -3,34: non controllata con un'altra libreria; solo un test su serie finte (cointegrate sotto il critico, indipendenti sopra).
- Gruppi di fine 2024 troncati al 31 dicembre con chiusura forzata a quella data.

## Varianti non previste che proporrei (non eseguite)
- Deviazione standard di uscita misurata sul residuo mobile invece che sulla formazione (la soglia fissa fa scattare molto la perdita).
- Ordine di esecuzione con costi per titolo da `prova_030` quando esisteranno i costi misurati (seconda lettura).
- Coppie scelte per correlazione dei rendimenti (Chen e altri 2019), non provate qui.
Nessuna è stata eseguita.

## Domande aperte
- Il lordo del gruppo: «1/P per lato» o «lordo al massimo 100%»? Ho usato 100% (non cambia Sharpe, t, probabilità).
- «Non si riapre più di una volta»: una sola riapertura dopo l'incrocio (scelta mia); se la lettura giusta fosse nessuna riapertura le aperture calerebbero e l'esito non cambierebbe in modo plausibile (tutti gli Sharpe sono molto sotto zero), ma non l'ho calcolato.
- Lo sconto N = 20 «in 2 famiglie»: usato N = 20 ufficiale.

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md`, punti 1-20: lordo del gruppo, partenza dei gruppi dal gennaio 2017 per tutte le varianti, 5 $ sull'aggiustato, settore SIC di oggi, valore critico -3,34, un ritardo nel test, direzione alfabetica, importi uguali, una riapertura, nessuna riapertura dopo la perdita, scadenza forzata a t+125.
