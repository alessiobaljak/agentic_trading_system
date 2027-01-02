# Le leve di profitto delle azioni, in ordine di guadagno atteso

Scritto l'11 dicembre 2026. Guadagno atteso = guadagno se riesce × probabilità che regga dopo i costi. **Tutti i numeri qui sotto vengono
dagli studi citati, su anni passati: sono stime, non nostre misure.** La nostra misura arriva solo dalla prova, con il periodo chiuso
(`VAULT.md`). Si provano **insieme**, non in fila (regole comuni, punto 0): l'ordine dice solo chi parte per primo quando le mani sono
poche.

| # | Leva | Tipo | Cosa dicono gli studi (fonte) | Perché questo posto | Stato |
|---|---|---|---|---|---|
| 1 | **La notte**: comprati all'asta di chiusura, venduti all'asta d'apertura (SPY, QQQ) | ogni giorno | Dal 1993 il guadagno dell'indice americano è arrivato quasi tutto di notte, il giorno è vicino a zero (Cooper, Cliff e Gulen 2008, *Journal of Financial Research*; Lou, Polk e Skouras 2019, *Journal of Financial Economics*) | Ogni giorno, due ordini d'asta senza scarto, commissione zero: la più adatta allo scopo «un po' ogni giorno» | prova 1: **non passa** (12 dic): i costi d'ogni notte mangiano il guadagno; anni negativi |
| 2 | **Fine seduta che segue l'inizio**: la prima mezz'ora dello SPY dice la direzione dell'ultima mezz'ora | in giornata | Gao, Han, Li e Zhou 2018, *Journal of Financial Economics*, SPY 1993-2013 | Ogni giorno, un'ora sola di rischio; più forte nei giorni agitati | da scrivere |
| 3 | **Il giro del mese**: comprati dall'ultimo giorno del mese ai primi tre | a eventi (12 volte l'anno) | Dal 1926 al 2005 tutto il guadagno delle azioni americane è arrivato in quei 4 giorni (McConnell e Xu 2008, *Financial Analysts Journal*) | Pochi giorni a mercato, guadagno per giorno alto, solo 24 ordini l'anno | prova 2: **non passa** (12 dic): t 4,3 nella versione a 7 giorni, ma 5 anni negativi |
| 4 | **Prima della Fed**: comprati nelle 24 ore prima dell'annuncio dei tassi | a eventi (8 volte l'anno) | +0,49% in media sull'S&P 500 nelle 24 ore prima, 1994-2011 (Lucca e Moench 2015, *Journal of Finance*); studi successivi dicono che si è indebolito | Grande per giorno, ma forse sparito: la prova lo dice | da scrivere |
| 5 | **Il mese degli utili**: comprati le azioni nella settimana in cui annunciano gli utili | a eventi | Le azioni rendono di più nei mesi in cui annunciano (Frazzini e Lamont 2007, «earnings announcement premium») | Molte occasioni ogni giorno nella stagione degli utili | da scrivere |
| 6 | **Il rimbalzo della settimana**: comprati i perdenti della settimana fra le 100 più grandi, venduti i vincenti | a settimana | Rimbalzo a breve documentato (Lehmann 1990, Jegadeesh 1990, *Journal of Finance* / *QJE*); i costi ne mangiano una parte | Molti scambi: dipende tutto dai costi | da scrivere |
| 7 | **La deriva dopo gli utili**: dopo una sorpresa forte, il prezzo continua per giorni | a eventi | Bernard e Thomas 1989, *Journal of Accounting Research*; più debole negli anni recenti | Serve il dato delle sorprese: costa trovarlo | da scrivere, dato da cercare |
| 8 | **Le quotazioni nuove** (IPO): i primi giorni e i primi mesi | quotazioni nuove | Le nuove quotate rendono meno del mercato nei 3 anni dopo (Ritter 1991, *Journal of Finance*); vendere allo scoperto le nuove è spesso difficile | Serve sapere se si possono vendere allo scoperto su Alpaca | da scrivere |
| 9 | **L'entrata nell'indice S&P 500** | a eventi | L'effetto si è ridotto molto negli anni (Patel e Welch 2017) | Poche occasioni, effetto piccolo | da scrivere |
| 10 | **Il giorno del dividendo** | a eventi | Il prezzo scende meno del dividendo in alcuni anni (Elton e Gruber 1970) | Effetto piccolo, tasse sul dividendo | da scrivere |

## Idee nostre, fuori dagli schemi (da mettere in fila dopo i primi dati)
* **La nuova notte a 23 ore**: dal 6 dicembre 2026 le borse restano aperte di notte. Se il guadagno della notte nasceva dal mercato chiuso,
  potrebbe spostarsi o sparire: lo misuriamo in avanti, giorno per giorno, con il demo (non c'è passato da provare).
* **La notte solo nei giorni buoni**: la notte dopo una giornata in calo forte rende di più o di meno? (si prova come variante della 1,
  scritta prima).

## Cosa hanno insegnato le prime due prove (12 dicembre 2026)
* Stare solo comprati sull'indice, anche pochi giorni al mese, non supera la regola «ogni anno positivo»: gli anni brutti (2002, 2008,
  2022) bocciano tutto (prove 1 e 2). Le prossime idee devono guadagnare anche quando il mercato scende: comprate e vendute in pari,
  oppure su eventi che non dipendono dalla direzione dell'indice.
* Ogni scambio deve guadagnare molto più dello 0,02% di costo (prova 1).
* La notte fra azioni (prove 6 e 12): il segnale c'è solo se si sta comprati e venduti **di notte**, cioè con due ordini al giorno per
  azione; i costi lo mangiano, e tenendo le posizioni anche di giorno sparisce. Si riprende solo con costi d'asta misurati davvero sul
  demo (oggi sono un'ipotesi).
* Il rimbalzo della settimana fra azioni (prova 4) è il primo positivo dopo i costi (5-7% l'anno), ma debole (t 1,3-1,8) e con anni
  negativi.
* Prima della Fed (prova 17): la più vicina finora (t 2,84, +0,33% a riunione, 2 anni negativi su 9). Pochi eventi (8 l'anno): da seguire
  in avanti a tavolino, senza ritocchi.
* La notte fra azioni con il costo d'asta misurato (prova 13): la migliore finora (+8,1% l'anno, Sharpe 1,17, t 3,52) ma due anni
  negativi (2019, 2023) e il risultato dipende tutto dal costo vero all'asta, che i dati misurano solo in parte (niente impatto né ordini
  non eseguiti). Decisione sul passo dopo: al proprietario.
* La fabbrica 1 (prova 18, 111 strategie fra azioni con dati giornalieri, 2016-2024): nessuna regge; mediana dello Sharpe netto −0,29.
  I segnali classici fra le grandi azioni americane su dati giornalieri sono finiti negli ultimi anni. Le prossime griglie vanno dove il
  guadagno per scambio può essere più alto: in giornata con i minuti, eventi, e la qualità dei dati (241 salti sopra +100% in un giorno,
  probabilmente simboli riusati: da pulire nel caricatore).
* Fabbrica a eventi (prova 20, 556 strategie): nessuna regge lo sconto. La più forte, le vigilie di festa sugli indici (Sharpe 1,13 su
  73 eventi), è una scoperta della ricerca su 556 varianti: da seguire solo in avanti, a tavolino.
* Fabbrica in giornata (prova 19, 462 strategie sui minuti di SPY, QQQ, IWM e le 30 azioni più scambiate): nessuna regge; il guadagno
  lordo per operazione è vicino a zero e i costi (4 punti base a giro) lo rendono negativo. Le regole da trader in giornata dei libri e
  dei video non funzionano sui titoli più liquidi in questi anni.
* Bilancio del 12 dicembre: circa 1.150 strategie provate in 20 prove, nessuna passa. Le più vicine: la notte fra azioni (solo con costi
  d'asta quasi zero), la vigilia della Fed e le vigilie di festa (pochi eventi, da seguire in avanti).
* Azioni piccole (prova 21, 252 strategie): nessuna regge; i costi più alti e i salti dei titoli piccoli sul lato venduto distruggono
  il premio. Totale al 12 dicembre: circa 1.400 strategie, nessuna passa.
* **I riacquisti di azioni** (prova 22): il primo segnale pulito (nessun anno negativo, discesa −6%, beta 0) ma trovato fra 108 varianti e
  con dati imperfetti (solo società quotate oggi). Prossimo passo: una prova nuova con dati puliti (anche le società uscite dalla borsa,
  prezzi non aggiustati per la capitalizzazione), regole scritte prima, poi revisore e periodo chiuso.
* **Correzione (prova 23)**: i riacquisti della prova 22 erano un errore di dati (prezzi aggiustati con frazionamenti futuri nella
  capitalizzazione). Con i dati giusti Sharpe 0,39 e tre anni negativi. Lezione per tutte le prove: mai mescolare prezzi aggiustati con
  numeri di azioni non aggiustati.
* Fra paesi e classi (prova 28, 102 strategie, 28 anni): nessuna passa, ma le **miscele di SPY, obbligazioni e oro** sono tutte positive
  (Sharpe fino a 0,98 contro 0,58 dello SPY, discese più piccole). Non sono «punti al giorno»: sono un modo di tenere il capitale con meno
  rischio. Con la leva potrebbero rendere di più: da provare con regole scritte prima.
* **Universo per valore di borsa (prova 31)**: con le aziende giuste (come negli studi) i 37 segnali e la combinazione restano piatti o
  negativi (Sharpe massimo 0,23). Conclusione al 13 dicembre: i segnali fra azioni americane grandi, dai prezzi e dai bilanci pubblici,
  2016-2024, non danno un guadagno sfruttabile dopo i costi. Le strade rimaste: premi di rischio diversificati con leva (miscele,
  tendenza su più classi), il premio della volatilità con le opzioni (vendere protezione), mercati meno efficienti.
* **La skill da trader** (prova 37, 26.000 operazioni simulate 2016-2024): la sua strategia di serie perde il 4,8% l'anno; il «trader che
  decide» con la macchina del tempo perde di più (−17,9%): il verdetto su poche sedute è rumore.

* **13 dicembre 2026, prova 40 sul periodo chiuso**: la miglior strategia trovata sul passato (premio della varianza con TLT, Sharpe
  1,01 nel 2008-2024) nel 2025-2026 fa Sharpe 0,42 contro 0,69 dello SPY (+11,0% contro +22,7%). Lezione: il paracadute dei titoli di
  Stato lunghi veniva dagli anni dei tassi in discesa; nei crolli di aprile 2025 la regola era già tutta sullo SPY. Un Sharpe di 1 sul
  passato, con il vantaggio concentrato in tre crisi, non regge in avanti (`ricerca/prova_040/CHIUSO.md`).

* **13 dicembre 2026, giro della sera (prove 43-45, pochi scambi)**: anche con pochi scambi l'anno nessuna passa. Fondi con leva in
  coppia: il decadimento c'è ma il prestito lo mangia (Sharpe 0,46). Ribilancio dei fondi bilanciati: segno instabile fra varianti
  vicine (0,44). Scorpori: non misurabili con dati gratuiti (44 casi, servono 120). In tutto, oggi 13 dicembre: 10 prove, zero promosse.

* **14 dicembre 2026, prove 46-47 (212 segnali pubblicati)**: nel 2016-2024 nessuno dei 212 segnali degli studi regge da solo (603
  serie, la migliore Sharpe netto 0,81 contro 0,95 dello SPY), e nemmeno le miscele scelte sul 1995-2015 (la migliore 0,46). Lezione:
  le anomalie pubblicate fra le azioni americane, in avanti e dopo i costi, non battono lo SPY. Da non riprovare in altre forme senza
  un dato nuovo che gli studi non avevano. Da correggere nelle prove mensili future: allineare le date di fine mese con lo SPY
  (nelle 46-47 restavano 76 mesi su 108).

* **14 dicembre 2026, prova 53 (liquidità netta della Fed: bilancio meno conto del Tesoro meno fondi parcheggiati, FRED, 2016-2024)**: nessuna delle 8
  varianti batte lo SPY (migliore Sharpe 0,79 contro 0,84; t robusto 2,5; con il corto Sharpe 0,2-0,4 e tre anni negativi). Lezione: il segnale di liquidità
  settimanale della banca centrale, noto il giovedì e tradato il venerdì, non anticipa i cali dello SPY (2018 e 2020 non protetti): senza corto è solo un modo
  di tenere meno SPY (beta 0,5-0,8). Da non riprovare in altre forme senza un dato nuovo (`ricerca/prova_053/RISULTATI.md`).

* **14 dicembre 2026, prova 52 (visite di Wikipedia)**: non eseguita, dati non ottenuti: l'API di Wikimedia risponde 429 quasi sempre (3 anni su 100 in 50 minuti,
  una richiesta ogni 15 secondi). Lezione: per un dato con limite di richieste va provato lo scarico intero (una richiesta per intervallo lungo, o un altro ambiente)
  prima di scrivere le regole (`ricerca/prova_052/RISULTATI.md`).

* **14 dicembre 2026, prova 54 (Bitcoin del fine settimana contro il lunedì dello SPY, Yahoo BTC-USD, 2016-2024)**: nessuna delle 8 varianti batte lo SPY (migliore Sharpe 0,13 contro 0,84;
  t robusto 0,41; lordo massimo 0,24, e i costi di 2,2 punti base a ordine mangiano il resto). Il segno non è stabile (la variante e il suo contrario hanno lordo ±0,23). Lezione: il Bitcoin di sabato e domenica
  non anticipa il lunedì dello SPY in modo sfruttabile; solo le ultime 24 ore (variante 8) danno un t −3,06 con segno contrario alla tesi, ma scelto a posteriori: serve una prova nuova con regole scritte prima
  (`ricerca/prova_054/RISULTATI.md`).

* **14 dicembre 2026, prova 56 (incertezza dai giornali: indice giornaliero della politica economica, FRED, 2016-2024)**: nessuna delle 8 varianti batte lo SPY (migliore: via per
  quattro settimane dopo un salto, Sharpe 0,87 contro 0,88, t 3,04 ma probabilità con sconto 0,74 e un anno negativo, il 2022). Le uscite per livello alto dell'indice rendono meno
  (Sharpe 0,55-0,61) e restano esposte nel 2022; il corto perde (Sharpe -0,59). Lezione: l'indice dei giornali dice poco di più del VIX (la variante migliore è correlata 0,7-0,9 con le
  uscite sul VIX già provate); da non riprovare senza una versione dell'indice con la data della prima pubblicazione (`ricerca/prova_056/RISULTATI.md`).

* **14 dicembre 2026, prova 55 (ampiezza del mercato: quota di 500 azioni sopra la media, nuovi massimi, spinta di Zweig, capitolazione; 2017-2024)**: nessuna delle 8 varianti passa l'esame.
  La migliore (comprato se più della metà delle azioni è sopra la media dei 200 giorni, altrimenti fuori) fa Sharpe 0,96 contro 0,82 dello SPY, discesa -19%, ma t robusto 2,91, il 2022 negativo e
  probabilità di battere lo SPY 0,66; le varianti vicine (media a 50 giorni 0,63, a rango 0,28, con il corto 0,43) la ridimensionano. Lezione: l'ampiezza dei prezzi di 500 azioni non protegge dal 2022
  e non batte lo SPY con probabilità 0,80; gli eventi rari (Zweig 8 eventi, capitolazione 5) non sono giudicabili. Il dato comincia il 4 gennaio 2016: l'ampiezza esiste dal 30 dicembre 2016 (252 barre) e
  l'universo dei primi anni ha più sopravvivenza (9% delle azioni dell'universo poi uscite, ma l'elenco cresce del 49% in otto anni). Da non riprovare in altre forme senza un dato nuovo (`ricerca/prova_055/RISULTATI.md`).

* **14 dicembre 2026, prova 57 (il contrario delle ultime 24 ore di Bitcoin prima della riapertura della borsa; 2016-2024; idea nata dopo il risultato della prova 54)**: nessuna delle 4 varianti passa l'esame.
  La migliore (QQQ, tutte le 491 riaperture: lunedì e giorni dopo le feste) fa Sharpe 0,70 contro 0,84 dello SPY, t robusto 2,05, 2017 e 2022 negativi, probabilità con sconto N=12 0,29 e di battere lo SPY 0,33.
  Il lordo è lo specchio esatto della variante 8 della 54 (0,73 contro -0,73 sui lunedì): il segno è stabile ma vale 0,06% per evento (errore 0,04%) e i costi ne tolgono 0,02%. Le sole feste (70 eventi) non si distinguono da zero.
  Lezione: una direzione scelta guardando un risultato negativo non diventa un segnale con t sopra 3 se l'effetto è piccolo; da non riprovare in altre forme senza un dato nuovo (`ricerca/prova_057/RISULTATI.md`).

