# Conto vero: le correzioni della revisione del 15 dicembre (16 dicembre 2026)

Revisore: live-path-reviewer, area crypto. Rapporto non committato (lo committa la sessione principale, se vuole). Nota di chi ha
scritto il codice: `reviews/in_attesa/2026-12-16-conto-vero-correzioni.md`. Revisione da cui vengono i punti:
`reviews/reports/2026-12-15-conto-vero-gennaio.md`.

### Riepilogo e verdetto

**APPROVE per il commit.** Nessun Bloccante, nessun Alto. L'Alto C360 (disco pieno: stop e pulsante non chiudevano) è chiuso, anche
sul demo. Il conto vero resta spento (`DRY_RUN` vero, nessun interruttore): l'accensione resta fuori da questo verdetto. Il riavvio del
bot (che porta il demo nuovo) lo approva Alessio; dal codice, nelle condizioni normali il demo si comporta come prima.

Stato dei punti di ieri, con le mie sonde rieseguite sul codice nuovo:

| Punto | Esito | Prova |
|---|---|---|
| C360 Alto (disco pieno, Firebase che solleva) | **chiuso**, demo e conto vero | sonda G8: 2 chiusure con il disco pieno (ieri 0); H1: il pulsante del demo chiude con il disco pieno; 6 mutazioni su 10 prese |
| C361 Medio (prelievo di tutto) | **chiuso** (resto C375 Basso, decisione 5) | G2: dopo il versamento e il «riparti» compra; G2b: nessun errore; H5 |
| C362 Medio (massimo di prima al riavvio) | **chiuso** | G9: dopo il riavvio massimo 700, nessuno stop |
| C363 Medio (ripresa che solleva) | **chiuso in parte**: riga USDT e campi controllati sì; altri campi della copia no (C371 Medio) | G6: fermo e 2 chiusure; H2: copia con i redditi rotti, pulsante morto |
| C364 Medio (copia prima delle chiusure) | **chiuso** | G3: prima del primo ordine solo `riparti`, `riparti_conferma`, `fermo` |
| C366 Medio (ordini di una copia) | **chiuso** per la copia falsa; **costo nuovo** sulla copia vera (C373 Medio) | test nuovo; H8: la gamba di copertura annullata |
| C368 Basso, prima parte | **chiusa** (la seconda parte resta) | test nuovo |
| C365, C367, decisione 2 | non fatti, come detto (decisioni) | G1 chiude ancora tutto, G5 massimo 280, G7 compra il giovedì |
| C369 Basso (test) | in parte: test di C361 e C362 ci sono; N1 e N3 ancora vive | mutazioni |

Test eseguiti da me (nessuno saltato):
- `python3 -m pytest tests/ -q`: **3265 passed in 201,14 s**, nessun fallimento.
- I cinque file del demo e del conto vero: **296 passed in 11,66 s**.
- Limiti fissi e avvio (`test_risk.py`, `test_sizing.py`, `test_sicurezza_avvio.py`, `test_kill_switch_levels.py`,
  `test_i_limiti_del_conto_vero_sono_fissati`): **47 passed**; `bot/risk/` invariato.
- `python3 -m pytest research/src/tests -q`: **3142 passed, 9 skipped in 548,90 s**.
- Il file di test nuovo sul codice di prima (HEAD): **16 failed, 1 passed** (quello di non regressione), come dice la nota.
- Mutazioni su una copia (`git worktree`, file rimessi uguali: f01ba524, b919a600; copia tolta): **18 prese su 24**; vive P4, P5, P9, P14
  (C376), P12 e P24 equivalenti. Della revisione di ieri N1 e N3 ancora vive.
- Sonde: G1-G9 e G2b di ieri (`scratchpad/gen/sonde_gen.py`) e H1-H8 nuove (`scratchpad/gen16/sonde_16dic.py`, percorso intero
  `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/gen16/`). H1, H4, H8 rieseguite
  anche sul codice di prima per confronto.
- Dopo la suite: chiusi 4 processi orfani `scripts.timeframe_probe` nati durante la mia suite (09:08:25 UTC, genitore 1).

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, HEAD `de4df3f` (dopo `0d7da4a` solo ricerca: `git diff 0d7da4a de4df3f -- bot tests firebase
  dashboard` vuoto). Modifica non committata, `git diff` md5 c52b942b.
- La modifica di ieri è committata come **`1f4ad62`** con le impronte approvate (`conto_vero.py` 38556db9, `test_conto_vero.py`
  2172fc80, `test_conto_vero_f5.py` 4afd2105, `test_conto_vero_g1.py` ac835069): la voce del 15 dicembre si chiude per il commit.
