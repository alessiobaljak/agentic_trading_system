# Revisione: canali per area dell'agente della macchina, secondo giro (11 dic 2026)

## Riepilogo e verdetto

**REQUEST CHANGES**, per un solo problema Alto: **C342**. La lista bianca delle crypto committata come **collegamento simbolico**
vale ancora. Un commit che non tocca `scripts/` fa quindi girare un suo programma come root, con le chiavi del conto vero
nell'ambiente (sonda R03h, git vero). È lo stesso scenario di C332, che la correzione dichiarava chiuso. La correzione è di poche righe.

Le altre correzioni funzionano, provate con git vero. C330 è chiuso: richieste e cartelle collegate non fanno più uscire niente
(R01, R01b, R02, R16, R17). C331 è chiuso nel codice: comandi delle aree con `runuser` e un ambiente senza chiavi (R10). C334 è chiuso:
un errore delle azioni non ferma più le crypto, e il battito si scrive anche con `ops/aree` file (R02b, R04, R05, R06). Sono chiusi
anche C335, C337 e C338. Il canale delle crypto, con la sua lista, dà le stesse risposte e lo stesso commit del codice di oggi (R09).
Su ogni caso provato la patch è **migliore o uguale** al codice che gira oggi. Anche R03h riesce col codice di oggi, che in più cade
col semplice `-f ops/allowlist`. Committarla com'è non peggiora niente. L'approvazione però arriva con C342 chiuso e, prima di
scrivere la lista delle azioni sulla macchina, con C346 sistemato.

