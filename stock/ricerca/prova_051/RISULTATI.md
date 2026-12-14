# Prova 51: il volume delle vendite allo scoperto di ogni giorno (FINRA) - risultati (14 dicembre 2026)

## Riepilogo
**Esito secondo l'esame scritto prima: NON promettente. Nessuna delle 14 varianti passa.** Tutte e 14 hanno Sharpe netto negativo (da -0,36 a -1,98) e probabilita' con sconto N=14 pari a 0,00.
Migliore per Sharpe: 12_C_H10_spy (-0,36; t robusto -0,98; 4 anni non positivi; probabilita' di battere lo SPY 0,00; SPY nello stesso periodo Sharpe 0,85).
Senza costi le varianti stanno tra -0,06 e +0,26: il segnale non ha un guadagno lordo che sopravviva ai costi (0,05% per lato, giri di 2-4 punti base al giorno). Anche il «contrario» (varianti 13-14) e' negativo (-1,29 e -1,02): non e' un segno invertito, e' assenza di segnale.
Dati: 1615 file FINRA su 1.615 giorni (0 mancanti, 0,00%, sotto la soglia del 3%); quota di azioni-giorno dell'universo trovate nel file FINRA 96.4% (sopra il 90%).
**Anno 2018 solo parziale**: le serie A e B partono a ottobre 2018 (agosto 2018 + finestra), la C a gennaio-febbraio 2019. Gli anni 2018 di A e B contano come anno nell'esame (e risultano non positivi).

## La prova come e' scritta (citata) e scala di tempo
Regole: `REGOLE.md` (commit 879d1dc, non verificato con git log: blocco dell'area). «Quota corta del giorno: Q(s,t) = ShortVolume / TotalVolume, solo se TotalVolume almeno 10.000 azioni»; punteggi A (5 giorni meno i 60 prima), B (Q(t) meno media 60 giorni), C (20 giorni meno i 120 prima), 80% dei giorni;
«Alto = 10% con il punteggio piu' alto, basso = 10% con il piu' basso»; ordine all'asta di chiusura di t+1, tenuta H = 5 o 10 giorni con portafogli sovrapposti; forme pari, spy, contrario; costi 0,05% per lato (0,01% SPY), SEC 0,00206%, prestito 3%.
L'esame: Sharpe, t robusto da 3, probabilita' con sconto N=14 almeno 0,80, ogni anno positivo, battere lo SPY con probabilita' 0,80 (o l'alternativa per pari e contrario). Scala di tempo: giorni di borsa (252 l'anno), rendimenti giornalieri netti. Letture scelte: `VERIFICA.md` (scritta prima di ogni rendimento).

## Implementazione (file, commit)
`scarica.py` (FINRA, un file per giorno, pausa 0,5 s, 403 riprovato 3 volte con pause di 5 s; salvati i soli simboli dell'universo in `dati/p51_finra/`), `prova.py` (punteggi, motore della prova 18 `fabbrica`, esame `prova_001/esame.py`, sconto `prova_018/conto.py`),
`test_prova051_motore.py` (7 test passati: punteggi solo dal passato, regola dell'80%, definizioni di A, B, C, ritardo di un giorno, 403 contati, calendario 1.615 giorni). Commit: nessuno (non si committa; commit di partenza delle regole 879d1dc). Seme 51 (solo per le parita' dei piazzamenti).
Risultati completi: `risultati/risultati.json`, `risultati/serie_nette.csv.gz`, `risultati/correlazione_varianti.csv`.

## Varianti provate
14 (tutte e sole quelle delle regole), 0 fallite, 0 annullate. Registro: `varianti.csv` (14 righe piu' intestazione, in sola aggiunta).

## Risultati (tutti netti; periodo di sviluppo fino al 31/12/2024)
| variante | giorni | rendimento annuo composto | discesa max | Sharpe | Sharpe senza costi | t robusto | prob. sconto N=14 | prob. battere SPY | anni non positivi | beta | costo bp/giorno | Sharpe con prestito 6% / 10% | t su beta |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1_A_H5_pari | 1557 (da 2018-10-23) | -10.2% | -51% | -1.37 | -0.06 | -3.85 | 0.00 | 0.00 | 7 | -0.03 | 4.0 | -1.77 / -2.29 | -3.68 |
| 2_A_H10_pari | 1552 (da 2018-10-30) | -7.2% | -41% | -1.08 | -0.04 | -2.85 | 0.00 | 0.00 | 7 | -0.04 | 2.8 | -1.51 / -2.08 | -2.60 |
| 3_A_H5_spy | 1557 (da 2018-10-23) | -6.8% | -38% | -0.79 | +0.10 | -2.12 | 0.00 | 0.00 | 7 | -0.06 | 3.1 | -1.14 / -1.61 | -1.85 |
| 4_A_H10_spy | 1552 (da 2018-10-30) | -4.5% | -27% | -0.53 | +0.15 | -1.47 | 0.00 | 0.00 | 6 | -0.05 | 2.2 | -0.90 / -1.40 | -1.20 |
| 5_B_H5_pari | 1561 (da 2018-10-17) | -10.8% | -52% | -1.98 | -0.06 | -5.45 | 0.00 | 0.00 | 7 | -0.01 | 4.4 | -2.45 / -3.07 | -5.35 |
| 6_B_H10_pari | 1556 (da 2018-10-24) | -5.7% | -33% | -1.23 | +0.19 | -3.33 | 0.00 | 0.00 | 7 | -0.02 | 2.7 | -1.74 / -2.42 | -3.12 |
| 7_B_H5_spy | 1561 (da 2018-10-17) | -8.3% | -43% | -1.10 | -0.02 | -2.99 | 0.00 | 0.00 | 7 | -0.05 | 3.3 | -1.51 / -2.04 | -2.80 |
| 8_B_H10_spy | 1556 (da 2018-10-24) | -4.0% | -25% | -0.55 | +0.26 | -1.50 | 0.00 | 0.00 | 5 | -0.03 | 2.3 | -0.98 / -1.54 | -1.31 |
| 9_C_H5_pari | 1494 (da 2019-01-25) | -5.6% | -36% | -0.58 | +0.10 | -1.49 | 0.00 | 0.00 | 6 | -0.10 | 2.5 | -0.91 / -1.35 | -1.03 |
| 10_C_H10_pari | 1489 (da 2019-02-01) | -4.8% | -30% | -0.52 | +0.13 | -1.32 | 0.00 | 0.00 | 5 | -0.09 | 2.3 | -0.86 / -1.31 | -0.86 |
| 11_C_H5_spy | 1494 (da 2019-01-25) | -5.1% | -31% | -0.48 | +0.10 | -1.32 | 0.00 | 0.00 | 4 | -0.11 | 2.3 | -0.78 / -1.19 | -0.83 |
| 12_C_H10_spy | 1489 (da 2019-02-01) | -3.8% | -28% | -0.36 | +0.15 | -0.98 | 0.00 | 0.00 | 4 | -0.09 | 1.9 | -0.67 / -1.09 | -0.55 |
| 13_A_H5_contrario | 1557 (da 2018-10-23) | -9.6% | -49% | -1.29 | +0.03 | -3.60 | 0.00 | 0.00 | 5 | +0.03 | 4.0 | -1.68 / -2.20 | -3.80 |
| 14_A_H10_contrario | 1552 (da 2018-10-30) | -6.8% | -36% | -1.02 | +0.02 | -2.69 | 0.00 | 0.00 | 6 | +0.04 | 2.8 | -1.45 / -2.02 | -2.90 |

Lo SPY ha Sharpe tra 0,79 e 0,87 sugli stessi giorni. Rendimento nei 20 giorni peggiori dello SPY (somma dei rendimenti netti, accanto): da -0,05 a +0,11 (`risultati.json`, campo `rend_20_peggiori_spy_somma`): nulla di sistematico.
Correlazione fra le varianti: da -1,0 a 0,98 (le tenute 5 e 10 dello stesso segnale quasi uguali; pari e contrario di A sono opposte). I gruppi per correlazione sono 4.
Correlazione con le prove 18-22: nessuna di quelle prove ha candidate (0 su 0), quindi confronto con la variante di Sharpe piu' alto di 18, 20, 21, 22: tra -0,19 e +0,18 per le varianti pari 1, 5, 10 (vicino a zero).

## Variante migliore e sensibilita' alle varianti vicine
Migliore: 12_C_H10_spy (Sharpe -0,36). Le vicine: stessa C con tenuta 5 -0,48, C pari -0,52 e -0,58, A spy -0,53 e -0,79. La tenuta 10 batte sempre la tenuta 5 (meno giri, meno costi): il segno e' stabile e **tutto negativo**; con prestito 6% e 10% peggiora di molto. Non c'e' un'isola positiva.

## Anomalie e possibili errori di motore o dati
Nessun errore trovato. Note: i giorni FINRA sono 1.615 (le regole dicevano circa 1.610); nessun giorno mancante; tutti i simboli FINRA dell'universo si abbinano (1.927.148 righe). Il prestito al 3% e' ottimista per il lato alto, ma non cambia l'esito (gia' negativo). Gli Sharpe molto negativi di 1 e 5 vengono dai costi sui giri alti (scambio 0,56-0,65 del capitale al giorno), non da un segnale rovesciato: senza costi sono vicini a zero.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perche' forte: il segnale lordo e' nullo in entrambe le direzioni. Eventuale solo: tenute molto piu' lunghe (21-63 giorni) per ridurre i giri, ma il segnale lordo e' gia' zero e le regole dicono che la durata negli studi e' di qualche giorno.

## Domande aperte
1. Le regole di scrittura dicono «correlazione con le candidate delle prove 18-22»: nessuna e' candidata; ho usato la variante di Sharpe piu' alto di ciascuna (VERIFICA 12). Va bene?
2. Costo della gamba SPY: lettura prudente (comprata e venduta ogni giorno per 1/H), VERIFICA 9; cambia solo di circa 0,4 punti base al giorno.
3. Il commit 879d1dc delle regole non e' stato verificato con git log (blocco dell'area).

## Elenco delle letture delle regole che ho dovuto scegliere
Le 14 letture di `VERIFICA.md`: universo e abbinamento dei simboli; giorno mancante; Q con volume sotto 10.000 come dato mancante; finestre con regola dell'80%; alto e basso (minimo 100, parita' a seme 51); ritardo di un giorno con motore della prova 18; dollari per lato (peso 1 per lato); costi 0,05% su tutto l'universo; costo prudente dello SPY; 2018 parziale; esame (V = dispersione dei 14 Sharpe, alternativa per pari e contrario con t su beta); misure accanto; confronto con le prove 18-22; registro.
