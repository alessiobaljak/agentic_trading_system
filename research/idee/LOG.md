# Registro di strategy-scout (voci aperte e ultime 10; il resto in ARCHIVE.md)

Le idee nuove proposte dal cercatore di idee (dall'11 novembre 2026), con il perché forte e la fonte. Le regole delle prove stanno nei
file delle prove; la riga nel registro la scrive la sessione principale.

## Voci aperte
- Prova 149, la 1:1:1 (idea del proprietario): regole scritte dalla sessione principale l'11 novembre, in corso con strategy-researcher.

## Ultime voci
- 11 novembre 2026: agente creato (il proprietario: «non fermarti a cercarne di nuove [...] dovremmo continuare a provare cose nuove»).
- 11 novembre 2026 (primo giro): proposte 2 idee. (1) l'asimmetria realizzata dai minuti (Amaya e altri, JFE 2015; Kumar 2009), come G1 ma
  con un altro segnale: regole scritte in `programma7/OTTANTOTTESIMA.md` (prova 150, 2 varianti). (2) la semivarianza al rialzo e al
  ribasso (Bollerslev, Li e Zhao, JFQA 2020): solo idea, non scritta (parente della prima, si decide dopo il suo esito). Controllati:
  registro già copre funding, premio, volume, interesse aperto, beta, volatilità, notizie, Hyperliquid, Coinbase, Kraken.

- 11 novembre 2026 (secondo giro): proposte 2 idee. (1) il weekend dei perpetui su azioni (circa 150 contratti mai usati come segnale,
  esclusi dall'universo da `esclusi.py`): rimbalzo del lunedì, long/short a quinti sul rendimento venerdì 22:00 - lunedì 00:00 (mercato
  sottile mentre Wall Street è chiusa; fonti generali Kyle 1985 e Jegadeesh 1990, nessuno studio diretto): regole in
  `programma7/OTTANTANOVESIMA.md` (prova 151, 1 variante; servono le candele da 1 ora da scaricare; storia corta, giudizio in avanti
  dal 16 novembre). (2) il ritardo delle monete piccole sul Bitcoin (Hou, RFS 2007, diffusione lenta dell'informazione): solo idea,
  indicatore sul prezzo, probabilità bassa, non scritta. Scartate dopo il controllo: sblocchi, opzioni, stablecoin, posizioni dei grandi
  conti, liquidazioni, notizie, trader di Hyperliquid, rimozioni, funding a intervalli: già in registro.

- 12 novembre 2026 (terzo giro): proposte 2 idee. (1) il libro degli ordini fra le monete, ogni giorno come G1 (long il quinto con più
  ordini fermi dal lato dei compratori entro il 5% o l'1%; Cao, Hansch e Wang, JFM 2009; Cont, Kukanov e Stoikov, JFEC 2014): dati
  `bookDepth` di Binance dal 2 gennaio 2023, gratis, mai provato su 100 monete (solo 24 monete a ore nel programma 5): regole in
  `programma7/NOVANTUNESIMA.md` (prova 153, 2 varianti). (2) la base dei future trimestrali di Binance su Bitcoin ed Ether (file
  `futures/um/daily/klines/BTCUSDT_<scadenza>` esistono, verificato): solo idea, non scritta (due soli contratti, serie nel tempo, pochi
  casi, parente del premio e del funding già provati). Scartate dopo il controllo: (a) il funding di Hyperliquid è già in registro
  (prove 135 e 137); Bybit non è raggiungibile da qui e OKX dà il funding solo per gli ultimi mesi (non verificato a fondo); (c) la quota
  del Bitcoin sul mercato è un indicatore sul prezzo (nessuna prova dirette in registro, ma vicina a «rotazione» prova 127).

- 13 novembre 2026 (quarto giro, 00:17): proposta 1 idea. La dimensione media dello scambio (dollari diviso numero di scambi, colonna
  `count` delle candele, mai usata) fra le monete, come G1: regole in `programma7/NOVANTADUESIMA.md` (prova 154, 2 varianti; Barber, Odean
  e Zhu RFS 2009; Boehmer e altri JF 2021). Solo idea, non scritta: l'illiquidità di Amihud (JFM 2002; Brauneis e altri, JBF 2021), mai
  in registro ma universo di 100 monete tutte liquide, probabilità bassa. Scartate: rapporto volume derivati/pronti (prova 101), acquisti
  aggressivi (prova 9), base dei future trimestrali (resta idea: due soli contratti).

- 13 novembre 2026 (quinto giro, 08:17): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido). Controllate nel registro
  (`--cerca`): le tre idee passate il 12 novembre (funding fra borse: Hyperliquid già provato, prove 135 e 137, Bybit non raggiungibile, OKX solo
  pochi mesi; base dei trimestrali: solo due contratti su Bitcoin ed Ether, resta idea; dominanza del Bitcoin: indicatore sul prezzo, vicino a
  «rotazione», prova 127). Valutate e scartate: (1) gli hack dei protocolli (DefiLlama `api.llama.fi/hacks`, 1.351 voci, 560 dal 2021 sopra 1 milione
  di dollari; nota della sessione principale: già provati, idea 128 → prova 146, AT): quasi tutti protocolli senza perpetuo su Binance, stima di pochi decine di eventi abbinabili, t da 3 fuori portata e
  la data è solo il giorno; (2) le visite a Wikipedia per moneta (mai in registro): stesso concetto dell'attenzione delle notizie, già no (prova 138,
  Sharpe -0,07 e -1,22), copertura parziale delle monete, il limite di richieste dell'API blocca lo scarico; (3) l'effetto del quarto d'ora (Kim e
  Hansen, arXiv 2607.09426, luglio 2026, sei perpetui di Binance: lo squilibrio degli ordini all'apertura dei quarti d'ora prevede i rendimenti a 4-12
  ore): fatto nuovo, ma serve il flusso dei singoli scambi (nelle candele da 1 minuto c'è solo il volume dei compratori aggressivi), l'orizzonte
  sono ore (costi di circa 0,12% a giro), e il segnale a livello di moneta è parente della prova 9; resta idea, non scritta; (4) la stagionalità per
  ora del giorno sul Bitcoin: nessuna prova in registro, ma è un indicatore sul prezzo e il perché economico è debole. Lezione delle ultime 5 prove
  (150-154) tenuta presente: nessun altro segnale giornaliero fra monete dalle sole candele o dal libro.

- 13 novembre 2026 (sesto giro, 12:17): proposta 1 idea. G1 con il freno dell'indice di paura delle opzioni (DVOL di Deribit, serie giornaliera
  verificata dal 23 marzo 2021): sopra l'80% del rango a 180 giorni l'esposizione scende a metà (A) o a zero (B); mai usato come freno di G1
  (prova 47 era direzione del Bitcoin, prova 42 volatilità passata su F5, no). Regole in `programma7/NOVANTATREESIMA.md` (prova 155, 2 varianti;
  Moreira e Muir JF 2017; Brunnermeier e Pedersen RFS 2009). Probabilità medio-bassa, detto nel file. Scartate dopo il controllo: diluizione
  (idea 131 già in registro), offerta delle stablecoin (prove 44 e 100), inclinazione delle opzioni (121-122), premio DVOL (47); attività degli
  sviluppatori su GitHub (mai in registro, ma limite di richieste senza chiave, abbinare repository a 100 monete è lavoro manuale, studio non
  solido: non scritta); flussi verso le borse (storico gratuito lungo non trovato).

