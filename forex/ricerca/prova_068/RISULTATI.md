# Prova 068: la finta rottura della prima candela di 4 ore di New York. Risultati 2016-2024

Calcolata il 2 gennaio 2027. Regole: `forex/ricerca/prova_068/REGOLE.md` (commit di testa all'avvio 9033b81c). Il 2025-2026 non è stato aperto.

## Prezzi usati: quelli di prima del riempimento del 2023
Il calcolo intero è finito alle 10:28 UTC, prima del cambio di `dati.minuti` segnalato dalle 10:31 (le ore mancanti del 2023 riempite sulle 28 coppie). Tutto quello che segue usa i **prezzi di prima**. Controllo: segnali e giorni con campo completo del calcolo coincidono con il conteggio fatto alle 10:14-10:19 in tutte le 144 righe (48 coppie per 3 versioni). Per rifare i numeri ogni comando va lanciato con `FOREX_PREZZI=prima`. Con i prezzi nuovi non è stato calcolato niente.

## Riepilogo
**Esame intero: no**, per tutte e tre le versioni e tutti i gruppi. Sulle 28 coppie, versione A: guadagno netto negativo, in perdita tutti i nove anni (2016-2024), t robusto -60,5 (serviva almeno 3), probabilità che non sia fortuna 0,00 (serviva 0,80), mesi in guadagno 0 su 100. Anche prima delle spese il risultato è negativo.

## La prova come è scritta
Campo 00:00-03:59 di New York, candele di 5 minuti, chiusura fuori e poi dentro, protezione sull'estremo dell'uscita, obiettivo a 2 volte il rischio, chiusura alle 16:50, una posizione alla volta per coppia. B: campo 17:00-21:00. C: annullato oltre 75 minuti fuori. Gruppo giudicato: le 28. Letture in `forex/ricerca/prova_068/AMBIGUITA.md`.

## Implementazione
In `forex/ricerca/prova_068/`: `motore.py` (segnali ed esecuzioni), `operazioni.py`, `corri.py`, `analisi.py`, `conteggi.py`, `controllo_mano.py`, `controllo_mano2.py`, `registra.py`. Non salvati in git (niente commit). Passaggi intermedi in `forex/ricerca/dati/p068/` (163 MB).

## Controllo dei dati e conteggi (prima dei rendimenti)
Tutte le 48 coppie hanno i nove anni. Versione A, 28 coppie: 28.277 segnali l'anno (regole: circa 28.300), distanza mediana 0,075%, differenza mediana 0,019%, come nelle regole. Protezioni sotto 2 differenze: 24 su 100 (regole: 20). La spesa in multipli del rischio senza scarto è 0,28 (regole: 0,33, che torna aggiungendo lo scarto).

| 28 coppie | giorni-coppia | con campo completo | segnali | senza prezzo entro 5 minuti | già oltre protezione o obiettivo | buttati perché si era dentro |
|---|---|---|---|---|---|---|
| A | 65.658 | 65.224 | 254.493 | 177 | 7 | 120.332 |
| B | 65.541 | 61.608 | 374.546 | 6 | 1.313 | 207.013 |
| C | 65.658 | 65.224 | 218.808 | 211 | 9 | 80.146 |

## Controllo a mano (versione A, operazioni a caso, calcolo separato; i prezzi visti solo a schermo)
Ora, lato, protezione, entrata e motivo di uscita coincidono con il motore (scarto del guadagno al massimo 0,0001 punti percentuali, dovuto al cambio in dollari); gli interessi della notte rifatti a mano sono uguali.

| Coppia e giorno | Lato | Entrata, uscita (New York) | Motivo | Guadagno sulla posizione |
|---|---|---|---|---|
| CHFJPY 20 novembre 2020 | compra | 09:05, 16:50 | ora | -0,058% |
| AUDCHF 25 gennaio 2022 | vende | 11:05, 13:27 | protezione | -0,272% |
| EURGBP 11 ottobre 2024 | compra | 09:25, 09:41 | protezione | -0,072% |
| GBPUSD 12 aprile 2018 | compra | 06:10, 10:43 | obiettivo | +0,411% |
| USDHUF 4 ottobre 2019 (venerdì) | vende | 10:30, domenica 18:07 | ora, con una notte | -0,165%, più interessi -0,008% |

## Versioni provate
Tre (A fissata, B, C), tutte in `forex/ricerca/prova_068/varianti.csv`. Nessuna in più.

## Risultati per versione
| 28 coppie | A | B | C |
|---|---|---|---|
| Operazioni | 134.024 | 166.285 | 138.477 |
| Vinte su 100, dopo le spese | 27,7 | 27,7 | 25,0 |
| Vinte su 100, prima delle spese | 36,4 | 35,9 | 34,4 |
| Rendimento l'anno, dopo le spese | -25,3% | -28,8% | -29,7% |
| Rendimento l'anno, prima delle spese | -2,39% | -1,12% | -2,79% |
| Con la differenza doppia | -44,0% | -51,6% | -49,2% |
| Guadagno medio per operazione, prima | -0,004% | -0,001% | -0,004% |
| Guadagno medio per operazione, dopo | -0,035% | -0,030% | -0,035% |
| In multipli del rischio, prima / dopo | -0,04 / -0,48 | -0,02 / -0,51 | -0,04 / -0,57 |
| Discesa più grande | -92,7% | -95,3% | -95,8% |
| Sharpe (260 giorni) | -26,7 | -24,5 | -31,6 |
| t robusto | -60,5 | -36,4 | -62,6 |
| Probabilità che non sia fortuna | 0,00 | 0,00 | 0,00 |
| Mesi in guadagno su 100, dopo / prima | 0 / 19 | 1 / 41 | 0 / 18 |
| Differenza pagata, quota del conto l'anno | 22,6% | 27,7% | 27,3% |
| Scarto, l'anno | 3,8% | 4,5% | 4,6% |
| Interessi pagati / incassati, l'anno | 0,008% / 0,005% | 0,001% / 0,000% | 0,006% / 0,003% |
| Uscite per protezione / obiettivo / ora | 85.036 / 23.980 / 25.008 | 109.241 / 32.914 / 24.130 | 98.389 / 27.504 / 12.584 |
| Uscite slittate (almeno 5 minuti) / loro effetto in tutto | 582 / -0,38% | 74 / -0,08% | 236 / -0,38% |
| Leva massima / di una valuta | 1,49 / 0,64 | 1,71 / 0,67 | 1,44 / 0,64 |
| Perdita peggiore dentro un giorno | -0,38% (26 luglio 2019) | -0,46% (21 novembre 2018) | -0,40% (31 luglio 2019) |
| Senza protezioni sotto 2 differenze (informazione) | -16,5% | -16,6% | -18,1% |

Condizioni dell'esame, con lo stesso esito nelle tre versioni: netto positivo no; anni in perdita nove su nove; t almeno 3 no; probabilità almeno 0,80 no.

| Altri gruppi (rendimento l'anno dopo / prima delle spese; t; mesi in guadagno su 100) | A | B | C |
|---|---|---|---|
| Altre 20 | -32,8% / -1,6%; -65,0; 0 | -32,0% / -0,4%; -35,5; 0 | -35,6% / -1,5%; -65,2; 0 |
| Tutte le 48 | -49,9% / -3,9%; -74,5; 0 | -51,6% / -1,5%; -41,0; 1 | -54,8% / -4,3%; -75,0; 0 |

Esame intero: no per tutti, con gli stessi quattro motivi e tutti i nove anni in perdita.

## Per anno (dopo le spese; fra parentesi prima)
| Anno | A, 28 | B, 28 | C, 28 | A, altre 20 | A, 48 |
|---|---|---|---|---|---|
| 2016 | -22,0 (-3,3) | -25,7 (-3,1) | -25,6 (-3,1) | -32,5 | -47,3 |
| 2017 | -24,9 (-2,9) | -27,8 (+0,3) | -29,4 (-3,6) | -33,7 | -50,2 |
| 2018 | -26,6 (-3,4) | -30,1 (-2,2) | -31,8 (-4,6) | -34,5 | -51,9 |
| 2019 | -26,8 (-2,2) | -29,4 (+0,3) | -31,4 (-2,6) | -35,9 | -53,1 |
| 2020 | -23,0 (-1,8) | -30,3 (-2,8) | -28,1 (-2,6) | -27,9 | -44,5 |
| 2021 | -25,8 (-2,1) | -31,6 (-1,1) | -30,5 (-2,4) | -30,0 | -48,0 |
| 2022 | -26,9 (-2,2) | -33,6 (-0,5) | -31,4 (-2,5) | -37,0 | -53,9 |
| 2023 | -23,0 (-2,4) | -16,8 (+0,9) | -26,0 (-2,8) | -29,6 | -45,8 |
| 2024 | -28,4 (-1,2) | -32,6 (-1,8) | -32,2 (-1,0) | -33,5 | -52,4 |

## Giorni da ricordare (versione A, 28 coppie, guadagno del giorno sul conto)
15 gennaio 2015 -0,07% (calcolo a parte, differenze di gennaio 2016); 7 ottobre 2016 -0,14%; 3 gennaio 2019 -0,11%; 5 agosto 2024 -0,02%.

## Per coppia e per valuta
* **Coppie da sole** (versione A, 1 volta il conto): in guadagno **0 su 48**; prima delle spese 3 su 48; nessuna passa l'esame; al massimo un anno in guadagno.
* Prime cinque (rendimento l'anno): EURUSD -7,9%, USDJPY -9,0%, GBPUSD -9,1%, EURJPY -9,7%, GBPJPY -11,4%.
* Ultime cinque: USDZAR -40,6%, USDCZK -42,1%, USDHUF -44,9%, EURTRY -49,3%, ZARJPY -55,9%.
* **Per valuta** (versione A, somma dei contributi delle coppie del gruppo, l'anno; ogni coppia conta per due valute): USD -5,0%, JPY -5,2%, EUR -6,2%, GBP -6,5%, AUD -8,4%, CHF -8,5%, CAD -8,9%, NZD -9,8%. Nessuna delle 28 coppie contribuisce in guadagno dopo le spese in nessuna versione. Non c'è una quota del guadagno da una sola valuta perché non c'è guadagno.
* Tabella intera in `forex/ricerca/prova_068/per_coppia.csv`.

## Sensibilità alle versioni vicine
Cambiando il campo (B) o aggiungendo il limite di 75 minuti (C) l'esito non cambia.

## Anomalie e possibili errori
* Anche senza spese il risultato è negativo (36 vinte su 100, media -0,04 volte il rischio). Una parte può venire dalle scelte prudenti di esecuzione (nello stesso minuto vale la protezione, il salto oltre la protezione si paga all'apertura, l'obiettivo non migliora mai): non è stata separata.
* Lettura 6: 4.427 operazioni di vendita (versione A) entrano con il prezzo di acquisto già oltre la protezione e si chiudono subito; valgono il 7,7% della perdita (B: 1.948 e 2,9%; C: 6.208 e 8,8%). Toglierle non cambierebbe l'esito.
* La protezione è spesso stretta rispetto alla differenza: 21 operazioni su 100 (A) sotto 2 differenze; 29.911 operazioni hanno la posizione al tetto di 0,10 volte il conto.
* 573 operazioni di A attraversano le 17:00 per mancanza di prezzi e pagano la notte.
* `dati.minuti` è cambiato mentre la prova finiva (vedi in cima).
* Nessun comando è stato fermato dal blocco.

## Che cosa non è verificato
* Nessuna revisione indipendente; il video originale non è stato visto.
* Controllo a mano fatto solo sulla versione A; B, C e il 15 gennaio 2015 no.
* Niente con i prezzi del 2023 riempiti.
* La perdita dentro il giorno usa la chiusura di ogni minuto, senza il cambio in dollari, solo per le 28 coppie.
* Lira turca con interesse più alto di 20 punti: effetto quasi nullo (altre 20, A: da -32,82% a -32,83%); le 28 non hanno la lira.
* `operazioni_B` e `operazioni_C` non salvate (oltre 10 MB in tutto); si rifanno con `corri.py` e `analisi.py`. Il calcolo non usa numeri a caso, salvo la scelta delle operazioni del controllo (semi 68 e 680).

## Fatti per la scheda
* Nella fascia 00:00-04:00 di New York hanno almeno 15 minuti presenti in ogni ora solo 32 giorni su 100 per EURHUF, 65 per EURDKK, 77 per EURTRY, 84 per USDTRY (2016-2024).
* Nella fascia 17:00-21:00 di New York la stessa copertura c'è in 94 giorni-coppia su 100 per le 28 fra principali e incroci e in 71 su 100 per le altre 20 (2016-2024, prezzi di prima del riempimento del 2023).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Tutte in `forex/ricerca/prova_068/AMBIGUITA.md` (chiuse alle 10:14 UTC, prima dei rendimenti), con la tabella di dove sta ogni spesa.
