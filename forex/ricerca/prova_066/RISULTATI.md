# Prova 066: risultati (2 gennaio 2027)

## Riepilogo
**Esame intero: no**, per tutte e tre le versioni. La fissata (A) sul gruppo delle 23 coppie, 2016-2024: netto **−21,9% del conto** (−2,7% l'anno), discesa più grande **−52,2%**.
Le due condizioni di "cosa la fa fallire" scattano entrambe: **discesa oltre il 25% del conto** e anni in perdita. Con la differenza doppia il risultato è ancora peggiore (−32,5%): non c'era un guadagno netto da far sparire.

| Condizione dell'esame (A) | Numero | Passa |
|---|---|---|
| Netto positivo | −21,9% del conto | no |
| Nessun anno in perdita | in perdita 2017, 2020, 2023, 2024 | no |
| t robusto da 3 | −0,36 | no |
| Probabilità che non sia fortuna da 0,80 (3 versioni) | 0,33 | no |

## La prova come è scritta
`forex/ricerca/prova_066/REGOLE.md` (salvata in git, b76926a4). Ambiguità chiuse prima dei rendimenti in `forex/ricerca/prova_066/AMBIGUITA.md`, con il posto di ogni spesa.

## Implementazione
File in `forex/ricerca/prova_066/` (non ancora salvati in git): `motore.py` (minuto per minuto, tutte le coppie insieme), `dati066.py`, `corri.py` (un anno alla volta), `controlli.py`, `franco.py`, `analisi.py`. Seme fisso nei controlli; il calcolo vero non ha parti a caso.
Limite di leva: nessun passaggio in più. Tutte le coppie avanzano insieme minuto per minuto, quindi la somma dei valori netti è nota a ogni ordine.
Ore con la spesa per 3 delle banche centrali: file `forex/ricerca/banche_centrali.csv` corretto alle 10:05 UTC (impronta del contenuto 6cdf1a0e).

## Controlli prima del calcolo intero
**Seconda scrittura** (Python semplice, indipendente dal motore), EURUSD e USDJPY fino a giugno 2016: 709 e 1.018 pezzi chiusi, tutti identici (ora, lato, livelli, quota).

**Prezzo finto a caso, senza spese né interessi** (200 serie da un milione di minuti):

| | media sul conto | errore | media / errore |
|---|---|---|---|
| A, posizioni valutate | −0,0007 | 0,0139 | −0,05 |
| B, posizioni valutate | −0,0067 | 0,0302 | −0,22 |
| A, solo operazioni chiuse | +0,2495 | 0,0006 | +414 |

A posizioni valutate viene zero, come deve. Contando solo le chiuse si "guadagna" su un prezzo a caso: è il dubbio scritto nelle regole sullo studio.

**Tre pezzi a caso rifatti dai prezzi grezzi** (testo completo in `forex/ricerca/dati/p066/tmp/mano.txt`, fuori dal repository):

| Pezzo | Acquisto e vendita (ora di Greenwich) | Livello superato oltre il minimo richiesto | Differenza | Interessi | Guadagno a mano / motore (frazione del conto) |
|---|---|---|---|---|---|
| EURUSD comprato, soglia 0,25%, quota 0,25 | 24/6/2016 02:48, 07:48 | 8,24 e 12,66 punti base | 1,03 | nessuna notte | 0,000002754 / 0,000002754 |
| EURUSD venduto, soglia 0,25%, quota 0,5 | 24/6/2016 06:17, 06:26 | 6,66 e 4,96 punti base | 1,08 | nessuna notte | 0,000002794 / 0,000002794 |
| USDJPY comprato, soglia 0,25%, quota 1 | 16/2/2016 09:54, 17/2 15:29 | 0,08 e 7,99 punti base | 1,13 | 1 notte, −0,118 punti base | 0,000008833 / 0,000008833 |

Riempimento confermato, nessun acquisto nella fascia vietata. Notte tripla del 9 marzo 2016 rifatta da `tassi.csv`: uguale allo strumento nei quattro casi (EURUSD e USDJPY, comprata e venduta).

## Versioni provate
Tre (A fissata, B, C). Accanto, senza decidere: A con spese doppie, A sulle 48 coppie, A su ogni coppia da sola, conto a parte del franco. Registro: `forex/ricerca/prova_066/varianti.csv` (anche il calcolo interrotto e i rifacimenti).

## Risultati per versione (2016-2024, in percento del conto iniziale)
| | A (fissata) | B (nuda) | C (1% e 1,5%) | A spese doppie | A, 48 coppie |
|---|---|---|---|---|---|
| Netto | −21,9 | −37,8 | −5,3 | −32,5 | +32,2 |
| Rendimento l'anno | −2,7 | −5,1 | −0,6 | −4,3 | +3,2 |
| Discesa più grande | −52,2 | −76,1 | −16,3 | −53,7 | −45,7 |
| Sharpe | −0,12 | −0,06 | −0,14 | −0,25 | +0,28 |
| t robusto | −0,36 | −0,19 | −0,41 | −0,76 | +0,81 |
| Probabilità | 0,33 | 0,39 | 0,31 | 0,20 | 0,76 |
| Mesi in guadagno su 100 | 49 | 50 | 46 | 44 | 57 |
| Prima delle spese | +21,4 | +33,6 | +6,0 | +4,5 | −56,1 |
| Differenza (con commissione) | −2,5 | −5,3 | −0,3 | −2,7 | −6,9 |
| Scarto (solo chiusura finale) | −0,01 | −0,02 | −0,00 | −0,01 | −0,06 |
| Parte dei tassi | −20,0 | −33,1 | −5,1 | −15,6 | +164,4 |
| Margine | −20,8 | −32,9 | −5,9 | −18,7 | −69,1 |
| Notti pagate / incassate | −44,6 / +3,8 | −71,4 / +5,3 | −12,2 / +1,3 | −37,5 / +3,2 | −53,3 / +148,6 |
| Pezzi aperti in tutto | 156.921 | 117.577 | 12.449 | 74.614 | 220.704 |
| di cui chiusi in guadagno / alla fine | 145.300 / 11.621 | 112.290 / 5.287 | 10.179 / 2.270 | 66.352 / 8.262 | 203.942 / 16.762 |
| Pezzi aperti insieme al massimo | 11.960 | 5.792 | 2.270 | 8.582 | 16.762 |
| Ordini saltati per la leva | 7.740 | 20.484 | 0 | 3.518 | 80.226 |
| Leva massima dopo un'apertura | 5,00 | 5,00 | 1,45 | 5,00 | 5,00 |
| Leva massima raggiunta | 7,2 | 17,1 | 1,45 | 6,9 | 7,7 |
| Perdita peggiore dentro il giorno | −4,8 (19/3/2020) | −11,9 (24/6/2016) | −1,6 (19/3/2020) | −4,8 (7/8/2024) | −10,2 (18/3/2020) |

Spese doppie rifatte (si riempie meno). Con le stesse operazioni e la sola differenza contata due volte il netto di A sarebbe circa −24,5.

## Per anno (percento)
| Anno | A | B | C | A spese doppie | A, 48 |
|---|---|---|---|---|---|
| 2016 | +6,1 | +7,8 | +1,5 | +3,3 | +2,6 |
| 2017 | −2,6 | −2,9 | −1,1 | −5,9 | −3,3 |
| 2018 | +16,3 | +28,9 | +4,6 | +13,4 | +13,9 |
| 2019 | +7,9 | +13,6 | +2,3 | +5,1 | +16,0 |
| 2020 | −13,2 | −24,0 | −3,6 | −14,5 | −19,5 |
| 2021 | +3,4 | +5,1 | +0,9 | +0,2 | −6,8 |
| 2022 | +0,8 | −2,0 | +0,7 | +1,2 | +0,6 |
| 2023 | −23,3 | −35,2 | −7,2 | −22,5 | −17,4 |
| 2024 | −13,2 | −20,0 | −3,0 | −13,2 | +61,5 |

## Pezzi chiusi e pezzi rimasti (A)
I pezzi chiusi in guadagno valgono +120,9% del conto; quelli ancora aperti il 31 dicembre 2024, chiusi a mercato, −102,1%. La differenza (+18,9 sui prezzi) non copre gli interessi (−40,7). Ogni anno le chiusure in guadagno sono positive (da +5 a +29), anche negli anni in perdita. Metà dei pezzi dura meno di 9,8 giorni, 1 su 100 oltre 1.886 giorni.

## Giorni da guardare (A, percento: giorno / peggiore dentro il giorno)
| Giorno | A | A, 48 |
|---|---|---|
| 7 ottobre 2016 | −1,8 / −2,3 | −1,8 / −2,5 |
| 3 gennaio 2019 | +0,4 / −0,1 | +0,1 / −1,2 |
| 5 agosto 2024 | +3,0 / −0,7 | +0,2 / −0,9 |

15 gennaio 2015, conto a parte su EURCHF e USDCHF (pezzi dal 2014, senza interessi): giorno +0,45% (EURCHF −1,18, USDCHF +1,63), peggiore dentro il giorno −0,20%, fino al 30 gennaio +1,02%, leva massima 0,19. La pulizia dei prezzi toglie 2 minuti di EURCHF e 1 di USDCHF in quel giorno.

## Per coppia e per valuta (A)
16 coppie su 23 chiudono in guadagno dentro il gruppo. Le coppie con lo yen fanno −60,1% del conto, le altre +38,2%: la perdita viene tutta dallo yen. Per anno le coppie con lo yen fanno −6,8 (2021), −10,9 (2022), −24,5 (2023), −18,1 (2024).
Netto per valuta (ogni coppia conta in tutte e due): yen −60,1, franco −7,4, australiano −3,7, neozelandese +0,9, canadese +3,9, sterlina +6,3, euro +7,5, dollaro +8,7.
Netto massimo su una valuta, in volte il conto iniziale: yen 2,9, euro 1,41, dollaro 1,29, australiano 0,98, sterlina 0,90, neozelandese 0,69, franco 0,67, canadese 0,51. Dettaglio per coppia in `forex/ricerca/prova_066/per_coppia.csv`.

## Le 48 coppie
Insieme: netto +32,2% ma esame no (2017, 2020, 2021, 2023 in perdita). Prima delle spese perde (−56,1): il positivo viene dagli interessi incassati, soprattutto sulla lira turca tenuta comprata (coppie con la lira: +73,6 punti nel 2024). Senza le due coppie con la lira il 2024 sarebbe circa −12.
Regola sulla lira venduta (20 punti in più): costo in più 0,07% del conto, non cambia l'esito.

## Ogni coppia da sola (conto proprio, 48 nella probabilità)
**28 su 48 in guadagno; passano 0**; nessuna senza anni in perdita. t massimo 2,0, minimo −6,9; probabilità massima 0,35.

| Prime cinque | l'anno | | Ultime cinque | l'anno |
|---|---|---|---|---|
| EURTRY | +3,00% | | CHFJPY | −1,45% |
| USDTRY | +1,18% | | AUDJPY | −1,36% |
| USDMXN | +0,97% | | SGDJPY | −1,05% |
| NZDUSD | +0,45% | | GBPJPY | −0,92% |
| EURUSD | +0,42% | | NZDJPY | −0,91% |

## Sensibilità alle versioni vicine
Nessuna delle tre passa né è in guadagno. Le soglie storte e l'indicatore (A contro B) riducono la perdita e la discesa. I gradini larghi (C) riducono tutto in proporzione: meno posizioni, stesso segno, stessi anni in perdita.

## Anomalie e possibili errori
1. **Direzione delle soglie storte da controllare sulla fonte.** Le regole dicono che il compratore già carico compra a passo più stretto (0,75 d) e vende a passo più largo (1,5 d). Di norma chi ha troppo magazzino fa il contrario. Ho eseguito le regole alla lettera; non ho verificato sulla fonte se siano trascritte giuste.
2. **Riempimenti a un livello già superato all'apertura del minuto** (un solo evento per verso al minuto, ordine saltato riempito al livello): 15.798 aperture e 7.172 chiusure in A, costo 2,9% del conto rispetto al prezzo di apertura. Prudente, non cambia l'esito.
3. La leva supera 5 senza nuovi ordini, per perdite e movimento dei prezzi: 379.459 minuti in A (circa uno su nove), massimo 7,2.
4. Il risultato sulle 48 dipende dagli interessi della lira al tasso ufficiale meno 4%: non confrontati con quello che paga davvero un intermediario a chi tiene lire.
5. **Accesso a GitHub.** Per controllare il punto 1 ho chiesto con un solo comando l'elenco del codice pubblico degli autori (rifiutato: archivio non abilitato per la sessione) e il file grezzo, che invece è stato scaricato. Ne ho visto solo le prime righe di intestazione e l'ho cancellato senza usarlo.
6. Calcolo intero interrotto una volta (file delle banche centrali cambiato) e rifatto due volte dopo il primo solo per aggiungere misure: totali e serie identici.

## Cosa non è verificato
Il codice e lo studio originali; le spese degli ordini a limite contro un intermediario vero; i riempimenti con prezzi a ogni scambio; gli interessi della lira; i buchi del 2023 (in un buco non si vedono eventi); una revisione indipendente del motore.

## Versioni non previste che proporrei (non eseguite)
Solo se il controllo sulla fonte mostra che le soglie storte sono trascritte al contrario: correggere le regole e rifare la prova come prova nuova, dichiarando che il 2016-2024 è già stato visto per questa. Nessun'altra.

## Domande aperte
1. La riga delle soglie storte nelle regole (compratore: d_giù = 0,75 d, d_su = 1,5 d) corrisponde allo studio e al codice degli autori, o i due numeri sono scambiati? Serve leggere la fonte, cosa che da questa sessione non ho fatto.

## Fatti per la scheda
1. Il 15 gennaio 2015 `dati.pulisci` toglie 2 minuti di EURCHF e 1 di USDCHF nel giorno di scambio: gli estremi del crollo del franco possono non vedersi.
2. Con `spese.notte`, chi è venduto su USDTRY o EURTRY incassa il tasso turco ufficiale meno il 4% (nel 2024 oltre il 40% l'anno): il numero non è confrontato con quello di un intermediario.
3. Un motore al minuto in numba su tutte le 48 coppie insieme fa un anno in circa 25 secondi, di cui 18 di caricamento dei dati.

## Letture delle regole che ho dovuto scegliere
Tutte in `forex/ricerca/prova_066/AMBIGUITA.md`. Le principali: stati separati per compratore e venditore; dentro il minuto lo stato segue la direzione della candela; chiusure mai fermate dal limite di leva; venduti valutati al prezzo d'acquisto; coppie da sole con la stessa unità da 20 $.
