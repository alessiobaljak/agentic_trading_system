# Prova 39: le prove 4, 6, 18, 21 e 31 rifatte con i costi misurati (13 dicembre 2026)

## Riepilogo
* 486 varianti rifatte (4: 3, 6: 3, 18: 111, 21: 252, 31: 117), nessuna fallita, ognuna con la stima di prima e con il costo misurato.
* **Controllo con la stima: differenza massima dello Sharpe 0,0 su tutte e cinque le prove** (a precisione piena, contro i file di risultati d'origine).
* **Nessuna variante cambia esito**: con la stima 0 candidate o passate, con il costo misurato 0. Con lo sconto a N = 486: 0 (probabilità massima 0,016).
* Il costo misurato **alza** lo Sharpe di tutte le varianti delle prove 18, 21 e 31 (entrate alla chiusura, più economiche della stima) e lo **abbassa** in tutte quelle delle prove 4 e 6 (entrate o uscite all'apertura, più care).
* Il t robusto massimo con il costo misurato è 1,47 (prova 4, variante 3): sotto 3 ovunque. Candidate: nessuna. La credibilità non si giudica qui.

## La prova come è scritta (citata) e scala di tempo
`prova_039/REGOLE.md`: «non si cambia nessuna regola né nessun segnale: si rifà lo stesso codice con il costo misurato al posto della stima»; costo per lato = valore di
`costi_per_fascia.csv` della fascia, del momento (chiusura o apertura), «media dei 9 anni», dimensione 10.000 $; fuori dalle 500 (prova 21): fascia 251-500 × 1,5.
Scala di tempo: giorni di borsa (252 l'anno), periodo di sviluppo fino al 31 dicembre 2024 (dati tagliati dai caricatori d'origine, controllo del periodo chiuso nei codici d'origine). Letture delle regole: `VERIFICA.md`.

## Implementazione (file, commit)
* `costi.py` (tabella e fasce), `lancia.py` (prove 18, 21, 31: codice d'origine non modificato, motore sostituito in memoria da una copia con una sola riga cambiata; per la 21 si imposta `motore.LATI`),
  `prove_4_6.py` (le funzioni dei costi di 4 e 6 prese dal sorgente d'origine con una sola riga cambiata, sostituzione controllata), `riepilogo.py`, `test_prova039_costi.py` (5 test, passano).
* Commit: nulla è stato committato da me; il commit delle regole (465aaae) non l'ho potuto verificare (la storia di git è bloccata per quest'area).
  Il registro riporta il commit corrente con la dicitura «codice non ancora committato».
* Costi usati (mezzo scarto + dimensione, media 9 anni, punti base): chiusura 1,52 / 1,75 / 2,09 / 2,51 (fasce 1-25, 26-100, 101-250, 251-500); apertura 2,77 / 4,06 / 5,87 / 7,65; prova 21: 3,76.

## Varianti provate
486 × 2 modi = 972 righe in `prova_039/varianti.csv` (sola aggiunta). Tabella completa per variante (Sharpe, rendimento, discesa, costo, t, probabilità, sconto N = 486, controllo): `risultati/tabella_486.csv`.
Risultati per prova in `risultati/p<N>_<modo>/` e `risultati/p4_6_<modo>.json`. Sensibilità sull'apertura (non nuove varianti): `risultati/p4_6_sens_apertura.json`.

## Risultati
Mediane per prova (stima → misurato); Sharpe annuo su 252 giorni; costo in punti base al giorno (per le prove 4 e 6 è calcolato dal loro codice, non per forza con la stessa definizione delle altre).

| prova | varianti | Sharpe mediano | rendimento annuo mediano | discesa mediana | costo medio al giorno | Sharpe sopra 0 | probabilità ≥ 0,80 | t robusto massimo | Sharpe sale in |
|---|---|---|---|---|---|---|---|---|---|
| 4 | 3 | 0,441 → 0,175 | 5,2% → 1,5% | -28% → -33% | 0,90 → 2,11 | 3 → 3 | 3 → 1 | 1,82 → 1,47 | 0 |
| 6 | 3 | -0,922 → -2,478 | -6,1% → -15,2% | -46% → -78% | 5,20 → 9,26 | 0 → 0 | 0 → 0 | -0,96 → -5,44 | 0 |
| 18 | 111 | -0,289 → -0,185 | -3,7% → -3,0% | -39% → -37% | 1,09 → 0,85 | 17 → 23 | 3 → 3 | 1,22 → 1,29 | 111 |
| 21 | 252 | -0,397 → -0,303 | -4,6% → -3,5% | -49% → -44% | 1,12 → 0,58 | 50 → 66 | 12 → 24 | 0,96 → 1,09 | 252 |
| 31 | 117 | -0,333 → -0,230 | -3,2% → -2,3% | -30% → -27% | 1,12 → 0,86 | 17 → 29 | 0 → 5 | 0,77 → 1,12 | 117 |

Variazione dello Sharpe (misurato meno stima): prova 18 mediana +0,07 (da +0,007 a +0,99); 21 mediana +0,08 (da +0,003 a +3,05); 31 mediana +0,10 (da +0,005 a +1,25); prova 4 da -0,28 a -0,14; prova 6 da -1,56 a -1,49.

Le prove 4 e 6 per intero (nessuna passa, né con la stima né con il costo misurato; il verdetto comprende beta e SPY):

| prova | variante | Sharpe stima | Sharpe misurato | rend. annuo | discesa | costo stima | costo misurato | t | probabilità |
|---|---|---|---|---|---|---|---|---|---|
| 4 | variante1 | 0,434 | 0,175 | 1,5% | -32,9% | 0,93 | 2,18 | 0,51 | 0,70 |
| 4 | variante2 | 0,441 | 0,159 | 1,2% | -33,0% | 0,90 | 2,11 | 0,46 | 0,68 |
| 4 | variante3 | 0,685 | 0,547 | 5,5% | -30,3% | 0,42 | 1,07 | 1,47 | 0,93 |
| 6 | 1 W=21 | -1,272 | -2,766 | -17,4% | -81,6% | 5,18 | 9,22 | -8,43 | 0,00 |
| 6 | 2 W=63 | -0,922 | -2,478 | -15,2% | -77,5% | 5,21 | 9,26 | -7,52 | 0,00 |
| 6 | 3 W=252 | -0,320 | -1,823 | -12,0% | -66,1% | 5,20 | 9,29 | -5,44 | 0,00 |

La prova 6 (la notte) ha Sharpe lordo positivo (0,64 / 1,08 / 1,59 per W = 21 / 63 / 252) ma il costo misurato (entrata all'asta di chiusura e uscita all'apertura, 9,3 punti base al giorno) lo azzera.

### Le prime 10 per Sharpe con il costo misurato (su tutte le 486)
| prova | variante | Sharpe stima | Sharpe misurato | rend. annuo | discesa | costo misurato | t | probabilità | probabilità a N = 486 |
|---|---|---|---|---|---|---|---|---|---|
| 4 | variante3 | 0,685 | 0,547 | 5,5% | -30,3% | 1,07 | 1,47 | 0,93 | 0,016 |
| 31 | 1 rimbalzo K3, tenuta 5 | 0,172 | 0,417 | 3,1% | -23,8% | 1,33 | 1,11 | 0,87 | 0,007 |
| 18 | 2 tendenza K252 S21, H5 | 0,383 | 0,406 | 5,7% | -28,9% | 0,76 | 1,29 | 0,90 | 0,002 |
| 21 | ASIMM, K=252, tenuta 21, quota 0,05, pari | 0,202 | 0,333 | 2,7% | -37,8% | 1,16 | 0,73 | 0,78 | 0,011 |
| 31 | 3 giorno K21, tenuta 5 | 0,226 | 0,329 | 2,9% | -22,3% | 1,04 | 1,12 | 0,87 | 0,000 |
| 18 | 2 tendenza K252 S21, H21 | 0,310 | 0,322 | 4,1% | -31,1% | 0,69 | 0,99 | 0,84 | 0,001 |
| 18 | 2 tendenza K252 S21, H1 | 0,271 | 0,316 | 4,1% | -28,9% | 0,93 | 1,02 | 0,84 | 0,001 |
| 31 | 1 rimbalzo K3, tenuta 21 | 0,187 | 0,301 | 1,2% | -11,0% | 0,51 | 0,97 | 0,84 | 0,000 |
| 31 | 3 giorno K21, tenuta 1 | 0,075 | 0,285 | 2,6% | -25,5% | 1,59 | 0,95 | 0,83 | 0,000 |
| 31 | 3 notte meno giorno K21, tenuta 5 | 0,161 | 0,278 | 2,1% | -14,9% | 1,02 | 1,04 | 0,85 | 0,000 |

### Quelle che cambiano esito
Nessuna: né passa/non passa (esame, beta, SPY), né candidata (con lo sconto della propria prova), né candidata a N = 486, in nessun verso. Candidate: nessuna.

## Variante migliore e sua sensibilità alle varianti vicine
Migliore con il costo misurato: prova 4 variante 3 (solo settimane agitate), Sharpe 0,547 (con la stima 0,685), t 1,47, probabilità a N = 486 pari a 0,016: non passa.
Vicine: varianti 1 e 2 della prova 4 a 0,175 e 0,159. Fra le prove 18, 21 e 31 le migliori fanno 0,42 (31), 0,41 (18, tendenza 252/21 tenuta 5), 0,33 (21); le tenute vicine della stessa tendenza fanno 0,32 e 0,32.
Nessuna ha t robusto sopra 1,5.

## Anomalie e possibili errori di motore o dati
* Nessun errore trovato. Controllo con la stima a differenza 0,0 (le sostituzioni del costo non toccano altro).
* Il costo dei titoli «fuori elenco» (senza posto nell'elenco del mese, per esempio al momento di una uscita) vale 251-500: non ho contato quante volte capita sui soli titoli scambiati.
* Prova 21: l'aumento massimo di Sharpe è +3,05 in una variante: con la stima costava 10-20 punti base per lato, il misurato è 3,8; effetto atteso, non un errore.
* Sensibilità (VERIFICA punto 16): con il costo di apertura messo uguale a quello di chiusura (la lettura più favorevole per le prove 4 e 6) gli Sharpe tornano quasi a quelli della stima (4: 0,434 / 0,440 / 0,686;
  6: -1,276 / -0,922 / -0,328) e nessun esito cambia. Per le prove 18, 21 e 31: il massimo Sharpe senza costi è 0,55 (18) e 0,65 (21) e il t robusto massimo con il costo misurato è 1,29 (18), 1,09 (21), 1,12 (31):
  nessuna lettura del costo porta una variante a t 3. Non ho rifatto la 21 con lo SPY a 0,0152%: non può cambiare un t di 1,1.

## Varianti non previste che proporrei (non eseguite)
* Misurare l'asta di apertura vera (non la finestra 10:00:00) e l'asta di chiusura vera, per le prove che entrano o escono lì (già nei suggerimenti della prova 30).
* Per la notte (prova 6): entrare a mercato poco prima della chiusura invece che all'asta; senza regole scritte non lo provo.

## Domande aperte
1. Il commit delle regole (465aaae) non l'ho potuto controllare (la storia di git è bloccata per l'area azioni): va bene fidarsi del brief?
2. «Apertura» del file dei costi = colonna 10:00:00 (VERIFICA punto 3): la sensibilità mostra che per le prove 4 e 6 non cambia l'esito.
3. La prova 21 usa lo stesso valore per le tre fasce (251-500 × 1,5 = 3,76 punti base), come scrivono le regole; i titoli dal 1001° in poi probabilmente costano di più.
4. Le prove 4 e 6 non hanno sconto d'origine: ho riportato il loro verdetto e, accanto, la probabilità a N = 486.
5. Il codice non è committato: lo commette la sessione principale (file in `stock/ricerca/prova_039/`).

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (punti 1-16): in particolare le finestre (3), le fasce per posto del mese (4-5), il moltiplicatore 1,5 della prova 21 (6) e la «stima» della prova 6 = riga «metà costi» (8).
