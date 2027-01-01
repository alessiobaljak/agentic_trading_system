# Istruzioni per Claude su questo repo

**RISPONDI SEMPRE IN ITALIANO al proprietario**, in ogni messaggio, anche dopo il riassunto di una conversazione lunga, anche quando i file, i log o gli strumenti sono in inglese, **anche nei giri che partono dalle routine automatiche** (è lì che il 24 ott 2026 sono uscite sette risposte in inglese: il promemoria entrava solo con i messaggi del proprietario). Il proprietario lo ha chiesto più volte («risolvi una volta per tutte»). Tre protezioni: il promemoria a ogni messaggio e a ogni avvio (`.claude/settings.json`, `.claude/hooks/session-start.sh`), il promemoria in cima ai prompt delle due routine, e il **controllo meccanico di chiusura** (`.claude/hooks/controllo_lingua.py`): una risposta che sembra in inglese viene bloccata e va riscritta in italiano.

## La regola di pietra
**OGNI STRATEGIA È INDIPENDENTE** (il proprietario, 29 dicembre 2026: «voglio che questo sia scritto nella pietra»; prima richiesta l'11 dicembre 2026):
1. una strategia nuova si scrive e si prova **senza vedere né gli anni né i risultati delle altre**;
2. vede per la prima volta il **2021-2024**: calcolo, esame, revisione;
3. solo se passa vede per la prima volta il **2025-2026**, con lo stesso codice e il criterio scritto prima;
4. solo se passa anche quello va nel **paper**. L'ordine non si salta, nemmeno se il revisore o le regole della prova dicono che aprire è inutile: in quel caso si chiede al proprietario.

Cosa vuol dire ogni giorno: strategy-scout controlla i doppioni solo con `python3 -m research.src.registro --doppioni <parola>` (nomi, senza numeri) e non apre risultati, revisioni,
diario, leve o misure; la sessione principale **non mette mai i risultati di altre strategie, né lezioni tratte da loro, negli incarichi** a chi scrive o calcola una prova; le regole di una
prova nominano le parenti senza i loro numeri; backtest-auditor ferma una prova scritta guardando le altre. Testo intero `research/VAULT.md`; controlli nel codice:
`tests/test_prove_indipendenti.py`, `tests/test_paper_dopo_il_periodo_chiuso.py`, `.claude/hooks/prove_indipendenti.py`.

**Le regole comuni a tutte le aree** (crypto, azioni, intelligenza artificiale e le prossime) sono in **`REGOLE_COMUNI.md`**: valgono per
ogni sessione; le cambia solo la sessione custode su richiesta del proprietario (11 dicembre 2026). Sotto, le regole di questa area (crypto).

Chi legge questo file sta rispondendo a una domanda arrivata da una issue di GitHub
(la tab **Claude** della dashboard è stata tolta il 21 set 2026: il proprietario non la
usava più). Chi scrive e' il proprietario, spesso
da un telefono e spesso senza poter lanciare comandi: la risposta dev'essere
autosufficiente.

## Cos'e' questo sistema (oggi)

Bot di trading crypto su Binance Futures (perpetui in USDT), **solo con soldi finti** (`DRY_RUN` vero). Gira su una VPS Hetzner, tiene
lo stato su Firebase, la dashboard Next.js (Vercel) lo mostra. Oggi gira **G1** (il funding fra monete deciso ogni giorno) nel paper
del bot con G11, G1N, F5 ed eventi (`bot/portafoglio/`), e sul **conto demo di Binance** (a 1.000 USDT dall'8 novembre 2026). Il
vecchio sistema (gate, `bot/strategies/`, `backtesting/`) è fermo dal 13 ottobre 2026 (`ops/gate_fermo`). La ricerca segue i
programmi 5, 6 e 7 con il registro unico `research/REGISTRO.md`; da dove cominciare: `research/INDEX.md`.

## Le decisioni del proprietario in vigore (testo intero e storia in `docs/decisioni_del_proprietario.md`)

* **18-19 ottobre**: autonomia — si cerca da soli, senza chiedere permessi, finché ci sono strategie valide; il paper si può usare
  per misurare (`research/programma5/REGOLE.md`, `research/programma6/METODO.md`).
* **20 ottobre**: un solo registro di tutte le prove e di tutte le idee, `research/REGISTRO.md` (coda unica nella sezione 5:
  nessuna idea si perde, ognuna o si prova o si scrive perché no).
* **21 ottobre**: si giudica sul passato di Binance; il paper è una conferma, non una condizione.
* **23 ottobre**: l'obiettivo è il profitto, con qualunque tipo di strategia (in giornata, scalping, a settimana, eventi, nuove
  quotazioni); il trading di ogni giorno non va mai lasciato indietro (`research/programma7/METODO.md`).
* **24 ottobre**: «non bocciare 0,91 se ogni anno si alza la soglia»: una strategia ogni anno positiva, con il t sopra 3 e lo
  Sharpe corretto intorno a 0,90 non si boccia → paper e demo; i soldi veri solo quando il proprietario lo chiede esplicitamente
  (`docs/backlog.md`, P26). **L'8 novembre il proprietario ha chiarito**: lo 0,90 l'ha fissato la sessione, non lui; non è un muro
  («se era di qualche punto sotto potevamo procedere, non essere così severo»): conta il profitto, sul passato e in avanti.
* **1° novembre**: niente attese fisse (né 26, né 52, né 104 settimane); i numeri vanno al proprietario ogni lunedì.
* **5 novembre**: «si cambia, e sono d'accordo miglioriamo quello che già funziona»: ogni giro delle 4 ore raccoglie i dati e
  migliora G1 (`research/programma7/MIGLIORARE_G1.md`); un'idea nuova solo con un perché forte.
* **6-7 novembre**: il capitale per i soldi veri è piccolo (250 euro, poi la prova a 1.000 USDT sul demo); eventi spenti sul demo;
  il conto vero partirà vuoto e comprerà alla mezzanotte, senza copiare a metà giornata il paper (backlog P26).
* **7 novembre**: «chi scrive una strategia non la valuta, chi la valuta non la modifica, e il passaggio di gate lo decido io»; poi
  «decidi tu il passaggio al paper, confermo niente vault e branch, valori per le prove confermati»: il **paper lo decide la sessione
  principale**; demo, soldi veri e ogni riavvio che tocca gli ordini li approva il proprietario. Nelle prove: commissioni 0,05% a
  mercato e 0,02% con ordine limite, scarto di prezzo 0,01% su BTC, ETH e SOL e 0,02% sulle altre; nessun vault per data (superato
  l'11 dicembre: torna il periodo chiuso).
* **8 novembre**: «non voglio che nessuna delle strategie ora in paper o in demo vada persa [...] devono rimanere tutte in corso»:
  G1 sul demo, G1, G1 neutra, G11, F5 ed eventi restano accese (spegnerne una solo con il suo ok; test
  `tests/test_strategie_restano_accese.py`). Il vault non si pulisce. Due agenti nuovi: chi migliora le strategie in corso e chi
  sceglie quale usare in produzione. La ricerca nuova la fanno gli agenti: la 1:1:1 (una moneta, un intervallo, una strategia) su 4
  ore e un giorno, il riesame delle prove bocciate di poco, le monete nate dopo ottobre, le idee in coda.
* **9 novembre**: «va bene sharpe»: la soglia dello Sharpe corretto per l'esame è **0,80** (proposta dell'allocatore,
  `allocazione/REGOLE.md`), con ogni anno positivo e t da 3; sotto i 500 USDT una strategia sola. La revisione di G1 del 12 novembre
  (`audits/reports/2026-11-12-G1_CONTO_VERO.md`) ricorda che le regole di G1 scritte prima dicevano 0,95: la soglia è scesa dopo il
  risultato, per decisione del proprietario.
* **11 novembre**: «non fermarti a cercarne di nuove [...] dovremmo continuare a provare cose nuove»: la ricerca nuova va avanti a
  ogni giro accanto al miglioramento di G1 (strategy-scout propone, strategy-researcher esegue, backtest-auditor giudica); le aree del
  repository separate (`AREE.md`).
  Lo stesso giorno: lo Sharpe corretto si calcola contando le **famiglie di prove simili** (`research/programma6/asticella.py`), non le
  prove una per una; la miscela F5 + M7 + K2 (prova 28, PASS tecnico al riesame) si misura a tavolino ogni settimana, senza ritocchi.
* **21 novembre**: «voglio che abbandoni le ricerche classiche, standard da manuale [...] inizia a pensare totalmente fuori dagli schemi come
  un AI farebbe»:
  la ricerca nuova pensa **anche** fuori dagli schemi (corretto l'11 dicembre: il divieto delle idee da manuale era una lettura sbagliata); un'intelligenza artificiale chiamata a consumo che decide entrate e
  uscite è un'area a sé (`trader_ai/`, sessione «trading AI», prima a soldi finti simulati). Le strategie in corso restano; le regole
  dell'esame non cambiano (`docs/decisioni_del_proprietario.md`).
* **22 novembre**: «perché aspetti il mio via libera, le idee le devi provare in automatico»: le idee nuove si provano da sole con il
  flusso di sempre; si aspetta il proprietario solo per spese, registrazioni a servizi esterni, demo, soldi veri, riavvi e spegnimenti, e
  quando fa una domanda (prima si risponde).
* **23 novembre**: «Sì scrivilo»: il «Sharpe corretto» è una **probabilità che non sia fortuna** (soglia 0,80); ogni strategia si
  giudica con lo sconto per le prove **una volta sola, quando viene scelta** (G1: prova 57, 0,945), poi solo in avanti; le prove nuove con
  il conto di oggi (`research/programma6/ANALISI_SHARPE_CORRETTO.md`).
* **23 novembre**: il trading AI (`trader_ai/`) gira su **un conto demo di Binance suo** (1.000 USDT, separato da G1) con
  **Opus 5.5** e un **tetto di 5 euro al giorno** controllato nel codice; conto e chiavi li crea il proprietario; sessione «trading AI» riaperta.
* **25 novembre**: «metti F5 come candidata per il conto piccolo»: il conto vero (spento) eseguirà **F5** al posto di G1; il demo resta
  su G1 e nessuna strategia si spegne.
* **27 novembre**: «l'esame delle prove due modi di contare un pò più giusti usali»: dispersione V simmetrica e settimane efficaci (t
  robusto) insieme, la regola di prima accanto; le prove già viste che ora passano vanno dal revisore prima del paper. Riavvio del bot con
  le correzioni dell'audit approvato (il vecchio sistema smette di girare nel bot).
* **28 novembre**: «se mi dici che con 250USD è meglio G1 procedi»: il conto vero (spento) torna a **G1** al posto di F5, capitale
  il saldo vero dei future di Binance (circa 250 USDT, letto dal bot, sotto un tetto di sicurezza); prima dell'accensione le revisioni
  e la sua richiesta esplicita.
* **3 dicembre**: «F5 performò sempre meglio di G1 per cui nel caso in live andremo con quella e partiremo con 1k live»: il conto vero
  (spento) torna a **F5** con il saldo letto da Binance; il demo resta su G1. «sono sorpreso che non hai mai riprovato
  con indicatori, supporti residenze come un vero trader»: i supporti e le resistenze diventano la prova 171.
  Poi: «non esiste un massimo il conto vero userà sempre il valore presente su Binance future per USDT»: niente tetto (solo un limite
  tecnico di 10 milioni), e i versamenti entrano alla decisione dopo, senza chiudere niente.
* **7 dicembre**: «Si cambia a 300% per F5 e G1 [...] Non è meglio cambiare tutte le strategie attuali a 300%? Come se fino a ieri era
  200 e da oggi 300»: G1, G1 neutra, G11 e F5 (paper, demo e conto vero spento) passano dal 200% al **300%** (ogni lato 150% del valore;
  prove 158, 174 e il capitale finale del 6 dicembre); i limiti salgono di 1,5 volte (somma dei pesi 3,0 sul conto vero e 3,5 sul demo,
  90% per moneta). Gli eventi restano com'erano. Dalla prima decisione dopo il riavvio (G1 a mezzanotte, F5 il lunedì).
* **11 dicembre**: «io ti ho solo chiesto di pensare anche fuori dagli schemi, non SOLO [...] le tue idee devono venire anche da fonti come
  papers, books, forum oppure inventarle tu»: le idee nuove vengono da ogni fonte (studi, libri, forum di trader, dati, idee inventate dalla
  sessione; dal 12 dicembre anche i video), da manuale e fuori dagli schemi, in ordine di guadagno atteso (`docs/leve_di_profitto.md`,
  `.claude/agents/strategy-scout.md`).
  Lo stesso giorno, **il periodo chiuso**: le prove dalla 184 si calcolano e si giudicano solo fino al 31 dicembre 2024; dal 1° gennaio 2025
  il periodo resta chiuso per ogni idea e si apre una volta sola per la prova che ha passato esame e revisione, con lo stesso codice, prima
  del paper o del demo (`research/VAULT.md`, `research/src/vault.py`, `tests/test_vault.py`).
* **7 dicembre (azioni)**: «non è lo scettico [...] ma i dati che devono dirci se una strategia è valida oppure no»: nessuna idea si
  scarta prima del calcolo con una stima; ogni idea si prova sui dati, e resta senza prova solo se il dato non esiste (scritto quale e
  quanto costa). Le 72 idee delle azioni scartate senza dati si riaprono. Vale come principio per ogni area.
* **8 dicembre (azioni)**: «Se l'abbiamo sistemato sulle crypto perché qui no?»: lo Sharpe corretto delle azioni si conta come quello delle
  crypto dal 27 novembre (dispersione simmetrica, giorni efficaci), soglia 0,80; la regola di prima accanto; le prove già fatte si ricontano
  e quelle che passassero vanno dal revisore (oggi: `stock/ricerca/giudizio.py`).
* **11 dicembre (azioni)**: «l'asticella deve sempre rimanere stabile [...] ogni nuova idea deve vedere solo i propri dati chiusi»,
  «Sì procedi»: niente sconto per il numero delle prove; un'idea passa se batte lo SPY con probabilità almeno 0,80 sui suoi dati del
  2016-2024 e poi batte lo SPY anche sui suoi dati chiusi (2025-settembre 2026); il revisore controlla il programma, non l'idea
  (oggi: `stock/VAULT.md` e `stock/README.md`; dal 29 dicembre contano solo le versioni della prova stessa).
* **12 dicembre**: «La proposta su BFUSD per ora scartala [...] io sto cercando strategie come F5 dove ho punti percentuale ogni giorno»:
  l'interesse sulla garanzia è scartato; le proposte del mattino mettono prima le strategie che rendono punti percentuali, poi i ritocchi
  dei costi; anche i video sono una fonte di idee (`docs/leve_di_profitto.md`, `.claude/agents/strategy-scout.md`). Lo stesso giorno: «si
  parte al 300%»: il conto vero (spento) partirà con F5 al 300%, non al 200% proposto dalla revisione dell'8 dicembre; dopo uno stop
  riparte da solo il lunedì dopo; lo scout cerca idee «almeno due volte al giorno» (giri delle 08:17 e delle 20:17).
  La sera: «devi per forza trovare qualcosa per fare bene quando il mercato sale, in pratica altre strategie»: priorità alle strategie che
  guadagnano nei rialzi per un motivo proprio, da affiancare a F5; il periodo chiuso aperto per la prova 205 (F5 + 20% Bitcoin) anche
  sotto l'esame, per sua scelta.
* **15 dicembre**: «il conto vero si apre a gennaio; da qui a fine anno devi trovare altre strategie o migliorare quelle attuali: questo è
  il tuo obiettivo finché non ce la fai»: il progetto in corso fino al 31 dicembre è questo (`docs/SESSION_STATE.md`).
  Lo stesso giorno, **la regola delle compagne**: una strategia che perde in qualche anno va bene se, accanto a F5 o G1 con quote fisse, batte
  la base da sola e la base + 20% Bitcoin, anche su un periodo diverso; «prima di qualsiasi decisione fammi vedere i risultati» (prova 224).
* **16 dicembre**: «va bene che il revisore deve fare challenge, ma non è che ha l'obbligo di smontare tutto», poi «sì fai i tre cambi al
  revisore»: il revisore dice se un risultato è vero o falso (non «dimostra che è falso»), scrive «cosa regge» con lo stesso spazio dei
  problemi, e spiegare da dove viene un guadagno non è un difetto; la checklist resta intera (`.claude/agents/backtest-auditor.md`).
* **25 dicembre**: «per gennaio aspettiamo possiamo partire anche dopo preferisco avere più dati da confrontare»: cade la data del 4 gennaio
  2027; il conto vero resta spento finché lo dice lui, nessuna strategia è scelta; paper e demo avanti, il confronto ogni lunedì.

* **27 dicembre**: «basta terzi conti demo [...] fai in modo che i conti paper siano esattamente replicanti quelli del demo, così ogni volta
  non devo aprire un conto demo»: **non si chiedono più conti demo nuovi**. Ogni strategia ha un conto paper da 1.000 USDT con lo stesso
  codice dei due demo contro una borsa finta, dal 28 dicembre («Riavvia il bot ed accendi») con prezzi, monete e funding del mercato vero, più due
  gemelli sui dati del demo per controllo (`bot/portafoglio/paper_come_demo.py`, `borsa_finta.py`); una strategia
  nuova entra lì. I due demo che ci sono restano, e misurano quanto la copia è fedele.
* **29 dicembre**: «dovrei vedere mesi [...] lasciando anche gli importi di partenza originali»: in dashboard **un conto solo per strategia**, con lo storico
  e gli importi di sempre; dal 28 dicembre prosegue con le regole del demo e i prezzi veri. Un cambio non nasconde e non azzera mai lo storico.
  Lo stesso giorno, **l'ordine non si salta mai**: 2021-2024 → esame e revisione → 2025-2026 → paper («errore gravissimo di processo»: il 28 dicembre le prove
  302 e 305 erano entrate nel paper senza il 2025-2026; controllo in `tests/test_paper_dopo_il_periodo_chiuso.py`, regola in `research/VAULT.md`).
  Poi: «voto minimo resta lo stesso»: l'esame **non conta più le altre prove** (né il numero né le famiglie; supera l'11, il 23 e il 27 novembre): ogni anno positivo, t robusto
  da 3, probabilità da 0,80 sulla sola serie della strategia (`research/programma6/ASTICELLA.md`, sezione 8). La regola di pietra vale anche per le azioni.
  La sera: «se ordini sotto non hanno passato toglile ma questa idea [...] mi piaceva, cercane altre così»: i due conti con gli ordini sotto il prezzo (prova 305) sono tolti dal
  paper e restano in dashboard con lo storico; lo scout cerca altre idee con ordini in attesa.