- 13 novembre 2026 (settimo giro, 16:17): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido). Angolo: gli annunci di Binance
  (`scarico_annunci.json`: 2.294 quotazioni, 4.500 notizie, 446 rimozioni; caricatore `research/programma6/annunci.py`). Controllo nel registro
  (`--cerca`) delle quattro categorie: (1) etichetta di sorveglianza: già provata (prove 21 E1, 88 eventi, e 43 Q2; 2026 senza vantaggio dopo i 5
  minuti); (2) cambio dell'intervallo del funding / funding al tetto: già provato (prova 26 E4, 62 eventi, passa l'esame scritto ed è nel paper;
  prova 27 conferma su Gate non confermata; prova 70 entrata all'ora, no); (3) tetto del funding e leva massima: la leva è la prova 103 (tagli,
  2026 −3,31%), il tetto del funding è dentro E4; (4) perpetui nuovi con leva alta: le monete appena quotate sono le prove 18 e 30 (N1-N3), la
  quotazione a pronti la 43; un'entrata prima del lancio del perpetuo è impossibile (non si scambia fino al debutto) e dopo il debutto è N1-N3.
  Nessuna categoria libera. Non scritta: l'annuncio del perpetuo nuovo come evento a sé (parente di N1-N3, e ora Binance ne quota 2-3 al mese:
  pochi casi nuovi, t da 3 fuori portata). Nessuna riga di registro da preparare.

- 14 novembre 2026 (ottavo giro, 08:17): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido). Controllato: (1) idee del proprietario mai
  provate: `docs/decisioni_del_proprietario.md` e `docs/backlog.md` non ne contengono di aperte (le strategie 27-28 sulle opzioni sono la prova VO, voce 110);
  (2) calendario macro: il dato dell'inflazione è già la voce 98 (G23); la riunione della Banca centrale americana (deriva prima della decisione, Lucca e
  Moench, JF 2015) non è in registro (`--cerca FOMC` = 0), ma sono circa 8 eventi l'anno, un solo asset (Bitcoin): circa 40 casi dal 2022, t da 3 fuori
  portata, e lo studio vale per le azioni; resta idea, non scritta; (3) scadenza mensile delle opzioni (blocco dei prezzi): un asset, indicatore, perché debole;
  (4) studi di agosto-novembre 2026 su perpetui: nessuno nuovo trovato oltre al quarto d'ora (Kim e Hansen, già nel giro del 13 novembre). Nessuna riga di registro.

- 14 novembre 2026 (nono giro, 12:17): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido). Angolo: i fatti visti in avanti nei dati
  raccolti da noi. Controllato: (1) notizie (`research/notizie/archivio`, 15 giorni dal 30 ottobre) e monete di tendenza (15 giorni): già coperte dalle prove
  138 e 145 e dall'idea 126 (verdetto in avanti non prima del 30 aprile 2027); un tipo di notizia seguito da un movimento è un indicatore su testo con pochi
  giorni e pochi casi, t da 3 fuori portata; (2) conti di Hyperliquid (`HYPERLIQUID_CONTO.md`, 12 giorni, 3 gruppi): copiare e il contrario sono le idee 132 e
  135 (in avanti); «le balene prima di una fiammata» sarebbe la stessa misura letta per moneta, con soli 12 giorni di posizioni (4 ore) e una decina di
  fiammate: nessuna regola seria si può scrivere né provare ora (`--cerca balene` e `--cerca liquidazion` = 0, ma il dato è troppo corto); si riguarda
  quando le posizioni raccolte superano i 3 mesi (circa febbraio 2027); (3) HLI, DXI e candidate a tavolino: già in registro (135, 137, 140), nessun
  fatto ripetuto nuovo oltre ai numeri in avanti già seguiti. Nessuna riga di registro.

- 15 novembre 2026 (richiesta del proprietario «pensa fuori dagli schemi», rendimento regolare con soli prodotti di Binance): **una regola scritta**,
  `programma7/NOVANTASETTESIMA.md` (prova 159, base dei future trimestrali di Bitcoin ed Ether come rendimento fisso, Schmeling, Schrimpf e Todorov, BIS 2023;
  dati gratuiti su data.binance.vision: coin-margined dal 2020, USDT dal 2022; netto atteso 3-8% l'anno su capitale con riserva, probabilmente meno nel 2025-2026;
  diversa dall'idea 139 che era un segnale). Non scritte: (1) Launchpool e HODLer Airdrop con il BNB coperto: negli annunci scaricati ci sono solo i titoli
  (nessuna quantità, né il totale di BNB bloccato nel pool, da cui dipende la quota per BNB), quindi il rendimento in gettoni non si ricostruisce dal passato;
  il prova BL (115) ha già misurato il BNB negli annunci; la parte del funding del BNB è la prova 157 su un'altra moneta; si segue in avanti raccogliendo i
  gettoni ricevuti, non si prova; (2) altre strade guardate: prestito del USDT (Earn/margine): tasso non scaricabile storico gratis, sotto la base; spread tra
  future trimestrale e perpetuo: stesso dato della 159 e in quella si legge come controllo. Riga del registro nel file.

- 15 novembre 2026 (decimo giro, 08:17): proposta 1 idea, una regola scritta: `programma7/NOVANTOTTESIMA.md` (prova 160): miscela G1 + funding coperto di Bitcoin
  ed Ether (80/20 e 60/40, riequilibrio mensile, serie già calcolate; esame scritto più «utile» sulla discesa e sui mesi negativi). Angolo 1 (mettere
  insieme): nel registro nessuna miscela con G1 e il coperto (`--cerca miscela` = 0; le miscele sono tutte fra strategie di direzione, prove 15-33); G1 + G1N
  scartata (G1N è una variante di G1, correlazione alta). Angolo 2 (dati Binance mai usati): `--cerca topLong`, `top trader`, `prestito`, `basis` = 0 nel
  registro, ma non scritta nessuna: statistiche dei top trader e opzioni europee di Binance hanno solo uno storico breve (circa 30 giorni sull'API, non
  verificato qui: da controllare prima di scrivere), prestito del margine non scaricabile storico; il premio pronti-perpetuo è la prova 128 (BP) e la base 159.
  Probabilità media-bassa per la miscela; il rischio vero del coperto resta non misurato.

- 16 novembre 2026 (giro delle 08:17): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido). Angolo 1 (lato comprato di G1): le fasce di
  grandezza e i due lati sono già misurati (`MIGLIORARE_G1.md`, voci 151-181: il comprato lavora in tutte le fasce, il funding 2026 viene soprattutto da lì); la
  voce 12 ha diviso solo il lato venduto per età e fiammate. Un taglio simile sul comprato (per età o grandezza) sarebbe una variante di G1 scelta guardando i
  dati, stessa famiglia di prove, e non ho trovato uno studio serio che dica cosa fanno le monete con il funding più negativo nei giorni dopo (la prova 141 è il
  funding che gira da positivo a negativo). Angolo 2 (archivio pubblico di Binance): `--cerca` su interesse aperto, acquisti a mercato, top trader, rapporto long/short,
  liquidazioni: interesse aperto e acquisti a mercato sono già in K1/K2 (G6, P2), le liquidazioni sono LQ (112) e le prove 157-161; nessuna serie dell'archivio
  davvero mai usata. Nessuna riga di registro.

- 17 novembre 2026 (giro delle 12:17): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido). Controllato con `--cerca`: (1) ora del giorno e
  regolamento del funding (Eross e altri 2019, Wen e altri 2022; Vojtko e Padysak 2022 su Bitcoin): `--cerca UTC` trova solo G25 (rendimento delle prime 23 ore); un
  vantaggio per ora vale circa 0,01-0,03% e i costi di un giro (0,04% a limite, 0,10% a mercato) lo mangiano: è un indicatore sul prezzo, la lezione dice no;
  (2) funding di un'altra borsa (Bybit, OKX): Bybit e Kraken non sono in registro, ma l'idea è la stessa delle prove 135 e 137 (Hyperliquid contro Binance), stessa
  famiglia di prove; (3) sblocchi dei token e diluizione: già prove 74 e 131; il calendario di DefiLlama ora risponde 402 (a pagamento), niente dati nuovi;
  (4) stagionalità di giorno della settimana, fine mese: nessuna fonte seria con ragione economica, un asset, pochi casi. Nessuna riga di registro.

