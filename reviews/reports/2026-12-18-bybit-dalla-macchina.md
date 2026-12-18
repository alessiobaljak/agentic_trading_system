# Revisione del 18 dicembre 2026: lo scaricatore di Bybit lanciato dalla macchina

## Riepilogo e verdetto

**APPROVE per il commit; per il lancio di `bybit-scarica` una condizione (C377): prima `disco` sulla macchina, con almeno 2 GB liberi.**

Il programma non tocca ordini, bot, chiavi né variabili d'ambiente; non può pubblicare segreti; durante lo scaricamento non scrive niente
in `ops/results/`; le voci della lista bianca seguono le regole (niente argomenti dalla richiesta, partono così come sono, la lunga in
sottofondo come `replay-gate`); un secondo lancio insieme al primo è fermato dal nome fisso dell'unità di systemd. Nessun Bloccante né
Alto. Un Medio (C377): nessun controllo del disco, e sulla macchina gira ancora il codice senza la correzione del disco pieno (C360 è
nel commit `6c1796e`, non caricato: riavvio in attesa dell'ok di Alessio), quindi un disco pieno oggi fermerebbe stop e pulsante del
demo. Il lavoro scrive circa mezzo gigabyte: il rischio c'è solo se il disco è già quasi pieno, ma il dato non lo abbiamo. Bassi C378-C386.

Peso: con 1.200 monete finte realistiche (5,45 milioni di righe di funding) l'uscita è di **85 MB in 28 file, il più grande 10,9 MB**
(`candele_2026.csv.gz`); i dati veri probabilmente un po' meno. Sotto i limiti di GitHub (50 MB di avviso, 100 MB di rifiuto per file);
è circa il 7% in più per un repository di 1,2 GB, una volta sola (i lanci dopo riprendono dalla cache e non riscaricano).

## Oggetto

- Branch `claude/brave-albattani-1b12fv`, HEAD all'inizio `5db9652`, alla fine `6e5a51f` (commit della ricerca in parallelo, nessuno
  sul percorso degli ordini: `git diff HEAD --stat -- bot firebase scripts .github .claude` vuoto).
- File rivisti, non committati: `research/bybit/scarica_bybit.py` (nuovo, md5 f81d45af), `tests/test_bybit_scarica.py` (nuovo,
  9b4e6493), `ops/allowlist.example` (2f2c6eca; `git diff` md5 f54f8fba, 9 righe in più a `:162-170`).
- Nel working tree ci sono anche altri file cambiati (`research/programma5/*`, `research/programma6/*`, la prova 257), di altri lavori
  in corso: **non fanno parte di questa revisione** e non vanno nel commit dello scaricatore senza saperlo.
- Invarianti coinvolti: nessuno del percorso degli ordini. Toccati in modo indiretto: il canale `ops/` (spazio su disco, tempo
  dell'agente, dimensione delle spedizioni) e lo stop e il pulsante del demo attraverso il disco (C360, sezione 8 della mappa).

## Checklist A-F

### A. Limiti fissi e interruttori
- Limiti fissi invariati: **OK**. `git diff HEAD --quiet -- bot/risk/hard_limits.py bot/risk/circuit_breakers.py bot/risk/kill_switch.py`
  pulito.
- Nessun limite spostato in configurazione, ambiente o Firebase: **OK** (nessun file di `bot/`, `firebase/` o di configurazione toccato).
- Parametri della dashboard: **NON APPLICABILE**.
- Limiti di G1 sul demo: **NON APPLICABILE** (`demo_binance.py` invariato, f01ba524 = `6c1796e`).
- Pulsante che chiude tutto: **PROBLEMA indiretto (C377)**: il codice non lo tocca, ma un disco pieno, col codice in funzione sulla
  macchina (`4ecc0e06`, senza C360), ferma le chiusure del demo. Lo scaricatore non controlla lo spazio (`scarica_bybit.py:349-419`).

### B. Ordini
- **NON APPLICABILE** per tutti i punti: nessun cliente di Binance, nessuna firma, nessuna chiave; solo GET a `https://api.bybit.com` e
  `https://public.bybit.com/trading/` (`scarica_bybit.py:47-48`, `:76-79`), nessun POST né DELETE; importa solo la libreria standard
  (`:28-42`), niente da `bot/`.

### C. Stato e resilienza
- Ricostruzione da Binance, flussi in tempo reale, candele chiuse del bot, Firebase, orologio: **NON APPLICABILE**.
- Errori dell'interfaccia di Bybit: **OK con resti Bassi**. Attese che crescono da 1 a 60 secondi, 6 tentativi al massimo, nessun ciclo
  infinito (`:82-119`); 403 col paese → si ferma subito (`:97-98`); 429, 5xx, retCode 10002, 10006, 10016 ritentati (`:99-117`); cicli
  limitati (1.000 pagine di funding `:169`, finestre fino al 2020 `:190`, 20 pagine per finestra `:215`, 50 pagine di elenco `:134`).
  Resti: C382 (errori passeggeri trattati come definitivi), C383 (il 403 del paese letto solo nei primi 200 byte).
- La candela del giorno in corso è esclusa (`:208-209`): **OK**.

### D. Separazione fra paper, demo e conto vero
- **OK**. Il programma non legge `DRY_RUN` né chiavi né variabili d'ambiente (nessun `os.environ` nel file); `bybit-scarica` parte con
  `systemd-run` senza `-E`/`--setenv` (`ops/allowlist.example:168`): l'unità di systemd non eredita l'ambiente dell'agente (quello con le
  chiavi, `install_ops_agent.sh:40`). `bybit-prova` e `bybit-esito` girano in primo piano con l'ambiente dell'agente
  (`ops_agent.py:710`, `env=None`), ma non lo leggono e non lo stampano.