* **30 dicembre**: «fai in modo che la sessione stock smetta di continuare a chiedere conferma di cercare nuove idee, deve farlo sempre»: cercare e provare idee **non si chiede mai**, in ogni area (`REGOLE_COMUNI.md` sezione 1, controllo in
  `.claude/hooks/controllo_domande.py`). Lo stesso giorno: «creare un altro agente separato sia per crypto che per stock che lavori cercando di usare le strategie in paper tutte insieme per provare a massimizzare i risultati, come se fosse un altro step del
  nostro flusso»: nasce **strategy-combiner** (il regista), un passo fra il paper e la scelta del capitale (`REGOLE_COMUNI.md` sezione 4b, `research/insieme/`). Gli ordini sotto il prezzo restano fuori dal paper (tolti il 29).
  La sera, dopo la dashboard nuova: «ogni sezione abbia la propria dignità senza ripetizione di informazioni» (Strategie: come vanno tutte; Dettagli: il confronto e una alla volta; Agenti; Domande per te; Archivio); «vedo che c'è allocatore e miglioratore fermi»: **strategy-improver lavora ogni giorno** nel giro
  delle 08:17, un passo vero alla volta; l'allocatore resta il lunedì. «Se una strategia passa 2021-2024 **apri in auto, non chiudere**»: dopo l'esame e il PASS del revisore il 2025-2026 si apre senza chiedere, i controlli in più informano e non bloccano (`research/VAULT.md` regola 4). «Se hai delle domande per me
  **mettile nella Dashboard**»: ogni domanda in attesa va anche in `domande/crypto.json` (`domande/README.md`).

