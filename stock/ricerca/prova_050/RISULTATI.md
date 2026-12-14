# Prova 50: gli indici Cboe delle strategie su opzioni e i segnali dalle opzioni mai usati (14 dicembre 2026)

## Riepilogo
* **Parte A (indici tenuti al posto dello SPY): nessuna variante promettente.** Tutte e 6 hanno Sharpe sotto quello dello SPY sugli stessi giorni, e la differenza mensile con lo SPY è negativa
  (da -0,41% a -1,12% al mese, t da -2,6 a -3,8). Il premio sulla vendita di put c'è (PUT: Sharpe 0,46, 5,6% l'anno) ma rende meno dello SPY; CNDR e BFLY non rendono (0,0% e -2,9% l'anno).
* **Parte B (segnali per lo SPY): nessuna variante promettente.** La migliore per probabilità è B3 (VIX9D sopra VIX, fuori): Sharpe 0,72, discesa massima -17,1% contro -33,7% dello SPY, ma lo SPY sugli stessi giorni ha Sharpe 0,84 (probabilità di batterlo 0,32).
  B1 (VVIX) è la più vicina allo SPY (Sharpe 0,62 contro 0,61; probabilità di batterlo 0,52). Solo B2 (SKEW) ha il t robusto sopra 3 (3,03). Nessuna ha ogni anno positivo (il 2022 è negativo in tutte le A e quasi tutte le B).
* 11 varianti provate, 0 fallite. Esito secondo l'esame scritto prima: **non promettente per tutte e 11**. Il verdetto di credibilità non spetta a me; il periodo chiuso non si apre.
* B3 non è della famiglia della 36 (correlazione dei voti con V1: 0,09, sotto 0,9).

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `REGOLE.md` (commit 5727c66 indicato nel brief; non verificato con `git log`, bloccato dall'area). Citazioni: «Parte A: l'indice tenuto al posto dello SPY (6 varianti, nessun segnale)»; «Costo: **0,10% al mese** per la ruota delle opzioni»;
«Parte B: segnali per lo SPY (5 varianti) [...] decisione alla chiusura di t, ordine all'**asta di chiusura di t+1** (un giorno di ritardo); SPY comprato o fuori (contante a zero); costo 1,5 punti base per lato più tassa SEC sulle vendite»;
«11 varianti, sconto **N = 44**, Sharpe netto, t robusto da 3, probabilità che non sia fortuna almeno 0,80, ogni anno solare positivo, batte lo SPY con probabilità almeno 0,80».
Scala di tempo: giorni di borsa (252 l'anno; non 365). A: rendimento giornaliero dell'indice, costo di ruota nell'ultimo giorno di borsa del mese. B: segnale a chiusura t, ordine a chiusura t+1, peso dal rendimento di t+2. Letture e correzioni: `VERIFICA.md`.

## Implementazione (file, commit)
`scarica.py` (Cboe con rinvio 307; PUTW da Alpaca perché Yahoo risponde 404; dati in `dati/p50_*`, tagliati al 31/12/2024 prima di salvare), `prova.py`, `test_prova050_motore.py` (4 test passati), `VERIFICA.md`, `varianti.csv`, `risultati/` (`serie_nette.csv.gz`, `risultati.json`), `RISULTATI_AUTO.md` (tabelle complete).
Codice riusato senza modifiche: `prova_036/prova.py` (misure, voti, `p_con`), `prova_001/esame.py`, `prova_018/conto.py`, `vault.py`. Commit di partenza f5722e2; il codice della prova non è committato (come richiesto). Seme 0 (nessuna casualità).
Lancio: `python3 -m stock.ricerca.prova_050.prova` (la seconda volta `--riesegui`).

## Varianti provate
11 varianti: A1 PUT, A2 BXM, A3 WPUT, A4 CNDR, A5 BFLY, A6 CLL; B1 VVIX z>1 fuori, B2 SKEW z>1 fuori, B3 VIX9D>VIX fuori, B4 COR3M z>0 dentro, B5 put/call azioni (media 10 giorni) z>0 dentro. Fallite: 0.
Registro: `stock/ricerca/prova_050/varianti.csv`, in sola aggiunta: 23 righe = 11 del primo lancio + 1 riga «ANNULLATE» + 11 del ricalcolo (vedi Anomalie, punto 1). Valgono le ultime 11.
Sconto: N = 44 = 11 + 33 Sharpe netti delle prove 34, 36, 40, 41, 42 (18+2+4+5+4); V = dispersione dei 44 Sharpe: 0,271; Sharpe di confronto 0,60.

## Risultati
Sharpe su 252 giorni, netto di costi. «dd» = discesa massima. Costo medio: A 0,48 punti base al giorno (0,10% al mese); B tra 0,09 e 0,24. Tabella completa e conti accanto: `RISULTATI_AUTO.md`.

| variante | inizio | giorni | Sharpe | Sharpe SPY | annuo comp. | annuo SPY | discesa max | dd SPY | t robusto | giorni eff. | p sconto N=44 | p batte SPY | anni non pos. (media / composto) | beta | cambi/anno | costo bp/giorno | promettente |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1_PUT | 2007-01-04 | 4529 | 0.46 | 0.60 | 5.6% | 10.3% | -37.7% | -55.2% | 2.37 | 6694 | 0.23 | 0.25 | 2008,2018,2022 / 2008,2018,2022 | 0.63 | 0.0 | 0.48 | no |
| A2_BXM | 2002-03-25 | 5733 | 0.39 | 0.57 | 4.5% | 9.4% | -41.0% | -55.2% | 2.25 | 8361 | 0.11 | 0.16 | 2002,2008,2018,2020,2022 / 2002,2008,2018,2020,2022 | 0.66 | 0.0 | 0.48 | no |
| A3_WPUT | 2006-02-01 | 4761 | 0.30 | 0.61 | 2.9% | 10.5% | -28.9% | -55.2% | 1.52 | 6595 | 0.06 | 0.06 | 2008,2014,2015,2018,2020,2022 / 2008,2014,2015,2018,2020,2022 | 0.54 | 0.0 | 0.48 | no |
| A4_CNDR | 2006-01-04 | 4780 | 0.04 | 0.61 | 0.0% | 10.5% | -29.7% | -55.2% | 0.19 | 6058 | 0.00 | 0.00 | 2008,2010,2012,2013,2014,2016,2018,2020,2021,2022 / 2008,2010,2012,2013,2014,2016,2018,2020,2021,2022 | 0.13 | 0.0 | 0.48 | no |
| A5_BFLY | 2006-01-04 | 4780 | -0.19 | 0.61 | -2.9% | 10.5% | -62.1% | -55.2% | -0.91 | 5643 | 0.00 | 0.00 | 2008,2010,2012,2013,2014,2016,2017,2018,2019,2020,2022,2023 / 2008,2010,2012,2013,2014,2016,2017,2018,2019,2020,2022,2023 | 0.06 | 0.0 | 0.48 | no |
| A6_CLL | 2008-08-27 | 4114 | 0.47 | 0.66 | 5.4% | 11.9% | -29.1% | -47.0% | 2.10 | 5046 | 0.28 | 0.20 | 2008,2009,2011,2015,2022 / 2008,2009,2011,2015,2022 | 0.44 | 0.0 | 0.48 | no |
| B1_VVIX_z_sopra_1_fuori | 2008-01-04 | 4277 | 0.62 | 0.61 | 8.5% | 10.7% | -40.6% | -51.5% | 2.77 | 5059 | 0.53 | 0.52 | 2008,2015,2018,2022 / 2008,2015,2018,2022 | 0.56 | 19.0 | 0.12 | no |
| B2_SKEW_z_sopra_1_fuori | 2001-10-09 | 5847 | 0.54 | 0.58 | 8.2% | 9.6% | -42.7% | -55.2% | 3.03 | 7839 | 0.37 | 0.42 | 2001,2002,2008,2018,2022 / 2001,2002,2005,2008,2011,2018,2022 | 0.82 | 27.5 | 0.17 | no |
| B3_VIX9D_sopra_VIX_fuori | 2011-01-06 | 3519 | 0.72 | 0.84 | 7.6% | 13.6% | -17.1% | -33.7% | 2.84 | 3934 | 0.67 | 0.32 | 2011,2015,2022 / 2011,2015,2022 | 0.42 | 37.9 | 0.24 | no |
| B4_COR3M_z_sopra_0_dentro | 2007-01-05 | 4528 | 0.47 | 0.59 | 6.8% | 10.3% | -48.7% | -55.2% | 2.48 | 7098 | 0.24 | 0.25 | 2008,2011,2018,2022 / 2008,2011,2018,2022 | 0.76 | 19.6 | 0.12 | no |
| B5_putcall_azioni_10g_z_sopra_0_dentro | 2007-11-16 | 2993 | 0.27 | 0.50 | 3.2% | 8.2% | -39.1% | -53.9% | 1.25 | 5255 | 0.07 | 0.15 | 2008,2009 / 2008,2009,2011 | 0.71 | 14.8 | 0.09 | no |


Mesi con costo di ruota (A): PUT 216, BXM 274, WPUT 227, CNDR 228, BFLY 228, CLL 197 (date di fine mese dello SPY).
Discesa nel 2008 (anno solare, SPY -47,6%): PUT -35,9%, BXM -37,0%, WPUT -28,9%, CNDR -10,8%, BFLY -13,3%, CLL -18,9% (SPY dal 2008-08: -41,7%), B1 -26,4%, B2 -39,0%, B4 -40,0%, B5 -39,1%. Nel 2020 (SPY -33,7%): PUT -29,0%, BXM -30,3%, WPUT -25,8%, CNDR -13,2%, BFLY -8,5%, CLL -15,0%, B1 -9,4%, B2 -32,4%, B3 -9,5%, B4 -28,3%.
Le vendite di put non proteggono nel 2008 né nel 2020 (la parte A è lunga e vende volatilità, come scritto nelle regole).
Beta sullo SPY: PUT 0,63, BXM 0,66, WPUT 0,54, CNDR 0,13, BFLY 0,06, CLL 0,44, B1 0,56, B2 0,82, B3 0,42, B4 0,76, B5 0,71.
Probabilità senza sconto (solo contro lo zero): 0,89-1,00 per tutte tranne CNDR 0,58 e BFLY 0,18: il premio sulle put c'è, ma non batte lo SPY e lo sconto lo toglie.
PUTW contro PUT dal 25/2/2016 (2228 giorni): PUTW 7,7% l'anno, PUT 8,4%, differenza -0,70% l'anno, correlazione giornaliera 0,94, errore di replica 4,6% annuo, Sharpe 0,64 contro 0,70: l'ETF reale perde circa 0,7 punti l'anno sull'indice, a parte i costi di ruota che ho tolto all'indice.
Correlazione con la prova 36 (V1): da 0,10 (BFLY) a 0,78 (B1); con la prova 40 (X1..X4) tra 0,08 e 0,75 (tabella accanto): le varianti B1, B2, B4, B5 e le A con la put venduta sono in gran parte SPY (correlazione 0,6-0,8 con V1).

## Variante migliore e sua sensibilità alle varianti vicine
Migliore per probabilità con sconto e per Sharpe: **B3** (Sharpe 0,72; t robusto 2,84; p con sconto 0,67; p di battere lo SPY 0,32; anni non positivi 2011, 2015, 2022; discesa -17,1%; 3519 giorni dal 6/1/2011).
Il suo Sharpe non batte però lo SPY sugli stessi giorni (0,84): guadagna meno (7,6% contro 13,6% l'anno) con meno rischio. Variante più vicina allo SPY per rendimento corretto: B1 (p batte lo SPY 0,52).
Non ci sono parametri da variare (le regole non ne prevedono): le «varianti vicine» sono le altre 10 e nessuna passa neanche una delle condizioni di battere lo SPY. Sensibilità alla lettura della dispersione V: con la V dei soli 11 la probabilità di B3 sale a 0,70, con N=100 scende a 0,55: l'esito non cambia mai.
Parte B vista dal 2008 (stessa variante): B2 Sharpe 0,60 (SPY 0,60), t 2,88; B4 0,47 (SPY 0,60); B5 0,26 (SPY 0,50): non cambia l'esito.

## Anomalie e possibili errori di motore o dati
1. **Errore mio, corretto e dichiarato**: nel primo lancio ufficiale A1_PUT partiva dal 2006, ma il file PUT ha una riga al giorno solo dal 3/1/2007 (prima 1 riga nel 2001 e 1 nel 2004); il mio riporto del livello dava un anno di rendimenti zero. Ho annullato (con una riga, non cancellando) le 11 righe e ricalcolato tutto con A1 dal 2007. Le altre 10 sono cambiate solo per la dispersione V dello sconto (0,01 al massimo).
2. PUTW non è più su Yahoo (404); usato Alpaca (`barre_alpaca`), serie dal 24/2/2016.
3. CLL: 44 giorni dello SPY senza dato (21 nel 2013), 3 date extra nei festivi (22/11/2018, 25/12/2018, 25/12/2019), e dal 2015 al 2019 6-12 giorni l'anno con livello identico al giorno prima (rendimento zero esatto): probabile dato non aggiornato dalla Cboe. WPUT: 49 giorni di rendimento zero in 19 anni. Non corretti.
4. SKEW: buco di 8 giorni nel settembre 2000: B2 si valuta dal 9/10/2001 (ultimo tratto continuo; lettura mia scritta prima di vedere B2). VVIX: 2006 scartato come scritto.
5. Il periodo di B2 (dal 2001) e di B3 (dal 2011) è diverso da quello delle altre: lo SPY di confronto è sugli stessi giorni, ma gli Sharpe fra varianti non sono sullo stesso intervallo.
6. Differenza fra la media annua e il composto per «anni non positivi»: B2 e B5 hanno anni (2005, 2011) con media positiva ma composto negativo (accanto nel file automatico).
7. Possibile errore delle regole: «PUT (1986)»: nel file è dal 1991 e giornaliero dal 2007. La correlazione di B3 con V1 (0,09) è molto più bassa del previsto per un segnale «che somiglia» alla 34: B3 è un interruttore raro (fuori solo quando VIX9D > VIX), V1 una media; è dichiarata, non l'ho indagata.

## Varianti non previste che proporrei (non eseguite)
* B3 con il VIX3M al posto del VIX (inversione 9 giorni contro 3 mesi) e B3 «fuori un giorno dopo» (l'ordine alla chiusura costa un giorno dopo il picco): solo se il proprietario vuole riaprire l'idea dell'inversione della curva di breve.
* PUT con ruota più rara (ogni 3 mesi, costo minore): il costo dello 0,10% al mese pesa 1,2 punti l'anno, ma PUT perde dallo SPY di 4,7 punti l'anno (10,3% contro 5,6%), quindi non cambierebbe l'esito.

## Domande aperte
* La dispersione V per lo sconto N = 44: ho letto «33 varianti delle prove 34-42» come le 33 con serie giornaliera sullo SPY (34, 36, 40, 41, 42); le prove 35, 37, 38, 39 non entrano. L'esito non cambia con altre letture provate (V dei soli 11, N = 100), ma la regola non lo dice.
* Parte B: periodo «dall'inizio disponibile di ogni serie» letto come «da quando il segnale è calcolabile» (B2 dal 2001, B3 dal 2011). Va bene o si vuole una finestra comune 2008-2024 per tutte?
* Il costo di 0,10% al mese resta una stima da misurare sul demo, come scritto nelle regole.

## Elenco delle letture della regola che ho dovuto scegliere
Le 14 letture di `VERIFICA.md` (scala giornaliera a 252 giorni e costo nell'ultimo giorno di borsa di ogni mese per A; periodi; riporto dei dati fino a 5 giorni; z su 252 sedute che finiscono in t; B5 con media a 10 giorni e z su 252; correlazione di B3 con V1 su pesi; N e V; condizioni di «passa»; misure accanto) e le aggiunte dopo i primi controlli (PUT dal 2007, B3 dal 2011, SKEW buco 2000, riporto senza limite per la parte A, errore del primo lancio).
