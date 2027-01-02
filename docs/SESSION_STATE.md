# Stato della sessione (compito in corso, decisioni, prossimi passi)

Aggiornato a ogni tappa dalla sessione principale (regole dei token in `CLAUDE.md`). Corto: il resto sta nel diario
(`docs/andremo_live.md`) e nei piani.

## 30 dicembre 2026, 11:30 UTC: le strategie del paper tutte insieme
* **Progetto in corso (richiesta del proprietario)**: il regista, strategy-combiner (`research/insieme/INDEX.md`): usare insieme tutte le strategie del paper per guadagnare di più sullo stesso conto. **Prova 323 no** (tutte insieme: discesa 10 punti più piccola, guadagno 63 punti l'anno più basso della migliore da sola); **prova 324 no** (solo le versioni con la tendenza: 201% e −27% contro 226% e −34%). Il regista riparte quando entra nel paper una strategia che guadagna quando F5 e G1 perdono; 17 versioni già provate sugli stessi anni, altre aumentano solo la fortuna.
* **Adesso (richiesta del proprietario, 12:44 UTC: «non aspettare stasera, cerca subito strategie che guadagnano quando F5 perde»)**: misurato quando perde (`research/insieme/quando_perde_f5.json`); due scout in parallelo, prove dalla 325, idee dalla 359. Esame come compagne (regola del 15 dicembre). **Fatte: 325, 327, 328 no; 329 (marea) e 330 (sorelle) guadagnano quando F5 perde; 331 (le due accanto a F5 solo quando scattano): 152% l'anno e −32% contro 133% e −41%, mancano 2 criteri su 7.** Revisione: numeri veri, ma il guadagno in più viene per il 60% da una settimana del 2021. **Non si apre il 2025-2026: prima la prova 332**, le stesse due idee sul 2018-2020 mai visto (coppie in Bitcoin a pronti); **esito: non confermate** (sorelle −18%, marea +63% ma quasi tutto in una settimana): idee chiuse, 2025-2026 intatto. **Seconda tornata, 333 (Ether contro Bitcoin), 334 (marea del volume), 335 (flusso degli acquisti): no tutte.** La cura migliore per ora è già nel paper e sul secondo demo: la tendenza porta la perdita media di F5 nelle settimane brutte da −9,2% a −6,3% senza costare nelle altre. Giro delle 20:17: 336 (il giorno nero) e 337 (le monete adolescenti) no. La ricerca continua (scout delle 08:17, prove dalla 338, idee dalla 388); per le idee che non usano il funding il 2018-2020 a pronti è ora un secondo controllo, già scaricato. Regole scritte prima, scelta sul 2021-2024, revisione, 2025-2026 una volta sola, poi un conto «insieme» nel paper accanto alle altre.
* Cercare e provare idee non si chiede mai, in nessuna area. Ordini sotto il prezzo: tolti dal paper e dalla dashboard.
* **1° gennaio 2027, 12:33-14:00 UTC: le cinque aggiunte della revisione degli agenti sono fatte** («Fai tutte e 5»): (1) chi calcola vede solo la sua prova (`.claude/hooks/prove_indipendenti.py`), titoli dei doppioni e `CLAUDE.md` senza esiti (testo di prima in fondo a `docs/decisioni_del_proprietario.md`); (2) scheda dei fatti `research/programma7/METODO_PROVE.md` e `CHI_CALCOLA.md`, modello vuoto `MODELLO_REGOLE.md`; (3) quattro dati nuovi (`research/dati_nuovi/`, letti con `research/src/lettori.py`); (4) strumenti del forex revisionati dalla sua sessione; (5) `docs/soglie_soldi_veri.md`, **aspetta due risposte sue** (leva e soglie, in dashboard).
  **2 gennaio**: prove 368-378 **no**; **381 (miglioratore), il freno alla leva di F5 dentro la settimana, passa il 2021-2024**; il revisore conferma i numeri ma lo ferma sul percorso (regole che citano numeri della stessa famiglia): aspetta la risposta a `freno-leva`; criterio del 2025-2026 già riscritto. Capitale: 41 prove rifatte con 10.000 e 100.000, nessun esito cambia; minimi nelle schede. Prova 382 (ordine sotto il numero tondo come compagna) **no**. Vercel: pubblicazioni a orari fissi (`REGOLE_COMUNI.md` sezione 7). **Ogni lunedì anche** `python3 -m research.insieme.misura_357` (F5 e i crolli insieme, chiesta da lui il 2 gennaio) e `python3 -W ignore -m gate2.confronto_giorni`. **Ricerca nei dati** (regola nuova del 2 gennaio, `REGOLE_COMUNI.md` sezione 4): prove 383 (ore e giorni) e 384 (tutti i dati del giorno) in ricerca fino alle 15:45 UTC; poi la sessione salva le ricette in fondo al terreno e chiama **un altro** ricercatore per il giudizio sul 2023-2024. Aspettano lui: `leva-conto-vero` (ha detto «poi ti faccio sapere») (entro domenica 3; progetto pronto, backlog P88) e `coinbase-quasi`.
  **2 gennaio, sera: le ricerche libere nei dati** (il proprietario: «trovare, non indovinare»). **383** (ore): ricette A e B passano esame e revisione con i dati completi (PASS, `audits/reports/2027-01-02-PROVA_383.md`); regole dell'apertura scritte prima (sezione «L'apertura del 2025-2026» del terreno). In corso: scarico di premio, pronti e candele a 1 ora di tutti i contratti (`research/dati_nuovi/premio_pronti.py`, `scarico_ore`), programma dell'apertura e parità sulle 208 settimane (ricercatore, fase 1). Poi: rileggo il programma, `segna_apertura(383)`, «via» alla fase 2, una volta sola; se passa → conto paper (percorso degli ordini, revisore, ok al riavvio). **384** no. **385** (minuti) in ricerca fino alle 21:30.
  **Giro delle 20:20**: copia pulita di `CLAUDE.md` confermata da uno scout. Prove 349 (gettoni nei portafogli di Binance), 350, 351, 352, 353, 354, 355 e 356 **no**; 358, 359, 363 e 364 **no**; domanda in dashboard per 352, 349, 363 e 364 (`idee-quasi`, nessuna fretta); 365 **no**; 362 A a un soffio (voto 2,75 su 3; revisione PASS tecnico, ma −79% al minuto il 7 giugno 2022), 366 come compagna **no**; 367 con la protezione scritta e **ferma** finché il proprietario non risponde a `coinbase-quasi`. Il regista: **357** corretta (F5 ferma fino al lunedì): A 313% l'anno contro 226%, discesa 36,4% contro 37,5%, ma manca un criterio su otto per 0,29 punti; seconda lettura del revisore PASS tecnico sui numeri; il proprietario, 2 gennaio: «Sì, misurala», a tavolino ogni lunedì dal 4 gennaio; sulla sua domanda: nessuna strategia scartata per il capitale (`audits/reports/2027-01-02-CAPITALE.md`): F5 e «Comprare i crolli» sullo stesso conto (`research/insieme/PROVA_357.md`). Il confronto giorno per giorno con la ricerca è pronto (`gate2/confronto_giorni.py`, ogni lunedì). Se lui sceglie il 200%: conto paper al 200% acceso entro domenica sera.
  Lo stato intero della macchina si legge in `docs/state.md` (lavoro `snapshot.yml`): la risposta in `ops/results/` taglia la parte centrale.
