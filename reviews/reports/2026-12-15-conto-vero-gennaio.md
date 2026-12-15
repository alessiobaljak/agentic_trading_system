# Conto vero per gennaio: settimana mai saltata, prelievo subito, memoria che non si perde (15 dicembre 2026)

Revisore: live-path-reviewer, area crypto. Rapporto non committato (lo committa la sessione principale, se vuole). Dettaglio di chi ha
scritto il codice: `reviews/in_attesa/2026-12-15-conto-vero-gennaio.md`. Revisioni di prima: `2026-12-12-conto-vero-ripartenza-e-mancanti.md`
e `-2.md`.

### Riepilogo e verdetto

**APPROVE per il commit** (non per l'accensione del conto vero). Nessun Bloccante e nessun Alto introdotto dalla modifica. Il conto vero
resta spento: `DRY_RUN` vero, nessun interruttore.

Le tre decisioni del proprietario sono nel codice e fanno quello che dicono nei casi normali:
- la settimana non si salta: tolto un blocco, la decisione non ancora eseguita parte subito, una volta sola (provato anche con le mie
  mutazioni);
- un prelievo letto nei movimenti vale subito, senza chiudere niente, e lo stop guarda subito il valore nuovo (prima, fino al lunedì,
  guardava un valore più alto del vero: era C283);
- il file di stato perso si riprende dalla memoria del processo o dalla copia su Firebase; senza copia niente si chiude e lo stop resta
  attivo.

Ho trovato sei Medi nuovi (C361-C366), quattro Bassi nuovi (C367-C370) e un **Alto che c'era già prima** (C360, non introdotto qui: con
il disco pieno lo stop e il pulsante non chiudono niente). L'Alto C360 non ferma questo commit, ma va corretto prima dell'accensione,
come il 54 (ii).

Test eseguiti da me (nessuno saltato):
- `python3 -m pytest tests/ -q`: **3248 passed in 187,91 s**, nessun fallimento.
- I quattro file del conto vero e del demo: **279 passed in 9,27 s**.
- Limiti fissi e avvio (`test_risk.py`, `test_sizing.py`, `test_sicurezza_avvio.py`, `test_kill_switch_levels.py` e il test di guardia
  `test_i_limiti_del_conto_vero_sono_fissati`): **47 passed**.
- `python3 -m pytest research/src/tests -q`: **3142 passed, 9 skipped in 482,54 s**, nessun fallimento.
- Mutazioni a mano su una copia (`git worktree`, file rimesso uguale: md5 38556db9): **10 prese su 12**; vive N1 e N3 (C369).
- Sonde nuove G1-G9 e G2b (`/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/gen/sonde_gen.py`):
  otto mostrano un comportamento da correggere o da decidere (G8 è preesistente), una (G4) mostra che la copia falsa non toglie lo stop.

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, HEAD `38f998c`. Modifica non committata (md5 di `git diff` b8733593).
- File toccati, impronte md5 da HEAD al working tree:
  - `bot/portafoglio/conto_vero.py`: 413906ff → 38556db9 (1.674 righe);
  - `tests/test_conto_vero.py` → 2172fc80; `tests/test_conto_vero_f5.py` → 4afd2105; `tests/test_conto_vero_g1.py` → ac835069.
- Invariati (controllato con `git diff --quiet HEAD`): `bot/risk/`, `bot/main.py` 6448c1a2, `bot/config.py`, `firebase/`, `dashboard/`,
  `bot/portafoglio/demo_binance.py` 90723b3a.
- Nota sul commit di prima `55526a4` (ripartenza da sola, approvata il 12 dicembre): il `conto_vero.py` committato (413906ff) è uguale
  alla patch approvata (55046cf2) salvo il testo dell'avviso dello stop (`:889-890` di allora: «premi «Chiudi tutto»» al posto di
  «premi «Tieni fermo» nella dashboard entro la mezzanotte UTC»); demo e test uguali. Solo testo: va bene, il pulsante da fermo tiene
  fermo (C350).
- Invarianti coinvolti: stop sul conto (riferimento dopo prelievi e versamenti), pavimento del 65%, ripartenza dopo lo stop, partenza
  alla decisione, stato perso (problemi 57, 59, 66, 70), capitale della fase.

### Checklist A–F

