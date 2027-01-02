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
lo stato su Firebase, la dashboard Next.js (Vercel) lo mostra. Che cosa gira oggi nel paper e sul demo è scritto in `docs/state.md` (lo legge la sessione principale). Il
vecchio sistema (gate, `bot/strategies/`, `backtesting/`) è fermo dal 13 ottobre 2026 (`ops/gate_fermo`). La ricerca segue i
programmi 5, 6 e 7 con il registro unico `research/REGISTRO.md`; da dove cominciare: `research/INDEX.md`.

## Le decisioni del proprietario in vigore (solo le regole; parole intere, strategie ed esiti in `docs/decisioni_del_proprietario.md`)
**Qui non si scrive mai quale strategia è nel paper, sul demo, scelta, migliore o tolta, né il numero di una prova**: questo file arriva da solo anche a chi cerca e a chi calcola (1° gennaio 2027). Che cosa gira oggi: `docs/state.md` e `docs/SESSION_STATE.md`. Una decisione nuova si scrive intera nel documento, qui solo la regola che resta.

**L'obiettivo**
* In guadagno **ogni mese quando si può, ogni anno sempre** (1° gennaio 2027), con qualunque tipo di strategia: in giornata, scalping, a settimana, a eventi, su nuove quotazioni. Il trading di ogni giorno non va mai lasciato indietro (23 ottobre).
* Servono strategie che guadagnano quando il mercato sale e strategie che guadagnano quando scende, ognuna per un motivo proprio (12 e 30 dicembre).

**La ricerca**
* Cercare e provare idee **non si chiede mai**, si fa sempre (18 ottobre, 22 novembre, 30 dicembre). Il proprietario si aspetta solo per spese, registrazioni a servizi esterni, demo, soldi veri, riavvi e spegnimenti, e quando fa una domanda (prima si risponde).
* Un registro solo, `research/REGISTRO.md`, con una coda sola: nessuna idea si perde, ognuna o si prova o si scrive perché no (20 ottobre). Nessuna si scarta con una stima: resta senza prova solo se il dato non esiste, scritto quale e quanto costa (7 dicembre).
* Le idee vengono da ogni fonte (studi, libri, forum, video, dati, inventate), da manuale e fuori dagli schemi, con un perché forte, in ordine di guadagno atteso: prima chi può rendere punti percentuali, poi i ritocchi dei costi e i rendimenti fissi. L'interesse sulla garanzia per ora non si propone (11 e 12 dicembre).
* Cercare il nuovo e migliorare ciò che è in corso vanno avanti insieme: strategy-scout nei giri delle 08:17 e delle 20:17, strategy-improver ogni giorno alle 08:17 con un passo vero (11 novembre, 12 e 30 dicembre).
* **Trovare, non indovinare** (2 gennaio): nessun limite di forma; accanto alle idee con un perché c'è sempre almeno una **ricerca nei dati** in corso, libera negli anni di ricerca e giudicata su anni che chi cerca non ha letto (`REGOLE_COMUNI.md` sezione 4). Prima le idee grandi; nessun esame in più di quello del proprietario.
* **L'ordine non si salta mai** (11 e 29 dicembre): 2021-2024 → esame e revisione → 2025-2026, una volta sola e con lo stesso codice → paper. Passato l'esame e avuto il PASS del revisore si apre in automatico, senza chiedere; i controlli in più informano e non bloccano (30 dicembre, `research/VAULT.md`).
* **L'esame, voto minimo** (29 e 31 dicembre): netto positivo, ogni anno in guadagno in tutte le aree, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie della strategia; le altre prove non contano (`research/programma6/ASTICELLA.md`, sezione 8). Se mancano uno o due criteri l'idea resta aperta e si chiede in dashboard, con un consiglio («non essere così severo», 8 novembre).
* Una strategia si giudica una volta, quando viene scelta; poi solo in avanti (23 novembre). Si giudica sul passato di Binance, il paper è una conferma (21 ottobre) e non si usa mai per scegliere. Nessuna attesa fissa di settimane (1° novembre).
* Nelle prove: commissione 0,05% a mercato e 0,02% con ordine limite; scarto di prezzo 0,01% su BTC, ETH e SOL, 0,02% sulle altre (7 novembre).
* **Le compagne** (15 dicembre): una strategia che perde in qualche anno va bene se, accanto a una base in corso con quote fisse scritte prima, batte la base da sola e la base con il 20% di Bitcoin, anche su un periodo diverso. Prima di ogni decisione il proprietario vede i risultati.
* **Chi scrive una strategia non la valuta, chi la valuta non la modifica** (7 novembre). Il revisore dice se un risultato è vero o falso e scrive «cosa regge» con lo stesso spazio dei problemi; spiegare da dove viene un guadagno non è un difetto; la checklist resta intera (16 dicembre).