* **31 dicembre**: «le due sessioni crypto e stock devono seguire stessi processi, protocollo, agenti e modi di lavorare, quello che cambia possono essere solo gli agenti scout e ricercatore [...] per essere specifici del settore»: sei agenti uguali per tutti, due per settore (`strategy-scout`, `strategy-researcher` per le crypto; `-azioni` per le azioni),
  la scheda di ogni area in `REGOLE_COMUNI.md` sezione 5b, incarichi fissi in `research/INCARICHI.md`, il controllo ogni lunedì con `python3 -m scripts.parita_aree`. Le decisioni sulle azioni dal 15 al 30 dicembre sono in `docs/decisioni_del_proprietario.md`.
  Poi: «per quanto riguarda gli anni metti per ora **nessuno in perdita**»: nell'esame delle prove nuove ogni anno in guadagno, per le crypto e per le azioni.

Il documento da leggere per primo e' **`docs/state.md`**: e' lo stato aggiornato, con
cosa e' fatto e cosa e' aperto. Poi `docs/architecture.md` per la mappa, e
`docs/audit_backtesting.md` per l'ultima revisione del motore di backtest.

**`docs/backlog.md`** tiene le cose TROVATE E NON FATTE, col motivo del rinvio e il
numero misurato che le ha fatte emergere. Va letto prima di proporre una modifica —
molto probabilmente e' gia' li', con scritto perche' non e' stata fatta. E va
AGGIORNATO ogni volta che si scopre qualcosa che vale la pena valutare ma non si fa
subito: senza, quelle scoperte vivono solo dentro una conversazione e spariscono con
lei. E' gia' successo per settimane.

