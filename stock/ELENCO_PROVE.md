# Le prove sulle azioni americane, in parole semplici (aggiornato al 23 dicembre 2026)

Fonte: `REGISTRO.md` (ogni riga ha i numeri completi e il file dei risultati). «Borsa» = lo SPY, il fondo dell'indice S&P 500 tenuto e basta.
Per passare, una strategia deve: guadagnare ogni anno, avere una probabilità di almeno 0,80 che non sia fortuna, e battere la borsa con
probabilità di almeno 0,80. Su 159 ci è riuscita solo la 142 nel 2016-2024, che poi non ha retto nel 2025-2026.

La colonna **2025-26** dice come è andata la versione fissata sugli anni chiusi, visti dopo (2 gennaio 2025 - 11 dicembre 2026): «meglio della
borsa» se lo Sharpe oltre i contanti è più alto di quello dello SPY sugli stessi giorni. Con la regola del 17 dicembre (più alto dello SPY in
entrambi i periodi e rendimento positivo) sono andate nel paper otto prove: sezione «Promosse al paper» in fondo. Dalla 159 conta l'obiettivo del
proprietario del 21 dicembre: rendere più della borsa senza scendere di più, in tutti e due i periodi, con il sì del revisore (`VAULT.md`).

**Perché non passano, in sei motivi:**
- **A. Il guadagno c'è ma i costi se lo mangiano** (si compra e vende troppo spesso per pochi centesimi).
- **B. Non c'è proprio un vantaggio** (perde anche senza costi, o fa come il caso).
- **C. Protegge nei crolli ma alla fine rende meno della borsa** (sta fuori quando la borsa sale).
- **D. Rende come o poco più della borsa, ma non abbastanza da escludere la fortuna**.
- **E. Perde soldi in qualche anno** (spesso il 2018, il 2020 o il 2022).
- **F. Non misurabile** (mancano i dati o i casi sono troppo pochi).

