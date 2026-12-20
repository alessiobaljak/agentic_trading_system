# Revisione del 20 dicembre 2026: lo «stato» con il secondo demo e i paper con la tendenza

## Riepilogo e verdetto

**REQUEST CHANGES.** Il diff fa solo letture di Firebase e non stampa chiavi, ma fa fallire **4 test** di `tests/test_stato_audit.py`
(su HEAD 31 passed), e il motivo dei fallimenti è vero: lo «stato» passa i 19.500 caratteri già con i rami nuovi vuoti, e con i rami
pieni come oggi arriva a **19.982 caratteri sui 20.000** che l'agente della macchina tiene (sonda S1). Oltre quel numero l'agente taglia il
mezzo senza dire niente, cioè le righe del primo demo (lo stesso guasto dei problemi 205 e salute-1 del 27 novembre). In più la sezione
nuova dà la diagnosi sbagliata proprio nel caso che serve (chiavi presenti ma rifiutate da Binance, sonda S3). Un Alto (C424), un Medio
(C425), due Bassi (C426, C427). Percorso degli ordini invariato.

## Oggetto

- Branch `claude/brave-albattani-1b12fv`, non committato sopra `510f5ad`.
- File: `scripts/state_snapshot.py` (diff md5 c92f50c1, file 7de533ba; +27 righe), nuovo `tests/test_stato_secondo_demo.py` (666a7b7b).
- Invariati: `bot/`, `firebase/`, `ops/`, `dashboard/`, `.github/` (`git diff HEAD --stat` vuoto); `bot/risk/hard_limits.py` 841f04e6.
- Cosa cambia: cinque sezioni del paper con la funzione esistente (`state_snapshot.py:109-112`: `/paper_g1t`, `/paper_g1tm`,
  `/paper_f5t`, `/paper_f5tc`, `/paper_f5tb`) e la sezione nuova `sezione_secondo_demo` (`:718-737`, chiamata a `:115`) con stato,
  equity, avvio e nomi degli allarmi accesi di `/demo_binance_2`.
- Invarianti coinvolti: nessuno dei limiti; l'invariante dello «stato» (sta nei 20.000 caratteri dell'agente, `scripts/ops_agent.py:61`,
  `:163-170`; ripiego a 19.500, `state_snapshot.py:89`, `:131-139`; test `tests/test_stato_audit.py:266-345`).
- Il file gira come root sulla macchina (comando `stato`, `ops/allowlist.example:25`, `--no-write`).

## Checklist A-F

### A. Limiti fissi e interruttori
- Limiti fissi: OK, invariati (`bot/risk/` non toccato, `hard_limits.py` 841f04e6).
- Limiti in configurazione, ambiente o Firebase: NON APPLICABILE (solo letture per mostrare).
- Parametri della dashboard: NON APPLICABILE.
- Limiti di G1 sul demo: NON APPLICABILE.
- Pulsante che chiude tutto: NON APPLICABILE (lo script non lo tocca; il pulsante del secondo demo resta solo a file, C416).

### B. Ordini
- Tutti i punti: NON APPLICABILE. Nessun cliente di Binance nuovo: `cliente_di_sola_lettura` (`state_snapshot.py:120-123`) invariato e
  le sezioni nuove non lo usano.

### C. Stato e resilienza
- Ricostruzione da Binance, flussi, candele, errori delle interfacce: NON APPLICABILE.
- Firebase che non risponde: OK. `FirebaseClient.get_rtdb` non solleva mai (`bot/core/firebase_client.py:681-702`); lo script è un
  processo a parte e non ferma il bot.
- Rami che mancano o non sono dizionari: OK (sonda S2: stato testo, lista, avvio testo, allarmi lista → righe giuste, nessun errore).
- Campi di forma strana dentro un ramo: PROBLEMA Basso C426 (`equity` non numerica o `rendimento` dizionario → l'eccezione risale da
  `build` e lo «stato» intero non esce; sonda S2).
- Lunghezza della risposta: PROBLEMA Alto C424.
- Diagnosi del secondo demo: PROBLEMA Medio C425.
- Tempi: OK per stima. Diciotto letture in più (tre per ciascuno dei cinque paper, tre per il secondo demo), rami piccoli; lo «stato» di
  oggi dura 50,0 s (`ops/results/0852-20dic-stato-ribilancio.md:7`) contro i 900 s del tetto dell'agente (`ops_agent.py:62`). Non
  misurato sulla macchina.