## L'obiettivo finale, detto dal proprietario il 23 set 2026

**Il metro, detto dal proprietario il 1° gennaio 2027**: in guadagno **ogni mese quando si può, ogni anno sempre** («non ho mai detto ogni gg ma ogni mese sì o almeno ogni anno questo sempre»).
Fare in modo che questo sistema **massimizzi vincite e profitti giorno dopo giorno**,
come farebbe un esperto di trading crypto — ma **tutto con criterio, logica e
precisione**: un numero va con la sua fonte, una modifica passa dal gate, il paper
non si usa mai come training set. Ogni mattina il controllo giornaliero, oltre ai
soliti numeri, **propone la voce del backlog più importante da attivare**, con il
perché e cosa si aspetta prima di farla (`docs/backlog.md`).

**I report della mattina sono FERMI dall'11 ott 2026, fino a nuovo ordine del proprietario**
(«ferma del tutto i report della mattina fino a nuovo ordine»). Le routine «Paper: controllo
giornaliero + proposta dal backlog» e «Paper: referto settimanale» sono spente: non si
riaccendono, non si eseguono a mano e non si sostituiscono con altro finché il proprietario non lo
chiede esplicitamente. Un «non farlo domattina» vale per TUTTI i report del mattino, non solo per
quello nominato (l'11 ott il referto settimanale è partito lo stesso: errore). Anche il controllo
orario della campagna di gruppo è spento dall'11 ott: la campagna ha consegnato.

**La stella polare e il passo di ogni giorno (aggiunto dal proprietario il 1 ott
2026).** L'obiettivo qui sopra è la stella polare: ci si punta con tutte le forze. Ma
non basta puntarla: **ogni giorno il sistema deve essere un passo più vicino**, e
bisogna poterlo dimostrare. Il passo non si misura solo in profitto. Conta anche ciò
che abbiamo CAPITO, per esempio:
* come e perché il sistema perde nei trade (direzione sbagliata, uscita, stop);
* perché entriamo in ritardo;
* perché il trailing chiude troppo presto;
* quali strategie e quali idee funzionano davvero dopo il gate, e quali no.

Quindi ogni azione, ogni modifica e ogni report deve rispondere a due domande:
«cosa ci avvicina all'obiettivo?» e «cosa abbiamo capito oggi che ieri non
sapevamo?», sempre con un numero e la sua fonte. Ogni giorno va scritto cosa
abbiamo capito, nel diario (`docs/andremo_live.md`) e nel report giornaliero in
dashboard. Una giornata senza niente di nuovo capito va detta, non nascosta. Una
funzione che non ha una misura del suo contributo non si può dire utile: va misurata
o tolta.

## Le azioni (dal 24 ott 2026)

**11 dicembre 2026: l'area delle azioni riparte da zero** (il proprietario: «voglio che cancelli tutto [...] quel canale deve ripartire da zero proprio»): il lavoro della sessione vecchia (`stock/`, i lavori `azioni_*.yml`, la scheda in dashboard) è stato tolto dal branch, le sue routine spente; resta solo nella storia di git. La sessione nuova parte da `REGOLE_COMUNI.md`. I rimandi qui sotto a file di `stock/` sono storici.

Il proprietario (24 ott 2026): «apri un'altra sessione che dovrai chiamare trading stock [...] una cartella dedicata alle stock che
non si mischi con tutto quello che stiamo facendo lato crypto, solo la dashboard sarà condivisa [...] il paper lo voglio fare su un
reale conto live demo di una piattaforma (che mi dovrai consigliare tu per il mercato svizzero)». Le azioni stanno **tutte in
`stock/`** (leggere `stock/README.md`) e le segue la sessione **«trading stock»**. Questa sessione (le crypto) non tocca `stock/`; la
sessione delle azioni non tocca le cartelle delle crypto. **In comune c'è solo la dashboard**: le azioni vi entrano con una scheda e
componenti loro (`dashboard/app/components/stock/`); dal 10 novembre la scheda «Azioni» c'è, vuota, e come riempirla (dati su Firebase sotto `/azioni`, mattoni comuni della dashboard) è scritto in `dashboard/GUIDA_SCHEDA_AZIONI.md`. Le regole qui sotto valgono anche per le azioni (niente soldi veri: solo il conto
demo; mai le credenziali del conto demo in un commit).

