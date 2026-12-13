# Prova 36: il premio della volatilità come famiglia (rapporto, 13 dicembre 2026)

## Riepilogo
Esito secondo l'esame scritto prima: **NON promettente**, nessuna delle 2 varianti è candidata. Mancano due condizioni, uguali per entrambe: la probabilità di battere lo SPY
(0,79 e 0,77, soglia 0,80) e «ogni anno positivo» (anni negativi: V1 2008, 2018, 2022; V2 2008, 2011, 2022). Con lo sconto N=20 la probabilità è 0,90 e 0,89 (passa) e il t robusto è 3,66 e 3,60 (passa).
Non è un giudizio di credibilità. L'esito non cambia con nessuna delle tre letture della dispersione V dello sconto (tabella dei conti accanto): la lettura 6 di `VERIFICA.md` non lo cambia.

## La prova come è scritta (citata) e scala di tempo
Da `REGOLE.md`: «Peso(t) = media dei 17 voti (fra 0 e 1)»; voto_R = 1 se premio_R(t) = (VIX/100)² − varianza realizzata annualizzata dello SPY sugli ultimi R giorni > 0, R da 5 a 21;
varianti: «1. Peso = media dei 17 voti (continuo). 2. Peso = 1 se almeno 9 voti su 17 sono positivi, altrimenti 0 (maggioranza).» Peso deciso con la chiusura di t, vale dal rendimento di t+2;
costi 0,02% per lato più tassa SEC; esame `prova_001/esame.py` + sconto N=20; 2 gennaio 2008 – 31 dicembre 2024 (17 anni). Scala di tempo: giorni di borsa.

## Implementazione (file, commit)
`stock/ricerca/prova_036/prova.py` (lancio `python3 -m stock.ricerca.prova_036.prova`), test `test_prova036_motore.py` (3 test, passano), letture `VERIFICA.md`, numeri `risultati/risultati.json`,
`risultati/singoli_R.csv`, `risultati/serie_nette.csv.gz`, tabelle automatiche `RISULTATI_AUTO.md` (ricopiate sotto). Commit al calcolo: quello di partenza, codice non ancora committato (lo committa la sessione principale). Seme 0.

## Varianti provate
2 (nessuna fallita): V1_media_dei_voti, V2_maggioranza_9_su_17. Registro: `stock/ricerca/prova_036/varianti.csv` (in sola aggiunta). I 17 R singoli sono conti accanto, non varianti.

## Risultati
SPY comprato e tenuto: Sharpe 0,60, annuo composto 10,6%, discesa massima −51,9%. Sconto ufficiale N=20, V = 18 Sharpe della 34 + 2: dispersione 0,265, Sharpe di confronto 0,50.

| variante | Sharpe | annuo comp. | discesa max | t robusto | giorni eff. (tetto) | p sconto N=20 | p batte SPY | anni non pos. (media / composto) | beta | corr | peso medio | cambi/anno | Sharpe senza costi | costo bp/giorno | promettente |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1_media_dei_voti | 0.78 | 11.1% | -29.7% | 3.66 | 5540 (4279) | 0.90 | 0.79 | 2008,2018,2022 / 2008,2018,2022 | 0.63 | 0.84 | 0.85 | 78.4 | 0.80 | 0.11 | no |
| V2_maggioranza_9_su_17 | 0.76 | 11.2% | -38.8% | 3.60 | 5640 (4279) | 0.89 | 0.77 | 2008,2011,2022 / 2008,2011,2022 | 0.61 | 0.78 | 0.86 | 12.7 | 0.78 | 0.11 | no |

Conti accanto (non ufficiali):

| variante | p N=20 (V 18+2) | p N=20 (V dei 2) | p N=20 (V 17 R + 2) | p N=100 | p N=20 giorni col tetto | p senza sconto | discesa minore dello SPY |
|---|---|---|---|---|---|---|---|
| V1_media_dei_voti | 0.90 | 1.00 | 1.00 | 0.70 | 0.87 | 1.00 | si |
| V2_maggioranza_9_su_17 | 0.89 | 1.00 | 1.00 | 0.66 | 0.85 | 1.00 | si |

Con N=100 la probabilità scende a 0,70 e 0,66 (sotto 0,80). La discesa massima non è condizione delle regole 36: scritta accanto.

I singoli R (premio positivo → SPY, altrimenti fuori; solo per capire):