- 18 novembre 2026 (giro delle 08:17): proposta 1 idea, una regola scritta: `programma7/CENTESIMA.md` (prova 162, idea 147): il funding fra il perpetuo in USDT e
  quello in USDC della stessa moneta (vendere il contratto che paga di più, comprare l'altro; senza rischio sul prezzo; mai provato: `--cerca USDC` = 0; dati
  gratuiti di data.binance.vision dal gennaio 2024, verificata solo l'esistenza dei file; meno di 3 anni di storia; meccanismo: He, Manela, Ross e von Wachter, arXiv
  2212.06888). Probabilità medio-bassa (lordo piccolo, spese di quattro gambe), detto nel file. Scartata: la chiusura dei perpetui di Binance dopo l'annuncio (134
  annunci «Will Delist» su perpetui dal 2021): già G13 e G13C (prove 71 e 107). Altri angoli controllati con `--cerca`: fine settimana (solo azioni e CME), ETF (G24),
  halving (0, ma 3 eventi: t da 3 fuori portata). Nessun'altra idea forte.

- 18 novembre 2026 (giro delle 12:17): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido, dopo la prova 162). Controllato con `--cerca`:
  (1) illiquidità di Amihud (`--cerca Amihud` e `illiquid` = 0): mai provata, ma è un segnale fra monete dalle sole candele (prezzo e volume), parente di 9, 66 e 150,
  e le 100 monete sono tutte liquide: la lezione delle prove 150-154 dice no; (2) asimmetria, beta, lotteria: già 9, 52, 66, 86, 88, 150; (3) ritorno a breve
  (reversal): nessuna voce con quel nome, ma è un indicatore sul prezzo coperto dalle prove di momento e inversione dei programmi 5-6; (4) funding fra contratti
  della stessa moneta in valuta diversa: la 162 (no per le spese dei cambi di lato). Nessun dato nuovo né fatto in avanti nei nostri dati che lo giustifichi:
  non vale abbassare lo Sharpe corretto delle strategie in corso. Nessuna riga di registro.

- 19 novembre 2026 (giro delle 08:17): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido, dopo la prova 162). Controllato: (1) perpetui
  Binance su azioni, petrolio e oro (TradFi): il weekend è la prova 151 (dati troppo corti, numeri negativi, ricalcolo mensile a tavolino), il trader 1 e
  l'idea 41 del registro li tengono fuori per i pochi mesi di storia (da giugno 2026); un'altra regola sugli stessi contratti ripeterebbe la stessa
  mancanza di dati; (2) le scartate dei giri 13-18 novembre (annunci, calendario macro, ora del funding, altre borse, ritorno a breve, Amihud) restano
  scartate: nessun dato nuovo né fatto in avanti nei nostri dati le cambia; (3) nessun'idea del proprietario aperta non provata. Con 332 prove nel conto,
  una prova senza un perché forte abbassa lo Sharpe corretto di G1 e delle altre in corso. Nessuna riga di registro.

- 20 novembre 2026 (giro delle 08:17, angolo: il rischio di G1): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido). Controllato con
  `--cerca` e grep su `MIGLIORARE_G1.md`: ogni freno ragionevole è già provato. Esposizione secondo la volatilità passata: prova 42 (F6) e 155 (freno DVOL
  delle opzioni, Moreira e Muir); secondo il carry atteso: F5C (prova 89); secondo il clima del mercato: prova 92; interruttore sulle perdite del conto: 93
  e 94 (G1-S, G1N-S); tetto per moneta: 61 e 152; minimo di monete per lato: 124; fiammate sul lato venduto: 156 (la perdita sta nel giorno stesso, nessuna
  regola che agisce dopo la recupera); neutra al mercato: 88; leva: 120 e 158; quota di funding coperto: 160 e 161. Non resta un segnale di rischio con dati
  nostri, perché economico distinto e non già coperto; un altro freno sarebbe la stessa famiglia di prove con soglia scelta sui dati. `--cerca squeeze` = 0
  ma è il lato venduto delle fiammate (156). Nessuna riga di registro.

- 22 novembre 2026 (strategy-scout, angolo: fatto datato + obbligo): proposta 1 idea, regole scritte: `programma7/CENTOSETTIMA.md` (prova 169, idea 158): la
  scadenza delle opzioni di Deribit alle 08:00 UTC (i market maker chiudono la copertura): corto nell'ora prima, lungo nelle due ore dopo su Bitcoin ed Ether;
  circa 305 venerdì e 70 ultimi venerdì per moneta dal 2021; fonte: API pubblica di Deribit (prova fatta) e candele orarie di Binance; studio su Finance Research
  Letters 2021-2023 (letto solo da un riassunto). Probabilità bassa (quattro scambi, circa 0,24%). Scartate: ETF a leva (ribilanciamento di fine giornata: storico
  dal giugno 2023, effetto piccolo, in giornata), cambi di contratto dei gettoni (meno di 20 eventi), dimezzamenti di altre monete (meno di 10), liquidazioni
  (già la 112). Nessuna riga di registro.

- 26 novembre 2026 (giro delle 08:17, regola del 21 novembre: niente idee da manuale): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido,
  dopo la prova 169). Controllato con `--cerca` e con prove di esistenza dei dati (solo conteggi di titoli, nessun prezzo): (1) ricerca automatica di regole con dati
  nascosti: già fatta con gli alberi (M1-M8, prove 14-29) e la esplorazione larga del programma 9; (2) modello linguistico sugli annunci di Binance: le categorie
  utili (rimozioni, monitoraggio, margini, quotazioni, gare, Launchpool) hanno già la loro prova con regole fisse, e dopo giugno 2026 i giorni sono troppo pochi
  per t da 3; (3) aggiornamenti di rete, hard fork, cambi di gettone: nell'archivio `notizie.json` 176 e 152 titoli ma quasi tutti 2020-2022 (2023-2025: meno di 35
  in tutto, pochi con perpetuo): materia prima in esaurimento; (4) ricavi dei protocolli che tornano ai possessori (DefiLlama, 420 protocolli, gratis): è «valore»
  e riacquisti, parente di 116 (Sharpe 0,33) e 131 (0,13): fattori pubblicati spenti; (5) tassi di prestito di Aave e Compound come interesse a ribasso on-chain:
  la storia (`yields.llama.fi`) risponde 402 (a pagamento); (6) attenzione su Wikipedia: il server blocca l'indirizzo (troppe richieste), e GA (prova 138) copre
  l'attenzione dai giornali; (7) residui da fattori statistici (PCA), coppie: prova 40 e lezione degli indicatori sul prezzo; (8) Polymarket (API gratuita
  `gamma-api.polymarket.com`, mai usato): probabilità di eventi macro, pochi eventi indipendenti e storia breve, non regge t da 3. Nessuna riga di registro.

