# Programma 5: stato e registro delle idee

Regole: `REGOLE.md`. Aggiornato a ogni passo. **Strategie valide finora: 0** (servono 3 per scrivere al proprietario).

## Dove siamo

* 18 ott 2026, sera: regole scritte; dati delle 12 monete scaricati e verificati (candele da 1 minuto, `metrics`, funding,
  premio sullo spot a 1 ora).
* Le idee a 1 minuto (I-001 ... I-007) cadono tutte in C: a pochi minuti il lordo è vicino a zero contro costi di
  0,12-0,17%.
* Quattro esplorazioni a ore su C (REGOLE.md, 6bis): E-001 (13 celle promosse su 353), E-002 (11 su 96), E-003 (26 su
  185), E-004 (4 su 70). Le idee promosse I-010 ... I-016 passano C, ma **nessuna** supera V.
* **Cosa abbiamo capito**: (1) il fenomeno più forte e costante è il **rimbalzo dopo i crolli**: su C in tutti e tre gli
  anni e su 12 monete su 12, e anche su V (2023) **positivo dopo i costi in tutte e sei le varianti** di I-010 e I-016, ma
  senza la forza statistica richiesta (nel 2023 i crolli sono pochi); (2) E-004 dice **quali** crolli rimbalzano: quelli
  in cui il perpetuo scende sotto lo spot (premio nel 10% più basso): +1,36-1,43% in 4 ore, contro +0,12-0,55% dei crolli
  senza sconto, che nel 2022 continuano a scendere; (3) le idee di tendenza e di continuazione (I-011, I-013c, I-014) su V
  fanno quanto il caso: era il rialzo del mercato, non il segnale; (4) la scossa propria coperta con BTC (I-015) regge su C
  e cade su V.
* La soglia di V era troppo severa per idee a eventi rari dopo cui c'è anche R: corretta **per le idee nuove**
  (REGOLE.md, 6ter), con le idee parenti di un V positivo provate solo su R con la soglia severa.
* **I-017** (il rimbalzo dopo i crolli, prova solo su R): la candidata c4 (long dopo un crollo di 4 ore con z ≤ −5, 12
  ore) su R fa **+2,20% netto a trade** (211 trade), positivo nel 2024 (+3,13%), 2025 (+1,61%) e 2026 (+1,01%), a costi
  doppi (+2,03%), togliendo il giorno migliore (+1,77%) e su 12 monete su 12; ma p è **0,0037** contro la soglia 0,0017:
  **bruciata**. Il fenomeno è positivo in C, V e R, ma è raro (circa 75 trade l'anno su 12 monete, e i crolli arrivano
  insieme su tutte): con la storia che c'è non si può dimostrare alla soglia scelta. Lo dice il calcolo, non un'opinione.
* I-018: numero non usato (era la salita senza premio, rinviata).
* **E-005 e I-020** (scalping con ordini limite in entrata e in uscita: acquisto a 3σ sotto il prezzo, rivendita a 0,5-1σ
  sopra): su C netto +0,19-0,32% a trade su oltre 6.000 trade, 12 monete, t fino a 7; su V (costruzione) già sceso a
  +0,02-0,15%; su R (una volta) **zero**: −0,01% / +0,01% / +0,05%, intervalli intorno allo zero. **Bruciata.** Lezione:
  il vantaggio di chi fornisce liquidità nelle code delle candele era grande nel 2020-2021 e si è chiuso anno dopo anno
  (2022 piccolo, 2023 più piccolo, 2024-2026 niente): il mercato è diventato più efficiente nelle microstrutture. Le
  inefficienze di questo tipo vanno cercate sui dati recenti, non sul 2020-2021.

## Fase 2 (REGOLE.md, sezioni 7 e 7bis)

* 18 ott 2026, 16:45 UTC: periodi spostati sul recente (costruzione C2 = 2024-01 → 2025-06, prova V2 = 2025-07 →
  2026-09, una volta per idea); 12 monete nuove scelte con la regola (`universo_fase2.json`).
* 17:15 UTC, istruzione del proprietario: l'intero universo o almeno le 100 monete più scambiate. Universo esteso in
  `universo_top100.json` (regola scritta prima; le 24 della fase 2 tutte dentro); scarico dal settembre 2023 in corso.
* Esplorazioni scritte prima del calcolo: E-101, E-102, E-103 (24 monete) ed E-111, E-112, E-113 (100 monete). Le idee
  della fase 2 si chiamano J-NNN e si provano su V2 sulle 100 monete.
* Risultati sulle 24 monete (C2): E-101 31 celle promosse su 468, E-102 5 su 104, E-103 6 su 46. **Cosa abbiamo capito**:
  nel 2024-2025 i due fenomeni più forti sono (1) la **continuazione dopo le salite forti** (1-4 ore oltre 3σ: il prezzo
  continua a salire per 4-72 ore, su 22-24 monete su 24, in tutti e tre i semestri), che nel 2020-2022 non c'era; (2) il
  **rimbalzo dopo i crolli**, ancora più forte (+4,4-4,8% a trade su 24 ore, concentrato in pochi giorni: 5 mar, 13 apr,
  5 ago, 20 dic 2024; 3 feb, 7 apr 2025). Le reti d'acquisto a 6σ rendono ancora (+0,49-0,74% netto), quelle a 3σ meno.
