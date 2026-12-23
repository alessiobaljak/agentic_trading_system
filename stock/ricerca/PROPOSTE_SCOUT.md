# Proposte del cercatore di idee, azioni (12 dicembre 2026)

Ordine = guadagno atteso (stima nostra: guadagno annuo se riesce × probabilità; **non è una misura**, i numeri veri vengono dalle prove).
Pronte = dato disponibile oggi. Tutte con regole in `ricerca/prova_NNN/REGOLE.md`; la riga del registro la scrive la sessione principale.

| N. | Idea (fonte) | Tipo | Famiglia | Dato | Guadagno atteso (stima) |
|---|---|---|---|---|---|
| 11 | Tendenza fra settori, 12 fondi, ogni mese (Moskowitz e Grinblatt 1999 JF; Asness, Moskowitz e Pedersen 2013 JF) | a eventi (mese) | tendenza fra settori | **pronto** (Yahoo 1999-2024) | 4-8% l'anno se regge, probabilità 0,3: circa 1,8 |
| 8 | Mezz'ora finale di SPY segue la prima (Gao, Han, Li e Zhou 2018 JFE) | in giornata | intraday SPY | **pronto** (minuto Alpaca 2016-2024) | 3-6%, probabilità 0,2: circa 0,9 (costo 0,033% al giorno) |
| 10 | Rimbalzo della settimana fra 12 fondi (Lehmann 1990 QJE; Nagel 2012 RFS) | a settimana | rimbalzo a breve | **pronto** (Yahoo) | 2-5%, probabilità 0,2 (fra settori domina la tendenza): circa 0,7 |
| 3 | Deriva dopo la reazione agli utili, volume come data (Bernard e Thomas 1989 JAR; Chan, Jegadeesh e Lakonishok 1996 JF) | a eventi | deriva dopo gli utili | azioni singole, in attesa | 6-10%, probabilità 0,25: circa 2,0 |
| 4 | Rimbalzo della settimana fra azioni S&P 500, lunghi i perdenti (Lehmann 1990; Jegadeesh 1990; Chan 2003 JF) | a settimana | rimbalzo a breve | azioni singole, in attesa | 6-10%, probabilità 0,25: circa 2,0 |
| 5 | Settimana degli utili, data prevista dall'anno prima (Frazzini e Lamont 2007; Barber e altri 2013 JAE) | a eventi / settimana | settimana degli utili | azioni singole, in attesa | 5-8%, probabilità 0,25: circa 1,6 |
| 6 | La notte fra azioni: i titoli che di notte rendono di più (Lou, Polk e Skouras 2019 JFE; Hendershott e altri 2020 JFE) | ogni giorno | notte fra azioni | azioni singole, in attesa | 10-20%, probabilità 0,10 (due scambi al giorno): circa 1,5 |
| 7 | Quotazioni nuove vendute allo scoperto, coperte con SPY (Ritter 1991 JF; Field e Hanka 2001 JF) | quotazioni nuove | quotazioni nuove | elenco titoli Alpaca, in attesa; vendita allo scoperto da verificare | 3-8%, probabilità 0,2: circa 1,1 |
| 9 | Entrata e uscita dall'S&P 500 (Harris e Gurel 1986; Patel e Welch 2017) | ribilanciamenti | indice S&P 500 | **non c'è** l'elenco dei cambi | 1-2%, probabilità 0,15: circa 0,2 |

Famiglie: otto nuove (deriva dopo gli utili, rimbalzo a breve [prove 4 e 10], settimana degli utili, notte fra azioni, quotazioni nuove, intraday SPY, indice S&P 500, tendenza fra settori), in tutto 10 con notte e giro del mese.

## Seconda serie (12 dicembre 2026, mattino): prove 13-17
Stima nostra, non misura. Cercato nel registro: mancano Heston, Hartzmark, George, Lucca. «Fine del blocco delle quotazioni nuove» è già nella prova 7 (variante 2): non riproposta; la prova 7 è pronta da quando c'è l'elenco dei titoli ed è l'unica del tipo «quotazioni nuove».