**Paper, demo, soldi veri**
* Il **paper** lo decide la sessione principale; **demo, soldi veri e ogni riavvio che tocca gli ordini** li approva il proprietario (7 novembre).
* **Nessuna strategia in corso si spegne, si sostituisce o si perde senza il suo ok** (8 novembre, `tests/test_strategie_restano_accese.py`): una variante entra accanto, mai al posto. Leva e limiti di ciò che è in corso li cambia solo lui (7 dicembre); le eccezioni sugli anni in perdita anche (31 dicembre).
* **Niente conti demo nuovi** (27 dicembre): ogni strategia nuova entra in un conto paper da 1.000 USDT con lo stesso codice dei demo e prezzi, monete e funding del mercato vero (`bot/portafoglio/paper_come_demo.py`). I demo servono solo a provare gli ordini, fuori dalla classifica (31 dicembre).
* Fra il paper e la scelta del capitale c'è **strategy-combiner**, che usa le strategie del paper tutte insieme (30 dicembre, `REGOLE_COMUNI.md` sezione 4b).
* **Il conto vero è spento e lo resta finché non lo dice lui** (25 dicembre): nessuna data, nessuna strategia scelta. Prima servono le revisioni, la versione del codice approvata da lui e la sua richiesta esplicita. Strategia e leva le sceglie lui; sotto i 500 USDT una strategia sola (9 novembre).
* Quando partirà (6-7 novembre; 3, 12 e 13 dicembre; 2 gennaio): i cinque semafori di `docs/soglie_soldi_veri.md`, approvati da lui, devono essere verdi; usa tutto il saldo USDT dei future letto da Binance, senza tetto e **senza regole sul valore di partenza** (con 1.000, 2.000 o 10.000 il bot fa le stesse cose); parte vuoto e compra alla prima decisione, senza copiare il paper a metà strada; versamenti e prelievi entrano senza chiudere niente; dopo uno stop riparte da solo il lunedì dopo; una decisione bloccata si esegue appena si può, mai saltata.

**Dashboard e aree**
* In dashboard **un conto solo per strategia**, con lo storico e gli importi di partenza di sempre: un cambio non li nasconde e non li azzera mai (29 dicembre). Ogni sezione ha il suo contenuto, senza ripetizioni (30 dicembre). Un ramo solo, anche per la dashboard (31 dicembre).
* Ogni domanda per lui va anche in `domande/crypto.json` (30 dicembre, `domande/README.md`); i numeri e il confronto gli arrivano ogni lunedì (1° novembre).
* Crypto, azioni e forex seguono gli stessi processi, agenti e modi di lavorare; cambiano solo chi cerca e chi calcola (31 dicembre, 1° gennaio; `REGOLE_COMUNI.md` sezioni 5 e 5b). Incarichi fissi in `research/INCARICHI.md`, controllo ogni lunedì con `python3 -m scripts.parita_aree`. Le aree restano separate (`AREE.md`).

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
* come e perché una strategia perde (entrata, uscita, stop, spese);
* quali idee reggono dopo l'esame, e quali no.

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

* **strategy-researcher** (modello medio; il più potente per la ricerca nei dati): esegue UNA prova del registro, con le regole già scritte e committate, o cerca nei dati dentro un terreno scritto prima; più istanze in
  parallelo su prove diverse (al massimo 3 insieme).
* **backtest-auditor** (modello più potente): controlla ogni prova promettente prima di proporre paper, demo o soldi veri e dice con lo stesso peso cosa regge e cosa no (16 dicembre); verdetto PASS / FAIL / INCONCLUSIVE.
* **gate2-reconciler** (modello medio; prima dei soldi veri si chiama con il modello più potente): confronta ogni settimana paper e
  demo con la ricerca sugli stessi giorni, e sempre prima dei soldi veri.
* **live-path-reviewer** (modello più potente): rivede ogni modifica al percorso degli ordini (`bot/execution/`, `bot/risk/`, `bot/portafoglio/`,
  `bot/config.py`, `bot/main.py`, `firebase/`, il futuro conto vero) prima del commit e del riavvio.
* **strategy-improver** (modello medio; dall'8 novembre): migliora le strategie in corso secondo i piani della sua area (`REGOLE_COMUNI.md` sezione 5b); una variante entra accanto all'originale, mai al suo posto. La sessione principale lo chiama
  nel giro delle 4 ore quando c'è un passo vero da fare, non per scrivere «niente di nuovo».
* **strategy-scout** (modello più potente dal 2 gennaio; dall'11 novembre): cerca idee nuove con un perché forte (dato mai usato, studio serio, fatto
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
  poi solo i file che servono; mai «tutto all'inizio». Chi cerca e chi calcola no: leggono solo i file nominati nel loro.
* File che non si leggono mai interi: `docs/andremo_live.md` (il diario: si scrive in coda, si legge con `tail` o `grep`),
  `research/REGISTRO.md` (la sessione principale con `--riepilogo`; chi cerca e chi calcola solo con `--doppioni <parola>`), `docs/backlog.md` e `docs/state.md` (`grep` sulla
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