Nuovi:
- C342: Alto.
- C343 (agente non root, utente separato saltato): Medio.
- C344 (battito collegato: root riscrive un file della macchina): Medio, preesistente.
- C346 (l'utente separato legge i file del repository dalla cartella di lavoro): Medio.
- C347 (risposte spostate: tutte le richieste vecchie rieseguite, 59 riavvii del bot): Medio, preesistente.
- C345 (`root` accettato come utente dell'area): Basso.

Restano in parte:
- C333, Medio: il codice 128 di git fa ancora valere la lista (R03y).
- C336, C340 e C341: Bassi.

Test: `python3 -m pytest tests/test_ops_agent.py tests/test_hook_aree.py -q` → **180 passed** in 1,9 s. La suite intera non l'ho
rilanciata: la sessione principale dice 3204 passed. Mutazioni sulle protezioni nuove: 9 su 13 prese dai test, 4 no (C340).

## Oggetto

- Branch `claude/brave-albattani-1b12fv`, HEAD `5b121ec`. Modifica **non committata** nel working tree, uguale alla patch
  `reviews/in_attesa/2026-12-11-canali-per-area.patch` (md5 a50a0045; confrontata riga per riga, a parte le righe `index`).
- File di partenza invariati dal primo giro: blob in HEAD `1ee8bba` (`ops_agent.py`), `c00a4e0` (`.gitignore`), `d333238`
  (`test_ops_agent.py`).
- File toccati e impronte dopo la patch:
  - `scripts/ops_agent.py`: 1eb6506d, 750 righe.
  - `tests/test_ops_agent.py`: 03287c1d, 640 righe.
  - `.gitignore`: cd538211.
- Invarianti coinvolti: nessuno del percorso degli ordini (limiti fissi, demo, conto vero e Firebase invariati). Toccate le
  proprietà del canale `ops/`, la protezione dei segreti nelle risposte e l'arrivo dei file di comando del demo
  (`ops/demo_binance_chiudi_tutto`).
- Righe citate: del file dopo la patch.

## Stato dei problemi del primo giro

| Problema | Esito | Evidenza |
|---|---|---|
| C330 collegamenti simbolici | **chiuso** | Cartelle: `_cartella_sicura` `:269-281`, controlla ogni pezzo fino a `ops/` compresa; usata in `pending` `:287-294`, `canali` `:321`, `:329`, `elabora` `:657`, `push_pending` `:603-606`. Richieste: `leggi_richiesta` `:298-314` (`O_NOFOLLOW`, solo file normali, 4096 byte). Oscuramento: `render` `:258`, `:260`. Sonde: R01, R01b, R02, R02b, R16, R17. Resta la scrittura attraverso un collegamento del battito (C344, preesistente, non di C330). |
| C331 comandi delle aree come root con le chiavi | **chiuso nel codice** | Senza `utente.<area>` il comando si rifiuta (`:668-670`). Da root passa da `runuser -u <utente>` (`:671-672`), con l'ambiente ridotto (`_ambiente_area` `:365-379`, `run` `:233-239`, `:674`). R10: `id -un` = `nobody`, nessuna chiave nell'ambiente. Restano sulla macchina C346 e, nel codice, C343 e C345. |
| C332 lista committata | **aperto** | Il `-f ops/allowlist` con un file normale è rifiutato (`carica_lista` `:344-348`, R03). La stessa lista committata come **collegamento** vale e fa eseguire il comando del commit (C342, R03h, R03s). La cancellazione della lista di Alessio dopo un commit (S15b) resta per le crypto. |
| C333 git che non risponde | **in parte** | 124 e 127 saltano il canale senza rispondere (`:349-350`, `elabora` `:649-651`; test `:611-618`). Il 128 (indice rovinato) e i codici negativi (processo ucciso) contano ancora come «non tracciata»: R03y, con git vero, esegue il comando di una lista tracciata; R18 lo fa con -9. |
| C334 un'area ferma tutti | **chiuso** | Battito anche con `ops/aree` file (`canali` `:321`, R04). Ogni canale in un suo `try` (`:735-740`). Lettura delle richieste senza eccezioni (`:298-314`, R05). Il canale rotto si salta da solo (R06). Riserva in `main` `:712-716`. |
| C335 liste lasciate in `ops/` | **chiuso** | Le liste delle aree stanno in `OPS_ETC` (`:55`, `:330`). Un `ops/allowlist.save` non vale più (R08). I nomi con punto o tilde non sono aree (R07). |
| C336 nomi d'area | **in parte** | `fullmatch` a `:50`, `:329`, `:606`: `stock\n` non passa più (R07). I nomi scartati e `ops/aree/crypto` restano ignorati senza una riga nel giornale (`:327-330`). Basso. |
| C337 percorso nel rifiuto | **chiuso** | Il rifiuto senza lista non contiene percorsi (`:340-341`, R09b). Il testo è diverso dal codice di oggi, ma nessun file del repository lo legge (cercato). |
| C338 risposte senza `requests` | **chiuso** | `push_pending` `:602-609` elenca ogni `ops/aree/*/results` che esiste (R15). |
| C339 `riconcilia` | backlog | Decisione 4 del proprietario; non riesaminato. |
| C340 test | **in parte** | Nuovi: un test con git vero (`:600-608`), collegamenti (`:564-585`), dimensione, oscuramento, git muto, spedizione. Mancano i casi del paragrafo C340 sotto. |
| C341 testi | **aperto** | Vedi sotto. |

## Checklist A-F

### A. Limiti fissi e interruttori
- Limiti fissi (`bot/risk/hard_limits.py`): **OK**. La modifica tocca solo `scripts/ops_agent.py`, `tests/test_ops_agent.py` e `.gitignore`.
- Limiti spostati in configurazione o Firebase: **NON APPLICABILE**.
- Parametri della dashboard: **NON APPLICABILE**.
- Limiti propri di G1 sul demo: **NON APPLICABILE**.
- Pulsante che chiude tutto senza Firebase: **OK**. Il file `ops/demo_binance_chiudi_tutto` arriva con `fetch` e `merge --ff-only`
  (`:706-710`), prima di ogni codice nuovo. Il canale delle crypto non può più essere fermato da un'altra area (R02b, R04, R05, R06).

### B. Ordini
- Tutti i punti: **NON APPLICABILE**. L'agente non manda ordini.

### C. Stato e resilienza
- Ricostruzione da Binance, flussi, candele chiuse: **NON APPLICABILE**.
- Errori: **OK** per l'isolamento (C334 chiuso). **PROBLEMA** per git che risponde con 128 (C333, in parte).
- Ripetizione delle richieste vecchie: **PROBLEMA**, preesistente (C347). Se le risposte vengono spostate, l'agente rifà tutto,
  riavvii del bot compresi.
- Scrittura su Firebase che fallisce: **OK**. Il battito su Firebase non è cambiato (`:544-576`).
- Orologio: **NON APPLICABILE**.

### D. Separazione fra paper, demo e conto vero
- **OK nel codice** per le aree: nessuna chiave nell'ambiente di un comando delle azioni (R10).
- **PROBLEMA**:
  - C342: la lista delle azioni è usabile dal canale delle crypto come root.
  - C343: con l'agente non root si salta l'utente separato.
  - C346: dalla cartella di lavoro l'utente separato legge i file del repository leggibili da tutti.

### E. Segreti e sicurezza
- **PROBLEMA**:
  - C342, Alto.
  - C344, Medio, preesistente.
  - C345, Basso.
- Pubblicazione di file della macchina attraverso richieste o cartelle collegate: **OK** (C330 chiuso).
- Chiavi senza prelievo e limitate all'indirizzo: **da confermare con Alessio**. Invariato: quelle vere non sono limitate.
- Regole di Firebase: **NON APPLICABILE**.

### F. Test
- `python3 -m pytest tests/test_ops_agent.py tests/test_hook_aree.py -q` → **180 passed in 1,90 s**. La suite intera non l'ho
  rilanciata.
- Mutazioni, ognuna in una copia fuori dal repository: per ognuna il codice corretto con una sola protezione tolta, e
  `tests/test_ops_agent.py` lanciato contro quella copia.
  - Prese (9): senza `O_NOFOLLOW`; ambiente pieno; senza controllo «tracciata»; senza `runuser`; git muto che vale; rifiuto non
    oscurato; area senza utente che gira; `islink` tolto; `pending` delle crypto senza controllo.
  - **Non prese (4)**:
    - M7, `canali` senza controllo su `ops/aree`: equivalente, la salita da `requests` lo copre;
    - M10, canali non isolati in `main`;
    - M13, `results` collegata in `elabora`;
    - M14, la riserva in `main`.
- Le sonde con git vero (R01-R19) sono qui sotto.

### Le prove eseguite (git 2.43 vero: remoto nudo, copia della «macchina», copia di chi committa; nessun segreto vero)
Script: `/tmp/claude-0/s/070003159586/scratchpad/sonde_canali2/sonde2.py`. Usa le funzioni di
`/tmp/claude-0/s/070003159586/scratchpad/sonde_canali/sonde.py`. `ops_agent_corretto.py` è la copia del working tree;
`ops_agent_vecchio.py` è HEAD. Casi a parte: `r03y.py`, `r03hv.py`, `r19.py`. Copia per le mutazioni: `.../sonde_canali2/mut/`.

| Sonda | Caso | Esito |
|---|---|---|
| R01 / R01b | richiesta delle azioni / delle crypto che è un collegamento al segreto | non pubblicata, rifiuto «non leggibile come file normale» |
| R02 | cartella `requests` delle azioni collegata a una cartella della macchina | canale saltato, niente pubblicato |
| R02b | «richiesta» delle azioni che è una cartella | rifiutata senza leggerla; crypto spedita |
| R03 | `git add -f ops/allowlist` con un file normale | rifiutata, comando non eseguito |
| **R03s** | `ops/allowlist` committata come collegamento a `../../etc/allowlist.stock` (fuori dal repository) | **comando della lista delle azioni eseguito dal canale delle crypto** (indice: modo 120000) |
| **R03h** | `ops/allowlist` → `../.git/HEAD` + eseguibile committato in `refs/heads/main` + richiesta `ref` | **`CODICE-DEL-COMMIT uid=0 chiave=chiave-vera-finta`**; uguale col codice di oggi |
| **R03y** | lista tracciata, poi `.git/index` rovinato: `ls-files` rende 128 | **comando della lista tracciata eseguito** |
| R04 | `ops/aree` è un file | crypto risponde e spedisce, battito scritto |
| R05 | richiesta delle azioni non UTF-8 | risposta scritta, crypto spedita |
| R06 | `results` delle azioni è un file | canale delle azioni saltato, crypto spedita |
| R07 | nomi | `stock\n`, `crypto\n`, `stock.save`, `stock~` rifiutati |
| R08 | `ops/allowlist.save` + `ops/aree/save/requests` | rifiutata, nessuna lista |
| R09 | crypto con la lista, 4 richieste, codice di oggi contro quello corretto | identiche: risposte, commit, autore, niente sporco |
| R09b | crypto senza lista | testo del rifiuto diverso, senza percorso |
| R10 | azioni con `utente.stock` = `nobody` | `runuser`, `id -un` = `nobody`, nessuna chiave nell'ambiente; `eco` delle crypto rifiutato |
| R10b | stesso utente: `cat segreto_finto.txt` (file 644) con la cartella madre chiusa (700) | **letto** dalla cartella di lavoro (nella risposta oscurato solo perché il testo ha i nomi delle chiavi) |
| R11 | agente non root (`geteuid` = 1000) con `utente.stock` | **niente `runuser`: il comando gira come l'agente** |
| R12 | `utente.stock` = `root` | accettato: `runuser -u root`, uid 0 |
| R13 | `ops/heartbeat.md` committato come collegamento a un file della macchina | **file riscritto col battito**, codice di oggi e corretto |
| R14 | richiesta delle crypto oltre 4096 byte | rifiutata (le 821 richieste vere: al massimo 418 byte) |
| R15 | risposte delle azioni senza la cartella `requests` | spedite |
| R16 | `results` delle azioni collegata a `ops/results` | saltata, niente scritto fra le crypto |
| R17 | l'intera `ops/` collegata fuori | niente pubblicato |
| R18 | `ls-files` con codice -9 | la lista vale |
| **R19** | un commit sposta `ops/results` (archivio) | **richiesta vecchia `riavvia` rieseguita**, codice di oggi e corretto |

## Problemi

### C342 — Alto — La lista delle crypto committata come collegamento simbolico vale ancora: il programma del commit gira come root con le chiavi (C332 non chiuso)
- **Dove.** `carica_lista`, `scripts/ops_agent.py:339-352`. La riga `:339` usa `os.path.exists`. Il controllo «tracciata» guarda il
  percorso **risolto** (`os.path.realpath`, `:342`) e chiede a git solo se quello sta dentro il repository (`:344-345`). Poi `open`
  segue il collegamento (`:351`). Così una lista che è un collegamento tracciato da git (modo 120000 nell'indice) passa, se punta:
  - a un file fuori dal repository;
  - a un file dentro che git non traccia, per esempio in `.git/` o in `data/`.
  Il test `tests/test_ops_agent.py:600-608` prova solo un file normale.
- **Scenario concreto (R03h, git vero).**
  1. Un commit contiene `ops/allowlist` come collegamento a `../.git/HEAD` (`git add -f ops/allowlist`), un file eseguibile
     `refs/heads/<ramo>` nella radice e la richiesta `ops/requests/0001.req` con la riga `ref`.
  2. Al minuto dopo, l'avanzamento veloce sostituisce la lista della macchina con il collegamento. Git sovrascrive i file ignorati.
  3. Il percorso risolto è `.git/HEAD`. Git non lo traccia (codice 1), quindi la lista vale.
  4. `.git/HEAD` contiene `ref: refs/heads/<ramo>`. La voce `ref` diventa il comando `refs/heads/<ramo>`, lanciato dalla cartella del
     repository.
  5. Il file del commit gira **come root, con le chiavi del conto vero nell'ambiente dell'agente**. Uscita:
     `CODICE-DEL-COMMIT uid=0 chiave=chiave-vera-finta`.
  Senza toccare `scripts/`. Col codice di oggi succede lo stesso (provato con `r03hv.py`).
- **Variante R03s.** Con il collegamento a `/etc/trading-ops/allowlist.stock`, i comandi della lista delle azioni girano dal canale
  delle crypto come root con tutte le chiavi. Aggira l'utente separato della decisione 1.
- **Chi può farlo.** Chi committa fuori dalla cartella delle azioni, come in C332: per esempio una sessione delle crypto ingannata da
  un testo letto fuori.
- **Perché Alto.** È lo scenario di C332 (Alto nel primo giro). La modifica dichiara chiuso proprio questo: «una lista tracciata da
  git non vale», nel docstring a `:336-338`.
- **Correzione suggerita** alla sessione principale, in `carica_lista`, per tutte le liste:
  1. `os.path.lexists` al posto di `exists`. Un collegamento (`os.path.islink`) non vale mai: «la lista bianca è un collegamento:
     rifiuto tutto».
  2. Il controllo di git sul percorso **così com'è**, `os.path.relpath(os.path.abspath(percorso), os.path.abspath(APP_DIR))`, non
     sul percorso risolto.
  3. Apertura con `O_NOFOLLOW` e `stat.S_ISREG`, come in `leggi_richiesta`.
  4. Test con git vero: lista tracciata come collegamento verso un file fuori e verso `../.git/HEAD` → niente eseguito, rifiuto
     scritto.

  Una via più forte la decide Alessio: anche la lista delle crypto in `/etc/trading-ops/allowlist`, letta per prima. Così nessun commit
  la può sostituire, collegare o cancellare (chiude anche S15b).

### C333 (resto) — Medio — Con git che risponde 128 o un processo ucciso, la lista tracciata vale
- **Dove.** `carica_lista` `:345-350`. Solo 0 rifiuta e solo 124 o 127 saltano. Ogni altro codice conta come «non tracciata»: 128 per
  un indice rovinato o una cartella di un altro proprietario, un numero negativo se il processo viene ucciso, per esempio per la
  memoria finita.
- **Scenario (R03y, git vero).** Dopo l'avanzamento veloce che porta una lista tracciata, l'indice di git si rovina. `ls-files` rende
  128 e il comando della lista del commit viene eseguito come root. Lo stesso con -9 (R18). Poco probabile, ma la porta resta aperta
  nel verso sbagliato.
- **Correzione suggerita.** Codice 1 → non tracciata; 0 → rifiuto; ogni altro → canale saltato senza risposta (decisione 3). Basta
  il codice di uscita, senza guardare il testo: con `LANG` italiano git traduce «did not match». Test con 128 e -9.

### C343 — Medio — Con l'agente che non gira come root, i comandi delle aree girano come l'agente, senza utente separato
- **Dove.** `elabora` `:667-672`: `runuser` solo se `os.geteuid() == 0`. Altrimenti il comando parte lo stesso, senza rifiuto.
- **Scenario (R11).** Alessio rende il servizio più sicuro con `User=ops`, che è proprio il verso suggerito per C331. Da quel momento
  i comandi delle azioni girano come `ops`, in silenzio. Quell'utente ha le credenziali di git per spedire sul branch, e un commit su
  `scripts/` gira come lui a ogni minuto. La decisione 1 dice: senza utente separato, i comandi dell'area si rifiutano.
- **Correzione suggerita.** Per le aree, se `os.geteuid() != 0` → rifiuto, salvo che l'utente effettivo sia proprio quello dell'area.
  Test con `geteuid` cambiato.

### C344 — Medio, preesistente — `ops/heartbeat.md` committato come collegamento: root riscrive un file qualunque della macchina
- **Dove.** `write_heartbeat` `:520`: `open(HEARTBEAT, "w")` segue i collegamenti, e `ops/heartbeat.md` è tracciato.
- **Scenario (R13, codice di oggi e corretto).** Un commit sostituisce `ops/heartbeat.md` con un collegamento: a `../.env`, a
  `data/demo_binance.json`, a `data/conto_vero.json` o a un'unità di systemd. Al battito dopo (ogni ora) l'agente, come root,
  sovrascrive quel file con il testo del battito. Conseguenze:
  - chiavi perse al riavvio dopo;
  - stato del demo o del conto vero illeggibile: per il conto vero «stato perso» porta a fermo e chiusure (mappa, sezione 14).
  Chi può farlo è lo stesso di C342. Non esegue codice, ma distrugge.
- **Correzione suggerita.** Prima di scrivere, `_cartella_sicura(ops)`. Se `HEARTBEAT` è un collegamento, toglierlo e scrivere un file
  normale, con `os.open(..., O_WRONLY | O_CREAT | O_TRUNC | O_NOFOLLOW)`: git committerà il cambio. La stessa apertura per il file
  di risposta in `elabora` `:677`, come rete di sicurezza. Oggi una risposta già presente, anche collegata, conta come evasa e non si
  riscrive. Backlog.

### C345 — Basso — `utente.<area>` = `root`, o l'utente dell'agente, è accettato
- `_utente_area` `:362` controlla solo la forma del nome. R12: con `root` il comando gira con uid 0. Un errore nel file annulla la
  decisione 1.
- Correzione: con `pwd.getpwnam`, rifiutare uid 0, l'uid dell'agente e un utente che non esiste, con un messaggio chiaro.

### C346 — Medio — Il codice controlla che l'utente separato esista, non che sia separato: dalla cartella di lavoro legge i file del repository
- **Dove.** `run` `:238` (`cwd=APP_DIR`), `elabora` `:671-674`.
- **Cosa succede.** L'utente dell'area parte dentro `/root/agentic_trading_system` (`docs/hetzner_setup.md:59`). Lì legge per
  percorso relativo ogni file leggibile da tutti, anche con `/root` chiusa. R10b: `nobody` legge un file 644 da una cartella madre
  700. Nella risposta il testo è oscurato solo perché contiene i nomi delle chiavi. Con i permessi normali (umask 022, quindi 644),
  un programma delle azioni che gira come `azioni` può leggere:
  - `.env`, con le chiavi del conto vero, non limitate all'indirizzo;
  - `tuning.env`;
  - il file di servizio di Firebase, se sta nel repository;
  - `data/`;
  - `.git/config`, dove ci può essere il token di GitHub nell'indirizzo del remoto.

  È lo scenario di C331, spostato dall'ambiente al disco. Nessun documento del repository chiede `chmod 600` per `.env`: cercato in
  `docs/` e `scripts/`.
- **Correzione suggerita.**
  - Sulla macchina (Alessio): decisione 1, sotto.
  - Nel codice, una guardia prima di ogni comando di un'area. Per ogni file sensibile che esiste (`.env`, `tuning.env`,
    `.git/config`, `data/`, e i file indicati dalle variabili dell'agente che sono percorsi, come quello di Firebase e la chiave
    privata del demo), rifiutare se è leggibile da tutti o dal gruppo o dall'utente dell'area (`os.stat`). Messaggio: «sistemare i
    permessi di <nome>: i comandi dell'area non girano».
  - Test della guardia.

### C347 — Medio, preesistente — Se le risposte vengono spostate o cancellate, l'agente riesegue tutte le richieste vecchie
- **Dove.** `pending` `:294-295`: una richiesta è «evasa» solo se esiste `ops/results/<nome>.md` in cima alla cartella.
- **Scenario (R19, codice di oggi e corretto).** Un commit di pulizia sposta le risposte in un archivio. Ne esiste già uno:
  `ops/results/archivio_20261018/`. Al minuto dopo ogni richiesta torna «in attesa» e viene rieseguita.
- **Numeri del repository di oggi.** 821 richieste: 59 `riavvia-bot` e 7 `lancia-gate` (contate sulla prima riga di ogni file).
  Il bot verrebbe riavviato decine di volte di fila, senza l'ok di Alessio (regola: «ogni riavvio che tocca gli ordini richiede l'ok
  esplicito del proprietario»). L'agente resterebbe occupato per ore.
- **Correzione suggerita** (backlog):
  - un tetto per giro: oltre 20 richieste in attesa in un canale, nessuna esecuzione, una riga nel giornale e il numero nel battito,
    finché Alessio o un commit non sistemano;
  - oppure l'elenco delle richieste già fatte tenuto sulla macchina, fuori dal repository;
  - in `ops/README.md`: «mai spostare o cancellare `ops/results` senza spostare anche le richieste».

### C336 (resto) — Basso
- I nomi d'area scartati e `ops/aree/crypto/` restano ignorati senza una riga nel giornale (`canali` `:327-330`).
- Correzione: una riga `[ops] ops/aree/<nome>: nome non valido, ignorato`.

### C340 (resto) — Basso — Test
Mancano:
- la lista collegata (C342);
- i codici 128 e negativi (C333);
- l'isolamento dei canali in `main` (mutazione M10 non presa);
- la riserva in `main` (M14);
- `results` collegata in `elabora` (M13);
- il canale delle crypto da capo a fondo contro il codice di oggi (R09, solo nelle mie sonde);
- il battito con `ops/aree` file (R04);
- l'agente non root (C343).

Nota rimasta: `pending(req_dir=REQ_DIR, ...)` a `:284` fissa i valori all'importazione.

### C341 (resto) — Basso — Testi
- `ops/README.md` e `scripts/install_ops_agent.sh` non parlano di:
  - canali per area e `/etc/trading-ops` (lista, utente, ambiente);
  - limite di 4096 byte;
  - regola «lista tracciata non vale», che vale anche per le crypto;
  - salto del canale quando git non risponde.
- Il commento a `scripts/ops_agent.py:44-48` dice ancora «la SUA lista bianca `ops/allowlist.<area>`». Il codice usa `OPS_ETC`
  (`:51-55`, `:330`).
- `REGOLE_COMUNI.md:78`: lo corregge il custode.

## Invarianti modificati
- **Del percorso degli ordini: nessuno.**
- **Del canale `ops/`**, così com'è ora nel working tree, non committato. Entra in funzione al primo giro dopo il commit, senza riavvio.
  - **Nuovo**: un canale per area, `ops/aree/<area>/requests` → `results`.
  - **Nuovo**: lista, utente e ambiente dell'area fuori dal repository (`/etc/trading-ops/allowlist.<area>`, `utente.<area>`,
    `env.<area>`).
  - **Nuovo**: comandi delle aree solo con l'utente separato (da root, `runuser`) e un ambiente ridotto.
  - **Cambiato** anche per le crypto:
    - richieste lette solo come file normali fino a 4096 byte, senza seguire collegamenti;
    - richiesta e rifiuto oscurati;
    - lista tracciata da git rifiutata;
    - con git che non risponde (124 o 127) il canale si salta senza risposta;
    - cartelle del canale collegate → canale saltato;
    - testo del rifiuto senza lista diverso.
  - Con la lista presente il canale delle crypto risponde come prima (R09).