| # | Cosa provava | Esito | Perché | 2025-26 |
|---|---|---|---|---|
| 1 | Tenere la borsa solo di notte | no | A | peggio |
| 2 | Comprare negli ultimi e primi giorni del mese | no | D, E | meglio della borsa |
| 3 | Azioni che salgono dopo i conti trimestrali | no | B | peggio |
| 4 | Comprare le azioni scese di più in settimana | no | A | peggio |
| 5 | La settimana dei conti trimestrali | no | B | peggio |
| 6 | Le azioni che rendono di più di notte | no | A | peggio |
| 7 | Vendere allo scoperto le azioni appena quotate | no | B | peggio |
| 8 | L'ultima mezz'ora segue la prima | no | B | peggio |
| 9 | Entrate e uscite dall'S&P 500 | — | F (poi fatta come 67) | — |
| 10 | Rimbalzo settimanale fra 12 fondi | no | B | peggio |
| 11 | Comprare i settori più forti, vendere i più deboli | no | B | peggio |
| 12 | Come la 6, con meno operazioni | no | A | meglio della borsa |
| 13 | Come la 6, con i costi veri misurati | no | A, E | meglio della borsa |
| 14 | La stessa mezz'ora del giorno prima | no | A (guadagno 2 centesimi, costo quasi 10) | peggio |
| 15 | Il mese in cui si paga il dividendo | no | B | peggio |
| 16 | Azioni vicine al massimo dell'anno | no | B | peggio |
| 17 | Comprare il giorno prima della banca centrale | no | B | peggio |
| 18 | 111 segnali da manuale sulle azioni | no | A, B | peggio |
| 19 | 462 strategie dentro la giornata | no | A | peggio |
| 20 | 556 strategie su eventi (salti, notizie) | no | A, B | meglio della borsa |
| 21 | Gli stessi segnali sulle azioni piccole | no | A, B | meglio della borsa |
| 22 | Dati dei bilanci (utili, qualità, riacquisti) | no | B | peggio |
| 23 | Riacquisti di azioni proprie, dati puliti | no | D | peggio |
| 24 | Acquisti dei dirigenti | — | F (dati bloccati) | — |
| 25 | 500 titoli grandi senza chi riscrive di più il bilancio annuale (rifatta come 25 bis) | no | E (15,1% contro 14,7% dello SPY, ma scende di più e fa peggio della stessa cesta senza esclusioni) | non aperto |
| 26 | Ora e giorno dei comunicati degli utili | no | B | peggio |
| 27 | Allarmi nei documenti delle società | no | B | non misurabile |
| 28 | 102 strategie fra paesi, obbligazioni e oro | no | E | meglio della borsa |
| 29 | Combinare i 37 segnali della 18 | no | B | peggio |
| 30 | Misura dei costi veri (non una strategia) | — | serve alle altre | — |
| 31 | I segnali della 18 sulle azioni grandi | no | B | meglio della borsa |
| 32 | Copiare gli acquisti dei politici della Camera | no | B (arrivano 24-32 giorni dopo) | non rifatta |
| 33 | Coppie di azioni simili | no | B | peggio |
| 34 | La regola sul VIX (quella sul conto demo) | no | E (un anno negativo); la più forte delle prime | peggio |
| 35 | Ritorno alla media da manuale (RSI) | no | D | peggio |
| 36 | La regola sul VIX in 17 versioni insieme | no | D, E | peggio |
| 37 | La skill da trader: rottura della prima mezz'ora | no | B (perde −4,8% l'anno) | peggio |
| 38 | Gli schemi dello scanner della skill | no | B (perdono tutti) | meglio della borsa |
| 39 | Rifatte le 4, 6, 18, 21, 31 con i costi veri | no | A | — |
| 40 | Regola VIX con obbligazioni quando si esce | no | E; sul 2025-2026 rende la metà della borsa | peggio |
| 41 | Regola VIX più la curva del VIX | no | E (2022 −19%) | peggio |
| 42 | Regola VIX più il credito | no | C | meglio della borsa |
| 43 | Fondi a leva venduti in coppia | no | C | peggio |
| 44 | Società separate dalla madre | — | F (troppo pochi casi) | — |
| 45 | Ribilanciamento dei fondi bilanciati | no | C | peggio |
| 46 | I 212 segnali degli studi pubblicati | no | B (358 su 567 negativi) | peggio |
| 47 | Miscele dei segnali pubblicati | no | B | peggio |
| 48 | I portafogli dei grandi gestori | no | D (le idee migliori dei gestori meno lo SPY rendono fra −4,4% e +1,4% l'anno; da sole non battono lo SPY) | non aperto |
| 49 | Posizioni dei grandi nei futures sulla borsa | no | C | meglio della borsa |
| 50 | Indici delle strategie con le opzioni | no | C | meglio della borsa |
| 51 | Vendite allo scoperto di ogni giorno | no | B | peggio |
| 52 | Le visite su Wikipedia | — | F (sito bloccato) | — |
| 53 | I soldi messi in giro dalla banca centrale | no | C | peggio |
| 54 | Il Bitcoin del fine settimana | no | B | peggio |
| 55 | Quante azioni salgono insieme | no | C, E | peggio |
| 56 | L'incertezza dai giornali | no | C, E | meglio della borsa |
| 57 | Il Bitcoin al contrario prima della riapertura | no | A (guadagno 0,06% a volta) | peggio |
| 58 | Fondi che comprano o vendono la paura | no | C, E | peggio |
| 59 | Fondi asiatici che tornano indietro di notte | no | A | meglio della borsa |
| 60 | Più borsa quando è calma (anche il doppio) | no | D; sul 2025-2026 sotto la borsa | peggio |
| 61 | Borsa più scommesse di tendenza su 4 investimenti | no | D; sul 2025-2026 sopra la borsa, ma con 20 investimenti sparisce (73) | peggio |
| 62 | Scommesse al ribasso su tutta la borsa | no | D | peggio |
| 63 | Ribasso sulle società «zombie» | no | B (il 2020 le fa salire del 145%) | meglio della borsa |
| 64 | Ribasso sui fondi a tema appena nati | no | E, D (revisore: dati sporchi e prestito caro) | peggio |
| 65 | Fondi di azioni calme contro agitate | no | B | peggio |
| 66 | Società comprate in contanti | no | D (vantaggio vero ma capitale quasi fermo) | peggio |
| 67 | Entrate e uscite dall'S&P 500 | no | D (vantaggio piccolo solo sulle uscite) | meglio della borsa |
| 68 | Ultima mezz'ora nei giorni di grandi movimenti | no | D (troppo raro) | peggio |
| 69 | Il post Instagram: vendere assicurazioni su TQQQ e SOXL | no | E (−37% a marzo 2020, −24% nel 2022) | peggio |
| 70 | Società comprate in contanti da un'altra, accanto allo SPY | no | E (12,5% contro 14,4% l'anno; ogni accordo rende meno di quanto costa il debito) | non aperto |
| 71 | Fondi chiusi comprati a sconto | no | A (la protezione costa troppo) | meglio della borsa |
| 72 | Società appena staccate da una più grande, al posto di parte dello SPY | no | E (14,0% contro 14,6% l'anno e discesa peggiore; 4 anni buoni su 9) | non aperto |
| 73 | La 61 su 20 investimenti | no | B (il caso fa meglio) | peggio |
| 74 | Valore contro crescita coi tassi | no | B | meglio della borsa |
| 75 | Borsa secondo i tassi della banca centrale | no | C | meglio della borsa |
| 76 | Il direttore d'orchestra (la tua idea) | no | D (rischia poco ma rende 1,4% oltre gli interessi) | non rifatta |
| 77 | Società comprate in contanti, simboli per nome | — | F (simboli solo per il 43,5%) | — |
| 78 | Uscite dagli indici delle società medie e piccole | no | B (il calo avviene prima dell'annuncio) | peggio |
| 79 | Avvisi di uscita dalla borsa | — | F (simboli) | — |
| 80 | Posizioni dei grandi su oro, argento, petrolio, rame | no | B (il caso fa meglio) | peggio |
| 81 | Valute con interessi alti contro bassi | no | B | peggio |
| 82 | Settori che anticipano la borsa | no | C (funzionano al contrario) | peggio |
| 83 | Il ciclo della banca centrale in settimane | no | B (il contrario fa meglio) | meglio della borsa |
| 84 | Tenere la borsa solo in certe notti | no | F, D (troppe poche notti) | non misurabile |
| 85 | Stare in borsa solo nella prima metà del mese | no | C, E (ma l'effetto c'è, anche nel 1993-2015) | peggio |
| 86 | Più SPY nella prima metà del mese, meno nella seconda | no | E (2022 −25%) | non aperto |
| 87 | Azioni che alzano o tagliano il dividendo | no | B | non aperto |
| 88 | Titoli di Stato negli ultimi 3 giorni del mese | no (promossa) | D (con lo sconto 0,71) | meglio della borsa (0,52 contro 0,46) |
| 89 | Lo SPY o il QQQ che esce dal suo movimento normale in giornata | no | E, A (2016 negativo; con costi un po' più alti perde) | peggio (0,27) |
| 90 | Balzi con o senza notizia ufficiale | no | A, E | non aperto |
| 91 | Dopo i conti di una società, i colleghi del settore | no | E, D (Sharpe 0,76, ma 3 anni negativi) | peggio (0,33; 2026 −8,4%) |
| 92 | Le azioni salite di più nell'anno, con la quota dosata | no | E, D | non aperto |
| 93 | Azioni staccate dal loro gruppo che tornano in linea | no | B | non aperto |
| 94 | Le grandi del settore anticipano le piccole | no | B | non aperto |
| 95 | Parità di rischio fra azioni, titoli di Stato, oro e materie prime | no | E, D (2022 −24%) | non aperto |
| 96 | Fuori dalla borsa quando la volatilità è alta (cambio di regime) | no (promossa) | D, E (t 2,90; 2022 −19%) | meglio della borsa (0,55 contro 0,46) |
| 97 | Inversione in giornata fra azioni | no | A (lordo 1 punto base contro 16 di costi) | non aperto |
| 98 | La 91 senza guardare il futuro (data dei conti stimata) | no | D, E (Sharpe 0,66; regge senza sguardo avanti) | non aperto |
| 99 | Stessa società, due tipi di azioni (GOOG e GOOGL e simili) | no | D, E (rende 1,5% l'anno) | non aperto |
| 101 | Oro e borse emergenti quando dollaro e tassi reali scendono | no | B, E (peggio dell'oro sempre tenuto) | non aperto |
| 102 | «Vendi a maggio»: borsa d'inverno, contanti o difensivi d'estate | no | B, E (come un calendario a caso) | non aperto |
| 104 | Borsa intorno alla luna nuova | no | B (al contrario dello studio) | non aperto |
| 106 | Pesi uguali (RSP) o indice normale (SPY), scelti ogni mese | no | D, E (quasi lo SPY) | non aperto |
| 105 | Borsa dopo un mese di petrolio sceso | no | B (sotto il caso) | non aperto |
| 103 | Titoli di Stato quando la curva dei tassi è ripida | no | B (perde anche senza costi; 2022) | non aperto |
| 100 | Dopo i conti, seguire il balzo se la prima mezz'ora lo conferma | no | A (lordo pari ai costi) | non aperto |
| 107 | Seguire i cambi di giudizio degli analisti | — | F (ferma: dati a pagamento, il proprietario ha detto no) | — |
| 108 | Fondi a leva (SSO, SPXL) sopra la media a 200 giorni, contanti sotto | no | D, E (la leva non aggiunge; 2018 e 2022 negativi) | peggio (0,26 contro 0,46) |
| 109 | Vendere allo scoperto le azioni dopo un raggruppamento | no (bocciata dal revisore) | D, E (il conto della prova poteva andare sotto zero; con la chiusura forzata 0,48 contro 0,75 dello SPY) | non credibile (giorni impossibili; revisore: FAIL) |
| 110 | Fuori dalla borsa quando il debito di margine dei clienti sale troppo | no | D, E (0,72 contro 0,73; 2018 e 2022 negativi) | non aperto |
| 111 | «Stocks on the Move»: le azioni con la salita più regolare | no | B, E (la classifica non batte la scelta a caso; 2018 e 2022 negativi) | non aperto |
| 112 | Il rimbalzo fra azioni solo quando il VIX è alto | no | B (al massimo 0,33 contro 0,73 dello SPY) | non aperto |
| 113 | Volatilità di titoli di Stato, petrolio e oro come luce per lo SPY | no | D, E (0,87-0,92, t intorno a 3; 2018 e 2022 non positivi) | peggio (0,22 contro 0,46) |
| 114 | Le azioni appena quotate alla fine del silenzio degli analisti | no | B (+1 punto base per evento contro 44 di costi; la data spostata fa uguale) | non aperto |
| 115 | Titoli di Stato dopo le aste del Tesoro | no | B (perde ogni anno; anche senza costi −0,46) | non aperto |
| 116 | Gli acquisti nascosti (DIX) e le opzioni (GEX) come luci per lo SPY | no (promossa) | D, E (t 2,53; 2018 e 2022 negativi) | meglio della borsa (0,79 contro 0,46) |
| 117 | La notte fra azioni (13) dentro ogni settore | no | E, e rende meno (7,0% l'anno contro 10,5% della 13; solo il 2023 negativo) | non aperto |
| 118 | La leva, lo stop e la presa di profitto sopra le promosse | no | E (anni non positivi); la leva fissa 2 è la migliore, stop e presa di profitto tolgono guadagno | già visto, non pulito (13 a leva 2: 41,8% contro 11,1%) |
| 119 | Tutte le prove rilette con la leva | no | E, D (18 su 304 sopra lo SPY, ma contro la fortuna ne reggono 2) | già visto, non pulito (regge solo la 96 a leva 1,5: 12,3% contro 11,1%) |
| 120 | Miscela a leva delle serie migliori | no | E (il 2022) e scelta sugli stessi anni | già visto, non pulito (solo i pesi uguali sopra lo SPY: 13,8% contro 11,1%) |
| 121 | Stop per operazione e fondi a leva (SSO, SPXL) al posto dello SPY | no | E; gli stop tolgono rendimento | 34 con SSO: rende di più (13,6% contro 11,1%) ma Sharpe 0,44 contro 0,46 e discesa −32,7% contro −18,8% |
| 122 | La notte fra azioni (13) con ordini normali al posto delle aste | no | A (lo scarto degli ordini normali, 0,13-0,58% a notte, è più grande del guadagno, circa 0,04%) | non aperto |
| 123 | Fondi a leva su azioni, titoli di Stato e oro, ognuno dentro solo con la sua tendenza | no | E, D (2018 e 2022 negativi; la sola che fa più dello SPY, UPRO con tendenza, non si distingue dal caso) | peggio della borsa (5,7% l'anno contro 11,1%) |
| 124 | Comprare o vendere allo scoperto la rottura dei primi 5 minuti sui titoli con un volume insolito («Stocks in Play») | no | B, A (perde già prima dei costi; con lo stop stretto il 97% delle operazioni finisce allo stop) | non aperto (perde in tutti gli anni) |
| 125 | La leva che sale con i guadagni e scende con le perdite (assicurazione di portafoglio) | no | E, D (2018 e 2022 negativi; il controllo a blocchi mescolati non la distingue dal caso) | peggio della borsa (V2: 3,0% l'anno contro 10,8%) |
| 126 | Seguire la direzione dei primi 5 minuti su QQQ, SPY o TQQQ, una volta al giorno | no | A, E (un piccolo vantaggio prima dei costi, che i costi si mangiano; perde in quasi tutti gli anni) | non aperto (perde in tutti gli anni) |
| 127 | La rottura dei primi 5 minuti sui titoli con volume insolito, con lo stop controllato al minuto | no | A, E (un piccolo vantaggio prima dei costi, quattro volte più piccolo dei costi; perde in tutti gli anni) | non aperto (perde in tutti gli anni) |
| 128 | Comprare le azioni dove i dirigenti comprano con i loro soldi | no | B, E (sotto lo SPY in ogni anno; non si distingue da titoli presi a caso) | non aperto (9,1% l'anno contro 14,5% nel 2016-2024) |
| 129 | Più SPY quando tanti dirigenti comprano insieme (dopo i crolli) | no | D, E (sopra lo SPY solo grazie al 2020; pochi episodi; 2018 e 2022 negativi; nel 2006-2015 peggio dello SPY) | non aperto |
| 130 | Comprare le azioni le cui stime degli analisti salgono | non provata | F (i dati prima del 2021 sono stati caricati dopo: non si sa cosa si vedeva quel giorno) | non aperto |
| 131 | Comprare le società veicolo (SPAC) sotto il valore del loro deposito | no | C, D (perde poco nei crolli ma rende meno dello SPY; il risultato migliore viene da un solo titolo con un errore di dati) | non aperto (V2: 15,6% contro 17,1% nel 2019-2024) |
| 132 | Segnali dalle opzioni di ogni azione | non provata | F (i dati prima del 2021 sono stati caricati dopo) | non aperto |
| 133 | Gas e petrolio: il fondo che compra 12 scadenze contro quello che ne compra una | no | B, E (la regola sulla pendenza non aggiunge niente; 2018 e 2022 negativi) | non aperto (V2: 9,2% l'anno contro 14,6% nel 2016-2024) |
| 134 | Comprare le azioni al nuovo massimo e uscire con uno stop che sale | no | E, D (rende meno dello SPY; entrare a caso rende uguale o di più) | non aperto |
| 135 | Più SPY con leva solo nei giorni degli annunci (prezzi, lavoro, banca centrale) | no | D, E (rende come lo SPY con una discesa peggiore; il vantaggio di quei giorni è sceso dopo il 2015) | non aperto |
| 136 | SPY più i titoli piccoli più crollati nell'anno, comprati a fine dicembre e venduti a gennaio | no | D, E (2022 negativo; il vantaggio poggia su poche finestre, quasi tutto su dicembre 2022) | peggio della borsa (10,9% l'anno contro 11,1%, discesa uguale) |
| 137 | Tenere l'oro solo di notte | no | A (l'oro di notte guadagna, ma i costi di entrare e uscire ogni giorno se lo mangiano) | non aperto |
| 138 | Vendere allo scoperto le società appena quotate quando finisce il blocco delle vendite | no | B, E (alla scadenza il calo non si vede; la versione migliore dipende dal 2021 e da un prestito dei titoli non verificabile) | non aperto |
| 139 | Comprare o vendere dopo notizie nuove, non dopo notizie vecchie ripetute | non provata | F (l'archivio gratuito delle notizie ha date che non tornano: solo 41 risultati su 100 al giorno giusto, quasi niente ora, società uscite mancanti) | non aperto |
| 140 | La 13 rifatta con l'elenco completo dei titoli, società uscite comprese | regge (controllo della 13) | E (come la 13: 2018, 2019 e 2023 non positivi oltre i contanti) | meglio della borsa (1,04 contro 0,46), come la 13 |
| 141 | Metà conto in SSO (SPY a leva 2) e metà in un fondo che segue la tendenza (DBMF) | no | D, E (rende un punto più dello SPY ma scende di più; 2022 negativo; su 10-14 anni il vantaggio sparisce) | non aperto |
| 142 | Rotazione fra fondi a leva presa dai forum («TQQQ for the long term»), metà conto, con metà SPY | no | D (nel 2016-2024 passava l'esame, ma le soglie erano tarate su quegli anni; scende molto più della borsa) | peggio della borsa (10,1% l'anno contro 11,1%; discesa −34,6% contro −18,8%) |
| 143 | Aderire alle offerte di riacquisto che danno la precedenza a chi ha meno di 100 azioni | no | D, E (pochi casi, 21 in 9 anni, e due fanno quasi tutto il guadagno; accanto allo SPY scende di più) | non aperto |
| 144 | Comprare le società già sotto offerta di acquisto per contanti, accanto allo SPY a leva 2 | no | D, E (gli accordi da soli rendono 4,2% l'anno; accanto alla leva non migliorano il guadagno per rischio; 2018 e 2022 negativi) | non aperto |
| 145 | Seguire il giorno nell'ultima mezz'ora quando chi vende opzioni deve inseguire il prezzo | no | D, E (rende quasi come la borsa; negli anni in cui il dato è confermato, 2021-2024, rende meno) | non aperto |
| 146 | Mettersi davanti al ribilanciamento dei fondi pensione | no | D, E (anni 2018 e 2022 negativi; il vantaggio sullo SPY viene tutto da marzo 2020) | non aperto |
| 147 | Tenere un'azione sola prima di un raggruppamento che arrotonda all'azione intera | no | E (al massimo 51-91 $ l'anno su 10.000 $, e nessun intermediario conferma di dare l'azione intera) | non aperto |
| 148 | Seguire gli investitori attivisti che entrano nei fondi chiusi | no | B, E (tolto il rischio di ciò che i fondi tengono, non resta guadagno; con la leva scende del 51%) | non aperto |
| 149 | Comprare le biotecnologie che in borsa valgono meno della loro cassa | no | D, E (rende più della borsa ma scende del 51%; nel 2022-2024, con più casi, rende meno) | non aperto |
| 150 | Uscire dallo SPY quando elettricità e gas vanno meglio della borsa | no | B, E (nei nostri anni il segnale ha funzionato al contrario) | non aperto |
| 151 | Comprare i crolli d'apertura senza una notizia ufficiale (dal video del proprietario) | no | E, D (2018 e 2022 negativi, scende del 50%; dipende dal minuto d'entrata) | non aperto |
| 152 | Vendere allo scoperto i crolli d'apertura con una notizia ufficiale, con ordini permessi dalla legge | no | D, E (rende più della borsa ma scende di più; il guadagno viene da pochi giorni e da come vengono eseguiti gli ordini) | non aperto |
| 153 | Titoli di Stato negli ultimi 3 giorni del mese, comprati a debito sopra uno SPY sempre intero | no (promossa) | D, E (2018 e 2022 negativi come la borsa; la parte aggiunta da sola è debole, t 1,96) | meglio della borsa di pochissimo (0,48 contro 0,46; 11,6% l'anno contro 11,1%) |
| 154 | Contro chi insegue i fondi: lunghi i fondi più riscattati, corti i più comprati, sopra lo SPY | no | D, E (rende meno della borsa; l'effetto c'è ma le spese lo mangiano) | non aperto |
| 155 | Meno o più SPY secondo le quote nate nei fondi a leva al rialzo e al ribasso | no | D, E (2018 e 2022 negativi; il vantaggio è piccolissimo e nel 2019-2024 non si distingue dal caso) | non aperto |
| 156 | Fondi obbligazionari quotati comprati a sconto, coperti, sopra lo SPY | no | D, E (sotto la borsa in tutti gli anni: lo sconto rientra prima che si possa comprare) | non aperto |
| 157 | Azioni che entrano negli S&P 400 e 600, comprate fino al giorno dell'ingresso, coperte, sopra lo SPY | no | D, E (ogni operazione perde in media lo 0,38%: l'effetto non c'è più dopo l'annuncio) | non aperto |
| 158 | Fine mese in obbligazioni non di Stato, a debito sopra lo SPY | no | D, E (rende un po' più della borsa ma scende un po' di più; peggio della 153, che usa gli stessi giorni) | non aperto |
| 159 | Azioni ad alto dividendo comprate il giorno prima del pagamento e vendute il giorno del pagamento | no | A, E (guadagnano 0,025% a operazione, le spese sono 0,14%) | non aperto |
| 160 | Vendere opzioni sullo SPY che scadono in giornata | no | B (fino a 92 giorni buoni su 100, ma perde: 6 versioni su 216 in guadagno nel 2025-2026) | peggio |
| 161 | Vendere la sera opzioni sullo SPY che scadono domani | no | B (le versioni che rendevano nel 2024 erano solo la borsa che saliva) | peggio |
| 162 | La notte e il giorno fra azioni con un modello che impara | no | E (il modello si fermava troppo presto; rifatto nelle prove 174 e 175) | non aperto |
| 163 | Interessi più una piccola quota di rischio | — | serve alle altre (quanti giorni buoni per ogni punto di guadagno) | — |
| 164 | Presa di profitto e stop in giornata su SPY e QQQ | no | A, B (con la presa a 0,1% si vincono 80 giorni su 100 e si perde lo stesso) | non aperto |
| 166 | Un modello che impara dentro la giornata su 22 fondi | no | E (tutte le versioni perdono) | non aperto |
| 167 | La notte fra 1.500 azioni invece di 500 | no | D (10,2% l'anno, mesi buoni 72 su 100 contro i 75 chiesti) | non aperto |
| 168 | Comprare all'asta d'apertura con ordini limite sotto il prezzo di prima | no | A (il rimbalzo era rumore del primo scambio) | non aperto |
| 169 | Comprare e vendere all'asta di chiusura con ordini limite, uscita la mattina dopo | no | D, E (14,6% l'anno ma irregolare) | non aperto |
| 170 | La notte fra azioni con ordini limite scelti da un modello | no | superata dalla 175 (gli ordini limite non aggiungono) | non aperto |
| 171 | La notte fra azioni decisa alle 15:58 con ordini a mercato | no | A (lo scarto mangia metà del guadagno) | non aperto |
| 172 | La notte fra azioni: chi è salito oggi più chi sale sempre di notte | no | D (dal 2025 il pezzo «oggi» vale zero) | peggio della borsa per rischio (7,0% l'anno) |
| 173 | Il giorno fra azioni, al contrario del salto d'apertura | no | D, E (rende un terzo della notte per unità di rischio) | non aperto |
| 174 | Il modello ad alberi sulla notte, primo giro | no | serve alla 175 | non aperto |
| 175 | Segnale semplice più modello ad alberi sulla notte, 500 titoli grandi | no | la versione fissata non passa (t 1,18); il modello da solo sì, ma scelto dopo | meglio della borsa (13,8% e, il modello da solo, 20,2% l'anno) |
| 176 | La notte fra azioni scelta da un modello: prima su 1.000 titoli mai guardati, poi su tutti i 1.500 (V2) | no (promossa) | controllo passato (18,6% l'anno, 7 anni su 7); la V2 manca di 4 notti la quota di giorni buoni | meglio della borsa (29,8% l'anno oltre gli interessi contro 11,3%) |
| 177 | Il giorno fra azioni con il modello ad alberi | no | E (2022 e 2023 negativi) | non aperto |
| 178 | I pesi della notte: meglio uguali per tutti o dosati sul rischio? | no (restano uguali) | E (le varianti rendono meno) | non aperto |
| 179 | Lunedì comprare le azioni calme e vendere le agitate, venerdì al contrario, solo di giorno | no | E (−1,4% l'anno da sola, 3 anni buoni su 8) | non aperto |
| 180 | Uno SPY intero e sopra la notte fra azioni | no (la notte da sola fa meglio) | misura su periodi già visti | rende di più (26,8% contro 11,9%) ma scende di più (−20,6% contro −18,8%) |
| 181 | Il modello della notte, ma tenendo le azioni 5 giorni | no | E (−2,6% l'anno, 2 anni buoni su 7) | non aperto |
| 182 | Lo stop di notte sulla strategia di notte | no | E (toglie più di un terzo del guadagno, discesa uguale) | non aperto |
| 183 | Incassare di notte al 3% di guadagno con un ordine limite | no | E, revisore (contando solo gli scambi veri di borsa toglie 8 punti l'anno; 4-5 giorni buoni in più su 100) | non aperto |
| 184 | La strategia di notte con in più le notizie ufficiali delle società | no | E (33,6% contro 30,4% l'anno e discesa minore, ma la differenza può essere caso: t 1,45 contro 2 chiesto) | non aperto |
| 185 | Più SPY nei giorni in cui molte società pagano i dividendi insieme | no | E (19,0% contro 17,0% l'anno dal 2020, ma l'effetto sparisce: −11 punti nel 2024) | non aperto |
| 186 | Titoli di Stato legati all'inflazione quando la rivalutazione è già nota | no | E (−0,56% l'anno, 3 anni buoni su 9) | non aperto |
| 187 | La strategia di notte con in più il movimento delle società che descrivono la stessa attività (rifatta come 187 bis) | no | E (25,4% contro 30,4% della strategia di notte senza aggiunte) | non aperto |
| 188 | La strategia di notte rifatta per comprare e vendere solo poco prima della chiusura, tenendo le azioni un giorno intero | no | E (−9,1% l'anno contro 13,6% dello SPY: il guadagno della notte si perde di giorno e nelle spese) | non aperto |
| 189 | Misura: quanto dipende dal caso la strategia di notte (50 modelli con altri sorteggi, dati tolti a gruppi) | no | E (misura: 29,6% l'anno, fra 29,0% e 30,6%; il 60% del guadagno viene dal 2020 e dal 2021) | non aperto |
| 190 | Comprare dopo che un grande socio ha venduto un blocco di azioni (rifatta come 190 bis) | no | E (13,1% contro 14,5% l'anno; dopo la vendita il titolo non recupera) | non aperto |
| 191 | Farmaceutici comprati prima della data di decisione dell'agenzia dei farmaci (rifatta come 191 bis) | no | E (fermata ai controlli dei dati, nessun rendimento calcolato: le date lette dai documenti non erano abbastanza pulite) | non aperto |
| 192 | La strategia di notte solo quando la borsa è agitata, lo SPY quando è calma | no | E (28,4% contro 30,4% della strategia di notte da sola, e nel 2025-2026 7,5% contro 20,5%) | già visto |
| 193 | Misura: la strategia di notte con le spese vere delle aste | no | misura su periodi già visti (19,3% l'anno contro 13,5% dello SPY; senza il 2020 e il 2021 5,4% contro 9,9%) | 12,4% contro 11,9% dello SPY |
| 194 | La strategia di notte che sceglie i titoli togliendo prima la commissione | no | E (20,2% contro 19,3% l'anno: la differenza può essere caso) | già visto (13,0% contro 12,5%) |
| 195 | Comprare prima dei conti le società che in quel trimestre guadagnano di solito di più, al posto di parte dello SPY | no | E (17,1% contro 14,6% l'anno, ma discesa peggiore e tutto il di più viene dal 2024) | non aperto |
| 196 | Un modello che sceglie 100 titoli per il mese dopo con prezzi, bilanci, amministratori e vendite allo scoperto insieme | no | E (10,6% contro 14,5% l'anno; peggio di una scelta a caso) | non aperto |
| 197 | La strategia di notte con 10 titoli per lato invece di 25, con le spese vere delle aste | no (solo misura in avanti) | sul filo dell'esame (37,7% l'anno contro 13,5% dello SPY, discesa −12,4%); periodi già visti | già visto: 23,7% contro 11,9% dello SPY |
| 198 | Misura: la strategia di notte sul piano gratuito di Alpaca, con le quotazioni vere | no | misura (al prezzo ufficiale d'apertura guadagna, alle quotazioni del mattino perde) | già visto |
| 199 | La strategia di notte senza aste, uscendo al mattino con un ordine a prezzo fissato (rifatta come 199 bis) | no | E (−11,9% l'anno: gli ordini che non si eseguono perdono più di quanto la notte guadagna) | già visto (−23,1%) |
| 200 | Azioni privilegiate da 25 $ comprate a fine mese dal fondo che deve vendere | no | E (fermata ai conteggi, nessun rendimento calcolato: solo 26 ordini eseguiti in otto anni) | non aperto |
| 201 | Azioni privilegiate cadute mentre la loro società sta ferma, sopra uno SPY intero | no | E (6,4% contro 14,7% l'anno: il rimbalzo è quasi zero e comprarle costa molto) | non aperto |
| 202 | Misura: la strategia di notte con le spese di un altro intermediario (Interactive Brokers) | no | misura (regge solo con circa 50.000 $ o più) | già visto |
| 203 | Ogni gennaio le strategie andate meglio fino a quel giorno, messe insieme | no | E (2,9% contro 17,1% l'anno nel 2019-2024: rischiano poco e rendono poco, e alzarle con il debito costa troppo) | non aperto |
| 204 | Titoli di Stato oppure oro sopra lo SPY, scelti da come si muovono con la borsa | no | E (9,6% contro 10,6% l'anno nel 2006-2024: il costo del debito mangia il guadagno) | non aperto |
| 205 | Misura: nel demo la leva col debito o con un fondo già a leva (SSO) | no | misura, corretta il 28 dicembre (il fondo conviene a una strategia da sola, non al demo, dove il debito si compensa fra le strategie) | già visto (nel demo 13,3% col fondo contro 15,4% col debito) |
| 206 | Comprare le azioni uscite dagli indici S&P e tenerle un anno | no | E (12,1% contro 14,7% l'anno, con una discesa quasi doppia) | non aperto |
| 207 | Comprare le società appena uscite dal fallimento | no | E (troppo pochi casi: 20 in nove anni, nessun rendimento calcolato) | non aperto |
| 208 | La notte con i soli 10 titoli comprati, senza vendite allo scoperto | no | misura (batte lo SPY anche così, ma solo se si vende al prezzo ufficiale d'apertura) | già visto |
| 209 | Comprare dopo l'annuncio di un frazionamento delle azioni e tenere un anno | no | E (15,5% contro 14,6% l'anno, ma con una discesa più grande; il guadagno viene da pochi titoli) | non aperto |
| 210 | Scambiare le azioni di una grande società con quelle di una controllata, con lo sconto del 7% e la precedenza sotto 100 azioni | no | D (23,6% contro 14,4% l'anno, ma con una discesa più grande per un solo caso, marzo 2020; pochi casi, 17) | non aperto |
| 211 | Misura: gli stessi scambi insieme alle strategie del secondo demo invece che allo SPY | no | misura (24,4% contro 14,4% l'anno; la discesa è più piccola solo se si vende il giorno stesso della consegna; due casi fanno due terzi del vantaggio) | non aperto |
| 212 | Comprare i fondi chiusi il giorno dopo la scadenza della loro offerta di quote nuove a sconto | no | E (13,8% contro 14,5% l'anno, con una discesa più grande; date a caso fanno uguale) | non aperto |
| 213 | Ogni mese i settori, o le azioni, che negli anni prima sono andati meglio in quello stesso mese | no | E (8,1% contro 14,4% l'anno, con una discesa più grande; il caso fa meglio) | non aperto |
| 214 | Seguire le società con la sede nella stessa zona, di settori diversi, che si sono mosse prima | no | E (10,9% contro 15,1% l'anno) | non aperto |
| 215 | Tenere qualche giorno prima e dopo i conti trimestrali i titoli che di solito attirano più scambi in quei giorni | no | E (17,7% contro 14,7% l'anno, ma con una discesa più grande; il guadagno viene da due anni e da dieci titoli) | non aperto |
| 216 | Comprare piccole società che lasciano la borsa e pagano in contanti, a prezzo fisso, chi ha poche azioni | no | E (14,8% contro 14,4% l'anno: solo 7 casi in nove anni, quasi tutto il vantaggio da uno) | non aperto |
| 217 | Usare insieme le 12 strategie del paper, accendendo ogni mese quelle andate bene nell'ultimo anno | no | E (14,2% contro 14,6% l'anno; la discesa è molto più piccola, ma tenerle sempre tutte fa lo stesso) | non aperto |
| 218 | Usare insieme le 12 strategie del paper, scegliendole secondo il clima del mercato (in salita o in discesa, calmo o agitato) | no | E (14,8% contro 14,7% l'anno con metà discesa, ma due anni in perdita, 2018 e 2022, e un vantaggio che viene da tre anni) | non aperto |
| 219 | Comprare o vendere chi pubblica i conti oggi secondo quanto hanno sorpreso ieri le società grandi | no | E (+1,8% in otto anni contro +176,7%: le spese mangiano quasi tutto) | non aperto |
| 220 | Comprare l'azione dopo che la società ha emesso un'obbligazione che si può cambiare in azioni | no | E (16,2% contro 14,5% l'anno ma discesa peggiore; prese in un giorno qualunque le stesse azioni rendono uguale) | non aperto |
| 221 | Comprare le società che alzano le proprie previsioni | no | B (−6,5% l'anno: dopo l'annuncio il titolo rende meno della borsa) | non aperto |
| 222 | Il balzo della borsa all'apertura del terzo venerdì del mese, per le opzioni che scadono | no | E (4,0% contro 14,6% l'anno: il balzo c'era fino al 2020, poi è sparito) | non aperto |
| 223 | Tenere l'oro solo di notte | no | E (8,7% contro 14,6% l'anno: l'oro sale davvero di notte e non di giorno, ma due anni in perdita) | non aperto |
| 224 | Usare insieme le strategie del paper in un conto solo, con quelle di pochi giorni aggiunte solo nei loro giorni | no (promossa) | E (20,8% contro 14,8% l'anno con metà discesa, ma scende 1,4 punti più della regola sul VIX da sola: una condizione su otto; aperto lo stesso per decisione del proprietario) | meglio della borsa (17,5% contro 13,6% l'anno, discesa 15% contro 19%) |
| 225 | Comprare le società di farmaci prima della data in cui l'autorità decide sul loro farmaco | no | B (−0,7% l'anno: nessuna salita prima della decisione) | non aperto |
| 226 | Comprare dopo che un grande socio ha venduto il suo blocco di azioni | no | non calcolata: già provata (190 bis) | non aperto |
| 227 | Anticipare gli acquisti obbligati dei fondi indice quando l'S&P 500 aggiorna il numero di azioni | no | B (2,1% contro 14,4% l'anno: quanto i soldi fermi in banca) | non aperto |
| 228 | Uscire dalla borsa quando le società di elettricità e acqua vanno meglio del mercato | no | B (7,7% contro 14,6% l'anno e discesa peggiore: il segnale vale meno del caso) | non aperto |
| 229 | Comprare le società che annunciano una giornata con gli investitori | no | B (+13% in nove anni contro +235%: pochi casi, e più della metà va peggio della borsa) | non aperto |
| 230 | Comprare le azioni vendute per forza, riconosciute da chi ha gli stessi grandi proprietari | no | B (8,7% contro 15,2% l'anno e discesa del 57%: a caso si fa meglio 99 volte su 100) | non aperto |
| 231 | Alleggerire la borsa prima delle vendite obbligate dei fondi a rischio fisso | no | B (12,8% contro 14,4% l'anno e discesa peggiore: a caso si fa meglio 84 volte su 100) | non aperto |
| 232 | Comprare le azioni che di solito vanno meglio in quel giorno della settimana | no | B (4,7% contro 14,7% l'anno: a caso si fa sempre meglio) | non aperto |
| 233 | Comprare quello che comprano i piccoli investitori | in corso | in calcolo (dati in scarico per alcuni giorni) | non aperto |
| 234 | Comprare di notte le società estere che a New York costano meno che a casa loro | no | A (1,7% contro 14,6% l'anno: lo scarto rientra ma vale meno delle spese) | non aperto |
| 235 | Comprare protezione contro i crolli solo quando costa poco | no | D (17,7% contro 14,6% l'anno e un terzo di discesa in meno: manca di poco una probabilità, 0,76 invece di 0,80) | non aperto |
| 236 | Il rimbalzo del Nasdaq con la leva 2 | no | D (21,7% contro 14,4% l'anno, nessun anno in perdita nel 2016-2024; mancano di poco le due probabilità, 0,73 e 0,77 invece di 0,80) | non aperto |
| 237 | Le tartarughe: comprare sui massimi di 20 giorni, vendere sui minimi di 10 | no | C (9,2% contro 14,7% l'anno: dimezza la discesa, ma scegliere a caso rende di più 64 volte su 100) | non aperto |
| 238 | Bande di Bollinger: raddoppiare la borsa dopo un calo forte | no | E (17,3% contro 14,4% l'anno, ma in un crollo perde il 61%) | non aperto |
| 239 | Il doppio 7: comprare sul minimo di 7 giorni, vendere sul massimo di 7 | no | C (6,2% contro 14,4% l'anno: perde poco, rende poco) | non aperto |
| 240 | Uscire dalla borsa a −20% e rientrare a +5% | no | D (14,6% contro 14,4% l'anno: solo 3 uscite in nove anni, può essere fortuna) | non aperto |
| 241 | Quanto puntare con la formula di Kelly | no | C (3,1% contro 14,4% l'anno: punta troppo poco) | non aperto |
| 242 | L'incrocio delle medie a 50 e 200 giorni | no | B (10,3% contro 14,4% l'anno con la stessa discesa) | non aperto |
| 243 | Pacchetti piccoli di azioni pagati in contanti quando una società lascia la borsa | no | F (stessa idea della 216, già provata: non rifatta) | non aperto |
| 244 | Vendere allo scoperto chi avvisa che consegnerà il bilancio in ritardo | no | D (16,5% contro 14,4% l'anno e discesa minore, ma può essere fortuna: titoli a caso fanno altrettanto 8 volte su 100) | non aperto |
| 245 | Comprare il fondo rimasto indietro rispetto ai fondi uguali a lui | no | B (10,3% contro 14,7% l'anno: il fondo rimasto indietro quasi mai recupera) | non aperto |
| 246 | Comprare il fornitore quando il suo grande cliente è salito | no | D (14,7% contro 15,3% l'anno con discesa minore: il segnale c'è, ma debito e spese se lo mangiano) | non aperto |
| 247 | Fusioni pagate in azioni: comprare la società presa e vendere chi la compra | no | A (13,0% contro 14,4% l'anno: 50 occasioni in nove anni, e il debito costa più di quello che rendono) | non aperto |
| 248 | Comprare le società appena uscite dal fallimento | no | F (stessa idea della 207, già provata: non rifatta) | non aperto |
| 249 | Vendere chi deve rinnovare molti debiti quando le banche stringono | no | F (il dato manca per due società su tre: nessun rendimento calcolato, si riprova con più voci di bilancio) | non aperto |
| 250 | Comprare chi vende molto nei paesi dove la borsa è appena salita | no | B (12,4% contro 14,7% l'anno: scegliere a caso rende di più) | non aperto |
| 251 | Scommettere che la reazione ai conti dei vicini torni indietro | no | D (15,9% contro 14,7% l'anno ma scende un po' di più: poco meglio della borsa, non si distingue dalla fortuna) | non aperto |
| 252 | Comprare quando una società obbliga a trasformare le sue obbligazioni in azioni | no | D (16,3% contro 14,6% l'anno, ma con 39 casi in nove anni e un titolo solo che fa due terzi del vantaggio: fortuna) | non aperto |
| 253 | Comprare chi sta per entrare nell'indice delle piccole società, prima dei fondi | no | D (14,1% contro 14,4% l'anno: le entranti previste rendono come altre a caso, e meno della metà erano giuste) | non aperto |
| 254 | Comprare quello che il fondo delle azioni in corsa dovrà comprare | no | D (14,7% contro 14,4% l'anno: tutto il vantaggio viene da un mese solo, novembre 2020) | non aperto |
| 255 | Vendere chi deve rinnovare molti debiti quando le banche stringono, con più dati dai bilanci | no | B (11,2% contro 14,6% l'anno e discesa peggiore: chi ha molti debiti in scadenza sale di più, non di meno) | non aperto |
| 256 | Il rimbalzo dopo una brutta chiusura, su 13 fondi invece del solo Nasdaq | no | B, E (5,2% contro 14,4% l'anno e discesa del 54%: sugli altri fondi il rimbalzo rende poco più delle spese) | non aperto |
| 257 | Vendere allo scoperto le società che stanno finendo i soldi in cassa | no | F (dai bilanci non si capisce bene chi sta davvero finendo i soldi: 3 errori su 20 controllati, al massimo 2) | non aperto |
| 258 | La strategia della notte che impara ogni tre mesi invece di una volta l'anno | no | D (18,9% contro 17,8% l'anno dell'originale: il miglioramento non si distingue dal caso, e perde in due anni) | non aperto |
| 259 | Nei giorni di vendita di fine mese, comprare le azioni vicine al massimo e vendere le lontane | no | B (13,8% contro 14,6% l'anno e discesa peggiore: il vantaggio di fine mese viene tutto dal 2022) | non aperto |
| 260 | Meno borsa quando le notti dell'ultimo anno hanno reso troppo | no | D (16,5% contro 14,6% l'anno e discesa minore, ma con 5 cambi in nove anni; prima del 2016 perdeva nettamente contro la borsa) | non aperto |
| 261 | Comprare chi fa ricomprare in fretta le proprie azioni da una banca | no | F (troppo pochi casi: fra 10 e 35 l'anno, nessun rendimento calcolato) | non aperto |
| 262 | Comprare le azioni vendute per forza, riconosciute da chi ha gli stessi grandi proprietari | no | F (stessa idea della 230, già provata: non rifatta) | non aperto |
| 263 | Comprare le azioni salite piano piano, non a balzi | no | D (15,6% contro 14,6% l'anno ma scende un po' di più; salite lente o a balzi, è lo stesso) | non aperto |
| 264 | Scommettere che la reazione ai conti dei concorrenti torni indietro | no | F (stessa idea della 251, già provata: non rifatta) | non aperto |
| 265 | La strategia della paura a breve con titoli di Stato al posto dei contanti | no | B (12,6% contro 14,4% l'anno: i titoli di Stato rendono come i contanti e scendono di più) | non aperto |
| 266 | Meno borsa quando tutti i settori si muovono insieme, di più quando si slegano | no | B, E (10,1% contro 14,4% l'anno con la stessa discesa: l'avviso arriva quando il crollo è già avvenuto) | non aperto |
| 267 | Comprare le casse di risparmio appena diventate società per azioni | no | B (11,4% contro 14,6% l'anno: banche prese a caso rendono di più) | non aperto |
| 268 | Comprare prima quello che i fondi di settore a pesi uguali devono ricomprare ogni tre mesi | no | D, E (16,3% contro 14,4% l'anno e discesa minore, ma perde nel 2018 e nel 2022 e tre cambi su 35 fanno quasi tutto il guadagno) | non aperto |
| 269 | Comprare le azioni seguite dagli stessi analisti di quelle appena salite | no | F (i nomi degli analisti non ci sono gratis; giudizi solo per 6 società uscite dalla borsa su 234) | non aperto |
| 270 | Comprare i settori che vendono ai settori appena saliti | no | B (11,4% contro 14,6% l'anno: scegliere i settori a caso è lo stesso) | non aperto |
| 271 | Comprare chi è salito nel mese fra le azioni grandi più scambiate, e vendere chi è sceso | no | C (13,3% contro 15,3% l'anno, discesa −27,7% contro −33,7%) | non aperto |
| 272 | Comprare le azioni che salgono di notte e scendono di giorno più spesso del solito | no | B (14,6% l'anno come lo SPY, ma discesa −39,7% contro −33,7%) | non aperto |
| 273 | Comprare le società che incassano sempre più soldi in anticipo dai clienti | no | D (20,8% contro 14,7% l'anno, un solo anno in perdita, ma discesa −42,5% contro −33,7%: rende di più rischiando di più, e la differenza può ancora essere caso) | non aperto |
| 274 | Comprare le società che aumentano molto la spesa di ricerca | no | B (14,8% l'anno come lo SPY, ma discesa −47,9% contro −33,7%) | non aperto |
| 275 | Comprare le società con brevetti simili a quelle appena salite | no | B (12,7% contro 15,3% l'anno: comprare tutte le società con brevetti rende di più) | non aperto |
| 276 | Comprare le società con più attività quando sono salite quelle che ne fanno una sola | no | F (dai bilanci si riconoscono al massimo 34 società con più attività, ne servivano 100) | non aperto |
| 277 | Comprare le società dove i dipendenti si trovano meglio | no | D (15,7% contro 14,4% l'anno, ma scende di più e perde nel 2018 e nel 2022: il vantaggio può essere fortuna) | non aperto |
| 278 | Uscire dalla borsa solo quando la disoccupazione sale e il prezzo scende insieme | no | B (11,6% contro 14,4% l'anno, stessa discesa: quattro uscite, tutte sbagliate) | non aperto |
| 279 | Comprare o vendere la borsa ogni giorno secondo il tono delle notizie di 14 paesi | no | B (8,4% contro 14,7% l'anno: le notizie degli altri paesi peggiorano la scelta) | non aperto |
| 280 | Vendere le azioni che molti hanno venduto senza riuscire a consegnarle | no | F (il numero di azioni nei dati è sbagliato proprio nei casi decisivi; l'idea torna in coda misurata in un altro modo) | non aperto |
| 281 | Vendere le azioni non consegnate, misurate sugli scambi di ogni giorno | no | B (13,8% contro 14,6% l'anno: la parte venduta allo scoperto perde un po') | non aperto |
| 282 | Comprare un'azione appena la borsa la fa ripartire dopo averla fermata per un crollo | no | F (dai prezzi si riconoscono solo 7 pause su 10; l'elenco ufficiale gratuito comincia dal 2020) | non aperto |
| 283 | Uscire dalla borsa quando troppi scommettono sul ribasso di tutto il mercato | no | C, E (7,3% contro 14,6% l'anno e quattro anni in perdita: scommettere sul ribasso rende quasi zero) | non aperto |
| 284 | Vendere le società che pagano in azioni, nei giorni in cui i dipendenti possono venderle | no | B (+143% contro +240% in nove anni: in quei giorni le azioni salgono invece di scendere) | non aperto |
| 285 | Vendere le società entrate in borsa dalla porta di servizio (fuse con una società veicolo) | no | D (21,5% contro 14,6% l'anno e un solo anno in perdita; discesa peggiore di un soffio e una probabilità a 0,7995 su 0,80; il prestito vero di questi titoli non si conosce) | non aperto |
| 286 | Comprare le società che non cambiano il testo del bilancio | no | F (stessa idea della 25, già provata: non rifatta) | non aperto |
| 287 | Vendere le azioni che si fermano nella settimana prima dei conti | no | B (9,7% contro 14,7% l'anno: le azioni ferme prima dei conti salgono invece di scendere) | non aperto |
| 288 | Comprare le società che spendono di più per farsi ascoltare a Washington | no | F (i nomi dei moduli non si legano con sicurezza alle società: nessun guadagno calcolato) | non aperto |
| 289 | Vendere le azioni dove chi scommette al ribasso impiegherebbe molti giorni a uscire | no | F (stessa misura della 22, già provata: non rifatta) | non aperto |
| 290 | Comprare le grandi su cui quasi nessuno scommette al ribasso | no | F (stessa misura della 22, già provata: non rifatta) | non aperto |
| 291 | Comprare chi spende molto in ricerca rispetto a quanto vale in borsa | no | B, E (−0,7% contro +14,8% l'anno: chi spende molto in ricerca scende più della borsa) | non aperto |
| 292 | Comprare le grandi appena quotate prima che le comprino i fondi indice | no | D, E (17,2% contro 14,4% l'anno, ma perde nel 2016, 2022 e 2023 e può essere fortuna) | non aperto |
| 293 | Vendere le banche su cui aumentano i reclami dei clienti | no | B, E (−1,3% contro +14,7% l'anno: i reclami non dicono quale banca scenderà) | non aperto |
| 294 | Comprare le società che hanno un consigliere in comune con società che stanno salendo | no | B, E (5,3% contro 15,2% l'anno: sapere chi siede nei consigli non aiuta a scegliere) | non aperto |
| 295 | Vendere le società quando il revisore dubita per la prima volta che possano andare avanti | no | F (solo 50 casi in nove anni, ne servivano 150: non si può misurare) | non aperto |
| 296 | Tenere le azioni solo la notte in cui staccano la cedola | no | A, E (1,7% contro 14,6% l'anno: la tassa americana sulla cedola si mangia tutto il guadagno) | non aperto |
| 297 | Vendere un'azione prima del giorno in cui i dipendenti ricevono le loro, e ricomprarla dopo | no | B, E (−0,7% contro 14,4% l'anno: in quei giorni il prezzo non scende abbastanza) | non aperto |
| 298 | Comprare le azioni salite molto quando ripartono dopo una pausa (metodo di un trader, dai video) | no | A, E (7,5% contro 14,6% l'anno e scende del 55,7%: molte rotture tornano indietro e gli stop mangiano il guadagno) | non aperto |
| 299 | Comprare le azioni appena scese sotto i 5 dollari, quando chi è obbligato ha già venduto | no | B, E (3,7% contro 15,2% l'anno: chi scende sotto i 5 dollari recupera poco) | non aperto |
| 300 | Vendere le società a cui la SEC fa domande sui ricavi, quando le lettere diventano pubbliche | no | B, E (−4,0% contro 14,6% l'anno: dopo le lettere i titoli non scendono più degli altri) | non aperto |
| 301 | Comprare le società che stanno per pubblicare il loro trimestre migliore | no | F (stessa idea della 195, già provata: non rifatta) | non aperto |
| 302 | Comprare le società che ricomprano le proprie azioni, solo nelle settimane in cui possono farlo | no | B, E (−0,1% contro 14,8% l'anno: quel compratore non alza abbastanza il prezzo) | non aperto |
| 303 | Seguire i settori forti in certi giorni del mese e andare contro in altri | no | C, E (3,2% contro 14,6% l'anno: scende poco, ma il guadagno è piccolo e le spese ne mangiano gran parte) | non aperto |
| 304 | Comprare le società che ricevono più contratti dallo Stato | no | B, E (−6,3% contro 15,1% l'anno: chi riceve più contratti poi sale meno) | non aperto |
| 305 | Comprare un'azione che la borsa ha fermato perché crollava, appena riparte (elenco ufficiale delle pause) | no | B, E (−7,6% contro 15,7% l'anno dal 2019: dopo la pausa spesso scende ancora) | non aperto |
| 306 | Comprare le banche prudenti e vendere quelle che prestano troppo in fretta | no | B, E (−6,7% contro 14,6% l'anno: le banche che crescono in fretta sono salite di più) | non aperto |
| 307 | Comprare le società dove il dirigente che vende ogni anno stavolta non ha venduto | no | B, E (−2,3% contro 14,8% l'anno: chi tace rende meno di chi vende) | non aperto |
| 308 | Vendere le società che hanno dato azioni nuove in privato a pochi compratori | no | B, E (1,3% contro 14,6% l'anno, cinque anni in perdita; con il prestito a lotti perde quasi tutto) | non aperto |
| 309 | Vendere le società che annunciano una svalutazione pesante | no | B, E (−2,4% contro 14,4% l'anno: dopo l'annuncio non scendono più delle altre) | non aperto |
| 310 | Comprare le società che inquinano di più e vendere quelle che inquinano meno, nello stesso settore | no | B, E (−2,9% contro 14,6% l'anno: fra chi inquina di più e di meno non c'è differenza) | non aperto |
| 311 | Comprare le società che decidono di chiudere e restituire i soldi ai soci | no | F (solo 15 casi in nove anni, ne servivano 20) | non aperto |
| 312 | Vendere in giornata le piccole società che aprono in forte rialzo e hanno azioni nuove pronte da vendere | no | D, E (6,0% contro 15,2% l'anno; guadagna solo sui titoli che non si trovano in prestito) | non aperto |
| 313 | Comprare a inizio mese quello che i fondi a regole devono comprare e vendere quello che devono vendere | no | C, E (2,95% contro 15,4% l'anno: l'effetto è troppo piccolo) | non aperto |
| 314 | Seguire l'ultima mezz'ora del fondo sulla paura (VIXY) quando altri fondi sono obbligati a comprare o vendere | no | A, B, E (−4,7% contro 14,4% l'anno: per operazione guadagna circa zero, meno delle spese) | non aperto |
| 315 | Comprare le società che assumono più specialisti stranieri | no | C, E (2,8% contro 14,6% l'anno; senza copertura rende di più ma scende molto peggio della borsa) | non aperto |
| 316 | Comprare le società che finanziano più candidati alle elezioni | no | B, E (−5,75% contro 14,6% l'anno: salgono meno della borsa) | non aperto |
| 317 | Vendere la borsa nei giorni in cui lo Stato incassa molti soldi dal mercato | no | B, E (0,4% contro 14,6% l'anno: in quei giorni la borsa va come negli altri) | non aperto |
| 318 | Vendere le società che annunciano di cercare un compratore | no | F (le frasi cercate trovano soprattutto altro: 20 annunci veri su 50) | non aperto |
| 319 | Vendere le società che scrivono di essere sotto indagine della SEC | no | C, E (3,7% contro 14,4% l'anno: il segnale non sembra a caso, ma i casi sono troppo pochi) | non aperto |
| 320 | Vendere le azioni delle società appena entrate in fallimento | no | F, E (solo 7 casi in nove anni: la borsa le sospende subito) | non aperto |
| 321 | Comprare i titoli che la legge ha appena protetto dalle vendite allo scoperto e vendere quelli rimasti senza protezione | no | A, B, E (−15,7% contro 14,4% l'anno: il divieto non aiuta il titolo, nemmeno senza spese) | non aperto |
| 322 | Comprare i titoli nominati nelle stesse notizie di altri che sono appena saliti | no | B, E (−14,0% contro 14,4% l'anno: perde anche senza spese) | non aperto |
| 323 | Comprare chi viene acquistato con azioni invece che con soldi | no | F (doppione della 247, non calcolata) | non aperto |
| 324 | Vendere quando i grandi compratori privati ricevono il permesso di rivendere le loro azioni | no | C, E (5,7% contro 14,4% l'anno, discesa più piccola; perde in quattro anni) | non aperto |
| 325 | Comprare le società nella stagione in cui vendono poco e vendere quelle nella stagione in cui vendono molto | no | B, E (−15,3% contro 14,7% l'anno: la stagione bassa rende meno, non di più) | non aperto |
| 326 | Vendere i titoli saliti insieme a un'ondata di curiosità su Wikipedia | in corso | in coda (scarico delle visite) | non aperto |
| 327 | Comprare le società andate male prima della loro assemblea dei soci | no | B, E (−0,8% contro 14,4% l'anno: si muovono quasi come le altre piccole) | non aperto |
| 328 | A novembre comprare i titoli in perdita che i fondi comuni hanno venduto per le tasse | no | C, E (4,1% contro 14,6% l'anno, discesa più piccola; perde in tre anni) | non aperto |
| 329 | Comprare chi chiude appena sopra un dollaro intero, vendere chi chiude appena sotto | no | A, B, E (−12,1% contro 15,2% l'anno: anche senza spese l'effetto non c'è) | non aperto |
| 330 | Scommettere sul ritorno indietro dei movimenti fatti da tanti piccoli scambi | no | E (11,2% contro 14,6% l'anno, discesa −58%: il segnale c'è, ma scende troppo e vive solo senza scarto di prezzo) | non aperto |
| 331 | Vendere dopo i grandi regali di azioni fatti dai dirigenti | no | B, E (−5,2% contro 14,4% l'anno: dopo i regali i titoli salgono, non scendono) | non aperto |
| 332 | Comprare i titoli difficili da prestare poco prima della cedola, quando chi li ha prestati li richiama | no | A, B, E (−2,5% contro 14,8% l'anno: il rialzo prima della cedola è troppo piccolo) | non aperto |
| 333 | Comprare i titoli difficili da prestare prima della data che dà il voto in assemblea | no | F (la data non si prevede abbastanza bene: nessun guadagno calcolato) | non aperto |
| 334 | Scommettere sul rimbalzo dei movimenti dei tre giorni prima dei conti | no | E (5,0% contro 14,4% l'anno: il rimbalzo c'è ma è troppo piccolo) | non aperto |
| 335 | Comprare i titoli di moda prima dei conti e venderli allo scoperto dopo | no | E (5,1% contro 14,6% l'anno; perde in due anni: venderli dopo i conti non rende) | non aperto |
| 336 | Scommettere contro la reazione che la società aveva avuto ai conti precedenti | no | E (2,8% contro 14,4% l'anno, discesa −50%; perde in tre anni) | non aperto |
| 337 | Scommettere di notte contro la spinta che i fondi a leva danno ai settori in chiusura | no | B, E (−11,5% contro 14,4% l'anno: di notte il movimento continua invece di tornare indietro) | non aperto |
| 338 | Scegliere le società americane di elettronica dai ricavi mensili dei fornitori di Taiwan | in corso | in coda (scarico dei dati) | non aperto |
| 339 | Comprare le società che qualcuno ha proposto di comprare, prima del contratto | no | F (solo 41 casi in nove anni: troppo pochi per giudicare) | non aperto |
| 340 | Comprare dopo l'annuncio di una cedola straordinaria | no | F (328 casi in nove anni, ne servivano 500) | non aperto |
| 341 | Seguire le notizie ufficiali uscite a borsa aperta, fino alla chiusura | no | F (solo 25 casi in nove anni: le notizie ufficiali a borsa aperta quasi non muovono i titoli) | non aperto |
| 342 | Vendere le società da cui un consigliere se ne va di colpo | no | A, E (0,05% contro 14,4% l'anno: l'effetto c'è ma il prestito costa tre volte tanto) | non aperto |
| 343 | Seguire il petrolio nell'ultima mezz'ora dei giorni in cui escono le scorte | no | A, B, E (−3,3% contro 14,4% l'anno: l'ultima mezz'ora non segue la notizia) | non aperto |
| 344 | La regola sul VIX con più borsa nei giorni calmi e meno in quelli agitati | no | C, E (13,0% contro 14,4% l'anno: la dose toglie più guadagno che rischio; l'originale fa 17,3%) | non aperto |
| 345 | Comprare le società i cui dirigenti parlano più sereno di prima, vendere quelle più cupe | no | A, B, E (−0,8% contro 14,4% l'anno: nelle società grandi il tono non dice quasi niente) | non aperto |
| 346 | Le quattro strategie accese in un conto solo | no | D (39,3% contro 13,7% l'anno, in perdita solo il 2018, −1,1%; nel 2025-2026 manca una condizione su quattro, per un soffio) | meglio della borsa (24,0% contro 13,6% l'anno, discesa 14,4% contro 18,8%) |
| 347 | Comprare la società madre o la figlia quotata che resta indietro e vendere l'altra | no | E (4,8% contro 14,6% l'anno, discesa −48%: lo scarto spesso si allarga invece di rientrare) | non aperto |
| 348 | La notte con il modello coperta con la borsa al posto dei titoli venduti | no | C, E (16,2% l'anno contro 23,2% dell'originale: i titoli venduti valgono più della loro commissione) | non aperto |
| 349 | Comprare i titoli da 25 dollari appena nati prima che li debbano comprare i fondi | no | A (0,2% contro 14,4% l'anno: il piccolo guadagno se lo mangiano le spese) | non aperto |
| 350 | La notte con il modello con più soldi quando la borsa è agitata | no (promossa) | E (34,1% contro 13,6% l'anno; in perdita solo il 2018, −2,9%: rispetta la base del proprietario, nessun anno in perdita dal 2021; è soprattutto più leva) | meglio della borsa (18,1% contro 11,9% l'anno, discesa 9,5% contro 18,8%) |
| 351 | Comprare la sera chi crolla senza notizie della società e vendere al mattino | no | B (−18,4% contro 14,7% l'anno: il prezzo la mattina dopo non torna su) | non aperto |
| 352 | Vendere la società quando il suo socio chiude l'accordo | no | F (57 casi in nove anni, ne servivano 60) | non aperto |
| 353 | Comprare le azioni dove le macchine cancellano poche proposte | no | B (−9,8% contro 14,8% l'anno) | non aperto |
| 354 | Vendere le azioni appena nate quando le banche smettono di sostenerle | no | B (−2,1% contro 14,4% l'anno) | non aperto |
| 355 | Vendere le società dove il sindacato vince le elezioni | in corso | in coda (casi ancora da contare) | non aperto |
| 356 | Vendere le società che vendono azioni nuove in borsa un po' alla volta | in corso | in coda (ferma, da sbloccare) | non aperto |
| 357 | Vendere le società che arrivano in borsa dal mercato fuori borsa | no | E (2020 in perdita; 13,1% contro 14,4% l'anno) | non aperto |
| 358 | Vendere quando un fondo consegna le azioni ai suoi soci, che poi le vendono | no | B (−3,2% contro 14,4% l'anno) | non aperto |
| 359 | Comprare le azioni appena nate prima che i fondi indice debbano farlo | no | B (−8,9% contro 14,4% l'anno) | non aperto |
| 360 | Seguire i voti dei senatori sulle leggi che toccano un settore | in corso | in coda (casi da contare) | non aperto |
| 361 | La regola sul VIX con una misura più precisa dei movimenti della borsa | no | C (16,5% contro 15,4% l'anno della borsa, ma meno dell'originale; 2022 in perdita) | non aperto |
| 362 | Comprare le società appena dopo che hanno venduto azioni nuove | no | B, E (0,2% contro 14,4% l'anno: dopo la vendita di azioni nuove il titolo non risale) | non aperto |
| 363 | Comprare molto in basso le azioni appena crollate, e vendere al recupero | no | B (0,9% contro 14,6% l'anno; discesa −56,3%) | non aperto |
| 364 | Vendere in alto le fiammate dei titoli più nervosi | no | C, E (0,1% contro 14,8% l'anno; discesa −97,7%, quasi tutta da un titolo solo, GameStop nel 2021) | non aperto |
| 365 | Un programma che inventa da solo le formule e ne unisce molte | no | B, E (5,4% contro 14,7% l'anno; le formule non valgono più di quelle trovate su dati mescolati) | non aperto |
| 366 | Comprare nel panico della mattina le azioni salite troppo in fretta | no | C, E (8,4% contro 14,4% l'anno; cinque anni in perdita, pochi casi) | non aperto |
| 367 | Comprare chi apre molto giù e poi risale al minimo di ieri | in corso | in coda (ferma, serve il sì del proprietario) | non aperto |
| 368 | Un modello che impara quali azioni si muovono insieme e chi si muove prima | in corso | in calcolo | non aperto |
| 369 | Tutti gli indicatori tecnici messi insieme a uno, due e tre | no | B, E (2,3% contro 14,4% l'anno: su 42.800 regole, le migliori di ieri domani rendono come il caso) | non aperto |
| 370 | Una rete che guarda il disegno del grafico e sceglie le azioni | in corso | in coda | non aperto |
| 371 | Una rete che impara quando un titolo staccato dai suoi simili torna | in corso | in coda | non aperto |
| 372 | Ricerca libera nei dati: minuti, aste, notti e primi giorni | in corso | in calcolo | non aperto |
| 373 | Ricerca libera nei dati: tutti i dati del giorno insieme | in corso | in calcolo | non aperto |
| 374 | Le strategie di fondi usate insieme, eseguibili con 10.000 $ | no | D (31,2% contro 14,4% l'anno senza anni in perdita, ma nel 2025-2026 scende più della borsa) | rende di più ma scende di più (15,4% contro 13,6% l'anno, discesa 23,7% contro 18,8%) |
| 375 | Misura: quanto costa davvero comprare e vendere i fondi che usiamo | — | misura: su SPY, QQQ e titoli di Stato il costo vero è da 7 a 11 volte più basso di quello usato nei conti | — |
| 376 | Le prove su SPY e Nasdaq che comprano e vendono spesso, rifatte con le spese vere | no | B, E (con le spese vere migliorano fino a 20 punti l'anno, ma nessuna batte la borsa: il guadagno prima delle spese era troppo piccolo) | non aperto |


## I numeri della versione migliore di ogni prova (2016-2024)

Calcolati il 17 dicembre 2026 sulle 2.084 serie giornaliere salvate dalle prove (elenco in `ricerca/prova_076/universo.csv`), con lo stesso
programma che le legge per la prova 76. Per ogni prova si mostra la versione con lo Sharpe più alto: è la più favorevole, quindi i numeri
sono più belli del vero (si sceglie la migliore dopo averle viste tutte).

Come leggere le colonne:
- **Sharpe oltre i contanti**: guadagno per unità di rischio, tolti gli interessi che i soldi fermi avrebbero preso. La borsa tenuta fa 0,73.
- **Annuo sul conto**: quanto è cresciuto il conto in media ogni anno, interessi compresi.
- **Discesa max**: la perdita più grande dal punto più alto.
- **Giorni in guadagno**: su quanti giorni con una posizione aperta il guadagno è stato positivo (il «win rate» giornaliero; il numero di
  operazioni vinte non è salvato per tutte le prove).
- **Anni**: guadagno o perdita del conto in quell'anno, in punti percentuali. Vuoto = la prova non copre quell'anno.

- **Anni chiusi, visti dopo (2025, 2026, Sharpe 2025-26)**: le colonne dopo il segno ┃. Il periodo chiuso (dal 2 gennaio 2025 all'11 dicembre
  2026) aperto per tutte il 17 dicembre, con la versione fissata prima in `ricerca/CHIUSO_TUTTE.md` e lo stesso codice
  (`ricerca/prova_NNN/risultati/chiuso_2025_2026.csv`). 2025 e 2026 sono composti sul conto; lo Sharpe è oltre i contanti. La borsa sugli stessi
  giorni fa 0,46; dove i giorni sono altri è scritto accanto «(borsa …)». 46 e 47: il dato finisce a dicembre 2025 (12 mesi). 85: fino al 30/11/2026.

«004->039» vuol dire la prova 4 rifatta nella 39 con i costi misurati. Le prove 1, 2, 46, 47 hanno salvato solo le misure riassunte (sono
nel registro; in tabella c'è solo lo Sharpe del 2016-2024, scritto nel loro `CHIUSO_2025_2026.md`), le 9, 24, 25, 44, 52, 70, 72, 77, 79 non hanno risultati (dati mancanti), la 30 è una misura dei costi. Le 76-85 sono
state aggiunte il 17 dicembre 2026 con lo stesso calcolo, dalle serie salvate nella cartella `risultati/` di ciascuna (tutte sul conto, interessi
compresi; controlli e placebo esclusi); le 77 e 79 non hanno serie. Le righe 63, 64, 66 e 67 sono state corrette lo stesso giorno (nota sotto la tabella).

| # | Versione migliore (file) | Sharpe oltre i contanti | Annuo sul conto | Discesa max | Giorni in guadagno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | ┃ anni chiusi, visti dopo → | 2025 | 2026 | Sharpe 2025-26 oltre i contanti |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 QQQ, con costi (solo lo Sharpe: serie non salvata) | 0,34 | — | — | — |  |  |  |  |  |  |  |  |  | ┃ | +9,9 | +4,6 | 0,28 |
| 2 | 3 T-4 -> 3o giorno, con costi (solo lo Sharpe: serie non salvata) | 0,52 | — | — | — |  |  |  |  |  |  |  |  |  | ┃ | +3,9 | +15,5 | 0,71 |
| 3 | rendimenti_variante_3 · netto | 0,09 | +2,4% | -22,9% | 50,9% (2203 giorni) | -3,1 | +4,3 | +4,1 | +2,2 | -8,5 | +6,3 | -8,9 | +13,1 | +14,2 | ┃ | +3,9 | +10,4 | 0,46 |
| 004->039 | p4_misurato_variante3 · rendimento | 0,55 | +7,6% | -26,9% | 50,2% (921 giorni) | +0,3 | -0,2 | -0,4 | -4,2 | +34,1 | +3,6 | +26,3 | +7,7 | +6,3 | ┃ | +9,8 | +0,0 | 0,14 |
| 5 | rendimenti_variante_3 · netto | 0,39 | +4,3% | -8,1% | 53,1% (64 giorni) |  |  | +1,1 | -0,5 | +3,3 | +1,3 | +0,7 | +5,2 | +16,6 | ┃ | -1,9 | -6,1 | -1,08 |
| 006->039 | p6_misurato_W252 · mis | -1,82 | -10,1% | -60,0% | 42,4% (2036 giorni) | -0,8 | -11,3 | -16,3 | -18,1 | -1,4 | -3,7 | -8,8 | -17,1 | -1,9 | ┃ | -1,1 | +4,0 | -0,05 |
| 7 | serie_v3_scritti · rendimento_netto | 0,36 | +6,9% | -60,4% | 48,8% (2106 giorni) | -14,8 | -13,1 | -15,8 | -9,7 | -17,6 | +38,5 | +103,0 | +34,4 | +3,5 | ┃ | +3,3 | +10,6 | 0,26 |
| 8 | rendimenti_3_ufficiale · netto | -1,39 | -3,8% | -29,7% | 42,3% (977 giorni) |  | -2,7 | -3,9 | -2,1 | -5,9 | -10,0 | -7,2 | +3,6 | -1,2 | ┃ | -1,4 | -2,1 | -1,79 (borsa 0,37) |
| 10 | serie_yahoo_2 · netto | 0,07 | +2,2% | -12,5% | 49,5% (1010 giorni) | -2,1 | +2,1 | -1,0 | -1,5 | +7,6 | +0,8 | +1,1 | +5,7 | +7,8 | ┃ | +3,8 | +7,0 | 0,24 |
| 11 | serie_variante_2 · rendimento_netto | -0,04 | +1,3% | -14,8% | 49,5% (2264 giorni) | +0,3 | -1,5 | +4,1 | +1,3 | +12,2 | -9,2 | +12,0 | -3,6 | -1,8 | ┃ | -5,8 | -22,6 | -2,17 |
| 12 | serie_2 · meta | 0,22 | +3,9% | -22,2% | 51,7% (2063 giorni) | +1,3 | +11,6 | +0,4 | -7,5 | +7,0 | +8,8 | +3,4 | -10,3 | +21,0 | ┃ | +13,8 | +32,4 | 0,86 |
| 13 | serie_1 · netto | 1,17 | +10,5% | -9,1% | 56,0% (2036 giorni) | +1,2 | +9,3 | +3,0 | +1,1 | +20,8 | +17,9 | +12,1 | +1,7 | +19,6 | ┃ | +20,1 | +25,2 | 1,04 |
| 14 | serie_variante_2 · netto | -8,06 | -21,3% | -88,2% | 24,9% (2245 giorni) | -21,4 | -23,0 | -19,5 | -22,8 | -22,5 | -21,8 | -23,0 | -17,0 | -18,9 | ┃ | -11,6 | -15,2 | -3,22 |
| 15 | rendimenti_variante_2 · netto | -0,32 | +0,9% | -13,6% | 47,2% (1761 giorni) |  |  | +0,2 | +0,1 | -9,0 | +7,1 | +8,0 | -1,1 | +2,2 | ┃ | +1,4 | +2,0 | -0,38 |
| 16 | serie_1 · netto | 0,13 | +2,8% | -37,4% | 53,5% (2012 giorni) |  | -1,3 | +6,3 | -7,3 | -7,6 | +12,3 | +30,5 | -17,9 | +15,7 | ┃ | -6,6 | +1,7 | -0,23 |
| 17 | serie_v3_peso1_senza_leva · 0 | 0,22 | +2,6% | -3,8% | 63,4% (71 giorni) | -1,1 | +0,4 | +3,6 | +0,5 | +5,3 | -1,4 | +11,2 | +2,0 | +3,4 | ┃ | -0,1 | +0,4 | -2,91 |
| 018->039 | serie_nette · 2 tendenza K252 S21  | 0,41 | +8,1% | -28,9% | 53,7% (2006 giorni) |  | +1,0 | -1,8 | +3,2 | +24,7 | -5,5 | +22,2 | +1,9 | +23,4 | ┃ | +24,7 | -2,1 | 0,37 |
| 19 | serie_nette · VWAP | 0,81 | +4,1% | -2,0% | 55,9% (1433 giorni) | +1,3 | +0,1 | +3,6 | +1,8 | +12,4 | +3,9 | +2,4 | +4,7 | +6,0 | ┃ | -5,0 | +6,0 | -0,51 (borsa 0,42) |
| 20 | serie_nette · CAL (lunga sullo SPY: tipo C0, corretta) | 0,91 | +9,9% | -13,3% | 51,7% (801 giorni) | +9,8 | +9,6 | +12,0 | +12,8 | +22,6 | +7,9 | -2,6 | +12,6 | +6,2 | ┃ | +17,5 | +5,3 | 0,83 |
| 021->039 | serie_nette · ASIMM | 0,33 | +5,0% | -34,6% | 51,7% (1991 giorni) |  | +22,4 | -6,8 | +1,3 | -9,7 | -3,6 | +9,0 | +19,1 | +12,1 | ┃ | +31,1 | +31,8 | 2,62 |
| 22 | serie_nette · RIACQUISTI | 0,97 | +7,2% | -5,9% | 51,6% (2138 giorni) | +8,0 | +0,9 | +6,8 | +9,5 | +4,1 | +9,4 | +5,1 | +11,5 | +6,0 | ┃ | +4,1 | +2,3 | -0,01 |
| 23 | serie_nette · RIACQUISTI_PULITI | 0,39 | +4,6% | -11,3% | 50,2% (2138 giorni) | +10,6 | +1,8 | +0,3 | +7,7 | -0,5 | +7,4 | +5,5 | +3,9 | +2,5 | ┃ | +2,7 | +1,9 | -0,09 |
| 26 | serie_nette · VENERDI | 0,11 | +2,4% | -14,7% | 50,2% (2200 giorni) | +0,1 | +0,4 | +2,8 | +2,9 | -2,4 | +4,8 | -5,9 | +10,1 | +9,4 | ┃ | +2,6 | +3,6 | -0,53 |
| 27 | serie_nette · SC_13D | 0,55 | +2,1% | -0,0% | 75,0% (4 giorni) | +0,2 | +1,7 | +1,9 | +2,1 | +0,4 | +0,0 | +2,0 | +5,2 | +5,1 | ┃ | +4,1 | +3,6 | non misurabile (0 giorni con posizione) |
| 28 | serie_nette · G miscele classi (inverso_volatilita_63, SPY TLT GLD: tipo C0, corretta) | 0,71 | +8,4% | -22,4% | 54,8% (2264 giorni) | +8,3 | +15,4 | -1,5 | +19,1 | +19,1 | +6,6 | -16,0 | +15,0 | +15,0 | ┃ | +22,3 | -1,1 | 0,62 |
| 29 | serie_nette · b media dei segni  | -0,65 | -4,6% | -34,1% | 48,8% (1656 giorni) |  |  | -0,4 | -2,3 | -18,5 | -10,4 | +12,0 | -5,9 | -1,8 | ┃ | -7,2 | +9,1 | -0,25 |
| 031->039 | serie_nette · 1 rimbalzo K3 | 0,42 | +5,2% | -22,1% | 49,5% (2196 giorni) | -1,2 | +1,4 | +0,8 | -2,5 | +25,4 | +1,4 | +13,8 | +1,9 | +6,9 | ┃ | +7,4 | +11,6 | 0,55 |
| 32 | serie_nette · A acquisti | 0,38 | +4,8% | -16,5% | 50,1% (2216 giorni) | +2,9 | +6,0 | -6,6 | +4,5 | +5,2 | +11,8 | +12,3 | +6,2 | +2,1 | ┃ | — | — | non rifatta (errore nel codice della prova) |
| 33 | serie_nette · B residuo | -0,22 | +1,9% | -1,7% | 48,3% (2002 giorni) |  | -0,8 | -0,1 | +2,9 | +0,3 | -0,8 | +2,1 | +6,6 | +5,4 | ┃ | +6,5 | +2,4 | 0,28 |
| 34 | serie_nette · B premio | 1,08 | +16,9% | -16,8% | 53,4% (1973 giorni) | +8,6 | +19,4 | -3,4 | +22,2 | +32,5 | +26,4 | +0,1 | +24,9 | +27,2 | ┃ | +7,0 | +13,1 | 0,44 |
| 35 | serie_nette · A IBS | 0,82 | +11,0% | -13,2% | 61,0% (415 giorni) | +0,4 | +5,3 | +8,5 | +16,0 | +14,3 | +11,3 | +17,9 | +15,9 | +10,6 | ┃ | -2,1 | +7,2 | -0,10 |
| 36 | serie_nette · V2_maggioranza_9_su_17 | 0,90 | +14,5% | -19,5% | 53,7% (2008 giorni) | +12,1 | +21,9 | +2,8 | +15,8 | +26,6 | +26,8 | -11,4 | +20,3 | +21,0 | ┃ | +10,5 | +6,9 | 0,37 |
| 37 | serie_nette · 1_di_serie | -0,34 | -3,7% | -48,6% | 42,4% (2245 giorni) | -16,6 | +0,9 | -14,9 | -16,1 | +2,4 | +8,9 | -21,3 | +11,1 | +21,8 | ┃ | -20,7 | -12,5 | -1,24 |
| 38 | serie_nette · 5_oversold_bounce | -0,04 | +0,6% | -38,4% | 42,3% (1589 giorni) | +5,5 | -4,9 | -32,1 | +9,1 | +20,7 | -1,1 | -4,3 | +13,0 | +10,4 | ┃ | +17,5 | +17,4 | 0,99 |
| 40 | serie_nette · X2_TLT | 0,98 | +16,5% | -22,7% | 54,9% (2259 giorni) | +13,0 | +22,1 | +2,3 | +17,7 | +32,0 | +27,3 | -9,2 | +26,1 | +23,7 | ┃ | +6,0 | +4,7 | 0,17 |
| 41 | serie_nette · V5_ordine_apertura_w36 | 0,87 | +13,7% | -20,0% | 55,3% (2217 giorni) | +8,8 | +21,4 | -0,8 | +17,1 | +20,5 | +29,3 | -12,2 | +23,8 | +21,8 | ┃ | +8,6 | +1,0 | 0,13 |
| 42 | serie_nette · V1_media_M50 | 0,61 | +8,8% | -28,9% | 53,8% (2222 giorni) | +6,2 | +16,6 | -3,7 | +12,7 | +24,2 | +24,6 | -23,3 | +14,4 | +17,3 | ┃ | +11,9 | +12,3 | 0,78 |
| 43 | serie_nette · V5_SOXL_SOXS_mensile | 0,46 | +9,8% | -28,6% | 46,5% (2264 giorni) | +0,5 | -1,5 | +10,7 | -12,7 | +53,4 | +26,3 | +4,9 | -16,2 | +42,4 | ┃ | +34,2 | -31,3 | 0,14 |
| 45 | serie_nette · mensile | 0,24 | +3,3% | -13,6% | 38,7% (432 giorni) | +9,3 | -0,7 | +8,4 | +0,5 | -8,6 | +2,4 | +2,6 | +6,5 | +11,1 | ┃ | +5,3 | +4,9 | 0,27 |
| 46 | Mom6mJunk · V-B, serie mensile (solo lo Sharpe) | 0,81 | — | — | — |  |  |  |  |  |  |  |  |  | ┃ | +11,2 | — | 0,36 (12 mesi; borsa 1,16) |
| 47 | M3 · V-B, serie mensile (solo lo Sharpe) | 0,46 | — | — | — |  |  |  |  |  |  |  |  |  | ┃ | +6,8 | — | 0,30 (12 mesi; borsa 1,16) |
| 49 | rendimenti_giornalieri · 7 | 0,43 | +6,0% | -25,1% | 52,8% (2258 giorni) | +8,4 | +6,5 | -3,2 | +23,7 | -2,4 | -21,7 | +9,8 | +21,2 | +20,5 | ┃ | +12,8 | +3,7 | 0,49 |
| 50 | serie_nette · B3_VIX9D_sopra_VIX_fuori | 0,74 | +10,3% | -16,9% | 50,9% (1859 giorni) | +11,7 | +16,0 | +1,6 | +16,2 | +19,3 | +18,3 | -8,5 | +13,6 | +7,1 | ┃ | +25,4 | +0,4 | 0,74 |
| 51 | serie_nette · 12_C_H10_spy | -0,36 | -1,4% | -27,5% | 50,1% (1489 giorni) |  |  |  | -1,2 | -18,8 | +1,2 | +6,4 | +1,8 | +4,3 | ┃ | +3,2 | +6,0 | 0,12 |
| 53 | rendimenti_giornalieri · 8 | 0,65 | +11,9% | -33,7% | 53,6% (1935 giorni) | +19,5 | +15,6 | -13,2 | +34,3 | +0,9 | +24,7 | -6,5 | +16,4 | +24,6 | ┃ | +15,0 | +2,7 | 0,36 |
| 54 | rendimenti_giornalieri · 1 (solo in giornata: tipo E, corretta) | 0,07 | +2,2% | -10,1% | 51,5% (229 giorni) | -0,6 | +2,0 | -8,5 | +2,7 | +9,6 | -5,4 | +5,3 | +10,9 | +5,2 | ┃ | +3,6 | +4,6 | 0,09 |
| 55 | rendimenti_giornalieri · 1 | 0,77 | +11,5% | -19,0% | 54,9% (1593 giorni) |  | +15,0 | +1,3 | +21,4 | +17,6 | +28,7 | -17,1 | +4,8 | +24,9 | ┃ | +10,8 | -6,9 | -0,11 |
| 56 | rendimenti_giornalieri · 4 | 0,74 | +12,3% | -24,4% | 53,5% (1981 giorni) | +10,9 | +16,0 | +2,5 | +15,8 | +20,6 | +26,2 | -17,0 | +26,2 | +16,3 | ┃ | +18,5 | +7,9 | 0,61 |
| 57 | rendimenti_giornalieri · 4 (solo in giornata: tipo E, corretta) | 0,70 | +7,2% | -23,5% | 53,0% (491 giorni) | +4,3 | -0,2 | +26,5 | +5,5 | +18,8 | +2,0 | -12,7 | +6,9 | +18,4 | ┃ | -0,4 | +10,2 | 0,16 |
| 58 | rendimenti_giornalieri · V1_SVXY_calma | 0,25 | +3,7% | -14,1% | 53,9% (1470 giorni) | +21,8 | +26,2 | -1,4 | -2,8 | +1,3 | -2,1 | -5,8 | +9,6 | -8,0 | ┃ | +3,0 | -0,9 | -0,61 |
| 59 | rendimenti_giornalieri · 2 | -0,11 | +1,6% | -7,3% | 44,8% (355 giorni) | +0,1 | +0,6 | +2,2 | +1,0 | +7,9 | -2,3 | -3,2 | +5,1 | +3,0 | ┃ | +6,7 | +6,1 | 1,06 |
| 60 | rendimenti_giornalieri · V2 | 0,86 | +13,0% | -21,3% | 56,4% (2258 giorni) | +16,0 | +21,8 | -5,0 | +25,5 | +5,2 | +27,9 | -14,8 | +25,2 | +24,0 | ┃ | +10,2 | +4,0 | 0,30 (borsa 0,44) |
| 61 | rendimenti_giornalieri · V2_126_lunghe_e_cort | 0,22 | +3,6% | -19,2% | 52,1% (2264 giorni) | +4,2 | -5,8 | -3,4 | +12,8 | +21,0 | +5,3 | +13,8 | -12,5 | +0,9 | ┃ | +0,9 | +10,7 | 0,24 |
| 62 | rendimenti_giornalieri · V2 | 0,78 | +18,6% | -36,7% | 55,5% (1502 giorni) |  |  |  | +32,6 | +21,8 | +33,1 | -14,2 | +21,9 | +22,9 | ┃ | +15,4 | +1,5 | 0,32 |
| 63 | serie_4 · netto | -0,35 | -14,9% | -90,0% | 50,3% (2182 giorni) | -9,9 | -4,8 | +1,1 | +2,9 | -62,1 | -29,3 | -5,1 | +2,6 | +6,4 | ┃ | +8,4 | +14,6 | 0,50 |
| 64 | rendimenti_giornalieri · V3 | 0,83 | +7,7% | -19,9% | 51,2% (2151 giorni) | +1,0 | +0,1 | +6,2 | +11,9 | -5,1 | +15,6 | +12,8 | +17,9 | +8,5 | ┃ | -5,9 | -3,0 | -1,62 |
| 65 | rendimenti_giornalieri · V4_tendenza_fattori_ | -0,23 | +0,9% | -14,0% | 50,4% (2264 giorni) | +3,1 | -0,5 | +0,7 | +0,9 | +7,5 | -1,9 | -3,6 | -0,5 | +2,6 | ┃ | +3,4 | -9,2 | -1,22 |
| 66 | rendimenti_giornalieri · V4 | 0,12 | +2,4% | -14,5% | 51,8% (2192 giorni) | +0,0 | +0,8 | +4,9 | +2,5 | -2,7 | +0,5 | -0,6 | +8,5 | +8,3 | ┃ | +6,9 | +3,4 | 0,39 |
| 67 | rendimenti_giornalieri · V2 | 0,51 | +2,8% | -1,6% | 49,1% (171 giorni) | -0,1 | +1,3 | +2,9 | +2,4 | +2,0 | +0,6 | +2,2 | +5,6 | +5,4 | ┃ | +4,8 | +4,6 | 0,66 |
| 68 | rendimenti_giornalieri_netti · V4 | 0,30 | +3,1% | -10,3% | 48,2% (276 giorni) | -0,1 | +1,4 | +4,5 | +1,2 | +6,4 | -2,8 | +8,8 | +3,6 | +5,4 | ┃ | +3,5 | +2,7 | -0,34 (borsa 0,43) |
| 69 | rendimenti_giornalieri_conto · V1 | 0,92 | +22,0% | -44,3% | 62,0% (1526 giorni) | +20,7 | +9,1 | +32,1 | +39,9 | +11,7 | +31,5 | -23,6 | +54,8 | +40,8 | ┃ | +16,3 | -6,0 | 0,21 |
| 71 | rendimenti_giornalieri_conto · V2 | 0,47 | +7,3% | -34,3% | 55,6% (2081 giorni) | +13,4 | +10,0 | -7,5 | +15,4 | +13,3 | +1,8 | -6,9 | +16,5 | +13,0 | ┃ | +17,4 | +3,4 | 0,76 |
| 73 | rendimenti_giornalieri · V4_quattro_fondi_gam | -0,22 | +0,4% | -14,6% | 47,7% (2263 giorni) | -5,5 | -3,6 | +0,7 | -3,5 | +5,3 | -2,4 | +11,5 | +0,3 | +2,2 | ┃ | +4,6 | +4,7 | 0,22 |
| 74 | rendimenti_giornalieri_conto · V5 | 0,34 | +4,3% | -7,9% | 51,1% (2263 giorni) | +1,6 | +1,1 | -5,3 | +2,2 | +19,5 | +8,1 | +6,3 | +6,2 | +0,8 | ┃ | +8,4 | +8,3 | 0,55 |
| 75 | rendimenti_giornalieri_conto · V2 | 0,66 | +10,8% | -34,0% | 56,1% (1243 giorni) | +3,6 | +5,3 | +2,2 | +11,5 | +17,6 | +28,7 | -2,3 | +9,6 | +24,9 | ┃ | +18,0 | +13,8 | 0,78 |
| 76 | rendimenti_giornalieri_conto · V2 (dal 2019) | 0,92 | +3,9% | -3,8% | 64,4% (1510 giorni) |  |  |  | +4,6 | +1,0 | -0,6 | -0,9 | +9,1 | +11,0 | ┃ | — | — | da rifare dopo il controllo dei tipi |
| 77 | nessuna serie giornaliera salvata (non misurabile: simboli trovati solo per il 43,5% degli accordi, nessun rendimento calcolato) | — | — | — | — | | | | | | | | | | ┃ | — | — | — |
| 78 | rendimenti_giornalieri · V4 | 0,06 | +2,2% | -10,7% | 49,5% | -0,3 | +1,1 | +2,9 | +0,8 | -0,7 | -0,2 | +0,9 | +9,3 | +5,9 | ┃ | +5,9 | +4,6 | 0,33 |
| 79 | nessuna serie giornaliera salvata (prova non eseguita: manca il dato dei simboli; ci sono solo le regole) | — | — | — | — | | | | | | | | | | ┃ | — | — | — |
| 80 | rendimenti_giornalieri · V2_solo_lunghi | 0,11 | +2,6% | -27,4% | 51,2% (1689 giorni) | +4,6 | +5,9 | -2,7 | +17,6 | -24,4 | +2,8 | +10,4 | +7,2 | +8,0 | ┃ | +23,6 | -16,2 | -0,03 |
| 81 | rendimenti_giornalieri · V5 | -0,34 | +1,2% | -4,2% | 50,4% | +0,3 | +0,9 | +0,5 | +2,5 | +0,4 | +0,0 | -3,3 | +4,8 | +5,1 | ┃ | +2,7 | +7,9 | 0,41 |
| 82 | rendimenti_giornalieri_conto · V4 | 0,58 | +7,3% | -21,6% | 54,2% (2007 giorni) | +5,4 | +13,9 | +5,3 | +7,0 | +13,2 | +21,2 | -20,0 | +9,2 | +16,5 | ┃ | +12,1 | -1,5 | 0,17 |
| 83 | rendimenti_giornalieri_conto · V3 | 0,59 | +10,8% | -21,5% | 46,8% (1410 giorni) | +27,9 | +8,4 | -14,1 | +18,8 | +5,1 | +8,5 | -8,3 | +48,0 | +14,3 | ┃ | +5,4 | +15,5 | 0,49 |
| 84 | serie_giornaliere_passate_all_esame · V5 | 0,33 | +3,2% | -3,9% | 55,4% (74 giorni) | -0,3 | +0,6 | +3,7 | +1,0 | +9,7 | -1,1 | +4,8 | +1,3 | +9,5 | ┃ | +4,2 | +7,9 | non misurabile (13 notti) |
| 85 | rendimenti_giornalieri_conto · V1 | 0,74 | +11,7% | -26,8% | 52,4% (1264 giorni) | +0,9 | +12,8 | -0,6 | +21,4 | +14,4 | +31,2 | -13,9 | +24,5 | +22,3 | ┃ | +6,4 | +12,0 (al 30/11) | 0,44 (borsa 0,59) |
| 88 | rendimenti_giornalieri · V3 | 1,00 | +4,4% | -2,6% | 43,5% (432 giorni) | +4,1 | +1,5 | +5,1 | +5,1 | +4,2 | +0,5 | +6,0 | +5,6 | +7,6 | ┃ | +6,9 | +2,7 | 0,52 (borsa 0,46) |
| 96 | rendimenti_giornalieri · V4 (C0) | 0,91 | +12,4% | -19,8% | 55,7% (1741 giorni) | +7,1 | +21,7 | +3,0 | +18,1 | +8,8 | +28,7 | -17,6 | +25,5 | +24,9 | ┃ | +12,4 | +8,8 | 0,55 (borsa 0,46) |
| 109 | V3: numeri non credibili (il conto della prova non ha margine né chiusura forzata e può andare sotto zero; revisore: FAIL) | — | — | — | — | | | | | | | | | | ┃ | — | — | non credibile (revisore: FAIL) |
| 116 | rendimenti_giornalieri · V5 (C0) | 0,79 | +14,1% | -31,8% | 55,2% (2264 giorni) | +12,9 | +22,2 | -1,6 | +28,3 | +30,9 | +20,8 | -27,8 | +28,1 | +27,8 | ┃ | +24,7 | +4,7 | 0,79 (borsa 0,46) |
| 153 | misure · V1 (C0) | 0,81 | +16,1% | -32,7% | 55,8% (2264 giorni) | +15,0 | +21,2 | -2,6 | +34,0 | +21,6 | +27,9 | -15,8 | +26,2 | +27,3 | ┃ | +20,3 | +2,8 | 0,48 |
| SPY (borsa tenuta) | SPY · SPY_tenuto | 0,73 | +14,4% | -33,7% | 55,0% (2258 giorni) | +12,0 | +21,7 | -4,6 | +31,2 | +18,3 | +28,7 | -18,2 | +26,2 | +24,9 | ┃ | +17,7 | +4,2 | 0,46 |

**Nota del 20 dicembre 2026 (righe 109 e 116).** La 116 è letta dalla sua serie salvata (`ricerca/prova_116/risultati/rendimenti_giornalieri.csv`,
V5, tipo C0; Sharpe, annuo e discesa uguali a `risultati.json`); i suoi anni sono sul conto (oltre i contanti il 2022 fa −29,2%), e lo SPY sulle sue
stesse barre di Alpaca fa 0,75, non 0,73. La 109 non ha numeri credibili: il revisore (`revisioni/2026-12-19-prova-109.md`) ha trovato che il conto
della prova può andare sotto zero; con la chiusura forzata il 2016-2024 fa 0,48 (SPY 0,75).

**Nota del 17 dicembre 2026 (correzioni e letture).**
- **63, 64, 66, 67 corrette.** Le loro serie hanno già dentro gli interessi dei contanti (lo scrivono il `VERIFICA.md` e il `RISULTATI.md` di ciascuna:
  il capitale fermo rende `DTB3`), ma nell'elenco della prova 76 (`ricerca/prova_076/universo.csv`) erano segnate «E», cioè già oltre i contanti. Così
  gli interessi restavano nello Sharpe e venivano contati due volte nell'«annuo sul conto». Rifatte come serie sul conto (oltre i contanti = serie meno
  i contanti): 66 da 1,77 (V3) a 0,12 (V4); 67 da 2,38 a 0,51 (V2); 64 da 1,13 a 0,83 (V3, ora uguale a `RISULTATI.md`: +7,7% l'anno, 2020 -5,1%);
  63 da -0,29 a -0,35. I «giorni in guadagno» delle 66 e 67 (73% e 95%) erano i giorni senza posizioni, in cui la serie è solo interesse e quindi sempre
  positiva: contando solo i giorni con una posizione sono 52,0% e 49,5% (stesso conteggio per la 64; i loro interessi sono calcolati a 360 giorni di
  calendario, quindi nei giorni fermi il resto non è zero e va tolto a parte). Il registro lo dice già: la 67 senza interessi fa Sharpe 0,46-0,50, la 66 0,01-0,12.
  Anche la prova 76 ha letto 66 e 67 come «E»: il guadagno della sua V2, che veniva proprio da 66 e 67, va rifatto con il tipo giusto.
- **13 (giusta, ma da leggere bene).** È una posizione notturna lunga e corta in pari (beta 0), quindi «E» è giusto: lo Sharpe 1,17 è oltre i contanti.
  Gli anni in tabella sono sul conto, cioè con gli interessi sul capitale fermo: per questo sembrano tutti positivi. Oltre i contanti, che è quello
  che l'esame guarda, il 2019 fa -1,0% e il 2023 -3,3% (`prova_013/RISULTATI.md`: «bocciata solo dagli anni»). Il 2016 è un mese solo (dal 28 novembre).
- **27 (giusta, ma senza valore).** La versione con lo Sharpe più alto (SC_13D tenuta 5, lungo contro lo SPY) ha una posizione in 3 giorni su 2.201:
  il 75% di «giorni in guadagno» è 3 giorni su 4, e l'annuo +2,1% e gli anni sono solo gli interessi dei contanti (oltre i contanti +0,09% l'anno).
  Le tenute 21 e 63, con posizioni vere, fanno Sharpe -0,79 e -1,10.
- **76-85.** La 76 parte dal 2019 (le serie prima servono a scegliere). La 81 qui è misurata sul 2016-2024: il suo esame era sul 2009-2024 (Sharpe 0,06
  nel registro). La 84 V5 ha solo 74 notti in posizione: la prova la dice «non misurabile» (soglia 200 notti).

**Nota sui «giorni in guadagno» (corretta il 17 dicembre):** ora contano solo i giorni con un'operazione aperta, e tra parentesi c'è
quanti sono. Prima si contavano anche i giorni con i soldi fermi, dove entrano solo gli interessi: per questo alcune percentuali erano
false (la 67 dava 95%, la 35 11%). Un guadagno su un giorno vuol dire meglio dei contanti.

**Nota sulla prova 27 (17 dicembre):** la versione in tabella (SC_13D, tenuta 5 giorni) ha avuto una posizione aperta in soli 4 giorni su
2.201: il 75% è 3 giorni su 4 e l'annuo +2,1% sono quasi solo interessi (oltre i contanti +0,09% l'anno). Non vuol dire niente. Le versioni
con tenute vere (21 e 63 giorni) hanno Sharpe −0,79 e −1,10.

**Revisione del 17 dicembre (`revisioni/2026-12-17-prove-013-021.md`):**
- **13: INCONCLUSIVE.** I conti tornano e nel 2025-2026 non manca nessun giorno (i 227 giorni saltati sono del 2016). Ma nel 2025-2026 non è più
  neutrale verso il mercato (beta 1,00 sulla notte dello SPY, contro 0,00 prima; le sue regole chiedevano fra −0,3 e +0,3): tolto il mercato
  resta circa 8% l'anno con t 1,0, e 5 giorni fanno il 60% del guadagno. Il costo d'asta è circa zero ma non verificato: con 2 punti base per
  lato lo Sharpe 2025-2026 scende a 0,53 e il 2016-2024 diventa negativo. Va misurato con ordini veri prima del paper.
- **021->039: FAIL come risultato eseguibile.** Il guadagno del 2025-2026 viene dai corti su azioni piccole che oggi non si possono prendere
  in prestito (Alpaca non le vende allo scoperto): con i soli corti possibili lo Sharpe è fra −0,19 e +0,17.
- Regola nuova della sessione: nelle prove delle azioni i corti fuori dalle 500 più scambiate si ammettono solo se vendibili allo scoperto su
  Alpaca.

**Le tracce vere, da cui ripartire (corretto il 17 dicembre):** la regola sul VIX (34, sul conto demo) e la prima metà del mese (85).
Le società comprate in contanti (66) e le uscite dall'S&P 500 (67) sembravano tracce, ma i loro numeri contenevano due volte gli interessi
dei soldi fermi: corretti, valgono Sharpe 0,12 e 0,51 oltre i contanti (vedi la nota sopra). Nessuna basta da sola.

**Controllo dei tipi (17 dicembre 2026, tutte le righe).** Regola: strategia lunga sulla borsa o fuori a zero → contanti tolti ogni giorno (C0);
in pari (lunga e corta coperta) o solo in giornata → già oltre i contanti (E); serie con gli interessi già dentro → tolti una volta sola (C1).
Ogni riga è stata riletta dalle regole della prova (`REGOLE.md`), dalla lettura scritta nel suo `CHIUSO_2025_2026.md` e dal legame con la borsa
(una serie «in pari» ha beta vicino a 0; la 20 ne ha 0,88 nei giorni con posizione). Quattro righe erano sbagliate, perché il tipo veniva da
`ricerca/prova_076/universo.csv`; sono rifatte dalla serie salvata, con la stessa versione (prima → dopo):

| # | Tipo prima → dopo | Sharpe oltre i contanti | Annuo sul conto | Discesa | Giorni in guadagno | Perché |
|---|---|---|---|---|---|---|
| 20 | E → C0 | 1,13 → **0,91** | +12,1% → +9,9% | -13,1% → -13,3% | 51,9% → 51,7% (801 giorni) | lunga sullo SPY intorno alle feste, fuori a zero |
| 28 | E → C0 | 0,92 → **0,71** | +10,6% → +8,4% | -21,5% → -22,4% | 55,4% → 54,8% (2264 giorni) | lunga su SPY, TLT e oro, «contanti a zero» (`REGOLE.md`) |
| 54 | C0 → E | -0,53 → **0,07** | +0,2% → +2,2% | -11,3% → -10,1% | 51,5% (229 giorni) | SPY dall'apertura alla chiusura del lunedì: solo in giornata |
| 57 | C0 → E | 0,44 → **0,70** | +5,1% → +7,2% | -23,9% → -23,5% | 52,3% → 53,0% (491 giorni) | QQQ dall'apertura alla chiusura della riapertura: solo in giornata |

Anche il periodo chiuso di 20 e 28 era letto come E: ora C0 (20: 1,26 → **0,83**, 2025 +22,3% → +17,5%, 2026 +9,1% → +5,3%; 28: 0,99 → **0,62**,
2025 +27,4% → +22,3%, 2026 +2,5% → -1,1%); il csv tiene la lettura E accanto. 54 e 57 erano già lette E nel periodo chiuso.
Le altre righe tornano: le 63, 64, 66, 67 (già corrette), le 13, 27, 61 e 73 (in pari o gamba finanziata: E), le 17, 34-36, 40-42, 49-50, 53, 55-56, 58
(C0), le 60, 62, 65, 69, 71, 74-85 (C1). Nei «giorni in guadagno» ora c'è il numero dei giorni con posizione anche per 63, 64, 66, 67 (dalla
colonna `posizioni` delle serie rifatte; 64 da 52,8% a 51,2%, 66 da 52,0% a 51,8%, 67 da 49,5% a 49,1%: la 67 ha una posizione in soli 171 giorni)
e per 76, 80, 82-85. Le 78 (49,5%) e 81 (50,4%) restano senza numero: con i giorni in cui la serie si stacca dai contanti viene 27% e 34%,
quindi la loro percentuale non è verificata. La 76 si rifà ora con i tipi giusti (aveva letto come E anche 66 e 67).

## Promosse al paper (regola del 17 dicembre)

Regola scritta in `STATO.md` prima di vedere il 2025-2026: Sharpe oltre i contanti più alto dello SPY sia nel 2016-2024 (SPY 0,73) sia nel
2025-2026 (SPY sugli stessi giorni della prova), e rendimento sul conto positivo in entrambi i periodi. Con i tipi corretti passavano **sette**, e il 23 dicembre si aggiunge l'ottava, la 153 (revisione PASS) (la 56 aggiunta il 17 dicembre, quando FRED è tornato; la 88 e la 96 la sera del 17 dicembre; la 116 il
20 dicembre, revisione `revisioni/2026-12-20-prova-116.md`: PASS; con il prestito di Alpaca al 6,75% fa 0,763 contro 0,749 nel 2016-2024 e 0,768
contro 0,463 nel 2025-2026, quindi la promozione regge):

| # | Cosa | Sharpe 2016-24 (SPY 0,73) | Annuo 2016-24 | Sharpe 2025-26 (SPY) | 2025 | 2026 | Giorni con posizione (2016-24 / 2025-26) |
|---|---|---|---|---|---|---|---|
| 13 | La notte fra azioni, lunghe e corte in pari, costi d'asta misurati | 1,17 | +10,5% | 1,04 (0,46) | +20,1% | +25,2% | 2036 / 488 |
| 20 | SPY tenuto dai 5 giorni prima ai 5 dopo le feste (tipo C0) | 0,91 | +9,9% | 0,83 (0,46) | +17,5% | +5,3% | 801 / 176 |
| 50 | SPY fuori quando il VIX a 9 giorni è sopra il VIX | 0,74 | +10,3% | 0,74 (0,46) | +25,4% | +0,4% | 1859 / 401 |
| 56 | SPY fuori per 4 settimane dopo un salto dell'incertezza dai giornali | 0,74 | +12,3% | 0,61 (0,46) | +18,5% | +7,9% | 1981 / 460 |
| 88 | IEF (titoli di Stato a 7-10 anni) negli ultimi 3 giorni di borsa del mese, contanti il resto (tipo E) | 1,00 | +4,4% | 0,52 (0,46) | +6,9% | +2,7% | 432 / 69 |
| 96 | SPY fuori quando la volatilità dello SPY supera la sua soglia (versione senza modello della prova sul cambio di regime, tipo C0) | 0,91 | +12,4% | 0,55 (0,46) | +12,4% | +8,8% | 1741 / 437 |
| 116 | SPY al 125% se la gamma dei grandi operatori di opzioni (GEX) non è sotto il suo 20° percentile e gli acquisti nascosti (DIX) sono sopra il 50°, al 50% se la GEX è sotto il 20°, al 100% altrimenti (V5, quota dosata, tipo C0) | 0,79 (SPY sugli stessi giorni 0,75) | +14,1% | 0,79 (0,46) | +24,7% | +4,7% | 2264 / 488 |
| 153 | SPY sempre, più titoli di Stato a 7-10 anni a debito negli ultimi 3 giorni del mese | 0,81 | +16,1% | 0,48 (0,46) | +20,3% | +2,8% | 2264 / 488 |
| 176 | La notte fra 1.500 azioni scelta da un modello, 25 comprate e 25 vendute, tutto alle aste (versione V2, promossa il 24 dicembre) | 3,32 (2018-2024) | +32,8% oltre gli interessi | 2,02 (0,46) | +33,1% | +24,6% | 1760 / 481 |
| 224 | Le undici strategie della borsa in un conto solo (il regista, versione A), aperto con un'eccezione del proprietario il 30 dicembre | 1,10 | +20,8% | 0,83 (0,59) | +23,2% | +10,3% | 2182 / 479 |
| 350 | La notte con il modello (176) con più somma quando il VIX è alto, da 1 a 1,9 volte (versione V0, promossa il 2 gennaio 2027 con la base del proprietario) | 2,08 (2018-2024) | +34,1% | 0,97 (0,50) | +28,2% | +7,1% | 1760 / 482 |

Da guardare prima di fidarsi (solo la 88 ha meno di 100 giorni con posizione nel 2025-2026):
- **350**: (revisore, 2 gennaio 2027, PASS sui numeri) una somma fissa di 1,44 volte rende uguale e scende meno: è più leva, non scelta del momento; il 75% del guadagno è del 2020-2021; con 0,01% in più per lato il t scende a 2,96 e il 2025-2026 a 12,4% l'anno; aste mai provate con ordini veri.
- **176**: (revisore, 24 dicembre, PASS sui numeri) manca di poco, nei due periodi, la quota di giorni in guadagno chiesta (59,5% contro 60 e 54,9% contro 55,3, con anche le società uscite dalla borsa); nessun ordine d'asta vero è mai stato fatto e 0,06% di scarto per lato azzera il guadagno; attesa onesta 10-15% l'anno a leva 1; il 2025-2026 è stato letto 25 volte dalla famiglia, contano solo le notti dal 24/12/2026 (`paper/LETTURA_NOTTE.md`).
- **88**: non passa l'esame stretto per lo sconto (0,71); rende poco (+4,4% l'anno sul conto) e nel 2025-2026 ha solo 69 giorni in posizione: il risultato è fragile. Nel 2016-2024 era più debole dal 2021 (0,61).
- **96**: (revisore, 23 dicembre: numeri veri, la più solida delle quattro, ma decidendo in un altro giorno del mese lo Sharpe medio è 0,64) t 2,90 (soglia 3), 2022 −19,3%; simile alla regola sul VIX e alla 56 (tutte tolgono lo SPY quando la borsa è agitata): aggiunge poco come strategia separata.
- **13**: (corretto dal revisore) nel 2025-2026 non manca nessun giorno; i 227 giorni saltati sono del 2016. I costi sono quelli misurati sul 2016-2024; l'annuo sale da +10,5% a +23,5%. Gli anni del 2016-2024 oltre i contanti hanno il 2019 e il 2023 negativi.
- **20**: (revisore, 23 dicembre: numeri veri, vantaggio non dimostrato: con lo sconto per 556 versioni 0,25 contro 0,80; nel 1993-2015 l'effetto non c'è) passa solo con la lettura giusta C0; quella vecchia (E) gonfiava sia il 2016-2024 (1,13) sia il 2025-2026 (1,26).
- **50**: (revisore, 23 dicembre: numeri veri, pari allo SPY; a caso altrettanto 15-17 volte su 100) sopra lo SPY di un soffio nel 2016-2024 (0,742 contro 0,734); il 2026 è +0,4%.
- **56**: **bocciata dal revisore il 23 dicembre** (`revisioni/2026-12-23-prove-020-050-056-096.md`): usava valori dell'indice corretti dopo (con quelli di allora 0,70-0,71), e lo SPY
  sugli stessi giorni fa 0,767, non 0,73: la condizione della promozione non era vera. Resta in paper e in demo finché non decide il proprietario; 2022 −17%; correlata 0,86-0,88 con le prove 34 e 36 (regola sul VIX).
- **116**: (revisore, PASS) vantaggio sottile nel 2016-2024: +0,014 sullo SPY con il prestito vero di Alpaca, e viene tutto dal 2016-2019 (1,21
  contro 1,03; nel 2020-2024 0,63 contro 0,64); nel 2022 −29,2% contro −19,8% dello SPY (oltre i contanti); i valori storici della GEX non sono
  verificabili (SqueezeMetrics scrive che i file vecchi possono essere corretti dopo). Non passa l'esame stretto (t 2,53; 2018 e 2022 negativi).

Le altre da segnalare, non promosse:
- **28**: con il tipo vecchio sarebbe passata (0,92 e 0,99); con C0 fa 0,71 sul 2016-2024, sotto lo SPY.
- **109**: 0,89 sul 2016-2024 e 0,84 nel 2025-2026, ma il conto della prova poteva andare sotto zero (giorni da −90,7% e +609%): revisore FAIL
  (`revisioni/2026-12-19-prova-109.md`); con la chiusura forzata il 2016-2024 fa 0,48, sotto lo SPY (0,75).
- **021->039**: 0,33 → **2,62** nel 2025-2026 (2025 +31,1%, 2026 +31,8%): salto sospetto, da far controllare al revisore. Non passa (2016-2024 sotto lo SPY).
- **34** (la regola sul VIX del conto demo): 1,08 sul 2016-2024, 0,44 nel 2025-2026 contro 0,46: fuori per 0,02.
- **35** (nel paper per richiesta del proprietario): 0,82 sul 2016-2024, -0,10 nel 2025-2026: non passa la regola.
- **Pochi giorni con posizione nel 2025-2026** (meno di 100): 59 (62 giorni, Sharpe 1,06), 67 (48), 54 (52), 68 (58), 78 (95), 84 (13 notti);
  27 nessuno. Nel 2016-2024: 5 (64), 17 (71), 27 (4), 84 (74).
- **Non rifatte**: 32 (il codice si ferma su date impossibili nei rapporti), 53, 56, 81 (FRED non risponde), 76 (da rifare dopo i tipi). Di queste
  la 56 (0,74) e la 76 (0,92) sono sopra lo SPY sul 2016-2024: vanno rifatte per prime (la 56 appena FRED risponde).