### E. Segreti e sicurezza
- **OK**. Nessuna chiave nel codice. Le risposte dell'agente passano dall'oscuramento (`ops_agent.py:262-263`). I file di
  `ops/results/bybit/` non passano dall'oscuramento, ma contengono solo dati pubblici, nomi delle monete, messaggi di Bybit tagliati a 80
  caratteri e nomi di eccezioni (`scarica_bybit.py:104`, `:118`, `:162`, `:318-337`): nel processo non c'è nessun segreto da perdere.
- Il programma gira come root dal codice del branch, come ogni voce `python -m` della lista: chi può spingere sul branch comanda già la
  macchina (mappa, sezione 11). Nessun potere nuovo; un resto Basso sui nomi delle monete usati come nomi di file (C380).
- Permessi delle chiavi di Binance e regole di Firebase pubblicate: **da confermare con Alessio** (invariato, non toccato qui).

### F. Test
- `python3 -m pytest tests/test_bybit_scarica.py tests/test_allowlist_runnable.py -q`: **48 passed in 63 s** (le due voci nuove che
  partono con Python, `bybit-prova` e `bybit-esito`, lanciate davvero: non chiedono argomenti).
- Test dei limiti: `tests/test_risk.py tests/test_sizing.py tests/test_sicurezza_avvio.py`,
  `test_demo_binance.py::test_decisione_4_i_limiti_del_demo_sono_fissi`, `test_conto_vero.py::test_i_limiti_del_conto_vero_sono_fissati`:
  **35 passed**.
- Suite intera `python3 -m pytest tests/ -q`: **3286 passed in 185,8 s**, nessun fallimento.
- Sonde mie (`scratchpad/bybit/sonde.py`, `stima.py`): P1 lucchetto con un processo vivo estraneo → «già in corso», niente fatto, codice 0;
  P2 simbolo `../../../FUORIUSDT` → file scritto fuori dalla cache; P3 retCode 10018 → errore definitivo; P4 bloccato a metà → niente in
  `ops/results`, lucchetto tolto; P5 risposta cambiata (KeyError) → niente in `ops/results`, lucchetto tolto; P6 SIGTERM a metà → il
  lucchetto resta e `--esito` dice «in corso»; stima con 1.200 monete: cache 275 MB, uscita 85 MB, composizione 72 s, memoria 1,4 GB.
- Mancano test per C379, C380, C381 e per «`--solo-prova` non scrive niente» (C385).

## Cosa regge (stesso spazio dei problemi)
- Durante lo scaricamento si scrive solo in `.cache/bybit/` (ignorata, `.gitignore:65`); `ops/results/bybit/` solo da `componi` e
  `_leggimi` alla fine (`:413`, `:417`). Ogni file compresso è scritto nella cache e spostato con `os.replace` (`:260-270`): l'agente non
  può committare un file a metà. Fermato dal paese o da un errore inatteso, in `ops/results` non arriva niente (P4, P5).