**A. Limiti fissi e interruttori**
- Valori di `bot/risk/hard_limits.py` invariati: OK (file non toccato; test dei limiti 47 passed).
- Nessun limite spostato in configurazione o Firebase: OK. Costanti nuove nel codice `RAMO_COPIA`, `ATTESA_DOPO_LA_COPIA_S = 300`
  (`conto_vero.py:198-199`), fissate dal test di guardia (`tests/test_conto_vero.py:188-189`). La copia su Firebase non contiene
  limiti: leva, stop, pavimento, pesi restano costanti del codice (`conto_vero.py:159-179`).
- Parametri della dashboard (`user_risk_settings`): NON APPLICABILE (non toccati; restano i problemi del primo avvio).
- Limiti del conto vero come costanti, fuori da `hard_limits.py`: OK come prima (`conto_vero.py:159-179`, test `:170-200`).
- Pulsante che chiude tutto senza Firebase (file `ops/conto_vero_chiudi_tutto`): OK nei casi normali; **PROBLEMA** C363: con lo stato
  perso, la ripresa gira prima del pulsante (`demo_binance.py:1187-1188`, `conto_vero.py:665`) e se solleva (riga USDT mancante, copia
  malformata) il pulsante non viene mai letto (sonda G6). **PROBLEMA preesistente** C360: con il disco pieno il pulsante non chiude.

**B. Ordini**
- Passi, prezzi, valore minimo dai filtri veri: OK, invariati.
- Identificativo univoco e riusato: OK, invariato.
- «Solo riduzione» nelle chiusure e riduzioni: OK. Dopo un prelievo la decisione dopo riduce con «solo riduzione»
  (`tests/test_conto_vero.py:479-482`, `tests/test_conto_vero_g1.py:209-212`).
- Prezzo che attiva gli stop: NON APPLICABILE (nessuno stop per posizione: la protezione è lo stop sul conto, decisione già presa).
- Leva e margine espliciti: OK, invariati.
- Protezione delle posizioni: stop sul conto e pulsante esistono e funzionano nei test (`test_9_senza_copia_..._stop_resta`,
  `test_dopo_il_prelievo_lo_stop_guarda_subito_il_valore_nuovo`). **PROBLEMI** C361 (dopo un prelievo di tutto il saldo lo stop va in
  errore a ogni giro), C362 (il massimo di prima del prelievo torna da Firebase al riavvio), C366 (il resto a mercato da una copia
  vecchia o falsa senza i limiti dei pesi).

**C. Stato e resilienza**
- Stato di Binance che prevale: OK per il saldo (il capitale non supera mai il saldo: copia con il saldo sotto → attesa di 5 minuti e
  poi la regola del prelievo, `conto_vero.py:812-821`, `:973-994`); **PROBLEMA** C366 per gli obiettivi e gli ordini della copia, che non
  si confrontano con Binance.
- Flussi in tempo reale: NON APPLICABILE.
- Candele chiuse: NON APPLICABILE (decisione del paper di F5, invariata).
- Errori delle interfacce: OK, invariati (429 e 418 come prima).
- Firebase che fallisce non blocca il rischio né le chiusure: **PROBLEMA** C364 (la copia è una chiamata in più prima delle chiusure
  dello stop, fino a 120 s con Firebase lento); C362 (una sola scrittura persa del massimo basta per il problema al riavvio). Una
  scrittura della copia che fallisce non ferma niente: OK (`conto_vero.py:736-740`, test `test_9_la_copia_...`).
- Orologio: NON APPLICABILE (nessun cambio).

**D. Separazione fra paper, demo e conto vero**: OK, invariata. `ClienteVero` solo `fapi.binance.com`, `DRY_RUN` non toccato, il demo
non cambia (md5 uguale).

**E. Segreti e sicurezza**
- Nessuna chiave nel codice, nei log o nella copia: OK (lo stato non contiene chiavi; la copia è lo stato del file).
- Chi può leggere la copia: le regole nel repository danno la lettura della radice solo al proprietario (`firebase/database.rules.json:3`);
  la dashboard non ascolta la radice di `/conto_vero` (`dashboard/app/lib/strategie.ts:245-268`, `dettagli.ts:100-113`); la fotografia
  dello stato legge rami singoli (`scripts/state_snapshot.py:807-923`): OK. Regole pubblicate: da confermare con Alessio (come sempre).