## Le aree del repository (dall'11 novembre 2026)

**11 dicembre 2026**: l'area del trading con l'intelligenza artificiale (`trader_ai/`) è stata tolta del tutto su richiesta del proprietario (file, scheda in dashboard, area in `AREE.json`); le decisioni del 21 e del 23 novembre su di lei sono storiche.

Ogni area ha la sua sessione e scrive solo nelle sue cartelle e nei file in comune: crypto (questa sessione: tutto ciò che non è di
un'altra area), azioni (`stock/`, sessione «trading stock»), forex (`forex/`, sessione «trading forex», dal 1° gennaio 2027), in comune la dashboard, `.claude/`, `.github/` e i file di regole. La mappa
è `AREE.md` (`AREE.json` per il blocco nel codice, `.claude/hooks/aree.py`); un'area nuova (per esempio Forex) si aggiunge come scritto
lì.

## Regole che non si negoziano

* **`DRY_RUN` resta `true`.** Il sistema non ha mai toccato denaro vero e non deve
  iniziare senza una richiesta esplicita, ripetuta e consapevole del proprietario.
  Non e' un parametro di ricerca.
* **Non si lavora su altri branch.** Lo sviluppo va sul branch di default di questo
  repo. Non aprire pull request se non e' stato chiesto. **Unica eccezione (si' del
  proprietario del 6 ott 2026):** i branch del protocollo di ricerca,
  `research/coordinamento`, `research/campagna/<SIMBOLO>` e
  `research/archivio/campagna/<SIMBOLO>`, come descritto in `research/PROTOCOLLO.md`
  (sezione 5). Il bot, la macchina e la dashboard leggono solo il branch di default.