- `gzip` senza data (`:268`): rilanciato sugli stessi dati, stessi byte, git non vede niente (test `:121-125`).
- Ripresa: le monete già scaricate si saltano (`:388-390`); un lancio nuovo non riscarica e non fa crescere il repository.
- Due lanci insieme: `--unit=bybit-scarica` fisso, systemd rifiuta la seconda unità finché la prima gira; `--collect` la toglie alla
  fine, anche se fallisce; il lucchetto `in_corso.pid` è una seconda difesa (con i limiti di C379). `bybit-prova` non scrive niente su
  disco (`:427-453`) e può girare accanto.
- L'agente non resta bloccato: `bybit-scarica` torna subito (`--no-block`); `bybit-prova` fa circa 60 richieste, nel caso peggiore
  realistico circa 4-7 minuti (una lettura dell'archivio fino a 60 s, poi la prima chiamata che fallisce 6 volte), sotto i 900 s
  (`ops_agent.py:62`); `bybit-esito` legge due file.
- Priorità bassa come `replay-gate` (`--nice=15`, disco «idle», `ops/allowlist.example:152` e `:168`); circa 16 richieste al secondo,
  lontane dal limite pubblico di Bybit (600 ogni 5 secondi) e su un altro sito rispetto a Binance: nessun effetto sui limiti del bot.
- Cartella `.cache/` ignorata: nessuna modifica «estranea» che faccia scartare file all'agente (`ops_agent.py:474-489`).
- Nessun nome della radice del repository fa ombra alla libreria standard (nessun `.py` alla radice).

## Problemi

### C377, Medio: nessun controllo dello spazio su disco, con il codice senza C360 in funzione
- Dove: `research/bybit/scarica_bybit.py:349-419` (nessun `shutil.disk_usage`); `ops/allowlist.example:168`.
- Scenario: il disco della macchina ha meno di mezzo gigabyte libero (dato che non abbiamo: nessuna risposta `disco` recente in
  `ops/results/`). Lo scaricamento scrive circa 275 MB di cache, 50-85 MB in `ops/results/bybit/` e altrettanti negli oggetti di git. Il
  disco si riempie; il bot in funzione (`4ecc0e06`, senza `6c1796e`) non riesce a salvare lo stato del demo e, come provato il 15 dicembre
  (C360, sonda G8), stop sul conto e pulsante non chiudono le posizioni del demo finché il disco resta pieno.
- Correzione suggerita: (1) **prima del lancio** la voce `disco` (`df -h /`) e lanciare solo con almeno 2 GB liberi; (2) nel programma,
  prima di ogni moneta e prima di `componi`, `shutil.disk_usage(RADICE).free` sotto 2 GB → fermo con un messaggio nello stato
  (`bloccato: poco spazio`), senza scrivere altro.

### Bassi
- **C378** memoria e durata senza tetto: `componi` tiene tutte le righe di un dato in memoria (`:283-302`), 1,4 GB con 5,45 milioni di
  righe di funding; l'unità non ha `MemoryMax` né `RuntimeMaxSec` (`ops/allowlist.example:168`). La macchina ha 15 GB (7 liberi il 2
  ottobre, `ops/results/0441-2ott-memoria-r1.md`): oggi basta. Correzione: `--property=MemoryMax=4G --property=RuntimeMaxSec=12h`, o
  comporre un anno alla volta.
- **C379** lucchetto fragile: `in_corso.pid` controllato e poi scritto (`:352-362`, non atomico); un SIGTERM (`systemctl stop`) o
  un'uccisione per memoria lo lasciano (P6), `--esito` dice «in corso» per sempre (`:463-466`) e, se il numero del processo viene
  riusato, `scarica` esce con 0 senza fare niente (P1). Correzione: `fcntl.flock` sul file (lo libera il sistema alla morte del processo),
  e `--esito` che prova lo stesso blocco.
- **C380** nome della moneta dall'interfaccia usato come nome di file senza controllo (`:149`, `:387`): `../../../X` scrive fuori dalla
  cache come root (P2), un nome assoluto ovunque (`os.path.join`). Serve una risposta falsificata di Bybit su HTTPS. Correzione:
  `re.fullmatch(r"[0-9A-Z]{1,40}USDT", simbolo)` come per l'archivio (`:126`), altrimenti nota e salto.
- **C381** `LEGGIMI.md.tmp` scritto dentro `ops/results/bybit/` (`:335`): se il `git add ops/results` dell'agente cade in quell'istante,
  il file provvisorio va nel commit (tolto al commit dopo). I file per anno arrivano uno alla volta (`:301`): un giro dell'agente a metà
  di `componi` divide l'insieme in due commit; a un lancio nuovo il `LEGGIMI.md` vecchio resta accanto ai file nuovi per un minuto.
  Correzione: provvisorio nella cache come per i file compressi; chi legge i dati controlla prima `LEGGIMI.md`.
