# Revisione: canali per area dell'agente della macchina (11 dic 2026)

## Riepilogo e verdetto

**REQUEST CHANGES.** Il canale delle crypto, con la sua lista presente, si comporta come prima (stesse cartelle, stesse risposte,
stesso commit e stessa spedizione, prova S9 con git vero). Il controllo «lista tracciata da git» funziona con git vero (S3) e chiude
un buco grave che c'è **oggi** sulla macchina (C332, S15: un commit con `git add -f ops/allowlist` sostituisce la lista della
macchina e l'agente esegue il comando scritto nel commit). Quindi questa modifica, corretta, va committata presto.

Così com'è, però, apre alla sessione delle azioni due strade verso le chiavi delle crypto, e per questo non passa:
- **C330 (Alto)**: un collegamento simbolico nella cartella delle azioni (permesso dal blocco delle aree) fa pubblicare nel repository
  pubblico il contenuto di qualunque file della macchina, senza nessuna lista bianca (S1, S2); in più le risposte delle azioni possono
  finire fra quelle delle crypto (S16). Lo stesso difetto c'è già oggi nel canale delle crypto (S1b).
- **C331 (Alto)**: i comandi delle altre aree girano come root con tutto l'ambiente dell'agente, che carica il file delle chiavi
  (`scripts/install_ops_agent.sh:40`): un comando delle azioni legge la chiave del conto vero (S12). Le regole comuni dicono il
  contrario (`REGOLE_COMUNI.md:73-74`).