- Chi può scrivere la copia: chi ha la chiave di amministratore (bot, agente della macchina, lavori di GitHub): **PROBLEMA** C366, strada
  nuova sotto il 54 (ii) già aperto.
- Permessi delle chiavi di Binance: da confermare con Alessio (invariato).

**F. Test**: OK. 3248 passed; nuovi test per le tre decisioni; 17 test riscritti, controllati uno per uno: nessuna asserzione di
sicurezza tolta senza sostituto (le chiusure intere dopo un prelievo sono diventate «niente chiuso», come deciso). Buchi: C369.

### Problemi

**C360 — Alto, preesistente (non introdotto da questa modifica; per l'accensione, non ferma il commit).** `demo_binance.py:1124-1127`
(`chiudi_tutto` salva lo stato su file **prima** delle chiusure) con `demo_binance.py:1050-1054` (`salva` scrive il file temporaneo e
solleva su errore). Scenario: il disco della macchina si riempie (log, dati della ricerca). Il conto scende sotto lo stop: `chiudi_tutto`
scrive il fermo su Firebase, poi `salva` solleva «No space left on device», l'errore risale a `_giro` come «errore nelle protezioni»,
nessuna chiusura parte. Al giro dopo lo stato sul file è quello di prima (senza fermo): di nuovo lo stop, di nuovo l'errore, per tutto
il tempo in cui il disco è pieno. Vale anche per il pulsante (dashboard e file) e per il demo. Resta solo la liquidazione di Binance.
Sonda G8: tre giri con il conto a −40%, **zero chiusure**. Correzione suggerita: in `chiudi_tutto` (e nei salvataggi di `_da_fermo`
prima delle chiusure) un errore di `salva` non deve fermare le chiusure: si scrive nel log e in un allarme (il fermo è già su Firebase e
in memoria), si chiude lo stesso e si riprova il salvataggio dopo; test con `Path.write_text` che solleva sul file `.tmp`.

**C361 — Medio (introdotto).** `conto_vero.py:1011-1016` (`_applica_prelievo`: capitale, massimo e capitale di partenza a zero se si
preleva tutto), `:1425-1426` (capitale zero = motivo duro), `demo_binance.py:313-314` (`motivo_dello_stop` divide per il massimo).
Scenario: il conto è fermo e vuoto (pulsante, o stop), il proprietario preleva tutto il saldo. Il prelievo vale subito: capitale 0,
massimo 0, capitale di partenza 0. Poi versa di nuovo 1.000 e dà «riparti» (o, dopo uno stop, il conto riparte da solo: con il capitale
di partenza a zero il pavimento non conta, `demo_binance.py:1520-1527`). Da lì: a ogni giro lo stop vede valore 0 ≤ livello 0, prova a
scrivere il motivo e cade con «float division by zero»: errore nelle protezioni ogni minuto, allarme «errori ripetuti»; e il capitale 0
è un motivo duro che blocca anche la fase nuova: il conto non compra mai più, il versamento non entra mai. Sonde G2 (con il «riparti»: dopo due lunedì zero ordini e
l'errore a ogni giro) e G2b (dopo uno stop: il giorno dopo riparte da solo e va in errore a ogni giro). In HEAD lo stesso prelievo segnava la fase nuova e al versamento si ripartiva dal saldo. Correzione
suggerita: un prelievo che lascia il capitale a zero (o sotto la tolleranza) segue la regola della fase nuova («prelievo» con
`sotto_il_minimo` e il capitale della fase che resta positivo, o la fase vuota come alla prima accensione), mai capitale 0; in più
`motivo_dello_stop` senza divisione per zero; test con il prelievo di tutto e il versamento dopo.

**C362 — Medio (introdotto; lo stesso schema c'era in `_porta_avanti_lo_stop`).** `conto_vero.py:1014-1017` (il massimo abbassato si
scrive su Firebase una volta, con la stessa serie, e `_massimo_scritto` si aggiorna anche se la scrittura non arriva) con
`demo_binance.py:1072-1090` (`_unisci_massimo` al riavvio prende il più alto fra file e Firebase della stessa serie). Scenario: conto
a 1.000, prelievo di 300 mentre Firebase perde quella scrittura. Nel file il massimo è 700, su Firebase resta 1.000. Al primo riavvio
(un aggiornamento approvato, un crollo del processo) torna il massimo di 1.000 e lo stop è a 650: con il conto a 640 (−8,6% dal valore
dopo il prelievo) lo stop chiude tutto. Sonda G9: «massimo dello stop ripreso da Firebase: 1,000.00 (nel file: 700.0)», poi «stop sul
conto: −36,0% dal massimo». È contro «un prelievo non chiude niente». Correzione suggerita: dopo un prelievo (e nella fase nuova di
`_porta_avanti_lo_stop`) aprire una serie nuova del massimo (`massimo_dal` = adesso) così il valore vecchio di Firebase non torna, oppure
riscrivere il massimo finché la scrittura non arriva; test con la scrittura del massimo persa e un riavvio.

**C363 — Medio (introdotto).** `conto_vero.py:665` (la ripresa dello stato gira in `conto_ridotto`, prima di `protezioni`), `:857-862`
(`_stato_ricostruito` solleva se la riga USDT del saldo manca o è zero), `:804`, `:819` (numeri della copia letti con `float` senza
controllo). Scenario: file di stato perso; la ricostruzione solleva a ogni giro (riga USDT mancante nella risposta di Binance, o una
copia con `ora` o `capitale` non numerici). Ogni giro finisce in «errore nelle protezioni» prima del pulsante e dello stop: con le
posizioni aperte, il pulsante (anche quello a file) e lo stop non girano finché la causa resta. Prima della modifica lo stato perso
diventava un fermo senza chiamate e le chiusure partivano. Sonda G6: pulsante premuto, quattro giri, nessun fermo e nessuna chiusura.
Correzione suggerita: la ripresa in un `try`; se fallisce si torna al fermo dello stato perso di prima (problema 57: fermo, chiusure,
«riparti»), che non ha bisogno né di Binance né della copia; test con la copia malformata e con la riga USDT mancante.

**C364 — Medio (introdotto).** `conto_vero.py:723-740` (`salva` scrive la copia a ogni salvataggio che cambia lo stato) con
`demo_binance.py:1124-1133` (`chiudi_tutto` salva prima delle chiusure). Scenario: Firebase lento ma non fermo (ogni chiamata può durare
fino a 120 s, mappa sezione 2). Quando scatta lo stop, prima del primo ordine di chiusura ci sono ora quattro chiamate a Firebase invece
di tre (sonda G3: `conto_vero_riparti`, `conto_vero_riparti_conferma`, `fermo`, `stato_copia`): fino a due minuti in più prima di
chiudere. In più la copia si riscrive circa ogni minuto (l'ora dell'ultimo controllo dello stop cambia a ogni lettura) e a ogni
salvataggio del giro. Correzione suggerita: in `salva` solo la memoria del processo; la copia su Firebase una volta per giro, alla fine
di `tick` (dopo le chiusure), finché non arriva.

**C365 — Medio (introdotto; da decidere con Alessio).** `conto_vero.py:1014` e `:1018` (il massimo e il capitale di partenza scendono
del prelevato, quindi lo stop a −35% scende di 0,65 volte il prelevato mentre il valore scende di tutto il prelevato). Scenario: il conto
è salito a 1.300 e sceso a 900 (stop a 845). Il proprietario preleva 200 (Binance lo permette: il margine iniziale delle posizioni è
circa 600). Valore 700, massimo 1.100, stop a 715: lo stop scatta e chiude tutto. Sonda G1: «stop sul conto: −36,4% dal massimo», due
chiusure. In generale un prelievo chiude tutto quando supera (valore − 65% del massimo) / 0,35: con il conto al 30% sotto il massimo
basta il 14% del massimo. È la lettura letterale di «abbassa il riferimento dello stop della stessa cifra», ma è contro «un prelievo non
chiude niente, così il prelievo non sembra una perdita». In HEAD ogni prelievo chiudeva tutto al lunedì dopo: la modifica chiude in molti
meno casi. Correzione suggerita: nessuna nel codice finché Alessio non sceglie (decisione 1 qui sotto); intanto un test che fissi il
comportamento scelto e un avviso nel log quando un prelievo porta il valore vicino allo stop.

**C366 — Medio (introdotto; strada nuova sotto il 54 parte ii).** `conto_vero.py:789-828` (la copia su Firebase si usa intera: `ordini`,
`obiettivi`, `fermo`, `ultimo_giorno`, `conto_ridotto`), con `demo_binance.py:2020-2060` (`chiudi_ordini`: il resto a mercato è
obiettivo − posizione vera, senza ricontrollare i limiti dei pesi). Scenario: il file di stato si perde e il bot riparte (memoria vuota).
Chi ha la chiave di amministratore di Firebase (bot, agente della macchina, lavori di GitHub, finché non avranno la chiave di sola
lettura della decisione 1 del 13 dicembre) ha scritto una copia con `ordini` piazzati un'ora prima e `obiettivi` grandi: al giro dopo il
resto a mercato manda quegli ordini, fino al margine che Binance concede (leva 5). O una copia senza il fermo del pulsante insieme a un
`/conto_vero/fermo` cancellato: il conto riparte. Lo stesso, più in piccolo, con una copia solo vecchia (scritture fallite per giorni):
ordini verso obiettivi vecchi. Buona notizia, sonda G4: una copia falsa con massimo 10 non toglie lo stop, perché il primo controllo alza
il massimo al valore di adesso (lo stop resta −35% dal valore alla ripresa). Correzione suggerita: alla ripresa dalla copia di Firebase
(non dalla memoria) togliere `ordini` e annullare gli ordini aperti su Binance, ricalcolare gli obiettivi solo con un ribilancio vero
(o controllarli con `pesi_fuori_dai_limiti` sul capitale della copia), e chiudere la strada con la decisione 1 (chiave di sola lettura).

**C367 — Basso.** `conto_vero.py:879` (`_stato_ricostruito` apre una serie nuova del massimo con il saldo e la scrive su Firebase).
Scenario: file e copia persi, ma `/conto_vero/massimo` c'è ancora (1.300). La ricostruzione lo sostituisce con il saldo (900): lo stop
scende da 845 a 585. Sonda G5. È quello che il proprietario ha chiesto («il saldo di Binance come nuovo massimo»), ma il massimo di
Firebase sopravvissuto è più prudente. Correzione suggerita: massimo = il più alto fra il saldo e `/conto_vero/massimo` se si legge.

**C368 — Basso.** `conto_vero.py:806-828` e `:777` (ripresa dalla copia o dalla memoria con un fermo: `/conto_vero/fermo` non si
riscrive). Scenario: la copia ha un fermo ma su Firebase il fermo è vuoto (cancellato da un «riparti» dopo che la copia non è arrivata):
il conto riprende fermo e la dashboard, che legge `/conto_vero/fermo`, non mostra il «riparti». Lo stesso con la memoria, che non si
aggiorna quando lo stato non ha né accensione né fermo (`:730-733`, dopo un «riparti» di uno stato perso senza `acceso_dal`).
Correzione suggerita: dopo ogni ripresa con un fermo, riscriverlo su Firebase (come `_fermo_da_riscrivere`).

**C369 — Basso (test).** Mutazioni vive: N1 (`conto_vero.py:766-767`, uno stato senza accensione trattato come perso: nessun test
fallisce) e N3 (`:781`, la copia usata con una sola delle due letture vere, la copia o il fermo: nessun test fallisce; con il codice
giusto `and` va bene). Mancano anche i test di C361, C362, C365.

**C370 — Basso.** `conto_vero.py:795-802`: file illeggibile e Firebase senza nessuna traccia (database cancellato o sbagliato) con le
posizioni aperte: vale la prima accensione (niente stop prima dell'accensione, `:956-961`; allarme «conto non vuoto»). Prima tutto si
chiudeva. Servono due perdite insieme. Da tenere nella lista dell'accensione, con il 70.

Dubbi di chi ha scritto, punto per punto: 1 e 2 chiusi dalla sessione (2 confermato dalla sessione, non dal proprietario: vedi
decisione 1); 3 è C365 e la decisione 1; 4 va bene (il capitale della fase cambia significato, i controlli del minimo lo usano giusto);
5 è la decisione 2 (sonda G7); 6 è il problema 56 di prima, invariato (decisione 4); 7 coerente con la regola (decisione 3); 8 accettabile
(tre perdite insieme); 9 è il 70, invariato; 10 è C366; 11 controllato (nessuno ascolta la copia; la regola della radice basta); 12 per la
sessione principale (testi e documenti, C281, C353, backlog P41).

Per il backlog (lo aggiorna la sessione principale): C361-C370; C360 nella lista dell'accensione come Alto.

### Invarianti modificati

- **Partenza dopo un blocco** (cambiato): tolto un blocco dopo l'accensione (versione, Firebase, Binance, dati mancanti, spento e
  riacceso), la decisione non ancora eseguita si esegue subito, in qualunque giorno (`conto_vero.py:1506-1525`); prima si aspettava la
  decisione dopo. Tolto il motivo duro con un motivo della fase rimasto, la fase nuova parte anche a metà settimana (`:1498-1501`). La
  prima accensione e il «riparti» del proprietario restano come prima.
- **Ripartenza da sola dopo lo stop** (cambiato, C354 chiuso): compra la prima decisione con data dopo il giorno dello stop anche se la
  ripartenza arriva tardi (`:1042`, `:1083`).
- **Prelievo** (cambiato): vale subito, senza chiudere; capitale = saldo; massimo dello stop e capitale di partenza meno il prelevato
  (`:973-1031`); prima fermava gli ordini e al lunedì chiudeva tutto, con massimo e capitale di partenza in proporzione.
- **Versamento** (cambiato): al lunedì, massimo e capitale di partenza più il versato (`:1255-1257`), non più in proporzione.
- **Stato perso** (cambiato): copia su Firebase `/conto_vero/stato_copia` a ogni salvataggio dopo l'accensione (`:723-740`); ripresa
  dalla memoria, dalla copia, o ricostruzione senza chiusure con lo stop sul saldo (`:753-888`); prima fermo e chiusure. Nuovo blocco di
  5 minuti dopo una copia con il saldo sotto (`:1356-1359`).
- Limiti fissi, leva, stop del 35%, pavimento del 65%, pesi 3,0 e 0,90, capitale minimo 500: **invariati**.

### Decisioni per Alessio

1. **Il prelievo vicino allo stop (C365).** Oggi: il massimo dello stop scende della cifra prelevata; lo stop (−35% da lì) scende di
   circa due terzi della cifra. Esempio: massimo 1.300, conto a 900, prelievo di 200 → lo stop scatta e chiude tutto. Due scelte:
   (a) restare così (più prudente: dopo un prelievo lo stop è più vicino, e le posizioni restano grandi fino al lunedì); (b) abbassare
   lo stop stesso di tutta la cifra (un prelievo non chiude mai, ma lo stop si allarga: nell'esempio da 845 a 645 con il conto a 700).
   Proposta del revisore: (a), dicendoglielo in chiaro. La sessione ha confermato per lui il pavimento (dubbio 2): serve il suo ok.
2. **Spento e riacceso a metà settimana (sonda G7).** Riaccendere il giovedì esegue subito la decisione del lunedì non eseguita, anche
   se il conto non ha mai comprato (spento prima del primo lunedì): un acquisto a metà settimana, contro la regola del 7 novembre
   («parte vuoto e compra alla mezzanotte»). Va bene, o lo spegnimento suo vale come «fermo» (si aspetta il lunedì dopo)?
3. Lo stop di domenica con la ripartenza bloccata fino a giovedì compra il giovedì la decisione del lunedì (dubbio 7): ok?
4. Un ribilancio interrotto da un blocco conta come eseguito (problema 56): una settimana eseguita a metà. Ok o si completa?
5. Restano: 54 (ii) con la decisione 1 del 13 dicembre (chiave di sola lettura per i lavori di GitHub), il punto 5 della sua lista
   (chiusura rifiutata sotto il minimo) da confermare, permessi delle chiavi di Binance, regole di Firebase pubblicate.

### Domande aperte

1. Il punto 2 dei dubbi («il pavimento scende del prelevato») l'ha confermato la sessione principale il 15 dicembre, non il proprietario:
   la regola scritta da lui dice «il riferimento dello stop», non il pavimento. Va chiesto a lui insieme alla decisione 1?
2. Per C360 (disco pieno): la macchina ha un controllo dello spazio su disco con avviso? Nel repository non l'ho trovato; se c'è, in quale
   file?
3. Per C360 vale anche per il demo di adesso (soldi finti): correggere prima del prossimo riavvio approvato, insieme al conto vero?
