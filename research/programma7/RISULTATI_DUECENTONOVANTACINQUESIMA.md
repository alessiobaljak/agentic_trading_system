# Risultati della prova 295 (GF): comprare nella giornata di forte rialzo

Eseguita il 23 dicembre 2026. Solo periodo di sviluppo: dal 4 gennaio 2021 al 29 dicembre 2024 (208 settimane). Seme 295 (compagne: 224).

## Riepilogo
**Secondo l'esame scritto prima: nessuna variante è promettente e nessuna passa come compagna, né di F5 né di F5 con la tendenza.**
* GF-A e GF-B: guadagno netto positivo ogni anno e sopra i giorni a caso, ma t robusto 2,10 e 2,29 (serve 3) e probabilità che non sia
  fortuna 0,13 e 0,14 (serve 0,80).
* GF-C: t 1,20, probabilità 0,05, e **non** supera il controllo dei giorni a caso nella lettura che decide (89,7; serve sopra 95).
* Come compagne nessuna aggiunge lo 0,10 di Sharpe richiesto, nessuna fa meglio di base + 20% Bitcoin, nessuna supera il rimescolamento.

## La prova come è scritta, e scala di tempo
Da `DUECENTONOVANTACINQUESIMA.md` (regole 12d4f93, chiusure 7b2ac5b):
* «A ogni chiusura oraria h: se il rendimento dall'apertura delle 00:00 alla chiusura di h supera la soglia, è un giorno di forte rialzo.
  Conta **la prima** ora del giorno che la supera». «Soglia del giorno: media + **1,5** deviazioni standard dei 30 rendimenti giornalieri
  precedenti».
* «Acquisto all'apertura dell'ora dopo il segnale»; «Esposizione 100% del conto quando dentro, zero altrimenti».
* «**GF-A**: Bitcoin ed Ether, ognuno sul proprio segnale, metà conto ciascuno; uscita alle 00:00 del giorno dopo». «**GF-B**: segnale e
  acquisto sul paniere di 20; uscita alle 00:00 del giorno dopo». «**GF-C**: come GF-B, uscita 24 ore più tardi».
* Le venti scelte di `verifica_duecentonovantacinquesima.md` sono accettate nella sezione «Chiuso prima del calcolo».
* Scala di tempo: candele di un'ora, conto giornaliero, esame su settimane.

## Implementazione
* `research/programma7/duecentonovantacinquesima.py` (una prima copia è entrata nel commit c400e4e durante il calcolo; dopo è cambiato solo il nome
  degli elenchi degli eventi, non ancora committato). Il registro porta il commit delle regole, 7b2ac5b. Durante il calcolo `asticella.py` è
  stato modificato da altri (aggiunte le serie 295 al conto): il calcolo aveva già caricato la versione di prima e passava le tre serie da sé.
  Dati solo da `research/src/vault.py`; funding dal lettore dell'archivio del pannello, tagliato al 31 dicembre 2024.
* Risultati in `risultati_duecentonovantacinquesima/`: `risultati.json`, `esame.json`, `giorni_GF-*.csv.gz`, `elenco_eventi_GF-*.csv`,
  `descrittivo_300_GF-*.csv.gz`. Tempo di calcolo: 387 secondi.
* `python -m pytest tests/test_vault.py -q`: 4 superati.
* Controlli fatti: il prodotto dei rendimenti netti degli eventi ridà il capitale finale della serie giornaliera (le tre varianti); il netto
  di ogni evento di GF-A su Bitcoin rifatto a parte dalle candele e dal funding coincide; i giorni di segnale sono quelli della verifica.

## Varianti provate
3 (GF-A, GF-B, GF-C), nessun'altra. Registro: `research/trials/duecentonovantacinquesima.csv` (3 righe).

## Risultati
Costi e funding compresi, esposizione 100%.

