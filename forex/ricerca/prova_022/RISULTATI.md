# Prova 022: risultati (2016-2024), 1° gennaio 2027

## Riepilogo
**Esame intero: no**, in tutte le letture: le tre versioni sulle 28 coppie, le altre 20 (versione A) e le 48 coppie da sole. Tutti i nove anni
sono in perdita. Il guadagno prima delle spese è circa zero (28 coppie) o piccolo (altre 20, e candele da 1 ora), molto sotto la spesa.

## La prova come è scritta
`REGOLE.md` (salvata prima del calcolo, commit 679462bf al momento del calcolo). Una regressione con freno per tutte le 48 coppie, rifatta ogni
1° gennaio; si scambiano le 28 coppie principali e incroci quando la previsione supera la soglia del 3%; al massimo 4 posizioni da 1 volta il
conto. A (fissata): 4 ore; B: 1 ora; C: 4 ore con sola forma delle candele e ora. Letture in `AMBIGUITA.md`.

## Implementazione
`prepara.py` (candele), `modello.py` (dati, specchio, regressione), `sim.py` (operazioni e spese), `corri.py` (`mescolato`, `tutto`),
`controlli.py` (niente futuro), `mano.py` (controllo a mano), `comune.py`, `carica.py`. Niente è salvato in git. Dati di passaggio in
`forex/ricerca/dati/p022/` (370 MB). Seme 22.

## Controlli prima del calcolo intero
1. **Niente futuro: passa** (`controlli.log`).
   - Modello di ogni anno 2016-2024 con tutti i dati da quell'anno cancellati o rovinati apposta: 54 confronti (36 a 4 ore, 18 a 1 ora), 0 diversi.
   - Candele rifatte dai minuti cancellati o rovinati: identiche prima del taglio, su tutte le coppie e gli anni.
   - Righe rifatte con i soli prezzi prima del taglio (40 tagli per durata, a caso): 1.895 a 4 ore e 1.880 a 1 ora, 0 diverse.
   - La prima volta a 1 ora c'erano 56 righe diverse e 4 mancanti: la tabella tagliata del controllo era troppo corta (1.000 candele, e alcune
     coppie ne avevano meno di 720 valide). Allungata a 3.500 e rifatto tutto.
   - La pulizia comune dei prezzi (`dati.pulisci`) guarda i 5 minuti dopo per togliere i prezzi isolati sbagliati: il controllo parte dai
     prezzi già puliti.
2. **Bersaglio rimescolato: non guadagna prima delle spese** (`mescolato.csv`). Guadagno medio lordo per operazione, e t sui giorni: A 28
   coppie -0,0009% (t -0,21); C 28 -0,0062% (t -1,37); B 28 +0,0010% (t +0,52); altre 20 fra -0,0001% e +0,0044% (t fra -0,04 e +0,97).
3. **A mano** (`controllo_mano.csv`): un acquisto (USDCHF), una vendita (GBPJPY), una protezione (EURNZD) rifatti senza il simulatore: netto
   identico. Una notte di interessi (EURTRY) rifatta dai tassi: identica.

## Versioni provate
Tre (A, B, C). Registro `varianti.csv`: il calcolo intero è stato fatto quattro volte (due correzioni del limite di 4 posizioni e una del
raggruppamento per anno nei conteggi per operazione); le righe vecchie restano. Valgono i file dell'ultimo calcolo.