- File toccati (md5 da HEAD al working tree): `bot/portafoglio/demo_binance.py` 90723b3a → f01ba524; `bot/portafoglio/conto_vero.py`
  38556db9 → b919a600; `tests/test_conto_vero.py` → 17cd1831; `tests/test_conto_vero_f5.py` → eca87e6f; nuovo
  `tests/test_conto_vero_correzioni.py` 89795dde (17 test). Uguali alla nota.
- Invariati (`git diff --quiet HEAD`): `bot/risk/`, `bot/main.py` 6448c1a2, `bot/config.py`, `firebase/`, `dashboard/`, `scripts/`, `ops/`,
  `tests/test_demo_binance.py` fb1236ab, `tests/test_conto_vero_g1.py`.
- Invarianti coinvolti: pulsante e stop sul conto (demo e conto vero) con il disco pieno o Firebase che sbaglia; salvataggio dello
  stato prima delle chiusure (problema 40); stato perso (57, ripresa); prelievo; serie del massimo dello stop.
- Nota per il riavvio: la macchina gira `4ecc0e06`; al prossimo riavvio approvato entrano insieme `7670b75` (C320), `9415ab7`
  (C324-C327), `55526a4`, `1f4ad62` e questo commit. Sul demo cambiano C320, C324-C327 e questo (gli altri toccano il conto vero spento).

### Checklist A–F

**A. Limiti fissi e interruttori**
- `bot/risk/hard_limits.py` invariato: OK (diff vuoto; 47 passed).
- Nessun limite spostato in configurazione o Firebase: OK. Nessuna costante cambiata: i blocchi del diff partono da
  `demo_binance.py:309` e `conto_vero.py:500`, sotto le costanti (`conto_vero.py:141-199`, `demo_binance.py:71-128`).
- Parametri della dashboard (`user_risk_settings`): NON APPLICABILE (non toccati).
- Limiti del demo e del conto vero come costanti fuori da `hard_limits.py`: OK come prima, fissati dai test di guardia.
- Pulsante senza Firebase: **OK, migliorato**. Con il disco pieno `chiudi_tutto` salva senza fermare (`demo_binance.py:1201`, `:1212`),
  lo stato resta in memoria (`carica` `:1054-1063`, `salva` `:1065-1082`) e le chiusure partono (G8, H1, test C360). Con Firebase che
  solleva il pulsante della dashboard rimesso a falso in un `try` (`:1476-1480`). **PROBLEMA** C371 (resto di C363): con il file perso e
  una copia con campi non controllati il pulsante non gira. **PROBLEMA** C374 Basso: disco pieno più riavvio perde il pulsante della
  dashboard.

**B. Ordini**
- Passi, prezzi, valore minimo, identificativi, «solo riduzione», leva e margine: OK, invariati (nessun ordine nuovo nel diff).
- Nuove richieste: alla ripresa dalla copia `GET /fapi/v1/openOrders` e `DELETE /fapi/v1/allOpenOrders` per moneta
  (`conto_vero.py:877-880`); il freno del cliente lascia passare gli annulli (`conto_vero.py:381-383`): OK. **PROBLEMA** C373: sulla
  copia vera annulla anche la gamba di copertura di un ribilancio in corso.
- Prezzo degli stop: NON APPLICABILE (stop sul conto).
- Protezione delle posizioni: stop sul conto e pulsante esistono e funzionano anche con disco pieno e Firebase che solleva (test
  `test_c360_*`). Assenza di stop per posizione: decisione già presa, invariata.

**C. Stato e resilienza**
- Binance prevale: OK come prima per il saldo; la ripresa dalla copia ora rilegge e annulla gli ordini aperti su Binance.
- Flussi in tempo reale, candele chiuse: NON APPLICABILE.
- Errori delle interfacce: 429 e 418 come prima; `LimiteBinance`, errori di rete e risposte d'errore di Binance alla ripresa risalgono e
  si riprova (`conto_vero.py:799-800`, test di non regressione). **PROBLEMA** C372 Basso: una risposta malformata (un campo che manca)
  diventa il fermo con le chiusure.
- Firebase che fallisce non blocca rischio né chiusure: **OK, chiuso**. `_scrivi` del demo e del conto vero non sollevano
  (`demo_binance.py:1123-1131`, `conto_vero.py:666-670`, come il client vero `firebase_client.py:652-679`); la copia una volta per giro
  alla fine (`conto_vero.py:503-508`, `:745-756`), dopo le chiusure (G3).
