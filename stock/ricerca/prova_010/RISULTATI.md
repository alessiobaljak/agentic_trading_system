# Prova 10: il rimbalzo della settimana fra 12 fondi settoriali, RISULTATI (12 dicembre 2026)

Codice: `prova.py` (esame importato da `prova_001/esame.py`, non modificato); numeri completi in `risultati/risultati.json`; serie giornaliere in `risultati/serie_*.csv`; registro `varianti.csv` (6 righe: 3 varianti su Yahoo, 3 su Alpaca di confronto). Scelte in `VERIFICA.md` (scritto prima del calcolo). Non giudico la credibilità. Famiglie = 1, Sharpe su 252 giorni senza tasso senza rischio. Periodo 2000-2024 (fino al 31/12/2024, periodo chiuso intatto).

## Esito secondo l'esame scritto prima: nessuna delle 3 varianti passa (non promettente).

| Variante | Dal | Giorni | Rend. annuo (composto) | Sharpe | Discesa max | t robusto | Prob. non fortuna | Prob. 10 famiglie (non verdetto) | Anni non positivi |
|---|---|---|---|---|---|---|---|---|---|
| 1 K=3 | 2000-06-12 | 6177 | -0.38% | -0.00 | -32.3% | -0.00 | 0.50 | 0.06 | 13: 2002,2004,2006,2007,2010,2011,2012,2013,2016,2019,2021,2022,2023 |
| 2 K=3 con filtro SPY agitato | 2001-07-02 | 5911 | 0.58% | 0.12 | -20.8% | 0.68 | 0.75 | 0.19 | 10: 2002,2006,2007,2009,2011,2015,2016,2018,2019,2022 |
| 3 K=2 | 2000-06-12 | 6177 | -1.39% | -0.07 | -49.7% | -0.41 | 0.34 | 0.02 | 13: 2002,2006,2007,2011,2012,2013,2015,2016,2017,2018,2019,2021,2023 |

## Confronto con lo SPY (apertura-apertura, stessi giorni) e regressione

| Variante | Sharpe SPY | Prob. battere SPY | Beta | Alfa annuo | t alfa (semplice / robusto) | Giorni in guadagno | Passa tutto |
|---|---|---|---|---|---|---|---|
| 1 K=3 | 0.49 | 0.003 | 0.08 | -0.77% | -0.44 / -0.51 | 49.3% | no |
| 2 K=3 con filtro SPY agitato | 0.55 | 0.009 | 0.07 | 0.10% | 0.08 / 0.09 | 23.0% | no |
| 3 K=2 | 0.49 | 0.001 | 0.10 | -1.71% | -0.78 / -0.90 | 49.7% | no |

## I 5 anni peggiori (composto) e gli ultimi 5 anni (2020-2024)

* 1 K=3: peggiori 2002 -15.7%, 2016 -5.6%, 2021 -5.0%, 2006 -4.6%, 2012 -4.4%. 2020-2024: annuo -0.71%, Sharpe -0.02, discesa -17.3%, t robusto -0.05, anni non positivi [2021, 2022, 2023].
* 2 K=3 con filtro SPY agitato: peggiori 2002 -9.7%, 2009 -3.6%, 2019 -3.5%, 2018 -2.8%, 2011 -2.4%. 2020-2024: annuo 2.00%, Sharpe 0.30, discesa -11.9%, t robusto 0.76, anni non positivi [2022].
* 3 K=2: peggiori 2002 -22.7%, 2021 -13.3%, 2016 -8.2%, 2023 -5.4%, 2013 -5.1%. 2020-2024: annuo -2.05%, Sharpe -0.11, discesa -25.1%, t robusto -0.26, anni non positivi [2021, 2023].

## Confronto Alpaca 2016-2024 (informativo; il verdetto è su Yahoo)

| Variante | Giorni | Sharpe Alpaca | Sharpe Yahoo stesso periodo | Annuo Alpaca | Correlazione giornaliera |
|---|---|---|---|---|---|
| 1 K=3 | 2253 | -0.04 | -0.06 | -0.66% | 0.997 |
| 2 K=3 con filtro SPY agitato | 1988 | 0.09 | 0.07 | 0.35% | 0.995 |
| 3 K=2 | 2253 | -0.17 | -0.24 | -2.23% | 0.998 |

Le due fonti dicono la stessa cosa (correlazione sopra 0,99, stesso segno; differenze piccole nelle aperture).

## Controlli dati
Yahoo: nessuna apertura a zero o vuota; buchi oltre 4 giorni solo 2001-09-17, 2007-01-03, 2012-10-31 (chiusure note), uguali in tutti i fondi. Salti di chiusura oltre 15% in un giorno: XLE (2008-10-13, 2008-10-28, 2020-03-09, 2020-03-24), XLF (sei giorni 2008-2009), XLK e QQQ (2001-01-03), tutti giorni veri di crisi, lasciati. Salti apertura-su-chiusura oltre 15%: XLB 2020-03-16, XLE 2020-03-09, XLF 2008-09-19 e 2020-03-16 (apertura aggiustata di un fondo: possibile imprecisione di Yahoo nelle aperture di giorni di crisi, non corretta). Nessuna riga scartata per buchi.

## Implementazione
`stock/ricerca/prova_010/prova.py`; commit: non committato da me (scrivo solo in questa cartella). Seme: nessun elemento casuale.

## Varianti provate
3 (le 3 scritte), su Yahoo; più le stesse 3 su Alpaca come confronto. Nessuna variante non scritta eseguita. Registro: `varianti.csv`.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Anomalie
Nessun errore di motore. Il costo medio per operazione non è calcolato a parte (le regole non lo chiedono): è dentro la serie netta. Variante 1 e 3 hanno rendimento lordo-netto vicino a zero: i costi (circa 0,03% per scambio più prestito 0,0004%/giorno su metà del capitale) non sono la causa principale.

## Domande aperte e letture scelte
Tutte in `VERIFICA.md` (punti 1-11): universo fisso a 12 fondi con partenza 12 giugno 2000 (IWM nato il 26 maggio 2000), gambe alla deriva dentro la settimana, ultimo giorno fuori dal periodo chiuso non fatto (ultimo giorno 30 dicembre 2024), costo delle aste 0,01% come scritto, probabilità a 10 famiglie con varianza 1/(giorni efficaci−1). Domanda: con l'universo ridotto prima di giugno 2000 (senza IWM) cambierebbe qualcosa? Non provato (non scritto).

Nota Alpaca: i dati Alpaca restituiti cominciano nel gennaio 2016 (2264 giorni per fondo, non dal 2015): la variante 2 su Alpaca ha 1988 giorni (parte quando i 252 giorni di riscaldamento ci sono, circa 2017); le varianti 1 e 3 partono il 19 gennaio 2016. Il confronto con Yahoo è fatto sui giorni comuni.
