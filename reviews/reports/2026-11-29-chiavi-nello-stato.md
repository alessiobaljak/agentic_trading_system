# Revisione del 29 novembre 2026: le chiavi del conto vero nella risposta «stato»

### Riepilogo e verdetto

**REQUEST CHANGES** (un Medio, due Bassi; nessun Bloccante, nessun Alto).

Sulla fuga dei segreti la modifica è pulita: la riga si costruisce solo con testi fissi e due valori vero/falso, mai il valore, un
pezzo o la lunghezza; l'eccezione porta nel testo solo il nome della classe; l'oscuramento dell'agente della macchina lascia la riga
intatta; non si chiama Binance; non cambia altro. Il problema è un altro: la stessa funzione gira anche su GitHub (ogni 2 ore e a
ogni push che tocca `scripts/state_snapshot.py`, cioè anche con questo commit) e lì scrive in `docs/state.md` che le chiavi sono
**assenti**, che è falso per la macchina. È proprio la domanda del proprietario: una risposta sbagliata in uno dei due posti dove
esce. La correzione è di tre righe (la stessa guardia di `riga_della_macchina`) più un test.

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, modifica non committata su `012241c`.
- Impronte (md5, prime 8 cifre): `scripts/state_snapshot.py` **fa505d28**, `tests/test_stato_audit.py` **c0bf4fa3** (uguali a quelle del
  brief, controllate). `git status`: solo questi due file cambiati.
- Cosa cambia: `riga_chiave_conto_vero` nuova (`scripts/state_snapshot.py:889-902`); funzione interna `_chiavi` in `sezione_conto_vero`
  (`:923-927`); la riga in fondo ai due ritorni, prima della riga vuota (`:933`, `:961`). Test nuovo
  `tests/test_stato_audit.py:611-625`.
- Invarianti coinvolti: nessuno del percorso degli ordini. Tocca la regola «nessuna chiave in risposte che finiscono nel repository
  pubblico» (checklist E).

### Checklist A–F

**A. Limiti fissi e interruttori**
- `bot/risk/hard_limits.py`, configurazione, Firebase, limiti del demo, pulsanti: NON APPLICABILE (file non toccati; `git status`).

**B. Ordini**
- Tutti i punti: NON APPLICABILE. La funzione legge solo due attributi di `settings` (`state_snapshot.py:893-895`); nessuna richiesta,
  né a Binance né a Firebase (prova a mano 1).

**C. Stato e resilienza**
- Errori: OK. `_chiavi` prende ogni eccezione e scrive solo `type(exc).__name__` (`:924-927`); lo stato non si ferma. Provato con un
  `getattr` e un `str` che sollevano con il segreto nel messaggio: nella riga va solo `RuntimeError` / `ValueError` (prova 1).
- Lunghezza della risposta: OK. La riga aggiunge circa 130 caratteri; l'ultima risposta «stato» (`ops/results/0790-29nov-stato-ribilancio-1000.md`)
  è di 19.363 caratteri con l'intestazione; oltre i 19.500 escono prima le sezioni del vecchio sistema (`state_snapshot.py:126-134`).
- Gli altri punti: NON APPLICABILE.

**D. Separazione fra paper, demo e conto vero**
- NON APPLICABILE: nessun cliente, nessun indirizzo. La riga non dice niente su `DRY_RUN` (resta la riga del bot in cima, `sezione_del_bot`).

**E. Segreti e sicurezza**
- Nessun valore, pezzo o lunghezza nella riga: OK. `chiave` e `segreto` sono `bool` (`:894-895`); i tre testi possibili sono fissi
  (`:896-902`); il valore non entra mai in una f-string. Prova 1 con un segreto finto di 36 caratteri: nessun pezzo di 4 caratteri e
  non «36» nella riga e nell'intera sezione, nei due ritorni (l'unico «pezzo» trovato è «segr/egre/gret/reto», che viene dalla parola
  «il segreto» del testo fisso, non dal valore).
- Eccezione: OK (sopra, checklist C).
- Oscuramento dell'agente (`scripts/ops_agent.py:56-146`): OK, `redact` lascia uguali le quattro righe possibili e quella dell'errore
  (prova 2); quindi sulla macchina la riga arriva intera e non diventa «[OSCURATO]».
- Verità della riga: **PROBLEMA** C276 (su GitHub dice «assenti»), C277 (cosa vuol dire «ambiente del bot»).
- Permessi delle chiavi e limite all'indirizzo: «da confermare con Alessio», come prima; la riga lo dice («non dice se valgono né quali
  permessi hanno», `:897`).

**F. Test**
- `python3 -B -m pytest tests/test_stato_audit.py tests/test_conto_vero.py -q -p no:cacheprovider`: **127 passed in 9,49 s**.
- In più gli altri file che leggono la sezione: `tests/test_conto_vero_g1.py tests/test_pesi_g1_oggi.py tests/test_funding_demo_paper.py`:
  **57 passed in 1,71 s**.