* **1° gennaio 2027: aperta la terza area, il forex** (sessione «trading forex», `docs/avvio_sessioni/forex.md`). Resta al custode: la sezione del forex in dashboard e la terza colonna in `scripts/parita_aree.py`, quando l'area ha i suoi file.
* **1° gennaio 2027: prova 348** (ordine lontano che segue il Bitcoin) passa esame, revisione e 2025-2026 (+30,9%, +58,1%; −54% dentro il 10 ottobre 2025): conto paper `bot/portafoglio/paper_crolli.py`, approvato dal guardiano, acceso con il riavvio («Riavvia il bot quando il revisore approva», 12:00 UTC). A 60 casi si guarda la quota di ordini pieni. Prima del demo: backlog P80.
* **31 dicembre: crypto e azioni lavorano allo stesso modo** (richiesta del proprietario): sei agenti uguali, scout e ricercatore per settore, `REGOLE_COMUNI.md` 5 e 5b, `research/INCARICHI.md`. **Ogni lunedì** `python3 -m scripts.parita_aree`, l'esito nel riepilogo.
* **31 dicembre**: il «serve» della misura sulle monete di tendenza (prova 255) è **ritirato** dopo la revisione (MAGMA da 0,38 a 3,57, caso già finito e non contato); la misura continua, giudizio solo di lunedì. La prova 339 (contro le altre monete, con uno stop per moneta) ha il sì del proprietario sulle vecchie entrate: aperta il 31 dicembre: **passa, revisione PASS**; giudizio in avanti scritto prima (30, 100, 300 casi); **nel paper dal 31 dicembre, 11:18 UTC** (`bot/portafoglio/paper_tendenza.py`, APPROVE alla seconda passata, riavvio con il suo ok). Contano le entrate dal 1° gennaio 2027. Da fare: controllare la prima vendita (1° gennaio); a 30 casi (circa l'8 gennaio) confronto conto-calcolo; a 100 casi il primo giudizio. «Eventi» resta accesa (sua risposta del 31 dicembre).
* **30 dicembre, notte**: prova 338 (miglioratore) **no**; aperto il 2025-2026 della 331 (F5 con le sorelle e la marea): **no**, si chiude. **Risposte del proprietario dalla dashboard** (`python3 -m scripts.leggi_risposte --nuove`, a ogni giro): i due demo restano accesi solo come prova degli ordini, fuori dalla classifica; pubblicazione separata della dashboard: no al secondo ramo (31 dicembre). **Ogni giorno nel giro delle 08:17 un passo di strategy-improver.** Ogni domanda per il proprietario va in `domande/crypto.json`.
* **30 dicembre, sera: la dashboard «tipo Jarvis»** (richiesta del proprietario): tema scuro di serie, riassunto a parole, ruota e classifica in cima, pagina «Agenti» per crypto e azioni (dai titoli dei commit: scriverli sempre con «prova N: …» tiene viva la pagina). Guida in `dashboard/README.md`.

## 29 dicembre 2026, 07:25 UTC: la regola di pietra, e due strategie da togliere
* **Fatto la sera**: i due conti con gli ordini sotto il prezzo tolti dal paper con il sì del proprietario (P70). Gli piace l'idea: lo scout cerca altre strategie con ordini in attesa (idee dalla 343, `research/scout/idee_2026-12-29_ordini_in_attesa.md`). **Prove 311 e 312: no tutte e due.** **Prova 313 no; prova 314 passa il 2021-2024 e la revisione ma non il 2025-2026: no** (30 dicembre). **Prova 315 (funding estremo) no**; l'idea 347 non si calcola (casi troppo pochi); resta la 349. **Prove 316 e 318 no** (tendenza pesata per il volume, da sola e accanto a F5 e G1); **317 no** (salienza); **319 no** (massimo di sempre, da sola e come compagna); **320 no** (compratori turchi); **321 no** da sola (rottura in giornata su Bitcoin ed Ether), neanche come compagna (**322 no**); in coda 354, 355 e 358.
* **Decisioni di oggi**: un conto solo per strategia in dashboard con lo storico di sempre; ogni strategia nuova è indipendente e l'ordine non si salta (2021-2024 → 2025-2026 → paper); l'esame non conta più le altre prove. Testi in `CLAUDE.md`, `research/VAULT.md`, `ASTICELLA.md` sezione 8.
* F5 con la tendenza solo sulle comprate (prova 302) ha passato il 2025-2026 e resta.

## 28 dicembre 2026, 07:20 UTC: il primo lunedì di confronto
* **Fatto, con il sì del proprietario («Riavvia il bot ed accendi»), riavvio alle 08:07 UTC** (`ops/results/0895`-`0897`): dieci strategie nel paper sui dati del mercato vero (`/paper_mercato/<nome>`, 0 ordini rifiutati, nessuna moneta mancante), i due conti con gli ordini sotto il prezzo, F5 con la tendenza solo sulle comprate, e due gemelli sui dati del demo (G1, F5 con la tendenza e il tetto al 50%) per la fedeltà (P67). **Un riavvio nuovo vuole un ok nuovo.** Il confronto giusto parte da qui: le dieci sono partite insieme la mattina del 28 dicembre.
* Settimana 21-27 dicembre: F5 −5,0%, F5 con la tendenza e il tetto al 50% −5,0%, G1 −3,6%; demo 1 −2,3%, demo 2 −3,5% (`research/miglioramenti/confronto/CONFRONTO.md`). Riconciliazione `gate2/reports/2026-12-28.md`, allocazione `allocazione/reports/2026-12-28.md`: F5 resta in testa, nessuna azione.
* **Da fare**: `folla_avanti` e `ombra_fatti_gravi` martedì 29, quando l'archivio ha la domenica 27 (il secondo salva i pesi del lunedì, da fare entro la settimana); prova 291 (decisione alle 13:41 UTC); fedeltà dei conti paper come il demo dai giorni chiusi dopo il 28.

## 27 dicembre 2026, 10:00 UTC: una strategia nuova passa la revisione (prova 305)
* **Ordini d'acquisto in attesa molto sotto il prezzo**: PASS tecnico da sola (8 scarti, 4 ore) e accanto a F5 (5 scarti, 24 ore, 80/20). **In ombra dal 28 dicembre**: ogni mattina `python3 -m research.programma7.ombra_305` (circa tre giorni di ritardo), numeri in `research/programma7/OMBRA_305_NUMERI.md`, nel riepilogo
  del lunedì. Passo dopo: la strategia nel paper come il demo (backlog P66); niente terzo conto demo (decisione del proprietario, 27 dicembre).
* Domanda del proprietario «e se altri fanno la stessa cosa?»: `misure_f5/affollamento.md`, gira il lunedì dentro `folla_avanti` con un allarme. Capitale massimo: `misure_f5/capitale_massimo.md`.
* Il progetto in corso non cambia: raccogliere e confrontare F5, le versioni con la tendenza, G1, G11 e i due demo (sotto).

## 25 dicembre 2026, 18:40 UTC: niente data per il conto vero, più dati
* **Decisione del proprietario**: il 4 gennaio non è più la data; il conto vero resta spento finché lo dice lui. Il progetto in corso: **raccogliere e confrontare** F5, F5 con la tendenza (senza tetto, 30%, 50%), G1, G11 e i due demo; ogni
  lunedì il riepilogo con lo stesso giorno di partenza (21 dicembre), detto chiaro anche quando le settimane sono poche.
* **Il lunedì** (e quando serve): `python3 -m research.miglioramenti.confronto.confronto_giorni` (tutte le strategie dal 21 dicembre, giorni di rialzo e di ribasso separati, `CONFRONTO.md`), poi `folla_avanti` che lancia anche le due misure
  a tavolino nuove (F5 senza le monete segnate contro; F5 con la tendenza su un lato o su due, prova 302).
* Bot riavviato alle 18:36 UTC (`ops/results/0880`-`0882`). Da fare senza fretta: P62 (il bot si riavvia da solo), P60 (serie base con le candele complete), C461 e C457 nel backlog P61.

## 25 dicembre 2026, 09:15 UTC: chiusi i punti aperti del conto vero
* **Tre gruppi approvati dal revisore** (`reviews/reports/2026-12-25-conto-vero-medi.md`): stato perso e copia storta, ribilancio a metà, movimenti illeggibili, ripartenza da 500 USDT, stop anche durante la mezzanotte lunga,
  segnale di vita e guardia sulla macchina, GitHub che legge soltanto Firebase. Il bot li carica al prossimo riavvio (serve l'ok del proprietario; mai il lunedì fra le 00:00 e le 01:15 UTC).
* **Prossimi passi**: la lista corta del proprietario è `docs/da_fare_proprietario.md` (riscritta oggi); dopo il riavvio le prove di P61 nel backlog; con F5 poi basta la revisione finale, con la tendenza anche il commit di P55.
* Ricerca del 25 dicembre: prova 301 inconcludente; idee 317 e 318 in coda; nessuna idea sopra 8 USDT l'anno su 1.000.

## 24 dicembre 2026, 09:20 UTC: il codice per il 4 gennaio è pronto
* **Fatto e approvato dal revisore** (`reviews/reports/2026-12-24-controlli-conto-vero.md`): i controlli che mancavano sul conto vero (limite per moneta della strategia, decisione della settimana finita, conferma in
  dashboard, test del lunedì). Si caricano al prossimo riavvio, che serve comunque prima dell'accensione. Niente in funzione è cambiato.
* **Resta, dopo la scelta del proprietario**: con F5 solo riavvio, approvazione e interruttori; con la tendenza anche un commit piccolo e la sua revisione (backlog P55). Tutto entro domenica 3 gennaio sera.
* Ricerca del 24 dicembre: prove 299 e 300 no. In coda: 304, 305, 312; backlog P60 (rifare le serie base con le candele complete, dopo il 4 gennaio).

## 23 dicembre 2026, 06:30 UTC: la preparazione del 4 gennaio
* **Fatto**: parità del filtro e del tetto fra bot e ricerca (`research/miglioramenti/misure_f5/parita_f5tb.py`: 208 lunedì del 2021-2024, scarto 1e-16, nessuna moneta diversa);
  le sette monete che mancano sul demo esistono sul Binance vero (backlog P54); il secondo demo nel monitor (C416).
* **Approvata dal revisore** (`reviews/reports/2026-12-23-tendenza-conto-vero.md`; per l'accensione restano C440, C441, C445 e un'altra revisione): F5 con la tendenza e il tetto al 50% pronta e spenta nel conto vero (`conto_vero.STRATEGIA_TENDENZA`; `STRATEGIA` resta «F5») e l'ordine dei giri
  (le tre F5 con la tendenza, il conto vero e il secondo demo prima di G1). **Riavvio fatto il 23 dicembre alle 09:36 UTC** con l'ok del proprietario (`ops/results/0870`-`0872`): da lunedì 28 vale il nuovo ordine.
* **Quanto è solida la candidata** (prove 296 e 297, 23 dicembre): la scelta di F5 regge con il solo 2021-2024 ma è un picco fra le vicine; la tendenza alza il guadagno in 29 regole vicine su 32 e lo
  Sharpe in 20 (incerta), meglio nel 2022 e nel 2023, peggio nel 2021 e in parte nel 2024; nel 2025-2026 mai visto regge con forza (2,82 contro 1,74). Da portare al proprietario così, con aspettative più basse.
* **La data**: il 4 gennaio 2027 è un lunedì. Per comprare quel lunedì tutto va acceso entro **domenica 3 gennaio sera**; acceso il 4 a mezzogiorno, il primo acquisto è l'11.
* **Aspetta il proprietario**: le soglie di gate2 e la regola della sostituzione (28 giorni in avanti sarebbero il 18 gennaio: il 4 gennaio la tendenza ne avrà 14); quale strategia accendere.

## 20 dicembre 2026, 09:45 UTC: il progetto fino al 4 gennaio
* **Decisione del proprietario**: misurare tutto fino al 4 gennaio 2027, poi lui decide con quale strategia andare con i soldi veri (`docs/decisioni_del_proprietario.md`).
* In corso nel paper: G1, G11, G1 neutra, F5, eventi, **G1 con la tendenza** e **a metà** (dal 20 dicembre), **F5 con la tendenza** e con il **tetto al 30%** e
  **al 50%** (dal 21 dicembre). Sui conti demo: il primo con G1, **il secondo con F5 con la tendenza e il tetto al 50%** (dal 21 dicembre, 1.000 USDT).
* Ogni lunedì il riepilogo con il confronto; prima del 4 gennaio: l'allocatore e il revisore del conto vero sulle candidate (F5 contro F5 con la tendenza
  e il tetto al 50%), e il secondo demo visibile nel monitor e in dashboard (backlog P52, C416).

## 19 dicembre 2026, 16:45 UTC
* Progetto in corso fino al 31 dicembre: altre strategie o migliorare quelle attuali.
* **I giorni in perdita di G1** (richiesta del proprietario): analisi del 2021 giorno per giorno consegnata (`research/programma7/analisi_2021/`,
  a3d7b05): il lato venduto perde nei rialzi di tutto il mercato. Tre prove con le regole scritte prima (9d99e14): **274** una regola nota a
  mezzanotte (scelta sul 2021, prova sul 2022-2024), **275** la tendenza di ogni moneta per confermare le scelte, **276** G1 deciso alle
  altre 23 ore e il conto diviso in parti a ore diverse. **274 e 276 no.** **275** no come scritta (giorni in perdita), revisione PASS
  tecnico, periodo chiuso aperto per decisione del proprietario: T1_s +859% contro +323% di G1 sul 2025-2026, più rischio (2 stop); T1_m a metà
  peso +436% con meno rischio. **Nel paper dal 19 dicembre** (richiesta del proprietario): G1T e G1TM (`bot/portafoglio/f5.py`, 4c21f84,
  revisione APPROVE in due giri), partono dalla decisione di G1; riavvio chiesto alla macchina alle 18:45 UTC (0847, stato 0848).
* Prove 277-279 (sue richieste): no. Il filtro va eseguito subito dopo la decisione (entrare un'ora dopo costa molto); l'ora della decisione
  non conta per G1, G11 e F5; il filtro su G11 come su G1 (manca il punto dei giorni in perdita), su F5 la scelta del 2021 peggiora.
* **Prova 278 sul periodo chiuso** (sua decisione): F5 con la tendenza +3.414% contro +243% di F5 (circa +2.440% con lo stop al minuto),
  revisione PASS tecnico; G11 con la tendenza +709% contro +311% ma non distinguibile dal caso. **F5T nel paper** (decisione della sessione,
  a5e485e, revisione APPROVE): serve un riavvio del bot prima di lunedì 21 alle 00:00 (chiesto al proprietario).
* Dashboard: le schede di G1T, G1TM e F5T pubblicate il 20 dicembre alle 06:55 UTC (e3a42ed; il blocco di Vercel era finito prima del previsto).
* Da fare: il confronto in avanti ogni lunedì; prima di demo o conto vero con F5T: tetto
  per moneta e stop al minuto (backlog P50).
* Risposta al proprietario: G1 decide alle 00:05 UTC (01:05 in Svizzera d'inverno); nessuna prova ha mai usato un'altra ora.

## 18 dicembre 2026, 08:30 UTC
* Progetto in corso fino al 31 dicembre: altre strategie o migliorare quelle attuali.
* **Uscite dentro la giornata** (richieste del proprietario): prove 257 (soglie fisse) e 258 (7.028 soglie cercate, in avanti): no. In
  attesa del proprietario: se aprire il periodo chiuso per F5 con stop 7,25% e presa 8,75% (la sola vicina).
* **Bybit**: righe aggiunte dal proprietario il 18 dicembre sera; `bybit-prova` riuscita (0842: Bitcoin dal 2020, funding, candele,
  open interest, rapporto dei conti), disco 60 GB liberi (0841); `bybit-scarica` partito alle 21:24 UTC (0843), 1.185 monete; controllo
  finito alle 23:58 UTC (`ops/results/bybit/`, 1.182 monete, 45,5 MB). Poi le idee 256 e 257 (giro delle 08:17). Bookmap gratuito: solo un visore, niente dati.
* **Chiavi del conto demo di Bybit**: messe dal proprietario il 19 dicembre nel file dell'ambiente del bot sulla macchina (`BYBIT_DEMO_API_KEY`,
  `BYBIT_DEMO_API_SECRET`, accanto a quelle del demo di Binance). Nessun programma le legge: si usano solo con il codice di una strategia per Bybit
  (revisione del codice degli ordini e ok del proprietario); la prima lettura sarà un controllo in sola lettura del saldo del demo.
* Backlog P46 (ripartenza dopo lo stop nel motore della 158) e la nota sotto P45 (universo del 27 febbraio 2023, `_taglia` di vault.py).
* Scout delle 08:17 al lavoro; la migliore idea si prova subito.

## 16 dicembre 2026, 17:00 UTC: solo strategie
Il proprietario: «non ti preoccupare ora del conto vero, devi trovare strategie capito?». Il conto vero resta com'è (correzioni del 16
committate e approvate, 6c1796e; le cinque scelte e il riavvio aspettano lui, senza sollecitarlo). Tutto il lavoro va sulle strategie:
prova 185 (la folla che paga) ripresa; scout straordinario sui dati gratuiti mai usati, con le regole delle tre idee migliori; poi tre
ricercatori insieme. Le chiavi di Coinalyze ed Etherscan sbloccano le prove 225-227.

## 16 dicembre 2026, 08:30 UTC
* **Mettere insieme le strategie** (richieste del proprietario): prove 228, 229 (anche sul periodo chiuso, aperto per sua richiesta) e 230,
  tutte no; le quattro in corso a quote fisse sono più regolari di F5 sola in tutti e due i periodi. Chiesto al proprietario se valutare le
  quattro insieme per il conto vero di gennaio (aspetta la risposta). Voce P44: il file vecchio di F5 nelle prove 224, 228, 230.
* **Revisore**: istruzioni cambiate (cosa regge e cosa no, con lo stesso peso; cc35d08).
* **Conto vero**: un agente corregge C360 e i Medi C361-C364, C366 (non C365, aspetta (a)/(b)); poi live-path-reviewer, poi l'ok del
  proprietario per il riavvio.
* **Scout delle 08:17** al lavoro; la migliore idea si prova subito.

## 15 dicembre 2026, mattina: il conto vero per gennaio (F5 al 300%, decisione del proprietario «Parte a 300»)
Il codice in corso (settimana mai saltata, prelievo che abbassa lo stop della stessa cifra, memoria su Firebase e niente chiusura se si
perde): scritto da un agente, poi live-path-reviewer, poi commit; poi la chiave di Firebase di sola lettura per GitHub e i punti Medi (P41).
Prove 223 e 224 chiuse (no anche sul periodo chiuso); prove 225-227 aspettano le chiavi di Coinalyze ed Etherscan del proprietario.

## 15 dicembre 2026: il progetto fino a fine anno (decisione del proprietario)
**Trovare strategie nuove o migliorare F5 e G1 entro il 31 dicembre**; il conto vero si apre a gennaio. Strade: (1) un piano per migliorare F5
come quello di G1 (`research/programma7/MIGLIORARE_F5.md`, strategy-improver); (2) lo scout due volte al giorno; (3) i dati gratuiti da
salvare subito (backlog P42). Le idee sui dati di prezzo e funding delle monete sono quasi finite (prove 208-222, tutte no).

## 13 dicembre 2026, 06:40 UTC: in corso
* **Conto vero**: il codice qui sotto è **fermo** finché il proprietario non dice di ripartire («aspetta per il conto vero, voglio sistemare i
  dubbi»).
* **Carry di Bitcoin ed Ether (prova 211 A)**: revisione FAIL del calcolo; il proprietario: «lasciala stare» → chiuso.
* **Prove 212-219**: tutte no (peso, impostazioni, scelta imparata, momento dei fattori, aggiornamenti di rete, contratti aperti, mercati
  tradizionali). Coda vuota: lo scout delle 20:17 porta le prossime; idee in attesa di dati nel backlog P42.
* **Sessione delle azioni bloccata** da tre file di `audits/` scritti dal suo revisore: controllo delle aree e agenti corretti (eb95a5d);
  il comando per sbloccarsi le arriva con un messaggio programmato alle 06:45 UTC.
* Dashboard: colonna «Le posizioni, del giorno (stima)» nel profitto (52a6771).

## 13 dicembre 2026: il lavoro di codice del conto vero, deciso con il proprietario
Le dieci decisioni sono chiuse (`docs/da_fare_proprietario.md`). Da scrivere nel codice, in un blocco solo, poi live-path-reviewer:
1. **la settimana non si salta mai**: se alla decisione del lunedì il bot è bloccato, la esegue appena il blocco finisce (punto 8);
2. **il prelievo**: il valore è sempre il saldo di Binance; un prelievo abbassa il riferimento dello stop della stessa cifra, senza chiudere
   (punto 6, C283);
3. **la memoria**: copia dello stato su Firebase e ripristino da lì; se persa lo stesso, lo stop resta attivo dal saldo di Binance (punto 9, 70);
4. **GitHub con una chiave di Firebase di sola lettura** (punto 1, 54 parte ii): regole e lavori di GitHub;
5. i Medi rimasti (C352-C354, C281) e i testi.

## 12 dicembre 2026, 16:15 UTC: a che punto sono i due progetti
- **Ricerca**: 18 prove nella giornata (183-200), sempre tre insieme dal pomeriggio: nessuna passa. Coda vuota: la riempie lo scout
  delle 20:17 (istruzioni: idee a guadagno alto, cancello contro F5 sullo stesso lato).
- **Conto vero**: la ripartenza da sola dopo lo stop committata (APPROVE al secondo giro, C350 e C351 chiusi). Manca: le dieci decisioni
  del proprietario (`docs/da_fare_proprietario.md`, chieste il 12 dicembre), i suoi passi pratici, i Medi C352-C354 e C281, l'Alto 54 parte
  ii (dipende dalla decisione 1), le verifiche sul demo, la revisione finale.

## 12 dicembre 2026, 14:20 UTC: «voglio maggiori risultati, non ti stai impegnando a fondo»
Il proprietario ha ragione: dall'11 al 12 dicembre 5 prove (184, 186, 187, 188, 189), una o due per giro, tutte «no»; il conto vero (la
leva più grande) fermo anche sulla parte della sessione. Da oggi, due progetti insieme, fino in fondo:
1. **Ricerca a pieno ritmo**: sempre **3 prove in calcolo** (il massimo di CLAUDE.md); quando una finisce se ne lancia subito un'altra,
   senza aspettare i giri delle 08:17 e delle 20:17 (le notifiche degli agenti svegliano la sessione). Lo scout scrive le regole delle idee
   in coda (186-189 in scrittura alle 14:15); la coda si riempie con le idee a guadagno atteso più alto.