- Orologio: NON APPLICABILE.

**D. Separazione fra paper, demo e conto vero**: OK, invariata. Indirizzi fissi non toccati; `DRY_RUN` non toccato. Il conto vero spento e
mai acceso non fa richieste né scrive la copia (H6: 0 richieste, solo `/conto_vero/stato`).

**E. Segreti e sicurezza**
- Nessuna chiave nel codice o nei log: OK. I testi nuovi stampano solo il tipo dell'errore di Firebase e l'errore del file senza firma
  (`senza_firma`), con il nome del file.
- Chi scrive la copia (chiave di amministratore): resta sotto il 54 (ii); la modifica toglie la strada degli ordini (C366), non quella del
  pulsante spento (C371).
- Permessi delle chiavi di Binance, regole pubblicate: da confermare con Alessio (invariato).

**F. Test**: OK. 17 test nuovi, 16 falliscono sul codice di prima; due test adattati controllati: nessuna asserzione di sicurezza tolta
(`test_9`: in più «il salvataggio da solo non scrive la copia»; il test di F5 controlla la serie nuova). Buchi: C376.

### Problemi

**C371 — Medio (resto di C363; c'era già prima; per l'accensione).** `conto_vero.py:808-820` (`_controlla_la_copia` controlla solo i tipi
di sei parti e sei numeri) con `conto_vero.py:977` (`_aggiorna_redditi` legge `r["letto_fino_ms"]` senza controllo) e il giro
`demo_binance.py:1260-1277` (`conto_ridotto` gira prima di `protezioni`). Scenario: il file di stato si perde e il bot riparte; la copia su
Firebase ha i `redditi` senza `letto_fino_ms` (copia scritta da chi ha la chiave di amministratore, o da una versione del bot con una
forma diversa dello stato). La ripresa riesce, poi a ogni giro `_aggiorna_redditi` solleva `KeyError` prima del pulsante e dello stop:
«errore nelle protezioni» ogni minuto, allarme «errori ripetuti», **nessuna chiusura, pulsante premuto senza effetto**. Sonda H2: quattro
giri, nessun fermo, zero chiusure, errore `'letto_fino_ms'`. Lo stesso per altri campi letti dopo la ripresa (`redditi.inizio_ms` non
numerico, `redditi.visti` lista). Correzione suggerita: non elencare i campi, ma rendere il giro sicuro: se nel giro della ripresa dalla
copia (o finché non è passato un giro intero dopo) `conto_ridotto` solleva un errore che non è di Binance, vale il fermo dello stato perso
(come per la ripresa non riuscita); in più `_controlla_la_copia` con la forma dei `redditi` (`inizio_ms`, `letto_fino_ms` interi, `visti`
e `non_contati` oggetti); test con la copia di H2.

**C373 — Medio (introdotto; il dubbio 6).** `conto_vero.py:871-884` (alla ripresa dalla copia si toglie il ribilancio in corso e si
annullano tutti gli ordini aperti). Scenario: la copia è vera (la scrive il bot ogni giro); il file si perde e il bot riparte nell'ora dopo
un ribilancio, con ordini limite ancora aperti. Gli ordini aperti, compresa la gamba che copre l'altra, si annullano e il resto a mercato
non parte: il conto resta con una gamba sola fino alla decisione dopo, per F5 fino a una settimana, con il solo stop sul conto come
limite. Sonda H8: dopo la ripresa e due ore `AUSDT` lunga 1,399 e `BUSDT` 0 contro l'obiettivo −2,8 (annullato l'ordine di `BUSDT`); con il
codice di prima `BUSDT` −2,799, ribilancio finito. È più probabile del caso che C366 chiude (la copia falsa vuole anche la chiave di
amministratore). Correzione suggerita: alla ripresa dalla copia togliere `ordini` e annullare (come ora), ma poi rifare la decisione della
strategia dal suo file (fonte fidata, con `pesi_fuori_dai_limiti`), per esempio rimettendo `ultimo_giorno` alla decisione di prima così
il ribilancio normale riparte e finisce con il resto a mercato; oppure tenere gli `ordini` della copia solo se la loro `decisione` è quella
del file e gli obiettivi stanno nei limiti sul capitale. Test come H8. Va bene anche lasciarlo così se Alessio lo sceglie (decisione 4).