## Decisioni per Alessio
1. **Prima di scrivere `/etc/trading-ops/allowlist.stock`** (C346, C343).
   - L'utente delle azioni non deve leggere: `.env`, `tuning.env`, il file di servizio di Firebase, la chiave privata del demo,
     `data/`, `.git/config`.
   - Non deve scrivere nel repository, in `.venv` e in `/etc/trading-ops`.
   - Il comando parte dalla cartella del repository: i permessi della cartella `/root` non bastano, servono quelli dei file
     (`chmod 600`).
   - Controllo semplice, da lanciare nella cartella del repository: `runuser -u <utente> -- cat .env` deve fallire.
2. **La lista delle crypto fuori dal repository?** Spostarla in `/etc/trading-ops/allowlist`, letta per prima, chiude alla radice
   C342 e la cancellazione dopo un commit (S15b). Serve un cambio del codice e lo spostamento del file sulla macchina.
3. **Il servizio gira come root?** Se un giorno no, oggi i comandi delle aree girerebbero senza utente separato (C343, da correggere
   comunque).
4. Restano da confermare, immutati: chiavi del conto vero non limitate all'indirizzo della macchina, permesso di prelievo non detto.

## Domande aperte
1. (dal primo giro, ancora senza risposta) Sulla macchina il servizio `trading-ops.service` è quello di
   `scripts/install_ops_agent.sh`, cioè root, con `EnvironmentFile` sul file delle chiavi? Ne dipende il peso di C343.
2. (dal primo giro) Sulla macchina `data/` è esclusa da git in locale? Se no, `riconcilia` non può pulire (C339, backlog).
3. Che permessi hanno sulla macchina `.env`, `tuning.env`, il file di Firebase e `.git/config`? Il remoto ha il token
   nell'indirizzo? Ne dipende C346.
4. Cosa ha spostato l'archivio `ops/results/archivio_20261018/`, e se ne è previsto un altro? Uno spostamento delle risposte senza
   le richieste fa rieseguire tutto (C347).
