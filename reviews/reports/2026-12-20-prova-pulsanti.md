# Revisione del 20 dicembre 2026 (sera): la «Prova i pulsanti» della dashboard

## Riepilogo e verdetto

**APPROVE** per il commit. Nessun problema Bloccante né Alto.

La prova scrive solo `false`. Per il bot `false` vuol dire «niente da fare» in ogni stato. Una transazione di Firebase non può
cancellare un `true` già scritto: il server la rifiuta se il valore è cambiato, e lei si annulla. Un rifiuto delle regole si vede
come «permesso negato».

Restano due Medi, che non fermano il commit:
- C435: quando c'è già un comando premuto e non eseguito, la riga dice «funziona» senza averlo provato, e dice «appena premuto»
  anche quando il comando aspetta da giorni (sul conto vero spento scatterebbe all'accensione).
- C436: il test di guardia non vede un `set` aggiunto con una seconda importazione (mutazioni vive).

Bassi nuovi: C437, C438, C439.

Test:
- 228 passed sui tre file chiesti.
- Controllo dei tipi della dashboard pulito (uscita 0, nessun messaggio).
- Suite intera: 3366 passed in 215,6 s, uscita 0.
- Sonda F1 (chiavi assenti lette come `false`): 263 passed, 1.099 letture cambiate.

## Oggetto

- Branch `claude/brave-albattani-1b12fv`. Modifiche non committate sopra `4243d53`, impronta del diff `bdbcac04`.
- File toccati:
  - `dashboard/app/components/strategie/ProvaPulsanti.tsx`, nuovo, impronta 39967ca6.
  - `dashboard/app/components/strategie/Strategie.tsx`, impronta fb0c1e89: importazione alla riga 7 e componente alla riga 38.
  - `tests/test_conto_vero.py`, impronta 2698e52c: test nuovo alla riga 2059.
- Invariati: `bot/risk/hard_limits.py` 841f04e6, `firebase/database.rules.json` 1a670c4d, `firebase/firestore.rules` 59415a98,
  `bot/portafoglio/demo_binance.py` f01ba524, `demo_binance_2.py` 3ae882bf, `conto_vero.py` 01c920e6. Nessun file sotto `bot/`,
  `firebase/`, `ops/` e `scripts/` è cambiato.
- Invarianti coinvolti: il pulsante che chiude tutto dei tre conti (mappa, sezione 8) e le regole di Firebase (sezione 10). Nessun
  valore cambia. Si aggiunge un solo scrittore nuovo dei cinque comandi: la dashboard, che scrive solo `false`.

## Checklist A–F

### A. Limiti fissi e interruttori
- Valori di `hard_limits.py`: **OK**, invariati (impronta 841f04e6).
- Limiti spostati in configurazione o su Firebase: **OK**, nessuno.
- Parametri della dashboard (`user_risk_settings`): **NON APPLICABILE**, non toccati.
- Limiti di G1 sul demo: **NON APPLICABILE**, `demo_binance.py` invariato.
- Pulsante che chiude tutto senza Firebase: **OK**, i comandi a file (`ops/*_chiudi_tutto`) sono invariati. La prova controlla solo
  la strada di Firebase e lo dice (`ProvaPulsanti.tsx:54`).
- Lettura dei comandi nel bot: `false` vale sempre «niente».
  - Primo demo. `_comando` fa `bool(get_rtdb)` (`demo_binance.py:1164-1170`). Il pulsante si esegue solo se vero (`:1471-1480`). Da
    fermo il «riparti» si legge solo se vero (`:1506`). `riparti_pulito` è un segno che il bot mette da sé dopo aver scritto il falso
    lui stesso (`:1199`, `:1505`, `:1677-1686`): la prova non lo tocca.
  - Secondo demo.
    - Da bloccato (C414) non si legge niente: `protezioni` esce prima (`demo_binance_2.py:229-237`, il controllo a `:233`).
    - Il pulsante visto da fermo (C350) richiede un valore vero (`:249-250`).
    - La ripartenza da sola dà il proprio «riparti» senza leggere Firebase (`:246-247`) e lo consuma con il falso scritto dal bot.
  - Conto vero.
    - Il pulsante come il demo (`conto_vero.py:1258-1264`).
    - Il «riparti» in due passi vuole `chiesto is True` più la conferma (`:1274-1286`): la prova non scrive né l'uno né l'altra.
    - Spento e mai acceso, il bot non legge niente (`:670-674`).
- Altri lettori dei cinque percorsi: nessuno fuori dal bot e dalla dashboard. Ho cercato in `bot/` e `scripts/`, e nessuno legge
  l'intero `/commands`.
- **Sonda F1**: le chiavi assenti dei cinque comandi si leggono come `false`, cioè come la chiave creata dalla prova. Ho lanciato
  così `tests/test_conto_vero.py`, `test_demo_binance_2.py`, `test_demo_binance.py` e `test_conto_vero_f5.py`.
  - Esito: 263 passed, con 1.099 letture cambiate (conto vero 742, primo demo 254, secondo demo 103).
  - Stati coperti dai test: acceso, fermo dopo lo stop, fermo dal pulsante, bloccato, ripartenza da sola, due passi, spento,
    riavvio.
  - I due «riparti» non si leggono mai assenti: il bot li rimette a falso entrando nel fermo, prima di leggerli.

### B. Ordini
- **NON APPLICABILE**: nessun codice degli ordini toccato. La prova non può far partire ordini (sonda F1 e lettura sopra).

### C. Stato e resilienza
- Lo stato di Binance prima di Firebase, i flussi, le candele chiuse, gli errori delle interfacce: **NON APPLICABILE**, invariati.
- Una scrittura su Firebase che fallisce: **NON APPLICABILE**. La prova scrive dalla dashboard, il bot non la vede.
- Un `true` appena premuto non si perde: **OK**.
  - `runTransaction` del client versione 10 manda la scrittura con l'impronta del valore che conosce. Con la cache vuota (in questa
    dashboard nessuno ascolta i cinque percorsi) l'impronta è quella del valore assente.
  - Se sul server c'è `true`, il server risponde «dati cambiati». Il client rilegge, la funzione vede `true` e restituisce
    `undefined`: la transazione è annullata, `committed` è falso.
  - Un `true` scritto dopo la transazione resta, perché arriva dopo. Un `set(true)` dalla stessa scheda annulla la transazione in
    corso, oppure arriva dopo di lei sullo stesso collegamento: resta `true`.
  - Fonte: il comportamento del client (compare-and-set lato server, al massimo 25 riprove). Lo so dal codice della libreria, non da
    una prova eseguita: le letture di `dashboard/node_modules` sono vietate e non c'è un Firebase di prova.

