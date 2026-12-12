# Conto vero: la ripartenza da sola dopo lo stop, secondo giro (12 dicembre 2026)

Revisore: live-path-reviewer. Rapporto non committato (lo committa la sessione principale, se vuole). Primo giro:
`reviews/reports/2026-12-12-conto-vero-ripartenza-e-mancanti.md` (REQUEST CHANGES per C350 e C351, Alti).

### Riepilogo e verdetto

**APPROVE per il commit** (non per l'accensione del conto vero, che resta con la lista del primo giro).
- **C350 chiuso.** Il pulsante premuto durante il fermo dello stop, dalla dashboard o dal file `ops/conto_vero_chiudi_tutto`, ora
  segna il fermo (`pulsante`), lo salva nel file e lo scrive su Firebase. La ripartenza da sola non parte più. Serve il «riparti» in due
  passi del proprietario, che dopo funziona ancora. La dashboard mostra, durante il fermo dello stop, il pulsante «Tieni fermo».
- **C351 chiuso.** Nella ripartenza da sola il pavimento del 65% conta sempre. Un numero nuovo nel file del capitale, o il file tolto,
  non la fa più passare. Il capitale in attesa resta per il «riparti» del proprietario.
- Nessun Bloccante, nessun Alto nuovo. Tre Bassi nuovi:
  - C357: il comando della dashboard si consuma prima che il segno sia salvato. Se il processo cade in quell'attimo, il «Tieni fermo»
    si perde e la dashboard lo mostra come preso.
  - C358: testi.
  - C359: test.
- Restano fuori da questo commit, come concordato: C352, C353 (in parte), C354, C355, C356.

Test eseguiti:
- `python3 -m pytest tests/test_conto_vero.py tests/test_conto_vero_f5.py tests/test_conto_vero_g1.py tests/test_demo_binance.py -q`:
  **265 passed in 7,80 s**, nessun fallimento.
- Limiti fissi e avvio (`tests/test_risk.py tests/test_sizing.py tests/test_sicurezza_avvio.py tests/test_strategie_restano_accese.py`):
  **36 passed**.
- Tipi della dashboard (`tsc --noEmit`): esito 0, nessun errore.
- La suite intera non l'ho rilanciata (la sessione dice 3224 passati).

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, HEAD `fa44bf7`. Il percorso in HEAD è uguale a quello del primo giro:
  `git diff d374ad7 HEAD -- bot/ tests/ firebase/ dashboard/ scripts/ ops/` è vuoto.
- La modifica non è committata. Il working tree è uguale alla patch `reviews/in_attesa/2026-12-12-ripartenza-da-sola.patch`: md5 di
  `git diff` = md5 della patch = bec36b59, 342 righe tutte e due.
- File toccati (impronte md5, da HEAD al working tree):
  - `bot/portafoglio/conto_vero.py`: d77613f1 → 55046cf2;
  - `bot/portafoglio/demo_binance.py`: 623c421f → 90723b3a, solo il testo dell'avviso del fermo;
  - `tests/test_conto_vero_f5.py`: c4a179ef → 4366fa8a;
  - `dashboard/app/components/strategie/ComandiContoVero.tsx`: 5843cd76 → c87845ab;
  - `dashboard/app/lib/strategie.ts`: 4047ccb8 → 2cf7edcb.
- Invariati: `bot/risk/` (`hard_limits.py` 841f04e6), `bot/main.py` 6448c1a2, `bot/config.py`, `firebase/`, `scripts/`, `ops/`,
  `test_conto_vero.py` 41f72d74, `test_conto_vero_g1.py` 4f461c71, `test_demo_binance.py` fb1236ab.
- Codice nuovo rispetto al primo giro:
  - `protezioni` (`conto_vero.py:800-805`) azzera `_pulsante_visto` prima e dopo il giro.
  - `_comando` (`:878-884`) e `_comando_file` (`:870-876`) lo accendono quando vedono il pulsante.
  - `_da_fermo` (`:807-829`), con un fermo già acceso, scrive `fermo["pulsante"]` (`:808-814`).
  - `_ripartenza_da_sola_dovuta` (`:839`) rifiuta con `pulsante`.
  - `_riparti_ammesso` (`:906-922`) toglie per il controllo `capitale_in_attesa` anche nella ripartenza da sola e ne tiene l'esito.
  - `_dopo_il_fermo`: nel demo (`demo_binance.py:1416-1418`) il testo di prima; nel conto vero (`conto_vero.py:886-890`) il testo
    nuovo. L'avviso del fermo lo usa (`demo_binance.py:1149-1150`).
  - Dashboard: blocco «Tieni fermo» (`ComandiContoVero.tsx:179-190`); tipo `Fermo` con `pulsante` e `ripartenza_da_sola_rifiutata`
    (`lib/strategie.ts:146-147`).
  - Test: `test_c350_*` (dashboard e file), `test_c351_*` (250 e file tolto), `test_l_avviso_dello_stop_*`
    (`tests/test_conto_vero_f5.py:661-701`).
- Invarianti coinvolti: il pulsante che chiude tutto; il «riparti» solo dal proprietario in due passi; il pavimento del 65%;
  «nessun file del repository fa ripartire il conto vero».

### Le prove del revisore

Sonde nello scratchpad (`.../scratchpad/rip/sonde_rip.py` del primo giro, `sonde_rip2.py` di questo), mai nel repository. Usano la
classe e il Binance finto dei test.

| Sonda | Cosa | Esito |
|---|---|---|
| S1 (primo giro) | pulsante della dashboard durante il fermo dello stop | ora resta fermo giovedì; 0 ordini il lunedì (la sonda, scritta per mostrare il buco, ora cade): **C350 chiuso** |
| S1b (primo giro) | il file `chiudi` durante il fermo | resta fermo giovedì: **C350 chiuso** |
| S4 (primo giro) | sotto il pavimento, file del capitale a 250 lo stesso giorno | rifiutata giovedì, 0 ordini il lunedì, capitale della fase 280: **C351 chiuso** |
| R1 | S1, poi il «riparti» in due passi del proprietario | fermo fino al lunedì M2 con 0 ordini; il segno arriva su Firebase; dopo il «riparti» riparte e compra al lunedì M3 (2 ordini): giusto |
| R2 | S1b fino al lunedì | fermo, `pulsante` segnato, 0 ordini: giusto |
| R3 | S4, poi il «riparti» del proprietario | rifiutata e `capitale_in_attesa` rimesso a 250; il «riparti» del proprietario passa: giusto |
| R4 | pulsante scritto prima di mezzanotte, letto al primo giro del giorno dopo | segnato prima del controllo della ripartenza; resta fermo: giusto |
| R5 | pulsante premuto con il conto non ancora vuoto | segnato; poi il conto si svuota; niente ripartenza: giusto |
| R6 | le scritture su Firebase non arrivano al momento del segno | il comando resta vero (non consumato), il segno sta nel file; con Firebase di nuovo il fermo si riscrive con `pulsante`; fermo al lunedì: giusto |
| R7 | il processo cade fra il consumo del comando e il salvataggio del segno (simulato con `salva` che cade una volta) | comando già falso, segno su Firebase ma **non nel file**; dopo il riavvio **riparte da solo** giovedì: **C357** |
| R8 | «Tieni fermo» subito dopo la ripartenza (fermo già tolto) | fermo nuovo «pulsante della dashboard»; 0 ordini il lunedì: giusto |
| R9 | file del capitale cambiato il giorno prima dello stop, stop sotto il pavimento | rifiutata: giusto |
| R10 | sopra il pavimento, file a 250 lo stesso giorno | riparte (pavimento rispettato); il lunedì fase nuova a 250, 2 ordini: come previsto (il file è un limite più basso) |
| R11 | spento dopo lo stop (conto vuoto, nessuna richiesta), file `chiudi` scritto da spento, riacceso il venerdì | al primo giro dopo la riaccensione il file si legge prima del controllo; resta fermo: giusto |
| R12 | testo dell'avviso dello stop del conto vero | «riparte da solo dal giorno dopo [...] per tenerlo fermo premi «Chiudi tutto»»: il nome del pulsante non è quello della dashboard (C358 a) |

Mutazioni sulla copia separata. Per farla: file tracciati estratti con `git archive`, patch applicata con `git apply`, impronte uguali
(55046cf2, 4366fa8a). Comando: `tests/test_conto_vero_f5.py tests/test_conto_vero.py`, tolti 4 test che nella copia cadono per
l'ambiente (git, dashboard, regole).
- **Prese** (cadono i test nuovi):
  - MA (niente segno nel fermo);
  - MB (segno non letto dalla ripartenza);
  - MC (pulsante della dashboard non visto);
  - MD (file non visto);
  - ME (pavimento non forzato nella ripartenza da sola);
  - MJ (esito non registrato);
  - MK (testo di prima).
- **Non prese**:
  - MG (segno senza salvataggio subito): conta solo con una caduta, R7;
  - MH (segno senza scrittura su Firebase): la dashboard continuerebbe a mostrare «Tieni fermo»;
  - MF (capitale in attesa non rimesso): quasi equivalente, perché `_fase_dal_saldo` lo rimette al giro dopo;
  - MI (niente azzeramento all'inizio delle protezioni): equivalente, perché c'è già l'azzeramento alla fine;
  - M3 e M5 del primo giro, ancora vive (C355 a, fuori da questo commit).
- Impronta della copia rimessa uguale.

### Checklist A–F (per la modifica)

**A. Limiti fissi e interruttori**
- Valori di `bot/risk/hard_limits.py` invariati: **OK** (841f04e6, non nel diff).
- Nessun limite spostato in configurazione, ambiente o Firebase: **OK**. Il segno `pulsante` vive nel file di stato. Su Firebase va
  solo per la dashboard: il bot non lo rilegge da lì (R7 lo mostra).
- Parametri della dashboard (`user_risk_settings`): **NON APPLICABILE**.
- Limiti propri del demo e del conto vero come costanti: **OK**. `conto_vero.py:141-165` è invariato salvo `RIPARTENZA_DA_SOLA`. Il demo
  ha cambiato solo il testo, e il suo avviso è identico a prima.
- Pulsante che chiude tutto anche con Firebase muto: **OK** (C350 chiuso).
  - Il file `ops/conto_vero_chiudi_tutto` vale senza Firebase, anche da spento alla riaccensione (R2, R11).
  - Il pulsante della dashboard vale durante il fermo (R1, R4, R5) e anche con le scritture ferme (R6).
  - Resta il Basso C357: una caduta del processo nell'attimo fra consumo e salvataggio.

**B. Ordini**: **NON APPLICABILE**. Nessuna riga che manda ordini è cambiata. Le chiusure del fermo sono quelle di sempre (S1 e R5:
«solo riduzione» come prima).

**C. Stato e resilienza**
- Conto e ordini riletti da Binance prima di ripartire: **OK**, invariato (R5).
- Il segno nel file locale prevale: Firebase non lo riporta nello stato, quindi una scrittura falsa su Firebase non fa ripartire niente.
  Sul segno: **OK** con C357.
- Una scrittura su Firebase che fallisce non blocca le chiusure: **OK** (R6: segno nel file, comando lasciato vero e riletto, fermo
  riscritto quando Firebase torna).
- Errori di Binance dopo il segno: **OK**. Il segno si salva subito (`conto_vero.py:813`), prima delle letture del fermo che possono
  dare i limiti di Binance. Anche il ramo dei limiti del demo salva (`demo_binance.py:1460-1467`).
- Candele chiuse, orologio: **NON APPLICABILE**.

**D. Separazione fra paper, demo e conto vero**: **OK**, invariata. Il demo non ha la ripartenza da sola e il suo testo è uguale a prima.
`ClienteVero` resta solo su `fapi.binance.com`, spento senza interruttore o con `DRY_RUN` vero.

**E. Segreti e sicurezza**
- Nella modifica: **OK** (nessuna chiave; i testi non contengono dati del conto oltre al motivo).
- La dashboard scrive lo stesso comando di «Chiudi tutto» (`commands/conto_vero_chiudi_tutto`): nessun comando nuovo da aprire nelle
  regole. `test_la_dashboard_scrive_gli_stessi_comandi_che_il_bot_legge` e il test di guardia del 54 passano.
- Chiavi senza prelievo e limitate all'indirizzo: **da confermare con Alessio**.
- Regole pubblicate (`REPLACE_WITH_YOUR_FIREBASE_UID` ancora nei file): **da confermare con Alessio**.

**F. Test**: **OK per C350 e C351**.
- 5 test nuovi (2 + 2 parametri e il testo) prendono 7 mutazioni sulle correzioni.
- Mancano MG, MH e alcuni casi provati solo dalle sonde (C359, Basso).
- Comandi ed esiti in cima.

### Problemi

**C350 — Alto del primo giro — CHIUSO**
- La correzione è quella suggerita. Il segno vale per il pulsante della dashboard e per il file, in ogni momento del fermo: prima o dopo
  il conto vuoto, anche se letto al primo giro del giorno dopo (R4).
- Il «riparti» in due passi resta l'unica uscita, e funziona (R1).
- La dashboard mostra «Tieni fermo» durante il fermo dello stop, finché non c'è il segno o il rifiuto.

**C351 — Alto del primo giro — CHIUSO**
- La correzione è quella suggerita. Il pavimento conta nella ripartenza da sola qualunque sia il motivo della fase nuova (S4, R3 con 250,
  test con il file tolto, R9 con il file cambiato prima dello stop).
- Il capitale in attesa si rimette dopo il controllo: il «riparti» del proprietario con il capitale nuovo passa come prima (R3).

**C357 — Basso (nuovo) — il comando della dashboard si consuma prima che il segno sia salvato**
- Dove:
  - `demo_binance.py:1401-1402`: con un fermo già acceso, `protezioni` scrive falso in `/commands/conto_vero_chiudi_tutto`;
  - poi `conto_vero.py:810-813`: il segno, la scrittura del fermo su Firebase (una chiamata di rete), e solo dopo `salva`.
  - Il fermo nuovo del pulsante fa il contrario: scrive e salva prima, poi consuma. È la regola del problema 40.
- Scenario (R7):
  - il proprietario preme «Tieni fermo» la sera dello stop;
  - al giro dopo il bot consuma il comando;
  - il processo cade durante la scrittura del fermo su Firebase (un riavvio, la memoria finita, la macchina che si ferma);
  - Firebase ha il fermo con `pulsante`, e la dashboard nasconde il pulsante: il proprietario crede che sia preso;
  - il file locale non ce l'ha. Dopo il riavvio il bot riparte da solo alla mezzanotte e il lunedì compra F5 al 300% con soldi veri.
- Perché Basso: serve una caduta del processo in un attimo (circa un secondo) subito dopo la pressione. Con il file
  `ops/conto_vero_chiudi_tutto` non succede: il file si rilegge dopo il riavvio, perché il testo «eseguito» non era salvato.
- Correzione suggerita, poche righe:
  - nel conto vero, quando c'è il fermo e il comando della dashboard è vero, segnare e salvare **prima** di consumarlo. Per esempio
    in `protezioni` del conto vero, prima di `super().protezioni`;
  - oppure consumare il comando dopo `_da_fermo`;
  - test: R7.

**C358 — Basso (nuovo) — testi della ripartenza e del «Tieni fermo»**
- (a) L'avviso dello stop dice «per tenerlo fermo premi «Chiudi tutto»» (`conto_vero.py:888-889`, R12). Durante il fermo la dashboard
  non mostra «Chiudi tutto» ma «Tieni fermo (non ripartire da solo)» (`ComandiContoVero.tsx:187`). Meglio lo stesso nome.
- (b) Dopo il segno, o dopo il rifiuto, la scheda toglie solo il paragrafo (`ComandiContoVero.tsx:179`). Nessuna riga dice «tenuto
  fermo: non riparte da solo, serve il tuo «Riparti»» né «ripartenza da sola rifiutata (sotto il pavimento)». Nessun messaggio al
  telefono conferma il «Tieni fermo» (solo il log, `conto_vero.py:814`).
- (c) Con lo stop al pavimento (motivo «... dal capitale di partenza della fase», `demo_binance.py:312-315`), l'avviso dice «riparte da
  solo». Ma lì la ripartenza è quasi sempre rifiutata, e se passa lo stop resta a un passo (C352). Il testo dovrebbe dire «serve il
  proprietario».
- (d) L'avviso della chiusura interrotta (`demo_binance.py:1141-1142`) non dice cosa succede dopo il fermo.
- (e) La dashboard dice «riparte da solo» anche se `RIPARTENZA_DA_SOLA` è falso: non lo sa. Va con C353, cioè la costante in
  `_ambiente` e la dashboard che la legge.

**C359 — Basso (nuovo) — test**
- Non prese:
  - MG: niente test con un errore o una caduta fra il segno e il salvataggio (R7, insieme a C357);
  - MH: niente test che il segno arrivi su Firebase. Se manca, la dashboard continua a mostrare «Tieni fermo».
- Provati solo dalle sonde:
  - il «riparti» in due passi dopo il «Tieni fermo» (R1);
  - il pulsante letto al primo giro del giorno dopo (R4);
  - il pulsante prima del conto vuoto (R5);
  - le scritture ferme (R6);
  - il file da spento con la riaccensione (R11).
- Restano C355 (a), M3 e M5 vive, e C355 (c): fuori da questo commit, già nella lista.

### Invarianti modificati

- **Rafforzato rispetto alla patch del primo giro** (non committato):
  - il pulsante che chiude tutto, premuto durante il fermo dello stop, toglie la ripartenza da sola per quel fermo
    (`conto_vero.py:808-814`, `:839`);
  - nella ripartenza da sola il pavimento del 65% non si toglie con il file del capitale (`conto_vero.py:911`).
- **Resta nuovo, come nel primo giro** (non committato): dopo lo stop sul conto il conto vero riparte da solo il giorno UTC dopo lo stop,
  a conto vuoto, sopra il pavimento e senza il pulsante, e compra alla prima decisione di F5 dopo il giorno dello stop
  (`RIPARTENZA_DA_SOLA` `conto_vero.py:152`).
- Invariati: limiti fissi, leva 5, stop 35%, pavimento 65%, minimo 500, pesi 3,0 e 0,90, indirizzo, `DRY_RUN`, demo (testo identico).

### Decisioni per Alessio

1. **La ripartenza (C352)**, già chiesta il 12 dicembre: tenerla com'è nel bot (più prudente: sotto il 65% serve lui), oppure come la
   prova, oppure una via di mezzo; e se ripartire da sola anche con il conto sotto i 500 USDT. Non ferma questo commit, ferma
   l'accensione.
2. **Il «Tieni fermo»**: da sapere prima dell'accensione. Dopo lo stop, se non vuole che il conto riparta da solo, deve premere «Tieni
   fermo» in dashboard (o la sessione scrive il file `ops/conto_vero_chiudi_tutto`) **entro la mezzanotte UTC del giorno dello stop**,
   cioè l'una di notte in Italia. Dopo, il conto è già ripartito: premere ancora lo ferma di nuovo e il lunedì non compra (R8). Da
   spento la dashboard non lo lascia premere; alla riaccensione il conto riparte subito, se è il giorno dopo (C356 d).
3. Restano le altre decisioni e i passi del primo giro (lista per l'accensione, sezione «Decisioni per Alessio» del rapporto del primo
   giro), invariati.

### Domande aperte

- Nessuna domanda nuova per questo commit.
- Restano aperte, dal primo giro:
  - la scelta della ripartenza (C352);
  - i permessi delle chiavi (prelievo e indirizzo);
  - quali regole di Firebase sono pubblicate.
