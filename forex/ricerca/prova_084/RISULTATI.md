# Prova 84, ricerca nei dati: le offerte con le quantità. Che cosa ho trovato

2 gennaio 2027, 15:45-17:20 ora di Greenwich. Anni letti: 2016-2020. Il 2021-2024 non è stato letto, nemmeno per contare. Nessuna ricetta è stata giudicata.

## Riepilogo
**C'è una cosa sola, ed è grande.** Dopo le 15:00 e fino alle 20:00 di New York, quando le offerte sono poche, sottili e distanti, i prezzi si spostano e poi tornano indietro nei due giorni dopo. Andare contro quei movimenti, ogni giorno alle 19:00 di New York, guadagna in tutti e cinque gli anni, su tutte e sette le valute, a qualunque ora si entri, anche con la differenza fra i prezzi tripla.

| Ricetta (dopo tutte le spese) | Punti l'anno | 2016 | 2017 | 2018 | 2019 | 2020 | Discesa | t robusto | Sharpe | Mesi in guadagno su 100 | Ordini | Prima e dopo le spese, punti base per giro | Differenza doppia: punti l'anno, t | Tripla |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **1. Offerte e orologio**, 7 valute | **50,5** | 87,0 | 24,9 | 34,4 | 79,7 | 36,1 | −9,7% | **5,29** | 2,37 | 77 | 11.054 | 16,8 → 13,8 | 42,0, 4,55 | 34,6, 3,88 |
| **2. Solo offerte**, 5 valute | 47,2 | 86,6 | 23,4 | 24,7 | 73,0 | 38,5 | −10,5% | 4,67 | 2,09 | 67 | 7.739 | 16,2 → 13,3 | 40,1, 4,11 | 33,2, 3,53 |
| **3. Solo orologio**, 7 valute | 48,3 | 75,8 | 23,5 | 29,9 | 78,7 | 41,7 | −12,6% | 4,68 | 2,10 | 75 | 11.420 | 14,3 → 11,3 | 38,7, 3,93 | 29,1, 3,13 |

Con la differenza doppia o tripla ogni anno resta in guadagno in tutte e tre (il peggiore: 8,9 punti, ricetta 3, 2017, tripla). Questi sono gli anni in cui ho cercato: il numero vero, se c'è, è più basso e lo dice solo il giudizio.

**Quanto dicono le offerte in più del prezzo.** Dicono **quando** un movimento è senza padrone. Da sole non dicono dove va il prezzo: squilibrio, flusso, quantità e numero di cambi, su cinque mercati e a ogni ora, danno tanti casi fortunati quanti ne danno gli stessi segnali spostati di giorni a caso. Ma i movimenti fatti con poche offerte, quantità piccole e prezzi distanti tornano indietro (t −4,2) e gli altri no. Buona parte di questa notizia sta già nell'orologio: con il voto di liquidità del giorno il t è 4,9, con il solo orologio (17-20, stesse cinque valute) 4,0. Il prezzo da solo non basta a riconoscere quei minuti: un voto fatto con l'ampiezza dei movimenti non guadagna niente (t −0,4).

