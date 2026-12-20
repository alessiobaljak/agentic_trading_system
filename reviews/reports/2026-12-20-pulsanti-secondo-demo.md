# Revisione del 20 dicembre 2026: i pulsanti «Chiudi tutto» e «Riparti» del secondo conto demo

### Riepilogo e verdetto

**APPROVE per il commit.** Nessun problema Bloccante né Alto. Il codice del bot non cambia (impronte uguali a quelle approvate:
`demo_binance_2.py` 3ae882bf, `demo_binance.py` f01ba524, `conto_vero.py` 01c920e6, `hard_limits.py` 841f04e6). Ogni pulsante scrive
solo il comando del suo conto, il bot di ogni conto legge e consuma solo il suo, e il conto vero non è toccato (codice, test e sonda P4).
Le regole nuove sono due booleani del solo proprietario; la radice resta chiusa (test).

Restano due Medi sui testi e sul comportamento mostrato al proprietario (C428: «Riparte da solo il lunedì dopo, o con «Riparti»» è falso
quando lo stop è sotto il pavimento del 65% o quando il pulsante ha tenuto fermo il conto; C429: manca il «Tieni fermo» che il messaggio
del telefono del bot indica) e tre Bassi (C430-C432). Per le regole del 4 dicembre non fermano il commit; C428 e C429 costano poche righe
(il modello c'è già in `ComandiContoVero.tsx:179-189`) e conviene chiuderli prima di dire al proprietario che i pulsanti sono pronti.

I pulsanti funzionano solo dopo che il proprietario pubblica le regole: fino ad allora la scheda mostra l'errore «permesso negato» (non in
silenzio). Il file `ops/demo_binance_2_chiudi_tutto` funziona già senza Firebase.

Numerazione: il brief chiedeva di partire da C427, ma C427 è già usato (revisione dello «stato» di oggi, `2026-12-20-stato-secondo-demo.md`);
qui C428-C432.

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, modifiche non committate sopra `7a8536b` (diff md5 21260e0a).
- File toccati, con le impronte: `firebase/database.rules.json` 1a670c4d, `dashboard/app/components/strategie/ComandiDemo.tsx` 2e7614a4,
  `RigaStato.tsx` 94be051c, `SchedaStrategia.tsx` 7ceff90f, `tests/test_conto_vero.py` 9fadbeba.
- Invariati: tutto `bot/` (impronte sopra), `firebase/firestore.rules` 59415a98, `ops/`.
- Invarianti coinvolti: il pulsante che chiude tutto (sezione 9 della mappa), la separazione fra i conti (sezione 2 e 14), le regole di
  Firebase (sezione 10).

### Checklist A-F

**A. Limiti fissi e interruttori**
- Valori di `bot/risk/hard_limits.py`: **OK**, invariato (841f04e6).
- Nessun limite spostato in configurazione: **OK**, il diff non tocca `bot/`.
- Parametri della dashboard controllati: **NON APPLICABILE** (`user_risk_settings` e `firestore.rules` non toccati).
- Limiti propri del demo come costanti: **OK**, invariati (`demo_binance_2.py` 3ae882bf, approvato nel terzo controllo di oggi).
- Pulsante che chiude tutto anche senza Firebase: **OK**. Il pulsante nuovo passa da Firebase per natura; resta il file
  `ops/demo_binance_2_chiudi_tutto` (`demo_binance_2.py:56`, letto da `demo_binance.py:1172-1183` senza Firebase). Il pulsante della
  dashboard viene letto a ogni giro (`demo_binance.py:1471`) e rimesso a falso (`:1476-1480`); un errore di Firebase non salta le chiusure
  (C360, `:1477-1480`).

**B. Ordini**
- **NON APPLICABILE** per arrotondamenti, identificativi, leva e tipo di margine: nessun codice degli ordini cambia. Il pulsante usa la
  chiusura di sempre con «solo riduzione» (`demo_binance.py:_chiudi_moneta`, `reduceOnly`).
- Protezione per posizione: G1 e F5 sono strategie a portafoglio: la protezione è lo stop sul conto e il pulsante; con questo diff il
  pulsante del secondo demo è raggiungibile anche dalla dashboard. **OK**.