- 27 novembre 2026 (tre strategy-scout insieme, con lenti diverse: A, i dati di Binance gratuiti e mai usati; B, chi guadagna e come si
  vede; C, come lo farebbe un'intelligenza artificiale; poi per ogni idea un controllo avversario di novità e perché forte, flusso
  «idee-nuove-27nov»): **8 idee proposte con le regole scritte, 8 bocciate dal controllo, prima di ogni calcolo** (idee 160-167 della coda;
  bozze in `research/idee/bozze_2026-11-27/`, con «prova A1» e così via al posto del numero). 160 (A1) chi compra e chi vende per
  dimensione dell'ordine, dagli scambi uno per uno: variante delle prove 11, 154, 9, 133 e 153, e gli studi citati dicono il verso opposto
  su giorni; 161 (A2) l'ordine grande spezzato in corse di minuti: i dati sono già nelle candele da 1 minuto, il verso è già battuto (prova
  9, Sharpe −1,17) e il meccanismo già provato (133); 162 (A3) ricerca automatica sui flussi con 15 mesi nascosti: è A1 dentro gli alberi
  di M1-M8 e il metodo del programma 9 (prove 79-83), già scartata il 26 novembre; 163 (B1) copiare sul passato i conti di Hyperliquid
  scelti con i dati di prima: l'interfaccia gratuita dà solo le ultime 10.000 operazioni di ogni conto, quindi chi entra nel passato dipende
  da quanto ha operato dopo (si sceglie con il futuro), e 7 conti su 20 lavorano con sotto-conti; 164 (B2) le monete dove i conti bravi di
  Hyperliquid sono più comprati degli scarsi: variante di B1 e della prova 11 (Sharpe 0,06), fattore pubblicato dei gestori bravi; 165 (C1)
  le narrazioni trovate da un modello nelle notizie: il segnale resta il numero di articoli della prova 138 (−0,07) e l'idea della 143;
  166 (C2) il tono delle notizie letto da un modello: fattore pubblicato (Tetlock 2007, anche sulle crypto), terzo segnale dallo stesso
  archivio dopo la 138 e la 145; 167 (C3) i vicini di significato: è il momento dei pari della 143 e della 118 con i pari scelti dal testo
  (Hoberg e Phillips, 2018). Scartate dagli scout stessi: lo scalping a secondi (prova 133: +0,004% prima dei costi), i cambi dell'intervallo
  del funding (prova 26), le scadenze dei trimestrali (pochi eventi), il fondo di assicurazione e la chiusura forzata delle posizioni
  (nessuna storia), la composizione dell'indice (nessun dato gratuito), le metriche a 5 minuti (già usate: 11, 63, 112, 72), l'idea 27 (un
  programma, non un'idea), il funding attorno al pagamento (E4 e 133), il premio contro l'ultimo prezzo (indicatore), il copy trading di
  Binance (nessuna interfaccia pubblica: le posizioni le dovrebbe mandare il proprietario), l'idea 38 (lo spot senza vendere: nessun flusso
  forzato), i fondi quotati su Ether e Solana (storia corta), l'archivio di tutte le operazioni di Hyperliquid (a pagamento, con
  registrazione: deciderebbe il proprietario), il fondo HLP (solo in avanti), la gamma di Deribit (due serie), i flussi sulla catena
  (indirizzi a pagamento), il ponte di Hyperliquid (parente di SC), la ricerca automatica di regole (già M1-M8 e programma 9), gli annunci di
  Binance raggruppati (eventi già provati, troppo pochi dopo il 2023), un modello recente sulle notizie dopo giugno 2026 (22 settimane: t da
  3 impossibile; si segue in avanti), gli annunci di Upbit (bloccati da Cloudflare), l'attività su GitHub (fattore pubblicato, serve un
  account), lo scalping con l'apprendimento automatico (133 e 153), il contrario dei trader a leva di Hyperliquid (idea 135, in avanti).
  **Lezione**: `registro --cerca` legge solo le prove, non la coda delle idee: tre scout su tre non hanno visto idee già in coda (135, 150).
  Nessuna riga nella sezione 1 del registro.

- 28 novembre 2026 (giro delle 08:17, dati nuovi dal 27 novembre): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido). Controllato con
  `--cerca` e con la coda: (1) il mercato di Hyperliquid salvato a ogni giro ha 9 istantanee (un giorno): interesse aperto, funding e premio sono già
  coperti dalle prove 135 (HL), 137 (HLI), 163 (AF) e dall'interesse aperto di 11, 63, 80; senza storia non si arriva a t da 3, si può solo seguire in avanti;
  (2) i prezzi dei mercati di previsione dentro lo stesso file (id con «#», prezzi come 0,11/0,89) sono dati nuovi ma partono dal 27 novembre e sono pochi eventi
  indipendenti (stesso limite di Polymarket, 26 novembre); (3) il funding vero dell'interfaccia di Binance (`funding_api.py`) è una correzione del dato di G1, non
  un segnale; (4) i fogli dei fatti gravi sono già la misura in avanti di `FATTI_GRAVI.md`. Nessuna riga di registro.

- 29 novembre 2026 (giro delle 08:17, angolo: i fatti visti in avanti degli ultimi giorni): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido).
  Controllato con `--cerca` (depeg, USD1, WLFI, contagio, delist, sentiment = 0; stablecoin, ETF, paura = già coperti) e con la coda: (1) il crollo di WLFI
  con USD1 fuori aggancio: un solo evento, i fuori aggancio delle stablecoin grandi (USDC 2023, USDe ottobre 2025) sono pochi e ognuno con una causa diversa:
  non arrivano a t da 3, e la regola sarebbe scelta guardando l'evento di ieri; (2) le chiusure dei perpetui di Binance per i progetti in crisi: è la prova 165
  (PC, prevedere le chiusure: no) e le rimozioni sono già una prova a eventi; (3) i deflussi record dei fondi quotati: prove 99 (flussi IBIT, no e al contrario)
  e idea 63; (4) la paura al minimo: prove 125 (indice di paura e avidità) e 47 (opzioni), 155 (freno DVOL); (5) le stablecoin in entrata o in uscita: prove 44, 100,
  130. Nessuna riga di registro.

- 30 novembre 2026 (giro delle 08:17, partendo dal confronto settimanale di G1, dal giudice delle balene e dal paper delle candidate): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido).
  Controllato con `--cerca` (corti, esplod, tetto, peso massimo, stop, uscita, protezione, fiammat) e con la coda: (1) lo stop per moneta sui corti di G1 dopo il caso EVAA
  (8 volte in tre giorni, circa −3 punti sul paper, il demo non aveva la moneta): nessuna prova ha uno stop per singola moneta dentro G1, ma è un freno su una strategia
  in corso (vietato come idea nuova dal 21 novembre; è lavoro di strategy-improver, `MIGLIORARE_G1.md`), il tetto per moneta del 10% è già la prova 61 (G1T: peggiora la discesa),
  l'interruttore sul conto è la prova 93, le fiammate piccole sono 75, 76, 81, 82, 104; ed è un solo evento visto ieri, la soglia verrebbe scelta guardandolo. Se si prova, va
  come variante accanto a G1 con la soglia fissata sul passato prima di ogni calcolo, e la domanda vera per il conto vero (esistono EVAA e le altre sul conto vero?) è
  già nelle domande aperte del confronto. (2) giudice delle balene: dice che nessun conto guadagna in modo suo, quindi non dà un segnale (e 163, 164 sono bocciate il 27).
  (3) paper delle candidate: misura, non idea. Nessuna riga di registro.