**C372 — Basso.** `conto_vero.py:797-806` con `demo_binance.py:1734` (`float(conto["totalMarginBalance"])`) e `conto_vero.py:878`
(`o["symbol"]`). Scenario: file perso; nel giro della ripresa Binance dà una risposta senza un campo (manutenzione, risposta parziale):
`KeyError` o `ValueError` vale come «dato che non va» e il conto va nel fermo dello stato perso: **chiude tutto** per una sola risposta
storta. Sonda H4: un solo conto senza `totalMarginBalance` → fermo e 2 chiusure (con il codice di prima: errore e nuova prova, nessuna
chiusura). È il verso prudente ed è la regola di prima del 15 dicembre (stato perso = fermo). Correzione suggerita: gli errori di lettura
delle risposte di Binance dentro `_conto` come errori di Binance (si riprova), il fermo solo per i dati della copia e per la riga USDT; o
il fermo dopo tre giri di fila.

**C374 — Basso (il dubbio 1).** `demo_binance.py:1476-1480` (il pulsante della dashboard torna falso anche se il fermo non è sul file) con
`:1054-1063`. Scenario: disco pieno, il proprietario preme «Chiudi tutto» dalla dashboard, le chiusure partono, il fermo resta in memoria,
il comando torna falso; il processo riparte mentre il disco è pieno: il file non ha il fermo e il conto, alla decisione dopo, compra di
nuovo. Sonda H1 (demo): dopo il riavvio niente fermo. Lo stop non si perde (il conto è ancora sotto e lo stop riscatta) né il comando a
file (il testo torna «nuovo»). Prima nessuna chiusura: è comunque meglio. Servono tre guasti insieme. Correzione suggerita: non rimettere
falso il comando della dashboard finché `_non_salvato` c'è (dopo un riavvio il comando riscatta), anche nel conto vero.

**C375 — Basso (effetto di C361; parte del C283 aperto; decisione 5).** `conto_vero.py:1071-1083` con `:1257-1264`. Scenario: posizioni
aperte con utili non realizzati sopra il margine iniziale (Binance lascia prelevare tutto il saldo); il proprietario preleva tutto. Vale la
regola di prima: capitale e massimo restano, lo stop guarda il valore del bot che non conta il prelievo, fino alla decisione dopo. Sonda
H5: saldo 1.000, conto a 1.700, prelievo di 1.000; lo stop scatta solo con il conto vero a 100 (−86% da 700), mentre un prelievo del 99%
(ramo normale) lo farebbe scattare intorno al −34%. Il prelevato è al sicuro; si perde l'utile non realizzato. Correzione suggerita: un
prelievo di tutto con posizioni aperte chiude tutto e tiene fermo fino al «riparti» (vedi decisione 5).

**C376 — Basso (test).** Mutazioni vive: P4 (il `try` attorno al pulsante rimesso a falso, `demo_binance.py:1477`), P5 (in `_da_fermo`, con
il disco pieno e un limite di Binance, l'errore del file prenderebbe il posto dell'attesa chiesta da Binance, `:1544`), P9 (il fermo dello
stato perso con il disco pieno, `conto_vero.py:913`), P14 (la serie nuova in `_porta_avanti_lo_stop`, `:1377`); restano N1 e N3 (C369).
Nota: in `salva` il testo JSON si fa fuori dal `try` (`demo_binance.py:1070`): uno stato non scrivibile in JSON solleva senza memoria e
senza allarme (le chiusure partono lo stesso con `_salva_senza_fermare`); oggi lo stato è solo numeri, testi, liste e oggetti.

**Risposte ai dubbi della nota**
1. Disco pieno, fermo e riavvio insieme: confermato (H1), Basso C374; vale anche per il demo. Il conto vero ha la copia con il fermo, ma
   non la guarda perché il file c'è.
2. Due allarmi (`stato_non_salvato` subito, `errori_ripetuti` dopo tre giri): va bene. Il primo dice che stop, pulsante e chiusure
   continuano; il secondo è vero (il giro finisce in errore) e serve se il primo non arriva.
3. `_scrivi` che non solleva più: va bene. Il client vero di Firebase già non solleva (dice falso); nessun punto del codice usava
   l'errore per fermarsi prima di chiudere; il «riparti» usa le scritture dirette e il loro esito, invariate.
4. `RuntimeError` che risale: va bene. Una risposta d'errore di Binance alla lettura del conto ferma anche le chiusure (leggono il conto
   per prime); il comando della dashboard resta vero e vale al primo giro buono.