- Orologio: NON APPLICABILE.

### D. Paper, demo e conto vero
- OK. Solo letture di Firebase; nessuna richiesta a Binance nella sezione nuova; l'indirizzo mostrato è quello scritto dal bot
  all'avvio (`demo_binance.py:1452-1465`).

### E. Segreti
- OK. Si stampano solo: il testo di `stato` (con le chiavi mancanti dice i NOMI delle variabili, `demo_binance_2.py:86`, mai i valori),
  `ora`, `strategia`, `file_della_decisione`, `indirizzo` dell'avvio e i nomi degli allarmi. Il bot non scrive chiavi in questi rami
  (`_ambiente`, `demo_binance.py:1452-1458`; `chiave_di_un_altro_conto` non scrive la chiave, `demo_binance_2.py:112-125`). Dopo,
  l'agente oscura comunque le righe sospette.
- Permessi delle chiavi e regole pubblicate: da confermare con Alessio (come sempre; non cambia qui).

### F. Test
- `python3 -m pytest tests/test_stato_secondo_demo.py tests/test_stato_audit.py tests/test_risk.py tests/test_sizing.py -q`:
  **4 failed, 50 passed** in 1,0 s. Falliscono `test_la_risposta_tipica_sta_nei_20000_caratteri_dell_agente` (`:271`),
  `test_il_vecchio_sistema_e_in_fondo` (`:293`), `test_oltre_il_limite_restano_fuori_prima_le_sezioni_del_vecchio_sistema` (`:318`),
  `test_il_battito_e_il_dry_run_del_bot_sono_in_cima` (`:339`).
- Lo stesso file con lo `state_snapshot.py` di HEAD (copia in `scratchpad/secondo_demo/copia/`): **31 passed**. I quattro fallimenti
  vengono dal diff.
- Suite intera senza `tests/test_stato_audit.py`: **3331 passed, 31 deselected** in 210,8 s. Con il file: 3358 passed, 4 failed.
- Test dei limiti (`test_risk.py`, `test_sizing.py`): passati (dentro i 50 sopra).
- Il test nuovo: PROBLEMA Basso C427.
- Sonde in `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/stato_d2/sonde_stato.py`
  (S1-S3, lanciate con `PYTHONPATH=<radice> python3 -m pytest <sonde> -p no:cacheprovider --rootdir=<radice> -s`).

## Problemi

### C424, Alto: lo «stato» arriva al limite dell'agente e quattro test falliscono
- Dove: `scripts/state_snapshot.py:109-115` (le sezioni nuove), `:89` e `:131-139` (il ripiego), `scripts/ops_agent.py:61`, `:163-170`
  (taglio del mezzo oltre 20.000 caratteri); test `tests/test_stato_audit.py:266-345`.
- Cosa succede: lo «stato» di oggi è di circa 19.180 caratteri (misurato su `ops/results/0852-20dic-stato-ribilancio.md`: 14.969 fino al
  vecchio sistema, 246 della sua testa, 3.965 dei suoi dettagli), sotto i 19.500. Le cinque sezioni nuove sono come quelle di G1 (anche i
  paper nuovi scrivono la prova a secco: log `0851:110-111`, `0855:87-89`), circa 800 caratteri ciascuna, più circa 410 del secondo demo.
  Sonda S1 (dati finti del test con i rami nuovi pieni come `/paper_g1`): il ripiego scatta, i dettagli del vecchio sistema escono, e
  resta un testo di **19.942** caratteri, **19.982** con la riga `[firebase] connesso` che l'agente riceve. Margine: 18 caratteri.
- Scenario concreto: il primo giorno con una riga in più (un errore del primo demo, un allarme, una moneta rifiutata, il testo lungo di
  «conto non vuoto» del secondo demo, che elenca le posizioni, `demo_binance_2.py:177-180`) la risposta passa i 20.000 e l'agente
  taglia il mezzo dal carattere 10.000: sparisce l'inizio di «G1: il demo contro il paper» e poi il resto delle righe del primo demo, senza
  avviso nello «stato». È il guasto chiuso il 27 novembre (salute-1, problema 205). E i test rossi su GitHub sono il guasto del 19 ottobre
  - 27 novembre.