**C. Stato e resilienza**
- Comando consumato una volta: **OK**. «Chiudi tutto» rimesso a falso dopo la lettura (`demo_binance.py:1476-1480`); «Riparti» consumato
  solo con la scrittura del falso confermata (`_riparti` `:1687-1700`) e pulito all'entrata nel fermo (`_pulisci_riparti` `:1670-1685`).
  Sonde P1-P4: dopo ogni comando il valore su Firebase torna falso, tranne il caso C430 (conto bloccato, voluto).
- Scrittura su Firebase che fallisce: **OK** (immutato, C360).
- Flussi, candele, errori delle interfacce, orologio: **NON APPLICABILE**.

**D. Separazione fra paper, demo e conto vero**
- **OK**. La dashboard scrive solo `commands/demo_binance_2_chiudi_tutto` e `commands/demo_binance_2_riparti` dalla scheda del secondo
  demo, `commands/demo_binance_chiudi_tutto` e `commands/demo_binance_riparti` da quella del primo (`ComandiDemo.tsx:28-29`, scelti da
  `SchedaStrategia.tsx:78`); nessun'altra scrittura dei comandi del demo nella dashboard (ricerca di `set(ref` in `dashboard/app`).
- Il bot del secondo demo legge solo i suoi (`demo_binance_2.py:59-60`, `:81`; tutte le letture usano `self.COMANDO_*`,
  `demo_binance.py:1471`, `:1478`, `:1506`, `:1681-1695`); il conto vero ha i suoi (`conto_vero.py:129-136`, `:409`). Test
  `tests/test_demo_binance_2.py:121-123` (percorsi diversi), `:303-308` (il «riparti» del primo demo non tocca il secondo), `:385-410`
  (C414). Sonda P4: il «chiudi tutto» del secondo demo non ferma il primo, quello del primo non ferma il secondo, il «riparti» del secondo
  non riaccende il primo; nessuna chiave `/commands/conto_vero*` scritta.
- Ogni scheda riceve il fermo del suo ramo (`Strategie.tsx:33-34`, `dati.demi[s.ramo]`; `lib/strategie.ts:294-299`): il «Riparti» compare
  solo sulla scheda del conto fermo.
- Fatto dalla macchina: il secondo demo ha letto il suo conto vuoto (stato «acceso», 0 posizioni, `ops/results/0863-20dic-stato-chiavi-2.md:74-77`)
  mentre il primo demo ha 51 monete (`:186`): sono due conti diversi, il caso residuo C420 (stesso conto non visto) oggi non si presenta.

**E. Segreti e sicurezza**
- Nessuna chiave: **OK**. Le regole hanno solo i segnaposto (test `test_conto_vero.py:2023-2028`).
- Regole: **OK nel repo**. Le due nuove sono come quelle del primo demo: lettura e scrittura del solo proprietario, solo booleani
  (`database.rules.json:26-33`); la radice resta `".write": false` (`:4`); ogni scrittura aperta sta sotto `/commands` o `/azioni` (test
  `test_conto_vero.py:2014-2022`). Sotto un booleano non si scrive niente (la regola vede un oggetto e lo rifiuta).
- Regole pubblicate: **da confermare con Alessio**. L'ultima foto (12 novembre, mappa sezione 10) le dava senza i blocchi del demo e del
  conto vero; il punto 2 di `docs/da_fare_proprietario.md:18` è ancora aperto.
- Chiavi senza prelievo e limitate all'indirizzo: **da confermare con Alessio** (immutato).

**F. Test**
- `python -m pytest tests/test_conto_vero.py tests/test_demo_binance_2.py tests/test_demo_binance.py -q`: **227 passed in 13,99 s**.
- `cd dashboard && npx tsc --noEmit -p .`: **nessun errore** (uscita 0).
- Suite intera `python3 -m pytest tests/ -q`: **3365 passed in 244,42 s** (compresi i test dei limiti).
- Il test nuovo (`test_conto_vero.py:2045-2056`) guarda il sorgente: prende uno scambio dei percorsi fra i due conti e un percorso del
  conto vero nella scheda del demo. Non prende C431 (un terzo demo) né un comando del secondo demo nella scheda del conto vero (`:2038`
  guarda solo il primo).
