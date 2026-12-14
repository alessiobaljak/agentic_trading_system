# Prova 47: miscela dei segnali scelti sul 1995-2015, tenuta nel 2016-2024 (14 dicembre 2026)

## Riepilogo
**Nessuna delle 10 miscele passa l'esame: esito non promettente.** 7 su 10 hanno Sharpe netto negativo; le due migliori (V-B, M2 e M3) hanno
Sharpe netto 0,45-0,46, t robusto 1,4-1,5, probabilità con sconto 0,01, e perdono contro lo SPY (Sharpe 0,95 sul 2016-2024).
Senza costi le miscele danno Sharpe 0,5-1,1 (anche V-A M3 1,07), ma sotto lo SPY o poco sopra e senza t da 3: il costo (0,30% al mese, moltiplicato per la
leva di 1,5-3,4 della riscalatura al 10% di volatilità) mangia tutto. Con costo 0,60% tutte negative tranne V-B M2 (-0,02).

## La prova come è scritta
`REGOLE.md` (commit 9209d07 dal brief). Dato: stessi portafogli LS della prova 46, V-A `ex_nyse_p20_me` e V-B `deciles_vw`; scelta con i soli mesi
1995-2015; esame sul 2016-2024 (108 mesi), scala di tempo: **mesi**. Letture in `VERIFICA.md` (scritta prima di ogni rendimento 2016-2024).

## Implementazione
`p47_comune.py` (miscele e scelta), `scelta.py` (scrive `pesi.csv`, impronta 7580368c34783385, prima di ogni calcolo del 2016-2024),
`prova.py` (esame), `test_prova047_pesi.py` (4 test passati: i pesi non cambiano cancellando i dati dal 2016; pesi.csv uguale al ricalcolo sul solo
passato; 2025 tagliato; somma pesi 1). Riuso senza modifiche: `prova_046/p46_esame.py`, `prova_046/prova.spy_mensile`, `prova_046/tabella.csv` (solo letto), `vault.taglia`.
Codice non committato (come chiesto); commit del brief 9209d07.

## Varianti provate
10 (5 per versione), tutte registrate in `varianti.csv` (sola aggiunta, 11 righe con intestazione, seme 0). Nessuna variante fuori elenco.
Segnali ammessi (almeno 180 mesi e media lorda positiva nel 1995-2015): V-A 183 su 212, V-B 149 su 179.

## Risultati (2016-2024, netto 0,30% al mese, volatilità obiettivo 10%; sconto N = 646)
Sharpe SPY 0,949 sui 108 mesi (0,996 sui mesi allineati, vedi anomalie).

| miscela | segnali | Sharpe netto | t robusto | anni negativi | prob. con sconto | prob. batte SPY | Sharpe costo 0 / 0,6% | Sharpe 2008-2015 |
|---|---|---|---|---|---|---|---|---|
| M1 V-A | 183 | -0,23 | -0,51 | 6 | 0,001 | 0,004 | 0,87 / -1,33 | -0,39 |
| M2 V-A | 20 | -0,48 | -1,08 | 6 | 0,000 | 0,001 | 0,50 / -1,46 | 0,42 |
| M3 V-A | 50 | -0,05 | -0,13 | 6 | 0,000 | 0,002 | 1,07 / -1,16 | 0,17 |
| M4 V-A | 183 | -0,62 | -1,36 | 6 | 0,000 | 0,001 | 0,83 / -2,08 | -0,81 |
| M5 V-A | 183 | -0,07 | -0,20 | 6 | 0,000 | 0,001 | 0,77 / -0,90 | -0,33 |
| M1 V-B | 149 | -0,16 | -0,45 | 6 | 0,000 | 0,001 | 0,83 / -1,14 | -0,25 |
| M2 V-B | 20 | 0,45 | 1,49 | 2 (2017, 2021) | 0,010 | 0,042 | 0,92 / -0,02 | 0,79 |
| M3 V-B | 50 | 0,46 | 1,43 | 4 | 0,011 | 0,045 | 1,13 / -0,22 | 0,51 |
| M4 V-B | 149 | -0,41 | -1,11 | 6 | 0,000 | 0,000 | 0,72 / -1,54 | -0,49 |
| M5 V-B | 149 | -0,13 | -0,42 | 7 | 0,000 | 0,000 | 0,54 / -0,79 | -0,32 |

Sconto: S0 annuo 1,18 (dispersione V di 557 serie: 0,378 annua; accanto con V di tutte le serie S0 1,31, esito uguale). Condizioni passate: nessuna miscela passa
t da 3, probabilità 0,80 o batte lo SPY; ogni anno positivo: nessuna. Altri numeri (rendimento annuo, volatilità reale, peggior mese, probabilità senza sconto): `tabella.csv`; serie mensili: `serie_mensili.csv`.
Costo medio: 0,30% al mese sul lordo, ossia 0,66-1,0% al mese dopo la leva (k da 1,46 a 3,40, in `pesi.csv`).

## Variante migliore e sensibilità
V-B M2 (20 segnali) e V-B M3 (50) sono vicine fra loro (Sharpe 0,45 e 0,46): ma tutte le altre varianti vicine di V-B/V-A sono negative; la variante migliore dipende dalla
versione e non si ripete in V-A (M2 V-A -0,48). Nessuna conferma: il risultato è rumore attorno a zero.

## Anomalie e possibili errori
* **Allineamento con lo SPY ereditato dalla prova 46**: le date OAP sono l'ultimo giorno di borsa del mese, quelle dello SPY l'ultimo giorno del calendario; `misure` allinea
  con `reindex` e tiene solo 76 mesi su 108 (Sharpe SPY 0,996 su quei mesi, 0,949 su tutti). Non cambia nessun esito (la migliore ha 0,46), ma la stessa
  svista è anche nella prova 46: da correggere per le prove future (non l'ho corretta: non è mio il file).
* Il pivot per versione ha lasciato i segnali con mesi vuoti: contano come assenti (regola 8).
* La leva implicita (k fino a 3,4) fa costare le miscele più di quanto scritto in modo naturale; è la lettura 7 di `VERIFICA.md`.

## Varianti non previste che propongo (non eseguite)
Costo ridotto (la miscela incrocia gli ordini fra segnali: costo vero da misurare in fase 2 solo per chi passa); miscela solo dei segnali con t robusto del 1995-2015 sopra una soglia; miscela senza riscalatura (costo non moltiplicato).

## Domande aperte
1. La riscalatura al 10% moltiplica anche il costo (lettura 7): è quello voluto, o il costo andava applicato dopo la riscalatura (costo più basso, Sharpe più alto di poco)?
2. Correggo l'allineamento mensile con lo SPY nella prova 46 e in quelle future (data per mese invece che per giorno)?
3. Per M5, 36 mesi con minimo 24 validi e miscela a zero se nessuno è acceso: lettura mia, non scritta.

## Letture scelte
Vedi la tabella di `VERIFICA.md` (16 voci), tutte decise prima di calcolare il 2016-2024.