| | GF-A | GF-B | GF-C |
|---|---|---|---|
| Giorni di segnale / eventi | 179 / 248 | 118 / 118 | 118 / 108 |
| Ora d'entrata media (UTC); giorni per posizione | 14,7; 1 | 15,1; 1 | 15,5; 2,09 |
| Media per evento lorda / netta | +0,60% / +0,46% | +0,76% / +0,62% | +0,83% / +0,68% |
| Spese medie / funding medio per evento | 0,12% / +0,027% | 0,14% / -0,007% (incassato) | 0,14% / +0,016% |
| Guadagno composto, 4 anni | +69,3% | +98,1% | +76,4% |
| Sharpe a 52 settimane / a 365 giorni | 1,06 / 1,01 | 1,14 / 1,11 | 0,66 / 0,64 |
| Discesa più grande, ora per ora / a giorni | -15,3% / -13,8% | -16,3% / -13,7% | -44,5% / -41,9% |
| Quota del tempo dentro | 3,3% | 3,0% | 10,7% |
| Spese l'anno / funding l'anno (punti) | 3,7 / 0,8 | 4,1 / -0,2 | 3,7 / 0,4 |

### Per evento, anno per anno (eventi; lorda; netta)
| Anno | GF-A | GF-B | GF-C |
|---|---|---|---|
| 2021 | 57; +0,27%; +0,08% | 20; +1,82%; +1,62% | 20; +2,86%; +2,52% |
| 2022 | 56; +0,76%; +0,63% | 28; +0,89%; +0,79% | 25; +0,54%; +0,49% |
| 2023 | 73; +0,27%; +0,14% | 34; +0,17%; +0,06% | 29; +0,36%; +0,30% |
| 2024 | 62; +1,16%; +1,02% | 36; +0,62%; +0,47% | 34; +0,25%; +0,06% |

### Guadagno composto per anno (settimane)
| Anno | GF-A | GF-B | GF-C |
|---|---|---|---|
| 2021 | +1,4% | +36,1% | +59,0% |
| 2022 | +17,7% | +22,3% | +3,8% |
| 2023 | +4,5% | +1,3% | +2,0% |
| 2024 | +35,9% | +17,5% | +4,9% |