- Perché i test non lo vedono: i dati finti di `tests/test_stato_audit.py:142-180` non hanno i rami nuovi; anche vuoti (righe «spento»)
  bastano a far scattare il ripiego e rompere quattro test.
- Correzione suggerita alla sessione principale:
  1. sezioni corte per i cinque paper nuovi (una o due righe: stato, equity e rendimento, posizioni, ultimo ribilancio; niente prova a
     secco né pesi maggiori, che per quelle strategie si vedono nei confronti), oppure la riga della prova a secco solo prima del primo
     cambio (`st.get("equity") is None`) per tutti i paper (circa 3.000 caratteri in meno);
  2. il testo di `stato` del secondo demo tagliato (per esempio 200 caratteri);
  3. nei dati finti di `tests/test_stato_audit.py` i cinque rami nuovi e `/demo_binance_2` pieni come oggi, con le loro dimensioni in
     `DIMENSIONI_DI_OGGI`; se si accetta che il ripiego scatti ogni giorno (il vecchio sistema è fermo dal 13 ottobre ed è intero in
     `docs/state.md` da GitHub), i test che dicono «il ripiego non è scattato» si cambiano in modo esplicito, tenendo un margine vero
     sotto i 20.000 (per esempio la risposta tipica sotto i 18.500);
  4. di nuovo `python3 -m pytest tests/ -q` intero, con l'esito.

### C425, Medio: con le chiavi rifiutate da Binance la sezione dice «mai partito»
- Dove: `scripts/state_snapshot.py:722-725` (si esce appena lo stato manca, prima di avvio e allarmi) e nessuna lettura di
  `/demo_binance_2/errore`.
- Cosa succede: con chiavi presenti ma rifiutate (401, -2015: chiave sbagliata, del conto vero, limitata a un altro indirizzo), il bot
  scrive l'avvio (`demo_binance.py:1247-1250`, prima di ogni richiesta), poi l'errore delle protezioni (`:1270-1276`) e dopo qualche giro
  l'allarme `errori_ripetuti`; lo stato non lo scrive mai (si scrive solo nella valutazione, nel fermo, con chiavi mancanti o di un altro
  conto). Sonda S3 con il Binance finto che risponde 401: su Firebase ci sono `avvio`, `errore`, `allarmi/errori_ripetuti`; lo «stato»
  stampa «nessuno stato scritto (spento, mai partito, o il bot non è stato riavviato)».
- Scenario concreto: Alessio ha appena salvato le chiavi del secondo demo; se una è sbagliata, lo «stato» lo manda a cercare un riavvio
  che non serve, e l'errore vero resta nascosto. È il caso che la sezione doveva distinguere.
- Correzione suggerita: come il primo demo (`state_snapshot.py:743-748`, `:813-814`): leggere anche `errore`, uscire con «spento» solo se
  mancano stato, avvio, errore e allarmi; stampare sempre avvio e allarmi; aggiungere «ultimo errore» (ora e testo, al massimo 200
  caratteri, già senza firma dal bot) e, se c'è, `fermo`; un test con i quattro casi: chiavi mancanti, chiave di un altro conto, conto
  non vuoto, chiave rifiutata (ramo `errore` senza `stato`).

### C426, Basso: un campo non numerico ferma lo «stato» intero
- Dove: `scripts/state_snapshot.py:727-729` (nuovo) e `:683-695` (la funzione dei paper, riusata per i cinque rami nuovi); preesistente
  anche nel primo demo (`:750-753`).
- Cosa succede: `float()` su `equity` «n/d» o su `rendimento` dizionario solleva; nessuno lo prende in `build` (`:93-142`) e lo «stato»
  esce con l'errore, senza righe. Sonda S2. Il bot scrive sempre numeri, quindi capita solo con un dato scritto a mano o da un altro
  programma; ma è il criterio chiesto («una forma strana non ferma lo stato»), e la sezione del conto vero ha già la regola contraria
  (`:941-943`, «un dato rotto non ferma lo stato»).
- Correzione suggerita: il corpo della sezione nuova in un `try` che rende «dati del secondo demo non leggibili (TipoErrore)»; meglio,
  una funzione in `build` che fa lo stesso per ogni sezione.