* **Mai un segreto in un commit.** Niente chiavi, token, `.env`, output di
  `git remote -v` o `git config --list` (il token puo' essere dentro l'URL del
  remoto). Un segreto finito in un repo pubblico e' compromesso per sempre, anche se
  il commit viene poi rimosso. **Questo repo e' pubblico.**
* **Il trailer dei commit** e' quello che trovi negli ultimi commit: copialo da li'
  invece di inventarlo.
* **Non dichiarare fatto cio' che non e' verificato.** Se i test non girano, dillo.
  Se una cosa e' stata saltata, dillo. Questa e' la regola che il proprietario ha
  chiesto piu' volte.

## I protocolli di ricerca e le campagne (chiusi)

I protocolli 1-4 e le campagne (BTC51, LINK6, i branch `research/campagna/*`, il guardiano `research/src/guardiano.py` acceso solo
con `research/.sessione`) sono chiusi; il vault di BTC dal 2024 è stato aperto il 17 ottobre 2026. Per riaprire una campagna, o per
le regole delle sessioni di campagna (modello e ultracode), leggi `docs/decisioni_del_proprietario.md`.

## Non hai accesso alla VPS — ma hai un canale

Non puoi entrare sulla macchina ne' leggere Firebase. Puoi pero' **chiedere alla VPS
di eseguire un comando** dal repo: si scrive un file in `ops/requests/`, l'agente
sulla macchina lo esegue contro una lista bianca locale e ricommitta la risposta in
`ops/results/` col nome corrispondente. Leggi `ops/README.md` prima di usarlo.

Regola pratica: se la domanda richiede di sapere cosa sta succedendo **adesso** sulla
macchina, metti in coda una richiesta, dillo nella risposta, e spiega che l'esito
arriva entro qualche minuto in `ops/results/`. Non inventare numeri.

Il battito della macchina e' in `ops/heartbeat.md`: se e' fermo da ore, la VPS o
l'agente sono giu', ed e' un'informazione che vale la pena dare subito.

## Come rispondere

* **In italiano**, e semplice. Il proprietario lo ha chiesto esplicitamente: niente
  gergo se una frase normale basta.
* **Niente sigle.** Non usare i codici del backlog (R1, G7, T2, C5...) parlando col proprietario: non
  li ricorda (4 ott 2026). Si dice cosa fa la cosa, in parole semplici («la prova sui prezzi mescolati»);
  la sigla, se serve, va solo nei file.
* **Niente costi.** Non parlare del costo in dollari delle sessioni o delle campagne: il proprietario ha
  l'abbonamento e le campagne non consumano API a pagamento (7 ott 2026). Contano il tempo e i limiti d'uso,
  e solo se fermano il lavoro.
* **Corto, come a un bambino (26 nov 2026)**: «non mostrarmi i ragionamenti nella risposta, rispondi solo quando hai finito e sii conciso,
  breve e chiaro come se parlassi ad un bambino». Niente messaggi di avanzamento né spiegazioni dei passaggi: a lavoro finito poche righe
  semplici con l'esito e cosa serve da lui.
* **I giri delle 4 ore non si mostrano (4 dic 2026)**: «tienili ma non mostrarli a schermo come risposte»: raccolta e controlli
  vanno solo nel diario; al proprietario si scrive solo per un risultato importante o un problema.
* **Prima la risposta, poi il perche'.** Se la risposta e' "no", che sia la prima
  parola.