### Contro i giorni a caso (1.000 estrazioni)
| | GF-A | GF-B | GF-C |
|---|---|---|---|
| Netta vera per evento | +0,46% | +0,62% | +0,68% |
| **Lettura che decide** (senza segnale fino all'ora del segnale): media a caso; 95-esimo | -0,10%; +0,18% | -0,08%; +0,36% | +0,02%; +0,82% |
| percentile del vero; esito | 99,9; passa | 99,5; passa | 89,7; **non passa** |
| Alla lettera (senza peso): media a caso; 95-esimo | -0,30%; -0,04% | -0,29%; +0,10% | -0,14%; +0,61% |
| percentile del vero | 100,0 | 100,0 | 96,8 |

### Senza i 5 eventi migliori
| | GF-A | GF-B | GF-C |
|---|---|---|---|
| Guadagno composto | +37,3% | +27,7% | +2,5% |
| Sharpe a 52 settimane | 0,74 | 0,57 | 0,16 |
| Media netta per evento | +0,29% | +0,24% | +0,16% |

### Settimane del Bitcoin e correlazioni settimanali
| | GF-A | GF-B | GF-C |
|---|---|---|---|
| Media nelle 52 settimane con Bitcoin oltre +5% | +0,70% | +0,30% | +1,20% |
| Media nelle 40 settimane con Bitcoin sotto -5% | -0,15% | +0,43% | -0,74% |
| Correlazione con F5 / F5 con la tendenza / Bitcoin | -0,06 / -0,04 / +0,14 | +0,06 / +0,01 / -0,06 | +0,05 / +0,04 / +0,21 |

### Esame in vigore
| | GF-A | GF-B | GF-C |
|---|---|---|---|
| t robusto (serve 3) | 2,10 | 2,29 | 1,20 |
| Probabilità che non sia fortuna (serve 0,80) | 0,13 | 0,14 | 0,05 |
| Ogni anno positivo | sì | sì | sì |
| Esito | non promettente | non promettente | non promettente |
| Regola di prima (non ufficiale): probabilità | 0,03 | 0,03 | 0,01 |

248 famiglie nel conto, 741 serie. GF-B e GF-C stanno nella stessa famiglia, GF-A da sola.

### Come compagna (80% base, 20% variante; sul 2021-2024)
Base F5 da sola: Sharpe 2,04, discesa -40,5%. Base F5 + 20% Bitcoin: Sharpe 2,20, discesa -26,1%. (Discese settimanali.)

| Con F5 | GF-A | GF-B | GF-C |
|---|---|---|---|
| Sharpe della miscela; guadagno sullo Sharpe (serve 0,10) | 2,12; +0,08 | 2,12; +0,08 | 2,10; +0,06 |
| Discesa della miscela | -32,2% | -33,2% | -33,3% |
| Meglio di F5 + 20% Bitcoin | no | no | no |
| Rimescolate: 95-esimo del guadagno | 0,084 | 0,111 | 0,106 |
| Verdetto | non passa | non passa | non passa |

F5 con la tendenza da sola: Sharpe 2,19, discesa -33,7%. Con 20% Bitcoin: Sharpe 2,32, discesa -21,8%.

| Con F5 con la tendenza | GF-A | GF-B | GF-C |
|---|---|---|---|
| Sharpe della miscela; guadagno sullo Sharpe | 2,25; +0,06 | 2,26; +0,07 | 2,24; +0,05 |
| Discesa della miscela | -27,9% | -29,0% | -28,9% |
| Meglio di base + 20% Bitcoin | no | no | no |
| Rimescolate: 95-esimo del guadagno | 0,066 | 0,088 | 0,088 |
| Verdetto | non passa | non passa | non passa |

In tutti i sei casi: passano i criteri sulla discesa e sugli anni negativi (zero), falliscono Sharpe +0,10, confronto con Bitcoin e
rimescolamento. Il guadagno composto della miscela è più basso di quello della base sola (per esempio F5 +2.821%, miscele fra +1.692% e
+1.743%): il 20% dato alla variante sta quasi sempre in contanti. Il 70/30, solo sensibilità, è in `risultati.json`.

### Descrittivo, senza verdetto: esposizione al 300%
| | GF-A | GF-B | GF-C |
|---|---|---|---|
| Guadagno composto, 4 anni | +286% | +477% | **conto azzerato** |
| Sharpe a 52 settimane | 1,05 | 1,13 | non ha senso |
| Discesa ora per ora | -41,3% | -42,9% | oltre -100% |
| Punto più basso del conto (partendo da 1) | 0,65 | 0,93 | -0,09 |

Nessuna liquidazione simulata. GF-C al 300% scende sotto zero: nella realtà sarebbe liquidato, e il -13% che il file riporta come totale
non vale.

## Variante migliore e sensibilità alle varianti vicine
Nessuna passa. Per guadagno e Sharpe la prima è GF-B. GF-A, con Bitcoin ed Ether, le somiglia. Tenere un giorno in più (GF-C) peggiora
molto: Sharpe da 1,14 a 0,66, discesa da -16% a -45%, e il vantaggio sui giorni a caso non regge. GF-B senza i suoi 5 eventi migliori
passa da +98% a +28%.

## Anomalie e possibili errori di motore o dati (non corretti)
* FRONT, FTT e PERP non hanno candele a un'ora pur avendo il prezzo giornaliero; il 26-27 febbraio 2022 e l'1-2 aprile 2022 mancano le
  candele di 8-9 monete del paniere. In GF-B e GF-C 5 acquisti di moneta non si sono potuti fare (il peso è andato alle altre).
* `motore5.funding` torna vuoto senza errore per molte monete del paniere: qui non è usato.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture che ho dovuto scegliere (oltre alle venti della verifica)
1. GF-A nei giorni a caso, quando ha segnalato una sola delle due monete: l'altra deve essere senza segnale fino alla stessa ora. Nella
   lettura alla lettera, nessuna delle due ha segnale in tutto il giorno.
2. Il giorno a caso deve avere l'uscita entro le 00:00 del 30 dicembre (GF-A, GF-B) o del 31 (GF-C).
3. «Discesa ora per ora» sul valore alla chiusura di ogni ora, con il capitale iniziale come primo massimo.
4. «Spese l'anno» e «funding l'anno» in punti sul conto al momento dell'entrata, sommati e divisi per 4.
5. Senza i 5 eventi migliori: tolti quelli con il netto per evento più alto; le quote delle altre posizioni non cambiano.
6. Esito scritto nel registro: «promettente» solo con esame e giorni a caso passati; «compagna di ...» con i cinque criteri e i giorni a
   caso; altrimenti «non passa».
7. Gli elenchi degli eventi si chiamano `elenco_eventi_*.csv` (indicazione della sessione principale, per il test del periodo chiuso; i
   primi tre file, scritti con l'altro nome, sono stati rinominati senza cambiarne il contenuto).