## Risultati per versione
| | A, 28 coppie | B, 28 coppie | C, 28 coppie | A, altre 20 |
|---|---|---|---|---|
| Operazioni (l'anno) | 8.304 (923) | 26.726 (2.970) | 8.083 (898) | 9.840 (1.093) |
| Rendimento l'anno | -27,5% | -63,1% | -26,2% | -52,5% |
| Discesa più grande | -94,6% | -99,99% | -93,8% | -99,9% |
| Sharpe | -2,69 | -4,68 | -2,49 | -4,94 |
| t robusto (serve 3) | -8,06 | -10,67 | -7,46 | -12,25 |
| Probabilità (serve 0,80) | 0,00 | 0,00 | 0,00 | 0,00 |
| Anni in perdita (serve 0) | 9 | 9 | 9 | 9 |
| Guadagno netto (serve positivo) | no | no | no | no |
| Mesi in guadagno su 100 | 15,7 | 3,7 | 22,2 | 7,4 |
| Lordo medio a operazione | -0,0038% | +0,0058% | -0,0032% | +0,0145% |
| Netto medio a operazione | -0,0339% | -0,0327% | -0,0329% | -0,0668% |
| t del lordo sui giorni | -0,92 | 2,33 | -0,72 | 3,15 |
| Differenza fra i prezzi pagata (somma) | 216% | 882% | 208% | 615% |
| Scarto (somma) | 34% | 148% | 33% | 185% |
| Interessi pagati / incassati | -0,54% / +0,19% | -0,08% / +0,18% | -0,23% / +0,07% | -3,76% / +2,89% |
| Rendimento l'anno con differenza doppia | -43,0% | -86,4% | -41,4% | -79,1% |
| Peggiore perdita dentro il giorno | -10,4% (9 nov 2016) | -11,2% (19 mar 2020) | -8,1% (13 mar 2020) | -11,8% (24 giu 2016) |
| 7 ott 2016 / 3 gen 2019 / 5 ago 2024 | -5,0 / -1,0 / -0,3% | -2,7 / -2,3 / +0,8% | -4,5 / +0,7 / -0,3% | 0,0 / -2,8 / +1,4% |
| Posizioni insieme / massimo su una valuta | 4 / 4 (yen) | 4 / 4 (sterlina) | 4 / 4 (dollaro australiano) | 4 / 4 (dollaro) |
| Protezioni toccate | 63 | 921 | 58 | 809 |

Il 15 gennaio 2015 è fuori dal periodo. Altre 20: l'esame non passa né contando solo la loro versione né contando anche le tre del gruppo.

## Per anno (rendimento del conto)
| Anno | A | B | C | altre 20 |
|---|---|---|---|---|
| 2016 | -31,4% | -29,0% | -16,8% | -59,5% |
| 2017 | -33,6% | -64,5% | -32,6% | -49,5% |
| 2018 | -14,4% | -56,4% | -22,4% | -55,4% |
| 2019 | -20,4% | -60,6% | -17,1% | -33,2% |
| 2020 | -37,1% | -76,6% | -34,1% | -33,8% |
| 2021 | -19,0% | -63,0% | -15,6% | -52,2% |
| 2022 | -37,5% | -72,4% | -32,4% | -53,9% |
| 2023 | -22,0% | -59,7% | -28,8% | -68,2% |
| 2024 | -27,3% | -68,7% | -32,3% | -55,7% |

Guadagno lordo medio a operazione per anno, A: -0,011, -0,015, +0,012, +0,005, -0,025, +0,004, -0,014, +0,011, -0,005% (netto sempre fra
-0,018 e -0,054%). B: +0,027, -0,001, +0,011, +0,006, -0,002, +0,001, +0,007, +0,001, -0,001%.

## Quanto la previsione somiglia al movimento vero (correlazione, tutti gli esempi)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A, 28 | 0,003 | 0,011 | 0,014 | 0,026 | -0,012 | 0,025 | -0,010 | 0,014 | 0,017 |
| B, 28 | 0,062 | 0,020 | 0,039 | 0,033 | 0,003 | 0,011 | 0,028 | 0,017 | 0,013 |
| C, 28 | 0,016 | 0,012 | 0,025 | 0,023 | -0,009 | 0,025 | -0,009 | 0,013 | 0,015 |
| A, altre 20 | 0,027 | 0,048 | 0,046 | 0,063 | 0,050 | 0,043 | 0,048 | 0,032 | 0,023 |

## Per coppia e per valuta
- Coppie da sole (`per_coppia.csv`): **0 su 48 in guadagno** in ciascuna delle tre versioni; 0 passano.
- Prime cinque (A, all'anno): USDNOK -0,06%, NZDUSD -0,81%, EURUSD -0,96%, AUDUSD -0,98%, AUDCAD -1,03%.
- Ultime cinque: EURDKK -4,88%, ZARJPY -5,41%, USDTRY -9,03%, EURCZK -9,41%, EURTRY -9,96%.
- Dentro il gruppo delle 28 (A) nessuna coppia ha netto positivo; somma del netto per valuta fra -60% (sterlina) e -87% (dollaro canadese).
  Non c'è guadagno da attribuire a una valuta.

## Sensibilità alle versioni vicine
Candele da 1 ora invece di 4: lordo un poco positivo ma tre volte le operazioni, quindi peggio. Senza i movimenti, le distanze e la forza delle
valute (C): quasi uguale ad A.

## Giorni e prezzi mancanti
- Caselle scambiabili senza riga (manca la candela prima), 48 coppie, sul calendario feste comprese: 2,0% a 4 ore, 4,2% a 1 ora.
- Segnali sopra la soglia senza prezzo entro 5 minuti (48 coppie): A 622 su 21.495; B 362 su 80.452; C 367 su 18.809.
- Uscite oltre 5 minuti dopo la fine: A 163, B 345, C 120, altre 20: 366. Posizioni che passano le 17:00: 72, 34, 30, 197.
- Lira turca (altre 20): 29 acquisti di coppie in lire con 35 notti; l'interesse più alto di 20 punti costerebbe 1,9% del conto in nove anni,
  non cambia niente.

## Anomalie e possibili errori
1. **Il modello scritto non può usare ora, giorno e ampiezza**: con gli esempi rovesciati il loro peso è zero per forza (controllato: 1e-17).
   La domanda «conta l'ora?» non è stata provata.
2. Difetto mio, corretto: la scelta delle posizioni lasciava arrivare a 5 insieme (uscite in ritardo e protezioni nel primo minuto).
3. Il blocco delle prove indipendenti ha fermato un mio comando (aveva un percorso con `../..` verso il mio registro): non ha eseguito niente;
   ho rifatto solo il mio calcolo, senza quella riga.
4. Il conto a mente delle regole (circa 1.100 operazioni l'anno) in A è 923.

## Versioni non previste che proporrei (non eseguite)
Lo stesso modello con l'ora e il giorno moltiplicati per i movimenti (così possono contare anche con gli esempi rovesciati). Nessuna stima.

## Domande aperte
- Le regole volevano che il programma usasse ora e giorno: come sono scritte non può. Vale la pena una prova nuova, scritta prima, con le
  moltiplicazioni? Decide la sessione principale.

## Non verificato
Nessun revisore. Il lordo positivo di B e delle altre 20 viene da prezzi di sola vendita: non ho controllato con i prezzi d'acquisto veri se
in parte è un effetto della differenza che si allarga e si stringe. Lo scarto e la spesa delle notizie sono stime. Orologio 2013-2015: preso il
controllo della sessione principale, non rifatto.

## Fatti per la scheda
1. Sui giorni di scambio 2016-2024, su 48 coppie, manca la candela precedente valida (almeno 15 minuti per ora) nel 2,0% delle candele da 4 ore
   che cominciano fra le 21 e le 13 di New York e nel 4,2% di quelle da 1 ora fra le 21 e le 15.
2. EURDKK ha tante ore con meno di 15 minuti di prezzi che 1.000 candele da un'ora consecutive ne contengono spesso meno di 720 valide.

## Letture delle regole che ho dovuto scegliere
Sono in `AMBIGUITA.md`, punti 1-16, scritti prima di ogni rendimento.
