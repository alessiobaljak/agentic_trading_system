# Prova 201: privilegiati caduti mentre la società sta ferma. Risultati

## Riepilogo
**La V0 non passa: 0 condizioni su 6.** Rende 6,4% l'anno contro 14,7% dello SPY, con discesa -52,1% contro -33,8%. La gamba aggiunta perde: -1,28% per operazione sopra PFF (errore 0,28%). Nessuna versione passa. Segnale rimescolato: passa 0 volte su 200.

## La prova come è scritta, e scala di tempo
`REGOLE.md` (38f33e54), comprese le precisazioni (esecuzione di riferimento senza aste: mezzo scarto sempre, minimo 0,25%). Scala: 1 giorno, segnale in t, entrata in t+1, uscita 10 sedute dopo. 2017-2024.

## Implementazione
`prova.py` (usa `../prova_200/base.py` e `dati.py`), `legami.csv`, `rifai.py`, `test_prova201.py`. Risultati in `risultati/`. Nessun salvataggio in git.

## Controlli (tutti passati)
| Controllo | Numeri |
|---|---|
| 1. Ordinaria trovata, almeno 80% | 81,2% delle 480.258 coppie titolo-giorno ammesse (dal 74% del 2017 all'86% del 2024); 477 titoli su 580 |
| 1. 30 legami a caso, almeno 29 giusti | 29 su 30 (dubbio MNR.PRC con MNR: oggi il simbolo è di un'altra società) |
| 2. 30 eventi a caso, al massimo 5 stacchi o errori | 0 stacchi sospetti, 0 chiusure lontane oltre il 2% dall'asta (dove c'è); guardati anche a mano |
| 3. Almeno 300 eventi V0 in almeno 6 anni | 1.653 in 8 anni: 11, 84, 43, 590, 32, 377, 370, 146 |
| 3. Mezzo scarto alle 15:58 (300 eventi) | mediana **0,681%** per lato (media 0,920%, quartili 0,311% e 1,299%), 300 quotazioni su 300 |
| 4. Niente dal 2025 | ultima data 31/12/2024 |

Eventi per versione: V0 e V2 1.653, V1 320, V3 2.756.

## Varianti provate
4 versioni, ognuna anche con le aste (senza peso), più 200 giri rimescolati: 208 righe in `varianti.csv`.

## Risultati
| | V0 | V1 (-5 punti) | V2 (20 sedute) | V3 (senza testimone) | SPY |
|---|---|---|---|---|---|
| Rendimento annuo | 6,4% | 12,2% | 8,0% | 6,6% | 14,7% |
| Discesa più grande | -52,1% | -48,8% | -52,1% | -56,1% | -33,8% |
| Sharpe oltre i contanti | 0,29 | 0,53 | 0,35 | 0,30 | 0,73 |
| Anni sopra lo SPY su 8 | 1 | 3 | 2 | 1 | |
| Probabilità con sconto (Sharpe / differenza) | 0,048 / 0,001 | 0,142 / 0,077 | 0,069 / 0,006 | 0,044 / 0,011 | |
| Con spese doppie | 0,1% | 10,6% | 3,7% | -0,6% | |
| Operazioni | 750 | 174 | 504 | 863 | |
| Netto per operazione | -1,09% | -1,16% | -0,97% | -0,84% | |
| Sopra PFF (errore per mese) | -1,28% (0,28) | -1,75% (1,05) | -1,40% (0,45) | -0,95% (0,26) | |
| Vinte | 42% | 51% | 48% | 42% | |
| Capitale usato in media / massimo | 2.515 / 8.949 $ | 682 / 8.673 $ | 3.541 / 9.068 $ | 2.871 / 8.695 $ | |
| Giorni con posizioni | 77% | 38% | 87% | 84% | |
| Con le aste a 0,05%: annuo / sopra PFF | 9,0% / -0,75% | 12,8% / -1,28% | 9,7% / -0,90% | 9,8% / -0,40% | |

### Anni
| Anno | V0 | V1 | V2 | V3 | SPY |
|---|---|---|---|---|---|
| 2017 | 21,2% | 21,7% | 20,2% | 21,5% | 21,7% |
| 2018 | -8,1% | -4,1% | -10,5% | -8,7% | -5,0% |
| 2019 | 36,4% | 35,3% | 38,6% | 36,9% | 31,1% |
| 2020 | 1,1% | 5,3% | 3,1% | -1,9% | 18,5% |
| 2021 | 27,9% | 28,9% | 29,3% | 27,7% | 28,6% |
| 2022 | -36,6% | -20,0% | -33,1% | -35,3% | -18,2% |
| 2023 | 13,4% | 21,9% | 15,3% | 14,6% | 26,2% |
| 2024 | 16,6% | 20,3% | 20,9% | 18,4% | 24,9% |

### Condizioni della V0
1. Rende più dello SPY con discesa non peggiore: **no** (6,4% contro 14,7%; -52,1% contro -33,8%).
2. In più positivo in almeno 6 anni su 8: **no** (1).
3. Probabilità con lo sconto almeno 0,80: **no** (0,048 e 0,001; senza sconto 0,11).
4. Con spese doppie batte lo SPY: **no** (0,1%).
5. Senza il 2020 resta almeno la metà: **no** (il rendimento in più è negativo: -8,2 punti, senza il 2020 -6,9).
6. Senza le 10 migliori la gamba resta positiva: **no** (con tutte -7.872 $, senza le 10 migliori -9.099 $; interessi 1.374 $).

Esame intero della V0: non passa (anni 2018 e 2022 non positivi, t robusto 0,83, probabilità con 8 versioni 0,64).

### Segnale rimescolato (200 giri)
Passa la lettura 1-5: 0 volte (nessuna delle cinque condizioni, mai). Rendimento medio 5,3%, 95° centile 6,5%; la V0 (6,4%) **non** lo supera (15 giri su 200 fanno uguale o meglio).

### Accanto, senza peso
* Dicembre (62 operazioni V0): +0,04% sopra PFF; gli altri mesi -1,40%.
* Prima delle spese (ricavato per somma dalle operazioni V0, non è una variante): +0,27% a operazione, +0,08% sopra PFF (mediana +0,26%).

## Variante migliore e sensibilità
La meno lontana è la V1 (12,2%, discesa -48,8%, 3 anni su 8): sotto lo SPY anche lei e riportata senza sostituire la V0. Le vicine (V0, V2) stanno 4-6 punti sotto la V1.

## Anomalie e possibili errori nei dati
* MNR: la serie «ordinaria» va dal 2016 al 2024 senza buchi sotto il simbolo oggi di un'altra società; possibile cucitura di Alpaca. Un legame su 30.
* Perdite grandi controllate a vista: ADAMM -83% (marzo 2020), RILYL -66% (agosto 2024), CDR.PRC -59% (marzo 2022). Non ho trovato segni di errore nei prezzi, ma non le ho confrontate con una seconda fonte.
* Cedole incomplete (circa 4%, stima): abbassano il risultato.
* Gli sconti delle 8 versioni usano solo le 4 Sharpe della 201: la 200 non è calcolata (come previsto dalle regole).

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Letture scelte
`AMBIGUITA.md`, scritto prima di conteggi e rendimenti. In più, nel codice: «batte lo SPY» con spese doppie include la discesa; le operazioni ancora aperte al 31/12/2024 (2 nella V0) sono nel conto ma fuori dalle statistiche per operazione.

## Operazioni rifatte a mano
5 a caso della V0, con barre e aste richieste di nuovo ad Alpaca: segnale e rendimento netto coincidono al quinto decimale (`rifai.py`: LANDP gennaio 2021, NXDT.PRA luglio 2022, BFS.PRE ottobre 2020, KREF.PRA agosto 2024, MTB.PRH aprile 2023). Test: 3, passati; uno cambia tutti i dati dopo una data e il segnale fino a quella data non cambia.