| N. | Idea (fonte) | Tipo | Famiglia | Dato | Guadagno atteso (stima) |
|---|---|---|---|---|---|
| 13 | Notte fra azioni (prova 6, W=252, **segnale già visto**) con costo d'asta misurato dai minuti (parte A) | ogni giorno | notte fra azioni (stessa) | **pronto** (minuti `raw` Alpaca, ~225 giorni × 500 azioni da scaricare) | 10-20% se il costo vero è molto sotto l'ipotesi, probabilità 0,15: circa 2,2 |
| 14 | La stessa mezz'ora del giorno prima fra 500 azioni (Heston, Korajczyk e Sadka 2010 JF) | in giornata, ogni giorno, in pari | mezz'ora ripetuta fra azioni | barre da 30 minuti, da scaricare (pesante) | 8-15% lordo, ma 100 posizioni e 2 scambi al giorno: probabilità 0,15: circa 1,7 |
| 15 | Premio del mese del dividendo: lunghi gli attesi, corti i non attesi (Hartzmark e Solomon 2013 JFE) | a eventi (mese), in pari | premio del mese del dividendo | date di stacco: Alpaca o rapporto raw/aggiustato [da verificare] | 4-7%, probabilità 0,2: circa 1,1 (12 cambi l'anno) |
| 16 | Vicino al massimo dell'anno fra 500 azioni, in pari (George e Hwang 2004 JF) | a mese, in pari | vicinanza al massimo dell'anno | **pronto** (`giornalieri_universo(500)`) | 5-8%, probabilità 0,2 (rimbalzo dei perdenti): circa 1,3 |
| 17 | Prima della Fed: lungo SPY 24 ore prima dell'annuncio, leva 2 (Lucca e Moench 2015 JF) | a eventi (8 l'anno) | prima della Fed | date della Fed (gratis, a mano) | 3-5% con leva 2, probabilità 0,15 (indebolito dopo lo studio; t 3 con 72 eventi difficile): circa 0,6 |

