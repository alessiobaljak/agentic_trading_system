# Prova 067: le feste giapponesi. Risultati sul 2016-2024

Calcolata il 2 gennaio 2027. Il 2025-2026 non è stato guardato.

## Riepilogo
* **Esame intero: no**, per tutte e tre le versioni: netto non positivo, anni in perdita, t e probabilità sotto la soglia.
* Versione A (fissata): -2,60% l'anno, discesa -21,3%, Sharpe -1,20, t robusto -3,35, probabilità 0,00.
* Anni in perdita della A: 2016, 2017, 2018, 2020, 2021, 2022, 2023, 2024 (solo il 2019 in guadagno).
* La A perde **anche prima delle spese**: -0,039% medio per operazione (il ritorno indietro atteso non si vede nella media; t sui 109 blocchi -2,39, conto semplice).
* Nessuna delle 7 coppie con lo yen chiude in guadagno da sola con la A.
* Il controllo sulle 21 coppie senza yen perde anche lui: la frase "il perché non regge perché il controllo guadagna quanto lo yen" non si applica.

## La prova come è scritta
`forex/ricerca/prova_067/REGOLE.md`. Dopo un blocco di feste giapponesi, alle 9:00 di Tokyo del rientro si va contro il movimento fatto nelle ore di Tokyo delle feste (A, C) o in tutta la chiusura (B); uscita alle 14:50 di Tokyo (A, B) o alle 16:50 di New York (C). 7 coppie con lo yen, 0,5 volte il conto ciascuna (al massimo 3,5 volte).

## Implementazione
* File: `forex/ricerca/prova_067/calcola.py` (nessuna casualità). Regole al salvataggio `3c583fc5`; il programma non è salvato in git (nessun salvataggio fatto da me).
* Letture chiuse prima dei rendimenti: `forex/ricerca/prova_067/AMBIGUITA.md` (con la tabella di dove sta ogni spesa).
* Uscite: `serie_A.csv`, `serie_B.csv`, `serie_C.csv` (gruppo); `serie_coppie_A.csv.gz` (30 coppie, ciascuna a 1 volta il conto: il gruppo è 0,5 volte la somma delle 7 con lo yen); `per_coppia.csv`; `operazioni_[A,B,C].csv.gz`.
* Somma delle operazioni e somma della serie del gruppo coincidono per le tre versioni.

## Controllo dei dati
* Rientri 109 e di lunedì 19, come nelle regole; per anno fra 10 e 14; prezzo di entrata presente in tutte le coppie con lo yen.
* Feste feriali: il programma ne usa 140, le regole ne contano 141. La differenza è il 31 dicembre 2024, il cui rientro cade nel 2025 e resta fuori.

## Controllo a mano di tre operazioni (prima del calcolo intero)
Scelte con seme 67, rifatte rileggendo i file dei minuti senza usare la funzione che calcola le operazioni (in comune con il programma: calendario dei blocchi, ora di uscita, finestre delle notizie, tabella delle spese). Netto uguale a quello del programma in tutte e tre.

| Versione, coppia | Entrata (Greenwich; Tokyo) | Uscita | Lato | Differenza | Scarto (due ordini) | Notte |
|---|---|---|---|---|---|---|
| A, CADJPY | 23 ott 2019 00:00; mercoledì 9:00 | 05:50 (14:50 di Tokyo) | venduta | 0,0187% | 0,004% | nessuna |
| A, AUDJPY | 23 set 2020 00:00; mercoledì 9:00 | 05:50 | comprata | 0,0174% | 0,004% | nessuna |
| C, NZDJPY | 22 mar 2023 00:00; mercoledì 9:00 | 21:00 (17:00 di New York, slittata di 10 minuti) | comprata | 0,021% | 0,004% | tripla, incassata 0,034% |

Protezioni non ce ne sono. Nessuno dei sei ordini cade in una finestra di notizie forti.

## Versioni provate
Tre (A, B, C), registrate in `forex/ricerca/prova_067/varianti.csv` insieme al controllo e alle 30 coppie da sole con la A. Nessuna esecuzione interrotta.