2. **Conto vero F5 al 300% pronto**: tutte le correzioni della sessione in un blocco solo (ripartenza da sola il lunedì dopo lo stop,
   C281-C285, C287, C293, C295-C297, 180-182, backlog P36), poi una revisione sola di live-path-reviewer; al proprietario restano i suoi
   20 minuti (`docs/da_fare_proprietario.md`) e tre risposte sì/no chieste il 12 dicembre (capitale minimo, versamenti, chiusura rifiutata).

## 11 dicembre 2026, 07:55 UTC: canale per aree acceso
- **Il canale della macchina per aree** è committato (928f938) dopo tre giri di live-path-reviewer (APPROVE, `reviews/reports/2026-12-11-
  canali-per-area-3.md`); la macchina risponde con il codice nuovo (`ops/results/0824`). Chiuso anche per le crypto il buco della lista
  bianca come collegamento (C342). Rinviati: backlog P40. Regole comuni (sezione 6) e `ops/README.md` aggiornati.
- **Dal proprietario sulla macchina**: cartella `/etc/trading-ops`, utente `azioni`, chiavi leggibili solo da root, via le vecchie copie
  delle liste; poi la lista delle azioni (la propone la sessione azioni). Domande aperte del revisore nel rapporto.
- `firebase-sa.json` e `data/` sulla macchina risultavano non ignorati da git: aggiunto il nome al `.gitignore`.