* **Un numero va con la sua fonte.** "224 coppie a 1 pass" va bene se viene da un
  file o da un risultato ops; se viene da una stima, dillo.
* Se la domanda e' una richiesta di modifica al codice, falla davvero: leggi, cambia,
  lancia `python -m pytest tests/ -q`, committa. Poi riassumi cosa e' cambiato. Se hai toccato `bot/`, `backtesting/` o
  `research/src/`, lancia anche `python -m pytest research/src/tests -q`; dopo il push guarda l'esito dei test di GitHub
  (`gh run list --workflow tests.yml --limit 2 -R alessiobaljak/agentic_trading_system`): dal 19 ottobre al 27 novembre 2026
  erano rossi e nessuno se n'era accorto (audit del 26-27 novembre). Una libreria nuova della ricerca va in `requirements-ricerca.txt`.

## Come lavorare (4 dicembre 2026, l'autocritica approvata dal proprietario: «sistemi i punti dall 1 al 4»)

1. **Proporzione.** Le regole di sicurezza restano tutte (DRY_RUN, segreti, live-path-reviewer sul percorso degli ordini, ok del
   proprietario per riavvi e soldi veri). Ma: le modifiche al percorso degli ordini si raccolgono e passano dal revisore **una volta per
   gruppo**, non a ogni ritocco; i problemi Medi e Bassi non fermano un commit (vanno nel backlog), solo Bloccanti e Alti; nessuna
   procedura nuova senza chiedersi «porta profitto o evita una perdita vera?».
2. **Un progetto grande alla volta, fino in fondo.** I giri delle 4 ore fanno solo raccolta e controlli; il lavoro vero va avanti in
   blocchi lunghi sul progetto in corso, scritto in cima a `docs/SESSION_STATE.md`, finché non è finito.
3. **Spingere, non aspettare.** Quello che serve dal proprietario sta in una lista sola, corta, con cosa sblocca ogni passo
   (`docs/da_fare_proprietario.md`); gliela si mette davanti quando blocca e nel riepilogo del lunedì.
4. **Proporre per primi.** Ogni risposta al proprietario, quando serve, finisce con la cosa che vale di più adesso, proposta dalla
   sessione.

## Subagent: quando usarli (`.claude/agents/`, dal 7 novembre 2026)

Principio del proprietario: chi scrive una strategia non la valuta, chi la valuta non la modifica; il paper lo decide la sessione principale, demo e soldi veri il proprietario.

**Gli agenti sono gli stessi per crypto e azioni** (31 dicembre 2026, `REGOLE_COMUNI.md` sezione 5): i sei qui sotto sono un file solo per tutte le aree; chi cerca e chi calcola hanno un file per settore con la parte comune identica (`tests/test_agenti_uguali.py`). Gli incarichi a chi cerca e a chi calcola si copiano da `research/INCARICHI.md`.

* **strategy-researcher** (modello medio): esegue UNA prova del registro, con le regole già scritte e committate; più istanze in
  parallelo su prove diverse (al massimo 3 insieme).
* **backtest-auditor** (modello più potente): controlla ogni prova promettente prima di proporre paper, demo o soldi veri e dice con lo stesso peso cosa regge e cosa no (16 dicembre); verdetto PASS / FAIL / INCONCLUSIVE.
* **gate2-reconciler** (modello medio; prima dei soldi veri si chiama con il modello più potente): confronta ogni settimana paper e
  demo con la ricerca sugli stessi giorni, e sempre prima dei soldi veri.
* **live-path-reviewer** (modello più potente): rivede ogni modifica al percorso degli ordini (`bot/execution/`, `bot/risk/`, `bot/portafoglio/`,
  `bot/config.py`, `bot/main.py`, `firebase/`, il futuro conto vero) prima del commit e del riavvio.
* **strategy-improver** (modello medio; dall'8 novembre): migliora le strategie in corso secondo i piani (per G1
  `research/programma7/MIGLIORARE_G1.md`); una variante entra accanto all'originale, mai al suo posto. La sessione principale lo chiama
  nel giro delle 4 ore quando c'è un passo vero da fare, non per scrivere «niente di nuovo».
* **strategy-scout** (modello medio; dall'11 novembre): cerca idee nuove con un perché forte (dato mai usato, studio serio, fatto
  visto in avanti, idea del proprietario), controlla che non siano già provate e scrive le regole prima di ogni calcolo; tutte le idee
  con un perché forte che trova (non una o due: 22 novembre), nei giri delle 08:17 e delle 20:17 (12 dicembre: «almeno due volte al giorno») o quando la coda resta senza prove pronte. Non calcola e non giudica.
* **strategy-combiner** (il regista; modello medio; dal 30 dicembre): usa **insieme** le strategie già nel paper per guadagnare di più sullo stesso conto (quote, posizioni unite, leva, chi usare e quando), regole scritte prima, al massimo tre versioni per
  prova; quando una strategia nuova entra nel paper, ogni lunedì dopo gate2-reconciler e su richiesta. Non cambia né spegne strategie; il conto insieme entra accanto. Memoria `research/insieme/INDEX.md`; le azioni hanno il loro (`stock/insieme/`).