| R | Sharpe | annuo comp. | discesa max | t robusto | anni non pos. | cambi/anno |
|---|---|---|---|---|---|---|
| 5 | 0.60 | 8.4% | -43.9% | 2.65 | 2008,2015,2018,2022 | 23.8 |
| 6 | 0.69 | 10.1% | -40.8% | 3.21 | 2008,2015,2018 | 21.3 |
| 7 | 0.66 | 9.6% | -37.5% | 3.11 | 2008,2015,2018,2022 | 19.9 |
| 8 | 0.72 | 10.3% | -43.0% | 3.48 | 2008,2022 | 18.1 |
| 9 | 0.74 | 10.8% | -38.4% | 3.44 | 2008,2015,2018,2022 | 16.5 |
| 10 | 0.78 | 11.6% | -35.4% | 3.75 | 2008,2018,2022 | 15.0 |
| 11 | 0.82 | 12.2% | -35.7% | 3.96 | 2008,2022 | 15.5 |
| 12 | 0.72 | 10.5% | -35.5% | 3.42 | 2008,2011,2022 | 15.0 |
| 13 | 0.71 | 10.4% | -34.6% | 3.37 | 2008,2022 | 14.2 |
| 14 | 0.70 | 10.4% | -29.9% | 3.31 | 2008,2018,2022 | 14.3 |
| 15 | 0.70 | 10.6% | -27.1% | 3.34 | 2011,2022 | 14.4 |
| 16 | 0.75 | 11.6% | -27.1% | 3.39 | 2011,2022 | 13.6 |
| 17 | 0.72 | 10.9% | -27.1% | 3.23 | 2011,2022 | 14.5 |
| 18 | 0.81 | 12.5% | -27.5% | 3.58 | 2011,2022 | 14.6 |
| 19 | 0.75 | 11.5% | -27.1% | 3.56 | 2011,2022 | 14.4 |
| 20 | 0.78 | 12.2% | -27.1% | 3.59 | 2022 | 12.8 |
| 21 | 0.76 | 11.8% | -27.1% | 3.47 | 2011,2022 | 12.8 |

Sharpe dei 17 R: minimo 0,60, mediana 0,72, massimo 0,82 (R=11).

Anni (composto netto):
* V1: 2008 -8.1%, 2009 14.2%, 2010 21.1%, 2011 0.7%, 2012 15.4%, 2013 19.1%, 2014 6.2%, 2015 4.8%, 2016 8.2%, 2017 21.5%, 2018 -1.1%, 2019 18.8%, 2020 17.6%, 2021 28.1%, 2022 -10.3%, 2023 21.4%, 2024 20.9%
* V2: 2008 -19.6%, 2009 17.9%, 2010 27.0%, 2011 -2.7%, 2012 14.5%, 2013 19.1%, 2014 6.9%, 2015 5.7%, 2016 12.1%, 2017 21.9%, 2018 2.8%, 2019 15.8%, 2020 26.6%, 2021 26.8%, 2022 -11.4%, 2023 20.3%, 2024 21.0%

## Variante migliore e sua sensibilità alle varianti vicine
Per Sharpe V1 (0,78), quasi pari a V2 (0,76). Fra i 17 R lo Sharpe va da 0,60 a 0,82, mediana 0,72: nessun punto domina (R=11: 0,82, ma R=10 0,78 e R=12 0,72; R=18: 0,81 con vicini 0,70 e 0,75).
V1 sta sopra la mediana dei singoli e sopra lo SPY (0,60), con discesa massima più bassa (−29,7% contro −51,9%) ma beta 0,63. Costo basso (0,11 punti base al giorno); V1 cambia peso molto spesso (78 volte l'anno), V2 13.
Gli anni negativi tornano in tutta la famiglia (2022 in quasi ogni R; 2008 in quasi tutti i R fino a 14).

## Anomalie e possibili errori di motore o dati
Nessun errore trovato. Due note: (1) i giorni efficaci di `esame.py` (5540 e 5640) sono più dei giorni veri (4279): col tetto la probabilità con sconto è 0,87 e 0,85, ancora sopra 0,80; l'esito non cambia. (2) Non ho potuto usare `git log` sulle regole (l'area stock blocca la storia di git): mi sono fidato del commit 465167a scritto nel brief.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte.

## Domande aperte
1. Dispersione V dello sconto N=20: ho usato i 18 Sharpe della 34 più i 2 di questa prova; le regole non lo dicono. Non cambia l'esito.
2. «Ogni anno positivo» è fallita da tutta la famiglia con la regola in vigore (media annua; il composto dà gli stessi anni negativi).
3. Formula della varianza realizzata: media dei quadrati dei log-rendimenti × 252, senza togliere la media: è la mia lettura alla lettera di «rendimenti logaritmici × 252»; differisce dalla 34 (deviazione standard, rendimenti semplici).

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (righe 1-11).