- 1 dicembre 2026 (giro delle 08:17, lente: il calendario di dicembre): **nessuna idea con un perché forte, nessuna regola scritta** (esito valido).
  Controllato con `--cerca` (sblocc, unlock, opzioni, Fed, calendario, scadenz) e con la coda: (1) sblocchi di TRUMP, PUMP, WET: già la prova 74 (G15, 513 sblocchi
  dal calendario di DefiLlama, prima dello sblocco) e l'idea 131 (dopo lo sblocco: non si fa, il giorno dello sblocco la moneta risale); il «circa» di dicembre sono
  3 eventi, nessun t da 3; (2) scadenze delle opzioni: idea 70 (barrata) e prova 110 (VO); (3) riunione della Fed: prova 96 (G22) e idea 66 (barrata), inflazione prova 98 (G23);
  (4) calendario generico: idea 146 (non provabile: lo storico non c'è, solo le prossime due settimane; si salva in avanti). Nessuna riga di registro.

- 2 dicembre 2026 (giro delle 08:17, pista «Alpha» e dati nuovi): **una idea con regole scritte: DX** (prezzo del pool sulla catena contro il perpetuo di Binance,
  `research/idee/bozze_2026-12-02/DX.md (spostata in `research/programma7/CENTOOTTAVA.md`, prova 170)`; GeckoTerminal gratuito, mai usato: `--cerca dex/pool/catena` = 0; probabilità 10%).
  **Scartata la pista «Alpha» come segnale** (l'etichetta di `underlyingSubType`): 135 perpetui su 659 (20%), quasi tutti nati da marzo 2025 (il registro la
  nomina già: «gli airdrop e Binance Alpha (N3, 113)»; `tipi_contratto.py` la salva già, ma solo per togliere i contratti che non sono monete); è l'età
  e la dimensione della moneta detta in altro modo (N3, 32, 113), l'etichetta è quella di oggi per tutto il passato e le tolte non ci sono (chi è fallito
  manca: il corto sembrerebbe migliore), e dentro G1 sarebbe un filtro su una strategia in corso (vietato dal 21 novembre). Non aggiunge niente a G1.
  Altre scartate: l'elenco Alpha come previsione delle quotazioni nuove (dati solo di oggi, 2-3 perpetui al mese, 164 e 165), i dati di liquidità e di
  possessori dell'elenco (solo istantanea, nessuno storico); i margini e le leve del exchangeInfo (nessuno storico, si può solo raccogliere in avanti).

- 3 dicembre 2026 (idea del proprietario: «supporti e resistenze come un vero trader»): **una prova, regole scritte: SR**
  (`research/idee/bozze_2026-12-03/SR.md (spostata in `research/programma7/CENTONONA.md`, prova 171)`), da manuale per scelta del proprietario. Controllato con `--cerca supporto/resistenza` e il
  registro: già fatti indicatori e candele a 1-5 minuti (108, 111), griglia (109), numeri tondi su BTC ed ETH (136), 17 strategie di
  TradingView a valori di serie (46), tendenza, rottura a 20 barre e RSI su 10 monete (149), rottura del massimo di 60 giorni (programma 5).
  Nuovo: zone da massimi e minimi locali con almeno 3 tocchi, stop e uscita sul livello, 30 monete mese per mese, 4 ore e 1 giorno.
  4 varianti (rimbalzo e rottura confermata × 4 ore e 1 giorno), parametri fissi, controllo a entrate casuali che non conta. Probabilità circa 3%.

- 3 dicembre 2026 (giro delle 08:17, pista: i dati raccolti da noi in avanti): **nessuna idea con regole eseguibili oggi, nessuna bozza** (esito valido).
  Controllato con `--cerca` (tendenza, coingecko, hyperliquid, posizioni, conti) e con la coda (126, 132, 135, 150, 151, 152, 158) e con i dati:
  (1) notizie (`research/notizie/archivio`, 35 giorni, 13.750 articoli al 27 novembre): il segnale che ha un perché è già scritto e in misura in avanti
  (GA2 al contrario, `research/notizie/REGOLE.md`, 0 settimane finite); la lettura con un modello linguistico è l'idea 150/158 (dopo la data di
  addestramento, in avanti, fuori dal conto); (2) monete di tendenza di CoinGecko (`tendenze.csv`, 34 giorni, 3.450 righe): idea 126, già scritta
  «in avanti». Le monete grandi (BTC, ETH, SOL, HYPE, ZEC, PENGU) sono nella lista ogni giorno: il segnale è l'entrata nella lista, non la presenza.
  Con 34 giorni gli eventi indipendenti sono pochi e un esame con settimane efficaci e t robusto non può passare: **da provare con almeno 13 settimane
  (metà febbraio 2027), regole da scrivere prima di guardare i prezzi**; (3) posizioni dei conti di Hyperliquid (34 giorni, circa 40 conti dal 2
  novembre; 600 conti dal 30 novembre con le liquidazioni): ogni uso (copia, contrario, giudice, mappa) è già 132, 135, 151, 152 e le prove 163, 164;
  un segnale «quota netta dei conti grandi per moneta» sarebbe una variante di 135 con 5 settimane di storia; (4) fatti gravi (10 fogli): è l'idea 158,
  misura dopo 40 casi. Nessuna riga di registro.

- 4 dicembre 2026 (giro delle 08:17, compito del proprietario: «G1 su Hyperliquid»): **una prova con regole scritte: GH**
  (`research/idee/bozze_2026-12-04/GH.md (spostata in `research/programma7/CENTODECIMA.md`, prova 172)`). Domanda: il motore di G1 (F5 decisa ogni giorno, prova 57/PRIMA) con funding e prezzi di Hyperliquid guadagna come su Binance, e
  metà e metà migliora la strada del conto? Controllato con `--cerca "altra borsa"`, `hyperliquid`, `bybit`, `okx`: nessuna prova usa Hyperliquid come mercato dove operare
  (135, 137, 163 sono segnale o arbitraggio). Dati: funding orario e candele giornaliere di 213 monete già scaricati dalla 163; mancano i perpetui solo di Hyperliquid
  (HYPE e altri) e i ritirati. Spese: livello base 0,045% a mercato e 0,015% maker (documentazione ufficiale), scarto non ufficiale, fissato uguale a Binance con un controllo severo.
  2 varianti (A solo Hyperliquid, B metà e metà), esame dal 1° gennaio 2024 (143 settimane circa). Non è un'idea da manuale: è l'estensione di una strategia in corso, chiesta dal proprietario.

- 5 dicembre 2026 (giro delle 08:17, pista: il «prezzo giusto» del funding, dalla richiesta del proprietario sui modelli di prezzo): **nessuna idea nuova, nessuna bozza** (esito valido).
  Controllato con `--cerca premio/premium/funding` e `research/programma6/DICIANNOVESIMA.md`: la formula (premio medio più tasso fisso 0,01% ogni 8 ore, con il blocco
  che tiene il funding a 0,01% finché il premio sta fra -0,05% e +0,05%) è proprio il motivo con cui è stata scritta la prova 19 (P1 sul premio, P2 premio più funding, 7 giorni,
  indice orario di `scarico_premium`): P1 1,25, ma correlazione 0,83-0,92 con F3, stesso vantaggio misurato in un altro modo, corretto 0,33. Il «sorpreso» (premio di adesso meno funding pagato)
  è G11/prova sul funding fresco (idea 32) e P2; il premio contro il pronti come segnale è anche 4, 47 (Coinbase), 81 (Corea), 102, 109. Il funding prevedibile prima del regolamento
  da tenere sopra l'ora del regolamento è 46, 80, 76 e G2/G3. Un modello del funding per decidere ogni giorno sarebbe G1 con un altro nome del funding (filtro su strategia in corso, vietato dal 21 novembre).

- 6 dicembre 2026 (compito del proprietario: «replicare le regole dei trader, senza copy trading»): **una prova con regole scritte: prova 176**
  (`research/programma7/CENTOSETTANTASEIESIMA.md`, idea 173). Dato mai usato: le operazioni passate dei conti di Hyperliquid (`userFillsByTime`: 2.000 per
  risposta, solo le ultime 10.000 per conto, gratis). Sopravvissuti: regola ricavata da settembre 2026, provata su Binance 2021-agosto 2026 (nessun giorno
  in comune), con metà dei conti tenuta nascosta (cancello: AUC nascosta sopra 0,55) e costruzione neutra (comprato il quinto alto, venduto il basso) contro il «vendere e basta».
  Già fatto e non ripetuto: trader 1, 2, 3 (prove 75, 76, 77, 104, 136), copia 132, contrario 135, giudice 152, 175.