### D. Separazione fra paper, demo e conto vero
- **OK**, invariata. Ogni riga della prova tocca solo i comandi del suo conto (`ProvaPulsanti.tsx:15-19`), gli stessi percorsi che
  il bot legge. Il test confronta i percorsi con le costanti del bot.

### E. Segreti e sicurezza
- Nessuna chiave nel diff: **OK**.
- L'identificativo del proprietario non è nel repository (cercato con `git grep`): **OK**. Il file delle regole ha ancora il
  segnaposto (`database.rules.json:3`, `:19-36`).
- Regole pubblicate: **da confermare con Alessio**, ed è proprio questa prova a farlo.
  - Con il file del repository e il suo identificativo al posto del segnaposto, la transazione passa: il proprietario ha lettura e
    scrittura con `newData.isBoolean()` (`:18-37`), e `false` è un valore vero o falso. Un rifiuto arriva come
    `Error('permission_denied')`, che la riga riconosce con `/permission/i` (`ProvaPulsanti.tsx:40`).
  - Dato che la regola accetta allo stesso modo `true` e `false`, il `false` accettato dimostra anche il `true` del pulsante, se le
    regole pubblicate sono quelle del repository.
- Permessi delle chiavi di Binance: **da confermare con Alessio**, come prima.

### F. Test
- `python -m pytest tests/test_conto_vero.py tests/test_demo_binance_2.py tests/test_demo_binance.py -q`: 228 passed in 12,4 s.
- `cd dashboard && npx tsc --noEmit -p .`: uscita 0, nessun messaggio.
- Suite intera `python3 -m pytest tests/ -q`: 3366 passed in 215,6 s, uscita 0. Dentro ci sono i test dei limiti.
- Il test nuovo (`test_conto_vero.py:2059-2069`) prende un percorso in più (M3) e un `true` al posto di `false` (M4). Non prende un
  `set(…, true)` aggiunto con una seconda importazione (M1, M1b), con `import * as` (M2) o un percorso scritto con un modello
  (M5): è il C436.