- **C382** errori passeggeri di Bybit trattati come definitivi: retCode 10000 (tempo scaduto) e 10018 (limite dell'indirizzo), e ogni
  HTTP diverso da 403, 429 e 5xx, diventano `ErroreApi` (`:104`, `:118`; P3) → file vuoto, mai riprovato (`:398-401`, `:388`): buco nei
  dati, visibile solo nel conteggio e negli ultimi 20 errori di `LEGGIMI.md`. È qualità dei dati (backtest-auditor). Correzione: 10000 e
  10018 fra i ritentati; file vuoto solo per «simbolo sconosciuto».
- **C383** il blocco per paese si riconosce solo nei primi 200 byte della risposta (`:94`, `:97`): se Bybit risponde con la pagina HTML
  normale di CloudFront, «country» arriva dopo circa 300 byte e il 403 diventa «troppe richieste»: 6 attese da 60 s, `bybit-prova` tiene
  l'agente circa 6-7 minuti e dice «errore» invece di «bloccato»; in `scarica` l'errore di rete nell'elenco non è preso (`simboli` prende
  solo `ErroreApi`, `:142`) e il programma esce con una traccia, senza scrivere lo stato. Il test usa un corpo corto in JSON (`test:133`).
  Correzione: leggere fino a 2.000 byte; prendere `ErroreRete` nell'elenco e scriverlo nello stato.
- **C384** testi: «BTC ed ETH» nella descrizione (`:25`, `:428`, `:482`) ma la prova fa solo BTCUSDT (`:440`, come dice la lista);
  «circa un'ora» (`ops/allowlist.example:166`, `:24`): con circa 60.000 richieste a 0,15-0,2 s sono probabilmente 2-4 ore; manca
  `research/bybit/__init__.py` (funziona come pacchetto senza file, ma le altre cartelle della ricerca ce l'hanno).
- **C385** test: niente per il lucchetto (C379), per i nomi (C380), per «niente in `ops/results` prima della fine», per «`--solo-prova`
  non scrive niente», per il 403 in HTML (C383).
- **C386** una spedizione sola di circa 50-85 MB dentro i 120 s del `git push` dell'agente (`ops_agent.py:416`, `:653`): servono almeno
  6 Mbit/s in uscita, la macchina ne ha molti di più. Se il push fallisse a ogni giro, risposte e battito resterebbero sulla macchina (il
  file del pulsante arriva lo stesso, con `fetch` e `rebase`). Da guardare dopo il lancio: il battito su GitHub deve continuare ad avanzare.

## Invarianti modificati
Nessuno. Percorso degli ordini, limiti fissi, demo, conto vero, Firebase e agente della macchina invariati. Nuovo: un lavoro di root in
sottofondo che scrive in `.cache/bybit/` e `ops/results/bybit/` (mappa, sezione 11, corretta in riga).

## Decisioni per Alessio
1. Copiare a mano le tre voci in `ops/allowlist` sulla macchina (come previsto) e, prima di `bybit-scarica`, guardare `disco` (C377).
2. Nessun'altra decisione sui limiti. Restano quelle già aperte: il riavvio che porta sul demo le correzioni del 7, 8 e 16 dicembre
   (con C360 caricato il disco pieno non ferma più le chiusure, e C377 diventa Basso); permessi delle chiavi di Binance; regole di Firebase.

## Domande aperte
1. Sulla macchina quanto disco è libero oggi? Senza il dato, la condizione di C377 resta: `disco` prima di `bybit-scarica`.
2. Servono tutti e quattro i dati nel repository pubblico? Le candele sono la parte più pesante (circa 35 MB su 85 nella stima); se la
   ricerca usa solo il funding, l'uscita scende a circa 30 MB. Lo decide la sessione principale.
3. I file del 2025 e del 2026 finiscono in chiaro nel repository: il periodo chiuso resta una regola dei programmi (`research/src/vault.py`
   taglia i dati che riceve), non del disco. È compito di backtest-auditor dire se basta; lo stesso per i buchi di C382 e per le finestre
   che si fermano al primo vuoto (`:186-199`: una moneta ferma per più di 200 giorni e poi tornata perde la parte vecchia).
4. Gli altri file cambiati nel working tree (`research/programma5/`, `research/programma6/`, prova 257) non sono stati rivisti qui: il
   commit dello scaricatore deve contenere solo i tre file di questa revisione.