- 6 dicembre 2026 (giro delle 08:17; piste: fatti in avanti, dati mai usati, regole trovate in automatico): **una prova con regole scritte: PE**
  (`research/programma7/CENTOSETTANTASETTESIMA.md`, proposta idea 174, prova 177). Dato mai usato: Polymarket (mercati mensili «che prezzo toccherà
  Bitcoin/Ether/Solana/XRP», dal 2024, prezzi gratuiti verificati accessibili); segnale = da che parte pende la folla (probabilità di toccare +10% contro −10%), verso contrario fissato
  (Snowberg-Wolfers 2010, Kumar 2009, Bali-Cakici-Whitelaw 2011). Probabilità circa 3% (circa 100 settimane).
  Controllate e **non fatte** (con il perché):
  (a) vecchi bitcoin che si risvegliano (paura dei computer quantistici): nessun dato gratuito con l'età delle monete (Coin Metrics gratuito: solo indirizzi, flussi verso le borse e MVRV su BTC ed ETH;
      i flussi verso le borse sono già le idee 89 e 162; il MVRV è un indicatore di tempo su una moneta sola);
  (b) il crollo del Bitcoin come evento (e la copia dei trader solo direzione, prova 175): cadere dopo -X% è già momento/inversione (prove 67, 85) e freni (173);
  (c) ricerca automatica di regole sul pannello con dati nascosti: è M1-M7, K2 e la 162 (provati con alberi su ~70 ingredienti); un'altra ricerca con le stesse colonne ripete;
  (d) rete di anticipi e ritardi fra monete trovata dal computer (Chinco, Clark-Joseph e Ye, JF 2019): vantaggio per operazione sotto il costo di un giro (0,14%), non regge dopo i costi;
  (e) cambi di intervallo del funding come bandiera di folla affollata: è la prova 26 (E4) e il funding stesso già in G1;
  (f) segnali sulle azioni nel fine settimana (perpetui di Hyperliquid su azioni e petrolio): area `stock/`, non mia.
  Il tono delle notizie e i fatti gravi restano l'idea 158 (in avanti).

- 7 dicembre 2026 (giro delle 08:17, orientamento: strategie che guadagnano in giorni diversi da G1): **due prove con regole scritte**:
  `research/programma7/CENTOTTANTESIMA.md` (BP, il tasso di prestito orario di 183 monete su OKX, mai usato: la domanda di vendita allo scoperto; Cohen-Diether-Malloy,
  JF 2007) e `research/programma7/CENTOTTANTUNESIMA.md` (TX, monete simili dal testo delle descrizioni di CoinGecko, neutra dentro il gruppo, con controllo a vicini casuali;
  Hoberg-Phillips JPE 2016, Cohen-Frazzini JF 2008). Tutte e due hanno la correlazione con G1 sugli stessi giorni (o settimane) fra i criteri (sotto 0,3, più Sharpe dopo G1).
  Controllate con `--cerca prestit/borrow/narrativ/descrizion/github/settore`: nessuna uguale (111 GitHub, 120-121 settori sono etichette, non testo).
  **Non fatte**: (a) l'inventario del fondo di market making di Hyperliquid (HLP): il conto pubblico letto il 7 dicembre non mostra posizioni (indirizzo da verificare) e non c'è
  storia; sarebbe solo raccolta in avanti, da riprendere dopo aver trovato l'indirizzo giusto dei sotto-conti; (b) un complemento «lungo quando G1 perde» è un freno/filtro di G1 (vietato);
  (c) il funding come segnale direzionale sul lato venduto rimbalzato è G1 con un altro nome. Ostacolo noto: il tasso OKX potrebbe essere quasi fisso (cancello 0 lo dice).