- Sonde in `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/prova_pulsanti/`:
  `sonda_falso.py` (F1) e `mutazioni.py` (M1-M5).

## Problemi

### C435 — Medio — il caso «comando già premuto» dice «funziona» senza prova e «appena premuto» anche quando non lo è
- Dove: `ProvaPulsanti.tsx:37`, con `ok` che resta vero e il segno di spunta (`:45`, `:62`).
- Guasto 1. Su `commands/conto_vero_chiudi_tutto` c'è un `true`, scritto dalla console di Firebase, da una chiave di
  amministratore o con regole di prima. La transazione si annulla senza che una scrittura sia stata accettata. Il server può
  rispondere «dati cambiati» prima di guardare le regole. La riga mostra la spunta e «funziona», ma quel pulsante non è stato
  provato.
- Guasto 2. «Appena premuto» non è sempre vero. Il comando può aspettare da giorni:
  - sul secondo demo bloccato vale allo sblocco (C430);
  - un «riparti» del primo demo premuto mentre il demo gira resta fino al prossimo fermo, che poi lo pulisce;
  - sul conto vero spento e mai acceso il bot non legge niente (`conto_vero.py:670-674`), quindi alla prima accensione il primo giro
    esegue il «chiudi tutto» e il conto resta fermo fino al «riparti» in due passi.
  Il testo nasconde proprio l'informazione che conta: un comando vivo che scatterà.
- Correzione suggerita: in quel caso niente spunta, ma un segno neutro. Testo come «non provato: c'è un «chiudi tutto» (o
  «riparti») premuto e non ancora eseguito dal bot; vale ancora e il bot lo eseguirà (il conto vero alla sua accensione); riprova
  dopo», con il nome del comando.