Famiglie: quattro nuove (mezz'ora ripetuta, premio del dividendo, vicinanza al massimo, prima della Fed), in tutto 14; la 13 resta nella famiglia «notte fra azioni».

## Terza serie (12 dicembre 2026, su richiesta del proprietario: centinaia di prove): griglie 19 e 20
Stima nostra, non misura. Cercato nel registro: la 14 (mezz'ora ripetuta) e la 8 (SPY) non si ripetono; la prova 3 (utili dal volume) è diversa dalla famiglia «giorno di notizia». Numeri contati da `griglia.py` di ogni prova.

| N. | Idea (fonte) | Tipo | Famiglie | Dato | Guadagno atteso (stima) |
|---|---|---|---|---|---|
| 19 | Fabbrica in giornata, **462 varianti**: rottura dell'apertura, falsa rottura, salto d'apertura, volume dei primi minuti, prezzo medio del giorno, inizio e fine seduta, impulso con volume, scarto dall'indice, salto di un minuto, livelli di ieri, ricerca automatica a finestre (Zarattini, Barbon e Aziz 2024 SSRN 4729284; Zarattini e Aziz 2023; Berkman e altri 2012 JFQA; Gao e altri 2018 JFE; Nagel 2012 RFS; Chan 2003 JF; Gu, Kelly e Xiu 2020 RFS); costi a mercato e a limite | in giornata, nessuna notte | 11 | **minuti Alpaca 2016-2024 di SPY, QQQ, IWM + prime 30 azioni del mese: da scaricare, 55-80 milioni di righe, ore** | 10-30% l'anno se una regge, probabilità 0,05 (costi alti, sconto con N=462): circa 1,0 |
| 20 | Fabbrica a eventi, **556 varianti**: giorno di notizia, salto grande, frazionamenti, entrata e uscita dalle 500/100, scadenza opzioni mensile e trimestrale, fine trimestre, vigilia di festa, Fed, vetrina di fine periodo (Chan 2003; Savor 2012; Ariel 1990; Stoll e Whaley 1987; Lucca e Moench 2015; Musto 1997) | a eventi, anche in pari con SPY | 10 | **barre giornaliere già in casa**; da scaricare solo raw e split per i frazionamenti (leggero) | 5-10% l'anno se una regge, probabilità 0,05 (pochi eventi sui fondi, sconto con N=556): circa 0,4 |

Famiglie: 21 nuove (11 + 10), in tutto 35 con le precedenti; regole in `prova_019/REGOLE.md` e `prova_020/REGOLE.md`.

## Quarta serie (12 dicembre 2026, giro delle 11:43): griglie 21 e 22
Stima nostra, non misura. Cercato nel registro: nessuna prova ha usato azioni oltre la 500ª né documenti SEC né vendite allo scoperto FINRA.

| N. | Idea (fonte) | Tipo | Famiglie | Dato | Guadagno atteso (stima) |
|---|---|---|---|---|---|
| 21 | Fabbrica sulle azioni piccole (501ª-2000ª), **252 varianti**: 21 segnali con perché forte (Avramov e altri 2006; Jegadeesh e Titman 1993; Lou e altri 2019; Bali e altri 2011; Amihud 2002; Banz 1981), scarto 0,10-0,20% per lato, prestito 3-10%, 30% non prestabili, tenute 5/21/63 | ogni giorno, in pari o contro SPY | 13 | **da scaricare: 2.912 azioni, circa 4,7 milioni di righe, circa 90 MB compressi** | 10-25% lordo, dopo i costi probabilità 0,06: circa 1,1 |
| 22 | Dati senza prezzo, **108 varianti**: date vere degli utili (8-K 2.02), sorpresa degli utili, accantonamenti, riacquisti (EDGAR) e vendite allo scoperto FINRA (dal 2018) (Chan e altri 1996; Bernard e Thomas 1989; Sloan 1996; Pontiff e Woodgate 2008; Desai e altri 2002; Frazzini e Lamont 2007) | a eventi e a classifica, in pari | 7 | **da scaricare: circa 3 GB EDGAR (si tengono 150 MB) e circa 280 MB FINRA**; solo società quotate oggi | 8-15% se regge, probabilità 0,06: circa 0,9 |

Famiglie: 20 nuove (13 + 7), in tutto 55 con le precedenti; regole in `prova_021/REGOLE.md` e `prova_022/REGOLE.md`.

## Quinta serie (12 dicembre 2026, giro delle 14:43): prove 23-27
Stima nostra, non misura. Cercato nel registro per autore, titolo e nome: nessuna prova ha usato acquisti dei dirigenti, testo dei bilanci, ora o ritardo dei comunicati, voci 8-K diverse dalla 2.02, moduli NT o 13D. Il sito `www.sec.gov` risponde 403 dall'indirizzo condiviso della sessione (`data.sec.gov` sì): le prove 23(a), 24, 25 aspettano che il blocco si sciolga.

| N. | Idea (fonte) | Tipo | Famiglie | Dato | Guadagno atteso (stima) |
|---|---|---|---|---|---|
| 23 | **Riacquisti con i dati puliti**, 3 varianti (principale: 10%, in pari, tenuta 63): anche società uscite dalla borsa (172 simboli senza CIK, 125 con nome), capitalizzazione con prezzi non aggiustati, solo data di deposito; **segnale già visto nella 22** (Ikenberry e altri 1995 JFE; Grullon e Michaely 2004 JF; Peyer e Vermaelen 2009 RFS) | a classifica, in pari | 1 (stessa della 22) | **pronto** salvo (a), che chiede `cik-lookup-data.txt` (bloccato oggi) | 5-7%, probabilità 0,30: circa 1,7 |
| 24 | Acquisti dei dirigenti con soldi propri (Form 4), **40 varianti**, 500 e 2000 azioni (Lakonishok e Lee 2001 RFS; Jeng e altri 2003 REStat; Cohen, Malloy e Pomorski 2012 JF) | a eventi e classifica | 4 | da scaricare: Insider Transactions Data Sets 2013-2024, 0,3-0,6 GB (da verificare), `www.sec.gov` bloccato oggi | 6-10%, probabilità 0,12: circa 1,0 |
| 25 | Cambiamenti nel testo del 10-K («prezzi pigri»), **40 varianti** (Cohen, Malloy e Nguyen 2020 JF; Brown e Tucker 2011 JAR; Loughran e McDonald 2011 JF) | a classifica, in pari | 4 | da scaricare: circa 13.000 10-K, 15-20 GB, 2 ore (si tengono 300 MB) | 6-12%, probabilità 0,10: circa 0,9 |
| 26 | Momento del comunicato degli utili: ritardo, venerdì, dopo le 16:00, **31 varianti** (Johnson e So 2018 JFQA; DellaVigna e Pollet 2009 JF; Michaely e altri 2016 JFE) | a eventi e classifica | 3 | **già in casa** (`p22_sec/sub_*`: ora di accettazione degli 8-K 2.02) | 5-8%, probabilità 0,10: circa 0,7 |
| 27 | Allarmi e richieste nei documenti: 8-K voci 4.02, 4.01, 3.01, 2.04, 2.06, 3.02, 2.05, moduli NT 10-K e NT 10-Q, SC 13D, **36 varianti** (Palmrose e altri 2004 JAE; Alford e altri 1994 JAE; Brav e altri 2008 JF) | a eventi, contro SPY | 4 | 8-K già in casa; NT e 13D da riscaricare (3.500 chiamate, 30 minuti, da verificare per i 13D) | 4-8%, probabilità 0,08: circa 0,5 |

Famiglie: 15 nuove (la 23 non ne aggiunge), in tutto 70 con le precedenti; regole in `prova_023/REGOLE.md` ... `prova_027/REGOLE.md`, contate da `griglia.py` (3, 40, 40, 31, 36 = 150 varianti). Non proposti: 13F (serve la mappa CUSIP-simbolo, non c'è), le vendite allo scoperto FINRA da sole (già nella 22).

## Sesta serie (12 dicembre 2026, giro delle 20:43): prova 28
Stima nostra, non misura. **Prova 28: la griglia fra paesi e classi**, 102 varianti in 10 famiglie su 17 fondi per paese nati il 18 marzo 1996 (simboli controllati su Yahoo: tutti dal 1996-03-18) più SPY, TLT, IEF, GLD; **28 anni di storia** invece di 9 (tendenza fra paesi e nel tempo, rimbalzo, bassa volatilità, stagione, notte americana su Asia ed Europa, miscele con obbligazioni e oro, perdenti a 3-5 anni, vicino al massimo, volatilità gestita). Fonti, a memoria da ricontrollare: Asness-Moskowitz-Pedersen 2013, Faber 2007, Moskowitz-Ooi-Pedersen 2012, Richards 1997, George-Hwang 2004, Antonacci 2014, Hamao-Masulis-Ng 1990. Guadagno atteso 4-8% l'anno, probabilità 0,10 (più alta per tendenza nel tempo e miscele, più bassa per la notte americana: costi 0,10% al giorno); dato pronto (Yahoo). Regole in `prova_028/REGOLE.md`, elenco contato da `prova_028/griglia.py`.

## Settima serie (13 dicembre 2026, giro del mattino): prove 32-35
Stima nostra, non misura. Cercato nel registro per autore, titolo e nome: nessuna prova ha usato dichiarazioni dei membri del Congresso, coppie di azioni, il VIX (né la struttura a termine né il premio per la varianza) o l'IBS e l'RSI a 2 giorni. I video non erano ascoltabili: regole nostre da studi (`stock/fonti/video_youtube.md`). Famiglie nuove: 5 + 2 + 3 + 3 = 13; N delle prove: 18, 20, 18, 20 (varianti contate da ogni `griglia.py`).

| N. | Idea (fonte) | Tipo | Famiglie | Dato | Guadagno atteso (stima) |
|---|---|---|---|---|---|
| 32 | Le operazioni dei membri del Congresso, comprate dopo la pubblicazione: acquisti, importi grandi, gruppo, vendite, commissioni, buon passato, **18 varianti** (Ziobrowski e altri 2004 e 2011; Eggers e Hainmueller 2013; Tahoun 2014) | a eventi, in pari con SPY | 5 | **da scaricare**: indici Camera 2014-2024 (11 chiamate) e circa 5.500-6.500 rapporti PDF (300-400 MB, circa un'ora); molti rapporti fino al 2018 sono scansioni senza testo (da misurare); Senato fuori (accordo del sito: serve il proprietario); commissioni storiche da trovare | 4-8% se regge, probabilità 0,06: circa 0,4 |
| 33 | Coppie di azioni (distanza e residuo), **20 varianti** (Gatev e altri 2006; Do e Faff 2010; Krauss 2017; Chen e altri 2019; video di coppie) | ogni giorno, neutra al mercato | 2 | **già in casa** (500 azioni 2016-2024, settore SIC) | 3-6% se regge, probabilità 0,05: circa 0,25 |
| 34 | VIX contro VIX3M e premio per la varianza come segnale sullo SPY, picco di paura, **18 varianti** (Bollerslev e altri 2009; Bekaert e Hoerova 2014; Simon e Campasano 2014; video sul VIX) | giorni / mesi, solo SPY | 3 | Yahoo `^VIX`, `^VIX3M` (3 chiamate; data d'inizio da controllare) | 2-5% con drawdown più basso, probabilità 0,10: circa 0,4 |
| 35 | Ritorno alla media con le regole dei libri: IBS e RSI a 2 giorni su SPY, QQQ, IWM; IBS fra azioni, **20 varianti** (Connors e Alvarez 2009; Pagonidis 2013; Nagel 2012; video sul ritorno alla media) | in giornata / 1-10 giorni | 3 | **già in casa** salvo IWM (1 chiamata Yahoo) | 3-6% se regge, probabilità 0,07: circa 0,3 |

Regole in `prova_032/REGOLE.md` ... `prova_035/REGOLE.md` (con `griglia.py`). Non proposti: squeeze di volatilità (indicatore senza perché), opzioni (nessun dato storico gratuito), le fabbriche di ricerca automatica dei video (già 18-21). La colonna «Regole» del registro (con il codice del salvataggio) la scrive la sessione principale.

## 22 dicembre 2026, pomeriggio: giro dello scout (prove 141-143 con regole)
Stime nostre, non misure (punti l'anno sopra lo SPY se riesce x probabilità). Cercate nel registro per autore, titolo e nome.

| Prova | Idea (fonte) | Guadagno atteso (stima) | Regole |
|---|---|---|---|
| 141 | Tendenza sui futures (DBMF) sopra lo SPY con SSO, senza debito (Hurst, Ooi, Pedersen 2017; return stacking) | circa 0,9 (3 punti, probabilità 0,30) | `ricerca/prova_141/REGOLE.md` |
| 143 | Offerte di riacquisto con precedenza sotto 100 azioni (moduli SC TO-I) | circa 0,6 (2 punti, probabilità 0,30) | `ricerca/prova_143/REGOLE.md` |
| 142 | «TQQQ for the long term» dei forum, con UVXY | circa 0,5 (10 punti, probabilità 0,05) | `ricerca/prova_142/REGOLE.md` |

**Non proposta**: notizie nuove contro vecchie con le notizie di Alpaca (seguito della 139): riprovato il 22 dicembre, risposta vuota per le date chieste fra 2015 e marzo 2025 (AAPL, TWTR, FRC, e senza simbolo 2015-2024); la prima notizia di AAPL è del 29 aprile 2026, fonte fiscal.ai e non Benzinga. Senza storia non si prova.
**Da riaprire (già nel registro)**: www.sec.gov oggi risponde 200 (indici EDGAR, ricerca nel testo): le prove 25 e 48 e forse 70, 72, 77, 79 erano ferme per il sito bloccato o per i simboli.

## 22 dicembre 2026, sera: giro dello scout (prove 144-150 con regole)
Stime nostre, non misure (punti l'anno sopra lo SPY se riesce × probabilità). Cercate nel registro per autore, titolo e nome.

| Prova | Idea (fonte) | Perché | Guadagno atteso (stima) | Dato |
|---|---|---|---|---|
| 144 | Accordi per contanti con i simboli di allora dai file «fails» della SEC, sopra SSO (seguito di 66, 70, 77; Mitchell e Pulvino 2001) | la copertura passa da 43,5% a 60,4% (misurata) | circa 0,9 (3 punti, 0,30) | pronto salvo barre rettificate |
| 146 | Davanti al ribilanciamento dei fondi pensione, segnale a soglia (Harvey, Mazzoleni, Melone 2025) | flusso forzato, cambia lato, più grande nelle turbolenze; la 45 non ha il segnale a soglia | circa 0,8 (4 punti, 0,20) | pronto |
| 145 | Ultima mezz'ora nei giorni di gamma negativa (Baltussen e altri 2021) | chi si copre per forza; scatta nei ribassi; niente interessi | circa 0,75 (3 punti, 0,25) | GEX già in casa; SPY al minuto |
| 147 | Una quota prima del raggruppamento che arrotonda all'intero (forum, video) | solo per conti piccoli, zero legame con la borsa | circa 0,75 (2,5 punti su 40.000 $, 0,30) | **manca la conferma del broker**; non cresce col conto |
| 148 | Attivisti nei fondi chiusi, 13D (Bradley e altri 2010) | lo sconto si dimezza per forza | circa 0,45 (3 punti, 0,15) | da scaricare (EDGAR, gratis) |
| 149 | Biotecnologie sotto la cassa netta (Graham; Oppenheimer 1986) | vendite per mandato; liquidazioni e attivisti | circa 0,4 (6 punti, 0,07) | da scaricare (companyfacts, gratis) |
| 150 | Servizi pubblici come spia del rischio (Bilello e Gayed 2014) | si ruota invece di uscire; 2016-2024 fuori campione | circa 0,15 (2 punti, 0,08) | pronto |

**Fonte dei simboli (utile anche altrove)**: i file «Fails-to-Deliver» della SEC (240 file 2015-2024 in `ricerca/prova_144/dati/ftd`, `scarica.py`) danno simbolo, CUSIP e nome di allora. Possono riaprire 72 e 79 (copertura da misurare come primo passo) e controllare i simboli riusati (trappola 51). La 79 chiede anche i moduli 8-K 3.01, non ancora scaricati.

**In coda senza regole (motivo)**
* Uscire dalla borsa solo se la tendenza è negativa e la disoccupazione sale (blog Philosophical Economics, 2016): nel 2016-2024 c'è una sola recessione, troppo breve: non misurabile.
* Titoli usciti dagli indici comprati per 1-3 anni (Arnott e altri 2023): vende per forza chi segue l'indice, ma scende più dello SPY; circa 0,3; da scrivere dopo la 144 (stessa fonte dei simboli).
* Rotazione con «canarini» (Keller e Keuning 2018): vicina alla 28, sotto lo SPY nei suoi anni fuori campione a quanto ci aspettiamo; circa 0,1.
* Fondi a leva su un solo titolo venduti in coppia: dati solo dal 2022 e prestito caro.
* Comunicati letti da un modello linguistico: solo in avanti (dopo il suo addestramento).
* Vendere in giornata le azioni minuscole salite molto (forum): non prestabili, non eseguibile.
* I «fails» alti come segnale di vendita allo scoperto: proprio i titoli che non si possono prendere in prestito.

## 23 dicembre 2026, mattina: giro dello scout (prove 154-155 con regole)
Stime nostre, non misure (punti l'anno sopra lo SPY se riesce × probabilità). Cercate nel registro per autore, titolo e nome.

| Prova | Idea (fonte) | Perché | Guadagno atteso (stima) | Dato |
|---|---|---|---|---|
| 154 | Contro i flussi dei fondi quotati: lunghi i più riscattati, corti i più comprati, sopra lo SPY (Brown, Davies, Ringgenberg 2021) | spinta di prezzo di chi non sa nulla, poi rientra; in pari, slegata dalla borsa; dato mai usato | circa 0,5 (2 punti, 0,25) | gratis, State Street, 57 fondi dal 2006 (provato) |
| 155 | Più o meno SPY secondo le quote nate nei fondi a leva al rialzo e al ribasso (Davies 2022) | stessa spinta, ma di chi specula; dato mai usato; 2019-2024 fuori campione | circa 0,45 (3 punti, 0,15) | gratis, ProShares, dal 2006 (provato) |

Regole in `ricerca/prova_154/REGOLE.md` e `ricerca/prova_155/REGOLE.md`.

**In coda senza regole (motivo)**
* Giorni di grandi pagamenti di dividendi, che vengono reinvestiti (Hartzmark e Solomon, «Predictable Price Pressure», 2021-2022): circa 0,25. **Manca** la data di pagamento prima del 2020 (Alpaca: assente 2016-2019, 80% nel 2020, completa dal 2021; il piano gratuito FMP non dà la storia); servirebbe un fornitore a pagamento (prezzo da controllare). Vicina alla 85-86.
* Crolli d'apertura con notizia della SEC venduti e tenuti più giorni: circa 0,1; la 90 l'ha già misurato (−0,31% a 10 giorni senza costi) e costi più prestito ne mangiano più di metà.
* Borse di notte: **il dato del passato non basta**. Alpaca (`feed=boats`) non ha barre il 4/9/2024 e le ha dal 1/10/2024: nello sviluppo ci sono circa tre mesi. Si può solo misurare in avanti (dal 2025 è periodo chiuso).
* Rientro del prezzo dell'asta di chiusura nei giorni di ribilancio degli indici (Bogousslavsky e Muravyev 2023): circa 0,2; lo scarto si forma nell'asta, l'ordine va mandato entro le 15:50 e dopo costa come fuori seduta.
* Titoli di Stato venduti nei primi giorni del mese (l'altro lato della 153): circa 0,2; prove esterne deboli.
* Rimbalzo dopo le offerte di azioni e di obbligazioni convertibili (vendita forzata; Corwin 2003; Choi, Getmansky e Tookes 2009): circa 0,3; da scaricare e classificare i documenti SEC (gratis). Da scrivere dopo la 154 e la 155.
* Insieme dei piccoli flussi già provati (88, 146 e altri): non ora; scegliere i pezzi dopo averne visto i risultati non è una prova pulita.

## 23 dicembre 2026, secondo giro: prove 156-158 con regole
Stime nostre, non misure (punti l'anno sopra lo SPY se riesce × probabilità). Cercate nel registro per autore, titolo e nome. Nessun rendimento né segnale guardato.

| Prova | Idea (fonte) | Perché | Guadagno atteso (stima) | Dato |
|---|---|---|---|---|
| 156 | Fondi obbligazionari quotati a sconto sul valore della quota, coperti con un fondo simile, sopra lo SPY (Fulkerson, Jordan, Riley 2014) | chi vende di fretta, spesso nei crolli, accetta un prezzo sotto il valore; mai provato | circa 0,4 (1,5 punti, 0,25) | gratis, State Street, 23 fondi (provato) |
| 157 | Entrate negli S&P 400 e 600 comprate fino all'ingresso, coperte, sopra lo SPY (seguito di 67 e 78) | acquisto forzato dei fondi indicizzati; molti casi | circa 0,2 (2 punti, 0,10) | in casa (78): 400 2017-2024, 600 2020-2024 |
| 158 | Fine mese in obbligazioni societarie, comunali, mutui, inflazione, privilegiati (seguito di 153) | stesso obbligo di acquisto in altri indici | circa 0,15 (0,75 punti oltre la 153, 0,20-0,25); stessa finestra, non si somma | gratis, Yahoo |

**Trovato**: i file dello State Street usati dalla 154 danno anche il valore della quota di ogni giorno; non è corretto per i frazionamenti (JNK 36 poi 108 nel 2019).
Video (due ricerche su youtube.com: premio e sconto dei fondi quotati; fine mese di TLT e LQD): nessuna regola completa, nessuna presa.

**In coda senza regole (motivo; non scartate)**
* Rimbalzo dopo le offerte di azioni e di convertibili: circa 0,1. Nelle convertibili il calo viene da chi vende allo scoperto per coprirsi e **resta** venduto fino a conversione o scadenza: non c'è una ragione forte per un rientro;
  dopo le offerte di azioni gli studi trovano rendimenti deboli (Loughran e Ritter 1995). Costa la classificazione di migliaia di documenti SEC e i simboli delle società uscite (i file «fails» aiutano): si fa dopo le 156-158.
* Obbligazioni lunghe nei tre giorni della banca centrale (Hillenbrand, *Review of Financial Studies* 2025): la finestra raccoglie la direzione di lungo periodo dei tassi; nel 2022-2024 i tassi salivano. Circa 0,1; dato pronto.
* Cambio di fine mese per le coperture dei grandi investitori (Melvin e Prins 2015): circa 0,15; cade negli stessi giorni della 153 e della 158; serve la barra al minuto delle 11 di New York.

## 23 dicembre 2026, terzo giro: nessuna prova nuova con regole
Nessun rendimento né segnale nuovo calcolato: controllata solo la presenza dei dati.

### La 96 divisa su più giorni del mese: non vale una prova
* **Il risultato è già stato visto**: il revisore l'ha calcolata (`revisioni/2026-12-23-prove-020-050-056-096.md`, Alto 1): 21 quote scaglionate, 2016-2024, Sharpe oltre i contanti 0,683, 9,9% l'anno, discesa −24,4%.
  Lo SPY degli stessi giorni fa 0,73, 14,4% e −33,7%. Il criterio del proprietario (rendere di più) non passa: la risposta è nota prima di scrivere le regole.
* Nemmeno le altre forme possono dire qualcosa di pulito: la decisione ogni giorno (0,84) è già vista; scegliere una leva o un numero di quote adesso sarebbe scegliere dopo il risultato; il 2025-2026 della 96 è già aperto.
  Anche la versione di fine mese (la migliore di quelle viste) rende 12,4% contro 14,4%: la regola toglie rischio, non aggiunge rendimento.
* Effetto sul secondo conto demo: niente si cambia senza l'ok del proprietario; il numero da aspettarsi dalla 96 è 0,65-0,70, non 0,91. Se un giorno si volesse misurare in avanti la forma scaglionata, la definizione
  è quella del revisore (21 quote, una per ogni giorno di decisione da 0 a 20 prima di fine mese, stessa regola): è la sola misura pulita che resta, e non è una prova nuova.

### Idee: una sola con un perché forte, ferma sul dato (in coda, non scartata)
* **Il giorno in cui il dividendo viene pagato** (Berkman e Koch, «DRIPs and the Dividend Pay Date Effect», *Journal of Financial and Quantitative Analysis* 2017; Ogden 1994). Chi reinveste in automatico compra quel giorno
  senza guardare il prezzo; nelle azioni ad alto dividendo il titolo sale e poi rientra. Regola possibile: comprare alla chiusura del giorno prima del pagamento le azioni ad alto dividendo fra le più scambiate, vendere alla chiusura
  del giorno di pagamento, coperte con lo SPY, sopra uno SPY intero. Tutti i giorni dell'anno, slegata dalla borsa. Mai provata (la 15 usa il mese dello stacco, la 87 i cambi di dividendo).
  Stima nostra: 2 punti l'anno con probabilità 0,15, circa 0,3; il dubbio principale è il costo (0,14% a operazione sul titolo) contro un effetto pubblicato di poche decine di punti base, forse calato.
* **Il dato del 2016-2019 manca**: nel file Alpaca `p15_dividendi_alpaca.csv.gz` la data di pagamento è uguale allo stacco nel 2016-2018 (100%) e nel 2019 (95%); buona dal 2021 (nel 2020 quasi tutta). Alpha Vantage (provato con IBM): vuota fino al 2019.
  `api.nasdaq.com` non risponde da questa macchina; `dividendhistory.org` dà una pagina senza tabella; `stockanalysis.com` mostra solo le ultime circa 20 righe. Con Alpaca si potrebbe fare 2020-2024 (come la 132, che parte dal 2019):
  le regole non sono scritte perché la richiesta del giro è 2016-2024.
* Stesso dato mancante per i giorni di grandi pagamenti di tutto il mercato (Hartzmark e Solomon, *American Economic Review* 2025), già in coda dal mattino.

**Altro guardato e non scritto**: scadenza fissa dei fondi chiusi (mancano i valori dei fondi già liquidati); lista dei titoli con consegne mancate (il lato che conta è il corto, non prendibile in prestito); momento in giornata sui fondi di
obbligazioni (pochi punti base contro 0,14% di costi). Video (due ricerche su youtube.com: strategia sul giorno di pagamento; strategie che guadagnano nei crolli): nessuna regola completa, nessuna presa
(per esempio `youtube.com/watch?v=LV5vDK6PDFc`, `youtube.com/watch?v=pgDDmOFuKDI`).

**Aggiornamento dello stesso giorno**: la sessione principale accetta il periodo corto per il giorno di pagamento del dividendo. Regole scritte in `ricerca/prova_159/REGOLE.md` (sviluppo aprile 2020 - 2024; prima il controllo delle date sui documenti SEC).