* **installer** (l'installatore; modello medio; dal 31 dicembre): esegue l'ordine d'installazione che la sessione principale ha scritto in `ops/installazioni/` dopo l'APPROVE di live-path-reviewer, e riporta l'esito. Non decide, non toglie, non riavvia; solo conti demo (`REGOLE_COMUNI.md` sezione 5c).
* **portfolio-allocator** (modello medio; prima dei soldi veri il più potente; dall'8 novembre): ogni lunedì dopo gate2-reconciler,
  e prima di ogni proposta di demo combinato o di soldi veri, dice quale strategia o miscela usare in produzione e con quale
  capitale, con regole scritte prima (`allocazione/REGOLE.md`, da far approvare al proprietario). Propone, non esegue.
* Dashboard, documentazione, raccolta dei dati e implementazione: la sessione principale. I subagent non si chiamano fra loro.

Flusso: idea con un perché forte (strategy-scout o sessione principale) → regole scritte prima (committate dalla sessione principale, riga nel registro) → strategy-researcher in modalità verifica (le ambiguità delle regole si chiudono e si ricommittano prima del calcolo; dal 12 novembre) → strategy-researcher → se
promettente, backtest-auditor → se PASS, paper (lo decide la sessione principale) → **strategy-combiner** (le strategie del paper insieme: regole, calcolo, revisione, conto «insieme» accanto alle altre) → ok del proprietario → demo → gate2-reconciler
ogni settimana → portfolio-allocator → ok del proprietario → soldi veri. Le strategie in corso: strategy-improver → (se una variante
passa il suo esame) backtest-auditor → paper accanto all'originale. Ogni modifica al percorso degli ordini: live-path-reviewer → ok del proprietario → riavvio. La sessione principale
aggiorna `research/INDEX.md` e `research/REGISTRO.md` dopo ogni gruppo di ricercatori.

## Regole dei token (per la sessione principale e per tutti i subagent)

* Si legge prima l'indice della propria cartella (`research/INDEX.md`, `audits/INDEX.md`, `reviews/INDEX.md`, `gate2/INDEX.md`) e
  poi solo i file che servono; mai «tutto all'inizio».
* File che non si leggono mai interi: `docs/andremo_live.md` (il diario: si scrive in coda, si legge con `tail` o `grep`),
  `research/REGISTRO.md` (`python3 -m research.src.registro --riepilogo`), `docs/backlog.md` e `docs/state.md` (`grep` sulla
  sezione), le risposte della macchina in `ops/results/` (`grep` sulle righe che servono). Mai: `research/data/`, `dashboard/node_modules`,
  `dashboard/.next`, gli archivi in `ops/results/archivio_*`, file binari e lockfile (le letture sono vietate in `.claude/settings.json`).
* Prima si cerca (Grep, Glob), poi si leggono solo le righe necessarie; un file non modificato non si rilegge.
* Dati di mercato, risultati e registri si guardano con script; le prove stampano a schermo al massimo 20 righe e scrivono il resto
  su file. Test: solo riepilogo e fallimenti (`-q`). Log del bot: solo errori, avvisi e righe del periodo in esame.
* Registri degli agenti: voci aperte e ultime 10 nel file principale, il resto in `ARCHIVE.md`; nessun file di memoria oltre le 300
  righe. Unica eccezione: i registri delle varianti in `research/trials/` non si troncano, non si archiviano e non si riassumono mai.
* Rapporto completo su file; alla sessione principale al massimo 30 righe, con i problemi Bloccanti e Alti e le domande aperte sempre
  testuali e completi.
* Il brief a un subagent contiene richiesta, vincoli, criteri di accettazione e percorsi dei file, mai contenuti che può leggere da
  solo; a backtest-auditor non si passano la motivazione né giudizi sul risultato.
* Modifiche mirate, mai riscritture intere; nelle risposte al proprietario niente file ristampati: esito, cosa è stato fatto, cosa
  serve da lui, dove sono i dettagli.
* `docs/SESSION_STATE.md` (compito in corso, decisioni, prossimi passi) si aggiorna a ogni tappa; a compito chiuso o con un contesto
  molto lungo si suggerisce al proprietario di compattare la conversazione.
* Ogni subagent nuovo segue queste regole; quando se ne crea uno, si adatta il suo file e si dice al proprietario cosa è cambiato.

## Regole che non si toccano, qualunque sia il risparmio di token

* La checklist di backtest-auditor si esegue sempre per intero; ogni modifica al percorso degli ordini passa da live-path-reviewer.
* Nessun PASS, APPROVE o test superato su ciò che non è stato eseguito davvero; nessuna compressione di problemi Bloccanti, Alti e
  domande aperte; nessuna lettura saltata quando serve per una decisione su limiti fissi, ordini, segreti o soldi veri.
* I registri delle prove e delle varianti non si troncano, non si archiviano e non si riassumono.
* Demo, soldi veri e ogni riavvio che tocca gli ordini richiedono l'ok esplicito del proprietario (il paper lo decide la sessione
  principale, 7 novembre).
* Nessuna strategia del paper o del demo si spegne, si sostituisce o si perde senza l'ok del proprietario (8 novembre).
* I segreti sono bloccati nel codice (`.claude/hooks/segreti.py` e le regole `deny` di `.claude/settings.json`); le modifiche ai limiti
  fissi (`bot/risk/hard_limits.py`, `circuit_breakers.py`, `kill_switch.py`) chiedono conferma (`ask`).