- Sonde del revisore (`scratchpad/pulsanti_d2/sonde_pulsanti.py`): P1 «chiudi» da bloccato, P2 «riparti» sotto il pavimento,
  P3 «riparti» il giorno dello stop, P4 separazione fra i due demo, P5 stop senza massimi nuovi (6 passed).

### Cosa succede quando il proprietario preme (punto 1 del brief)

| Caso | «Chiudi tutto» | «Riparti» |
|---|---|---|
| Acceso, normale | chiude tutto con «solo riduzione», fermo «pulsante della dashboard», comando a falso; non riparte da solo (`test_dopo_il_pulsante_non_riparte_da_solo`) | il pulsante non c'è (solo da fermo) |
| Prima accensione con il conto non vuoto (C414) | **non letto né consumato**, niente chiuso (giusto: quelle posizioni non sono sue); resta vero e vale allo sblocco: a conto vuoto il conto entra nel fermo e serve «Riparti»; il primo acquisto slitta al lunedì dopo (P1). La scheda dice «inviato, il bot lo esegue entro un minuto» (C430) | il pulsante non c'è (nessun fermo) |
| Fermo dello stop, conto vuoto, sopra il pavimento | il pulsante non c'è (C429); dal file: tiene fermo (C350, test `:288-308`) | esce subito dal fermo, comando a falso, compra alla decisione del lunedì dopo, lo stesso giorno della ripartenza da sola (P3) |
| Fermo dello stop, conto non ancora vuoto | come sopra | rifiutato e consumato, allarme `riparti` «il conto non è vuoto»; la ripartenza da sola del giorno dopo resta (non segna il rifiuto) |
| Fermo dello stop sotto il pavimento del 65% (anche uno stop senza massimi nuovi, P5) | come sopra | rifiutato e consumato, allarme «serve un capitale nuovo»; il giorno dopo la ripartenza da sola è rifiutata e segnata (P2). Con un capitale nuovo nel file e «Riparti» riparte (`_riparti_ammesso`) |
| Fermo del pulsante | il pulsante non c'è | esce dal fermo, compra alla decisione dopo |

### Problemi

**C428 — Medio — il testo del fermo dopo lo stop dice una cosa falsa in due casi** (`RigaStato.tsx:30`).
Testo nuovo: «Riparte da solo il lunedì dopo, o con «Riparti» nella scheda del secondo demo». Il bot non riparte da solo se lo stop è
sotto il pavimento del 65% (C351: `demo_binance_2.py:289-302`, `:318-323`, `fermo.ripartenza_da_sola_rifiutata`) né se il pulsante è stato
premuto da fermo (C350: `:253-260`, `fermo.pulsante`). Sotto il pavimento anche «Riparti» è rifiutato senza un capitale nuovo nel file
(`demo_binance.py:1590-1617`).
**È il caso più probabile, non un caso limite** (sonda P5): il livello dello stop è il più alto fra il −35% dal massimo e il 65% del capitale (`demo_binance.py:305-309`), e «Riparti» vuole il conto sopra il 65% del capitale (`:1605`). Se il conto non ha fatto massimi nuovi, lo stop scatta proprio sul pavimento e tutti e due i modi di ripartire sono rifiutati. P5: dal capitale di partenza il conto scende a 6.490 su 10.000, il motivo è «stop sul conto: -35.1% dal massimo», il giorno dopo la ripartenza da sola è rifiutata e la riga dice ancora «Riparte da solo il lunedì dopo, o con «Riparti»». Il secondo demo compra la prima volta lunedì 21 dicembre: nelle prime settimane uno stop finisce quasi sempre così. Il messaggio del telefono del bot mette la condizione («a conto vuoto e sopra il pavimento», `demo_binance_2.py:327`), la dashboard no.
Scenario (P2): il conto sale a 12.000 e scende a 6.000. Lo stop scatta con il motivo «stop sul conto: -50.0% dal massimo»: il testo comincia
con «stop sul conto», quindi la riga dice «Riparte da solo il lunedì dopo, o con «Riparti»». Il proprietario preme «Riparti», la scheda
risponde «inviato», il bot lo rifiuta; il giorno dopo segna il rifiuto della ripartenza da sola. La riga resta uguale accanto all'allarme
«riparti non eseguito... serve un capitale nuovo»: due messaggi che si contraddicono, e il conto resta fermo per settimane se il
proprietario si fida del primo. Inoltre «o con «Riparti»» lascia credere che così ricompri prima, ma compra lo stesso il lunedì dopo (P3).
Correzione per la sessione principale: come `ComandiContoVero.tsx:179`, mostrare «riparte da solo» solo se il motivo comincia con «stop sul
conto» e non ci sono `fermo.pulsante` né `fermo.ripartenza_da_sola_rifiutata`. Con il rifiuto: «non riparte da solo: sotto il 65% del
capitale serve un capitale nuovo in ops/demo_binance_2_capitale, poi «Riparti»». Con il pulsante: «Per farlo ripartire: «Riparti»». Dire
che con «Riparti» riapre comunque alla decisione del lunedì dopo. Lo stesso testo nella scheda (`ComandiDemo.tsx:62-67`), che oggi per il
secondo demo non parla della ripartenza da sola. Un test che controlla le tre condizioni nel sorgente, come per il conto vero.