- Suite intera `python3 -B -m pytest tests/ -q -q -p no:cacheprovider -x`: **uscita 0, nessun fallimento** (con `-x` si sarebbe
  fermata al primo); il numero dei test non è stampato per il doppio `-q` (errore mio nel comando): non lo dichiaro.
- Copertura: **PROBLEMA** C278 (il test copre la funzione, non la sezione, non l'eccezione, non GitHub).
- Test dei limiti fissi: NON APPLICABILE (limiti non toccati); passano nella suite intera.

### Problemi

**C276 — Medio. Su GitHub la riga dice «assenti» e finisce in `docs/state.md`.**
- Dove: `scripts/state_snapshot.py:889-902` (nessuna guardia per GitHub), chiamata da `build()` (`:112`); `.github/workflows/snapshot.yml:31-38`
  passa solo i due segreti di Firebase e lancia `python -m scripts.state_snapshot --publish-controllo`, che scrive `docs/state.md`
  (`state_snapshot.py:1769`) e lo committa (`snapshot.yml:46-56`); parte ogni 2 ore e a ogni push che tocca `scripts/state_snapshot.py`
  (`snapshot.yml:7-13`), quindi anche subito dopo questo commit.
- Prova: con `GITHUB_ACTIONS=true` e le chiavi vuote, `sezione_conto_vero` restituisce
  `- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **assenti**` (prova 1).
- Scenario: il proprietario ha chiesto proprio se la chiave è sulla macchina. La macchina risponde «presenti» in `ops/results/`,
  mentre `docs/state.md` (il primo documento da leggere, `CLAUDE.md`) dice «assenti» nella riga che nomina «l'ambiente del bot».
  Una sessione che legge `docs/state.md` risponde «no, non c'è»; il proprietario crea una chiave nuova (magari con permessi sbagliati)
  o si conclude che il conto vero non può partire. Nessun ordine sbagliato, ma un dato falso sul conto vero scritto ogni 2 ore.
- Precedente nello stesso file: `riga_della_macchina` (`:327-328`) su GitHub scrive «non letta qui (lo stato lo fa GitHub)».
- Correzione suggerita alla sessione principale: in `riga_chiave_conto_vero`, prima di leggere, se
  `os.environ.get("GITHUB_ACTIONS") == "true"` restituire per esempio
  `- chiavi del conto vero: non lette qui (lo stato lo fa GitHub): se ci sono lo dice la risposta «stato» della macchina`;
  test con `monkeypatch.setenv("GITHUB_ACTIONS", "true")` e chiavi finte impostate: la riga non contiene né «presenti» né «assenti» né
  il valore.

**C277 — Basso. «Nell'ambiente del bot» è l'ambiente del processo dello stato, non quello del bot che gira.**
- Dove: `scripts/state_snapshot.py:890`, `:902`. Sulla macchina la riga legge `settings` del processo lanciato dall'agente
  (`ops/allowlist.example:25`), che ha l'ambiente del servizio dell'agente (`scripts/install_ops_agent.sh:40`, preso al suo avvio) più
  ciò che `load_dotenv()` aggiunge dal file (`bot/config.py:55-56`, senza sovrascrivere). Il bot invece le legge al suo avvio
  (`bot/config.py:108-109`; il conto vero da `os.environ`, `bot/portafoglio/conto_vero.py:453`).
- Scenario: chiavi aggiunte al file dopo l'ultimo riavvio del bot → la riga dice «presenti», il bot non le ha finché non riparte;
  chiavi tolte dal file → la riga può dire ancora «presenti» se l'agente era partito con loro. Di poco: valori di soli spazi → la riga
  dice «assenti» (`.strip()`, `:894-895`), il conto vero li prenderebbe per buoni (`conto_vero.py:454`, `if k and s`).
- Correzione suggerita: testo più preciso, per esempio «nel file dell'ambiente della macchina (il bot le legge al suo avvio: valgono
  dal prossimo riavvio se aggiunte dopo)»; oppure lasciare così, sapendolo. Non blocca.

**C278 — Basso. Il test copre solo la funzione.**
- Dove: `tests/test_stato_audit.py:617-625`. Non controlla che la riga sia nei due ritorni di `sezione_conto_vero` e prima della riga
  vuota, né il ramo dell'eccezione (solo il nome della classe, mai il messaggio), né GitHub (C276). Il controllo
  `str(len(segreto)) not in r` passa da solo («21» non compare comunque nel testo fisso).
- Correzione suggerita: un test con `_FbSemplice({})` e uno con uno stato, `monkeypatch.setattr(ss.settings, "BINANCE_API_KEY", finta)`
  e `BINANCE_API_SECRET`: la riga c'è come penultima, il valore non compare in `"\n".join(righe)`; un test con `monkeypatch.setattr(ss, "settings", Rotto())`,
  dove `Rotto.__getattr__` solleva con il valore finto nel messaggio: nella sezione c'è `non lette (RuntimeError)` e non il valore; il test di C276.

### Invarianti modificati