## Risultati per versione (gruppo di 7, conto da 10.000 $)
| Misura | A | B | C |
|---|---|---|---|
| Operazioni (blocchi) | 762 (109) | 746 (108) | 762 (109) |
| Rendimento l'anno | -2,60% | -0,75% | -1,50% |
| Discesa più grande | -21,3% | -7,7% | -19,0% |
| Perdita peggiore dentro un'operazione, minuto per minuto | -2,74% (26 set 2022) | -2,74% | -4,85% (11 ott 2016) |
| Sharpe (260 giorni) | -1,20 | -0,35 | -0,30 |
| t robusto | -3,35 | -1,06 | -0,90 |
| Probabilità che non sia fortuna | 0,00 | 0,12 | 0,17 |
| Mesi in guadagno su 100 (tutti i 108) | 20,4 | 29,6 | 32,4 |
| Mesi in guadagno su 100 (solo quelli con operazioni) | 27,2 | 40,0 | 43,2 |
| Lordo medio per operazione | -0,039% | +0,005% | -0,007% |
| Differenza fra i prezzi media | 0,019% | 0,019% | 0,022% |
| Scarto medio | 0,004% | 0,004% | 0,004% |
| Netto medio per operazione | -0,062% | -0,018% | -0,033% |
| Operazioni in guadagno | 41% | 45% | 46% |
| Blocchi in guadagno | 29% | 42% | 43% |
| Differenza pagata in tutto, sul conto | 7,16% | 7,03% | 8,29% |
| Scarto pagato in tutto, sul conto | 1,52% | 1,49% | 1,52% |
| Interessi pagati / incassati, sul conto | 0 / 0 | 0 / 0 | 0,029% / 0,067% |
| Con la differenza doppia, rendimento l'anno | -3,38% | -1,52% | -2,41% |
| Esame intero | no | no | no |

Anni in perdita: A 2016, 2017, 2018, 2020-2024; B 2016, 2017, 2019, 2022-2024; C 2016, 2017, 2018, 2020, 2021, 2024.

## Per anno (conto composto)
| Anno | A | B | C | A: operazioni | A: lordo medio | A: netto medio |
|---|---|---|---|---|---|---|
| 2016 | -2,40% | -5,14% | -0,15% | 91 | -0,031% | -0,053% |
| 2017 | -2,43% | -2,20% | -1,60% | 70 | -0,047% | -0,070% |
| 2018 | -1,84% | +0,98% | -2,61% | 84 | -0,022% | -0,043% |
| 2019 | +1,72% | -0,04% | +0,79% | 84 | +0,063% | +0,041% |
| 2020 | -4,18% | +1,78% | -5,58% | 84 | -0,078% | -0,101% |
| 2021 | -1,44% | +2,62% | -4,20% | 83 | -0,013% | -0,035% |
| 2022 | -4,17% | -2,77% | +0,46% | 98 | -0,059% | -0,087% |
| 2023 | -1,38% | -1,15% | +2,38% | 77 | -0,013% | -0,036% |
| 2024 | -7,02% | -0,55% | -2,71% | 91 | -0,137% | -0,159% |

## Per coppia (da sola, 1 volta il conto) e per valuta
Lo yen è in tutte: la tabella per coppia è anche quella per l'altra valuta. Nessun guadagno da attribuire a una valuta.

| Coppia | A: lordo medio | A: netto medio | A: l'anno | A: t | B: l'anno | C: l'anno |
|---|---|---|---|---|---|---|
| USDJPY | -0,019% | -0,035% | -0,43% | -1,65 | -0,22% | -0,37% |
| EURJPY | -0,034% | -0,053% | -0,64% | -2,20 | +0,01% | -0,28% |
| GBPJPY | -0,034% | -0,058% | -0,71% | -1,78 | -0,95% | +0,71% |
| AUDJPY | -0,057% | -0,079% | -0,96% | -2,14 | +0,44% | -0,82% |
| NZDJPY | -0,091% | -0,118% | -1,43% | -3,40 | -0,02% | -2,30% |
| CADJPY | -0,041% | -0,065% | -0,79% | -2,61 | -0,14% | -0,66% |
| CHFJPY | +0,003% | -0,023% | -0,28% | -1,32 | -0,61% | +0,78% |
| SGDJPY (a parte) | -0,051% | -0,103% | -1,25% | -4,27 | | |
| ZARJPY (a parte) | -0,035% | -0,207% | -2,43% | -5,25 | | |