## 8 dicembre 2026, 01:40 UTC: due cose nuove
- **Il proprietario**: «stai reagendo sempre alla mia domanda [...] quello che mi fa incazzare è che non arrivano da te». Cambiato il giro
  delle 08:17 (prompt della routine): ogni giorno la sessione prende da `docs/leve_di_profitto.md` la leva con il guadagno atteso più alto,
  la fa partire e la scrive al proprietario in tre righe. La prima versione della lista la sta scrivendo un agente (bozza, da rivedere).
- **(04:30: ricostruiti giornalieri, funding, pannello con 685 contratti fino al 6 dicembre e candele a 1 ora di 376 monete, 1,2 GB; mancano
  ancora i minuti del programma 5 e i dati delle prove vecchie.)** I dati della ricerca erano spariti con il cambio di contenitore (`research/data` assente, 17 GB fuori da git). Ricostruzione in corso
  (`ricostruisci_dati.sh` nello scratchpad: candele giornaliere e funding di tutti i perpetui, giorni mancanti, pannello, candele a 1 ora
  delle monete entrate fra le 100 più scambiate; stato in `ricostruzione/stato.txt`). Non ancora: i minuti del programma 5 e i dati delle
  prove vecchie (OKX, descrizioni, ecc.). Prova 182 chiusa alle 05:15: **no** (la combinazione migliore del passato non batte il caso). Conto vero: C324-C326 corretti con tre test (C327), in revisione da live-path-reviewer (non
  committati finché non c'è l'APPROVE).