### C436 — Medio — il test di guardia non vede un `set` aggiunto
- Dove: `tests/test_conto_vero.py:2059-2069`.
- Guasto. Un ritocco futuro aggiunge `import { set } from 'firebase/database';` su un'altra riga e `await set(ref(getRtdb(),
  percorso), true)` nel ciclo. La prova premerebbe allora tutti e cinque i «chiudi tutto», compreso quello del conto vero da
  gennaio. Il test passa lo stesso (sonda M1b): il controllo cerca la riga d'importazione giusta ma non vieta le altre. La sua
  descrizione dice «mai `set`, mai un `true`».
- Vive anche M2 (`import * as fdb` e `fdb.set`) e M5 (un percorso scritto con un modello, per esempio
  `` `commands/${…}` ``, che l'espressione `'(commands/…)'` non vede).
- Correzione suggerita, nel codice senza commenti:
  - una sola occorrenza di `from 'firebase/database'`, ed è quella con `{ ref, runTransaction }`;
  - niente `import *`;
  - nessuna corrispondenza di `\b(set|update|push|remove)\s*\(`;
  - niente apice inverso;
  - `true` presente solo in `adesso === true`.

### C437 — Basso — la transazione risparmia solo il `true` esatto, il bot esegue ogni valore «vero»
- Dove: `ProvaPulsanti.tsx:36`; il bot `demo_binance.py:1168` (`bool(...)`).
- Guasto. Un valore non booleano ma «vero» (`"true"`, `1`), scritto dalla console o da una chiave di amministratore (le regole lo
  vietano solo ai client), per il bot è un comando premuto. La prova lo sovrascriverebbe con `false` e lo cancellerebbe.
- Correzione suggerita: `(adesso) => (adesso === null || adesso === false ? false : undefined)`. Scrive solo dove non c'è niente o
  c'è già il falso; ogni altro valore resta e si mostra come nel C435.

### C438 — Basso — senza collegamento la prova resta «in corso» per sempre
- Dove: `ProvaPulsanti.tsx:26-48`.
- Guasto. Con Firebase non raggiungibile, la transazione aspetta il collegamento senza fine. Il pulsante resta «Prova in corso…» e
  non esce nessun esito: il proprietario dal telefono non sa niente. Se la pagina resta aperta, la scrittura del `false` può
  arrivare più tardi, ed è innocua.
- Correzione suggerita: un'attesa massima, per esempio 15 secondi per percorso, con l'esito «Firebase non risponde: nessuna prova
  fatta».

### C439 — Basso — testi
- «funziona» (`:32`) dice più di quanto si prova. La prova mostra che Firebase accetta la scrittura di quel pulsante, non che il bot
  lo esegue: meglio «Firebase lo accetta». La parte del bot la coprono i test.
- Con due percorsi, un rifiuto non dice quale dei due pulsanti è rifiutato (`:38-43`). Un `set` dalla stessa scheda durante la prova
  dà «non riuscita: set».
- Il nome della riga «F5 sul secondo conto demo» (`:17`) è diverso da quello della dashboard, «F5 con la tendenza e il tetto al 50%
  sul secondo conto demo» (`app/lib/strategie.ts:65`).
- Per il conto vero si prova solo il «chiudi tutto». «Tieni fermo» usa lo stesso percorso ed è quindi coperto. Il «riparti» in due
  passi (`conto_vero_riparti`, `conto_vero_riparti_conferma`) e «Approva questa versione» non sono provati: per gennaio vanno
  provati.

## Invarianti modificati

Nessuno. Limiti fissi, comandi letti dal bot, regole nel repository e percorso degli ordini sono invariati. È nuovo un solo
scrittore dei cinque comandi: la dashboard, solo `false`, con una transazione.

## Decisioni per Alessio

1. Dopo il caricamento della dashboard, premere «Prova i pulsanti» nella pagina Strategie e guardare le tre righe:
   - «permesso negato» su una riga vuol dire che le regole pubblicate non sono quelle del repository per quel conto;
   - con C435 corretto, una riga «non provato» vuol dire che c'è un comando premuto che il bot non ha ancora eseguito.
2. Nessun'altra decisione: nessun limite cambia e nessun riavvio serve, perché il bot non cambia.

## Domande aperte

1. Oggi c'è un `true` rimasto su `commands/conto_vero_chiudi_tutto`, per esempio un «Chiudi tutto» o un «Tieni fermo» premuto con
   il conto vero spento? Se sì, alla prima accensione di gennaio il primo giro chiude tutto e il conto resta fermo fino al «riparti»
   in due passi. È un guasto verso la sicurezza e non nasce da questo diff, ma va saputo prima dell'accensione. La prova, con C435
   corretto, lo mostrerebbe.
2. Le regole pubblicate restano solo su Firebase, con l'identificativo, mentre il repository tiene il segnaposto? Va bene: non è un
   segreto, ma il repository è pubblico e non serve scriverlo. Allora questa prova è l'unico controllo che le due versioni
   coincidano per i pulsanti. Conviene ripeterla dopo ogni pubblicazione delle regole.

## Correzioni della sessione principale (prima del commit)
* **C435**: un comando già vero ha il segno neutro «•» e il testo «non provato, c'è un comando premuto e non ancora eseguito», con cosa farà il bot
  (per il conto vero: «alla prima accensione chiude tutto e resta fermo fino al «riparti»»).
* **C436**: il test di guardia vuole una sola importazione da Firebase (`ref`, `runTransaction`), niente `import *`, niente apice inverso, nessun
  `set/update/push/remove(ref`, nessun `true` nel codice fuori da `setInCorso(true)` e `aria-hidden="true"`.
* **C437**: la transazione scrive solo se il valore è assente o già falso (`adesso === null || adesso === false ? false : undefined`).
* **C438**: attesa massima di 15 secondi per ogni scrittura.
* **C439**: «Firebase lo accetta» al posto di «funziona»; il rifiuto nomina il pulsante; i nomi della dashboard («G1 demo», «F5 tetto 50% demo»,
  «Conto vero (solo «Chiudi tutto»)»).