- 11 dicembre 2026 (giro straordinario, idee anche da manuale, in ordine di guadagno atteso l'anno su 1.000 USDT; regola dell'11 dicembre: sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025).
  Regole scritte: (1) tendenza a più orizzonti, canali di Donchian a 9 orizzonti, 20 monete, pesi dalla volatilità (Zarattini, Pagani e Barbon, Swiss Finance Institute 25-80, SSRN 2025): prova 184, atteso 12
  (se riesce +250, probabilità 0,05, si somma). (2) F5 con la folla che paga, funding incrociato con interesse aperto in dollari su dollari scambiati (Schmeling, Schrimpf e Todorov, BIS WP 1087, 2023-2025):
  prova 185, atteso 9 (+100-150, 0,06; si ferma al cancello 0 se l'interesse aperto parte dopo il 2022). (3) F5 per funding diviso volatilità (Koijen, Moskowitz, Pedersen e Vrugt, JFE 2018): prova 186,
  atteso 8 (+100, 0,08).
  Solo idee, non scritte: (4) lo studio automatico di fattori con un modello linguistico (Huang, Fan, Hu e Ye, arXiv 2604.26747, 2026: Sharpe 1,55 fuori campione 2024-2026 con costi 5 punti base, ma nelle monete piccole
  e con capacità limitata; addestramento 2020-2022): la ricerca automatica è già nelle prove M1-M8, 162 e programma 9, e un modello linguistico si prova solo dopo la sua data di addestramento: atteso circa 4 (+150, 0,03).
  (5) F5 divisa in sette parti (leva 6 di `docs/leve_di_profitto.md`): atteso 4. (6) portafoglio sulle probabilità di coda dei perpetui (Physica A 2026, titolo «Probability-based portfolio in crypto-perpetual futures
  market», pagina non leggibile da qui, autori non verificati): da rileggere con i testi, atteso circa 3. (7) la moneta stabile Ethena (USDe) come misura di quanto è affollato il carry: dati solo dal 2024, nessun
  periodo di sviluppo: solo in avanti, atteso circa 2. (8) tendenza residua (momento sul rendimento tolto il Bitcoin): atteso circa 2. (9) coppie cointegrate con copule (Tadi e Witzany 2025): la prova 40 ha già
  coppie a 1 giorno, atteso circa 2. Non verificati i numeri degli studi (solo riassunti e pagine di ricerca).

- 12 dicembre 2026 (giro delle 08:17, priorità del proprietario: strategie come F5, anche in giorni diversi): **una bozza di regole** (`research/programma7/bozze/regole_rischio_al_ribasso_2026-12-12.md`: il rischio al ribasso fra le monete,
  Ang-Chen-Xing 2006, Harvey-Siddique 2000; atteso circa 12 USDT, probabilità 0,04) e l'elenco di 6 idee in `research/programma7/bozze/idee_2026-12-12_mattina.md`. Controllati in registro: ribasso, coskew, Ang, Harvey, idiosincr,
  residuo, Blitz, ora del giorno, overnight, basis momentum, Boons, Lucca, FOMC, CPI, delist, metrics, top trader, PCA, Avellaneda (tutti 0 o solo idee vicine). Ricerche web su articoli, forum e video: nessun video trovato, nessuna
  strategia viva verificabile. Il pozzo dei classici è quasi vuoto: l'atteso migliore è 12 USDT l'anno.

- 12 dicembre 2026 (pomeriggio, richiesta della sessione principale: almeno 4 idee con regole pronte): **4 bozze di regole** in `research/programma7/bozze/` (numeri provvisori 194-197): LQ illiquidità (Amihud, Corwin-Schultz; atteso circa 10),
  VI volatilità propria (Ang-Hodrick-Xing-Zhang, Parkinson; circa 9), RD ritardo di prezzo (Hou-Moskowitz; circa 8), PF F5 con il funding che dura (strutturale; circa 5). Elenco: `idee_2026-12-12_pomeriggio.md`. Cinque ricerche di video: solo titoli, le pagine non si leggono
  da qui, nessuna regola verificabile. Controllati senza trovare prove uguali: Amihud, Corwin, Hou, Moskowitz, Parkinson, George, persist, frazione; già fatte: CME (68), CTREND (3, 10), catene (95, 100, 116).

- 12 dicembre 2026 (sera, richiesta: cambiare terreno, eventi): **3 bozze di regole** in `research/programma7/bozze/` (numeri provvisori 198-200): FE funding estremo come evento (allarga E4; atteso circa 7), EU monitoraggio e rimozione a pronti con l'uscita di N3 e 7 giorni (circa 5), CH chiusure dei perpetui con le date vere (circa 4, pochi casi). Elenco: `idee_2026-12-12_sera.md`. Non fatte: E4 su Bybit/OKX (Bybit ha il passaggio automatico solo dal 29 ottobre 2025), sblocchi grandi, inclusioni in indici (dato assente). Cascate e fiammate: già provate. Casi fino al 31 dicembre 2024 non contati (la lettura di `research/data` è vietata a questo agente): li conta il cancello 0.

- 12 dicembre 2026 (notte, richiesta: struttura del mercato dei perpetui, dati a 1 ora): **3 bozze di regole** in `research/programma7/bozze/` (numeri provvisori 201-203): FW incasso del funding nelle 2 ore del regolamento (atteso circa 11),
  SG il giorno della settimana che la moneta ripete (idea 25, mai calcolata; circa 8), OS ore piene contro fine settimana a settimana come F5 (circa 6). Elenco: `idee_2026-12-12_notte.md`. Non fatte: prezzo intorno al regolamento (I-006), inseguimento di Bitcoin (I-007, I-014),
  fiammate e rialzi con volume (già provate), interesse aperto (dipende dalla 185). Due ricerche di video: solo titoli. Le spese di due ordini restano il limite di ogni idea oraria.

- 12 dicembre 2026 (richiesta del proprietario: strategie che guadagnano quando il mercato sale, da affiancare a F5; giudizio sulla miscela): **3 bozze di regole** in `research/programma7/bozze/` (numeri provvisori 205-207):
  BX quota di Bitcoin accanto a F5, fissa o con interruttore a 100 giorni (atteso circa 21), FR F5 con il lato venduto ridotto quando Bitcoin è in rialzo, variante strutturale (circa 18), MF monete forti solo acquisto con
  interruttore (circa 10). Elenco: `idee_2026-12-12_rialzi.md`. Non scritte: nuove quotazioni in acquisto (segno opposto di N1, circa 5), funding negativo nei rialzi (già provato: 26, 141), rotazione (127), beta alto (52).
  Due ricerche di video: solo titoli, nessuna regola verificabile.

- 12 dicembre 2026 (20:17, seconda richiesta sui rialzi: un motivo proprio, anche a mercato fermo): **3 bozze di regole** in `research/programma7/bozze/` (numeri provvisori 208-210): HR capitolazione dei minatori (dato mai usato, blockchain.com; atteso circa 4),
  VG Bitcoin ed Ether con la quantità dalla volatilità (Moreira-Muir 2017; circa 7), TS monete forti senza la folla del funding (circa 6). Elenco: `idee_2026-12-12_rialzi2.md`. Ogni bozza ha la condizione «a mercato fermo» (parte nuova meno il rendimento medio di Bitcoin, t robusto almeno 2).
  Non scritte: rimbalzo dei perdenti (Daniel-Moskowitz), inseguimento di Bitcoin (al minuto bruciata, a un giorno è la 196). Due ricerche di video: solo titoli.

- 13 dicembre 2026 (mattina, rialzi con motivo proprio e uso dei dati di ogni moneta): **3 bozze di regole** in `research/programma7/bozze/` (numeri provvisori 214-216): FM momento dei fattori
  (24 regole fra monete, segno dal passato; Fieberg-Liedtke-Metko-Zaremba QF 2023; atteso circa 9), LO solo acquisto con procedura che impara in avanti (Gu-Kelly-Xiu RFS 2020; circa 6), PF F5 con
  le leve scelte fra 405 combinazioni (circa 5). Elenco: `idee_2026-12-13_mattina.md`. Due ricerche di video: solo titoli.

- 13 dicembre 2026 (08:17, richiesta: informazioni diverse da prezzo e funding, anche se il dato manca): **3 bozze di regole** in `research/programma7/bozze/` (numeri provvisori 217-219): AU aggiornamenti di rete annunciati da Binance
  (sezione 157, mai scaricata; atteso circa 2), OA crescita dell'interesse aperto in monete fra le monete (dati dal 1 dicembre 2021; atteso circa 4; la regola della 185 la fermerebbe: primo lunedì il 3 gennaio 2022),
  MT interruttore dai mercati tradizionali (FRED: Nasdaq 100, dollaro, liquidità netta; atteso circa 1). Elenco con le idee non scritte (opzioni di Deribit, liquidazioni vere, afflussi alle borse, fondi su ETH/SOL/XRP) e il dato che serve:
  `idee_2026-12-13_giro0817.md`. Quattro ricerche web (due di video): nessuna regola verificabile nei video.

- 13 dicembre 2026 (20:17, cercare chi è costretto a comprare o vendere a un momento noto): **3 bozze di regole** in `research/programma7/bozze/` (numeri provvisori 220-222): LH la calamita delle liquidazioni di Hyperliquid
  (idea 151 con le regole intere, da eseguire dal 1° marzo 2027; atteso circa 2), TL le vendite per le tasse a fine anno (Cong-Landsman-Maydew-Rabetti NBER 30716; solo 4 eventi, il primo in avanti il 1° gennaio 2027; circa 2),
  PN il prezzo per unità basso (Birru-Wang JFE 2016, verificato; circa 2). Elenco: `idee_2026-12-13_giro2017.md`. Il pozzo è quasi vuoto: l'atteso migliore è circa 2 USDT l'anno. Due ricerche di video: solo titoli.

- 14 dicembre 2026 (08:17, richiesta: solo idee con un perché davvero forte, strategie da punti percentuali e rialzi): **zero idee**, nessuna regola scritta (223 e 224 libere). Elenco onesto: `research/programma7/bozze/idee_2026-12-14_giro0817.md`. Due ricerche di video (arbitraggio dei perpetui, coppie con cointegrazione: solo titoli; coppie = prova 40) e due di studi (Brigida 2026, Borri e altri 2026: nulla di nuovo da operare).

- 14 dicembre 2026 (20:17, solo idee con perché davvero forte): **zero idee**, nessuna regola scritta (223 e 224 libere). Elenco: `research/programma7/bozze/idee_2026-12-14_giro2017.md`. Visto e scartato: Machine Forecast Disagreement (Chu-Shen-Zhu, JFQA 2026: effetto nelle monete piccole non vendibili, stessa famiglia delle prove 213-216). Due ricerche web (video e studi): nulla di operabile.

- 15 dicembre 2026 (08:17, richiesta: regole per i due dati nuovi, Coinalyze ed Etherscan, appena arrivano le chiavi): **3 bozze di regole** in `research/programma7/bozze/` (numeri provvisori 225-227): LV liquidazioni vere a giorni (idea 133; a ore la storia si cancella: restano 1.500-2.000 punti; atteso circa 9), EF gettoni che entrano nei portafogli di Binance, a settimana fra le monete (idea 154 allargata; arXiv 2411.06327; circa 6), SN stablecoin in borsa e Bitcoin+Ether in acquisto (la sola per i rialzi; circa 4). Elenco: `idee_2026-12-15_giro0817.md`. Tre ricerche web (una di studi, due di video): solo titoli.

- 15 dicembre 2026 (20:17, richiesta: vendere opzioni con i prezzi veri): **1 bozza di regole** in `research/programma7/bozze/` (numero provvisorio 228): VP vendita di opzioni su BTC ed ETH con scambi veri di Deribit (put coperta, strangolo, condor, coppia con filtro; atteso circa 5). Dati e piattaforme: `idee_2026-12-15_giro2017_opzioni.md`. Fatto chiave: la 110 con i prezzi veri (`REVISIONE_110.md`) dava già zero, quindi la serie «110 SS» in RASSEGNA (2,09 a 2,38) è stimata e non vale; l'archivio pubblico di Deribit oggi risponde solo dal 22 novembre 2024 (prima vuoto); DVOL gratis dal 24 marzo 2021; prezzi di consegna gratis; fotografia gratis del libro in avanti. Due ricerche di video: solo titoli.

- 16 dicembre 2026 (08:17, strategie da punti percentuali e rialzi): **1 bozza di regole** in `research/programma7/bozze/` (numero provvisorio 231): GX funding di Gate.io contro Binance al contrario (conferma su una piattaforma nuova del segno visto con Hyperliquid, prove 135 e 137; atteso circa 20). Elenco: `idee_2026-12-16_giro0817.md` (FF 185 da riprendere, scarto con Bybit dopo GX, valore dai ricavi dei protocolli). Quattro ricerche (due di video, due di studi): solo titoli, nessuna regola verificabile.

- 16 dicembre 2026 (pomeriggio, richiesta: dati mai usati, gratis, senza chiavi): **3 bozze di regole** in `research/programma7/bozze/` (numeri provvisori da dare): BS interesse allo scoperto di Bitfinex fra 23 monete a settimana (dato mai usato, orario dal 24 febbraio 2021; Dechow 2001, Boehmer-Jones-Zhang 2008, Rapach 2016; atteso circa 7), BT corti di Bitfinex su Bitcoin ed Ether per i rialzi (circa 5), BL utilizzo del prestito in dollari di Bitfinex (storia dal 2019; circa 4). Elenco e tabella di raggiungibilità: `idee_2026-12-16_pomeriggio.md`. Non raggiungibili: Bybit e BitMEX (403), ponti e raccolte di DefiLlama (a pagamento); storia troppo corta per lo sviluppo: OKX (3 mesi), Bitget, Kraken (1 anno), USDe (da dicembre 2023). Due ricerche di video: solo titoli.

- 17 dicembre 2026 (08:17, richiesta: eventi annunciati prima che muovono una moneta, non la 242): **1 bozza di regole** in `research/programma7/bozze/` (numero da dare): HN le monete nuove di Hyperliquid senza perpetuo su Binance con la regola N3 della prova 30 (contratti tolti compresi: `meta` li elenca e le candele restano; 2 varianti, inconcludente sotto 40 eventi; atteso circa 20). Elenco: `idee_2026-12-17_giro0817.md` (BK Bithumb circa 2, CL sorveglianza di Coinbase solo in avanti circa 2, GR Grayscale dato non raggiungibile oggi, RB riacquisti nel periodo chiuso). Il pozzo degli eventi è quasi tutto già provato. Cinque ricerche (due di video): solo titoli e riassunti.

- 17 dicembre 2026 (20:17, richiesta: idee sui dati raccolti in avanti): **1 bozza di regole** in `research/programma7/bozze/` (numero da dare): TC prime entrate nella lista di tendenza di CoinGecko (idea 126, con le regole intere di una misura in avanti; due versi giudicati con spesa dell'errore divisa; circa 230 prime entrate in 47 giorni, quindi 60 casi in 3 settimane e non 6 mesi; atteso circa 20-25). Elenco: `idee_2026-12-17_giro2017.md` (HP mercati Outcome di Hyperliquid: serve salvare `outcomeMeta` da subito; WN esposizione netta dei grandi conti per moneta, febbraio; HO interesse aperto di Hyperliquid, marzo). Tre ricerche (due di video): solo tutorial.

- 18 dicembre 2026 (08:17, monetizzare G1, G11, F5 con informazioni diverse dal guadagno; dati di Bybit): **3 bozze di regole** in `research/programma7/bozze/` (numeri da dare):
  RA ritmo di adeguamento di G1 e G11 (Gârleanu-Pedersen JF 2013; le spese sono 9,6 e 14,6 punti l'anno; circa 3-5 punti, 30%), BF/BY folla dei conti di Bybit su G11/F5 e su Bitcoin+Ether in acquisto (dati non arrivati; circa 6 e 4),
  OR ora del ribilancio cercata in avanti (circa 1-3). Elenco: `idee_2026-12-18_giro0817.md`. Tre ricerche web (due di video): solo spiegazioni.
* 2026-12-19, giro delle 08:17: nessuna idea con un perché forte (`research/programma7/bozze/idee_2026-12-19_giro0817.md`); da tenere d'occhio: un blog dice che il funding medio è sceso molto nel 2026 (non verificato).
- 19 dicembre 2026 (20:17, idee sul filtro di tendenza di G1 e F5): **5 bozze di regole** in `research/programma7/bozze/` (numeri provvisori 280-284): MV filtro con cinque finestre fisse (circa 25), MF F5 con il filtro ogni giorno (circa 22), DS punteggio unico funding e tendenza (Asness-Moskowitz-Pedersen 2013; circa 10), RT tendenza relativa a Bitcoin e al mercato (circa 10), CB costo medio dei compratori (Grinblatt-Han 2005; circa 4). Elenco: `idee_2026-12-19_giro2017.md`. Nessuna idea indipendente con perché forte. Tre ricerche web più due di video: solo spiegazioni.

- 20 dicembre 2026 (08:17, tendenza dei 20 giorni come fatto nuovo; idee indipendenti e contro la concentrazione): **5 bozze di regole** in `research/programma7/bozze/` (numeri provvisori 284-288): MX miscela di F5, G1 e G11 con la tendenza (circa 8), PA funding × interesse aperto / volume (circa 6), SQ filtro separato per lato (circa 5), VC tendenza con volume (Lee-Swaminathan JF 2000; circa 5), SD divario del funding come interruttore (circa 4). Elenco: `idee_2026-12-20_giro0817.md`. Tre ricerche di video: solo titoli.
- 20 dicembre 2026 (20:17, dopo il filtro della tendenza): **1 idea (289)** con regole in `research/programma7/DUECENTOTTANTACINQUESIMA.md` (numero provvisorio 285): F5T fuori dalle prime 100 monete (circa 8). Elenco: `research/scout/idee_2026-12-20_giro2017.md`. Il resto del pozzo è già nel registro. Due ricerche di video: solo spiegazioni.
- 21 dicembre 2026 (20:17, dopo F5 −4,23% e il ribasso delle monete piccole): **1 idea** con regole in `research/programma7/DUECENTOTTANTOTTESIMA.md` (provvisorio 288): BD F5T con la copertura del contratto della dominanza BTCDOMUSDT (dato mai usato come strumento; circa 4). Elenco: `research/scout/idee_2026-12-21_giro2017.md`. Due ricerche di video e una di studi: solo spiegazioni.
- 22 dicembre 2026 (08:17, richiesta: altra informazione o altro orizzonte): 4 idee (297-300); regole intere solo per la 297 (F5 sui perpetui su azioni e materie prime, solo in avanti, `programma7/DUECENTONOVANTUNESIMA.md`). Elenco: `research/scout/idee_2026-12-22_giro0817.md`.