## Ricerca (7 dicembre 2026, 15:20 UTC)
- Prove 180 (prestito delle monete su OKX) e 181 (monete simili per il testo): chiuse, entrambe **no**; registro, mazzo e test aggiornati.
  Dall'8 dicembre (00:40 UTC) in calcolo la **prova 182** (idea del proprietario: la combinazione di indicatori migliore di ogni moneta scelta
  ogni mese; regole `programma7/CENTOTTANTADUESIMA.md`). Nota: la riga «Totale nel conto» del registro (340) non segue più le prove dalla 174 in poi; l'esame usa il conto per
  famiglie di `asticella.py`.

## Compito in corso (28 novembre 2026, 10:50 UTC): il conto vero su G1
- Decisioni del proprietario del 28 novembre: G1 al posto di F5, capitale = saldo dei future letto da Binance (circa 250 USDT).
- Fatto: revisione delle prove di G1 a 250 (PASS tecnico, `audits/reports/2026-11-28-G1_CONTO_VERO_250.md`); codice del conto vero su G1
  salvato (spento) dopo due giri di live-path-reviewer (`reviews/reports/2026-11-28-conto-vero-G1.md`, `-bis.md`).
- Aspetta il proprietario: (1) il sì al demo a 250 USDT (`ops/demo_binance_capitale`); (2) l'ok al riavvio (letture prima: battito,
  HEAD, DRY_RUN, `ops/conto_vero_acceso` e `ops/conto_vero_capitale` assenti, demo senza fermo, mai fra 00:05 e 01:15 UTC); (3) per
  l'accensione le cose di `docs/conto_vero.md` (Firebase, chiave di Binance senza prelievo e legata all'indirizzo, impostazioni dei
  future, decisioni a-l) e la sua richiesta esplicita. Lunedì 30: gate2-reconciler e portfolio-allocator con il modello più potente.