Nessuno. Limiti fissi, ordini, pulsanti, separazione paper/demo/vero invariati; i file del percorso degli ordini non sono toccati.

### Decisioni per Alessio

- Nessuna nuova sulla modifica. Restano fuori dal codice, come prima: le chiavi del conto vero senza permesso di prelievo e (se
  possibile) limitate all'indirizzo della macchina; oggi «non limitate» (sua risposta del 7 novembre). La riga nuova dice solo se ci
  sono, non questo.
- Numerazione: in questo rapporto ho adottato la proposta della lettera dell'area (C276-C278). Da confermare (o da decidere) per i
  rapporti dopo.

### Domande aperte

- Nessuna sul codice. Una sulla risposta al proprietario: la sua domanda era «era già presente nella macchina?». Questa riga dirà se
  c'è **oggi** nel file della macchina, non da quando né se è la stessa di prima; e se le chiavi sono state messe dopo l'ultimo riavvio,
  il bot non le ha ancora (C277). La risposta al proprietario va detta con questi limiti.

### Prove a mano (testo; cartella di lavoro `rev29nov/`)

1. `prova_chiavi.py` (con `PYTHONPATH` alla radice, `import tests.conftest` in testa): quattro casi della funzione, eccezione da
   `getattr` e da `str` con il valore nel messaggio, sezione con e senza stato con le chiavi finte in `ss.settings`, poi
   `GITHUB_ACTIONS=true` con chiavi vuote. Esito: presenti / incomplete (chiave) / incomplete (segreto) / assenti (spazi) / assenti
   (None); eccezioni con solo il nome della classe; riga penultima nei due ritorni, ultima vuota, nessun pezzo del valore; su GitHub
   «**assenti**» (C276).
2. `redact` di `scripts/ops_agent.py` sulle quattro righe e su quella dell'errore: testo uguale in tutti e cinque i casi.

## Riesame (29 novembre 2026)

**Verdetto: REQUEST CHANGES per il commit** (un Medio nuovo, C279, nel test; il codice va bene così).

- Impronte: `scripts/state_snapshot.py` **00be7fc3**, `tests/test_stato_audit.py` **ed90f26e** (controllate), su `012241c`; cambiati solo
  questi due file.
- **C276 chiuso**: `riga_chiave_conto_vero` con `GITHUB_ACTIONS` uguale a «true» risponde «non lette qui (lo stato lo fa GitHub)»
  prima di leggere qualunque cosa (`state_snapshot.py:895-896`); test `tests/test_stato_audit.py:627-631`.
- **C278 chiuso**: test della riga come penultima nei due ritorni, prima della riga vuota, e del ramo dell'errore, che porta solo
  `ValueError` e non il messaggio con il valore finto (`tests/test_stato_audit.py:634-654`). Il test sostituisce la funzione con
  `monkeypatch` (`_chiavi` la chiama per nome, quindi la sostituzione vale); il valore vero resta coperto dal primo test.
- **C277 accettato come scritto**: la docstring lo dice (`state_snapshot.py:891-893`); la riga visibile dice ancora «nell'ambiente del
  bot», quindi la risposta al proprietario va data con il limite (domanda aperta sopra).
- Segreti: nessun cambiamento rispetto al primo giro; il testo per GitHub non contiene nomi che l'oscuramento tocchi.

**C279 — Medio. Il primo test fallisce sui test di GitHub.**
- Dove: `tests/test_stato_audit.py:617-622` (`test_riga_chiave_conto_vero_dice_solo_presenti_o_assenti`) non toglie `GITHUB_ACTIONS`.
  GitHub la mette sempre a «true» e lancia `python -m pytest tests/ -q -rs` (`.github/workflows/tests.yml:38`): con la guardia di C276
  la funzione risponde «non lette qui» e `assert "presenti" in r` fallisce.
- Prova: `GITHUB_ACTIONS=true python3 -B -m pytest tests/test_stato_audit.py tests/test_conto_vero.py -q -p no:cacheprovider` →
  **1 failed, 128 passed** (`tests/test_stato_audit.py:621`). Senza la variabile: i cinque file della sezione, **186 passed**.
- Scenario: dopo il commit il flusso dei test di GitHub diventa rosso; dal 19 ottobre al 27 novembre è già successo che restasse rosso
  senza che nessuno se ne accorgesse, e un fallimento vero dopo resterebbe nascosto.
- Correzione: prima riga del test `monkeypatch.delenv("GITHUB_ACTIONS", raising=False)` (con il parametro `monkeypatch`), come gli altri
  test dello stesso file (`:239`, `:364`); lanciare i file anche con `GITHUB_ACTIONS=true`. Con questa sola riga e l'impronta nuova di
  `tests/test_stato_audit.py` il commit è da APPROVE; senza, resta REQUEST CHANGES.
- Suite intera dichiarata dalla sessione principale: 3138 passati (non rilanciata da me in questo riesame; i cinque file sì).

Invarianti modificati: nessuno. Decisioni per Alessio e domande aperte: come sopra.
