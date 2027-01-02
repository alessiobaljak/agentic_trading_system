# Prova 364: vendere più in alto le fiammate dei titoli molto variabili (ordine limite sopra la chiusura)
Scritta il 2 gennaio 2027 (scout delle azioni), prima di ogni calcolo. Nessun rendimento guardato: solo conteggi di segnali, ordini riempiti e sedute tenute (2019 e 2022). **In fila dopo la 363**: il conto a mente è al limite.

## Perché dovrebbe funzionare, e la fonte
* Fonte: strategia «CRASH» di Larry Connors (in «Buy the Fear, Sell the Greed», 2018), elencata nel progetto GitHub `deodeveloper/larryconnors-trading`. Le regole in cifre vengono dal riassunto di EdgeRater
  (https://academy.edgerater.com/crash-strategy-signals-and-backtesting/), letto solo nell'estratto della ricerca sul web (il libro non è stato letto).
* Chi paga: chi rincorre un titolo già salito e molto variabile, di solito piccoli investitori attirati dalla fiammata; i professionisti che potrebbero venderlo hanno limiti di rischio e prestito caro, quindi l'eccesso dura qualche seduta.
* Dichiarato dalla fonte (non verificato, periodo e spese non noti): con limite 5% e uscita a 30, circa 72 operazioni su 100 in guadagno e 5% medio per operazione.
* Parenti (solo nomi): 152 (corti sui crolli d'apertura con ordini limite), 112, 18 e 21 (famiglie di segnali), 282 e 305 (pause di borsa). Nella crypto esistono parenti sulle fiammate, altro mercato. Domanda diversa: **su azioni molto variabili,
  un ordine limite di vendita allo scoperto sopra la chiusura il giorno dopo un ConnorsRSI estremo, uscita quando rientra**.

## Dati
Gli stessi della prova 363 (barre di casa più massimo, minimo e apertura di Alpaca; stessi controlli, stesso codice di conteggio `ricerca/dati/p363/tmp/conta.py`). Scarico per anno solo di chi ha un giorno che passa i filtri (97 serie nel 2019, 249 nel 2022),
mai oltre il 31/12/2024. Prestito: colonna `facile_prestito` di `titoli_alpaca.csv` (è quella di oggi).

## Universo (al giorno del segnale)
Come la 363 (società, niente fondi, niente titoli di prova), ma prezzo grezzo sopra 5 $ e media a 21 sedute di almeno **1.000.000** di azioni scambiate.

## Segnale (noto dopo la chiusura di t)
1. Variabilità a 100 giorni (scarto dei rendimenti giornalieri composti, moltiplicato per radice di 252) almeno 100%.
2. ConnorsRSI(3,2,100), definito come nella 363, almeno 90.

## Entrata, uscita, quote
* La sera di t, ordine limite di **vendita allo scoperto valido solo t+1**, al 5% sopra la chiusura di t. Riempito solo se il massimo di t+1 va sopra il limite; se l'apertura è già sopra, il prezzo è l'apertura.
* 10 posti, ciascuno il 10% del conto, azioni intere; ordini solo per i posti liberi, ai ConnorsRSI più alti; mai due posizioni sullo stesso titolo.
* Uscita: alla prima chiusura, dal giorno dell'entrata, con ConnorsRSI sotto 30, si ricompra **all'asta d'apertura del giorno dopo**. Nessun limite di perdita (come la fonte): la chiusura forzata per margine di `stock/README.md` va applicata ogni giorno.
* Regola SEC 201: se t o t+1 seguono un calo del 10% nella seduta, vale lo stesso perché il limite sta sopra il prezzo; si conta quante volte capita.
* Spese: scarto 0,05% in entrata; prestito 3% l'anno sul valore vero; dividendi pagati; asta senza scarto più 0,0043 $ per azione; tasse di vendita.

## Versioni (due, la fissata è la A)
* **A (fissata)**: limite 5%, uscita sotto 30. * B: limite 3%.
Accanto, solo informazione: A senza i titoli che oggi non sono facili da prestare; prestito zero; prestito cinque volte più caro (se cambia l'esito si scrive in cima).
**Attenzione**: dei riempimenti contati sono facili da prestare oggi solo il 30% (2019) e il 58% (2022). Se senza i difficili l'esito cambia, la strategia non si può fare.

## Lettura ed esame (scritti prima)
* 2016-2024 (2016 da metà anno). Confronto: SPY con dividendi, stessi giorni.
* Più dello SPY con discesa non peggiore; le due probabilità almeno 0,80 (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=2`).
* **Esame intero**: nessun anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80 (`ricerca/giudizio.py`).
* Segnale rimescolato (200 giri): stessi giorni e numero di ordini, titoli presi a caso fra quelli scaricati che quel giorno hanno variabilità almeno 100% e 1.000.000 di azioni; passa il criterio al massimo in 5 giri su 100.
* 2025-2026, solo se passa tutto: A batte lo SPY con discesa non peggiore, nessuno dei due anni in perdita oltre gli interessi, almeno 50 operazioni.
* La fa fallire: pochi titoli che raddoppiano mentre sono venduti (un posto che quintuplica toglie il 40% del conto); anni di forte salita speculativa (2020-2021); il prestito.

## Coerenza con l'esame
Non tiene la borsa sotto: è solo venduta, in media 1-2,5 posti, quindi un anno di borsa in forte discesa la aiuta; il pericolo sono gli anni di febbre al rialzo.

## Conto a mente
53 operazioni nel 2019 e 122 nel 2022 (circa 90 l'anno) × 10% del conto. La fonte dice 5% a operazione; prendendone un terzo (1,7%): 90 × 1,7% × 10% = circa 15%, meno 0,5 di prestito, più circa 2 di interessi: circa 16% contro uno SPY medio di 13-15%. Al limite.

## Casi contati
| Anno | giorni-titolo che passano i filtri (titoli) | operazioni A | B | ordini A | sedute tenute A |
|---|---|---|---|---|---|
| 2019 | 191 (95) | 53 | 62 | 141 | 5,4 |
| 2022 | 530 (247) | 122 | 157 | 300 | 5,0 |
**Minimo**: A almeno 350 operazioni nel 2016-2024 e almeno 25 in ogni anno intero 2017-2024. Nessun prezzo grezzo sopra 1.000 $: con 10.000 $ si aprono tutte.

## Dieci casi letti a mano (2019, A): chiusura di t -> massimo di t+1
NBEV 9/1 6,10 -> 6,45; PGEN 12/6 6,53 -> 7,07; NXH 9/9 19,47 -> 21,50; CRC 9/9 10,21 -> 11,86; CPRX 10/9 6,92 -> 7,67; MGI 11/9 6,11 -> 6,70; PCG 4/11 7,08 -> 7,99; CLVS 27/11 12,41 -> 16,62; SSI 9/12 7,09 -> 7,60; RAD 20/12 14,03 -> 15,48.
Fiammate vere. Nel 2022 ce ne sono di violentissime (AGIG 7/3 113 -> 166, poi 69 in giornata; AMTD 2/8): sono il rischio da guardare, e i loro prezzi vanno controllati contro le aste.