### C427, Basso: il test nuovo controlla il sorgente, non l'uscita
- Dove: `tests/test_stato_secondo_demo.py:31-37` (`inspect.getsource(s.build)` cerca le stringhe dei rami).
- Cosa manca: non vede l'ordine, la lunghezza (C424) né la diagnosi senza stato (C425); il titolo con «al 50%» è scritto a mano (si può
  prendere da `avvio.strategia`, come il resto, C423).
- Correzione suggerita: usare `_stato` di `tests/test_stato_audit.py` con i rami nuovi pieni e controllare titoli, ordine, lunghezza e i
  quattro casi di C425.

### Cosa regge
- Solo letture: nella sonda S1 il Firebase finto non registra scritture (`fb.scritture == []`); niente file, niente comandi, niente
  Binance nelle sezioni nuove.
- Nessuna chiave: i campi stampati non la contengono (sezione E).
- Rami che mancano o hanno un tipo strano (testo, lista): righe giuste, nessun errore (S2).
- Gli interruttori nominati esistono (`ops/paper_g1t_acceso`, `paper_g1tm_acceso`, `paper_f5t_acceso`, `paper_f5tc_acceso`,
  `paper_f5tb_acceso`), e i titoli sono giusti: F5TC tetto 30% (`f5.py:1015-1022`), F5TB 50% (`:1035-1039`); il secondo demo usa
  `data/paper_f5tb.json` (`demo_binance_2.py:58`).
- Gli allarmi spenti non compaiono: il bot li cancella scrivendo `None` (`demo_binance.py:793`), e la sezione mostra solo quelli con un
  valore.
- Con chiavi mancanti, chiave di un altro conto o conto non vuoto la sezione dice già la cosa giusta, perché in quei tre casi il bot
  scrive lo stato (`demo_binance.py:1243-1246`; `demo_binance_2.py:141-142`, `:183-184`).

## Invarianti modificati
Nessuno del percorso degli ordini. Cambierebbe l'invariante dello «stato» (sta nei 20.000 caratteri dell'agente senza tagli): con il diff
il margine scende a 18 caratteri (C424).

## Decisioni per Alessio
Nessuna nuova. Restano quelle del secondo demo (rapporto `reviews/reports/2026-12-20-secondo-demo.md`).

## Domande aperte
1. Va bene che, da questo commit in poi, lo «stato» della macchina lasci fuori ogni giorno i dettagli del vecchio sistema (fermo dal 13
   ottobre, intero in `docs/state.md` fatto da GitHub)? Se sì, i test che dicono «il ripiego non scatta» si cambiano in modo esplicito
   (C424, punto 3); se no, le sezioni nuove vanno accorciate abbastanza da restare sotto i 19.500.
2. Il secondo demo, dopo il riavvio delle 10:45 UTC, non ha scritto la riga d'avvio: questo diff non lo spiega (con chiavi mancanti, chiave
   di un altro conto o interruttore assente la riga non c'è; con chiave rifiutata ci sarebbe). Lo «stato» corretto lo dirà; finché non
   è sulla macchina, la sessione principale sa se la versione in funzione contiene `demo_binance_2.py` e la sua chiamata in `main.py`?

## Secondo giro (20 dicembre 2026)

### Riepilogo e verdetto
**APPROVE** per il commit. Nessun Bloccante, Alto o Medio. C424 e C425 chiusi; C426 chiuso per le sezioni nuove (resta, preesistente, nella
funzione dei paper vecchi e nel primo demo); C427 in parte (due mutazioni vive, sotto). Percorso degli ordini invariato.

### Oggetto
- Non committato sopra `510f5ad`: `scripts/state_snapshot.py` 1f97a009, `tests/test_stato_audit.py` ca554e20, `tests/test_stato_secondo_demo.py`
  8352ec2c; diff dei due file tracciati md5 b5cd48d4. Invariati `bot/`, `firebase/`, `ops/`, `dashboard/`, `.github/`.
- I cinque paper nuovi sono una riga ciascuno (`PAPER_TENDENZA`, `sezione_paper_tendenza`, `state_snapshot.py:717-743`, chiamata a `:111`);
  la sezione del secondo demo legge sempre stato, avvio, errore e allarmi e taglia stato ed errore a 200 caratteri (`:746-764`, chiamata a
  `:114`); `_numero_o_none` (`:721-726`) per i numeri, distinto dal `_numero` booleano più in basso (`:893` e seguenti).