* **14 dicembre 2026, prova 59 (l'eccesso di giorno dei fondi dei paesi asiatici che la notte rientra: EWJ, EWY, EWT, EWH, EWA, EWS; 2016-2024)**: nessuna delle 4 varianti passa l'esame.
  La meno peggio (rientro solo nei giorni con lo SPY oltre 1%) fa Sharpe netto -0,11, t robusto -0,36; il rientro continuo fa +0,52 al lordo e -1,85 al netto, il suo contrario -0,52 al lordo: il segno del rientro c'è ma vale circa 0,02% al giorno,
  contro 4,4 punti base al giorno di costi (due scambi, 0,05% a lato). Lezione: un effetto di notte che si paga con due scambi al giorno sui fondi per paese non si salva con soglie; da non riprovare in altre forme senza ordini a costo molto più basso o un
  dato di apertura delle borse asiatiche (`ricerca/prova_059/RISULTATI.md`).
* **14 dicembre 2026, prova 58 (la volatilità negoziata: SVXY per incassare il premio in calma, UVXY per proteggersi in tempesta, segnale VIX/VIX3M; 2016-2024)**: nessuna delle 6 varianti passa l'esame.
  La migliore (SVXY al 25% quando VIX/VIX3M è sotto 0,90) fa Sharpe 0,50 contro 0,84 dello SPY, 3,7% l'anno, discesa -14%, t robusto 1,44, 5 anni negativi su 9, probabilità di battere lo SPY 0,17; con l'uscita sul picco scende a 0,31.
  La protezione con UVXY perde in 8 anni su 9 (Sharpe -0,33; confermata dal prezzo 0,00): guadagna nei giorni con lo SPY sotto -2% (+1,2% / +1,9% al giorno) ma perde il decadimento tutti gli altri; l'unico anno buono è il 2020. Le miscele non aiutano (-0,19; 0,15).
  Lezione: il premio sulla volatilità c'è ma è piccolo e già contenuto nel segnale delle prove 34 e 36 (correlazione 0,4-0,66); la copertura con i prodotti lunghi costa più di quello che incassa, anche scegliendo la tempesta con la struttura a termine.
  I dati sono giusti (prezzi aggiustati, febbraio 2018 presente: SVXY -32% il 5 e -83% il 6). Da non riprovare in altre forme senza un dato nuovo (`ricerca/prova_058/RISULTATI.md`).

* **15 dicembre 2026, prova 60 (lo SPY con la quota dosata dalla volatilita' degli ultimi giorni, tetto 1, 1,5 o 2, prestito a DFF + 1%; 2016-2024)**: nessuna delle 5 varianti passa l'esame.
  Tutte sono vicine allo SPY (Sharpe 0,93-1,02 contro 0,93; rendimento 13,0-18,4% contro 15,2%), con 2018 e 2022 negativi e probabilita' di battere lo SPY 0,50-0,61. La riduzione di quota (variante senza leva) da' lo Sharpe piu' alto (1,02),
  la leva (variante a 2) alza il rendimento al 18,4% ma non lo Sharpe (0,93) e porta la discesa a -29%. Il 14 febbraio 2020 la quota era 1,0-1,5: la decisione settimanale non evita il crollo di marzo (2020: 3-8% contro 21%).
  Lezione: la volatilita' gestita sullo SPY non batte la quota fissa su 2016-2024, in linea con Cederburg e altri 2020; da non riprovare in altre forme senza un segnale piu' veloce della volatilita' realizzata (`ricerca/prova_060/RISULTATI.md`).

* **15 dicembre 2026, prova 61 (SPY sempre tenuto più una gamba di tendenza a 12 mesi su obbligazioni lunghe, oro, materie prime e dollaro, lunga o corta; 2016-2024)**: nessuna delle 5 varianti passa l'esame.
  La migliore (tendenza a 126 giorni, lunghe e corte) fa Sharpe 0,91 contro 0,84 dello SPY, 16,5% l'anno contro 14,4%, discesa -23,8% contro -33,7%, t robusto 3,31, ma batte lo SPY con probabilità 0,60 e 2018 e 2022 restano negativi; a 252 giorni la gamba perde (Sharpe 0,64, 2016 -20% della gamba).
  La gamba vale 4,9% l'anno lordo ma costa 3,0%, quasi tutto il prestito sul lungo a DFF+1% (2,6%): con tassi al 5% una gamba lunga a leva si mangia il segnale. Guadagna nei giorni con lo SPY sotto -2% (+25 punti base) e nel 2020 e 2022, perde nel 2018 e 2023.
  Lezione: la tendenza su classi non dà un guadagno sopra lo SPY abbastanza grande da battere i costi di leva; l'esame «ogni anno positivo» è impossibile per un insieme con lo SPY intero (2018, 2022); da non riprovare in altre forme senza una variante con la gamba finanziata a costo basso (`ricerca/prova_061/RISULTATI.md`).

* **15 dicembre 2026, prova 62 (la posizione corta totale della borsa, file FINRA due volte al mese, per dosare la quota sullo SPY: 1,5/0,5, 1,25/0,75, 1/0, 1,5/1; 14/1/2019-31/12/2024)**: nessuna delle 4 varianti passa l'esame.
  La migliore per Sharpe (dentro o fuori: 1 quando le posizioni corte sono sotto la media dei 24 date prima, 0 quando sopra) fa 0,89 contro 0,87 dello SPY, 13,9% l'anno contro 16,5%, t robusto 2,45, probabilità di battere lo SPY 0,52, nessun anno negativo;
  le tre varianti con leva rendono 18,6-21,5% ma hanno il 2022 negativo e Sharpe 0,86-0,89. Tutte e quattro stanno tra 0,86 e 0,89: il segnale aggiunge quasi nulla allo SPY intero e non evita i giorni sotto -2% (le varianti con leva perdono di più).
  Lezione: l'indice delle posizioni corte (Rapach e altri) su 6 anni (145 date) non dà un guadagno di Sharpe misurabile; il campione corto non permette un giudizio forte, ma nemmeno lascia vedere un segnale. Il conto dello sconto con 4 varianti quasi uguali non protegge (0,99): contano il t e la probabilità di battere lo SPY.
  Da non riprovare in altre forme senza un campione più lungo (il dato FINRA non esiste prima del 29/12/2017) (`ricerca/prova_062/RISULTATI.md`).

## 15 dicembre 2026: la direzione del proprietario per le prove nuove
Il proprietario: trovare idee profittevoli «non importa se il mercato scende o il mercato sale», che battano il tenere lo stesso titolo.
Per lo scout: prima le idee che guadagnano anche nel 2018 e nel 2022 (lungo-corto, coperte, corto), poi le altre. Lezione delle prove
51-62 da tenere a mente: i lungo-corto a rotazione alta muoiono nei costi (51, 59); servono rotazione bassa o un guadagno per operazione
di molti centesimi di punto.

* **15 dicembre 2026, prova 65 (fondi di fattore coperti con lo SPY: SPLV contro SPHB pari beta e tendenza dei fattori su USMV, MTUM, QUAL, VLUE, SPLV; 2016-2024)**: nessuna delle 6 varianti passa l'esame.
  La migliore (tendenza a 6 mesi coperta) fa Sharpe 0,22, 0,9% l'anno, t robusto 0,73, probabilita' di battere la gamba lunga tenuta 0,05; la gamba A pari beta fa Sharpe -0,12 (-2,7% l'anno) con 2018 +7,7% e 2022 +1,5% come previsto ma 2020 -34%.
  Lezione: il segno della bassa contro l'alta volatilita' c'e' negli anni di calo, ma i fondi ad alto beta lo restituiscono nei rimbalzi (2020); la tendenza dei fattori fra pochi fondi costa 50-60 punti base l'anno (prestito del corto 0,5% incluso) per uno Sharpe lordo di 0,1-0,2.
  Da non riprovare in altre forme senza un dato di fattore piu' pulito dei fondi (`ricerca/prova_065/RISULTATI.md`).

* **15 dicembre 2026, prova 64 (fondi tematici nuovi venduti allo scoperto e coperti con QQQ o SPY; 137 fondi, 2016-2024)**: nessuna delle 6 varianti passa l'esame, tutte (tranne la 4) battono il paniere dei fondi comprati.
  La migliore (tenuta 126 giorni, copertura QQQ) fa Sharpe 1,13, 7,7% l'anno, t robusto 3,74, probabilita' con sconto 0,99, 2018 +6,2%, 2022 +12,8%, ma 2020 -5,1%: l'unico anno negativo che la ferma. Con 252 giorni (V1) Sharpe 0,89, 2017 e 2020 negativi; con 504 giorni 0,63 e discesa -46%.
  Lezione: il guadagno e' nei primi mesi dopo il lancio (tenute corte meglio), la copertura con lo SPY invece del QQQ lo dimezza (il tema sale con i titoli tecnologici), il 2020 (rialzo del tema) costa 3-30 punti; il prestito al 3% pesa 1-2 punti l'anno e al 6% porta la V1 a Sharpe 0,70. Dati: Alpaca parte dal 2016, simboli riusati (BBB con salto di 2.500 volte), 46 fondi nati prima dei dati.
  Prossima idea con un perche' (solo da scrivere come prova nuova): tenuta corta con uscita se il fondo sale oltre una soglia, per togliere il 2020 (`ricerca/prova_064/RISULTATI.md`).

## 15 dicembre 2026: correzione della prova 64 dopo la revisione
I numeri della variante 3 scritti sopra contengono 4 società entrate nel campione per simboli poi riusati da fondi (SDC, HLTH, STRN, CAPA):
senza di loro 7,0% l'anno e 2020 a -6,9%. Con un prestito realistico per fondi piccoli (6%) lo Sharpe scende a 0,96 e perde anche il 2017.
Per i corti coperti il confronto che conta è la copertura tenuta da sola (QQQ o SPY), non il paniere comprato: qui 0,72 e 0,799, sotto 0,80.
Lezione: per le prove su fondi o titoli scelti dall'elenco di Alpaca serve una regola scritta prima contro i simboli riusati (stato,
primo prezzo, volume del primo giorno, data di lancio da una fonte).

* **15 dicembre 2026, prova 63 (le società «zombie» vendute allo scoperto, coperte con lo SPY, con titoli sani o per beta, tenute un anno; 1° maggio 2016-2024)**: nessuna delle 6 varianti passa l'esame.
  Tutte perdono: Sharpe netto da -0,46 a -0,29, da -14,5% a -24,8% l'anno, discesa 88-95%, t robusto da -1,2 a -0,7, probabilità di battere il paniere comprato 0,00-0,02 e lo SPY 0,00. Il paniere delle stesse zombie comprato e tenuto fa Sharpe 0,51-0,70:
  nel 2020 vale +145% (Novavax 17 → 238 $) e il corto perde il 57-63%, nel 2021 il 13-76%. Nel 2018 il corto coperto guadagna poco (+0,8%) e nel 2022 perde (-9,5%) perché lo SPY coperto scende quanto le zombie.
  Limite grande: solo sopravvissuti (649 dei 651 usciti con prezzi non hanno CIK nell'elenco SEC di oggi: 0 usciti entrano), quindi il corto delle zombie fallite manca e il risultato è un limite inferiore.
  Lezione: con il segnale a etichetta rara «copertura degli interessi sotto 1 per tre anni» il corto non guadagna nei rialzi di rimbalzo dei titoli deboli (2020-2021); da non riprovare in altre forme senza una fonte per il CIK dei titoli usciti (`ricerca/prova_063/RISULTATI.md`).

* **15 dicembre 2026, prova 68 (i fondi a leva comprano nell'ultima mezz'ora dopo i giorni grandi, SPY e QQQ 15:30-15:59; 2016-2024)**: nessuna delle 6 varianti passa l'esame (non promettente).
  La migliore per Sharpe netto è QQQ a soglia 2% (0,30, 1,1% l'anno, t robusto 0,90, probabilità con sconto N=9 0,70), poi SPY a 2% (0,28, 0,9% l'anno, t 0,82, 129 operazioni in 9 anni). Il segno è quello dei fondi: il segno opposto perde in tutte e 6 (Sharpe netto da -0,20 a -0,67) e il lordo è positivo (3,8-10,8 punti base per operazione), ma resta poco dopo 2,2-2,4 punti base di costo; con 0,03% per lato lo Sharpe va a 0,11 o meno.
  Lezione: l'effetto c'è nella direzione ma è troppo raro (14 giorni l'anno a soglia 2%) e troppo piccolo per un t da 3; le soglie vicine (1,5% e 3%) fanno 0,11 e 0,13; la leva 2 non lo migliora (0,26); il 2022, dove il corto doveva lavorare, è a zero. Da non riprovare in altre forme senza il prezzo dell'asta di chiusura o un segnale sull'ora dei fondi (`ricerca/prova_068/RISULTATI.md`).

* **15 dicembre 2026, prova 67 (cambi dell'S&P 500: lungo chi entra, corto chi esce, dall'annuncio al giorno prima dell'entrata; 190 eventi con data, 57 coppie complete, 2016-2024)**: nessuna delle 6 varianti passa l'esame.
  La migliore per l'esame (coppia con ordine un giorno dopo l'annuncio) fa Sharpe 2,37, 2,7% l'anno, t robusto 6,84, ma 2021 a -0,71%; **quasi tutto è interesse sui contanti** (capitale fermo per oltre il 90%): senza interessi Sharpe 0,46 e t 1,56.
  L'effetto di entrata è sparito (le entrate comprate perdono -0,035% per evento prima dei costi); le uscite vendute allo scoperto guadagnano 0,086% per evento ma non battono lo SPY lungo tenuto da solo (probabilità 0,51); il guadagno lordo della coppia è 0,05-0,09% del capitale per evento contro un costo di 0,014%.
  Lezione: per le strategie di eventi con pochi giorni in posizione l'esame sulla serie con interessi premia i tassi del 2023-2024 e non l'evento: servirebbe la serie in eccesso sui contanti. Errore dei dati: il simbolo EVHC (2016) unisce due società (+210% in un giorno), sfugge alla regola dei simboli riusati.
  Da non riprovare in altre forme senza un esame in eccesso sui contanti; eventuale prova nuova: la coppia con ritardo di 2-3 giorni (`ricerca/prova_067/RISULTATI.md`).

* **15 dicembre 2026, prova 66 (società comprate per contanti: titolo inchiodato dopo il salto, tenuto fino all'accordo; 2016-2024)**: nessuna delle 6 varianti è promettente.
  Il guadagno per accordo c'è (49 titoli su 70 usciti dalla borsa, +2,4% in circa 79 giorni, perdita oltre −15% nel 3% dei casi) ma con 5% a posizione e 2-3 posizioni aperte in media il conto resta quasi tutto contanti: Sharpe 1,25-1,77 sul totale, 0,02 sopra i contanti; il 2020 è negativo (−1,1% / −2,0% / −1,3%).
  Il controllo (tutti i salti ≥15% tenuti, stesso peso) fa +19,8% l'anno con discesa −61% e 2022 −25%: il filtro inchiodato toglie il rischio e il rendimento.
  Lezione: per eventi rari (circa 10 l'anno nel campione) la dimensione conta più del segnale: misurare prima quanto capitale è davvero investito (qui esposizione media 2%) e guardare sempre lo Sharpe sopra i contanti, non solo il totale (`ricerca/prova_066/RISULTATI.md`).

* **15 dicembre 2026, prova 69 (put vendute su TQQQ e SOXL nei giorni rossi, chiuse al 50% del premio, con e senza LEAP; simulazione Black-Scholes, 2016-2024, primo esame oltre i contanti)**: nessuna delle 6 varianti passa l'esame (non promettente).
  La migliore (regola del post com'è) fa Sharpe 0,92 oltre i contanti, 22,0% l'anno sul conto, t robusto 2,75 (2,97 senza il tetto ai giorni veri), con sconto N=7 0,96, ma 2022 a -23,6%, marzo 2020 a -36,6% (discesa -44%), e batte il titolo tenuto con probabilità 0,63 e lo SPY 0,70 (sotto 0,80). Il controllo senza filtri (una put al mese) rende 8,1% con Sharpe 0,64 ma perde poco nel 2020 (+1,4%) e nel 2022 (-7,3%).
  Lezione: la vendita di put sui fondi a leva guadagna ogni anno tranne i crolli (42 operazioni vinte di fila prima della peggiore perdita, -69.881 dollari su una put SOXL ad agosto 2024); i filtri del post (giorno rosso, volatilità, 5%) aumentano dimensione e rendimento ma non il rapporto fra guadagno e rischio. Quasi tutto il risultato dipende da SOXL (214 put su 239) e dal premio del 10% sulla volatilità realizzata scelto da noi: con l'altra stima Sharpe 0,70. Alpaca non ha dati prima del 4 gennaio 2016. Prima di ogni altro passo servono prezzi veri di opzioni (a pagamento, costo da chiedere) (`ricerca/prova_069/RISULTATI.md`).

* **15 dicembre 2026, prova 71 (fondi chiusi a sconto insolito sul NAV, coperti con SPY e AGG; 245 fondi, 2016-2024)**: nessuna delle 6 varianti passa l'esame (non promettente); limite superiore: solo sopravvissuti (0 dei 229 fondi usciti hanno il NAV su Yahoo).
  La migliore coperta (tenuta 63 giorni) fa Sharpe 0,20 oltre i contanti, 1,4% l'anno, t robusto 0,59, probabilità con sconto N=8 0,42; la base 0,09 e 2018, 2022, 2023 negativi; senza copertura Sharpe 0,47 ma è mercato (correlazione 0,66 con lo SPY), non batte il paniere non coperto (0,49). Con scarto 0,25% la base fa 0,02.
  Lezione: lo sconto rientra (+4% lordo a operazione, 71 giorni) ma la copertura con SPY e AGG costa 5 punti l'anno e molti fondi (149 su 245) non sono spiegati da SPY e AGG; il dato NAV di Yahoo copre solo 263 fondi su 1.931. Da non riprovare senza NAV con data certa e fondi usciti, o una copertura per tipo di fondo (`ricerca/prova_071/RISULTATI.md`).

* **15 dicembre 2026, prova 70 (tutti gli accordi di acquisto per contanti dai moduli della SEC, capitale diviso fra gli accordi aperti; 2016-2023)**: **non misurabile**, nessun rendimento calcolato.
  Scaricati i moduli di 11.991 società (frames 2015-2023 + `submissions`, 0 mancanti; `dati/p70_sec/`, riutilizzabile): 2.260 eventi 2016-2023, ma solo 931 (41,2%) con un simbolo valido contro la soglia del 60%.
  Il prefisso del documento del bilancio dà il simbolo solo per le società che depositano da sole (di solito dal 2019): 604 eventi (27%) hanno il prefisso del fornitore dei documenti (`F`, `A`, `FORM`, `V`, `TM`: altre società in borsa) e 215 (10%) un documento `d` + cifre; per anno 2016 80/303, 2021 186/344.
  Lezione: il simbolo di una società uscita non si ricava dal nome del documento prima del 2019; serve un'altra fonte (nome della società contro l'elenco di Alpaca con i titoli non più attivi, o il simbolo scritto nella copertina dei bilanci dal 2019). Prima di ogni altra prova su società uscite misurare la copertura del simbolo; vale anche per la prova 72 (`ricerca/prova_070/RISULTATI.md`).

## 16 dicembre 2026: il periodo chiuso delle prove 60 e 61
Sul 2025-2026 (oltre i contanti) la leva dosata dalla volatilità (60) rende meno dello SPY (+15-16% contro +21,5%): ridurre la quota nei
giorni agitati è costato più di quanto la leva ha reso. Lo SPY con la gamba di tendenza a 126 giorni (61-V2) fa +26,7% contro +22,7%,
Sharpe 0,51 contro 0,46: la prima strategia delle azioni che regge sul periodo chiuso, ma con un margine piccolo e una variante scelta
dopo aver visto il 2016-2024; tutte hanno perso più dello SPY nell'aprile 2025. Si segue in avanti nel paper (`paper/`).

* **16 dicembre 2026, prova 75 (SPY secondo la direzione dei tassi della Fed: rialzo = contanti; 6 varianti, 2016-2024 oltre i contanti)**: nessuna passa (non promettente).
  La migliore (orizzonte 63 giorni) fa Sharpe 0,66 contro 0,73 dello SPY, 8,7% l'anno oltre i contanti contro 12,2%, t robusto 2,20, probabilità di battere lo SPY 0,40, solo il 2022 negativo (−4,3% contro −18,2% dello SPY). La base (126 giorni): Sharpe 0,55, 2018, 2022 e 2023 non positivi (fuori mercato tutto il 2018 e il 2023: salva 4,6 punti nel 2018 e ne perde 26 nel 2023).
  Lezione: la direzione dei tassi evita il 2022 ma costa i rialzi lunghi; ogni cambio costa in media 2-9 punti contro lo SPY; il placebo sfasato di un anno rende quasi come la regola (Sharpe 0,48 contro 0,55) e nel 2008-2015 la regola non evita il 2008. Da non riprovare con altre soglie sullo stesso dato.

* **16 dicembre 2026, prova 73 (SPY sempre tenuto + gamba di tendenza su venti fondi, media di 4 orizzonti, lunghi pagati vendendo SPY; 6 varianti, 2016-2024 oltre i contanti)**: nessuna promettente; **non è un effetto generale** (condizioni a, b, c, d false).
  La migliore è la V4 (i quattro fondi della 61): Sharpe 0,88 contro 0,74 dello SPY ma 13,7% l'anno contro 14,5%, t robusto 3,12, probabilità di battere lo SPY 0,69, 2018 e 2022 negativi. La base a venti fondi: Sharpe 0,51, 7,5% l'anno, gamba −7,2 punti l'anno; senza un fondo alla volta mai sopra lo SPY (0 su 20).
  Lezione: pagare i fondi lunghi vendendo SPY toglie il prestito ma costa il rendimento dello SPY sulla quota venduta (14,5% l'anno nel 2016-2024); il controllo senza segnale (sempre lunghi) fa meglio della base (0,68 contro 0,51): la tendenza su venti classi non aggiunge, protegge solo nei crolli (marzo 2020 −5,0% contro −12,5%, 2022 −7,5% contro −18,2%). Da non riprovare con altri insiemi di fondi senza un motivo nuovo.

* **16 dicembre 2026, prova 74 (valore contro crescita secondo la direzione dei tassi reali, 2016-2024 oltre i contanti)**: nessuna delle 5 varianti giudicate passa (non promettente); la migliore è la 5 con il tasso nominale (Sharpe 0,34, +2,3% l'anno, t 1,03, anni negativi 2018 e 2024) e la base con il tasso reale fa solo 0,13.
  Lezione: il segnale non è la durata ma la direzione dei tassi (il nominale batte il reale); nel 2018 (tassi su, crescita avanti) tutte le coppie perdono il 7,1%, e la coppia da sola resta sotto lo SPY (0,74). Il «tenere lo stesso titolo» perde il 4,2% l'anno: il segnale serve, ma 22 cambi in nove anni non bastano a un t da 3. Da non riprovare in altre forme senza una regola scritta sul riporto settimanale (`ricerca/prova_074/RISULTATI.md`).

* **16 dicembre 2026, prova 76 (il direttore d'orchestra: ogni mese sceglie fra le 2.084 serie già provate, 2019-2024 oltre i contanti, sconto N = 6)**: nessuna delle 5 varianti passa (non promettente); la migliore è la 2 (le 10 serie con lo Sharpe più alto, pesate con l'inverso della volatilità): Sharpe 0,92 contro 0,77 dello SPY, ma +1,4% l'anno contro +14,3%, t robusto 2,40, probabilità con sconto 0,74, anni 2021 e 2022 non positivi; batte il controllo a pesi uguali (che perde il 2,2% l'anno).
  Lezione: scegliere fra serie quasi tutte perdenti non crea guadagno: la 2 vive di due prove di eventi (66 società comprate per contanti e 67 cambi dell'S&P 500, +5,4 punti ciascuna in sei anni) e perde quando le due perdono; le griglie grandi (19, 20) pesano 28% e perdono; la minima varianza e la scelta per regime sono sotto zero. Il costo di passaggio conta (senza, la 2 fa 1,14 con t 3,03; con lo 0,20% 0,68) e la finestra di 24 mesi la uccide (0,26). Da non riprovare con le stesse serie; semmai solo le prove 66 e 67 insieme, con capitale e margine veri (`ricerca/prova_076/risultati/RAPPORTO.md`).

* **16 dicembre 2026, prova 77 (accordi per contanti con i simboli trovati per nome, 2016-2023)**: non misurabile, nessun rendimento. Copertura 43,5% (soglia 60%: la strada del prefisso dà 41,2%, quella del nome 16,2%, insieme 983 su 2.260) e accordo fra le due strade 79,2% (soglia 90%).
  Lezione: il nome della SEC è quello di oggi e l'elenco di Alpaca non ha molti titoli usciti (CTXS, TWTR, MDVN mancano): senza una tabella storica società-simbolo gli accordi per contanti restano misurabili solo per circa metà, e meno prima del 2020. Tabella dei simboli riutilizzabile in `stock/ricerca/prova_077/risultati/simboli_eventi.csv`.

* **16 dicembre 2026, prova 78 (uscite dagli indici S&P 400 e 600 e dal 500 vendute allo scoperto fino al giorno prima dell'entrata in vigore, 2016-2024 oltre i contanti, sconto N = 15)**: nessuna delle 5 varianti giudicate passa (non promettente); la migliore, tutte le classi con copertura SPY (285 eventi), fa Sharpe 0,06, +0,2% l'anno, t robusto 0,22; le uscite pure con ETF dell'indice -0,13 (109 eventi) e il controllo senza informazione spostato di 60 giorni prima guadagna +2,4% (Sharpe 0,97): batte tutte.
  Lezione: la traccia della prova 67 (+0,086% a evento) non si ripete negli indici piccoli: il lordo per evento è -0,003% (V1) e le uscite del 600 perdono -0,025% netto; il guadagno del «prima» (titoli che salgono prima di uscire) non si prende dopo l'annuncio. Le due pagine hanno forma diversa dal 500 (righe unite da `rowspan`, date d'annuncio mancanti nel 400 del 2016-2017) e il 76% delle uscite pure è del 2023-2024: pochi anni, non un'abitudine. Da non riprovare senza un controllo spostato per ogni variante e una copertura decisa prima (`ricerca/prova_078/RISULTATI.md`).

* **16 dicembre 2026, prova 80 (posizioni dei commerciali e dei fondi gestiti nei futures di oro, argento, petrolio, rame, euro, yen, CFTC)**: **fermata prima di ogni rendimento**, nessuna variante eseguita.
  Lezione: le regole davano euro e yen nel rapporto «disaggregated» (`72hh-3qpy`) ma era controllato solo l'oro: per euro (099741) e yen (097741) il rapporto ha 0 righe; i futures sulle valute stanno nel rapporto finanziario (`gpe5-46if`), che non ha né commerciali né fondi gestiti (ha intermediari, gestori di patrimoni, fondi con leva). Prima di congelare le regole di una prova sui dati CFTC si controlla **ogni** codice con una richiesta e si guarda quali categorie di operatori esistono per quel mercato; oro, argento, petrolio e rame sono nel rapporto, 969 settimane dal 13/6/2006 (`ricerca/prova_080/VERIFICA.md`).

* **16 dicembre 2026, prova 82 (i sei settori che anticipano il mercato, petrolio, metalli, banche, immobili, trasporti, dettaglio, decidono la quota di SPY ogni mese; 6 varianti, 2016-2024 oltre i contanti, sconto N = 8)**: nessuna delle 4 varianti giudicate passa (non promettente).
  La migliore (orizzonte 42 giorni): Sharpe 0,58 contro 0,73 dello SPY, 5,2% l'anno contro 12,2%, t robusto 2,05, probabilità con sconto 0,67, probabilità di battere lo SPY 0,29, solo il 2022 negativo; il lungo e corto perde (Sharpe -0,21, discesa -54%).
  Lezione: il segno dei settori «che guidano» è contrario a quello dello studio (in 11 casi su 12 dopo un mese positivo del settore lo SPY rende meno il mese dopo) e i settori difensivi (controllo) fanno quasi uguale (0,47 contro 0,54); ogni cambio costa circa 0,7 punti contro lo SPY e il 2008 e il 2022 non si evitano (-17% e -19%). Da non riprovare con altri orizzonti sugli stessi sei fondi.

* **16 dicembre 2026, prova 81 (il carry delle valute con sei fondi CurrencyShares, tassi interbancari a 3 mesi con ritardo di 2 mesi, 2009-2024 oltre i contanti, sconto N = 8)**: nessuna delle 5 varianti giudicate passa (non promettente); la migliore, il carry grande (V5, solo con 2 punti di differenza), ha Sharpe 0,06, +0,2% l'anno, t robusto 0,30, 7 anni negativi; la base (2 contro 2) Sharpe -0,18, -0,9% l'anno, 9 anni negativi, 2008 -15%, 2018 -5%, 2022 -5,5%; nessuna batte lo SPY (probabilità 0,00).
  Lezione: nel 2009-2024 il carry dei sei fondi rende +0,67% l'anno in interessi e perde -0,41% in cambio (lordo +0,26%): il lordo per cambio è 5 volte il costo, ma il premio è troppo piccolo per pagare il prestito (0,51%) e i contanti persi (0,5%); il filtro VIX peggiora (130 cambi, Sharpe -0,37). La base sta sopra il 90° percentile del placebo (rango 0,96) solo perché il placebo a pesi casuali perde ancora di più (mediana -0,57). Da non riprovare con altre soglie o numeri di valute sugli stessi sei fondi.

* **16 dicembre 2026, prova 83 (il ciclo della Fed in settimane: SPY, QQQ, IWM solo nelle settimane pari dopo la riunione, 2016-2024 oltre i contanti, sconto N = 7)**: nessuna delle 4 varianti giudicate passa (non promettente); la migliore, la V3 (QQQ), fa Sharpe 0,59 contro 0,80 dello SPY tenuto, 8,7% l'anno contro 13,2% oltre i contanti, t robusto 2,13, probabilità di battere lo SPY 0,23, anni 2018 e 2022 negativi.
  Lezione: il ciclo non c'è nel 2016-2024: lo SPY rende di più nelle settimane dispari (0,327% contro 0,277% a settimana, Sharpe 0,91 contro 0,70), il contrario (V5) fa 0,58 contro 0,47 della base, la base sta al 47° percentile dei 1.000 calendari spostati (mediana 0,50) e il lungo e corto perde (Sharpe -0,12). Starsene fuori metà del tempo costa i rialzi senza evitare le discese (2018 -18%, 2022 -7%). Da non riprovare con altre finestre sullo stesso periodo; lo studio vale 1994-2016, fuori dai nostri dati.

* **16 dicembre 2026, prova 85 (il mese a metà, giorni di paga e prima metà del mese sullo SPY, lungo e corto; 2016-2024 oltre i contanti, sconto N = 8)**: nessuna delle 4 varianti giudicate passa (non promettente).
  La migliore, la prima metà (da fine mese al 15): Sharpe 0,74 come lo SPY (0,73), 9,5% l'anno contro 12,2%, t robusto 2,41, probabilità di battere lo SPY 0,51, 2018 e 2022 negativi; sta sopra il 90° percentile di 1.000 calendari a caso (0,74 contro 0,64) e sopra il placebo spostato di 10 giorni (0,50). Da T-4 al giro: Sharpe 0,61, discesa -12%, 2016 e 2024 negativi.
  Lezione: l'effetto c'è come direzione (prima metà +8,8 punti base al giorno contro +3,1 della seconda; 1993-2015 +5,4 e +2,8) ma non basta per battere lo SPY tenuto: sta a mercato solo metà del tempo e perde i rialzi; il corto della seconda metà perde (seconda metà positiva, Sharpe 0,31) e i soli giorni di paga rendono quanto i costi (0,011% a ordine). I contanti prima del 2006 mancano: il 1993-2015 vale senza interessi per il 1993-2005. Da non riprovare con altre finestre sugli stessi giorni (`ricerca/prova_085/RISULTATI.md`).

* **16 dicembre 2026, prova 84 (la notte scelta: SPY, QQQ e IWM tenuti solo dopo un'ultima ora debole/forte o nelle notti del weekend e della vigilia, 6 varianti, 2016-2024 oltre i contanti, sconto N = 8)**: nessuna promettente; solo la 6 (weekend e vigilia, 474 notti) ha le 200 notti e non passa; le altre cinque hanno 70-121 notti (non misurabili).
  La migliore per Sharpe è la 5 (IWM, contro l'ultima ora): Sharpe 0,33 contro 0,81 dello SPY, 1,2% l'anno, t robusto 0,97, probabilità di battere lo SPY 0,04, 5 anni non positivi, sotto il 90° percentile del controllo a caso (batte l'83% delle estrazioni). La 6: Sharpe lordo 0,32, oltre i contanti 0,09, 3 anni non positivi (2019, 2022 -12,6%, 2023).
  Lezione: l'ultima ora dà un segnale lordo piccolo e simmetrico (contro +10 punti base a notte su SPY, il segno opposto -10), ma la soglia mezza U scatta solo 7-13 notti l'anno e quasi tutto il guadagno sta nel 2020 (16 notti, +77 punti base): campione troppo corto per qualunque esame. Il calendario (weekend 5,0 lordo, vigilia -1,4) non porta oltre i 2,2 di costo. Non riprovare con soglie più basse sullo stesso periodo (sarebbe un ritocco dopo il risultato).

* **17 dicembre 2026, prova 88 (titoli di Stato IEF e TLT negli ultimi giorni del mese, solo lungo, 2016-2024 oltre i contanti, sconto N = 8)**: nessuna delle 4 varianti giudicate passa (non promettente); la migliore, IEF negli ultimi 3 giorni (V3), fa Sharpe 1,00 contro 0,73 dello SPY, +2,35% l'anno oltre i contanti contro +12,2%, t robusto 3,26, nessun anno negativo, probabilità di battere lo SPY 0,82, ma probabilità con sconto 0,71 (sotto 0,80; con N = 6 sarebbe 0,801). Le finestre di 5 giorni (IEF, TLT) e fino al giro hanno t sotto 3 e 2-3 anni negativi; il placebo spostato di 10 giorni perde (-0,45).
  Lezione: l'effetto di fine mese c'è come direzione (IEF +4,9 punti base al giorno nei 5 giorni contro -1,1 negli altri; 2002-2015 +5,1 contro +1,3) e i 1.000 calendari a caso stanno sotto la V1 (mediana -0,32, massimo 0,64), ma rende solo 2-4% l'anno e dipende dalla durata scelta; accanto allo SPY (80/20) abbassa la discesa (-27% contro -34%) ma anche il rendimento. Lo stacco del primo del mese non è dentro la finestra base. Da non riprovare con altre durate sugli stessi dati (`ricerca/prova_088/RISULTATI.md`).

* **17 dicembre 2026, prova 86 (lo SPY sempre tenuto con quota 1,5 nella prima metà del mese e 0,5 nella seconda, più tre quote vicine, placebo, caso e contrario; 2016-2024 oltre i contanti, sconto N = 9)**: nessuna delle 4 varianti giudicate passa (non promettente); la migliore per Sharpe, la 4 (1,0 / 0,5, niente leva), fa 0,78 contro 0,73 dello SPY, 11,0% l'anno contro 12,2%, t robusto 2,61, probabilità di battere lo SPY 0,56, 2018 e 2022 negativi.
  Lezione: la quota per calendario non perde i rialzi ma l'effetto è piccolo: la 1 (1,5 / 0,5) ha Sharpe 0,77 (+0,04 sullo SPY), sta sopra il 90° percentile di 1.000 calendari a caso (0,72), il placebo (0,66) e il contrario (0,47), ma il 2018 e il 2022 restano negativi, il t sta a 2,55 e nel 2006-2015 rende 2,6% contro 6,1%; la leva sopra 1 costa 0,8% l'anno di prestito e peggiora le discese (marzo 2020 -25,5% contro -12,5%). La direzione del calendario è vera, il guadagno oltre lo SPY non basta per i criteri (`ricerca/prova_086/RISULTATI.md`).

* **17 dicembre 2026, prova 87 (i cambi del dividendo: lungo il quinto più alto, lungo e corto sui tagli, aumenti forti, tagli da soli, tutti coperti con lo SPY; 2017-07 / 2024-12 oltre i contanti, sconto N = 7)**: nessuna delle 4 varianti giudicate è promettente; tutte hanno Sharpe oltre i contanti negativo (-0,12 la migliore, la 1) e probabilità di battere lo SPY 0,00-0,01.
  Lezione: l'aumento del dividendo non dà guadagno oltre lo SPY nel 2017-2024 (lungo contro SPY +0,0% l'anno lordo; il quinto più alto di d ha d medio +76% su 44 titoli a trimestre) e la copertura con costi e prestito lo porta a -1,4% l'anno; il lato dei tagli ha segno contrario a quello dello studio (chi vende allo scoperto i titoli che tagliano perde l'1,4% l'anno contro lo SPY; la 4 perde -19,2% nel 2020, -15,2% nel 2021 e -15,9% nel 2022). Il controllo a caso (titoli con dividendo a caso, coperti) ha mediana -0,36 di Sharpe: la copertura con lo SPY di titoli che pagano dividendi costa da sola, perché lo SPY ha reso di più. Il dato di Alpaca ha solo l'ex_date (nessuna data di annuncio): serve il tasso aggiustato per i frazionamenti (241 casi su 16.345 cambiano di oltre 2 punti) e un simbolo riusato resta un limite. Vicine: 15, 23 (`ricerca/prova_087/RISULTATI.md`).

## 19 dicembre 2026: idee del giro dello scout (prove 108-110 con regole; le altre in coda)
Stime nostre, non misure. Cercate nel registro per autore, titolo e nome prima di scriverle.

| Prova | Idea (fonte) | Perché | Guadagno atteso (stima) |
|---|---|---|---|
| 109 | Raggruppamenti di azioni venduti allo scoperto, coperti con SPY (Desai e Jain 1997 JB; Kim, Klein, Rosenfeld 2008 JBF) | la prova 20 ignora gli inversi; molti eventi, neutra alla borsa; limite: prestito caro e dati dei titoli ritirati | circa 1,0 (10-20% lordo, probabilità 0,08) |
| 108 | Rotazione con la leva vera: SSO o SPXL sopra la media a 200 giorni di SPY, contanti o IEF sotto (Gayed e Bilello 2016; Bogleheads; video «Can You Time Leveraged ETFs?») | fuori nelle discese lunghe; nuova rispetto alla 28 (senza leva) e alla 60 (leva dalla volatilità); «ogni anno positivo» dura | circa 0,8 (12-20% oltre i contanti, probabilità 0,05) |
| 110 | Debito di margine dei clienti (FINRA, mensile dal 1997, mai usato) per stare in contanti nel ritiro della leva (Hardouvelis e Peristiani 1992; Jylhä 2011) | dato nuovo, 28 anni; ma segue il prezzo: si confronta con la tendenza a 10 mesi | circa 0,1 (probabilità 0,05) |

**In coda senza regole (motivo)**
* **Notte dell'oro e dei titoli di Stato** (GLD, TLT, IEF comprati alla chiusura e venduti all'apertura; Blose e Gondhalekar 2014 *Applied Economics Letters*; Blose, Gondhalekar e Kort 2018 *Journal of Economics and Finance*; Boyarchenko, Larsen e Whelan, «The Overnight Drift», CEPR DP14462): un blog di prove (Quantified Strategies) dà circa 0,04% a notte sull'oro, meno dei costi di due ordini (0,04-0,10%) e l'effetto si è indebolito; resta vicina della 1 e della 84, si riapre solo se il proprietario conferma ordini d'asta senza commissione.
* **Cambio in coppia** (Quantpedia, «Paired Switching»: si tiene la perdente fra due fondi con correlazione negativa, per esempio SPY e TLT): vicina alla 28 (G) e alla 61; non misurata, bassa priorità (probabilità 0,04).
* **Momento fra fondi con copertura a correlazione** (Pauchlyová e Vojtko 2025, QuantConnect research 21050): vicina alla 73 e alla 28 (venti fondi già provati, nessuna passa).
* **Annunci macro** (Savor e Wilson 2013 *JFQA*, 2014 *JFE*: premio nei giorni di CPI, PPI, occupazione): le date vengono dal calendario del BLS, che risponde 403 da questa macchina, e da FRED (403 dal 19/12); servono le date a mano. Dato gratuito ma bloccato.
* **Entrata nel Russell 2000 alla ricostruzione di giugno** (Chang, Hong e Liskovich 2015 *RFS*): l'elenco ufficiale è a pagamento (FTSE Russell, costo da chiedere); la stima per valore di borsa ha troppo errore al confine.
* **Perdenti dell'anno comprati a gennaio** (Reinganum 1983; Grinblatt e Moskowitz 2004 *JFE*): un solo evento l'anno, 9 osservazioni nel 2016-2024, il t da 3 non è raggiungibile (come la 63).
* **Meteo di New York** (Hirshleifer e Shumway 2003 *JF*; Novy-Marx 2014 lo mostra spurio): probabilità 0,02, dato NOAA da verificare.
* **Offerte di azioni nuove** (moduli 424B5 e S-3, Loughran e Ritter 1995): la parte del prezzo si perde prima di poter vendere; i simboli delle società uscite non si ricavano dai documenti (lezione delle prove 70 e 77): prima misurare la copertura.
* **SPAC sotto il valore del fondo fiduciario**: nessun elenco affidabile e i titoli liquidati mancano (sopravvivenza); a pagamento.
* **NAAIM** (esposizione dei gestori, settimanale dal 2006): la pagina risponde ma il file non è stato trovato; **AAII** risponde 403; **CNN Fear & Greed** risponde 418. Da riprovare più avanti.

**Esiti del 19 dicembre (dopo il calcolo)**
* 108: la leva non aggiunge: SSO 0,73 e SPXL 0,74 contro 0,73 dello SPY e 0,77 della tendenza senza leva; aperta la V6 (senza leva): 0,26 contro 0,46 nel 2025-2026. Chiusa.
* 109: c'è qualcosa (V6, titoli già scesi del 50%: t 3,80, nessun anno negativo, probabilità 0,76 di battere lo SPY), ma il controllo a date spostate fa più della V1: conta il titolo debole, non il raggruppamento. La serie della V3 ha giorni impossibili nel 2017 e nel 2026: al revisore. Se il revisore trova un errore nei dati o nel calcolo, l'idea che resta è «corti sui titoli deboli e piccoli», con regole nuove.
* 110: il debito di margine non batte la tendenza semplice sul 2016-2024 (0,72 la migliore); evita le due grandi discese del 2000 e del 2008 (solo riportato). Chiusa.

## 19 dicembre, pomeriggio: idee del secondo giro dello scout (prove 111-113 con regole; le altre in coda)
Stime nostre, non misure (guadagno atteso = punti l'anno se riesce × probabilità). Cercate nel registro per autore, titolo e parola prima di scriverle. Il giro ha anche controllato che i dati esistano: **le notizie di Alpaca (API news) non hanno storia** (risponde solo dagli ultimi mesi, 2026; prima è vuoto), quindi ogni idea sulle notizie scritte resta senza dato gratuito.

| Prova | Idea (fonte) | Perché | Guadagno atteso (stima) |
|---|---|---|---|
| 111 | «Stocks on the Move»: momento da libro, solo lungo, pendenza × R² a 90 giorni, 20 titoli, peso dal rischio (ATR), si compra solo con SPY sopra la media a 200 giorni (Clenow 2015; Jegadeesh e Titman 1993) | non c'è in registro il portafoglio lungo da libro (la 92 è lungo-corto dosato); sta fuori nei ribassi lunghi; controllo con titoli a caso | circa 0,9 (12-18% l'anno, probabilità 0,06) |
| 112 | Rimbalzo fra azioni acceso solo con il VIX alto (Nagel 2012 RFS; Brunnermeier e Pedersen 2009) | chi vende per forza nei giorni di paura paga il compenso; la 4, 18, 93, 97 erano sempre accese e perdevano per i costi; guadagna dopo i cali; con margine e chiusura forzata | circa 0,6 (8-15%, probabilità 0,05) |
| 113 | Volatilità delle obbligazioni (MOVE) e di petrolio e oro (OVX, GVZ) come luce di rischio per lo SPY, anche «tre luci» con la regola della 96 (Brunnermeier e Pedersen 2009; Adrian, Etula e Muir 2014) | dato mai usato (Yahoo dal 2002); la 96-V4 ha solo il 2022 negativo e il MOVE era ai massimi; sta fuori nei ribassi | circa 0,3 (+2-4 punti, probabilità 0,08) |

**In coda senza regole (motivo)**
* **Corto dei titoli dopo le scadenze del blocco delle quotazioni nuove** (lock-up a 90 e 180 giorni; Field e Hanka 2001 *Journal of Finance*): le quotazioni nuove si prestano male (prova 7, solo 1 candidato su 10 prestabile) e la data di quotazione si ricava solo dalla prima barra dopo il 2016; bassa priorità (probabilità 0,03).
* **Finestra dei riacquisti delle società** (periodo di silenzio prima dei conti, SPY lungo nelle settimane di finestra aperta; Cziraki, Lyandres e Michaely 2021): è un calendario, famiglia che ha perso in cinque prove (85, 88, 102, 104, 83); si prova solo con il controllo di tutti i calendari a caso come la 102; probabilità 0,03.
* **Settimana della scadenza delle opzioni mensili sullo SPY** (Ni, Pearson e Poteshman 2005 *JFE*; Stivers e Sun 2013): stesso motivo dei calendari; probabilità 0,02.
* **Quota di scambi fuori borsa (FINRA, dati settimanali)**: risponde ma i dati arrivano con 2-4 settimane di ritardo e la storia gratuita è corta; non misurata la copertura.
* **Corto sul mercato nei ribassi con fondi inversi (SH, SDS)** quando lo SPY sta sotto la media: copre la 108 e la 96 (2018, 2020, 2022: i ritorni di fiamma cancellano il guadagno); non scritto, il segnale è lo stesso della 28 e della 108.
* **Notizie scritte con un modello linguistico**: nessuna storia gratuita (vedi sopra); riaprire se si trova un archivio di titoli datati prima del 2025.
* **Ricerca automatica di regole (programmazione genetica) su SPY e QQQ con anni nascosti**: idea per l'intelligenza artificiale; molte prove (alza N fortemente), da scrivere solo dopo le 111-113.
* **Doppio MOVE-VIX con la regola della 96 in paper**: se la 113 passa si misura come aggiunta alla 96-V4 (quota a tre luci), non da sola.

**Esiti del 19 dicembre, pomeriggio (dopo il calcolo)**
* 111 (Clenow): la classifica per pendenza × R² non batte la scelta a caso; la migliore (vende tutto sotto la media) pareggia lo SPY (0,726 contro 0,734). Chiusa.
* 112 (rimbalzo con il VIX alto): il filtro trasforma −0,55 in +0,20, ma i costi e il prestito mangiano tutto; guadagna solo negli anni di crisi (2020, 2022). Chiusa; resta l'indizio che il rimbalzo fra azioni paga solo nelle crisi.
* 113 (MOVE e luci di rischio): sul 2016-2024 la V6 fa 0,92 e la V1 0,87 (sopra il controllo a caso), ma nel 2025-2026 la V6 fa 0,22 contro 0,46. Chiusa. Il MOVE è un segnale poco legato alla 96 (0,24): da tenere come dato per idee future, non come strategia.
* 19/12, valute con i fondi quotati di Alpaca (FXF franco, FXY yen, UUP dollaro; FXE euro senza scoperto; forex vero assente su Alpaca, verificato sul conto demo): proposta al proprietario, risposta «Non ora». In coda.

## 19 dicembre, sera: idee del terzo giro dello scout (prove 114 e 115 con regole; le altre in coda)
Stime nostre, non misure (guadagno atteso = punti l'anno se riesce × probabilità). Cercate nel registro per autore, titolo e parola. Il giro ha controllato che i dati esistano: **le aste del Tesoro** (`api.fiscaldata.treasury.gov`) e **le posizioni settimanali dei grandi operatori** (`markets.newyorkfed.org/api/pd`, dal 2013) rispondono da questa macchina; la pagina Wikipedia del Nasdaq-100 risponde ma non si è trovata una tabella dei cambi con le date. Anche la fabbrica 3 (prova 20) aveva già vetrina di fine trimestre, frazionamenti e scadenze: quelle idee non si riscrivono.

| Prova | Idea (fonte) | Perché | Guadagno atteso (stima) |
|---|---|---|---|
| 114 | Fine del silenzio dopo la quotazione: lungo il titolo nuovo prima e dopo il 25° (e il 10°) giorno, corto SPY in pari (Bradley, Jordan e Ritter 2003 *JF*; 2008 *RFS*) | le banche non possono scrivere per 25 giorni e poi cominciano quasi tutte insieme; data nota dal calendario; nessun prestito di azioni difficili; elenco di 942 quotazioni già scaricato (prova 7); effetto più debole dopo il 2012 e il 2015 (dichiarato) | circa 0,6 (6-10% l'anno, probabilità 0,08) |
| 115 | Aste del Tesoro: fondi SHY, IEI, IEF, TLT dopo l'asta, prima e dopo, solo aste lunghe, asta debole, inventario dei grandi operatori (Lou, Yan e Zhang 2013 *RFS*; Fed di New York SR 1188; Mixon e Tuzun 2018) | gli operatori primari devono comprare l'offerta e la scaricano dopo; non dipende dalla borsa; dato mai usato; i costi (0,14% a giro) sono vicini all'effetto | circa 0,3 (3-6%, probabilità 0,08) |

**In coda senza regole (motivo)**
* **Inventario dei grandi operatori sul credito** (NY Fed, chiavi `PDPOSCSBND-*`, LQD contro IEF): sorella della 115-V5; effetto atteso sotto 1% l'anno (circa 8 settimane l'anno, 10 punti base); si apre se la V5 della 115 mostra qualcosa.
* **Regola 201 (freno dei corti dopo un calo del 10%)**: i titoli scesi del 10% nella giornata non si vendono allo scoperto sotto il prezzo denaro fino alla chiusura del giorno dopo; evento ricostruibile dalle barre giornaliere (minimo sotto 0,9 della chiusura prima), ma non è una vendita forzata e il lato notizia (salto della 20, balzi della 90) lo copre in parte; probabilità 0,03.
* **Entrate nel Nasdaq-100** (rimpiazzi in corso d'anno e ricostruzione di dicembre): dati dei cambi non trovati gratis in forma datata; con circa 10 eventi l'anno il t da 3 è difficile (come la 63).
* **Fine silenzio dopo la quotazione, versione corto sulla scadenza del blocco a 180 giorni**: già in coda (19 dicembre, lock-up); prestito difficile (prova 7).
* **Azioni delle monete cripto (COIN, MSTR, MARA, RIOT) contro il Bitcoin del fine settimana**: orari diversi, ma tutto il movimento è già nel salto dell'apertura (prove 54 e 57 non trovano ritardo per lo SPY); 4 titoli, meno di 5 anni per COIN; probabilità 0,02.
* **Cambio di nome con parola di moda (blockchain, intelligenza artificiale), corto dopo il salto** (Cooper, Dimitrov e Rau 2001 *JF*): il nome vecchio non è nei dati di Alpaca (solo i simboli); serve un elenco di nomi storici (a pagamento o a mano); prestito difficile.
* **Rotazione fra i giorni della settimana per beta** (Birru 2018 *JFE*, SPHB contro SPLV): è un calendario; la direzione si sbaglia facilmente; probabilità 0,02.
* **Rotolamento dei fondi sulle materie prime** (UNG, USO: corto del fondo con costo di rotolamento): senza la curva dei futures non c'è un segnale, e corto tenuto a lungo perde nei picchi (2021-2022); si riapre se si trova una fonte gratuita della curva.
* **Dato a pagamento da chiedere**: elenco storico del Russell 2000 (FTSE Russell, costo da chiedere); opzioni storiche prima del 2024 (Cboe DataShop o OptionMetrics, costo da chiedere: serve per vendere premio su singoli titoli); notizie datate prima del 2025 (nessuna fonte gratuita).
* **Idee non scritte perché già nel registro**: finestra di fine trimestre dei fondi (prova 20, famiglia vetrina), frazionamenti (20), rapporti fra le due classi (99), cambi di dividendo (87), reverse split (109).

**Esiti del 19 dicembre, sera (dopo il calcolo)**
* 114 (fine del silenzio dopo la quotazione): +1 punto base per evento contro 44 di costi; la data spostata fa come quella vera. Chiusa; se l'effetto c'era, c'era solo nel 2016-2019.
* 115 (aste del Tesoro): comprare dopo l'asta perde ogni anno (−1,72, anche −0,46 senza costi); il contrario non copre i costi di 0,14% a giro. Chiusa.
* Lezione del giorno (8 prove, 108-115): con i dati gratuiti e i costi veri, le regole sullo SPY e gli eventi semplici non bastano. Le promosse restano 13, 20, 50, 56, 88, 96.

## 20 dicembre 2026: idee del giro dello scout (prova 116 con regole; le altre scartate o in coda)
Stime nostre, non misure (guadagno atteso = punti l'anno se riesce × probabilità; soglia per scrivere le regole 0,3). Cercate nel registro per autore, titolo e parola. Dati controllati il 20 dicembre: **DIX e GEX di SqueezeMetrics** (`squeezemetrics.com/monitor/static/DIX.csv`) rispondono, 2011-2026, mai usati nel registro; i **futures VIX** del Cboe (`cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/`) rispondono, ma il segnale (curva dei futures) è quello delle prove 34, 41 e 58; i file degli indici Cboe di strategie con indirizzo `/api/global/us_indices/daily_prices/` rispondono con un rinvio (307, non letti).

| Prova | Idea (fonte) | Perché | Guadagno atteso (stima) |
|---|---|---|---|
| 116 | DIX e GEX come luci per lo SPY: due luci, lungo-corto, quota dosata, voto (SqueezeMetrics 2016-2017; Barbon e Buraschi, «Gamma Fragility»; Baltussen e altri, JFE 2021; Ni e altri, RFS 2021) | dato mai usato; motivo meccanico (coperture obbligate dei grandi operatori di opzioni); non dipende da prezzo né da VIX; dichiarato: effetto forse già consumato | circa 0,35 (4-6 punti, probabilità 0,07) |

**Scartate o in coda (motivo)**
* **Opzioni su Alpaca**: i prezzi storici gratuiti partono dal 2024, quindi con il periodo 2016-2024 non c'è nulla da giudicare; con gli indici del Cboe (PUT, BXM, WPUT, CLL, CNDR, BFLY) la prova 50 ha già risposto: tutte sotto lo SPY (Sharpe da −0,19 a 0,47). Altri indici (PPUT, VXTH, collare a costo zero) sono assicurazioni che costano premio: guadagno atteso sotto 0,1, e i file non si leggono da qui (rinvio 307). Il prezzo vero delle opzioni resta dato a pagamento (Cboe DataShop o OptionMetrics, costo da chiedere).
* **Gamma negativa nell'ultima mezz'ora** (Baltussen e altri 2021: la mossa del giorno continua nell'ultima mezz'ora, più forte con gamma negativa; barre al minuto di Alpaca): circa 50 giorni l'anno, due ordini al giorno (0,04%) contro un effetto di pochi punti base; vicina alle prove 8 e 68; guadagno atteso circa 0,15. In coda: si riapre solo se la 116 mostra che la GEX ha un contenuto.
* **Compro dopo il crollo con gamma negativa** (rimbalzo dopo un giorno da −1,5% con GEX bassa): pochi eventi, non ogni anno ne ha, quindi «ogni anno positivo» non si può raggiungere; si prova solo come aggiunta alla 116 se la GEX regge.
* **Posizioni dei fondi nei futures VIX (CFTC)**: circa 470 settimane, dato con 3 giorni di ritardo, t da 3 difficile; probabilità 0,04, guadagno atteso circa 0,1.
* **Curva dei futures VIX con SVXY e UVXY**: stesso segnale delle prove 34, 41 e 58; la curva vera dei futures non cambia il motivo; probabilità 0,03.
* **Notte su titoli di Stato e oro, rotolamento UNG e USO, SPAC, blocco delle quotazioni, Russell 2000, Nasdaq-100, notizie scritte**: già in coda il 19 dicembre con il loro motivo; senza dato nuovo non si riscrivono.
* **Ritenute fiscali giornaliere del Tesoro come stima dell'occupazione**: l'effetto sullo SPY è già la prova 53 (liquidità); probabilità 0,02.
* Ricerche in forum e video (tre ricerche del 20 dicembre, due su youtube.com e una sul web): titoli di video su DIX, GEX e strategie per i ribassi, senza regole precise né numeri verificabili; nessuna regola nuova da scrivere.
* **Giudizio del giro**: dopo 8 prove consecutive senza promozione, le idee semplici con dati gratuiti sono quasi esaurite; resta una prova sola con dato nuovo (116). Non si gonfia la coda: le altre idee stanno sotto 0,3.

## 20 dicembre, mezzogiorno: giro dello scout sui dati gratuiti nuovi (nessuna prova nuova: nessuna idea arriva a 0,3)
Stime nostre, non misure (guadagno atteso = punti l'anno se riesce × probabilità; soglia per scrivere le regole 0,3). Cercato nel registro per autore, titolo e parola. Dati controllati il 20 dicembre da questa macchina. Non scritte regole per la 117: nessuna idea supera la soglia, e non si gonfia la coda (ogni famiglia nuova alza N).

| Dato (risposta da qui) | Già nel registro? | Idea e fonte | Guadagno atteso | Motivo dello scarto |
|---|---|---|---|---|
| Vendite allo scoperto FINRA al giorno per titolo (`cdn.finra.org/equity/regsho/daily/`, 200) e posizioni corte ogni due settimane (`cdn.finra.org/equity/otcmarket/biweekly/`, 200) | sì: prove 22, 51, 62 | quota corta per titolo e totale | - | già provate; il totale è quasi lo stesso segnale del DIX (116, vietato riproporlo) |
| Dati delle sale di scambio FINRA (`api.finra.org/.../weeklySummary`, 200 senza chiave) | no | quota fuori borsa per titolo | circa 0,05 | la storia pubblica parte dal 2023: niente da giudicare nel 2016-2024 |
| Volume delle opzioni per titolo del Cboe (`cboe.com/.../symbol_data/csv/?mkt=cone&dt=`, 200) | no | rapporto put/call per titolo (Pan e Poteshman 2006; Cremers e Weinbaum 2010) | 0 | **il parametro della data è ignorato: restituisce sempre e solo l'ultimo giorno** (stesso file per 2012, 2016, 2019); nessuna storia. Il volume dell'OCC risponde 403 |
| Put/call totali e di azioni del Cboe (`cdn.cboe.com/resources/options/volume_and_call_put_ratios/`, 200) | sì: prova 50 | - | - | già provato |
| Indici Cboe VXN, DSPX e simili (`/api/global/us_indices/daily_prices/`, rinvio 307) | in parte (34, 50, 113) | volatilità del Nasdaq, dispersione | circa 0,1 | non si leggono da qui; luci di rischio sullo SPY: famiglia che ha perso nel 2025-2026 (96 resta, 113 e 116 no) |
| Condizioni finanziarie di Chicago (NFCI e ANFCI, settimanali dal 1971, `chicagofed.org/.../nfci-data-series-csv.csv`, 200) | no | luce di rischio sullo SPY da NFCI alto o in salita (Hatzius e altri 2010) | circa 0,15 (3 punti, probabilità 0,05) | **la serie si ricalcola ogni settimana con tutto il campione: i valori di oggi non sono quelli del giorno** (sguardo nel futuro non eliminabile con i dati gratuiti); poi è la famiglia delle luci di rischio |
| Premio a termine dei titoli di Stato (ACM, `newyorkfed.org/.../allmonth.xls`, 200) | no | premio alto = TLT o IEF più redditizi | circa 0,1 | sorella della 103 (pendenza); stessa serie ricalcolata; titoli di Stato già provati senza promossa |
| Pronti contro termine inversi e aste del Tesoro (NY Fed, fiscaldata, 200) | sì: 53, 115 | - | - | già provati |
| Posizioni CFTC (`cftc.gov/files/dea/history/`, 200) | sì: 49, 80 | - | - | già provate |
| Attivi dei fondi monetari (ICI 403; OFR 400 su due nomi di serie provati) | no | «soldi in panchina» contro lo SPY | circa 0,05 | fonte principale chiusa; segnale lento, pochi anni indipendenti |
| Fattori giornalieri di Ken French (`mba.tuck.dartmouth.edu/.../F-F_Research_Data_Factors_daily_CSV.zip`, 200; anche 49 industrie) | in parte: 46 (212 segnali), 65, 92 | momento dosato dal rischio; industrie che guidano il mercato (Hong, Torous e Valkanov 2007 *JFE*; Barroso e Santa-Clara 2015 *JFE*) | circa 0,1 | il momento dosato è la 92 (non passa); i fattori non si comprano su Alpaca (resta MTUM contro SPY, rendimento piccolo); industrie: 31, 55 e 106 sono già la scelta fra fondi |
| Elenco dei titoli in soglia (Regola SHO, Nasdaq e NYSE, 200) | no | titoli con consegne mancate (Boni 2006; Evans e altri 2009) | circa 0,05 | titoli dal prestito quasi impossibile (prova 7): il lato corto non si esegue, il lato lungo non ha motivo |
| Sondaggio NAAIM (pagina 200, file non trovato); AAII 403; sussidi di disoccupazione del Dipartimento del Lavoro 403; SEC (consegne mancate) 403 | - | - | - | dato chiuso o non trovato |
| Premio degli utili (Frazzini e Lamont 2007) | sì: prova 22-G | - | - | già provato |

**Giudizio**: le fonti gratuite che rispondono sono già usate (FINRA, Cboe, CFTC, Tesoro, NY Fed), o non hanno storia (volume per titolo del Cboe, sale FINRA), o si ricalcolano (NFCI, premio a termine). L'unica famiglia con dato nuovo e data certa era la 116. Si riapre quando c'è un dato nuovo vero: un archivio storico (notizie datate prima del 2025, opzioni per titolo, elenco del Russell 2000) o un dato a pagamento che il proprietario decide di comprare. Nessuna riga nuova per il registro. Ricerche di video e forum non rifatte in questo giro (le tre del giro precedente non avevano regole precise).

| 117 | La notte fra azioni dentro ogni settore e neutra alla borsa (la 13 senza la scommessa chip meno software; Moskowitz e Grinblatt 1999) | stima: se il guadagno resta dentro il settore, Sharpe vicino a quello della 13 (1,17) con meno rischio di settore; ma la 13 da sola rende 8% l anno, sotto lo SPY: serve la leva 1,5-2 | probabilità circa 20% che resti almeno metà dello Sharpe, circa 5% che batta lo SPY in rendimento | `ricerca/prova_117/REGOLE.md` (6 varianti, segnale già visto, periodo chiuso non pulito) |

| 118 | Leva 2, stop sul conto (10% dal massimo), leva per volatilità costante (Moreira e Muir 2017) e presa di profitto (20% in 63 giorni) sopra la 13 e sopra le sette promosse (idea del proprietario del 21 dicembre) | stima: la leva non cambia lo Sharpe; la 13 a leva 2 fa circa 19% l anno (già visto nella 117) contro 14,4% dello SPY con discesa circa −18%, la base 2 forse 15-20%; stop e presa di profitto probabilmente tolgono guadagno | probabilità circa 50% che una variante faccia più dello SPY con discesa non oltre la sua (leva fissa o per volatilità sulla 13), circa 10% che passi l esame intero (anni positivi e t da 3 non dipendono dalla leva), circa 10% che stop o presa di profitto migliorino la base | `stock/ricerca/prova_118/REGOLE.md` (8 varianti, segnali già visti, periodo chiuso non pulito) |
| 119 | Tutte le prove già fatte (98 serie, una per prova) rilette con la leva: 1, 1,5, 2 di notte; 1-4 dentro la giornata (limite 25.000 $ da verificare), più la tabella «dove hanno fallito» (idea del proprietario del 21 dicembre; Moreira e Muir 2017; controllo sul massimo di tutte le serie, White 2000) | stima: se almeno una serie regge, 18-25% l anno sul conto contro 14,4% dello SPY con discesa non peggiore; la leva non cambia lo Sharpe, quindi aiuta dove il motivo del fallimento era «rende poco» (C, D) e non dove erano i costi (A, B) | probabilità circa 70% che almeno una combinazione batta lo SPY per costruzione (molte prove, molte leve), circa 15% che resti dopo il controllo contro la fortuna; guadagno atteso circa 1,0 | `stock/ricerca/prova_119/REGOLE.md` e `elenco.csv` (circa 330 combinazioni serie × leva, periodo chiuso già aperto per quasi tutte: solo riportato) |
| 120 | Miscela a leva delle 20 serie con Sharpe sopra lo SPY (pesi inversi alla volatilità a 252 giorni o uguali, ribilanciata ogni mese, leva per avere la volatilità dello SPY, al massimo 2; con e senza la 13; leva fissa 2) (Moreira e Muir 2017; Harvey e altri 2018; Maillard, Roncalli e Teïletche 2010) | stima: 16-22% l anno sul conto con discesa circa −20/−28% (la 118 sulle sette: 19,4% e −18,8%), contro 14,4% e −33,7% dello SPY | probabilità circa 40% che faccia più dello SPY con discesa minore nel 2016-2024, circa 10% che passi l esame; guadagno atteso circa 0,8 | `stock/ricerca/prova_120/REGOLE.md` (6 varianti, controllo a pesi a caso e a elenco a caso, periodo chiuso già aperto: solo riportato) |
| 121 | Stop per operazione (−3%, −5% fissi, −5% e −8% mobili dal massimo) e SSO (2×) o SPXL (3×) al posto dello SPY, sui segnali già promossi 20, 50, 56, 96, 116 e la regola sul VIX del primo demo (idea del proprietario del 21 dicembre; Kaminski e Lo 2014; Cheng e Madhavan 2009; Avellaneda e Zhang 2010) | stima: SSO sul segnale della 116, 96 o 20 fa 20-30% l anno con discesa −25/−45%; gli stop probabilmente tolgono guadagno (come la 118 sul conto) | probabilità circa 35% che una variante con SSO faccia più dello SPY con discesa non oltre la sua, circa 15% che uno stop migliori l annuo senza peggiorare la discesa; guadagno atteso circa 0,8 | `stock/ricerca/prova_121/REGOLE.md` (8 varianti × 6 basi, controllo con le date d ingresso spostate, 2025-2026 chiuso per le varianti nuove) |
| 122 | La notte fra azioni (prova 13) eseguita con ordini normali un minuto prima della chiusura e un minuto dopo l apertura, al posto delle aste che sul demo di Alpaca scadono (idea della sessione dall obiettivo del proprietario del 21 dicembre; prove 6, 12, 13, 117) | stima: se lo scarto vero è 0,05-0,10% per lato il guadagno della 13 si dimezza o si azzera; se resta basso, a leva 2 circa 15-19% contro 14,4% dello SPY | probabilità circa 25% che una variante passi esame e criterio del proprietario, circa 60% che almeno 90 posizioni su 100 siano a quote intere con 40.000 $ a leva 2; guadagno atteso circa 0,5 punti l anno sul conto, ma sblocca l unica strategia che batte lo SPY | `stock/ricerca/prova_122/REGOLE.md` (6 varianti, 2025-2026 già aperto, non pulito) |
| 123 | Fondi a leva su più classi con la tendenza di ogni gamba: UPRO, TMF, oro 2× (UGL), TQQQ, ognuno dentro solo sopra la sua media a 200 giorni; HFEA classico del forum come base (Bogleheads, «HEDGEFUNDIE's excellent adventure», 2019; Ayres e Nalebuff; Hurst, Ooi e Pedersen 2017; Faber 2007) | stima: 20-30% l anno con discesa −30/−45% (V2, V3); la leva è dentro il fondo, niente margine, va bene anche con 1.000 €; dove hanno fallito le altre: il 2022 negativo quasi ovunque (azioni e titoli di Stato insieme) | probabilità circa 20% che una variante faccia più dello SPY con discesa non oltre −34%; guadagno atteso circa 2 punti l anno | `ricerca/prova_123/REGOLE.md` (6 varianti più confronti; famiglia nuova; TMF e UGL mai provati) |
| 124 | «Stocks in Play»: rottura dei primi 5 minuti sui 20 titoli con più volume relativo, stop 10% ATR, uscita alla chiusura, leva 4 (Zarattini, Barbon e Aziz 2024, SSRN; riprodotto da QuantConnect, Sharpe 2,4; video sui costi) | stima: se il netto regge 25-60% l anno a leva 4; il costo vero alle 9:35 è il punto debole (prova 122: 0,2% a 9:31 per lato) | probabilità circa 10%; guadagno atteso circa 3 punti l anno (il più alto del giro); serve il conto da 25.000 $ per la leva 4 | `ricerca/prova_124/REGOLE.md` (6 varianti più 4 controlli; primo passo: misurare lo scarto a 9:35 e 15:55) |
| 125 | Assicurazione di portafoglio con leva (CPPI e TIPP): la quota nello SPY o in SSO sale col cuscino sopra un pavimento e scende dopo le perdite (Black e Jones 1987; Black e Perold 1992; Estep e Kritzman 1988; studio con fondi a leva, Financial Services Review) | stima: 12-17% l anno con discesa −15/−25%; ogni anno positivo impossibile per costruzione (2018, 2022); leva e protezione insieme, diversa dallo stop della 118 | probabilità circa 12% che una variante faccia più dello SPY con discesa non peggiore; guadagno atteso circa 0,5 punti l anno | `ricerca/prova_125/REGOLE.md` (6 varianti; serie già in casa) |

## 21 dicembre 2026, pomeriggio: giro dello scout (prove 123, 124, 125 con regole; le altre scartate)
Stime nostre, non misure (guadagno atteso = punti l'anno sul conto sopra lo SPY se riesce × probabilità; soglia per scrivere le regole 0,3). Obiettivo del proprietario del 21/12: rendimento più alto dello SPY con criterio; preferenza per idee che guadagnano anche nei ribassi. Cercato nel registro per autore, titolo e parola (UPRO, TMF, Hedgefundie, CPPI, Zarattini, Stocks in Play, ampiezza, beta, coppie, gap, 52 settimane).
Fonti del giro: forum (Bogleheads, HEDGEFUNDIE; QuantConnect, discussione 18444), studi (Zarattini, Barbon e Aziz 2024; Black e Perold 1992; Hurst, Ooi e Pedersen 2017), video (3 ricerche su youtube.com il 21 dicembre: titoli su ORB e costi, 200 giorni; nessun video con regole su UPRO e TMF; i titoli «Does the Opening-Range Breakout Survive Trading Costs?» e «A Professor's Day Trading Strategy Made +1,637%. I Have Bad News.» hanno ispirato la misura dello scarto come primo passo della 124). Dati controllati da questa macchina: Yahoo risponde per TMF, UGL, EDV, UBT, TYD, DBMF (dal 2019), BTAL; le notizie di Alpaca restano senza storia prima del 2025 (già scritto il 19 dicembre).
**Dove hanno fallito le prove passate** (dalla tabella per anno di `ELENCO_PROVE.md`, solo lettura): le serie con Sharpe sopra 0,7 e al massimo due anni negativi hanno quasi tutte il **2022** negativo (20, 36, 40, 50, 56, 96, 69, 85, 116, 60, 41, 28) e alcune il 2018: nel 2022 azioni e titoli di Stato sono scesi insieme. Questo guida la 123 (una uscita per classe) e fa escludere le idee che dipendono dai titoli di Stato come rifugio.

| Prova | Idea (fonte) | Perché | Guadagno atteso (stima) |
|---|---|---|---|
| 123 | Fondi a leva su tre classi con tendenza per gamba | uscire dalla classe che scende; forum con difetto noto (2022 −40%) | circa 2 punti l'anno (probabilità 0,20) |
| 124 | Stocks in Play, rottura dei 5 minuti, leva 4 | studio con Sharpe 2,8, replicato, ma costi incerti; il solo candidato con rendimento molto sopra lo SPY | circa 3 punti (probabilità 0,10) |
| 125 | CPPI e TIPP con leva | leva che sale con i guadagni, perdita limitata dal pavimento | circa 0,5 punti (probabilità 0,12) |

**Scartate o in coda (motivo)**
* **Mettere in pratica la 13 con ordini d'asta sul conto vero** (non una prova nuova): la 13 a leva 2 fa 18,9% e 41,8% l'anno (prova 118) e solo con le aste; sul demo di Alpaca le aste scadono. Suggerimento alla sessione principale: provare gli ordini «opg» e «cls» con una azione sul conto vero o chiedere ad Alpaca se il demo li esegue; guadagno atteso alto (circa 5-8 punti sopra lo SPY se regge), ma è un'operazione, non una prova.
* **Beta bassa con leva sulle azioni** (Frazzini e Pedersen 2014, «Betting Against Beta»): già nel setaccio dei 212 segnali (prova 46: segnale Beta) e nei fondi a bassa volatilità (65); con USMV a leva 1,4 il rendimento atteso resta sotto lo SPY (circa 11-13%); probabilità 0,08.
* **Tendenza continua a più orizzonti con leva per volatilità sullo SPY** (Hurst, Ooi e Pedersen 2017; Moskowitz, Ooi e Pedersen 2012): vicina a 28, 60, 108 e 118-C; guadagno atteso circa 0,2 (sotto la soglia).
* **Compro lo SPY con leva dopo una discesa del 10-20% dal massimo** (rimbalzo dell'indice): 3 episodi nel 2016-2024 (2018, 2020, 2022), il t da 3 non si raggiunge (come la 63); vicina a 35 e 112.
* **Rifugio azionario difensivo (XLP, XLU, XLV) al posto dei contanti nei ribassi**: nel 2022 i difensivi hanno perso poco ma i titoli di Stato e l'energia fanno la differenza; vicina a 28, 73 e 102; guadagno atteso circa 0,1.
* **Fattori e idee con modelli linguistici su testi della Fed**: gli eventi sono 8 l'anno (72 nel 2016-2024), il t da 3 è lontano, e un modello linguistico si proverebbe solo dopo la sua data di addestramento (periodo chiuso, una sola apertura): fuori dalle regole del metodo; probabilità 0,03.
* **Ricerca automatica di regole con anni nascosti**: già coperta da 29, 47 e 76 (direttore d'orchestra, 2.084 serie); non si riscrive.
* **Fondi senza storia prima del 2019 (DBMF, KMLM, CTA: tendenza a futures)**: 2016-2018 mancano nel periodo di sviluppo, quindi non ci sono anni da giudicare; si possono guardare solo nel periodo chiuso, che non si apre per un'idea sola. In coda: si riapre se si accetta uno sviluppo 2019-2024.
* **Idee già nel registro**: leva con stop sul conto (118), stop per operazione (121), miscela di serie (120), fondi a leva sui segnali promossi (121), tendenza sullo SPY con SSO e SPXL (108), fondi di fattore (65), rimbalzo con VIX (112), coppie (33, 99).
* **Giudizio del giro**: lo spazio dei segnali semplici sullo SPY è saturo (sei famiglie consecutive senza promozione); le due strade che il registro non ha ancora percorso sono i fondi a leva su più classi (123) e il giorno su titoli a volume anomalo con leva 4 (124); la CPPI (125) è la terza, più per completezza della richiesta «leva e stop». La proposta di valore più alta non è una prova: eseguire le aste sul conto vero.

## 21 dicembre 2026, sera: giro dello scout (prove 126 e 127 con regole; le altre scartate)
Stime nostre, non misure (guadagno atteso = punti l'anno sul conto sopra lo SPY se riesce × probabilità; soglia per scrivere le regole 0,3). Obiettivo del proprietario del 21/12: rendimento sul conto sopra lo SPY, anche con leva, stop o alternative; preferenza per idee che guadagnano quando la borsa scende. Cercato nel registro per autore, titolo e parola (Zarattini, Aziz, ORB, QQQ, TQQQ, gap, Antonacci, Keller, canarino, SKEW, ampiezza, lock-up, Russell, vigilia, scadenza opzioni, inversi, stagionalità).
Fonti del giro: studio (Zarattini e Aziz 2023, SSRN 4416622; Zarattini, Barbon e Aziz 2024, SSRN 4729284), critiche (riproduzione su cinque indici «lordo sì, netto zero», `mql5.com/en/blogs/post/776235`; `quantinsti.com`), video (due ricerche su youtube.com il 21 dicembre: titoli su ORB con filtro ATR e su fondi inversi nei ribassi; nessuno con regole complete e numeri verificabili, nessuna regola presa da lì). Dato controllato nei file locali: in `prova_124/dati/` **non** ci sono le barre al minuto di tutta la giornata (solo barre da 5 minuti e 4 minuti per titolo): per la 127 vanno scaricate.

| Prova | Idea (fonte) | Perché | Guadagno atteso (stima) | Regole |
|---|---|---|---|---|
| 126 | Rottura dei primi 5 minuti su un solo fondo (QQQ, SPY, TQQQ), una operazione al giorno, stop 10% ATR controllato sulle barre al minuto, leva 1-4 dentro la giornata (Zarattini e Aziz 2023, SSRN 4416622) | regola mai provata (la 89 è un'altra regola, la 37 e la 124 sono su azioni singole); lato corto naturale: guadagna anche nelle giornate che aprono male; costo minimo (spread di un centesimo); critica nota: netto zero con costi di indici | circa 1,5 (probabilità 0,10 che batta lo SPY sul conto con discesa non peggiore, circa 15 punti sopra) | `ricerca/prova_126/REGOLE.md` (6 varianti, 6 controlli, tre letture del minuto d'entrata) |
| 127 | «Stocks in Play» con entrata e stop sulle barre al minuto: la 124 senza la regola prudente delle barre da 5 minuti (Zarattini, Barbon e Aziz 2024) | la 124 perde già lordo con il 97% di operazioni allo stop; non si sa se è la regola o la lettura della barra; regola di fermata scritta (lettura ottimista sotto zero = stop) | circa 1,0 (probabilità 0,05, circa 20 punti) | `ricerca/prova_127/REGOLE.md` (6 varianti, controlli a campione di 250 giorni; scarico delle barre al minuto da fare) |

**Scartate o in coda (motivo)**
* **Allocazione difensiva con canarini (Keller e Keuning 2018, DAA; Antonacci, «dual momentum»)**: la 28 (102 varianti, anche con tendenza fra paesi, obbligazioni e oro) e la 40 hanno già il motivo; 2018 e 2022 negativi quasi ovunque; con leva il debito al 6,75% mangia il vantaggio; guadagno atteso circa 0,1.
* **Corto sul mercato con fondi inversi (SH, SQQQ) sotto la media**: già scritto il 20 dicembre (copre 28, 96, 108): i ritorni di fiamma cancellano il guadagno; il lato corto della 126 è la strada giusta per «guadagnare quando scende».
* **Gap dello SPY o QQQ da riempire (vendere il salto, comprare il crollo)**: l'idea esiste in pezzi (8, 20, 89 e la variante V6 della 126 usa il salto come filtro); non una prova a parte, probabilità 0,03.
* **Settimana della scadenza delle opzioni, scadenze del blocco, Russell**: già in coda (0,02-0,05; Russell a pagamento).
* **Fattori stagionali per titolo (Heston e Sadka 2008) e altri segnali del setaccio**: nei 212 della 46.
* **Volatilità del fine settimana (UVXY/SVXY per giorno)**: stesso segnale delle 34, 41, 58; probabilità 0,03.
* **Dati bloccati o a pagamento**: nessuna idea di questo giro richiede una spesa; restano a pagamento l'elenco del Russell 2000, le opzioni per titolo e le notizie datate prima del 2025. **Nessuna idea nuova richiede un dato bloccato.**
* **Giudizio del giro**: lo spazio dei segnali su SPY e sugli eventi è saturo (dodici prove di fila senza promozione, 108-125); le due idee nuove sono le sole a rendimento sopra lo SPY per costruzione (leva 4 dentro la giornata, lato corto) e sono le sole due strade intraday che il registro non ha ancora chiuso con le barre al minuto. Se la 126 ha il lordo sotto zero anche nella lettura ottimista, la 127 si ferma senza scaricare i controlli (scritto nelle regole).

## 22 dicembre 2026, mattina: giro dello scout (prove 128-133 con regole)
Stime nostre, non misure (guadagno atteso = punti l'anno sul conto sopra lo SPY se riesce × probabilità). Nessuna soglia di stima per scartare (regola del 7 dicembre: se il dato c'è, si prova). Cercato nel registro per autore, titolo e parola (insider, dirigenti, Seyhun, revisioni, AnalystRevision, SPAC, opzioni per titolo, UNG, USO). Nessun rendimento né segnale guardato: controllata solo la risposta dei dati.

**Tre fonti di dati nuove e gratuite, provate da questa macchina**: OpenInsider (acquisti dei dirigenti dal 2003, solo http; la prova 24 era ferma sulla SEC); DoltHub `post-no-preference/earnings` (stime degli analisti settimanali dal fine 2017; la 107 era ferma sul dato a pagamento); DoltHub `post-no-preference/options` (opzioni per titolo dal 2019; il 19-20 dicembre risultavano «solo a pagamento»). Non rispondono: SEC (403), EIA (403), iborrowdesk (403).

| Prova | Idea (fonte) | Perché | Guadagno atteso (stima) | Regole |
|---|---|---|---|---|
| 128 | Acquisti dei dirigenti, gamba sopra lo SPY o al suo posto (Lakonishok e Lee 2001; Cohen, Malloy e Pomorski 2012); prende il posto della 24 | dato mai usato; società piccole, dove il conto piccolo arriva | circa 0,9 (6 punti, probabilità 0,15) | `ricerca/prova_128/REGOLE.md` |
| 129 | Più SPY quando tanti dirigenti comprano insieme (Seyhun 1988, 1992) | evento raro e grande, compra dove altri sono costretti a vendere; lettura sul 2008 | circa 0,5 (3 punti, probabilità 0,15) | `ricerca/prova_129/REGOLE.md` |
| 130 | Revisioni delle stime degli analisti (Chan, Jegadeesh e Lakonishok 1996) | dato mai usato; reazione lenta; già nel blocco della 46 in altra forma | circa 0,4 (4 punti, probabilità 0,10) | `ricerca/prova_130/REGOLE.md` |
| 131 | SPAC sotto il valore del deposito (Gahng, Ritter e Zhang 2023) | pavimento sul prezzo: la sola del giro che può essere positiva ogni anno, 2022 compreso; da sola difficilmente batte lo SPY | circa 0,4 (2-3 punti, probabilità 0,15) | `ricerca/prova_131/REGOLE.md` |
| 132 | Opzioni di ogni azione (Xing, Zhang e Zhao 2010; Cremers e Weinbaum 2010) | dato mai usato; solo 2019-2024 | circa 0,35 (5 punti, probabilità 0,07) | `ricerca/prova_132/REGOLE.md` |
| 133 | Fondo a 12 scadenze contro fondo a una scadenza, gas e petrolio (Erb e Harvey 2006; Mou 2011) | non dipende dalla borsa; la curva senza i futures; UNL sottile | circa 0,2 (2 punti, probabilità 0,10) | `ricerca/prova_133/REGOLE.md` |

**Scartate o in coda (motivo)**
* **Notizie datate (archivio FNSPID su Hugging Face, non provato)**: esiste forse la storia 2009-2023 delle notizie per titolo; prima va controllata copertura e data vera. In coda.
* **Vendita allo scoperto delle piccole azioni esplose in un giorno** (forum): il prestito su Alpaca quasi non c'è (prove 021, 109); senza il dato storico di prestabilità (iborrowdesk 403) non si giudica.
* **Curva dei futures sulla volatilità (corto VXX, lungo VIXM)**: stesso segnale di 34, 41 e 58. In coda.
* **Offerte di riacquisto con precedenza ai piccoli lotti** (forum): l'elenco sta nei documenti SEC, bloccati.
* Video (tre ricerche su youtube.com il 22 dicembre: SPAC, acquisti dei dirigenti, revisioni delle stime): nessuna regola completa di entrata e uscita, nessuna regola presa da lì (per esempio `youtube.com/watch?v=ltYQnEgPnq4`, SPAC; `youtube.com/watch?v=GcoTiTBrYMY`, «Following the Insiders»).

## 22 dicembre 2026, metà giornata: giro dello scout (prove 134-139 con regole)
Stime nostre, non misure (guadagno atteso = punti l'anno sul conto sopra lo SPY se riesce × probabilità). Cercato in registro, leve ed elenco per autore, titolo e parola (Wilcox, massimo, stop mobile, Savor, annunci, vendite fiscali, gennaio, oro di notte, blocco, FNSPID, Tetlock). Nessun rendimento né segnale guardato. Dati controllati: date dei comunicati da ALFRED rispondono; FNSPID risponde (date quasi sempre senza ora). Video (due ricerche su youtube.com: trend sui nuovi massimi, oro di notte; una sulle vendite fiscali): nessuna regola completa, nessuna regola presa da lì (per esempio `youtube.com/watch?v=kpEH5bD1h4Q`, `youtube.com/watch?v=AofDVmSjQjY`).

| Prova | Idea (fonte) | Guadagno atteso (stima) | Regole |
|---|---|---|---|
| 134 | Tendenza azione per azione con stop che sale (Wilcox e Crittenden 2005; Zarattini, Pagani, Wilcox 2025); nei ribassi il conto si svuota da solo | circa 0,7 (5 punti, probabilità 0,14) | `ricerca/prova_134/REGOLE.md` |
| 135 | Leva solo nei giorni di prezzi, lavoro e banca centrale (Savor e Wilson 2013) | circa 0,6 (3 punti, probabilità 0,20) | `ricerca/prova_135/REGOLE.md` |
| 136 | Rimbalzo di gennaio dei venduti per le tasse, azioni piccole e fondi chiusi (Starks, Yong, Zheng 2006); la finestra 2026 parte il 24/12 | circa 0,4 (2,5 punti, probabilità 0,15) | `ricerca/prova_136/REGOLE.md` |
| 137 | Oro di notte, anche sopra lo SPY (Blose e altri 2018); l'oro aiuta nei ribassi | circa 0,25 (2,5 punti, probabilità 0,10; i costi sono il punto debole) | `ricerca/prova_137/REGOLE.md` |
| 138 | Corto alla fine del blocco a 180 giorni (Field e Hanka 2001) | circa 0,15 (2 punti, probabilità 0,08; prestito difficile) | `ricerca/prova_138/REGOLE.md` |
| 139 | Notizie vecchie contro nuove (Tetlock 2011; Chan 2003), archivio FNSPID, con controllo dell'archivio come primo passo | circa 0,15 (4 punti, probabilità 0,04; niente periodo chiuso) | `ricerca/prova_139/REGOLE.md` |

**Scartate o in coda (motivo)**
* **Curva dei futures sulla volatilità**: nessun perché nuovo rispetto a 34, 41 e 58. In coda.
* **SPY a leva dentro il fondo più oro fisso** (Asness 1996): vicina a 95 e 61, scommessa sull'oro già visto salire; resta solo come confronto V6 della 137.
* **Reti e alberi sui prezzi** (Krauss e altri 2017): già 29 e 93 (negative anche senza costi).
* **Settimana della scadenza delle opzioni**: già fra le famiglie della 20.
* **Chiusa il 22 dicembre 2026: rotazione fra fondi a leva dei forum (142)**. 66,7% l'anno negli anni in cui è stata tarata, 10,1% contro 11,1% dello SPY nel 2025-2026 con discesa quasi doppia. Con la 121 e la 123 è la terza regola a leva che nel 2025-2026 non batte lo SPY a parità di rischio.
* **Chiusa il 22 dicembre 2026: accordi di acquisto per contanti (66, 70, 77, 144)**. Con la copertura dei simboli finalmente sufficiente rendono 4,2% l'anno da soli, troppo poco per battere lo SPY anche accanto alla leva.
* **Chiusa il 22 dicembre 2026: ultima mezz'ora con la gamma delle opzioni (145)**. Il vantaggio c'è solo negli anni in cui il dato non è dimostrato.
* **Chiusa il 22 dicembre 2026: attivisti nei fondi chiusi (148)**. Il rendimento viene dalle azioni e obbligazioni dentro i fondi, non dall'attivista.
* **Chiusa il 22 dicembre 2026: elettricità e gas come spia (150)**. Segnale pubblicato nel 2014, al contrario nel 2016-2024.
* **Chiusa il 22 dicembre 2026: biotecnologie sotto la cassa (149)**. Rende più dello SPY con una discesa del 51%, e meno dello SPY proprio negli anni con più casi.
* **Chiusa il 22 dicembre 2026: crolli d'apertura con e senza notizia (151, 152, dal video del proprietario)**. La notizia separa davvero chi continua a scendere, ma il guadagno sta in vendite non eseguibili e in pochi giorni. Idea da valutare allo scout: lo stesso segnale tenuto più giorni, dove il costo d'ingresso pesa meno (vicine 22 e 100, da controllare).
* **23 dicembre 2026: titoli di Stato di fine mese sopra lo SPY (153), nel paper**. Circa +1,2 punti l'anno con i costi veri nel 2016-2024, +0,2-0,4 nel 2025-2026. Lezione: aggiungere sopra lo SPY una fonte slegata rispetta la regola del proprietario più facilmente che sostituirlo; una fonte sola è troppo piccola, servono più fonti simili.
* **Chiusa il 23 dicembre 2026: contro chi insegue i fondi (154)**. Riscatti contro creazioni 1,8 punti l'anno senza spese, corti e giro mensile ne costano 5. Lezione: una coppia lunghi e corti su fondi quotati deve rendere almeno 5 punti l'anno prima delle spese per valere la pena.
* **Chiusa il 23 dicembre 2026: quanto si specula con i fondi a leva (155)**. +0,87 punti l'anno (+0,37 dal 2019) che dipendono da due mesi e da una soglia precisa. Lezione: spostare la quota dello SPY con un segnale mensile raro dà pochi casi e non si distingue dal caso; meglio aggiungere sopra lo SPY una fonte slegata.
* **Chiusa il 23 dicembre 2026: fondi obbligazionari a sconto (156)**. Lo sconto rientra per due terzi prima che si possa comprare (il valore della quota esce la sera, l'ordine parte il giorno dopo): 0,04% a operazione contro 0,14% di spese. Lezione: uno scarto noto solo la sera va scelto se dura più giorni; prima di scrivere le regole stimare quanto ne resta il giorno dopo.
* **Chiusa il 23 dicembre 2026: fine mese in altre obbligazioni (158)**. Lo stesso effetto della 153 c'è anche nelle obbligazioni societarie e nei privilegiati (lordo +0,86 punti l'anno oltre i titoli di Stato), ma con le spese non rende più della 153 e usa gli stessi giorni. Lezione: alla 153 vanno affiancate fonti che usano **altri giorni** del mese, non altri titoli negli stessi giorni.
* **Chiusa il 23 dicembre 2026: cambi di indice (67, 78, 157)**. Entrate e uscite di S&P 500, 400 e 600 provate tutte: dopo l'annuncio non resta niente da prendere (entrate −0,38% netto a evento). Famiglia chiusa, si riapre solo con un perché nuovo.
* **Chiusa il 23 dicembre 2026: giorno del pagamento del dividendo (159)**. Dal 2020 resta 0,025% a operazione contro 0,14% di spese. Lezione, la quinta volta in due giorni (154, 156, 157, 158, 159): gli effetti pubblicati di poche decine di punti base, con entrata e uscita in un giorno, non pagano le spese di un conto normale. Prima di scrivere regole nuove: guadagno lordo per operazione atteso almeno 3 volte le spese.
* **APERTA, la più forte trovata (24 dicembre 2026): la notte fra azioni con il modello (175, 176)**. 25 comprate e 25 vendute allo scoperto fra 1.500, asta di chiusura → asta d'apertura: 32,8% l'anno oltre gli interessi nel 2018-2024 e 29,8% nel 2025-2026 a leva 1, nove anni su nove in guadagno, revisore PASS sui numeri. Conto finale con 10.000 $ (elenchi completi, 0,01% di scarto per lato): 30,4% e 20,5% l'anno contro 13,5% e 11,9% dello SPY. **Cosa decide adesso: l'esecuzione vera alle aste** (0,06% di scarto per lato azzera tutto).
  Leve accanto, in ordine: ordini d'asta di prova; riaddestrare a inizio gennaio; niente altri ritocchi.
* **Lezioni del 24 dicembre (18 prove, 160-178)**: (1) i giorni in guadagno si comprano: opzioni vendute e prese di profitto strette danno l'80-92% di giorni buoni e perdono; (2) gli indicatori da manuale dentro la giornata, anche tutti insieme in un modello, non pagano le spese (166); (3) all'asta non si paga lo scarto: lì gli effetti piccoli diventano guadagno, ma servono i prezzi ufficiali
  delle aste, che Alpaca dà gratis (`ricerca/scarica_aste.py`); (4) un effetto scoperto va confermato su altri titoli, non solo su altri anni; (5) regolarità e guadagno stanno su una riga sola: con un quinto del conto 60-65 giorni buoni su 100 e 9 mesi su 10, 10% l'anno; con tutto il conto 55-61 giorni, 30-40% l'anno (`ricerca/prova_163/RISULTATI.md`, parte D).
* **Chiuse il 24 dicembre 2026**: opzioni sullo SPY a zero e un giorno (160, 161), stop e prese in giornata (164), indicatori in giornata (166), ordini limite all'apertura (168), giorno fra azioni (173, 177), pesi diversi dai pesi uguali (178).

## 24 dicembre 2026, giro delle 11:43: idee dello scout (prova 179 con regole; le altre scartate)
Soglie per scrivere le regole: guadagno lordo a operazione almeno 3 volte le spese, punti l'anno per probabilità sopra 0,3 (stime, non misure).
* **179, lunedì e venerdì fra azioni agitate e calme, di giorno** (Birru 2018, dati 1963-2013): stima 5 punti l'anno sopra lo SPY, probabilità 0,15 (0,75). Usa i dati della 176, non il suo capitale di notte. **Esito: non passa** (−1,4% l'anno, lordo già negativo: l'effetto dello studio non c'è più dopo il 2013).
* **Scartate**: stesso mese dell'anno su paesi, materie prime e settori (già nella 28 e nella 46); titoli esteri quotati in America contro il prezzo di casa (rimbalzo breve, lordo stimato sotto 3 volte le spese); appalti pubblici e spese di pressione politica (pochi decimi, o solo al rialzo);
  curva dei futures sulla volatilità (stesso segnale di 34, 41, 58); fondi e obbligazioni a scadenza sotto il rimborso (rendono meno del debito al 6,75%); coppie di fondi a leva su una sola azione e fondi ad alte cedole da opzioni (dati solo dal 2022, prestito passato non disponibile gratis);
  vigilia di festa (stessa famiglia della 179, pochi giorni). Video: due ricerche, nessuna regola completa.

## 24 dicembre 2026, giro delle 14:43
* **180, SPY intero più la notte (176)**: misura, non passa: nel 2025-2026 scende del 20,6% contro il 18,8% dello SPY. La notte da sola a leva 1,5 rende di più e scende meno: lo SPY accanto non serve.
* **181, il modello della notte su 5 giorni**: lo scout lo stima sotto le soglie (gli studi sulle azioni grandi, al netto, trovano poco: Avramov e altri 2023, Blitz e altri 2023), ma i dati ci sono e si calcola (7 dicembre: nessuna idea scartata con una stima). Le revisioni degli analisti, che aiuterebbero, non sono gratis. **Esito: non passa** (lordo 0,06% l'anno, netto −2,6%): il guadagno del modello sta solo fra la chiusura e l'apertura dopo.

## 24 dicembre 2026, sera: domanda del proprietario sullo stop di notte
* **182, stop di notte sulla 176**: dal 6/12/2026 si scambia di notte e fuori orario si può uscire da anni, ma lo stop peggiora: 17,9% l'anno contro 30,4%, stessa discesa. Quando scatta si esce in media a −6,5%, aspettando l'apertura sarebbe −5,2%: di notte le cadute in parte rientrano.
* **183, presa di profitto al 3% con ordine limite**: nella 182 lasciava uguale il guadagno e alzava i giorni buoni da 58 a 62 su 100. **Esito: bocciata dal revisore**: molte uscite erano su scambi fuori borsa arrivati in ritardo; con i soli scambi di borsa 22,0% l'anno contro 30,4%, 4-5 giorni buoni in più su 100. Il 2025-2026 resta chiuso.

## 25 dicembre 2026, giro delle 7:43: quali dati mancano al modello della notte
* **184, la 176 con le notizie della SEC note alle 15:30** (risultati attesi stanotte, comunicati di oggi, emissioni di azioni), settore e titoli gemelli, vendite allo scoperto del giorno prima: stima dello scout +3 punti l'anno, probabilità 0,30. Fonti: Frazzini e Lamont 2007, Boudoukh e altri 2019; contro: Lou, Polk e Skouras. **Esito: non passa di misura**: +3,15 punti l'anno (stima +3) e discesa −5,7% contro −8,6%, ma t della differenza 1,45 contro 2 e probabilità 0,75 contro 0,80. Il calendario dei risultati non è il punto debole: con la data vera (non usabile) fa 33,1%.
* **Dati che non si trovano gratis**: squilibri annunciati dell'asta di chiusura, storia del prestito difficile, calendario dei risultati e opzioni per titolo salvati al loro giorno prima di aprile 2021.
* **Rinviate**: futures e borse estere (uguali per tutti i titoli: servirebbe la sensibilità di ciascuno); scadenze delle opzioni (senza opzioni per titolo non distinguono); entrate e uscite dagli indici (famiglia chiusa: 67, 78, 157).

## 25 dicembre 2026, giro delle 11:43
* **185, più SPY nei giorni ricchi di dividendi** (Hartzmark e Solomon, *American Economic Review* 2025): +1,5 punti l'anno, probabilità 0,15. La data di pagamento gratis c'è solo dal 2020: quattro anni e mezzo di sviluppo. **Esito: non passa**: +2 punti l'anno, tutti nel 2020-2022; nel 2024 perde 11 punti. L'effetto cala dopo la diffusione dello studio (versione di lavoro del 2022).
* **186, titoli legati all'inflazione quando la rivalutazione è già nota**: misura; sopra uno SPY intero il debito (3,4 punti l'anno) costa più di quanto la coppia può dare. **Esito: l'effetto non c'è** (−0,56% l'anno): la rivalutazione nota è già nel prezzo.
* **70 bis e 72 bis riaperte**: il simbolo di allora si legge nei moduli degli amministratori (3/4/5), 90% degli accordi e 89% degli scorpori contro il 41% di prima. Stime +2 punti (0,12) e +1,5 punti (0,10). **Esito: non passano**: accordi 12,5% l'anno contro 14,4% (ogni accordo rende circa il 5,4% l'anno, meno del debito al 6,75%), scorpori 14,0% contro 14,6% con discesa peggiore. **Famiglia degli accordi chiusa** (66, 70, 77): una lettura più pulita dell'offerta non basta, il guadagno resta intorno al costo del debito; si riapre solo se il debito scende sotto il 4%. Lezione: sopra uno SPY intero una fonte deve rendere almeno il 10% l'anno sul capitale che usa.
* **Senza dati**: momento fra società simili secondo il testo dei bilanci (Hoberg e Phillips): il legame col simbolo è a pagamento; rifarlo dai bilanci è possibile, insieme alla 25. **Già dentro altre prove**: offerte di scambio (143), attivisti (27), rimbalzo dopo l'asta di chiusura (176). Video: due ricerche, nessuna regola completa.

## 25 dicembre 2026, giro delle 14:43: i testi dei bilanci annuali, dato mai usato
* **25 bis, «prezzi pigri»**: 500 titoli al posto dello SPY senza chi ha riscritto di più i rischi, niente debito: +0,7 punti l'anno, probabilità 0,07 (in buona parte una misura; nessuno studio rivisto dopo il 2015). **Esito: non passa**: 15,1% l'anno contro 14,7% dello SPY con discesa peggiore; togliere chi riscrive i rischi **toglie** 0,7 punti rispetto alla stessa cesta intera (positivo 4 anni su 9). Col testo intero +0,6 punti, non distinguibili dal caso. Famiglia dei bilanci riscritti chiusa per i titoli grandi. Lezione: la cesta pesata per scambi rende circa 1 punto più dello SPY da sola, ma con più discesa.
* **187, gemelli di testo** (Hoberg e Phillips 2016 e 2018) come dati in più nel modello della notte: +1,5 punti, probabilità 0,12; tre versioni mensili accanto (0,15). I testi (25.246 bilanci in conteggi di parole, `ricerca/scarica_bilanci.py`) restano in casa per altre idee.
* Altre idee: nessuna con un perché abbastanza forte. Video: due ricerche, nessuna regola completa.
* **187 fermata ai controlli** (nessun rendimento guardato): due titoli su tre senza gemelli, e la prima estrazione dei testi prendeva i rimandi per titoli. Estrazione rifatta (`ricerca/estrai_voci.py`: 50 bilanci mai visti su 50 letti giusti). **187 bis**: i 20 gemelli più simili di qualunque settore, probabilità 0,10. I testi ripuliti ora restano in casa (`dati/bilanci_testi`). **Esito: non passa**: aggiungerli alla 176 toglie 5 punti l'anno, come quattro colonne a caso; da soli, a mese, restano sotto lo SPY. Famiglia dei testi dei bilanci chiusa (25 bis, 187 bis). Lezione: ogni colonna in più nel modello della notte costa; prima di aggiungerne un'altra si guarda quanto toglie una colonna a caso.

## 25 dicembre 2026, giro delle 20:43: la strategia della notte senza le aste
* **188**: lo stesso modello della 176 allenato sul giorno intero, comprando e vendendo solo negli ultimi minuti prima della chiusura, dove lo scarto è 0,044% invece dello 0,11-0,36% del mattino. Serve perché la 176 ha bisogno delle aste, che il demo non ha e che con soldi veri stanno in un piano a pagamento. Stima 10% l'anno, probabilità 0,12. **Esito: non passa**: −9,1% l'anno. Prima delle spese il segnale sul giorno intero vale circa 4% l'anno, le spese circa 14 punti; la notte dei comprati (+10,8 punti) è restituita dalla notte dei venduti (−9,8). Tenere 3 o 5 sedute dimezza gli scambi ma lascia un guadagno prima delle spese del 3%. **Il vantaggio della 176 sta solo fra l'asta di chiusura e quella di apertura**: senza aste non c'è un'altra forma da provare.
* Scout non chiamato: tre giri già fatti oggi e una prova pronta con un perché misurato.

## 26 dicembre 2026, giro delle 7:43: scout (due prove con regole, tutte e due deboli)
* **190, dopo il collocamento di un grande socio**: si compra quando un socio (non la società) vende un blocco tramite banche, si tiene 10 sedute al posto di una parte dello SPY, niente debito né corti. Stima +4 punti l'anno, probabilità 0,15 (Hudson, Jensen e Pugh 1993, visto solo il riassunto; Corwin 2003 a memoria).
* **191, salita dei farmaceutici prima della decisione dell'agenzia dei farmaci**: 30 sedute prima, si vende due sedute prima dell'esito, coperti col fondo XBI. Dato mai usato (date nei comunicati alla SEC). Stima +3 punti, probabilità 0,10; fonti deboli e discordi. **Esito: fermata due volte ai controlli dei dati** (191: nome del farmaco sbagliato 13 volte su 50; 191 bis senza il nome: i rinvii uniti erano giusti 21 volte su 25, chiesto 90%). Nessun rendimento calcolato, famiglia chiusa finché non c'è un elenco pulito delle date (a pagamento; prezzo non cercato).
* **In coda, i dati ci sono**: fondo che vende volatilità (SVXY) al posto di parte dello SPY a pari rischio (+2 punti, 0,08; Dew-Becker e Giglio 2025, https://www.chicagofed.org/publications/working-papers/2025/2025-17: il premio è quasi sparito); annuncio di frazionamento delle azioni (+1, 0,08; serve la data dell'annuncio dai documenti SEC); obbligazioni appena declassate, fondo ANGL contro HYG (2-3% sul capitale usato, sotto il 10% che serve).
* **In coda, storia corta o dato da verificare**: ultima ora dei titoli con grandi fondi a leva su una sola azione (fondi quasi solo dal 2022); riapertura dopo una sospensione per crollo (storia delle sospensioni); corto sulle società fuse con una società veicolo (prestito quasi mai disponibile, dato storico assente).
* Video: due ricerche, nessuna regola completa.
* **189 (misura)**: quanto dipende dal caso la 176 V2; serve prima di decidere un conto con le aste e per il riaddestramento di gennaio. **Esito**: il sorteggio conta poco (29,0-30,6% l'anno), gli anni contano molto (senza 2020 e 2021 15,9% contro 9,9% dello SPY; sotto lo SPY nel 2019 e nel 2023). **Idea che ne nasce**: la notte rende quando la borsa si agita; sapere prima quanto vale stanotte (e tenere SPY nelle notti povere) è la leva da misurare, con regole scritte prima; la 180 ha già provato la forma «notte sopra lo SPY».

## 26 dicembre 2026, tarda mattina: quattro esiti e le spese vere della notte
* **190 bis, dopo il collocamento di un grande socio: non passa.** Il titolo non recupera: −0,32% ± 0,29% in 10 sedute rispetto allo SPY, prima delle spese. Famiglia chiusa.
* **192, notte solo quando la borsa è agitata: non passa.** Anche nelle giornate calme (VIX sotto 15,7) la notte rende più dello SPY, prima della commissione (0,065% contro 0,047% a notte): spegnerla toglie guadagno. Nel 2025-2026 il legame con l'agitazione non c'è più. Non si provano altri interruttori su questo dato.
* **193, le spese vere: il risultato più importante del giorno.** Con 0,4 centesimi per azione la strategia della notte scende da 31,5% a 19,3% l'anno (2018-2024) e da 22,9% a 12,4% (2025-2026); senza il 2020 e il 2021 rende meno dello SPY.
* **194, scelta al netto della commissione: non passa.** La commissione si dimezza ma il guadagno lordo scende quasi di altrettanto; migliora solo la discesa.
* **Cosa cambia per la ricerca**: ogni prova che compra e vende spesso conta da subito la commissione **per azione** quando usa le aste, oltre allo scarto in percentuale. Il guadagno cercato deve stare in titoli cari o in posizioni tenute più di una notte.

## 26 dicembre 2026, giro delle 11:43: scout (posizioni tenute più di una notte)
* **195, prima dei conti nel trimestre forte**: comprare circa 10 sedute chi in quel trimestre guadagna di solito di più, al posto di una parte dello SPY (Chang, Hartzmark, Solomon e Soltes 2017, https://papers.ssrn.com/abstract=2460166). Stima +3 punti l'anno, probabilità 0,12. **Esito: non passa** (17,1% contro 14,6% l'anno nel 2017-2024, discesa −38,3% contro −33,8%). Un filo di effetto c'è: +0,31 ± 0,17 punti a operazione prima delle spese, e la soglia più alta (il 10% più stagionale) fa +0,47 ± 0,19; troppo poco per battere lo SPY con la stessa discesa, e il di più viene tutto dal 2024. Non si riprova con la soglia più alta: sarebbe sceglierla dopo aver visto.
* **196, un modello ad alberi a un mese con tutti i dati insieme** (prezzi, conti, amministratori, vendite allo scoperto; Gu, Kelly e Xiu 2020, https://doi.org/10.1093/rfs/hhaa009; contro: Blitz e altri 2023, dopo il 2004 il netto a un mese è vicino a zero). Stima +3 punti, probabilità 0,08. **Esito: non passa** (10,6% contro 14,5% l'anno nel 2020-2024; la scelta a caso fa meglio 135 volte su 200; correlazione fra previsione e mese dopo circa zero, da −0,031 a 0,047). **Lezione**: a un mese, sui titoli scambiati, i dati pubblici non bastano nemmeno tutti insieme. Il modello che funziona è solo quello di una notte: lì paga chi ha fretta, non chi sa meno.
* **In coda**: amministratori che comprano fuori dalla loro abitudine (+2, 0,07; la 128 sullo stesso dato è andata molto male); corto sui titoli con molte consegne mancate (manca il prestito); interesse allo scoperto per titolo (storia gratis da verificare); segnali dalle opzioni (132, dati buoni solo dal 2021).
* Video: due ricerche, nessuna regola completa.

## 26 dicembre 2026, giro delle 14:43: la notte con le spese vere
* **197, 10 titoli per lato invece di 25**: la commissione è una quota fissa del capitale girato, quindi conta il guadagno per posizione. Dopo le spese 37,7% l'anno nel 2018-2024 e 23,7% nel 2025-2026 (SPY 13,5% e 11,9%), discesa −12,4% e −16,2%. Sul filo della sua lettura e su periodi già visti: solo misura in avanti (`paper/LETTURA_NOTTE.md`). Punto debole: i titoli venduti più difficili da prestare.
* **198, il piano gratuito**: entrare alle 15:58 costa solo 0,03%; uscire alle quotazioni del mattino 0,35% e fa perdere tutto. Se invece gli ordini in coda si eseguono al prezzo ufficiale d'apertura bastano 10.000 $ e nessuna commissione. Lo può dire solo Alpaca.
* Scout non chiamato: due giri già fatti oggi, e la leva più grande era qui.

## 26 dicembre 2026, giro delle 20:43: uscire senza aste
* **199 e 199 bis, uscita del mattino con ordine limite al prezzo d'apertura: non passano** (−11,9% e −23,1% l'anno). Il guadagno della notte sta nel prezzo dell'asta d'apertura e in un'ora se ne va più di metà (0,12% su 0,197%). Con questa sono chiuse tutte le uscite diverse dall'asta: a mercato (122, 198), con limite (199 bis), a sera (188), di notte (182, 183).
* **Idea che ne nasce, da valutare con regole scritte prima**: se dopo l'asta il prezzo va nel verso opposto alla notte, il guadagno di chi entra all'asta d'apertura nel verso contrario è piccolo (0,12% in un'ora) e costa due esecuzioni: con le spese misurate (0,10% alle 10:30 più la commissione) non resta niente. Non si prova da sola (vicine: 173, 177).
* Scout non chiamato: due giri già fatti oggi.

## 27 dicembre 2026, giro delle 7:43: scout (privilegiati e obbligazioni da 25 $, famiglia nuova)
* **200, comprare a fine mese da chi è costretto a vendere**: ordini limite in asta l'ultima seduta del mese sui privilegiati meno scambiati, quando il fondo che li replica (PFF) vende a ogni prezzo. Stima +1 punto l'anno, probabilità 0,15; fonti: solo note di operatori. **Esito: non misurabile** (26 ordini eseguiti in 8 anni). La spinta del fondo si vede nelle quantità in asta (18.221 contro 200 di un giorno normale), ma quasi mai schiaccia il prezzo del 2% sui titoli più piccoli; ordinare tutti i titoli (683 eseguiti) chiederebbe ordini in attesa per circa 150.000 $.
* **201, privilegiato caduto mentre la sua società sta ferma**: si compra il giorno dopo, 10 sedute, sopra uno SPY intero. Stima +2 punti, probabilità 0,12 (Da, Liu e Schaumburg 2014, sulle azioni). **Esito: non passa** (6,4% contro 14,7% l'anno). Il rimbalzo prima delle spese è +0,08% a operazione e comprare o vendere un privilegiato a mercato costa lo 0,68% per lato. **Lezione**: nei titoli sottili lo scarto è più grande di quasi ogni effetto; si guadagna solo aspettando con ordini propri, e un conto piccolo non ha abbastanza ordini in attesa.
* **In coda**: Bitcoin col fondo a pronti contro il fondo a scadenze (storia corta, resa sotto il 10% che serve); vendite di dicembre sui privilegiati (8 casi soli); fondi chiusi dopo un aumento di capitale (nessuna prova di recupero, date da estrarre); titoli nella lista delle consegne mancate prima del riacquisto obbligatorio (perché debole). Scartata perché già fatta: gennaio dei fondi chiusi comunali (versione 5 della 136).
* **202 (misura)**: su Interactive Brokers la notte con 10 titoli per lato regge solo da circa 50.000 $ (`ricerca/prova_202/RISULTATI.md`).


## 27 dicembre 2026, secondo giro dello scout: nessuna regola nuova dallo scout
Cercato fra fondi quotati grandi con pochi ordini e protezioni a basso costo: nessuna idea arriva a una probabilità di passare di 0,10 (stime, non misure; nessun rendimento calcolato).
In ordine, se si riapre:
1. Fondo che vende volatilità (SVXY) al posto di parte dello SPY a pari rischio, già in coda: +2 punti, 0,08 (Dew-Becker e Giglio 2025: il premio è quasi sparito).
2. Titoli di Stato oppure oro sopra lo SPY, scelti dal segno del legame recente fra azioni e obbligazioni (**provata lo stesso, 204: non passa**, 9,6% contro 10,6% l'anno nel 2006-2024; con un debito meno caro farebbe 11,2%): +1,5 punti, 0,06; il debito al 6,75% mangia quasi tutto (https://www.imf.org/en/blogs/articles/2026/02/18/stock-bond-diversification-offers-less-protection-from-market-selloffs).
3. Ribilancio annuale di gennaio degli indici di materie prime, fondi su una sola materia: meno di 1 punto, 0,04; lo studio trovato non vede effetto sui prezzi (Yan, Irwin e Sanders 2016, https://farmdoc.illinois.edu/assets/meetings/nccc134/conf_2016/pdf/Yan_Irwin_Sanders_NCCC-134_2016.pdf; visto solo il riassunto).
4. Ribilanciamento di fine mese fra SPY e TLT: già fatto (45, 146), non si ripropone.
5. Protezioni con opzioni (put, collare) e fondi di tendenza: già dentro 50, 61, 73, 141; la nota di Goldman Sachs di gennaio 2026 dice che una protezione senza guadagno proprio aggiunge poco (https://am.gs.com/en-us/institutions/insights/article/2026/finding-true-value-tail-risk-hedging).
Video: due ricerche su youtube.com, nessuna regola completa.

## 27 dicembre 2026, prova 203: scegliere le strategie solo dal passato
* **Non passa** (2,9% contro 17,1% l'anno, 2019-2024). Le classifiche non sono rumore puro: chi era in alto resta in alto più del caso (legame sui posti fra passato e anno dopo 0,62, 0,48, 0,61, 0,12, 0,62, 0,63), e le 10 scelte ogni gennaio hanno battuto tutte le 200 miscele a caso. Ma sono strategie che rischiano poco: per farle rendere quanto lo SPY servirebbe una leva molto sopra 2, e il debito al 6,75% ne mangia il guadagno.
* **Lezione che chiude una strada**: con un debito al 6,75% «tante fonti piccole messe insieme» non può battere lo SPY, qualunque sia la scelta. Restano due direzioni: fonti con un guadagno grande sul capitale che usano (la notte alle aste) o una leva che costi meno (futures piccoli sull'indice, fondi con la leva dentro), che oggi Alpaca non offre per i futures.

## 27 dicembre 2026, giro delle 14:43: una leva che costa meno
* **205 (misura)**: nelle tre parti del demo che comprano lo SPY a leva 2, il fondo SSO al posto del debito al 6,75% rende 2,1-3,6 punti l'anno in più nel 2016-2024 e 0,7-1,0 nel 2025-2026, con discesa minore. **Corretta il 28/12**: vale per una strategia da sola; nel demo il debito si compensa fra le parti e SSO rende meno (13,3% contro 15,4% nel 2025-2026). Proposta ritirata.
* Scout non chiamato: due giri già fatti oggi, il secondo senza idee.

## 28 dicembre 2026, giro delle 7:43: scout (eventi societari rari e grossi)
* **206, le azioni buttate fuori dagli indici S&P tenute un anno**: i fondi che copiano l'indice vendono per obbligo. 410 eventi 2016-2024. Stima +1,5 punti, probabilità 0,08 (Arnott e Henslee 2024, https://www.advisorperspectives.com/commentaries/2024/08/13/nixed-upside-getting-dumped ; contro, dagli stessi autori: negli ultimi dieci anni non hanno battuto l'S&P 500). **Esito: non passa** (12,1% contro 14,7% l'anno, discesa −62,6%; un titolo a caso della stessa taglia fa uguale). La vendita obbligata dei fondi non lascia un guadagno a chi compra dopo.
* **207, le società appena uscite dal fallimento**: le azioni nuove vanno ai creditori, che vendono in fretta. 106 uscite, 40-70 operabili. Stima +2 punti, probabilità 0,07 (Eberhart, Altman e Aggarwal 1999; contro: Jiang, Wang e Yang, sparito dopo il 2010). **Esito: non misurabile** (20 operazioni in 9 anni). La maggior parte delle società uscite dal fallimento non si quota o si scambia fuori borsa.
* **In coda**: annuncio di frazionamento (serve la data dell'annuncio); attivisti sulle società piccole; avvio o taglio del dividendo (vicina a 87 e 46); cambio dell'amministratore delegato (va letto il testo). Cambio del revisore, conti in ritardo e svalutazioni: già nella 27.

## 28 dicembre 2026: scout, prove dalla 209
* **209, comprare all'annuncio di un frazionamento e tenere un anno**: 123 frazionamenti operabili 2016-2024 nei file in casa; data dell'annuncio trovata nei testi SEC in 28 casi su 30. Stima +2 punti, probabilità 0,08. Regole in `ricerca/prova_209/REGOLE.md`. **Esito: non passa, 0 su 6**: +0,9 punti l'anno ma discesa −41,9%; è tendenza e pochi nomi (TREX, MSTR, CPRT), non il frazionamento.
* **Dato nuovo utile**: la ricerca nel testo dei depositi SEC (`efts.sec.gov`) risponde e dà la data di qualunque annuncio scritto in un 8-K.
* **Scartate**: attivisti sulle società piccole (nella 27 i 13D perdono dopo il deposito; il salto è prima); avvio e taglio del dividendo (già nella 46, niente); cambio dell'amministratore delegato (nessuna direzione chiara); Bitcoin a pronti contro scadenze (solo il 2024 nel periodo di sviluppo); biotecnologie sotto la cassa (già 149); fine del silenzio (114) e vendite fiscali di gennaio (136) già fatte; casse di risparmio che diventano società quotate (banche piccole, difficile battere lo SPY 2016-2024: non provata, non contata).

## 28 dicembre 2026, giro delle 14:43: gli scambi con lo sconto (210 e 211)
* **La cosa con il perché più solido trovata finora**: quando una grande società stacca una controllata offre circa 107 $ di azioni per 100, e chi ha meno di 100 azioni non viene tagliato. 17 offerte dal 2006 al 2024: +9,5% in media oltre lo SPY in circa 13 sedute, 14 volte su 17 (`ricerca/prova_210/RISULTATI.md`). Sei offerte del 2016-2024 rifatte a mano dalla sessione con i prezzi di Alpaca: coincidono.
* **La 210 non passa** (discesa del marzo 2020, probabilità 0,71). Sopra il gruppo del demo (211) 24,4% l'anno con −32,3%, ma vendendo uno o due giorni dopo la consegna la discesa supera quella dello SPY (−34,3% e −37,5%): obiettivo non rispettato con sicurezza.
* **Limiti**: circa 1,4 offerte l'anno; vale solo per conti piccoli; serve un conto vero (sul demo le adesioni non esistono); 100 $ per adesione su Alpaca. Il guadagno a offerta secondo il revisore: +6,5% dal contratto (t 12), +3,2% dal prezzo dopo (non distinguibile dal caso), −1,7% di spese; stima prudente per il futuro circa +5% netto. **Dubbio che decide tutto**: nessun prospetto vieta né permette per iscritto l'adesione a chi vive in Svizzera; 5 su 17 limitano chi vive nell'Unione Europea.
* **Sentinella** in `paper/offerte.py`: da oggi ogni giro cerca le offerte nuove nei testi SEC e le scrive in `paper/offerte_viste.csv`. Oggi aperte due in contanti (Bark, Gran Tierra), senza sconto utile: il prezzo di borsa è già quello minimo dell'offerta.

## 28 dicembre 2026, giro delle 20:43: un'azione sola prima di un raggruppamento (147)
* **Chiusa**: anche se l'intermediario desse sempre l'azione intera varrebbe 51 $ l'anno su 10.000 $ (prudente) o 91 $ (tutto), 198 eventi 2016-2024 (`ricerca/prova_147/RISULTATI.md`). Interactive Brokers non sostiene queste operazioni secondo la ricerca web (pagina non raggiungibile), Alpaca non lo scrive da nessuna parte, l'associazione degli intermediari consiglia di smettere di arrotondare.
* Non calcolato: gli annunci letti anche nelle proposte ai soci (altri 480 eventi arrivati tardi nei moduli 8-K). Non si riapre: il freno vero è l'intermediario.
* **Svizzera e scambi con lo sconto (210)**: la legge svizzera sui prospetti (in vigore dal 2020) mette l'obbligo su chi offre, non su chi aderisce, con eccezioni quando i piccoli investitori sono al massimo 500 e quando è l'investitore a muoversi da solo (https://www.iflr.com/article/2a63733ixysbvclr183em/exchange-offers-under-switzerlands-new-prospectus-regime-a-guide , letto il riassunto della ricerca). Quindi un divieto per l'investitore è improbabile; resta da vedere se l'intermediario passa l'offerta.

## 29 dicembre 2026, giro delle 7:43: prime prove con la regola di pietra (212, 213, 214)
* Scritte dallo scout senza vedere risultati di altre. **Nessuna passa il 2016-2024**, il 2025-2026 non è stato aperto: fondi chiusi dopo l'offerta di diritti (212), stesso mese del calendario (213), società vicine di sede (214). Numeri in `REGISTRO.md`. Questo file non si passa mai allo scout.

## 29 dicembre 2026, giro delle 11:43 (215, 216)
* 215 (titoli che stanno per pubblicare i conti) **non passa il 2016-2024**, il 2025-2026 non è stato aperto. Numeri in `REGISTRO.md`. Questo file non si passa mai allo scout.
* 216 (raggruppamenti pagati in contanti a prezzo fisso) **non passa il 2016-2024**: 7 casi, 455 $ oltre lo SPY in nove anni su 10.000 $. Numeri in `REGISTRO.md`.

## 29 dicembre 2026, sera: il regista delle 12 strategie (217, idea del proprietario)
* Decidere ogni mese dal rendimento dell'ultimo anno **non passa** e non fa meglio che tenerle tutte accese. Numeri in `REGISTRO.md` e `ricerca/prova_217/RISULTATI.md`. Prossimo passo: decidere dal clima del mercato (218).
* 218, decidere dal clima del mercato: **non passa** (due anni in perdita), ma fa meglio che tenerle tutte accese e meglio del caso. Numeri in `REGISTRO.md`.

## 30 dicembre 2026, giro delle 7:43 (219)
* 219 (contrasto fra i conti di ieri e quelli di oggi) **non passa il 2016-2024**: 4,1 punti base per giorno operativo prima delle spese, 0,7 dopo. Numeri in `REGISTRO.md`.
* 222 (il balzo del terzo venerdì del mese) **non passa il 2016-2024**: il balzo c'era fino al 2020 e poi è sparito. Numeri in `REGISTRO.md`.
* 223 (oro solo di notte) **non passa il 2016-2024**: la notte rende 11,0% l'anno senza spese e il giorno −1,0%, ma con le spese 8,7% e due anni in perdita. Numeri in `REGISTRO.md`.
* 224 (il regista: un conto solo, tre strategie a turno sopra le altre otto) **non passa per una condizione su otto**, ma è il conto insieme migliore finora: 20,8% l'anno e −18,2% contro 14,8% e −33,7% dello SPY nel 2016-2024. Numeri e difetti in `insieme/RISULTATI_224.md`.
* 228 (elettricità e acqua come allarme) **non passa il 2016-2024**: il segnale fa peggio di 88 giri a caso su 100. Numeri in `REGISTRO.md`.
* 220 (dopo l'emissione di un'obbligazione convertibile) **non passa il 2016-2024**: rende un po' più dello SPY perché sono titoli più mossi, non per l'evento (a caso va altrettanto bene 62 volte su 100). Numeri in `REGISTRO.md`.
* 221 bis (società che alzano le proprie previsioni) **non passa il 2016-2024**: comprate all'apertura dopo l'annuncio rendono meno dello SPY. Numeri in `REGISTRO.md`.
* 227 (fondi indice e numero di azioni) **non passa il 2016-2024**: rende quanto i soldi fermi. Numeri in `REGISTRO.md`.
* 231 (vendite obbligate dei fondi a volatilità fissa) **non passa il 2016-2024**: il calcolo delle loro vendite non aiuta. Numeri in `REGISTRO.md`.
* 229 (giornate con gli investitori) **non passa il 2016-2024**: pochi eventi e guadagno di pochi titoli. Numeri in `REGISTRO.md`.
* 230 (azioni con gli stessi grandi proprietari) **non passa il 2016-2024**: scegliere a caso rende di più. Numeri in `REGISTRO.md`.
* 225 (prima della decisione sui farmaci) **non passa il 2016-2024**: la salita di cui parlano i video non si vede. Numeri in `REGISTRO.md`.
* **235 (protezione sul VIX comprata solo quando costa poco)**: la migliore idea nuova finora sul 2016-2024: 17,7% l'anno e −21,9% contro 14,6% e −33,7% dello SPY, un solo anno in perdita. Manca una probabilità su due (0,759 contro 0,80): non passa. Numeri in `REGISTRO.md`.
* **236 (il rimbalzo del Nasdaq a leva 2)**: 21,7% l'anno e −26,0% contro 14,4% e −33,7% dello SPY nel 2016-2024, nessun anno in perdita; non passa per le due probabilità (0,73 e 0,77) ed è fragile ai costi. Numeri in `REGISTRO.md`.
* 232 (stesso giorno della settimana) **non passa il 2017-2024**: scegliere a caso rende sempre di più. Numeri in `REGISTRO.md`.
* 238-242 (video di Irimi Labs: Bollinger, doppio 7, uscita a −20%, Kelly, medie 50/200) **nessuna delle 15 versioni passa il 2016-2024**. Numeri in `REGISTRO.md`.
* 237 (tartarughe, video di Irimi Labs) **non passa il 2017-2024**: dimezza la discesa ma rende 9,2% contro 14,7%. Numeri in `REGISTRO.md`.
* 245 (fondo rimasto indietro rispetto ai gemelli) **non passa il 2017-2024**: lo scarto non rientra. Numeri in `REGISTRO.md`.
* 246 (il fornitore segue in ritardo il suo grande cliente) **non passa il 2016-2024**, ma il segnale rende più di ogni sorteggio a caso; il debito sopra lo SPY lo consuma. Numeri in `REGISTRO.md`.
* 250 (società che vendono nei paesi dove la borsa è salita) **non passa il 2016-2024**: scegliere a caso rende di più. Numeri in `REGISTRO.md`.
* 251 (la reazione ai conti dei vicini torna indietro) **non passa il 2017-2024**: 15,9% l'anno ma discesa −36,6%; +0,29% a caso dopo le spese. Numeri in `REGISTRO.md`.
* 252 (richiamo delle convertibili) **non passa il 2016-2024**: 39 casi soli, vantaggio di un titolo. Numeri in `REGISTRO.md`.
* 254 (prima dei cambi del fondo MTUM) **non passa il 2016-2024**: tutto il vantaggio in novembre 2020. Numeri in `REGISTRO.md`.
* 247 (fusioni pagate in azioni) **non passa il 2016-2024**: poche occasioni, il debito le mangia. Numeri in `REGISTRO.md`.
* 249 e 255 (vendere chi deve rinnovare molto debito a credito in peggioramento) **non passano il 2016-2024**: quei titoli in quei mesi salgono di più. Numeri in `REGISTRO.md`.
* 256 (il rimbalzo del Nasdaq su 13 fondi) **non passa il 2016-2024**: sugli altri fondi rende poco più delle spese. Numeri in `REGISTRO.md`.
* 253 (chi entra nel Russell 2000) **non passa il 2016-2024**: le entranti rendono come altre a caso; la lista prevista è debole. Numeri in `REGISTRO.md`.
* 260 (meno borsa quando le notti hanno reso troppo) **non passa il 2016-2024**: 5 decisioni sole, e prima del 2016 falliva. Numeri in `REGISTRO.md`.
* 259 (vendite di fine mese fra azioni) **non passa il 2017-2024**: tutto il vantaggio dal 2022. Numeri in `REGISTRO.md`.
* 263 (vincenti salite poco alla volta) **non passa il 2017-2024**: la continuità non aggiunge niente alla salita. Numeri in `REGISTRO.md`.
* 265 (la paura a breve con titoli di Stato al posto dei contanti) **non passa il 2016-2024**: rende come l'originale e scende di più. Numeri in `REGISTRO.md`.
* 266 (meno borsa quando i settori si muovono insieme) **non passa il 2016-2024**: non esce prima dei crolli. Numeri in `REGISTRO.md`.
* 267 (casse di risparmio appena quotate) **non passa il 2016-2024**: rendono meno di banche prese a caso. Numeri in `REGISTRO.md`.
* 258 (la notte che impara ogni tre mesi) **non passa il 2018-2024**: +1,1 punti sull'originale, dentro il caso. Numeri in `REGISTRO.md`.
* 270 (settori clienti e fornitori) **non passa il 2016-2024**: scegliere i settori a caso è lo stesso. Numeri in `REGISTRO.md`.
* 271 (il mese che continua fra i titoli molto scambiati) **non passa il 2016-2024**: scende un po' meno dello SPY ma rende meno. Numeri in `REGISTRO.md`.
* 272 (mattine su e pomeriggi giù, contati per un mese) **non passa il 2016-2024**: rende come lo SPY e scende di più. Numeri in `REGISTRO.md`.
* 269 (azioni legate dagli stessi analisti) **non misurabile** con dati gratuiti: nessun rendimento calcolato. Motivo in `REGISTRO.md`.
* 273 (società con anticipi dei clienti in crescita) **non passa il 2016-2024**: rende più dello SPY ma scende di più. Numeri in `REGISTRO.md`.
* 274 (società che alzano molto la spesa di ricerca) **non passa il 2016-2024**: rende come lo SPY e scende molto di più. Numeri in `REGISTRO.md`.
* 275 (società con brevetti simili a quelle appena salite) **non passa il 2016-2024**: rende meno dello SPY e scende di più. Numeri in `REGISTRO.md`.
* 276 (società con più attività in ritardo) **non misurabile** con i nomi dei settori dei bilanci: nessun rendimento calcolato. Motivo in `REGISTRO.md`.
* 277 (società dove si lavora meglio) **non passa il 2016-2024**: rende un po' più dello SPY ma scende di più. Numeri in `REGISTRO.md`.
* 278 (fuori dalla borsa quando disoccupazione e prezzo peggiorano insieme) **non passa il 2016-2024**: rende meno dello SPY con la stessa discesa. Numeri in `REGISTRO.md`.
* 280 (azioni con più mancate consegne) **non misurabile** col numero di azioni dei bilanci: nessun rendimento calcolato, idea in coda con un altro denominatore. Motivo in `REGISTRO.md`.
* 279 (il tono delle notizie di 14 paesi per lo SPY di ogni giorno) **non passa il 2016-2024**: rende molto meno dello SPY. Numeri in `REGISTRO.md`.
* 281 (azioni con più mancate consegne rispetto agli scambi) **non passa il 2016-2024**: rende meno dello SPY. Numeri in `REGISTRO.md`.
* 283 (fuori dallo SPY quando le posizioni allo scoperto di tutto il mercato sono alte) **non passa il 2016-2024**: rende la metà dello SPY. Numeri in `REGISTRO.md`.
* 285 (vendere le società arrivate in borsa con una società veicolo) **non passa il 2016-2024 per poco**: il revisore conferma i conti ma il guadagno sta quasi tutto dove le azioni erano difficili da prendere in prestito. Numeri in `REGISTRO.md`.
* 284 (vendere chi paga i dipendenti in azioni, dopo i conti) **non passa il 2016-2024**: in quei giorni quei titoli salgono. Numeri in `REGISTRO.md`.
* 282 (comprare dopo la pausa di borsa per crollo) **non misurabile** prima del 2020: nessun rendimento calcolato. Motivo in `REGISTRO.md`.
* 287 (vendere le azioni ferme prima dei conti) **non passa il 2016-2024**: il segnale va al contrario. Numeri in `REGISTRO.md`.
* 318 (chi cerca un compratore) **non misurabile**: il segnale cercato nei testi è sbagliato più di una volta su due.
* 376 (le prove su SPY e Nasdaq rifatte con le spese vere) **non passa nessuna**: fino a 20 punti l'anno in più, ma tutte sotto la borsa. Numeri in `REGISTRO.md`.
* 365 (un programma che inventa da solo le formule) **non passa il 2016-2024**: 5,4% l'anno, discesa −31,2%. Numeri in `REGISTRO.md`.
* 362 (comprare dopo che la società ha venduto azioni nuove) **non passa il 2016-2024**: 0,2% l'anno, discesa −58,4%. Numeri in `REGISTRO.md`.
* 366 (comprare nel panico della mattina le azioni salite troppo in fretta) **non passa il 2016-2024**: 8,4% l'anno, discesa −36,1%. Numeri in `REGISTRO.md`.
* 369 (tutti gli indicatori tecnici a uno, due e tre, 42.800 regole) **non passa il 2016-2024**: 2,3% l'anno, discesa −44,1%. Numeri in `REGISTRO.md`.
* 364 (fiammate vendute allo scoperto con un ordine più in alto) **non passa il 2016-2024**: 0,1% l'anno, discesa −97,7%. Numeri in `REGISTRO.md`.
* 363 (azioni appena crollate comprate con un ordine molto sotto) **non passa il 2016-2024**: 0,9% l'anno, discesa −56,3%. Numeri in `REGISTRO.md`.
* 361 (regola sul VIX con la variabilità misurata dentro la giornata) **non passa**: 16,5% l'anno contro 18,0% dell'originale. Numeri in `REGISTRO.md`.
* 359 (matricole comprate prima dei fondi indice) **non passa il 2016-2024**: −8,9% l'anno. Numeri in `REGISTRO.md`.
* 358 (i fondi consegnano le azioni ai soci, vendute allo scoperto) **non passa il 2016-2024**: −3,2% l'anno. Numeri in `REGISTRO.md`.
* 357 (chi arriva in borsa dal mercato fuori borsa, venduto) **non passa il 2016-2024**: 13,1% l'anno contro 14,4%, 2020 in perdita, e quasi tutti i titoli oggi non si possono vendere allo scoperto. Numeri in `REGISTRO.md`.
* 354 (matricole sotto il prezzo di collocamento, vendute) **non passa il 2016-2024**: −2,1% l'anno. Numeri in `REGISTRO.md`.
* 351 (crolli serali senza notizie, comprati fino al mattino) **non passa il 2016-2024**: −18,4% l'anno; il calo della sera non rientra. Numeri in `REGISTRO.md`.
* 352 (il socio che chiude l'accordo) **non misurabile**: 57 casi, minimo 60. 353 (poche proposte cancellate per scambio) **non passa il 2016-2024**: −9,8% l'anno. Numeri in `REGISTRO.md`.
* 349 (titoli da 25 $ appena quotati, prima dei fondi) **non passa il 2016-2024**: 0,2% l'anno; il vantaggio lordo c'è (+0,70% contro +0,26% in 18 giorni) ma non paga le spese. Numeri in `REGISTRO.md`.
* 350 (la notte con più somma quando il VIX è alto) **non passa il 2018-2024**: 34,1% l'anno con discesa −15,2%, in perdita solo il 2018 (−2,9%); gran parte del vantaggio è leva e 2020-2021. Numeri in `REGISTRO.md`.
* 345 (tono dei dirigenti nelle telefonate sui conti) **non passa il 2016-2024**. Numeri in `REGISTRO.md`.
* 347 (madri e figlie quotate) **non passa il 2016-2024**: rende poco e scende molto. Numeri in `REGISTRO.md`.
* 348 (la notte coperta con lo SPY) **non passa il 2018-2024**: toglie 400 $ di commissioni l'anno ma ne perde di più in guadagno. Numeri in `REGISTRO.md`.
* **346 (le quattro accese in un conto solo): il risultato più alto visto finora, ma non passa**: 39,3% l'anno contro 13,7%, discesa −13,0%, in perdita solo il 2018 (−1,1%). Le due scommesse (borsa e notte) non si somigliano e insieme rendono molto più di ciascuna. Freni: le spese della notte (9,7 punti l'anno), le aste da 30.000 $, il peso del 2020-2021. Numeri in `insieme/RISULTATI_346.md`.
* 343 (petrolio nei giorni delle scorte) **non passa il 2016-2024**: il segno è al contrario. Numeri in `REGISTRO.md`.
* 340 (cedole straordinarie) **non misurabile**: 328 casi in nove anni. Dettagli in `REGISTRO.md`.
* 288 (spese per influenzare la politica) **non misurabile**: i nomi non si legano alle società con sicurezza. Dettagli in `REGISTRO.md`.
* 342 (consigliere che se ne va di colpo) **non passa il 2016-2024**: il prestito costa più dell'effetto. Numeri in `REGISTRO.md`.
* 341 (notizie ufficiali a borsa aperta) **non misurabile**: 25 casi in nove anni. Dettagli in `REGISTRO.md`.
* 344 (regola sul VIX con più borsa nei giorni calmi) **non passa il 2016-2024**: l'originale fa meglio. Numeri in `REGISTRO.md`.
* 339 (proposte di acquisto non firmate) **non misurabile**: 41 casi in nove anni. Dettagli in `REGISTRO.md`.
* 335 (titoli di moda attorno ai conti) **non passa il 2016-2024**: la vendita dopo i conti non rende. Numeri in `REGISTRO.md`.
* 336 (contro la reazione ai conti di tre mesi prima) **non passa il 2016-2024**. Numeri in `REGISTRO.md`.
* 337 (notte contro la spinta dei fondi a leva di settore) **non passa il 2016-2024**: il segno è al contrario. Numeri in `REGISTRO.md`.
* 334 (rimbalzo prima dei conti) **non passa il 2016-2024**: il segnale c'è, ma rende un terzo della borsa. Numeri in `REGISTRO.md`.
* 332 (richiamo dei titoli prestati prima della cedola) **non passa il 2016-2024**: il rialzo non copre le spese. Numeri in `REGISTRO.md`.
* 321 (divieto di vendita allo scoperto dopo −10%) **non passa il 2016-2024**: il divieto non sostiene il prezzo. Numeri in `REGISTRO.md`.
* 333 (richiamo prima del voto in assemblea) **non misurabile**: la data prevista sbaglia troppo spesso. Dettagli in `REGISTRO.md`.
* 331 (regali di azioni dei dirigenti) **non passa il 2016-2024**: dopo i regali i titoli non scendono. Numeri in `REGISTRO.md`.
* 330 (movimenti fatti da piccoli scambi) **non passa il 2016-2024**: la grandezza degli scambi dice qualcosa di vero, ma la discesa è quasi il doppio di quella della borsa. Numeri in `REGISTRO.md`.
* 327 (assemblea dei soci) **non passa il 2016-2024**: il vantaggio sulle altre piccole è di mezzo punto a operazione. Numeri in `REGISTRO.md`.
* 329 (chiusure vicine al dollaro intero) **non passa il 2016-2024**: l'effetto dello studio non c'è più, nemmeno senza spese. Numeri in `REGISTRO.md`.
* 328 (perdenti venduti dai fondi a ottobre) **non passa il 2016-2024**: una sola occasione l'anno rende troppo poco. Numeri in `REGISTRO.md`.
* 324 (azioni che diventano rivendibili) **non passa il 2016-2024**: il segnale c'è, ma usa poco conto e quasi sparisce senza i titoli difficili da prestare. Numeri in `REGISTRO.md`.
* 325 (stagione dei ricavi) **non passa il 2016-2024**: l'effetto dello studio non si vede. Numeri in `REGISTRO.md`.
* 322 (titoli nominati nelle stesse notizie) **non passa il 2016-2024**: perde anche senza spese. Numeri in `REGISTRO.md`.
* 319 (indagini della SEC dichiarate) **non passa il 2016-2024**: segnale non a caso ma solo 63 casi. Numeri in `REGISTRO.md`.
* 320 (società appena fallite) **non passa il 2016-2024**: 7 casi soltanto. Numeri in `REGISTRO.md`.
* 300 (lettere della SEC) **non passa il 2016-2024**: perde. Numeri in `REGISTRO.md`.
* 315 (visti per specialisti stranieri) **non passa il 2016-2024**. Numeri in `REGISTRO.md`.
* 316 (contributi elettorali) **non passa il 2016-2024**. Numeri in `REGISTRO.md`.
* 314 (ultima mezz'ora di VIXY) **non passa il 2016-2024**. Numeri in `REGISTRO.md`.
* 317 (giorni in cui il Tesoro incassa) **non passa il 2016-2024**. Numeri in `REGISTRO.md`.
* 311 (scioglimenti volontari) **non misurabile**: troppo pochi casi.
* 313 (domanda dei fondi a regole) **non passa il 2016-2024**. Numeri in `REGISTRO.md`.
* 312 (salti d'apertura con azioni nuove pronte) **non passa il 2016-2024**. Numeri in `REGISTRO.md`.
* 308 (azioni date in privato) **non passa il 2016-2024**. Numeri in `REGISTRO.md`.
* 310 (premio dell'inquinamento) **non passa il 2016-2024**: perde. Numeri in `REGISTRO.md`.
* 309 (svalutazioni annunciate) **non passa il 2016-2024**: perde. Numeri in `REGISTRO.md`.
* 305 (ripresa dopo una pausa al ribasso) **non passa**: perde. Numeri in `REGISTRO.md`.
* 307 (dirigenti silenziosi) **non passa il 2016-2024**: perde. Numeri in `REGISTRO.md`.
* 306 (banche prudenti contro veloci) **non passa il 2016-2024**: perde. Numeri in `REGISTRO.md`.
* 304 (contratti dello Stato) **non passa il 2016-2024**: perde. Numeri in `REGISTRO.md`.
* 302 (finestra dei riacquisti) **non passa il 2016-2024**: nessun vantaggio. Numeri in `REGISTRO.md`.
* 303 (settori dentro il mese) **non passa il 2016-2024**: il guadagno è piccolo. Numeri in `REGISTRO.md`.
* 296 (la notte dello stacco della cedola) **non passa il 2016-2024**: il prezzo scende quanto la cedola che resta dopo la ritenuta. Numeri in `REGISTRO.md`.
* 297 (maturazione delle azioni dei dipendenti) **non passa il 2016-2024**: la pressione di vendita non si vede. Numeri in `REGISTRO.md`.
* 299 (soglia dei 5 dollari) **non passa il 2016-2024**: il recupero è piccolo. Numeri in `REGISTRO.md`.
* 298 (rottura dopo la pausa, dai video) **non passa il 2016-2024**: rende la metà dello SPY e scende molto di più. Numeri in `REGISTRO.md`.
* 295 (primo dubbio del revisore) **non misurabile**: 50 casi in nove anni, ne servivano 150.
* 294 (consigliere in comune) **non passa il 2016-2024**: il segnale non si distingue dal caso. Numeri in `REGISTRO.md`.
* 292 (grandi appena quotate prima dei fondi indice) **non passa il 2016-2024**: rende più dello SPY scendendo meno, ma ha tre anni in perdita e la probabilità è bassa. Numeri in `REGISTRO.md`.
* 293 (reclami dei clienti alle banche) **non passa il 2016-2024**: il segnale non si distingue dal caso. Numeri in `REGISTRO.md`.
* 291 (comprare chi spende molto in ricerca, coperti con lo SPY) **non passa il 2016-2024**: perde. Numeri in `REGISTRO.md`.
* 268 (prima del ricambio dei fondi di settore a pesi uguali) **non passa il 2016-2024**: rende un po' più dello SPY, ma quasi tutto viene da tre cambi. Numeri in `REGISTRO.md`.
* **244 (corti su chi consegna il bilancio in ritardo)** non passa il 2016-2024: 16,5% l'anno e −30,8% contro 14,4% e −33,7%; la versione senza copertura scende solo del 21,5%. Probabilità troppo basse. Numeri in `REGISTRO.md`.
* 235 dopo la revisione: la protezione è vera ma il vantaggio sta in pochi episodi (26 su 69 in guadagno sullo SPY); resta chiusa. Numeri in `revisioni/2026-12-30-prova-235.md`.
* 234 (società estere a New York contro il prezzo di casa) **non passa il 2016-2024**: lo scarto rientra ma vale meno delle spese. Numeri in `REGISTRO.md`.