5. Controllo severo dei tipi: va bene, ma non basta (C371): i campi non elencati possono ancora fermare il pulsante.
6. Il costo di C366: più alto di quanto scritto (C373): non solo niente resto, anche la gamba di copertura annullata.
7. Sonda G2b: tecnicamente giusto (con il saldo a zero non compra, con il versamento compra il lunedì, nessun errore); se il prelievo di
   tutto debba tenere fermo il conto è la decisione 5.
8. `massimo.dal` che cambia a ogni prelievo: va bene (è il senso della serie nuova); solo il testo della dashboard.
9. La copia circa una volta al minuto, dopo le chiusure: va bene; con Firebase lento allunga il giro di tutti, ma dopo le chiusure.

Per il backlog (lo aggiorna la sessione principale): C371, C373 Medi per l'accensione; C372, C374-C376 Bassi; restano C365, C367, C368
(seconda parte), C369 (in parte), C370.

### Invarianti modificati

- **Salvataggio prima delle chiusure** (cambiato, demo e conto vero): un file che non si scrive non ferma più le chiusure; il fermo resta in
  memoria (`carica` dà quello) finché un salvataggio riesce; nuovo allarme `stato_non_salvato` (al telefono una volta); gli ordini nuovi
  restano fermi finché il file non si scrive (come prima nei fatti).
- **Scritture su Firebase** (cambiato): `_scrivi` del demo e del conto vero non sollevano mai; per il conto vero un errore vale come
  scrittura non arrivata (il fermo si riscrive).
- **Prelievo di tutto** (cambiato, conto vero): capitale, massimo e capitale di partenza restano, segno `prelievo` con `tutto`, fase nuova
  alla decisione dopo (prima andavano a zero).
- **Serie del massimo dopo un prelievo** (cambiato): nuova, anche nella fase nuova del prelievo (prima la stessa).
- **Stato perso** (cambiato): ripresa non riuscita per un dato → fermo dello stato perso con le chiusure (prima errore a ogni giro); la
  copia su Firebase una volta per giro, alla fine; ripresa dalla copia → ribilancio in corso tolto e ordini aperti annullati; fermo ripreso
  riscritto su Firebase.
- Limiti fissi, leva 5, stop del 35%, pavimento del 65%, pesi 3,0/3,5 e 0,90, capitale minimo 500: **invariati**.

### Decisioni per Alessio

1. **Il prelievo vicino allo stop (C365, da ieri)**: oggi un prelievo grande con il conto già sotto il massimo può far scattare lo stop
   (sonda G1: massimo 1.300, conto a 900, prelievo di 200 → chiude tutto). Restare così (proposta) o abbassare lo stop di tutta la cifra?
2. **Spento e riacceso a metà settimana (da ieri, G7)**: compra subito la decisione del lunedì. Va bene o si aspetta il lunedì dopo?
3. **Il massimo sopravvissuto su Firebase (C367, G5)**: con file e copia persi lo stop riparte dal saldo (280 nella sonda) e non dal massimo
   rimasto su Firebase (1.300). La sua regola dice il saldo; il massimo di Firebase sarebbe più prudente. Quale?
4. **Il ribilancio a metà dopo una ripresa (C373)**: oggi resta con una gamba sola fino alla decisione dopo. Proposta: rifare la decisione
   dal file della strategia (finisce il ribilancio con i limiti del bot).
5. **Il prelievo di tutto il saldo (C375, dubbio 7)**: oggi il conto continua (e dopo uno stop riparte da solo; compra solo dopo un
   versamento). Proposta: un prelievo di tutto con posizioni aperte chiude tutto e tiene fermo fino al suo «riparti».
6. Restano: 54 (ii) con la chiave di sola lettura per i lavori di GitHub (chiude anche C371 dalla parte della copia falsa), permessi delle
   chiavi di Binance, regole di Firebase pubblicate, riavvio del bot (porta sul demo C320, C324-C327 e questo commit).

### Domande aperte

1. Da ieri, ancora aperta: il «pavimento scende del prelevato» l'ha confermato la sessione principale il 15 dicembre, non il proprietario;
   va chiesto a lui insieme alla decisione 1?
2. Da ieri, ancora aperta: la macchina ha un controllo dello spazio su disco con avviso? Ora il bot ha l'allarme `stato_non_salvato`, ma
   arriva solo quando il disco è già pieno.
3. Il riavvio porterà insieme sul demo tre gruppi di modifiche approvati in giorni diversi (C320 del 7 dicembre, C324-C327 dell'8 e
   questo): la sessione principale lo dice così ad Alessio nella richiesta di riavvio?