- Domanda aperta 1: la sessione principale risponde sì (lo «stato» della macchina lascia fuori ogni giorno i dettagli del vecchio
  sistema; interi in `docs/state.md` da GitHub). Non tocca il percorso degli ordini né i limiti: non serve Alessio. I test lo dicono
  in modo esplicito (`tests/test_stato_audit.py:271-279`, `:298`, `:320-323`, `:347`).

### Checklist (cambia solo C ed F; A, B, D, E come al primo giro)
- C, lunghezza: OK. Sonda S1 (rami nuovi pieni come `/paper_g1`, secondo demo pieno): 16.475 caratteri all'agente, circa 3.500 di margine
  sui 20.000, nessun taglio. Sonda S4 (testi lunghissimi: stato dei paper di 500 caratteri, stato ed errore del secondo demo di 2.000,
  12 allarmi): 17.246, nessun taglio. Stima sulla risposta vera di oggi (`0852`): circa 16.200-16.600.
- C, diagnosi: OK. Sonda S3 (Binance finto che risponde 401, -2015): «stato: non scritto», avvio con file della decisione e indirizzo,
  «ultimo errore» con il -2015, `errori_ripetuti` acceso.
- C, forme strane: OK per le sezioni nuove (S5: NaN, testo, lista, dizionario, infinito, rami non dizionari: nessun errore). Resta,
  preesistente, `sezione_paper_f5` con `equity` non numerica (S2 sul ramo `/paper_f5tb` passato a quella funzione), che oggi i rami nuovi
  non usano più.
- C, sola lettura: OK (`fb.scritture == []` in S1 e S4).
- E: OK; l'errore stampato è quello che il bot scrive già senza firma (`demo_binance.py:1275`), lo stesso che il primo demo mostra
  (`state_snapshot.py:813-814` del primo giro).
- F: `tests/test_stato_secondo_demo.py`, `tests/test_stato_audit.py`, `tests/test_risk.py`, `tests/test_sizing.py`,
  `tests/test_demo_binance_2.py`: **79 passed**. Suite intera `python3 -m pytest tests/ -q`: **3364 passed** in 214,8 s, nessun fallimento.
  Mutazioni su `scratchpad/secondo_demo/copia/`: M1 (uscita con il solo stato vuoto), M2 (errore non tagliato), M3 (`float` al posto di
  `_numero_o_none`) prese; M4 (stato del secondo demo non tagliato) e M5 (righe dei paper nuovi lunghe 700 caratteri in più ciascuna) vive.

### Problemi
- C424 Alto: CHIUSO (S1, S4; test rossi tornati verdi).
- C425 Medio: CHIUSO (S3; test `test_chiavi_rifiutate_senza_stato_si_vedono_avvio_errore_e_allarmi`).
- C426 Basso: chiuso per le sezioni nuove; resta preesistente in `sezione_paper_f5` (`:683-695`) e nel primo demo (`:750-753`).
- C427 Basso: in parte. Il test della lunghezza (`tests/test_stato_audit.py:266-279`) usa dati finti senza i cinque rami nuovi e senza
  `/demo_binance_2`, e nessun test controlla il taglio dello stato del secondo demo: M4 e M5 vive. Oggi il margine è largo (circa
  3.500 caratteri), quindi non ferma il commit. Correzione suggerita per il backlog: riempire quei rami in `_dati()` con le
  dimensioni di oggi e aggiungerli a `DIMENSIONI_DI_OGGI`; un'asserzione sul taglio dello stato a 200 caratteri.

### Invarianti modificati
Nessuno del percorso degli ordini. L'invariante dello «stato» cambia in modo dichiarato: ripiego ogni giorno, risposta tipica sotto i
18.000 caratteri (test).

### Decisioni per Alessio
Nessuna.

### Domande aperte
1. (Dal primo giro, ancora aperta) Il secondo demo, dopo il riavvio delle 10:45 UTC, non ha scritto la riga d'avvio: con chiavi mancanti,
   chiave di un altro conto o interruttore assente la riga non c'è; con chiave rifiutata ci sarebbe. La sezione corretta ora distingue i
   casi; la sessione principale sa se la versione in funzione contiene `demo_binance_2.py` e la sua chiamata in `main.py`?