**C429 — Medio — manca il «Tieni fermo» che il bot indica al telefono** (`ComandiDemo.tsx:62-68`, `demo_binance_2.py:326-329`).
Dopo lo stop il bot manda al telefono: «riparte da solo [...] per tenerlo fermo: «chiudi tutto» (/commands/demo_binance_2_chiudi_tutto o un
testo nuovo in ops/demo_binance_2_chiudi_tutto)». Da fermo la scheda mostra solo «Riparti»: il «Chiudi tutto» si vede solo da acceso.
Scenario: mercoledì scatta lo stop. Il proprietario, dal telefono, vuole che il secondo demo non riparta da solo e cerca il pulsante: non
c'è. Gli restano un commit del file (non dal telefono) o la console di Firebase. Giovedì il conto riparte da solo e lunedì ricompra contro
la sua volontà. Sono soldi finti, quindi nessuna perdita vera, ma il comando di sicurezza promesso non è raggiungibile.
Correzione: per il secondo demo, nel fermo dello stop senza `pulsante` e senza rifiuto, un pulsante «Tieni fermo (non ripartire da solo)»
che scrive `commands/demo_binance_2_chiudi_tutto` vero, come `ComandiContoVero.tsx:185-188`. Il bot lo tratta già così (C350, test
`test_il_pulsante_premuto_da_fermo_tiene_fermo[dashboard]`). Allargare il test del sorgente.

**C430 — Basso — da bloccato (C414) il «Chiudi tutto» dice «inviato, il bot lo esegue entro un minuto»** (`ComandiDemo.tsx:39`, `:70`;
`demo_binance_2.py:234-235`). Il bot non lo legge finché il conto non è vuoto (giusto). Il comando resta vero e allo sblocco porta il conto
nel fermo, quindi il primo acquisto slitta di una settimana (P1, è C422). Lo stesso succede con un comando premuto da spento e trovato
all'accensione (anche nel primo demo, di prima). Correzione: con l'allarme `conto_non_vuoto` acceso (`demi.demo_binance_2.allarmi`),
pulsante disattivato o testo «il conto non è vuoto alla prima accensione: il bot non chiude posizioni che non sono sue; il comando vale
quando il conto è vuoto e lo ferma».

**C431 — Basso — il ramo che non è il secondo demo diventa il primo** (`SchedaStrategia.tsx:78`, `ComandiDemo.tsx:28-29`). Ogni scheda
`tipo: 'demo'` diversa da `demo_binance_2` scrive i comandi del **primo** demo. Oggi le schede demo sono due (`lib/strategie.ts:60-67`):
nessun guasto. Con un terzo conto demo aggiunto in `STRATEGIE` senza toccare queste righe, il suo «Chiudi tutto» chiuderebbe G1 sul primo
demo. Correzione: una tabella dei comandi per ramo, senza pulsanti per un ramo che non c'è. In `test_conto_vero.py:2045` controllare che
i rami demo di `STRATEGIE` siano esattamente quelli della tabella, e che `ComandiContoVero.tsx` non contenga i comandi del secondo demo
(oggi `:2038` guarda solo il primo).