* Idee J-001 ... J-010: tutte passano C2 (`idee/J-NNN/C2.md`); regole congelate con le impronte (commit `bba987e4`).
* **V2 (18 ott, 18:00-18:45 UTC, una volta per idea, sulle 100 monete o sulle 88 fuori dalla fase 1): nessuna delle dieci
  passa.** Il primo giro si è interrotto per un difetto tecnico (due calcoli in parallelo scrivevano lo stesso file di
  appoggio delle barre orarie) prima di scrivere qualunque risultato; i file sono stati ricostruiti in ordine e il calcolo
  rifatto identico (unica eccezione: una prova di un minuto su una moneta di J-002 prima del giro). **Cosa abbiamo
  capito**: (1) nei 15 mesi recenti la seconda metà del 2025 è andata male per i rimbalzi (J-004 −7,9% a trade nella
  variante b, J-006 −3,8%) e il 2026 bene per tutto ciò che è long; (2) le idee di continuazione restano positive (J-002
  +0,4-1,4%, J-005 +0,4-0,9%, J-001 +0,1-1,6%) ma **quanto un ingresso a caso nello stesso mese** (caso +0,2-1,9%): era il
  mercato, non il segnale; (3) la più vicina è J-005b (volume dieci volte il solito in un'ora in salita, long un giorno):
  +0,93% netto, intervallo +0,24; +1,63, tutte e due le metà positive, ma p 0,0030 contro 0,0025 e solo +0,26% sopra il
  caso; (4) le reti d'acquisto nelle code (J-009, J-010) e le idee di sessione (J-007, J-008) non reggono.

| Idea | Stato | C2: netto a trade (trade) — V2: netto, p, caso |
|---|---|---|
| J-001 | **bruciata in V2** | a +1.74% (360); b +0.80% (360); c +2.67% (286) — V2: a +0.51% (p 0.1096, caso +0.45%); b +0.11% (p 0.3599, caso +0.04%); c +1.57% (p 0.0109, caso +1.89%) |
| J-002 | **bruciata in V2** | a +3.87% (372); b +2.87% (772); c +1.27% (1628) — V2: a +1.40% (p 0.0957, caso +1.79%); b +0.78% (p 0.1553, caso +0.94%); c +0.43% (p 0.0747, caso +0.15%) |
| J-003 | **bruciata in V2** | a +1.06% (1454); b +1.50% (496); c +1.12% (876) — V2: a +0.21% (p 0.1722, caso +0.05%); b +0.11% (p 0.4015, caso +0.20%); c +0.38% (p 0.0354, caso +0.11%) |
| J-004 | **bruciata in V2** | a +4.67% (268); b +4.56% (252); c +4.36% (250) — V2: a +0.55% (p 0.3658, caso -0.35%); b -3.19% (p 0.9383, caso +0.34%); c +1.55% (p 0.0706, caso -0.33%) |
| J-005 | **bruciata in V2** | a +1.01% (1749); b +1.87% (430) — V2: a +0.44% (p 0.0413, caso +0.32%); b +0.93% (p 0.0030, caso +0.67%) |
| J-006 | **bruciata in V2** | a +4.79% (345); b +1.52% (527) — V2: a -0.66% (p 0.6105, caso +0.00%); b -0.45% (p 0.6694, caso -0.14%) |
| J-007 | **bruciata in V2** | a +0.34% (1556); b +0.69% (364) — V2: a -0.17% (p 0.9125, caso -0.09%); b +0.00% (p 0.5020, caso -0.03%) |
| J-008 | **bruciata in V2** | a +0.26% (1636); b +0.61% (393) — V2: a -0.24% (p 0.9792, caso -0.11%); b -0.32% (p 0.9553, caso -0.10%) |
| J-009 | **bruciata in V2** | a +0.49% (965); b +0.74% (901) — V2: a -0.09% (p 0.5376, caso -0.11%); b +0.26% (p 0.2946, caso -0.10%) |
| J-010 | **bruciata in V2** | a +2.58% (715); b +0.20% (5891); c +1.03% (3192) — V2: a +1.04% (p 0.1754, caso +0.06%); b +0.13% (p 0.1468, caso -0.09%); c +0.36% (p 0.1343, caso +0.07%) |

* **Universo esteso (100 monete), 18 ott sera**: dati scaricati e verificati (impronte, commit `758413fb`); E-111 (468
  celle), E-112 (104), E-113 (46), E-114 (12 fattori fra monete): **nessuna cella promossa** fuori dalle famiglie già
  provate su V2. I fattori classici fra monete (volatilità, beta, salti, illiquidità, distanza dal massimo, asimmetria) nel
  2024-2025 sulle 100 monete non danno niente (|t| sotto 0,8). La continuazione dopo le salite resta la più forte anche
  sulle 100 monete su C2 (t 3,7), ma è già vista su V2.

## Fase 3 (REGOLE.md, sezione 8): la scelta che si adatta

* 18 ott, 20:40 UTC: regole scritte prima; **M-001** (ogni mese le 10 celle migliori dei 3, 6 o 12 mesi prima, solo con i
  trade già chiusi), congelata con le impronte (commit `3b173fc0`); calcolo sul periodo W (2020-2026/09) in corso.

* **Esito di M-001 su W (una volta)**: M-001c (finestra di 12 mesi) **+1,32% netto a trade** su 18.435 trade, intervallo
  +0,82; +1,82, p 0,0001, positivo nel 2021, 2024, 2025, 2026, a costi doppi, senza il giorno migliore e su V2 (+1,04%);
  **non passa** per la prova a placebo (−0,164% contro la soglia −0,170%). M-001a (6 mesi): positivo in 3 anni su 6;
  M-001b (3 mesi): p 0,0021. **Diagnosi dopo l'esame** (`idee/M-001/diagnosi.json`): il placebo con 200 ripetizioni dà
  −0,207% contro costi 0,187% (nessun difetto: era rumore); ingressi a caso nello stesso mese con la stessa direzione
  +0,91% contro +1,35%: **due terzi del guadagno sono il mercato** (la procedura è long nei mesi che salgono), un terzo
  il momento d'ingresso. **Cosa abbiamo capito**: scegliere ogni mese le celle migliori dell'anno prima funziona sul
  passato soprattutto come una tendenza di lungo periodo; il vantaggio di tempismo puro è piccolo.
* **Prova in avanti (REGOLE.md, sezione 9)**, registrata prima di guardare i dati da ottobre: M-001c (24 monete), M-002
  (scelta per il vantaggio sul caso, 100 monete), M-003 (M-001c sulle 100 monete); soglia 0,05/3. **Primo conteggio
  (dati fino al 17 ottobre)**: M-001c −0,78% a trade (134 trade, in corso); M-003 −1,15% (347, in corso); **M-002
  +0,29% su 834 trade: verdetto, non passa** (p 0,33). `avanti/A.md`. Aggiornamento del 19 ottobre mattina: l'archivio
  non ha ancora pubblicato giorni dopo il 17 ottobre, conteggi invariati; seconda tornata (N-001..N-003) senza trade chiusi
  (`avanti/A2.md`). Aggiornamento del 21 ottobre (dati fino al 19 ottobre): M-001c 147 trade chiusi su 400, M-003 377 su
  400 (in corso), M-002 921 (non passa, p 0,31); la seconda tornata ancora senza trade chiusi.
  **Aggiornamento del 22 ottobre (dati fino al 20 ottobre): verdetto di M-003, non passa** (416 trade chiusi, −1,96% a trade,
  intervallo −4,61; +0,69, p 0,93; a costi doppi −2,20%, il caso −0,08%). M-001c 155 su 400 (−0,73%, in corso); M-002 982 (non
  passa, p 0,28); seconda tornata: N-001 2 trade chiusi, N-002 4, N-003 0.
  Aggiornamento del 23 ottobre (dati fino al 21 ottobre): M-001c 165 su 400 (−0,70%, in corso); M-002 1.088 (+1,09%, non passa,
  p 0,09); M-003 433 (−1,66%, verdetto già dato: non passa); seconda tornata: N-001 3 trade chiusi, N-002 6, N-003 0.
  Aggiornamento del 24 ottobre (dati fino al 22 ottobre): M-001c 165 su 400 (in corso); M-002 1.135 (non passa, p 0,11); M-003 446
  (non passa); seconda tornata: N-001 9 trade chiusi, N-002 7, N-003 0.
  Aggiornamento del 25 ottobre (dati fino al 23 ottobre): M-001c 171 su 400 (−0,73%, in corso); M-002 1.150 (+1,12%, non passa,
  p 0,12); M-003 457 (non passa); seconda tornata: N-001 11 trade chiusi (−1,17%), N-002 10 (+0,24%), N-003 1.
  Aggiornamento del 26 ottobre (dati fino al 24 ottobre): M-001c 173 su 400 (in corso); M-002 1.241 (non passa, p 0,13); M-003 480
  (non passa, p 0,93); seconda tornata: N-001 16 trade chiusi, N-002 16, N-003 2.
  Aggiornamento del 27 ottobre (dati fino al 25 ottobre): M-001c 173 su 400 (in corso); M-002 1.267 (+0,92%, non passa, p 0,19);
  M-003 494 (−1,93%, non passa, p 0,95); seconda tornata: N-001 17 trade chiusi, N-002 16, N-003 3.
  Aggiornamento del 28 ottobre (dati fino al 26 ottobre): M-001c 175 su 400 (in corso); M-002 1.368 (+0,72%, non passa, p 0,23);
  M-003 511 (−2,10%, non passa, p 0,97); seconda tornata: N-001 23 trade chiusi, N-002 18, N-003 4.
  Aggiornamento del 29 ottobre (dati fino al 27 ottobre): M-001c 177 su 400 (in corso); M-002 1.380 (+0,72%, non passa, p 0,24);
  M-003 513 (−2,09%, non passa, p 0,97); seconda tornata: N-001 23 trade chiusi, N-002 18, N-003 4.
  Aggiornamento del 30 ottobre (dati fino al 28 ottobre): M-001c 178 su 400 (−0,76%, in corso); M-002 1.439 (+0,69%, non passa, p 0,24); M-003 526 (−2,15%, non passa, p 0,97); seconda tornata: N-001 25 trade chiusi (−4,07%), N-002 20 (−0,51%), N-003 5 (+1,67%).
  Aggiornamento del 31 ottobre (dati fino al 29 ottobre): M-001c 181 su 400 (in corso); M-002 1.463 (non passa, p 0,25); M-003 543 (non passa, p 0,98); seconda tornata: N-001 25 trade chiusi, N-002 20, N-003 5 (invariati).
  Aggiornamento del 1° novembre (dati fino al 30 ottobre): M-001c 215 su 400 (in corso); M-002 1.513 (non passa, p 0,25); M-003 570 (non passa, p 0,98); seconda tornata: N-001 34 trade chiusi, N-002 21, N-003 6.
  Aggiornamento del 2 novembre (dati fino al 31 ottobre): M-001c 224 su 400 (in corso); M-002 1.539 (non passa, p 0,23); M-003 583 (non passa, p 0,97); seconda tornata: N-001 35 trade chiusi, N-002 23, N-003 6.
  Aggiornamento del 3 novembre (dati fino al 1° novembre): M-001c 228 su 400 (in corso); M-002 1.642 (non passa, p 0,22); M-003 600 (non passa, p 0,97); seconda tornata: N-001 43 trade chiusi, N-002 30, N-003 6.
  Aggiornamento del 4 novembre (dati fino al 2 novembre): M-001c 230 su 400 (in corso); M-002 1.660 (non passa, p 0,24); M-003 686 (non passa, p 0,98); seconda tornata: N-001 48 trade chiusi, N-002 31, N-003 23.
  Aggiornamento del 5 novembre (dati fino al 3 novembre): M-001c 233 su 400 (in corso); M-002 1.680 (non passa, p 0,25); M-003 704 (non passa, p 0,99); seconda tornata: N-001 49 trade chiusi, N-002 31, N-003 27.
  Aggiornamento del 6 novembre (dati fino al 4 novembre): M-001c 250 su 400 (in corso); M-002 1.730 (non passa, p 0,23); M-003 719 (non passa, p 0,99); seconda tornata: N-001 50 trade chiusi, N-002 34, N-003 28 (la seconda tornata rilanciata da sola dopo il limite di 50 minuti dello script).
  Rifatto il 6 novembre alle 09:30 UTC con il 28 ottobre, che mancava nell'archivio pubblico di Binance per tutte le monete (preso dall'interfaccia pubblica, `strumenti/buchi_archivio_minuti.py`): M-001c 264 su 400 (in corso); M-002 1.908 (non passa, p 0,16); M-003 742 (non passa, p 0,99); N-001 55, N-002 34, N-003 30.
  Aggiornamento del 7 novembre (dati fino al 5 novembre): M-001c 276 su 400 (in corso); M-002 1.916 (non passa, p 0,16); M-003 749 (non passa, p 0,99); N-001 59, N-002 40, N-003 30.
  Aggiornamento dell'8 novembre (dati fino al 7 novembre; scaricati da zero sul disco nuovo dal giugno 2025): M-001c 314 su 400 (in corso, +0,09% a trade: le 276 di ieri identiche, le 38 nuove +7,4% in media); M-002 2.197 (non passa, p 0,09); M-003 880 (non passa, p 0,98); N-001 66, N-002 53, N-003 30.
  Aggiornamento del 10 novembre (dati fino all'8 novembre): M-001c 326 su 400 (in corso, −0,37% a trade); M-002 2.285 (non passa, p 0,09); M-003 919 (non passa, p 0,99); N-001 68, N-002 54, N-003 31.
  Aggiornamento dell'11 novembre (dati fino al 9 novembre): M-001c 332 su 400 (in corso, −0,39% a trade); M-002 2.296 (non passa, p 0,10); M-003 930 (non passa, p 0,99); N-001 68, N-002 54, N-003 32.
  Aggiornamento del 12 novembre (dati fino al 10 novembre): M-001c 357 su 400 (in corso, −0,28% a trade); M-002 2.383 (non passa, p 0,11); M-003 1.020 (non passa, p 0,98); N-001 72, N-002 80, N-003 39.
  Aggiornamento del 13 novembre (dati fino all'11 novembre; la seconda tornata rifatta a parte dopo il limite di tempo del giro): M-001c 364 su 400 (in corso, −0,40% a trade); M-002 2.570 (non passa, p 0,07); M-003 1.050 (non passa, p 0,98); N-001 75, N-002 80, N-003 39.
  Aggiornamento del 14 novembre (dati fino al 12 novembre; la seconda tornata di nuovo rifatta a parte: lo scarico più i due calcoli superano ormai i 55 minuti): M-001c 368 su 400 (in corso, −0,47% a trade); M-002 2.601 (non passa, p 0,07); M-003 1.070 (non passa, p 0,98); N-001 75, N-002 82, N-003 42.
  Aggiornamento del 15 novembre (dati fino al 13 novembre; tutto il giro entro il tempo): M-001c 377 su 400 (in corso); M-002 2.677 (non passa, p 0,08); M-003 1.092 (non passa, p 0,98); N-001 76, N-002 87, N-003 44.
  Aggiornamento del 16 novembre (dati fino al 14 novembre; la seconda tornata rifatta a parte): M-001c 377 su 400 (in corso, nessun trade chiuso in più); M-002 2.769 (non passa, p 0,16); M-003 1.127 (non passa, p 0,98); N-001 76, N-002 99, N-003 44.
  Aggiornamento del 17 novembre (dati fino al 15 novembre): **M-001c arriva a 422 trade chiusi: verdetto, NON PASSA** (−0,41% netto a
  trade, intervallo al 95% −1,94; +1,24, p 0,72 contro la soglia 0,0167; a costi doppi −0,61%); con M-002 (2.904, p 0,17) e M-003
  (1.166, p 0,98) già bocciate, **nessuna procedura di scelta mensile del programma 5 passa la prova in avanti**. Seconda tornata in
  corso: N-001 76, N-002 117, N-003 45.
  Aggiornamento del 18 novembre (dati fino al 16 novembre; il giro interrotto dal riavvio del contenitore e rilanciato, la seconda
  tornata rifatta a parte): M-001c 455 (già bocciata, −0,49% a trade, p 0,77); M-002 3.196 (p 0,28) e M-003 1.361 (p 0,98) non passano;
  seconda tornata in corso: N-001 81 (−2,24% a trade), N-002 144 (+0,07%, p 0,42), N-003 95 (−1,18%).
  Aggiornamento del 19 novembre (dati fino al 17 novembre; la seconda tornata rifatta a parte dopo il limite di tempo): M-001c 456
  (già bocciata, −0,49% a trade); M-002 3.313 (p 0,36) e M-003 1.373 (p 0,98) non passano; seconda tornata in corso: N-001 85 (−2,14%),
  N-002 146 (+0,04%, p 0,46), N-003 95 (−1,18%).
  Aggiornamento del 20 novembre (dati fino al 18 novembre; per la prima volta le due tornate lanciate una dopo l'altra, tutte e due nel
  tempo): M-001c 457 (già bocciata, −0,49% a trade); M-002 3.356 (p 0,37) e M-003 1.427 (p 0,99) non passano; seconda tornata in corso:
  N-001 89 (−2,37%), N-002 146 (+0,04%, p 0,46), N-003 97 (−1,28%).
  Aggiornamento del 21 novembre (dati fino al 19 novembre): M-001c 457 (già bocciata, −0,49% a trade); M-002 3.373 (p 0,36) e M-003
  1.436 (p 0,99) non passano; seconda tornata in corso: N-001 91 (−2,16%), N-002 146 (+0,04%, p 0,46), N-003 98 (−1,34%).
  Aggiornamento del 22 novembre (dati fino al 20 novembre): M-001c 458 (già bocciata, −0,49% a trade); M-002 3.456 (p 0,43) e M-003
  1.458 (p 0,99) non passano; seconda tornata in corso: N-001 93 (−2,19%), N-002 156 (+0,01%, p 0,48), N-003 99 (−1,29%). Paper del
  programma 6: le 24 monete entrate nell'universo nelle ultime 4 settimane sono tutte monete (exchangeInfo, «COIN»).
  Aggiornamento del 23 novembre (dati fino al 21 novembre): M-001c 477 (già bocciata, −0,41% a trade); M-002 3.653 (p 0,40) e M-003
  1.543 (p 0,99) non passano; seconda tornata in corso: N-001 97 (−2,22%), N-002 165 (+0,06%, p 0,43), N-003 99 (−1,29%). Paper del
  programma 6: le 24 monete entrate nell'universo sono tutte monete (exchangeInfo, «COIN»).
  Aggiornamento del 24 novembre (dati fino al 22 novembre): M-001c 490 (già bocciata, −0,40% a trade); M-002 3.744 (p 0,41) e M-003
  1.562 (p 0,99) non passano; seconda tornata in corso: N-001 98 (−2,19%), N-002 166 (+0,06%, p 0,44), N-003 100 (−1,26%). Paper del
  programma 6: le 25 monete entrate nell'universo sono tutte monete (exchangeInfo, «COIN»).
  Aggiornamento del 25 novembre (dati fino al 23 novembre): M-001c 503 (già bocciata, −0,46% a trade); M-002 3.938 (p 0,25) e M-003
  1.592 (p 0,99) non passano; seconda tornata in corso: N-001 101 (−1,67%), N-002 170 (+0,14%, p 0,35), N-003 101 (−1,29%). Paper del
  programma 6: le 25 monete entrate nell'universo sono tutte monete (exchangeInfo, «COIN»).
  Aggiornamento del 26 novembre (dati fino al 24 novembre): M-001c 540 (già bocciata, −0,82% a trade); M-002 3.998 (p 0,25) e M-003
  1.629 (p 0,99) non passano; seconda tornata in corso: N-001 122 (−2,66%), N-002 170 (+0,14%, p 0,35), N-003 102 (−1,18%). Paper del
  programma 6: dati ancora fino al 23 novembre (nessun giorno nuovo nell'archivio); le 25 monete entrate nell'universo sono tutte monete
  (exchangeInfo, «COIN»).
  Correzione del 27 novembre (audit del 26 novembre): la frase del 26 novembre «nessun giorno nuovo nell'archivio» è falsa. Il 24
  novembre era nell'archivio dal 25/11 alle 08:46 GMT (WLDUSDT-1d-2026-11-24.zip). Lo scarico del paper del programma 6 si era
  fermato a metà per una lettura interrotta (`http.client.IncompleteRead` in `strumenti/scarico.py`, `_leggi`, che riprovava solo
  sugli errori di connessione) e «|| true» in `programma6/paper/aggiorna.sh` lo nascondeva. Nelle impronte (commit 1d0cfac) 725
  monete attive su 884 avevano il 24 e 159 no, e il pannello toglie l'ultimo giorno quando lo ha meno del 90% delle monete. Lo stesso
  era successo il 20 novembre: 262 monete su 884 con il 18 (commit c74b1c9). Dal 27 novembre lo scarico riprova anche su quell'errore,
  l'errore di una moneta non ferma le altre, e PAPER.md scrive in fondo «Scarico incompleto: N monete senza il giorno …» quando
  mancano monete.
  Aggiornamento del 27 novembre (dati fino al 25 novembre): M-001c 544 (già bocciata, −0,81% a trade); M-002 4.048 (p 0,24) e M-003
  1.643 (p 0,99) non passano; seconda tornata in corso: N-001 124 (−2,65%), N-002 170 (+0,14%, p 0,35), N-003 102 (−1,18%). Paper del
  programma 6: dati fino al 25 novembre, scarico completo al primo giro con la correzione (884 monete attive, nessuna senza il 25; il
  calcolo, fermato dal limite di tempo dei comandi alle 07:30, è stato rifatto alle 11:18-11:38); le 25 monete entrate nell'universo sono
  tutte monete (exchangeInfo, «COIN»).
  Aggiornamento del 28 novembre (dati fino al 26 novembre): M-001c 559 (già bocciata, −0,76% a trade); M-002 4.087 (p 0,24) e M-003
  1.685 (p 0,99) non passano; seconda tornata in corso: N-001 127 (−2,70%), N-002 171 (+0,16%, p 0,35), N-003 106 (−1,48%). Paper del
  programma 6: dati fino al 26 novembre, il primo giro con il motore nuovo (funding vero per 645 monete, 0 errori; 70 non monete tolte;
  0 giorni in coda tolti; scarico completo, 884 monete); le 25 monete entrate nell'universo sono tutte monete (exchangeInfo, «COIN»).
  Aggiornamento del 29 novembre (dati fino al 27 novembre): M-001c 562 (già bocciata, −0,74% a trade); M-002 4.119 (p 0,23) e M-003
  1.711 (p 0,996) non passano; seconda tornata in corso: N-001 135 (−2,54%), N-002 187 (+0,27%, p 0,24), N-003 108 (−1,48%). Paper del
  programma 6: dati fino al 27 novembre, scarico completo (884 monete), funding vero per 645 monete (0 errori); le 25 monete entrate
  nell'universo sono tutte monete (exchangeInfo, «COIN»).
  Aggiornamento del 30 novembre (dati fino al 28 novembre): M-001c 562 (già bocciata, −0,74% a trade); M-002 4.190 (p 0,21) e M-003
  1.756 (p 0,997) non passano; seconda tornata in corso: N-001 139 (−2,54%), N-002 188 (+0,26%, p 0,25), N-003 109 (−1,54%). Paper del
  programma 6: dati fino al 28 novembre, scarico completo (884 monete), funding vero per 645 monete (0 errori); le 25 monete entrate
  nell'universo sono tutte monete (exchangeInfo, «COIN»).
  Aggiornamento del 1° dicembre (dati fino al 29 novembre): M-001c 563 (già bocciata, −0,73% a trade); M-002 4.221 (p 0,21) e M-003
  1.778 (p 0,996) non passano; seconda tornata in corso: N-001 144 (−2,45%), N-002 188 (+0,26%, p 0,25), N-003 112 (−1,48%). Paper del
  programma 6: dati fino al 29 novembre, scarico completo (884 monete), funding vero per 645 monete (0 errori); le 23 monete entrate
  nell'universo sono tutte monete (exchangeInfo, «COIN»).
  Aggiornamento del 2 dicembre (dati fino al 30 novembre): M-001c 563 (già bocciata, −0,71% a trade); M-002 4.250 (p 0,19) e M-003
  1.805 (p 0,994) non passano; seconda tornata in corso: N-001 147 (−1,98%), N-002 188 (+0,30%, p 0,22), N-003 113 (−1,25%). Paper del
  programma 6: dati fino al 30 novembre, funding vero per 645 monete (0 errori); le 23 monete entrate nell'universo sono tutte monete
  (exchangeInfo, «COIN»).
  Aggiornamento del 3 dicembre (dati fino al 1° dicembre): M-001c 574 (già bocciata, −0,68% a trade); M-002 4.295 (p 0,19) e M-003
  1.813 (p 0,993) non passano; seconda tornata in corso: N-001 152, N-002 189, N-003 114 trade chiusi su 400. Paper del programma 6:
  dati fino al 1° dicembre, funding vero per 645 monete (0 errori); le 23 monete entrate nell'universo sono le stesse di ieri (tutte monete).
  Aggiornamento del 4 dicembre (dati fino al 2 dicembre): M-001c 578 (già bocciata, −0,68% a trade); M-002 4.341 (p 0,19) e M-003
  1.828 (p 0,994) non passano; seconda tornata in corso: N-001 154, N-002 189, N-003 115 trade chiusi su 400. Paper del programma 6:
  dati fino al 2 dicembre, funding vero per 645 monete (0 errori); le monete entrate nell'universo sono le stesse di ieri (tutte monete).
  Aggiornamento del 5 dicembre (dati fino al 3 dicembre): M-001c 609 (già bocciata, −0,61% a trade); M-002 4.424 (p 0,20) e M-003
  1.852 (p 0,993) non passano; seconda tornata in corso: N-001 156, N-002 224, N-003 116 trade chiusi su 400. Paper del programma 6:
  dati fino al 3 dicembre, funding vero per 645 monete (0 errori); le monete entrate nell'universo sono le stesse (tutte monete).
  Aggiornamento del 6 dicembre (dati fino al 4 dicembre; la seconda tornata rifatta a parte dopo il limite di tempo): M-001c 639 (già
  bocciata); M-002 4.639 (p 0,32) e M-003 2.051 (p 0,996) non passano; seconda tornata in corso: N-001 169, N-002 227, N-003 117 trade
  chiusi su 400.
  Aggiornamento del 7 dicembre (dati fino al 5 dicembre): M-001c 689 (già bocciata); M-002 4.928 (p 0,48) e M-003 2.359 (p 0,997) non
  passano; seconda tornata in corso: N-001 199, N-002 254, N-003 117 trade chiusi su 400.
  Aggiornamento dell'8 dicembre (dati fino al 6 dicembre; minuti riscaricati da zero dal giugno 2025 dopo il cambio di contenitore):
  M-001c 637 (già bocciata; ieri 689: il conto rifatto sui minuti riscaricati ha meno trade, da capire), M-002 5.377 (p 0,56) e M-003
  2.424 (p 0,99) non passano; seconda tornata in corso: N-001 207 (−1,27% a trade), N-002 288 (−0,24%), N-003 170 (+1,31%, p 0,36) su 400.
  Aggiornamento del 10 dicembre sera (dati fino all'8 dicembre; i mattini del 9 e del 10 saltati per la sessione ferma): M-003 2.661 non
  passa (p 0,99); seconda tornata in corso: N-001 231, N-002 298, N-003 187 trade chiusi su 400.
  Aggiornamento del 12 dicembre (dati fino al 10 dicembre): M-001c 672 (già bocciata, p 0,96); M-002 5.717 (p 0,52) e M-003 2.707 (p 0,99)
  non passano; seconda tornata in corso: N-001 237, N-002 298, N-003 188 trade chiusi su 400.
  Aggiornamento del 13 dicembre (con la regola del passaggio anticipato): M-001c 672 (p 0,96), M-002 5.750 (p 0,53) e M-003 2.739
  (p 0,99) non passano; seconda tornata in corso: N-001 245
  (per passare prima serve p entro 0,0063), N-002 298 (0,0093), N-003 192 (0,0038) trade chiusi su 400.
  Aggiornamento del 14 dicembre: M-001c 673 (p 0,96), M-002 5.776 (p 0,54) e M-003 2.795 (p 0,99) non passano; seconda tornata in corso:
  N-001 249 (per passare prima serve p entro 0,0065), N-002 298 (0,0093), N-003 192 (0,0038) trade chiusi su 400.
  Aggiornamento del 15 dicembre: M-001c 675 (p 0,96), M-002 5.798 (p 0,54) e M-003 2.814 (p 0,99) non passano; seconda tornata in corso:
  N-001 254 (per passare prima serve p entro 0,0067), N-002 299 (0,0093), N-003 197 (0,0040) trade chiusi su 400.
  Aggiornamento del 16 dicembre: M-001c 676 (p 0,96), M-002 5.873 (p 0,53) e M-003 2.840 (p 1,00) non passano; seconda tornata in corso:
  N-001 259 (per passare prima serve p entro 0,0070), N-002 299 (0,0093), N-003 198 (0,0041) trade chiusi su 400.
  Aggiornamento del 17 dicembre: M-001c 677 (p 0,96), M-002 5.911 (p 0,53) e M-003 2.864 (p 1,00) non passano; seconda tornata in corso:
  N-001 263 (per passare prima serve p entro 0,0072), N-002 303 (0,0096), N-003 198 (0,0041) trade chiusi su 400.
  Aggiornamento del 18 dicembre: M-001c 678 (p 0,96), M-002 5.948 (p 0,55) e M-003 2.891 (p 1,00) non passano; seconda tornata in corso:
  N-001 267 (per passare prima serve p entro 0,0074), N-002 307 (0,0098), N-003 200 (0,0042) trade chiusi su 400.
  Aggiornamento del 19 dicembre: M-001c 682 (p 0,95), M-002 6.038 (p 0,49) e M-003 2.931 (p 0,99) non passano; seconda tornata in corso:
  N-001 275 (per passare prima serve p entro 0,0079), N-002 308 (0,0099), N-003 200 (0,0042) trade chiusi su 400.
  Aggiornamento del 20 dicembre: M-001c 689 (p 0,96), M-002 6.071 (p 0,46) e M-003 2.972 (p 0,98) non passano; seconda tornata in corso:
  N-001 283 (per passare prima serve p entro 0,0083), N-002 310 (0,0100), N-003 202 (0,0043) trade chiusi su 400.
  Aggiornamento del 21 dicembre: M-001c 693 (p 0,95), M-002 6.102 (p 0,44) e M-003 2.994 (p 0,97) non passano; seconda tornata in corso:
  N-001 286, N-002 310, N-003 205 trade chiusi su 400.
  Aggiornamento del 22 dicembre: M-001c 695 (p 0,95), M-002 6.116 (p 0,44) e M-003 3.017 (p 0,97) non passano; seconda tornata in corso:
  N-001 292, N-002 313, N-003 209 trade chiusi su 400.
  Aggiornamento del 23 dicembre: M-001c 698 (p 0,95), M-002 6.152 (p 0,45) e M-003 3.048 (p 0,98) non passano; seconda tornata in corso:
  N-001 299, N-002 317, N-003 213 trade chiusi su 400.
  Aggiornamento del 24 dicembre: M-001c 699 (p 0,95), M-002 6.173 (p 0,45) e M-003 3.070 (p 0,98) non passano; seconda tornata in corso:
  N-001 302, N-002 319, N-003 216 trade chiusi su 400.
  Aggiornamento del 25 dicembre: M-001c 704 (p 0,95), M-002 6.214 (p 0,46) e M-003 3.104 (p 0,98) non passano; seconda tornata in corso:
  N-001 309, N-002 319, N-003 217 trade chiusi su 400.
  Aggiornamento del 26 dicembre: M-001c 705 (p 0,95), M-002 6.233 (p 0,44) e M-003 3.122 (p 0,98) non passano; seconda tornata in corso:
  N-001 311, N-002 319, N-003 217 trade chiusi su 400.
  Aggiornamento del 27 dicembre: M-001c 707 (p 0,95), M-002 6.288 (p 0,41) e M-003 3.145 (p 0,98) non passano; seconda tornata in corso:
  N-001 314, N-002 319, N-003 218 trade chiusi su 400.
  Aggiornamento del 28 dicembre: M-001c 707 (p 0,95), M-002 6.298 (p 0,41) e M-003 3.166 (p 0,98) non passano; seconda tornata in corso:
  N-001 319, N-002 319, N-003 218 trade chiusi su 400.
  Aggiornamento del 29 dicembre: M-001c 707 (p 0,95), M-002 6.312 (p 0,42) e M-003 3.185 (p 0,98) non passano; seconda tornata in corso:
  N-001 323, N-002 319, N-003 219 trade chiusi su 400.
  Aggiornamento del 30 dicembre: M-001c 707 (p 0,95), M-002 6.320 (p 0,42) e M-003 3.200 (p 0,99) non passano; seconda tornata in corso:
  N-001 325, N-002 319, N-003 219 trade chiusi su 400.
  Aggiornamento del 31 dicembre: M-001c 708 (p 0,95), M-002 6.341 (p 0,41) e M-003 3.216 (p 0,99) non passano; seconda tornata in corso:
  N-001 330, N-002 320, N-003 220 trade chiusi su 400.
  Aggiornamento del 1 gennaio: M-001c 709 (p 0,95), M-002 6.370 (p 0,41) e M-003 3.231 (p 0,99) non passano; seconda tornata in corso:
  N-001 333, N-002 320, N-003 220 trade chiusi su 400.
  Aggiornamento del 2 gennaio: M-001c 714 (p 0,94), M-002 6.440 (p 0,34) e M-003 3.258 (p 0,97) non passano; seconda tornata in corso:
  N-001 339, N-002 324, N-003 220 trade chiusi su 400.

## Fase 4 (REGOLE.md, sezione 10): il libro degli ordini

* 18 ott sera: scaricato e riassunto a ore il libro degli ordini delle 24 monete (26.855 file giornalieri con il
  CHECKSUM, 2023-09-23 → 2026-10-17; impronte in `libro_impronte.json`). **E-201** (72 celle su C2): **nessuna promossa**.
  Il libro sottile durante una salita dà +10,9% in 12 ore ma su 24 casi in 18 mesi (troppo raro); un libro pieno di
  acquisti per 24 ore porta a una **discesa** di −1,2% nelle 72 ore dopo (t −2,7, 18 monete su 24: sotto la soglia). Gli
  squilibri a un'ora valgono −0,02/−0,04% a trade: troppo poco per i costi.

* **K-001** (modello ridge che mette insieme 21 segnali, compresi quelli del libro, portafoglio long-short delle 4 migliori
  e 4 peggiori previsioni ogni giorno): su C2 +0,16% al giorno sugli stessi dati con cui i pesi sono stati stimati, ma la
  scelta interna (costruito sul 2024, provato sul primo semestre 2025) era già negativa per tutti i λ (−0,13/−0,16%); **su
  V2 −0,09% al giorno** (intervallo −0,24; +0,06): **bruciata**. Cosa abbiamo capito: anche messi insieme, i segnali di
  2024-2025 non dicono quali monete faranno meglio delle altre il giorno dopo.

## A che punto siamo (18 ottobre 2026, 23:00 UTC)

* **Strategie valide: 0.** Dopo circa 60 idee e procedure in 4 fasi, sul passato non regge niente all'esame scritto prima;
  le più vicine (il rimbalzo dopo i crolli su R, il volume enorme in salita su V2, la scelta mensile M-001c su W) non
  passano per poco, e tutti i periodi passati sono ormai usati.
* **L'unica prova pulita rimasta è il futuro.** In corso: prima tornata (M-001c, M-003; M-002 già bocciata) sui dati dal
  2026-10-01, seconda tornata (N-001, N-002, N-003) sui dati dal 2026-10-19. Aggiornamento automatico ogni mattina alle
  06:13 UTC (`avanti/aggiorna.sh`); verdetto a 400 trade chiusi o al 2027-03-31.
* Al proprietario si scrive quando una procedura passa (delega del 18 ottobre).

## Coda delle idee della fase 1 (in ordine)

| N. | Idea | Perché dovrebbe funzionare | Stato |
|---|---|---|---|
| I-001 | Rimbalzo dopo i crolli fatti di liquidazioni: crollo estremo a 5 minuti con l'interesse aperto che cala | le vendite forzate spingono il prezzo sotto il valore che i compratori pagano; la prima analisi ha visto il rimbalzo (`research/scalping/risultati.md`) | bruciata in C |
| I-002 | Il contrario dopo le salite estreme fatte di short liquidati (interesse aperto che cala) | come I-001, dalla parte opposta | bruciata in C |
| I-003 | Continuazione quando l'esplosione arriva con interesse aperto che cresce (posizioni nuove, non chiusure) | denaro nuovo che entra con una direzione | bruciata in C |
| I-004 | Rapporto long/short dei conti grandi agli estremi, orizzonte 1 giorno | la folla in un verso estremo paga chi sta dall'altra parte | bruciata in C |
| I-005 | Squilibrio degli acquisti aggressivi a 5 minuti durante un'esplosione | chi aggredisce ha informazione o fretta | bruciata in C |
| I-006 | Il prezzo intorno al regolamento del funding quando il funding è estremo | chi chiude prima di pagare il funding sposta il prezzo | bruciata in C |
| I-007 | Le monete dopo BTC al minuto: BTC esplode, le altre seguono in 1-5 minuti | il prezzo di BTC arriva prima nelle altre | bruciata in C |
| I-008 | Premio del perpetuo sullo spot estremo, ritorno nelle ore dopo | l'arbitraggio riporta il perpetuo verso lo spot | da fare |
| I-009 | Rottura dopo la calma con interesse aperto che cresce | la pressione accumulata si sfoga nella direzione delle posizioni nuove | da fare |

## Registro delle idee concluse

Numeri da `idee/I-NNN/C.md` e `V.md`: netto medio a trade dopo i costi (trade, p a una coda).

| N. | Esito | C | V | Motivo e lezione |
|---|---|---|---|---|
| I-001 | bruciata in C | a +0,11% (567, p 0,30); b −0,10% (2.887); c −0,02% (1.123) | — | il rimbalzo al minuto dopo i crolli con l'interesse aperto che cala non c'è nel periodo con il dato (quasi solo 2022) |
| I-002 | bruciata in C | a −0,29%; b −0,18%; c −0,25% | — | dopo le salite estreme al minuto il prezzo non torna indietro |
| I-003 | bruciata in C | a −0,18%; b −0,27%; c −0,64% | — | l'esplosione con interesse aperto che cresce non continua |
| I-004 | bruciata in C | a +0,35% (1.385, p 0,05); b −0,44%; c −0,10% | — | i rapporti long/short agli estremi a un giorno: intervallo che passa lo zero |
| I-005 | bruciata in C | a −0,16%; b −0,24%; c −0,16% | — | lo squilibrio degli acquisti aggressivi nell'esplosione non dice la direzione |
| I-006 | bruciata in C | a −0,18%; b −0,17%; c −0,17% | — | il regolamento del funding estremo non muove il prezzo più del caso |
| I-007 | bruciata in C | a −0,17%; b −0,16%; c −0,16% | — | le altre monete non restano indietro a BTC al minuto |
| I-010 | **bruciata in V di poco** | a +2,51% (283); b +1,56% (522); c +2,32% (327) | a +0,70% (97, p 0,12); b +0,53% (188, p 0,14); c +0,82% (74, p **0,0018**, soglia 0,0017) | il rimbalzo dopo i crolli di qualche ora c'è anche nel 2023, a costi doppi e su 9-11 monete su 12, ma con pochi eventi |
| I-011 | bruciata in V | +5,56% (327) | +1,47% (145, p 0,04), caso +2,55% | la rottura del massimo di 60 giorni fa meno del caso nel 2023: era il rialzo |
| I-012 | bruciata in V | a +0,31%; b +0,98% | a +0,04% (p 0,34); b +0,18% (p 0,19) | il volume enorme in discesa non basta a dire quali crolli rimbalzano |
| I-013 | bruciata in V | a +0,34%; b +0,80%; c +1,58% | a +0,00%; b −0,08%; c −0,00% | la scossa propria senza copertura nel 2023 non dà niente |
| I-014 | bruciata in V | +3,28% (658) | +1,32% (231, p 0,09), caso +1,36% | le altre monete dopo lo strappo di BTC fanno quanto il caso |
| I-015 | bruciata in V | a +0,31%; b +0,65%; c +0,62% | a −0,31%; b −0,58%; c −0,38% | la discesa propria coperta con BTC nel 2023 continua invece di tornare |
| I-017 | **bruciata in R di poco** | 7 candidate tutte positive (`C.md`) | costruzione: 7 su 7 positive (`V.md`) | R: c4 +2,20% (211, p **0,0037**, soglia 0,0017), positivo nei 3 anni, a costi doppi, senza il giorno migliore e su 12 monete su 12; c1 +0,44% (778, intervallo −0,12; +1,02); c2 +0,06% |
| I-020 | bruciata in R | a +0,19% (6.821); b +0,21% (6.649); c +0,32% (6.121), t fino a 7 | costruzione: +0,02% / +0,06% / +0,15% | R: −0,01% / +0,01% / +0,05% (intervalli intorno allo zero): lo scalping a limite nelle code non rende più dal 2024 |
| I-019 | bruciata in V | a +2,48%; b +0,84%; c +1,53% | a +0,12% (p 0,43); b −0,27%; c +0,16% | la salita propria coperta con BTC nel 2023 non continua |
| I-016 | **bruciata in V** | a +1,69% (916); b +0,81% (2.509); c +0,17% (6.713) | a +0,60% (435, p 0,047); b +0,28% (1.086, p 0,044); c +0,10% (2.619, p 0,040) | le reti d'acquisto sotto il prezzo guadagnano anche nel 2023 su 11 monete su 12, ma senza la forza richiesta |