## Compito in corso (27 novembre 2026, 13:30 UTC)
- **Audit del 26 novembre: correzioni finite e salvate.** Commit: stato e agente (`e824f22`, attivo, controllato sulla risposta 0779),
  esame in una funzione sola (`research/programma6/ESAME_NUMERI_2026-11-27.md`), bot/demo/monitor (`16c5712`, APPROVE al secondo giro,
  **entra con il riavvio: aspetta l'ok del proprietario**), motore della ricerca (funding vero, non monete, rilanci divisi; due verifiche).
  Rapporto rigenerato: `audits/reports/2026-11-26-AUDIT_SISTEMA.md`. Prima del riavvio: leggere `/commands/bot_state`, `kill_switch`,
  `/positions`, `/ordini_limite` (lo stato non li legge: backlog P36) e uno «stato» fresco; mai fra le 23:30 e le 01:00 UTC.
- Mattino del 27: programma 5 e paper del programma 6 salvati (il paper rifatto alle 11:18 dopo il limite di tempo dei comandi: per il
  calcolo del paper dare un limite lungo, 100 minuti). Giri delle 08:17 (fatto alle 11:20) e 12:17 fatti.
- Dal prossimo giro del mattino il paper delle candidate usa il motore nuovo: i numeri cambiano (C1 nel periodo P da −25,89% a −8,55%);
  controllare che il giro non cada e che PREDICTUSDT abbia il funding vero (645 monete da scaricare).

## Compito in corso (27 novembre 2026, 04:35 UTC)
- **Aggiornamento delle 04:35**: secondo giro dell'audit finito (i test di GitHub: 9 problemi, in tutto 61; rapporto rigenerato).
  Corretti e committati: `requirements-ricerca.txt`, `tests.yml` (due lavori, la corsa in corso finisce sempre), documento storico e
  quattro test saltati, CLAUDE.md; qui `research/src/tests` passa (3.142, 9 saltati). Revisione di F5 committata: **FAIL a 280-300 USDT,
  PASS tecnico a 1.000** (backlog P36). Giro delle 04:17 fatto (raccolta da una copia pulita in `<S>/wt_raccolta`, fogli, voce 8, diario).
  In corso: il flusso delle correzioni (wf_2957b2e1-ccc; finiti scarico, motore, notizie; poi balene, esame, registro, misure, segreti,
  stato, bot, verifiche e revisioni) e il flusso delle idee nuove «idee-nuove-27nov» (wf_3836c0f0-689: tre scout A, B, C con le bozze
  in `<S>/scout_27nov/`, controllo di novità, verifica, ritocco; le idee scartate stanno nel journal del flusso). Dopo: numeri 170 e
  seguenti alle bozze (nomi CENTOTTAVA, CENTONOVESIMA...), commit delle regole, righe del registro e LOG delle idee; i calcoli solo
  dopo il commit delle correzioni del motore. Alle 06:13: il paper del programma 6 usa `aggiorna.sh`, che è in correzione: decidere
  se lanciarlo dalla copia pulita o con le correzioni già controllate.

## Compito in corso, prima parte (27 novembre 2026, 02:40 UTC)
- **Audit del sistema** (richiesta del proprietario del 26 novembre): 52 problemi confermati, rapporto
  `audits/reports/2026-11-26-AUDIT_SISTEMA.md`, backlog P37. Corretti e committati: i fogli del mattino si fermano senza la raccolta
  fresca, VVV nei fatti gravi del 26 (terza correzione), scout e routine con la decisione del 22 novembre, P18 e P28.
  In corso il flusso «correzioni-audit-26nov» (wf_2957b2e1-ccc): scarico, motore (funding vero, azioni, rilanci, giorni a metà),
  notizie (prova in avanti del 30 novembre, ore in UTC, PAROLE), balene (mercato di Hyperliquid, conti con posizioni, giudice),
  esame (funzione unica e numeri accanto), registro, misure (idea 45); segreti e stato con live-path-reviewer (entrano senza riavvio);
  bot (finestra degli ordini limite del paper, monete non disponibili sul demo, allarmi, lettura oraria, ordine dei giri, vecchio
  sistema, Telegram) con live-path-reviewer: entra solo con il riavvio approvato dal proprietario; revisione di F5 (backtest-auditor).
  In corso anche il secondo giro dell'audit (completezza, wf_cece32c1-27d ripreso). Dopo: test completi, commit, rapporto con gli
  stati finali, righe dell'esame nel registro (162-169), risposta breve al proprietario con le due decisioni (esame e riavvio).
- **Da fare dopo le correzioni del motore**: `python3 -m research.programma6.buchi_archivio --dal 2020-01-01` (buchi del 2022, P37).
- **Giro delle 12:17**: rilanciare `bash research/programma6/paper/aggiorna.sh <S>/impronte_p6g` (l'archivio pubblica il giorno
  prima fra le 08:44 e le 11:03: alle 06:13 manca sempre).

## Compito precedente (17 novembre 2026, 12:30 UTC)
- **Bot**: dal 16 novembre 07:36 UTC gira la fase 2 (versione 884b9b1a: conto vero spento, pulsante di approvazione, funding dei paper per
  regolamento); `DRY_RUN` vero. Demo di G1
  a 1.000 USDT dall'8 novembre (misura dei minimi a ogni ribilancio nel piano `research/programma7/MIGLIORARE_G1.md`, voce 8). Fase 2
  (codice del conto vero, spento) committata (ff89531), caricata dal riavvio del 16 novembre.
- **Conto vero**: lista del proprietario e decisioni in `docs/conto_vero.md` (riletta il 12 novembre). Punti aperti prima
  dell'accensione: canale di approvazione della versione (firma o dashboard: la regola di GitHub non basta), Firebase, Binance, le
  decisioni a-k, i problemi 66, 70, 72, 73, pulsante e stato in dashboard, revisione finale.
- **Ricerca**: due binari a ogni giro (migliorare G1, ricerca nuova). Agenti: strategy-scout, strategy-researcher (prima in modalità
  verifica), backtest-auditor, strategy-improver (voci 9-13 del piano di G1), gate2-reconciler e portfolio-allocator il lunedì.
  Prove 149-151 chiuse senza candidate; prova 152 (concentrazione di G1) chiusa: il tetto del 20% non passa l'esame scritto solo per
  8 ordini saltati in più su circa 123.000, decisione al proprietario (conto 312). Revisione di G1: PASS tecnico con 4 Alti
  (`audits/reports/2026-11-12-G1_CONTO_VERO.md`). Riesame: fatte la 28 e la 113; in corso la 96 (backtest-auditor); resta la 55.
  Prove 153 (libro degli ordini) e 154 (dimensione media dello scambio) chiuse senza candidate (conto 316); riesami finiti (28 PASS
  tecnico, 113, 96 e 55 restano bocciate). Pulsante di approvazione, estratto dal demo e funding dei paper committati, in attesa del
  riavvio (ok del proprietario). 13 novembre: lo scout non trova idee forti (idee 138-140 nella coda con il perché no); voce 9 di G1
  misurata (scarto del demo = minimi + monete mancanti; costo nel funding); trappola del funding di novembre nel pannello annotata in
  `research/INDEX.md` (per i confronti con paper e demo si usa `applica_stima`).
  Pomeriggio: voce 11 di G1 misurata (il demo è sopra il paper solo per il primo giorno; a regime il paper sopravvaluta di 0,045
  punti al giorno); prova 155 (G1 frenata dall'indice di paura delle opzioni) non passa, conto 318; le spese di G1 della prova 120
  erano un po' sovrastimate (ordini senza candele a 1 ora).
  14-15 novembre: prova 156 (uscita dal lato venduto dopo una fiammata) no; lo stato della macchina scrive i pesi di oggi di paper e
  demo moneta per moneta (96c6094, APPROVE di live-path-reviewer, senza riavvio); il ritardo del demo sul paper nei giorni forti viene
  dalla moneta che il demo non ha (龙虾USDT) e dai resti sotto il minimo, non dall'arrotondamento. Su richiesta del proprietario: prova
  157 funding coperto su BTC ed ETH (FAIL di backtest-auditor per il margine; circa +4% l'anno dal 2022), 158 G1 con più leva (no), 159
  base dei trimestrali (no); idea 145 e prova 160 (G1 con funding coperto) in attesa della 157 rifatta. Conto delle prove 326.
  16-17 novembre: prova 161 (funding coperto con il margine vero) PASS tecnico con 2 Alti, prova 160 no per l'esame; conto 330. Riavvio
  con la fase 2 (ok del proprietario). Lunedì: confronto settimanale e allocatore (tieni G1). Prova in avanti del programma 5: M-001c non
  passa. Il funding più basso del demo è del conto demo (meno monete a 4 ore), confermato dagli incassi del demo stesso; nello stato
  c'è il confronto regolamento per regolamento (d5c6708). Commissione del demo 12-17 novembre 0,0273%, 34% del valore a commissione
  piena. Idea 146 (eventi di CoinMarketCap) in attesa del proprietario; scout del 17 senza idee forti.
- **Dashboard**: «Plancia» (aree Crypto e Azioni, menu a sinistra richiudibile); la scheda Azioni la riempie la sessione «trading
  stock». Aree del repository separate (`AREE.md`, blocco `.claude/hooks/aree.py`).

## Decisioni del proprietario di questi giorni
- 8 nov: nessuna strategia del paper o del demo si perde; lo 0,90 non è un muro. 9 nov: Sharpe corretto minimo 0,80; sotto i 500 USDT
  una strategia sola. 11 nov: la ricerca nuova non si ferma; aree separate; Sharpe corretto per famiglie di prove simili; la miscela
  F5 + M7 + K2 si misura a tavolino.

## Decisioni aperte per il proprietario
- **27 novembre, dall'audit**: ok al riavvio del bot (correzioni del demo, vecchio sistema fermo); le regole dell'esame (V
  simmetrica, t robusto, numeri accanto in `ESAME_NUMERI_2026-11-27.md`); la taglia del conto vero per F5 (FAIL a 280-300 USDT, PASS a
  1.000); avvisi in pochi minuti (servizio esterno); 219 e 220 del bot (429 lunghi e fermo al telefono).
- Funding coperto (prova 157): rifarlo come prova nuova con una regola di margine scritta prima, o seguirlo solo a tavolino.
- Conto vero: `docs/conto_vero.md`, punti 1-5 (Firebase per primo).
- Confronto settimanale: le soglie di `gate2/THRESHOLDS.md` non vanno approvate così (due sono già superate solo per le monete che il
  demo di Binance non ha): prima decidere come trattare le monete mancanti.
- Allocatore: la miscela sopra i 500 USDT e la regola della sostituzione (`allocazione/REGOLE.md`).

## 7 dicembre 2026: tutte le strategie al 300%, in funzione
- Riavvio approvato dal proprietario («Ok riavvia»), fatto alle 05:03 UTC (`ops/results/0815`): il bot gira con il commit 4ecc0e06, che
  contiene il 300% (189fdf9b) e la copia dei filtri (a7a184c7); DRY_RUN vero, conto vero spento, nessun errore nuovo (`0816`, `0817`).
- G1, G1 neutra e G11 passano al 300% alla mezzanotte dell'8 dicembre (paper e demo); F5 il 14 dicembre. L'allarme dei filtri si
  spegne al ribilancio dell'8. Da controllare al giro delle 04:17 dell'8: pesi del paper G1 a somma 3,0, demo senza rifiuti per i limiti.
- In corso: l'analisi dei giorni in perdita di G1 e F5 e le regole della prova 179 (richiesta del proprietario del 7 dicembre).

## Progetto in corso (4 dicembre 2026, approvato dal proprietario: «Sì, parti da queste»)
1. **Accendere il conto vero con F5** (tutto il saldo dei future; 4 dicembre: C298, C299, C300 fatti e committati; 5 dicembre: il
   capitale minimo rifatto con C304-C307, C309 e C310 corretti, sesto giro del revisore su quella parte; aperti C311, C312 nel backlog
   P36): le correzioni rimaste (backlog P36: C298, C299, C300, C283, C285, 180,
   181, C281), la proposta per il problema 54 (ii), la prova «solo riduzione» sul demo, una revisione sola alla fine; le cose del
   proprietario in `docs/da_fare_proprietario.md`.
2. ~~**G1 su un'altra borsa**~~: chiuso il 4 dicembre, la prova 172 dice no (G1 su Hyperliquid −5,0% l'anno; metà e metà peggiora G1).

## Prossimi passi
- **Ogni lunedì, prova 170 (DX) in raccolta**: `python3 -m research.programma7.dx_raccolta` (prezzi dei pool della catena, solo la
  tabella giornaliera; il servizio gratuito tiene 180 giorni, quindi niente buchi se si lancia almeno ogni 41 giorni); commit di
  `research/programma7/dx_pool_giorni.json`. Si esegue con le regole di `CENTOOTTAVA.md` il primo lunedì con 250 giorni validi.
- **Lunedì 30 novembre, prova 168 in avanti a tavolino** (esame nuovo del 27 novembre: passa, revisore PASS tecnico ma fragile):
  A = media dei quattro paper (G1, G11, G1N, F5) dalle risposte «stato»; B con `research/programma7/centosesta.py` sui dati nuovi; nei numeri
  del lunedì al proprietario. Niente codice nel bot finché i dati in avanti non lo chiedono (backlog P37).
- **Lunedì 30 novembre, Hyperliquid**: al giro delle 00:17 la prima scelta nuova della mappa (circa 4 minuti) e delle balene:
  controllare `candidati_letti` in `liquidazioni_conti_2026-11-30.json` (nella prova 1.228) ed `esclusi_conto_a_leva_zero` in
  `scelti_balene_2026-11-30.json`; nel commit della raccolta aggiungere il file nuovo `hyperliquid/mercato_AAAA-MM.jsonl.gz`. Al giro
  delle 04:17 `python3 -m research.trader_copiati.giudice_balene`, poi il giudizio in `giudice_balene/giudizi/2026-11-30.json` nel
  formato della nota del 27 novembre di `GIUDICE_BALENE.md`, commit e push subito.
- **Lunedì 30 novembre, prova in avanti delle notizie** (P31): dopo il conto a tavolino `python3 -m research.notizie.prova_avanti`, poi
  commit di `research/notizie/avanti/`; il 30 dice solo che non ci sono settimane finite, il primo numero (30 novembre - 6 dicembre)
  arriva il 7 dicembre e va nei numeri del lunedì al proprietario.
- **Conto vero su F5** (25 novembre): codice committato dopo l'APPROVE di live-path-reviewer per il commit (spento); prima
  dell'accensione la voce P36 del backlog (testi «G1» rimasti, peso massimo di F5, settimana saltata dopo un blocco, decisioni del proprietario).
- **Giudice delle balene** (idea 152, regole `research/trader_copiati/GIUDICE_BALENE.md` del 24 novembre): scrivere
  `research/trader_copiati/giudice_balene.py` (i numeri per conto della sezione del giudizio) **prima di lunedì 30 novembre**, primo
  giudizio quel lunedì, salvato prima della settimana dopo; misura dopo 8 settimane.
- **Ogni lunedì, F5 accanto a G1** (domanda del proprietario del 23 novembre: «perché F5 non è meglio di G1?»): nel riepilogo e
  nel confronto settimanale la settimana di F5 e di G1 sulle stesse letture dello stato (16-23 novembre: F5 −1,2%, G1 −6,0%); sul
  passato sono pari (300 settimane: F5 +55,4% l'anno, Sharpe 1,88; G1 +54,1%, 1,97). Se il proprietario sceglie F5 per il conto
  piccolo, il codice del conto vero va adattato (stesso motore, decisione il lunedì) e rivisto da live-path-reviewer.
- **Trading AI sul demo suo** (decisione del 23 novembre): la sessione «trading AI» (session_01RPSK4kasjZfRQYXznD4TfF, riaperta)
  scrive il codice in `trader_ai/`; **a ogni giro leggere `trader_ai/RICHIESTE_CRYPTO.md`**: il collegamento sulla macchina (modulo nel
  bot o servizio, chiavi del secondo conto demo) lo scrive questa sessione, poi live-path-reviewer e l'ok del proprietario al primo avvio.
  La chiave del modello sulla macchina funziona (`ops/results/0770`, 23 novembre); il conto demo nuovo e le sue chiavi li crea il proprietario.
- **Ogni mattina dal 23 novembre, giro delle 04:17, anche i fatti gravi** (idea 158, il proprietario: «Scrivi la regola e procedi
  da domani»): `python3 -m research.notizie.fatti_gravi`, si leggono i titoli, si segnano i casi con direzione, forza, ore e perché
  PRIMA dei prezzi, si committa subito (regole `research/notizie/FATTI_GRAVI.md`). Misura dopo 40 casi.
- **Ogni mattina dal 22 novembre, giro delle 04:17** (voce 14 di G1, approvata dal proprietario il 21 novembre): appena arriva la
  risposta «stato», `python3 -m research.programma7.misure_g1.voce14_lettura`, poi si leggono le notizie delle monete vendute (archivio
  + al più una ricerca sul web per moneta con peso di almeno il 2%), si scrive il giudizio nel foglio `misure_g1/voce14_letture/` PRIMA
  di guardare i prezzi, e si committa subito (regole `misure_g1/VOCE14_REGOLE.md`). Misura dopo 20 mattine e 20 «sì».
- 21 novembre: la prova 163 (arbitraggio del funding fra Binance e Hyperliquid) non passa; le altre strade nuove (Polymarket contro
  le opzioni, le occasioni del conto piccolo) aspettano il via libera del proprietario.
- **21 novembre, decisione del proprietario**: niente più ricerca da manuale (`docs/decisioni_del_proprietario.md`); lo scout ha le
  istruzioni nuove (`.claude/agents/strategy-scout.md`). Area nuova `trader_ai/` con la sua sessione «trading AI» (creata il 21
  novembre, session_01RPSK4kasjZfRQYXznD4TfF): il modello linguistico che decide, prima a soldi finti simulati, mai sul demo di G1.
  Qui: le idee che un'intelligenza artificiale può fare (leggere notizie e posizioni dei conti grandi, regole cercate in automatico
  con dati nascosti), provate solo sui giorni dopo la data di addestramento del modello e in avanti.
- Da costruire nella ricerca: una funzione unica per l'esame (famiglie), un controllo dei dati a inizio giro (giorni a metà, candele
  mancanti, file vecchi), le voci rimaste del backlog P32.
- Idee passate a strategy-scout il 12 novembre: differenze di funding fra borse, base dei future trimestrali, dominanza del Bitcoin.
- Decisione aperta: la variante di G1 con il tetto del 20% per moneta (prova 152) al revisore e poi nel paper accanto a G1?
- Ogni mattina alle 04:17: log-bot e stato dalla macchina (prossime richieste 0762 e 0763), voce 8 del piano di G1.
- Ogni mattina alle 06:13: `SALTA_AVANTI2=1 bash research/programma5/avanti/aggiorna.sh <scratchpad>/impronte_avanti` e, finito quello,
  `PYTHONPATH=. python3 -W ignore research/programma5/avanti/avanti2.py` come comando a parte (insieme superano i 50 minuti);
  i commit mentre gira qualcosa in background si fanno senza `git stash` (add dei soli file, poi fetch e merge).
- Nel riepilogo di lunedì 23 dire al proprietario che la ricerca di idee nuove è quasi ferma: dal 17 al 20 novembre lo scout ha
  trovato una sola idea (prova 162, no); i freni di G1 sono già tutti provati; le idee nuove verranno dai dati raccolti in avanti
  (Hyperliquid, notizie, eventi di CoinMarketCap se il proprietario dice sì).
- Lunedì 23 novembre: riepilogo settimanale, gate2-reconciler (il funding si giudica contro il mercato vero, non contro il demo; la
  quota a commissione piena con 13 giorni a regime), portfolio-allocator.
- Il contesto di questa conversazione è molto lungo: conviene compattarla.