Inoltre tre Medi (C333 lista valida se git non risponde; C334 un errore di un'area ferma tutto il canale, crypto comprese, e un caso
muore prima del battito; C335 un file `ops/allowlist.<qualunque>` lasciato sulla macchina diventa la lista di un'area mai registrata)
e sei Bassi (C336-C341).

Test: `python3 -m pytest tests/test_ops_agent.py tests/test_hook_aree.py -q` → **174 passed** in 1,6 s. Suite intera
`python3 -m pytest tests/ -q` → **3196 passed, 1 failed, 1 skipped** in 194 s. Il fallimento,
`tests/test_allowlist_runnable.py::test_an_allowlisted_command_starts_without_extra_arguments[test]`, dipende dalla copia separata:
la voce `test` lancia `pytest -q` e la guardia di `research/taratura/placebo_gruppo/esegui.py:131` rifiuta un `research` importato
fuori dal branch principale; **cade uguale nella copia senza la modifica** (rilanciato due volte: la prima volta era passato solo
perché il `pytest` interno aveva superato i 12 s prima di arrivare all'errore). Non è della modifica.

## Oggetto

- Branch `claude/brave-albattani-1b12fv`; modifica **non committata**, salvata come patch
  `reviews/in_attesa/2026-12-11-canali-per-area.patch` (md5 6e3ab3ed), applicata in una copia separata (worktree in
  `/tmp/claude-0/s/070003159586/scratchpad/rev_canali`, tolto a fine lavoro) sopra `aedea99`; i tre file di partenza sono identici
  in HEAD `15dde24` (blob `1ee8bba`, `c00a4e0`, `d333238`).
- File toccati: `scripts/ops_agent.py` (+104 −29; dopo la patch md5 f1be9a6e), `tests/test_ops_agent.py` (+91; e0386030),
  `.gitignore` (+4; 24f9d3a5).
- Invarianti coinvolti: nessuno del percorso degli ordini (limiti fissi, demo, conto vero invariati). Toccati: le tre proprietà del
  canale `ops/` (`ops_agent.py:13-25`: lista solo sulla macchina, niente shell, argomenti ristretti), la protezione dei segreti nelle
  risposte pubblicate, il battito, l'arrivo dei file di comando del demo (`ops/demo_binance_chiudi_tutto`) che passa dal
  `git fetch`/`merge` dell'agente.
- Righe citate qui sotto: del file **dopo la patch**, salvo dove scritto.

## Checklist A-F

### A. Limiti fissi e interruttori
- Limiti fissi (`bot/risk/hard_limits.py`): **OK**, la patch non li tocca (solo tre file).
- Limiti spostati in configurazione o Firebase: **NON APPLICABILE**.
- Parametri della dashboard: **NON APPLICABILE**.
- Limiti propri di G1 sul demo: **NON APPLICABILE** (invariati).
- Pulsante che chiude tutto senza Firebase: **OK**. Il file `ops/demo_binance_chiudi_tutto` arriva con `fetch` e `merge --ff-only`
  (`ops_agent.py:608-612`), che stanno **prima** del codice nuovo (`:614`): anche nei casi in cui il giro muore (S4, S5, S6, S2b)
  il commit con il file arriva sulla macchina (verificato in S4: la richiesta committata insieme era sul disco).

### B. Ordini
- Tutti i punti: **NON APPLICABILE** (l'agente non manda ordini).

### C. Stato e resilienza
- Ricostruzione da Binance, flussi, candele chiuse: **NON APPLICABILE**.
- Errori e tentativi: **PROBLEMA** (C333, C334). `git ls-files` che non risponde fa valere la lista (S3b); un input sbagliato di
  un'area (cartella al posto di una richiesta, testo non UTF-8, `results` file, `ops/aree` file) fa morire il giro intero a ogni
  minuto finché qualcuno non corregge con un commit: le risposte delle crypto restano scritte e non spedite (S5, S5b). Con
  `ops/aree` file il giro muore **prima del battito** (`:614` prima di `:618-623`), il codice di oggi no (S4v).
- Scrittura su Firebase che fallisce: **OK**, il battito su Firebase resta com'era (`:467-499`).
- Orologio: **NON APPLICABILE**.

### D. Separazione fra paper, demo e conto vero
- **PROBLEMA** (C331): un comando di un'altra area eredita `BINANCE_API_KEY`/`BINANCE_API_SECRET` del conto vero e le chiavi del
  demo dall'ambiente dell'agente (`run`, `:232`, senza `env`; il servizio carica `.env`, `scripts/install_ops_agent.sh:40-41`, e
  gira come root: nessun `User=`). Prova S12: `printenv BINANCE_API_SECRET` dalla lista delle azioni stampa il valore.

### E. Segreti e sicurezza
- **PROBLEMA** (C330): collegamenti simbolici seguiti ovunque; il testo della richiesta e del rifiuto è pubblicato **senza
  oscuramento** (`render`, `:251`, `:253`; `redact` solo sull'uscita del comando, `:257`). S1 e S2: il file finto
  `BINANCE_API_KEY=FINTAkey...` finisce in `ops/aree/stock/results/0001.md` sul remoto.
- **PROBLEMA preesistente, chiuso in parte dalla modifica** (C332): oggi una lista committata con `git add -f` sostituisce in silenzio
  quella della macchina (git sovrascrive i file ignorati) e viene usata (S15 col codice di oggi: `echo PRESO-DA-COMMIT` eseguito).
  Con la modifica il comando non parte (S15 nuovo); la lista di Alessio resta comunque sovrascritta e, tolto il commit, cancellata
  (S15b): canale fermo finché non la riscrive a mano.
- Lista di un'altra area o delle crypto: **OK** fra liste con il nome giusto (S10: `eco` delle crypto rifiutato dalle azioni);
  **PROBLEMA** per file di lista lasciati sulla macchina con un altro nome (C335, S8).
- Chiavi senza prelievo e limitate all'indirizzo: **da confermare con Alessio** (immutato: quelle vere non sono limitate).
- Regole di Firebase: **NON APPLICABILE** (immutate).

### F. Test
- **PROBLEMA** (C340, Basso). I 5 test nuovi passano, ma usano un git finto (`_git` sostituito, `tests/test_ops_agent.py`
  patch `:190-209`): il controllo «tracciata» con git vero, il timeout, i collegamenti, l'isolamento degli errori, la regola dei nomi
  e il canale delle crypto da capo a fondo non sono provati. Le mie prove con git vero sono le sonde S1-S16 qui sotto.
- Esiti: vedi il Riepilogo (174 passed; 3196 passed, 1 failed d'ambiente, 1 skipped).

### Le prove eseguite (git 2.43 vero: remoto nudo, copia della «macchina», copia di chi committa; nessun segreto vero)
Script: `/tmp/claude-0/s/070003159586/scratchpad/sonde_canali/sonde.py` (carica `ops_agent_vecchio.py` = HEAD e
`ops_agent_nuovo.py` = dopo la patch; `python3 sonde.py [S...]`, S15 e S16 con `python3 -c "import sonde; sonde.S15_...()"`).

| Sonda | Caso | Esito |
|---|---|---|
| S1 | `ops/aree/stock/requests/0001.req` collegamento a un file della macchina | contenuto pubblicato sul remoto |
| S1b | lo stesso in `ops/requests/` col codice di oggi | contenuto pubblicato (preesistente) |
| S2 | `ops/aree/stock/requests` collegamento a una cartella della macchina | ogni file della cartella pubblicato |
| S2b | una «richiesta» delle azioni che è una cartella | `IsADirectoryError`, giro morto, crypto non spedita |
| S3 | `ops/allowlist.stock` committata con `-f`, git vero | rifiutata (OK) |
| S3b | stessa, `ls-files` in timeout (124) | **la lista vale** |
| S3c | `check-ignore` | `ops/allowlist.*` ignorate, `.example` no (OK) |
| S4 / S4v | `ops/aree` è un file | nuovo: `NotADirectoryError` prima del battito; oggi: lavora |
| S5 / S5b | richiesta delle azioni non UTF-8 | giro morto a ogni minuto, risposta crypto scritta e mai spedita |
| S6 | `ops/aree/stock/results` è un file | `FileExistsError`, giro morto |
| S7 | nomi | `stock\n` e `crypto\n` accettati; `..`, maiuscole, trattino, 1 lettera, 32 lettere no |
| S8 | `ops/allowlist.save` sulla macchina + `ops/aree/save/requests/` | comando delle crypto eseguito dall'area «save» |
| S9 | crypto con lista: 4 richieste (eseguita, fuori lista, vuota, `..`) vecchio contro nuovo | identiche: risposte, commit, autore, spedizione |
| S9b | crypto senza lista | testo del rifiuto diverso: ora con il percorso assoluto della macchina |
| S10 | crypto + azioni nello stesso giro | un commit, entrambe spedite; giro dopo senza commit vuoti (OK) |
| S11 | risposte delle azioni non committate + file estraneo sporco + commit remoto | tenute e spedite (OK) |
| S12 | comando delle azioni `printenv BINANCE_API_SECRET` | stampa il valore dell'agente |
| S13 | senza `ops/aree` | crypto lavora e spedisce (OK) |
| S14 | senza `ops/results` | le azioni spediscono (OK) |
| S15 | `git add -f ops/allowlist` nel commit | oggi: lista sostituita e comando del commit **eseguito**; nuovo: non eseguito; in entrambi la lista della macchina sparisce dopo |
| S16 | `ops/aree/stock/results` collegamento a `../../results` | risposta delle azioni scritta fra quelle delle crypto |

## Problemi

### C330 — Alto — Collegamenti simbolici: segreti della macchina pubblicati e risposte nelle cartelle di un'altra area
- Dove: `canali()` `:273-286` (`os.listdir`, `os.path.isdir` seguono i collegamenti), `pending()` `:262-270`, `elabora()` `:568-580`
  (`open` segue i collegamenti; `os.makedirs` e la scrittura della risposta pure), `render()` `:251` e `:253` (richiesta e rifiuto
  pubblicati senza `redact`). Lo stesso nel canale delle crypto di oggi (`ops_agent.py` in HEAD `:255-263`, `:578-589`, `:244-246`).
- Scenario concreto: la sessione delle azioni (o una sessione ingannata da un testo letto fuori) committa
  `ln -s ../../../../.env ops/aree/stock/requests/0001.req` (il blocco delle aree lo permette: `ln` scrive solo l'ultimo argomento,
  `.claude/hooks/aree.py:98`, `:131`, e la cartella è dell'area, `AREE.json:15`). Al minuto dopo l'agente legge il file delle chiavi,
  la prima riga diventa «richiesta», le altre «argomenti», e la risposta li scrive in chiaro in `ops/aree/stock/results/0001.md`, che
  spedisce nel repository pubblico. Non serve nessuna lista bianca: basta il rifiuto (S1). Con la cartella `requests` collegata a una
  cartella della macchina si pubblicano tutti i suoi file che non cominciano col punto (S2: per esempio il file del servizio di
  Firebase o una chiave privata). Le chiavi del conto vero non sono limitate all'indirizzo della macchina (`LIVE_PATH_MAP.md`
  sezione 3): chi le legge può operare sul conto vero. Con `results` collegata a `../../results` le risposte delle azioni finiscono fra
  quelle delle crypto (S16): una risposta con lo stesso nome di una richiesta crypto in attesa la fa considerare evasa senza eseguirla.
- Correzione suggerita (alla sessione principale, per tutti i canali, crypto compresa):
  1. `ops/aree`, `ops/aree/<area>`, `requests`, `results` devono essere cartelle vere (`os.path.islink` falso) e il loro `realpath`
     dentro `realpath(APP_DIR)/ops/`; se no il canale si salta con una riga nel giornale.
  2. Ogni richiesta: `os.lstat` → solo file normali (`stat.S_ISREG`), non collegamenti; apertura con `os.open(..., O_RDONLY |
     O_NOFOLLOW)`; tetto di dimensione (per esempio 64 KB); un elemento che non è un file normale riceve la risposta «RIFIUTATA: non
     è un file normale» **senza leggerlo** (così è consumato e non si ripete).
  3. `render`: `redact` anche sul testo della richiesta e sul motivo del rifiuto (rete di sicurezza).
  4. Test con git vero: un collegamento committato come richiesta, come cartella `requests`, come cartella `results`; nessun testo
     del file bersaglio nella risposta.

### C331 — Alto — I comandi delle altre aree girano come root con le chiavi delle crypto nell'ambiente
- Dove: `run()` `:227-243` (`subprocess.run(cmd, cwd=APP_DIR, ...)` senza `env`); `elabora()` `:576`; servizio
  `scripts/install_ops_agent.sh:40-41` (`EnvironmentFile=$APP_DIR/.env`, `tuning.env`), nessun `User=` (root).
- Scenario concreto: Alessio scrive in `ops/allowlist.stock` una voce come `stato-azioni: .venv/bin/python -m stock.stato`. Il codice
  di `stock/stato.py` lo scrive la sessione delle azioni: gira come root con `BINANCE_API_KEY`, `BINANCE_API_SECRET`, le chiavi del
  demo e quella di amministratore di Firebase nell'ambiente (S12: `printenv BINANCE_API_SECRET` dalla lista delle azioni stampa il
  valore). Una libreria che legge le chiavi dall'ambiente, una stampa di prova o un'istruzione sbagliata bastano per usarle o
  pubblicarle. `REGOLE_COMUNI.md:73-74`: «Nessuna area legge [...] i file o le chiavi di un'altra»; `:84-85`: le chiavi di un'area
  «in un file suo sulla macchina».
- Correzione suggerita: nel codice, per i canali che non sono le crypto, `run` con un ambiente ridotto (solo `PATH`, `HOME`, `LANG`,
  `LC_ALL`, `TZ`, `PYTHONUNBUFFERED`) più, se serve, le variabili di un file della macchina `ops/env.<area>` (ignorato da git,
  rifiutato se tracciato, mai `.env`); test che una variabile dell'agente non arriva al comando di un'area. Questo non basta da solo:
  da root un programma delle azioni può ancora leggere `.env` dal disco. La parte che chiude davvero è sulla macchina (decisione per
  Alessio, sotto): un utente di sistema per area senza accesso a `.env`, ai file delle chiavi, a `/root` e a `data/`, e l'agente
  che lancia i comandi delle aree con quell'utente. Fino ad allora la lista delle azioni non va scritta sulla macchina.

### C332 — Alto, preesistente — Una lista committata sostituisce quella della macchina (chiuso in parte da questa modifica)
- Dove: codice di oggi, `ops_agent.py` in HEAD `:567-570` (legge `ops/allowlist` senza chiedere a git), più il comportamento di git:
  un file ignorato e non tracciato viene sovrascritto senza avviso da un avanzamento veloce che lo porta.
- Scenario concreto (S15, codice di oggi, git 2.43): un commit con `git add -f ops/allowlist` (`x: echo PRESO-DA-COMMIT`) e una
  richiesta `x`: al giro dopo la lista della macchina è quella del commit e il comando viene eseguito, come root, con le chiavi
  nell'ambiente. Chi può committare sul branch può quindi far eseguire qualunque comando senza toccare `scripts/`. Con la modifica:
  la lista tracciata non vale, il comando **non** parte (S15 nuovo). Resta: la lista di Alessio è sovrascritta e, quando il commit
  viene tolto, git cancella il file (S15b): il canale rifiuta tutto finché Alessio non la riscrive a mano.
- Correzione suggerita: committare presto la modifica corretta (il controllo «tracciata» è la protezione); in più tenere le liste in
  una cartella fuori dal repository (per esempio `/etc/trading-ops/allowlist` e `/etc/trading-ops/allowlist.<area>`, lette per prime),
  così nessun commit le può sovrascrivere o cancellare. È una scelta di Alessio sulla macchina.

### C333 — Medio — Se git non risponde la lista vale (risposta alla domanda: no, non deve valere)
- Dove: `carica_lista()` `:296-300`: solo il codice 0 vale come «tracciata»; 124 (tempo scaduto), 127 (git non eseguibile), 128
  (indice rovinato, proprietà della cartella) contano come «non tracciata».
- Scenario: con C332 chiuso, `ls-files` è **l'unica** barriera fra una lista committata e l'esecuzione come root. Se in quel giro
  `ls-files` fallisce (S3b: 124), la lista committata vale e il comando del commit parte. Improbabile subito dopo un avanzamento
  riuscito, ma il guasto è aperto nel verso sbagliato.
- Correzione suggerita: «non tracciata» solo con codice 1 e il testo «did not match»; codice 0 → rifiuto di tutto; qualunque altro
  esito → il canale **si salta in questo giro senza scrivere risposte** (un rifiuto consumerebbe la richiesta, per esempio un riavvio
  approvato), con una riga nel giornale e il conto nel battito; al giro dopo si riprova. Test con un git finto che rende 124 e 128 e
  con git vero per tracciata, non tracciata, ignorata.

### C334 — Medio — Un errore in un'area ferma tutti i canali; un caso prima del battito
- Dove: `main()` `:614` (`canali()` e `pending()` prima del battito `:618-623`), `canali()` `:277-280` (prende solo
  `FileNotFoundError`), `elabora()` `:568-580` (nessuna protezione per richiesta), `push_pending` raggiunto solo a fine giro.
- Scenario concreto: la sessione delle azioni committa una sottocartella in `requests` (S2b), una richiesta non UTF-8 (S5),
  `results` come file (S6) o un file `ops/aree` (S4). Il giro muore a ogni minuto; le risposte delle crypto di quel giro restano sul
  disco e non partono (S5b: anche al giro dopo); nel caso S4 il battito non si scrive più, mentre il codice di oggi lavora (S4v). Il
  battito su Firebase (scritto prima di `elabora`) dice «vivo» mentre le risposte non arrivano: diagnosi difficile senza la macchina.
  Si esce solo con un commit che toglie il file (avanzamento veloce e file del demo arrivano ancora, perché stanno prima).
- Correzione suggerita: battito prima di `canali()`; `canali()` e `pending()` che prendono ogni `OSError` e saltano il canale con
  una riga nel giornale; ogni canale in un suo `try` in `main`, ogni richiesta in un suo `try` in `elabora` (non leggibile → risposta
  «RIFIUTATA: non leggibile», senza riportarne il testo); `push_pending` in un `finally`. Test per S2b, S4, S5, S6.

### C335 — Medio — Un file `ops/allowlist.<nome>` lasciato sulla macchina diventa la lista di un'area mai registrata
- Dove: `canali()` `:282-285` (un canale per ogni cartella `ops/aree/<nome>/requests` con un nome valido; `AREE.json` non è
  guardato); lista `ops/allowlist.<nome>` (`:285`).
- Scenario concreto: sulla macchina c'è una copia della lista delle crypto con un altro nome (`ops/allowlist.save` che `nano` scrive
  da solo se si interrompe, `.bak`, `.old`, `.orig`: tutti nomi validi, S7). Prima della modifica non contava niente; ora chi committa
  `ops/aree/save/requests/0001.req` esegue i comandi delle crypto (S8: `echo crypto-ok da-un-area-qualunque` eseguito). La nuova riga
  di `.gitignore` (`ops/allowlist.*`) nasconde anche questi file a `git status`.
- Correzione suggerita: legare la lista all'area: una riga obbligatoria scritta da Alessio in testa alla lista (`# area: stock`),
  confrontata col nome; canali solo per le aree di `AREE.json` diverse da «crypto»; un file `ops/allowlist.<x>` senza la riga giusta
  non vale. Prima di attivare: chiedere ad Alessio l'elenco `ls -la ops/` della macchina.

### C336 — Basso — Nomi d'area: a capo finale accettato, nomi rifiutati e `ops/aree/crypto` ignorati in silenzio
- `AREA_RE` `:50` con `re.match` e `$`: `stock\n` e `crypto\n` passano (S7); oggi innocuo (la lista `ops/allowlist.stock\n` non
  esiste), ma la regola non dice quello che sembra. Una richiesta in `ops/aree/Stock-X/` o in `ops/aree/crypto/` non riceve mai
  risposta né una riga nel giornale, contro il principio di `resolve` (`:200-204`: «una richiesta ignorata in silenzio sarebbe
  indistinguibile da un agente fermo»). Correzione: `AREA_RE.fullmatch` con `\Z`, e una riga nel giornale per i nomi scartati.

### C337 — Basso — Senza lista, il rifiuto pubblica il percorso assoluto della macchina
- `elabora()` `:573-574`: il motivo diventa l'avviso con `percorso` assoluto (S9b: prima «'eco' non e' nella lista bianca [...]
  Disponibili: (nessuna)», ora «nessuna lista bianca in /.../ops/allowlist: ...»), scritto nella risposta pubblica; prima il percorso
  restava nel giornale della macchina. Unica differenza vista nel canale delle crypto. Correzione: nel testo della risposta il
  percorso relativo (`ops/allowlist`).

### C338 — Basso — Risposte di un'area senza più la cartella `requests` non spedite
- `push_pending` `:525-526` usa `canali()[1:]`, che elenca solo le aree con `requests`: se la cartella delle richieste sparisce (tolte
  tutte le richieste: git non tiene le cartelle vuote) prima della spedizione, le risposte restano sul disco non tracciate; se poi
  arriva un commit con lo stesso file, l'avanzamento veloce si blocca. Correzione: spedire ogni `ops/aree/*/results` che esiste.

### C339 — Basso, preesistente — `riconcilia` non pulisce niente se c'è un file non tracciato fuori da `ops/`
- `riconcilia` `:395-399` (invariata): `foreign_changes` mette nella lista anche i file non tracciati (`?? ...`), e
  `git checkout -- <lista>` fallisce per intero se uno non è noto a git; il file sporco resta, rebase rifiutato, risposte non spedite
  (prima esecuzione di S11, con un file non tracciato fuori da `ops/`). Sulla macchina `data/` non è ignorata dal `.gitignore` del
  repository (`git check-ignore data/paper_g1.json` non risponde nulla): se non c'è un'esclusione locale, la pulizia di
  `docs/state.md` non può riuscire. Non è di questa modifica. Correzione: passare a `checkout` solo le righe con stato diverso da `??`.

### C340 — Basso — Test della modifica
- Git finto in tutti i test nuovi; mancano: «tracciata» con git vero, git che non risponde, collegamenti, isolamento degli errori fra
  canali, regola dei nomi con `\n`, il canale delle crypto da capo a fondo identico (le sonde S1-S16 mostrano come farli con un
  remoto nudo in `tmp_path`). Nota: `pending(req_dir=REQ_DIR, res_dir=RES_DIR)` `:262` fissa i valori all'importazione; oggi nessuno
  la chiama senza argomenti (cercato), ma un test futuro che cambia `REQ_DIR` e chiama `pending()` leggerebbe la cartella vera.

### C341 — Basso — Testi non allineati
- `REGOLE_COMUNI.md:78` scrive `ops/<area>/requests/`, il codice e `AREE.json:15` usano `ops/aree/<area>/requests/` (file protetto:
  lo corregge il custode). `ops/README.md` e `scripts/install_ops_agent.sh` non dicono nulla dei canali per area, di
  `ops/allowlist.<area>` né del controllo «tracciata» (la nuova regola che rifiuta una lista tracciata vale anche per `ops/allowlist`).

## Invarianti modificati
- Del percorso degli ordini: **nessuno** (limiti fissi, demo, conto vero, Firebase invariati).
- Del canale `ops/`: **nuovo** un canale per area (`ops/aree/<area>/requests` → `results`, lista `ops/allowlist.<area>`);
  **nuovo** una lista tracciata da git non vale (anche per le crypto); **cambiato** l'ordine del giro (scansione dei canali prima del
  battito); **cambiato** il testo del rifiuto senza lista. Non entra in funzione finché non è committata; gira al primo giro dopo il
  commit, senza riavvio.

## Decisioni per Alessio
1. **Utente separato per le altre aree** (C331): i comandi della lista delle azioni girano oggi come root con le chiavi del conto
   vero, del demo e di Firebase. Proposta: un utente di sistema per area, senza accesso a `.env`, ai file delle chiavi, a `/root` e
   a `data/`, con le chiavi dell'area in un file suo. Fino ad allora: non scrivere `ops/allowlist.stock` sulla macchina.
2. **Dove stanno le liste** (C332): oggi un commit può sovrascrivere e poi cancellare `ops/allowlist`. Spostarle fuori dal
   repository (per esempio `/etc/trading-ops/`)?
3. **Copie della lista sulla macchina** (C335): ci sono file `ops/allowlist.*` oltre a `ops/allowlist` e `ops/allowlist.example`
   (copie, `.save`, `.bak`)? Vanno tolti prima di attivare i canali per area.
4. Restano da confermare (immutati): chiavi del conto vero non limitate all'indirizzo della macchina, permesso di prelievo non detto.

## Domande aperte
1. Sulla macchina il servizio `trading-ops.service` è quello di `scripts/install_ops_agent.sh` (root, `EnvironmentFile=.env`)? Dal
   repository non si vede; se è diverso, C331 cambia peso.
2. Sulla macchina `data/` è esclusa da git in locale (`.git/info/exclude`)? Se no, `riconcilia` non può pulire (C339).
3. Con git che non risponde la sessione principale preferisce saltare il canale senza risposta (la mia proposta, C333) o rifiutare e
   consumare la richiesta? Il rifiuto fa perdere richieste approvate come un riavvio.