## La prova come è scritta
Terreno in `REGOLE.md` (impronta del salvataggio letta all'inizio: `095447e5`): libertà di forma, anni 2016-2020, conto da 10.000 $, leva al massimo 5, spese di `forex/README.md` sempre accese, discesa fino al 30%.

## Le ricette in parole
Ogni giorno di scambio, con quello che si sa alle **19:00 di New York**:
1. per ogni valuta (euro, sterlina, dollaro australiano, neozelandese, yen, franco, dollaro canadese) si somma quanto si è mossa, contro la media delle otto principali, **nei soli minuti senza padrone** delle ultime 48 ore di mercato e delle ultime 72; il salto del fine settimana non conta;
2. ogni somma si divide per la sua grandezza tipica degli ultimi 60 giorni (al massimo 3), si fa la media delle due e si prende il **verso opposto**;
3. quota = punti × 1,25% del conto ÷ (movimento tipico di un giorno della valuta × radice del numero di valute), mai più di 1,5 volte il conto in una valuta sola, leva al massimo 5;
4. si eseguono alle **19:01** solo le differenze rispetto a ciò che si ha già, passando per le coppie che costano meno (28 coppie per le ricette 1 e 3, 15 per la 2), a lotti di 1.000 unità.

Cambia solo come si riconoscono i minuti senza padrone:
* **Ricetta 2, offerte**: cinque valute, senza i due dollari oceanici, che alle 17-19 di New York sono già nella loro mattina. Peso del minuto = media di tre: voto di liquidità dell'euro-dollaro oggi (numero di cambi, quantità offerta, differenza, confrontati con gli ultimi 20 giorni), lo stesso della sterlina-dollaro, voto medio dell'euro-dollaro a quell'ora negli ultimi 20 giorni.
* **Ricetta 3, orologio**: sette valute, nessuna offerta. Contano i minuti fra le 15 e le 20 di New York in cui il mercato di casa della valuta è chiuso (ore di casa scritte in `segnale84.py`).
* **Ricetta 1**: media dei punti delle altre due.

Se mancano le offerte (dopo il 13 dicembre 2024) le ricette 1 e 2 chiudono tutto e aspettano; la 3 continua. Niente si riallena.

## Chi paga
Chi deve comprare o vendere fra la chiusura di New York e l'apertura di Tokyo: aziende, fondi e clienti piccoli che chiudono la giornata, ordini di protezione che scattano. In quelle ore, sull'euro-dollaro, le offerte cambiano cinque volte meno che fra le 8 e le 12, la quantità al prezzo migliore è il 65% e la differenza due volte e mezzo. Chi ha fretta sposta il prezzo e chi gli presta il mercato viene pagato quando gli altri tornano. Si vede da quando arriva il guadagno: fra le 19 e le 21 di New York (apre Tokyo), fra le 3 e le 5 (apre Londra), fra le 9 e le 11 (New York piena); quasi niente fra le 15 e le 19. Quasi tutto arriva nel primo e nel secondo giorno, dal terzo quasi niente. È una spiegazione che torna con i dati, non una prova: chi siano davvero quei venditori qui non si vede.

## Risultati per pezzi
| | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| Sei mesi per sei mesi, dal 2016 | 33,5 40,2 5,3 18,6 16,6 15,3 34,9 33,2 26,7 7,4 | 39,5 33,7 10,0 12,3 13,4 10,0 29,2 33,9 36,9 1,2 | 28,7 36,6 −0,5 24,0 15,1 12,9 37,1 30,4 27,1 11,5 |
| Prima delle spese, anno per anno (somma dei giorni) | 72,8 32,5 40,2 69,5 42,0 | 73,6 31,6 32,4 64,7 43,8 | 67,8 33,5 39,1 71,7 48,5 |
| Spese l'anno: differenza, scarto, interessi pagati, incassati | 5,8 1,2 2,9 0,8 | 5,3 1,2 3,1 0,8 | 7,2 1,5 3,2 1,0 |
| Guadagno lordo l'anno per valuta | yen 11,5 sterlina 10,9 franco 9,0 canadese 9,0 euro 4,5 australiano 3,8 neozelandese 2,8 | sterlina 12,8 yen 11,2 canadese 10,7 franco 9,7 euro 4,8 | yen 11,2 sterlina 10,0 franco 7,8 canadese 7,8 australiano 6,6 neozelandese 5,2 euro 3,6 |
| Quota di guadagno della valuta più forte | 22% (yen) | 26% (sterlina) | 21% (yen) |
| Leva media e massima | 2,9 e 5,2 (un giorno senza ordini) | 3,0 e 5,0 | 3,4 e 5,2 (lo stesso giorno) |
| Giorni in guadagno su 100; mese peggiore | 55; −7,8% | 54; −5,2% | 53; −8,1% |
| Anno di 260 giorni peggiore, cominciando da un giorno qualunque | +21,1% | +17,2% | +18,0% |
| Perdita peggiore dentro il giorno | −6,4% (28 febbraio 2020) | −13,8% (9 novembre 2016, recuperata in giornata) | −8,0% (19 marzo 2020) |
| Giorno peggiore a fine giornata | −5,3% (28 febbraio 2020) | −4,4% (23 giugno 2016) | −6,0% (28 febbraio 2020) |
| t senza i cinque giorni migliori | 5,13 | 4,42 | 4,29 |
| 24 giugno 2016; 7 ottobre 2016; 3 gennaio 2019 | +20,0%; −0,9%; +4,2% | +22,2%; −0,5%; +3,8% | +18,7%; −1,3%; +5,0% |
| Chiusure in guadagno prima delle spese | 56 su 100 | 55 su 100 | 55 su 100 |

Le ricette si somigliano: legame fra i guadagni del giorno 0,85 (1 e 2), 0,91 (1 e 3), 0,60 (2 e 3). Non sono tre idee, è un'idea vista in tre modi.

Il **24 giugno 2016** (voto britannico) fa da solo 19-22 punti del 2016: la sera prima la sterlina era salita a mercato vuoto e la ricetta era venduta. Senza quel giorno il 2016 della ricetta 1 fa 56 invece di 87. È andata bene per quel motivo ma poteva andare male; il tetto di 1,5 volte per valuta serve a questo. Il 15 gennaio 2015 non è calcolabile (niente spese né offerte): con il tetto, essere venduti di franchi al massimo quel giorno sarebbe costato circa il 30% del conto.

## La stessa ricerca su segnali mescolati
* La ricerca della forma (350 forme: misure, soglie, memorie, valute) rifatta uguale venti volte sul segnale spostato di giorni a caso: la **migliore** di ogni ricerca ha t in media **0,4** e al massimo 2,1, e rende in media 2,6 punti l'anno. Quella vera: 4,7; 209 forme vere su 350 chiudono in guadagno ogni anno.
* Le tre ricette con i punti spostati di giorni, 200 volte ciascuna: −8,2, −7,7 e −9,3 punti l'anno in media (le spese), t massimo 0,7, 1,3 e 0,3; prima delle spese zero (t medio 0,1).
* Forma scelta su quattro anni e guardata sul quinto: +46,6, +19,2, +17,7, +23,6, +30,9.
* Una retta che impara da sola su tutte le ore del giorno, senza sapere niente, trova da sé le ore 15-19 di New York; quella che impara camminando solo sul passato (cinque valute, pesi del voto) guadagna in tutti e cinque gli anni con t 3,7. Alberi che imparano su quattro anni e si guardano sul quinto fanno t 3,8-4,8 da soli: meno della somma semplice (5,2), che resta la forma scelta.
* Contando come versioni indipendenti tutti gli 81.826 tentativi (troppo severo: si somigliano quasi tutti) la probabilità che non sia fortuna è 0,87, 0,65 e 0,65; contando le 350 forme vicine 1,00, 0,98 e 0,98; contando le tre ricette 1,00.

## Sensibilità alle scelte vicine
Banco veloce (t dopo le spese, cinque valute, voto dell'euro):
* soglia di liquidità da 0,10 a 0,35: da 3,4 a 4,7 col bordo morbido, da 1,7 a 4,3 col bordo netto; memoria 48, 72, 96, 120 ore: 4,5, 4,6, 3,8, 4,1; **24 e 168 ore sono peggio (1,5 e 2,2)**;
* **ora del ribilanciamento**: a tutte le 18 ore provate ogni anno è in guadagno, t da 3,6 a 4,9; il migliore è alle 19, cioè quella scelta;
* valute: togliendone una qualunque t da 2,6 a 3,4 (forma più vecchia);
* fascia dell'orologio a casa chiusa: 15-20 t 4,3, 15-19 3,5, 16-20 3,6, 17-20 3,9, 12-20 2,3; senza distinguere la casa 3,3;
* ore di casa spostate di un'ora: t da 3,8 a 4,7;
* tetto per valuta: senza 58,1 punti l'anno, 2 volte 55,5, **1,5 volte 50,5**, 1 volta 39,0 (ricetta 1);
* rischio più alto con lo stesso tetto: × 1,25 dà 55,4 punti e −10,5%; × 1,5 dà 58,3 e −11,1%; × 2 dà 59,8 e −12,8%. Ho tenuto quello con il t più alto.

## Controlli fatti
* **Niente futuro**: dati tagliati al 29 giugno 2018 e al 20 marzo 2020, le tre serie fino a lì sono identiche; lo stesso al 31 dicembre 2018. Questo controllo ha trovato un mio errore (sotto).
* **Seconda fonte**: segnale e guadagno di euro, sterlina e yen rifatti con i prezzi di mezzo dell'intermediario svizzero: t 4,92 contro 4,90. Franco, canadese e oceanici non hanno una seconda fonte qui.
* **Non è la differenza che si allarga la sera**: con il segnale delle 19 e l'entrata alle 21, alle 4 o alle 8 tutte e sette le valute restano positive (t lordo 6,5, 5,9, 5,6 contro 6,6); con il segnale sul prezzo di mezzo uguale.
* **Esecuzione più difficile** (ricetta 1, conto intero, segnale delle 19): ordini alle 19:31, 20:01, 21:01 e 4:01 danno 50,1, 51,0, 47,8 e 38,7 punti l'anno; scarto cinque volte più grande 43,6; scarto cinque volte e differenza doppia insieme 35,8 (t 4,02, anno peggiore 13,2). Ricetta 3: 48,6, 50,5, 46,6, 35,5; 40,8; 30,9 (t 3,27, anno peggiore 9,8).
* **Gli incroci non creano guadagni finti**: a parità di quote e senza limite di leva, passare per gli incroci o solo per le coppie col dollaro dà lo stesso guadagno prima delle spese (52,6 e 52,8 l'anno, ricetta 1). Con la leva ferma a 5 gli incroci rendono di più (50,5 contro 38,5 punti) solo perché occupano meno leva nei giorni in cui il segnale è grande.
* **La spesa della sera è quella vera**: alle 19:01 la differenza misurata fra le offerte è 0,33-0,44 punti base sull'euro (tabella 0,37-0,50), 0,96-1,24 sulla sterlina (0,87-1,12: la tabella è un po' bassa), 0,32-0,58 sullo yen (0,54-0,62).
* **Il conto rifatto da zero** (`rifatto.py`): partendo solo dagli ordini salvati, con una cassa per ogni valuta e i prezzi letti minuto per minuto, senza niente del motore. Conto finale 7,67 contro 7,68 (ricetta 1), 6,89 e 6,89 (2), 7,13 contro 7,14 (3); anni uguali entro mezzo punto; distanza massima del conto in cinque anni 0,8%.
* **A mano**: quattro ordini scelti a caso, spese rifatte uguali; una notte tripla comprata e una venduta rifatte uguali.
* **Tenuta**: con metà delle ore del giorno bucate per cinque mesi del 2019 il programma gira e resta in guadagno (6,3 punti invece di 22,7 in quei mesi, ricetta 1); con le offerte tagliate al 13 dicembre 2020 chiude e si ferma.

## Versioni provate
`varianti.csv`: 30 famiglie, circa 818.000 caselle guardate, quasi tutte in due mappe (segnali delle offerte per ora, e ore fisse per coppia); 81.826 le altre; tre ricette. Non hanno dato niente: segnali delle offerte nelle ore piene, scosse di prezzo, ore fisse, alberi, borsa americana, oro e argento come voto o come guida, flussi di più giorni, valute fuori dalle sette (il ritorno c'è in 14 valute su 15 prima delle spese, ma le altre costano di più), zloty-fiorino-corona ceca accanto alla ricetta 1. Troppo piccolo: andare contro la mezz'ora prima del cambio di Londra delle 16 (al più 4 punti l'anno, anche scegliendo i giorni con le offerte).

## Implementazione
`ricette.py` (le tre ricette), `motore84.py` (conto e ordini), `segnale84.py` (voto e punti), `base.py` (griglia di 5 minuti, prezzi, spese). Gli altri `.py` sono i programmi della ricerca e dei controlli (`verifica1.py`-`verifica7.py`). `rifatto.py` è il conto indipendente. `serie_ricetta_N.csv`, `operazioni_ricetta_N.csv.gz` (senza prezzi), `voci_ricetta_N.csv`, `numeri.json`. Un giro dura meno di un minuto su cinque anni. Rifatte due volte: uguali. Niente è salvato in git da me.

## Anomalie e errori trovati
* **Mio errore, corretto alle 16:28**: nei primi giorni del 2016, quando il voto medio non c'era ancora, il programma prendeva l'ultima riga della tabella, cioè il futuro. Toccava le ricette 1 e 2; rifatte, il t è cambiato di un centesimo. Le tabelle della ricerca fatte prima con il «voto medio» hanno ancora quell'errore, che pesa pochi giorni.
* Mio errore: il primo giro di `candidate4.py` eseguiva alle 12 invece che alle 19 (un nome doppio); rifatto. Rendeva comunque 35-39 punti l'anno.
* Argento: le salite e le discese contate nelle offerte non si bilanciano, i segnali fatti con quei conti imbrogliano (t 14 finti alle 17:00). Non usati.
* L'ultima domenica di marzo 2019 e 2020 manca il prezzo delle 19:01 di New York: quel giorno non si tocca niente. Il 30 marzo 2020 la leva è salita a 5,2 senza ordini.

## Che cosa non è verificato
* Il 2021-2024, per costruzione. Nel 2023 mancavano molte ore, riempite con una seconda fonte proprio sulle 28 coppie usate qui; se ne resta qualcuna in quella fascia, la prova di tenuta dice che il guadagno scende, non che si inverte.
* Il lotto più piccolo di 1.000 unità sul listino vero; l'esecuzione vera alle 19:01, con 9 ordini al giorno in un'ora sottile; la spesa al minuto 19:01 sugli incroci (la tabella è una media dell'ora).
* Le offerte sono di un intermediario solo, da una copia pubblica. Per il paper delle ricette 1 e 2 serve sapere da dove prenderle ogni giorno; la 3 non ne ha bisogno.
* Quanto pesano interessi e margine con i tassi alti del 2022-2024.

## Versioni che proporrei (non congelate)
* Ricetta 1 con rischio × 1,5: più crescita, stessa idea. È una scelta di leva, non di ricerca.
* Seguire i movimenti fatti nelle ore di casa: stesso verso in tutti e cinque gli anni (t lordo 2,5), ma da soli non pagano le spese.

## Domande aperte
1. Da dove si prendono ogni sera, dal vivo, le offerte di euro-dollaro e sterlina-dollaro?
2. Le ricette sono la stessa idea tre volte: contarle come tre versioni nell'esame è quello che chiede il terreno; il revisore dica se basta.

## Fatti per la scheda
* Fra le 17 e le 19 di New York (2016-2020, Dukascopy, mediane al minuto contro le 8-12) le offerte di euro-dollaro cambiano 0,22 volte tanto, la quantità al prezzo migliore è il 65% e la differenza 2,5 volte; sterlina-dollaro 0,21, 83% e 2,5; dollaro-yen 0,32, 72% e 2,9.
* Nelle offerte dell'argento il numero di salite e quello di discese del prezzo di mezzo non si bilanciano: non usarli come segnale.
* L'ultima domenica di marzo (2019 e 2020) alle 19:01 di New York mancano i prezzi: chi ribilancia a quell'ora salta il giorno.

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md` con l'ora: un minuto intero di attesa fra segnale e ordine, lotti di 1.000 unità, spesa per 3 cinque minuti prima e dopo le ore fisse, leva guardata quando si apre, tetto per valuta, chiusura quando mancano le offerte.