**C432 — Basso, di prima — il `_meta` dei comandi del demo è sempre rifiutato** (`ComandiDemo.tsx:12`, `:38`; `database.rules.json`
senza regola per `commands/*_meta`, salvo `close_position_meta`). La scrittura di chi e quando viene rifiutata e ignorata in silenzio
(`.catch`); il commento promette «più `_meta` con chi e quando», che non arriva mai, per tutti e due i demo. Nessun effetto sugli ordini.
Correzione: togliere scrittura e commento, oppure una regola che accetta solo `{da: testo, ora: numero}`.

### Invarianti modificati

Nessuno nel bot. Nella mappa (`LIVE_PATH_MAP.md`, tabella del pulsante, riga del secondo demo): la dashboard ha ora i pulsanti del secondo
demo e le regole nel repo hanno i suoi due comandi (non committati, regole da pubblicare); C416 chiuso per la parte di dashboard e regole.

### Decisioni per Alessio

1. **Pubblicare le regole** di `firebase/database.rules.json` dalla console di Firebase, con il suo identificativo al posto di
   `REPLACE_WITH_YOUR_FIREBASE_UID` e quello delle azioni al posto di `REPLACE_WITH_STOCK_FIREBASE_UID`, oppure tenendo il blocco `/azioni`
   già pubblicato il 12 novembre. Senza, i pulsanti dei due demo e del conto vero rispondono «permesso negato».
2. **Il «Tieni fermo» sul secondo demo** (C429): lo vuole come sul conto vero? Senza, dopo uno stop il secondo demo riparte da solo e dal
   telefono non c'è modo di impedirlo.

### Domande aperte

1. Le regole pubblicate oggi sono ancora quelle della foto del 12 novembre, senza i blocchi del demo? Se sì, nemmeno i pulsanti del
   **primo** demo funzionano da allora, e i due nuovi non funzioneranno finché il proprietario non pubblica.
2. Numerazione: il brief diceva di partire da C427, che però è già usato nella revisione dello «stato» di oggi. Ho usato C428-C432; i
   prossimi partono da C433. Va bene così?

## Terzo controllo (20 dicembre 2026, sera): le correzioni nel commit `736d670`

**Esito: APPROVE.** C428, C429, C431 e C432 sono chiusi; C430 è chiuso, ma resta un testo da sistemare (C434). Ci sono due Bassi nuovi
(C433, C434), nessun Bloccante né Alto. Le correzioni non aprono percorsi nuovi e il bot non cambia.

**Impronte nel commit**
- Invariati rispetto alla revisione di sopra: `bot/portafoglio/demo_binance_2.py` 3ae882bf, `demo_binance.py` f01ba524,
  `bot/risk/hard_limits.py` 841f04e6, `firebase/database.rules.json` 1a670c4d.
- Cambiati: `ComandiDemo.tsx` 4c59c622, `SchedaStrategia.tsx` 472f10d8, `RigaStato.tsx` a97ffbea, `tests/test_conto_vero.py` 69b6b02c.
- `git diff 7a8536b 736d670` tocca in `bot/`, `firebase/`, `ops/` e `tests/` solo le regole (già viste) e il test.

**Nessun percorso nuovo**
- La dashboard scrive ancora solo i quattro comandi: `ComandiDemo.tsx:32-33` sceglie il percorso, la riga 86 («Tieni fermo») scrive il
  «chiudi tutto» del secondo demo.
- «Tieni fermo» compare solo per `demo_binance_2`, perché `daSolo` lo richiede (`:56`).
- `SchedaStrategia.tsx:78-82`: pulsanti solo per `demo_binance` e `demo_binance_2`. Un'altra scheda demo non ne ha (`null`), il conto
  vero ha i suoi (C431 chiuso, test `test_conto_vero.py:2056`).

**I testi dicono il vero?** (confrontati con il bot)
- «Tieni fermo» (C429 chiuso). Da fermo il bot legge il «chiudi tutto», lo rimette a falso, non richiude e segna `fermo.pulsante`
  (`demo_binance.py:1471-1480`, `demo_binance_2.py:253-260`). Da lì niente ripartenza da sola (`:281`); test
  `test_il_pulsante_premuto_da_fermo_tiene_fermo[dashboard]`. Poi la scheda mostra «Non riparte da solo»: giusto. Se il pulsante arriva
  nel minuto in cui il conto è appena ripartito, il bot chiude il conto vuoto e lo ferma: è comunque quello che il proprietario voleva.