Coppie in guadagno da sole: A 0 su 7 (e 0 su 2 a parte, 0 su 21 di controllo); B 2 su 7; C 2 su 7. Nessuna coppia da sola passa (probabilità della A contata su 30 coppie; la migliore 0,05).

## Controllo sulle 21 coppie senza yen (versione A, non decide)
2.279 operazioni; lordo medio -0,020%, netto medio -0,050%; con la stessa esposizione totale del gruppo -2,09% l'anno, discesa -17,5%, t -4,17, mesi in guadagno 19,4 su 100. Anni in perdita: tutti tranne il 2017. Prima delle spese il risultato è negativo anche qui, circa la metà di quello con lo yen.

## I giorni da ricordare (sul conto, A / B / C)
* Rientro del 4 gennaio 2019 (dopo il 3 gennaio): +1,37% / +1,37% / +4,04%.
* Rientro del 30 aprile 2024 (dopo l'intervento del 29): -0,03% / +0,08% / +0,49%.
* 5 agosto 2024 e 7 ottobre 2016: nessuna operazione. 15 gennaio 2015: fuori dal periodo.
* Blocchi migliori della A: 15 gennaio 2019 +1,78%, 4 gennaio 2019 +1,37%, 19 luglio 2016 +1,30%. Peggiore: 13 agosto 2024 -1,69%.

## Sensibilità alle versioni vicine
Le tre versioni danno lo stesso esito. B (segnale su tutta la chiusura) e C (uscita a New York) perdono meno della A, ma sono in perdita e con sei anni negativi; il lordo medio di B e C è vicino a zero, sotto la spesa.

## Anomalie e possibili errori
* Nella C 26 uscite su 762 slittano di oltre 5 minuti dalle 16:50 di New York; 19 pagano o incassano una notte. Le slittate valgono -3,12% del conto sul -12,62% totale della C; le altre -9,50%.
* Nella B mancano i prezzi del segnale per 2-4 blocchi per coppia con lo yen.
* Un giorno di festa senza prezzo delle 9:00 o delle 15:00 di Tokyo in quasi tutte le coppie (2 o 3 in alcune di controllo).
* Segnale esattamente zero: CADJPY 1, ZARJPY 3, alcune di controllo 1. Senza entrata: nessuna con lo yen, 6 in tutto nel controllo.
* Nessun ordine del gruppo cade in una finestra di notizie forti (spesa per 3 mai applicata sullo yen).
* Lato venduto e comprato della A: netto medio -0,079% e -0,042%.
* Nessun errore trovato negli strumenti comuni.

## Versioni non previste che proporrei
Nessuna. Girare il verso dopo aver visto il risultato sarebbe una scelta fatta sui dati; non è stata calcolata.

## Domande aperte
* La scheda chiede di calcolare le regole su tutte le 48 coppie; questa prova ne fissa 30. Le altre 18 non sono calcolate (non cambia l'esito del gruppo giudicato).

## Che cosa non è verificato
* La differenza fra i prezzi alle 9:00 di Tokyo del giorno di rientro viene da un mese campione per anno, non da quei giorni; lo scarto è una stima.
* I prezzi di HistData nelle ore di Tokyo non sono stati confrontati con una seconda fonte.
* Il controllo a mano copre tre operazioni e usa calendario dei blocchi e tabella delle spese del programma.
* Nessun revisore ha controllato il programma. Nessuna prova del 2025-2026.

## Fatti per la scheda
* Il file delle feste dell'ufficio di gabinetto del Giappone (gratis, dal 1955) non contiene le chiusure delle banche del 31 dicembre, 2 e 3 gennaio: vanno aggiunte a mano.
* Sulle sette coppie con lo yen il primo prezzo dalle 16:50 di New York arriva dopo le 16:55 in circa 3 casi su 100 (26 su 762, campione di 109 giorni del 2016-2024).

## Letture scelte
Quelle di `forex/ricerca/prova_067/AMBIGUITA.md` (chiuse prima dei rendimenti). Altre, scritte nel programma prima del calcolo e non riportate lì:
* SGDJPY, ZARJPY e il controllo si calcolano solo con la versione A; B e C per coppia sono riportate solo per le sette del gruppo.
* La "differenza doppia" raddoppia tutta la differenza, commissione compresa.
* La perdita dentro l'operazione usa le chiusure di ogni minuto, rispetto al conto all'apertura.