- «Riparte da solo dal giorno dopo (a conto vuoto e sopra il 65% del capitale) e compra alla prima decisione di F5 dopo il giorno dello
  stop» (C428 chiuso). Le condizioni sono quelle di `_ripartenza_da_sola_dovuta` (`demo_binance_2.py:273-287`) e del controllo del
  «riparti» (`demo_binance.py:1605`), compreso il caso del pulsante e del rifiuto (`ComandiDemo.tsx:56-57`, come il conto vero).
- «Con «Riparti» esce subito dal fermo, ma compra lo stesso il lunedì dopo»: vero (prova P3).
- «Non riparte da solo. [...] serve prima un capitale nuovo (chiedilo in chat), poi «Riparti»»: vero (prova P2; con il capitale nuovo
  nel file, il «riparti» del proprietario passa, `demo_binance.py:1605`).
- «Per farlo ripartire: «Riparti», a conto vuoto e sopra il 65% del capitale; compra alla prossima decisione del lunedì»: vero, anche dopo
  il pulsante (il controllo del 65% vale sempre).
- Da bloccato (C430 chiuso): «il bot non manda ordini, nemmeno «chiudi tutto», finché il conto non è vuoto» e «inviato; [...] il bot lo
  esegue quando il conto è vuoto» sono veri (prova P1). La scheda legge `allarmi/conto_non_vuoto`, scritto dal bot come
  `{ora, testo}` (`demo_binance.py:784`) e tolto quando il conto è vuoto.
- `RigaStato.tsx` rimanda alla scheda: niente più frasi sbagliate. Il commento sul `_meta` ora dice il vero (C432 chiuso).

**C433 — Basso — «sotto il 65%» è deciso con un valore vecchio** (`ComandiDemo.tsx:54-55`).
- Da fermo il bot non riscrive lo stato. La scheda usa quindi il valore scritto allo stop, letto prima delle chiusure
  (`demo_binance.py:1220`). Se la chiusura si è interrotta usa l'ultima valutazione dell'ora (`:2197`).
- Il bot invece decide con il valore letto al momento del «riparti», dopo le chiusure (`:1605`), e con «minore o uguale» dove la scheda
  usa «minore».
- Caso concreto: uno stop di pochi decimi sopra il pavimento, che le commissioni e lo scarto delle chiusure portano sotto. La scheda dice
  «riparte da solo» e il giorno dopo il bot rifiuta. Dopo il rifiuto la scheda passa a «Non riparte da solo. Per farlo ripartire:
  «Riparti», a conto vuoto e sopra il 65%», senza dire che serve un capitale nuovo; l'allarme `riparti` però lo dice.
- Tutti i testi scrivono la condizione («sopra il 65%»), quindi non dicono il falso: è solo poco preciso, in una finestra stretta.
- Correzione, per il backlog: con `ripartenza_da_sola_rifiutata` dire sempre che serve un capitale nuovo. Oppure il bot scrive il valore
  nel fermo a ogni controllo (modifica al bot, da rivedere).

**C434 — Basso — da bloccato la conferma contraddice la nota** (`ComandiDemo.tsx:99-111`).
- Dopo il primo clic sparisce la nota «il bot non manda ordini, nemmeno «chiudi tutto»». Compare la conferma di sempre: «Chiude tutte le
  posizioni del secondo conto demo a mercato e lo ferma finché non premi «Riparti»».
- Il bot non chiude quelle posizioni (non sono sue). Quando il conto è vuoto lo ferma soltanto.
- Correzione: da bloccato, conferma con il testo «Il bot non chiude le posizioni che ci sono: quando il conto è vuoto lo ferma, poi serve
  «Riparti»».

**Test e controlli**
- `python -m pytest tests/test_conto_vero.py tests/test_demo_binance_2.py tests/test_demo_binance.py -q`: **227 passed in 10,31 s**.
- `cd dashboard && npx tsc --noEmit -p .`: **nessun errore** (uscita 0).
- Le prove a mano P1-P5 valgono ancora: il bot non è cambiato.

**Memoria**: il commit di questo controllo lo fa la sessione principale. Il revisore può usare Bash solo per `git diff`, `git log`, test
e ricerche, quindi non committa.

