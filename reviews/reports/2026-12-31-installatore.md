# Le installazioni delle azioni fatte dalla sessione (31 dicembre 2026, area crypto, custode)

### Riepilogo e verdetto
**Seconda passata (13:27-13:40 UTC): APPROVE**, sezione in fondo. Quello che segue è la prima passata, com'era.

**Prima passata: REQUEST CHANGES.** Nessun Bloccante, tre Alti (C524, C525, C526), quattro Medi, sette Bassi. L'impianto è buono e va tenuto; i tre Alti si chiudono con poche righe, le cure di C524, C525 e C527 sono già provate qui.

1. **C524**: tre prove a vuoto di fila e il ritorno indietro punta a una versione che l'installatore ha appena cancellato. Il secondo demo resta senza programma e senza allarme, con le posizioni aperte, e l'installatore non riesce più a ripararlo.
2. **C525**: il rapporto con l'APPROVE non è legato alla versione ordinata. Con il rapporto vero di oggi passa anche la versione delle 12:47, quella che vende la 20 contro l'ultima decisione del proprietario.
3. **C526** (solo se l'ordine comprende il primo demo): la sua «prova» non carica né la strategia né le librerie, e le librerie aggiornate non tornano indietro.

Per il primo uso vero (solo il secondo demo) servono C524 e C525. C526 si può chiudere per ora non accettando `demo1` negli ordini.

### Oggetto
Ramo `claude/brave-albattani-1b12fv`, non salvato, sopra `ece3318d`. File cambiati durante la revisione e riletti alle 13:10 UTC. Impronte (sha256, prime 16 cifre), uguali anche alla fine:

| File | Impronta |
|---|---|
| `scripts/installa_azioni.py` | ba41f6ed6163a41d |
| `scripts/ordina_installazione.py` | e130cb99df823953 |
| `tests/test_installazioni.py` | 80d9378dc5a501c5 |
| `scripts/abilita_installazioni.sh` | e6c1f3cb818e7285 |
| `.claude/hooks/installatore.py` | 6cb6da74e0f31bb5 |
| `.claude/agents/installer.md` | d142ed3d81f58697 |
| `ops/allowlist.example` | 08495ba947e04148 |
| `stock/servizio/installa.sh` (già in uso) | 3c131392b04b07e2 |
| `stock/demo2/macchina/installa_demo2.sh` (già in uso) | 355491638fd25d68 |

Invarianti toccati: il canale `ops/` (mappa, sezione 11). Niente di `bot/`, `firebase/`, `hard_limits.py`.

**Eseguito.** Macchina finta (`scratchpad/installatore/sonde/`): il programma vero e i due installatori veri con i percorsi spostati; finti solo l'ambiente Python, `pip`, `controllo.py`, `systemctl`, `journalctl`, `runuser`. Disco pieno provato con un disco piccolo vero.
Il gancio provato come processo. Test: `tests/test_installazioni.py`, `test_agenti_uguali.py`, `test_ops_agent.py`, `test_hook_aree.py` 274 passati; suite intera: vedi sezione F.
**Non eseguito**: gli installatori con le librerie vere; niente sulla macchina; il lavoro dell'agente dentro una sessione vera. Una sonda è stata fermata dal controllo automatico (conteneva un ripristino forzato, vietato): rifatta con un archivio finto e sole letture sul repository vero.

### Risposte alle sette domande
1. **Solo demo, solo approvata, mai nei minuti sbagliati, mai due volte.** Solo demo: sì (indirizzo esatto in tutti e due i file, un indirizzo diverso o mancante ferma; in più i programmi rifiutano da soli le chiavi vere). Approvata: **no** (C525).
   Minuti: ora legale giusta; una partenza fra le 12:19 e le 12:24 di New York può finire dentro il giro delle 12:33, quello che compra e vende nei giorni corti (C531); nel pomeriggio il margine basta. Due volte: sì, con due casi piccoli (C532).
2. **Interruzioni.** I 900 secondi reggono: 780 per tutto, poi ogni comando è fermato con i suoi figli. Rete giù o disco pieno durante le librerie: torna tutto come prima (provato). Disco pieno al momento del ritorno: non torna (C527). Macchina spenta a metà: C528.
   In `/var/tmp` e `.git/worktrees` resta qualcosa solo se il programma viene ucciso (C536). La cartella di lavoro separata non disturba `ops_agent` né il bot: ha il suo indice, non cambia il ramo né i file del repository; `ops_agent` intanto aspetta (C536).
3. **Segreti.** Bene: i programmi lanciati partono con un ambiente di quattro voci (provato dai test), e le risposte passano dall'oscuramento. Le sette letture non aprono chiavi; stato e giornale erano già pubblici nel repository. Resta C533.
4. **Il blocco dell'agente.** Regge: comandi concatenati, commenti, a capo, altri strumenti, tutti fermati; altri agenti e sessione principale non toccati. Non vale se al suo posto lavora un agente generico, cioè proprio il primo uso previsto dalle regole (C529).
5. **`abilita_installazioni.sh`.** Tocca solo la lista, non aggiunge voci distruttive, si rilancia senza effetti. Piccolezze in C534.
6. **Chi riesce a scrivere nel ramo.** Non è peggio di oggi: `ops_agent.py` gira già da root dal ramo a ogni minuto. P78 è scritto giusto. Va solo detto che il controllo dell'APPROVE non è una barriera contro un attacco: chi scrive l'ordine può scrivere anche il rapporto. È una protezione dagli errori, ed è per questo che C525 conta.
7. **Il primo uso vero.** Niente nei documenti lo farebbe fallire: stato della macchina più nuovo di quello nel repository, Python 3.12.3, 60 GB liberi (18 dicembre), `FERMO` nel repository presente, fonti necessarie solo due. Servono prima: C524 e C525, il comando del proprietario
   (`abilita_installazioni.sh`), l'ordine con `0536da50` o un salvataggio con gli stessi file. **Oggi**: partenza entro le 17:15 UTC, oppure fra le 17:55 e le 20:10; dopo le 21:10 UTC la vendita della 50 slitta al 4 gennaio.
   **Le tre versioni del 23 dicembre sono già sulla macchina**: quindi il guasto di C524 arriva proprio al terzo tentativo.

**Il ritorno indietro va limitato alle parti dell'ordine?** Sì. Oggi, con un ordine per il solo secondo demo, il ritorno comincia riscrivendo il codice del primo, che nessuno ha toccato: se lì qualcosa non va (disco pieno) il secondo demo non torna più (C527, provato), e per un attimo la cartella del primo
non esiste, mentre il suo servizio parte ogni 5 minuti.

### Checklist A–F
**A. Limiti e interruttori.** Limiti fissi: OK, non toccati. Limiti in configurazione, parametri della dashboard: NON APPLICABILE. Pulsante che chiude tutto: OK dalla dashboard; i file `ops/…chiudi_tutto` e la guardia del bot aspettano la fine dell'installazione, come già per ogni voce lunga (C536).
**B. Ordini.** NON APPLICABILE: il programma non manda ordini e la prova è a secco (`avvia.py:245-267`). Timer mai accesi, spenti o fermati: OK (`installa_azioni.py`, solo `start` della prova e `daemon-reload`).
**C. Stato e resilienza.** PROBLEMA: C524, C527, C528. OK: tempi, figli fermati, rete giù, disco pieno durante le librerie.
**D. Separazione.** OK: solo indirizzi del demo; il conto vero delle crypto e il bot non sono raggiungibili da qui.
**E. Segreti.** OK, con C533.
**F. Test.** PROBLEMA: nei test gli installatori sono finti e scrivono sempre `v-nuova`, quindi la pulizia delle vecchie versioni (C524) non si vede; nessun test per una versione diversa da quella rivista (C525), per un'interruzione (C528), per il contenuto della prova del primo demo (C526).
Suite intera `python3 -m pytest tests/ -q`: 3804 passati (in fondo).

### Problemi

**C524, Alto. Dopo tre prove a vuoto di fila il secondo demo resta senza programma.** `scripts/installa_azioni.py`, `Copia.rimetti`; `stock/demo2/macchina/installa_demo2.sh`, «si tengono le ultime tre».
Scenario: l'installatore, a ogni passaggio, cancella le versioni oltre le ultime tre **prima** della prova. Il ritorno rimette il collegamento ma lascia sul disco la versione bocciata. Oggi ci sono tre versioni; quella in uso è la più nuova. Prima prova a vuoto (una fonte dei prezzi giù basta): resta fra le ultime tre;
seconda: è la più vecchia delle tre; terza: viene cancellata, e il programma stampa «rimessa la versione di prima» con un collegamento a una cartella che non c'è. Provato con l'installatore vero. Da lì: nessun giro, nessun allarme (il servizio dell'allarme usa lo stesso collegamento), le posizioni a leva 2 restano, e
l'installazione dopo risponde «questa non è la macchina delle azioni», quindi serve il proprietario al terminale. L'agente può rimandare lo stesso ordine quante volte vuole: il «una volta sola» è solo nel suo testo.
Correzione (provata, sei prove a vuoto e la settima buona): `Copia` segna le cartelle `v-*` che ci sono; `rimetti`, dopo aver rimesso il collegamento, cancella quelle nuove. Test con la pulizia vera dell'installatore e quattro prove a vuoto.

**C525, Alto. L'APPROVE non è legato alla versione che si installa.** `scripts/installa_azioni.py`, `controlla_versione`; `scripts/ordina_installazione.py`, `controlla`.
La macchina guarda solo che il rapporto contenga la parola APPROVE. La sessione confronta l'ora dell'ultimo cambio **del ramo**, non della versione ordinata, con sei ore di tolleranza e solo sui file `.py`. Passano tutti (provato): una versione **prima** di quella rivista; codice cambiato un minuto fa e mai rivisto;
l'installatore `.sh` o un servizio cambiati dopo; un rapporto che dice «REQUEST CHANGES, per arrivare a un APPROVE servono…».
Scenario di oggi, sul repository vero: con `2026-12-31-demo2-chiusura-50-96.md` passa la versione `b6c37db8` delle 12:47, dove la 20 è chiusa. Un identificativo copiato dal salvataggio sbagliato e stasera la macchina vende tutto, contro «Ok solo queste 4». È l'Alto R2 di quel rapporto, che qui nessun controllo ferma.
Correzione (provata in lettura: `0536da50` e il ramo di adesso passano, `b6c37db8` e `3e91336b` no), nella funzione comune così vale anche sulla macchina: `R` = ultimo salvataggio che tocca il rapporto (`git log -1 --format=%H -- <rapporto>`), poi `git diff --quiet R <commit> -- <file della parte>` deve essere vuoto. File:
per `demo2` quelli di `file.txt` della versione ordinata più `stock/demo2/macchina/`, per `demo1` `stock/servizio/`; esclusi test e `.md`. Le sei ore si tolgono. Resta scoperto il rapporto negativo che nomina APPROVE: una riga fissa scritta dal revisore, per esempio `INSTALLABILE: demo2`, e la macchina cerca quella per le parti ordinate.

**C526, Alto (solo ordini con `demo1`). La prova del primo demo non prova niente e le sue librerie non tornano indietro.** `scripts/installa_azioni.py`, `prova`; `stock/servizio/servizio_azioni.py:272-286`; `stock/servizio/installa.sh`, riga di `pip`.
`--prova` stampa un conto finto: non carica `strategia_vix.py`, `requests`, `firebase_admin`. Provato: con la strategia che non è nemmeno Python e le due librerie rotte esce con zero. In più `installa.sh` aggiorna ogni volta le librerie all'ultima uscita, nell'ambiente usato dal servizio acceso, e `Copia` non lo salva.
Scenario: `pip` si ferma a metà, o esce una versione nuova che non va: la risposta è «INSTALLATA», oppure «rimessa la versione di prima», ma il servizio cade a ogni giro; senza la libreria di Firebase non parte nemmeno l'allarme, e le quote della regola sul VIX restano senza nessuno.
Correzione: per ora `leggi_ordine` accetta solo `demo2` (una riga, e il primo uso non ne ha bisogno). Prima di riaprire `demo1`: la prova carica davvero `requests`, `firebase_admin`, `strategia_vix` e `servizio_azioni` con l'ambiente del servizio; `Copia` salva e rimette anche `/opt/trading-stock/venv`.

**C527, Medio. Il ritorno tocca anche il demo che non c'entra, e con il disco pieno non riesce.** `Copia.rimetti`. Copia prima il codice del primo demo; se il disco è pieno cade lì, il collegamento del secondo resta sulla versione bocciata e la copia salvata viene cancellata (provato). I file dei servizi si
riscrivono sul posto: a disco pieno uno può restare vuoto. Correzione (provata): solo le parti dell'ordine; prima il collegamento, che non chiede spazio; i file dei servizi solo se diversi, con un file accanto e uno scambio.

**C528, Medio. Se la macchina si spegne a metà, «la versione di prima» diventa quella nuova.** Al riavvio la richiesta senza risposta riparte da sola: `Copia` fotografa la situazione a metà, e se la prova non riesce rimette quella (provato). Se il riavvio cade nei minuti vietati, risponde «NON INSTALLATA» ma la
versione mai provata è già in uso. Correzione: tenere la copia e un segno «in corso» in `/var/lib/trading-installazioni/` finché non c'è l'esito; se all'avvio il segno c'è, prima di tutto (anche dei minuti vietati) rimettere quella copia.

**C529, Medio. Il primo uso previsto è senza blocco.** `REGOLE_COMUNI.md`, sezione 5c, punto 3: se la sessione non vede ancora `installer` si chiama un agente generico. Il gancio guarda il nome dell'agente, quindi il generico può fare tutto (provato). Correzione: in quel caso i tre comandi li lancia la sessione
principale, che ha già dato l'ordine; niente agente generico.

**C530, Medio. Mandare la richiesta può lasciare a metà la cartella della sessione.** `ordina_installazione.py`, `manda`: con un conflitto `git merge` si ferma, il programma riprova quattro volte e poi esce lasciando i file con i segni del conflitto (provato). In più pubblica tutti i salvataggi locali della sessione,
anche quelli che non voleva ancora pubblicare. Correzione: `git merge --abort` quando non riesce; fermarsi se `origin/<ramo>..HEAD` contiene altro oltre all'ordine e alla richiesta, o almeno dirlo.

**Bassi.**
* **C531** `NON_ADESSO`: la prima fascia parta dalle 12:10 invece che dalle 12:25 (partenze fra 12:19 e 12:24 finiscono nel giro delle 12:33; conta nei giorni corti).
* **C532** Il file delle installazioni fatte: vuoto o rovinato fa cadere ogni installazione dopo; se il proprietario rimette a mano un'altra versione, lo stesso ordine risponde «GIÀ INSTALLATA» (provati). Leggerlo senza cadere, scriverlo con uno scambio, e per `demo2` confrontare con `attuale/codice/VERSIONE`.
* **C533** Tre letture nuove (esito, parti, giornale) aprono da root file che appartengono all'utente del servizio `azioni-demo2`: un collegamento messo lì finirebbe nella risposta pubblica. Con `runuser -u nobody -- cat …` (i file sono leggibili da tutti) il problema sparisce; per l'ultimo giro del primo demo, che `nobody` non legge, `dd if=… iflag=nofollow status=none`.
* **C534** `abilita_installazioni.sh`: stampi la riga intera che aggiunge, non solo il nome, perché il proprietario veda cosa accetta; rilanciato, sovrascrive la copia `.prima`; una voce spenta con `#` torna.
* **C535** `--esito` aspetta otto minuti, ma il comando si ferma o passa in sottofondo dopo due se non si chiede di più: scriverlo in `installer.md` (tempo massimo dieci minuti).
* **C536** Si copia tutto il repository, 1 GB, per usare solo `stock/`; se il programma è ucciso resta in `/var/tmp` con la voce in `.git/worktrees`. Preparare solo `stock/` e, all'avvio, togliere i resti. Mentre lavora (qualche minuto, al massimo 15) si fermano la guardia del bot, i file `ops/…chiudi_tutto` e ogni
  altra richiesta: da riguardare prima del conto vero, insieme a P78.
* **C537** Manca una lettura che dica quale versione ha il primo demo: `grep -n ^CHIUSA /opt/trading-stock/codice/strategia_vix.py` risponderebbe alla domanda lasciata aperta dalla revisione delle azioni.

### Cosa regge
* L'ordine non passa parametri: la voce della lista non accetta argomenti, e versione, parti, area, ora e percorsi del rapporto sono controllati prima di toccare qualcosa. Un ordine storto non tocca niente (15 casi nei test).
* Solo conti demo, con due controlli separati. Nessun timer acceso, spento o fermato, nessun riavvio del bot.
* Il tempo massimo è pensato bene: i figli si fermano davvero e il ritorno ha il suo margine. Una prova a vuoto singola, le librerie che non si scaricano, il disco che si riempie: tutto torna com'era.
* L'ambiente pulito e le risposte oscurate tengono fuori le chiavi. Il blocco dell'agente è stretto e non tocca nessun altro.
* Una richiesta rieseguita per errore si ferma da sola dopo 48 ore.

### Invarianti modificati
| Invariante | Prima | Dopo |
|---|---|---|
| Chi porta codice nuovo sui due demo delle azioni | solo il proprietario, al terminale | anche la sessione, con un ordine nel ramo e la voce `installa-azioni` (dopo il suo comando di attivazione) |
| Voci della lista delle crypto che riguardano un'altra area | nessuna | otto, eseguite da root |
Limiti fissi, interruttori, conto vero e demo delle crypto: invariati.

### Decisioni per Alessio
Nessuna nuova. Resta suo il comando di attivazione, da lanciare dopo le correzioni.

### Domande aperte
1. (dalla revisione delle azioni, ancora senza risposta) Il proprietario ha già lanciato oggi l'installatore del primo demo con la versione delle 12:47? Se sì, stasera fra le 21:40 e le 21:48 italiane la regola sul VIX vende tutto. Con C537 lo si leggerebbe dalla macchina.
2. Il passaggio del nome dell'agente al gancio è lo stesso già usato per gli scout: qui è provato con ingressi scritti a mano, non dentro una sessione vera. Al primo uso di `installer` conviene chiedergli un comando vietato innocuo e vedere che venga fermato.

### Suite intera
`python3 -m pytest tests/ -q` sulle impronte in testa: **3804 passati**, 0 falliti (284 s). La suite della ricerca non è stata lanciata: `bot/`, `backtesting/` e `research/src/` non cambiano.

## Seconda passata (31 dicembre 2026, dalle 13:27 UTC, non salvata sopra `9fd3f1eb`)

### Verdetto
**APPROVE.** Nessun Bloccante, nessun Alto. C524, C525, C526, C527 chiusi; C528 chiuso con un resto (C538); C529-C535 e C537 chiusi; C536 in P79. Due Medi e tre Bassi nuovi: tre si chiudono con poche righe già provate, che questo APPROVE comprende (sotto, «La copia con le cure»).
Questo rapporto **non** porta la riga fissa per l'installazione: qui si rivede l'installatore, non il codice del demo. Con la riga, un ordine potrebbe citarlo al posto del rapporto delle azioni, e la versione «rivista» sarebbe quella di un codice che qui nessuno ha letto. L'ordine di oggi cita `stock/revisioni/2026-12-31-demo2-chiusura-50-96.md`.

| File | Impronta (sha256, prime 16) |
|---|---|
| `scripts/installa_azioni.py` | dabb3494afe7b007 (approvato) oppure 67843933eca3408d (con le cure, approvato) |
| `scripts/ordina_installazione.py` | 694ce2d70dc0ca34 |
| `scripts/abilita_installazioni.sh` | b29b7a72684b6c23 |
| `ops/allowlist.example` | 266556c5014ec7a1 |
| `tests/test_installazioni.py` | 20d36f62e972c292 |
| `.claude/agents/installer.md` | af9a3dad44613e9b |
| `.claude/agents/live-path-reviewer.md` | 03179d0a866bfc3f |
| `.claude/hooks/installatore.py` | 6cb6da74e0f31bb5 (uguale) |

### Le quattro cose chieste
1. **Il ritorno interrotto a sua volta.** Regge: si può rifare da capo quante volte serve. Provato togliendo la corrente prima di ogni singola scrittura. Codice consegnato: 128 punti con la prova buona, i primi 118 circa con quella a vuoto (la sonda si è fermata per tempo). Copia con le cure: tutti i 129 e i 213 punti, 154 casi con due interruzioni di fila, 120 momenti a caso mentre lavorava l'installatore vero (cinque segnati male dalla sonda, riletti: erano giusti, la versione nuova aveva già passato la prova). La versione in uso esiste sempre ed è quella giusta; l'unico difetto è C538.
2. **`worktree add --no-checkout` e `checkout <versione> -- stock`.** Funziona con l'installatore vero: trova `stock/`, legge la versione giusta (`VERSIONE` = l'inizio dell'identificativo ordinato), la seconda volta risponde «GIÀ INSTALLATA». Non resta niente in `/var/tmp` né in `.git/worktrees`.
3. **`dd` e `runuser`.** `dd` rifiuta un collegamento al posto del file e segue quello della cartella, come serve al primo demo; `runuser -u nobody` legge un file leggibile da tutti. La lista si interpreta bene, nessuna voce accetta argomenti. `azioni-demo1-spenta` che risponde «codice 1, nessun output» vuol dire: regola sul VIX accesa.
   Da vedere sulla macchina: i permessi veri dei tre file del secondo demo.
4. **Una richiesta bloccata per sempre.** Sì, in un caso: C538. E in un secondo che chiede una mano umana prima: C540.

### Problemi nuovi
**C538, Medio. Se la corrente va via mentre si cancella la memoria, nessun ordine passa più.** `installa_azioni.py:199` e `:241`, `shutil.rmtree` di `in_corso`: `stato.json` sparisce per primo, la cartella resta, e ogni giro dopo risponde «non so quale versione rimettere». Provato: sei punti con la prova buona e sei con quella a vuoto. Il demo sta bene (versione giusta in uso),
ma serve il proprietario al terminale. Lo stesso se la corrente va via nei primi secondi, con `stato.json` non ancora scritto davvero sul disco. Cura: cambiare nome alla cartella in un colpo solo e poi cancellarla; `os.sync()` prima di darle il nome buono. Con la cura: zero casi.

**C539, Medio. La riga fissa vale anche se dopo c'è una passata contraria.** `installa_azioni.py:123`. Qui un rapporto ha quasi sempre più passate nello stesso file. Provato: APPROVE con la riga, codice cambiato, seconda passata «REQUEST CHANGES» aggiunta sotto e tutto salvato insieme: si installa. Cura: la riga deve essere l'ultima del rapporto (`\W*\Z` al
posto di `\b`), e in `live-path-reviewer.md` va aggiunto «l'ultima riga; una passata dopo la toglie».

**C540, Basso. Se in uso c'è una versione più vecchia delle ultime due** (collegamento rimesso a mano), l'installatore la cancella e il ritorno non la trova: demo senza programma, e poi ogni ordine si ferma lì (provato). Con le installazioni normali non succede. Cura: non cominciare, e dirlo.

**C541, Basso. Senza la riga fissa basta un APPROVE qualsiasi**, anche di un rapporto che parla d'altro, salvato dopo un cambio mai rivisto. Serve solo per il rapporto di oggi: dal prossimo si accetti solo la riga fissa.

**C542, Basso. Un ritocco fatto dopo l'APPROVE e salvato insieme al rapporto passa per rivisto.** È il limite del confronto che avevo proposto io. Per oggi l'ho controllato a mano: in `0536da50` i sei file hanno le impronte scritte nel rapporto delle azioni. Più avanti: l'impronta dentro la riga fissa. Fino ad allora il rapporto si salva
da solo, prima dei ritocchi.

### La copia con le cure
`installa_curata.py`, impronta 67843933eca3408d, nella cartella delle sonde (`scratchpad/installatore/sonde/`): C538, C539 e C540, venti righe. Passa i 40 test del progetto e tutte le sonde. Copiata com'è su `scripts/installa_azioni.py`, l'APPROVE vale senza un'altra passata; se cambia altro, no. Nei test conviene aggiungere: la
corrente tolta durante la cancellazione della memoria; la riga fissa seguita da una passata contraria.

### Checklist A–F
A OK (P79 per la guardia e i file che chiudono tutto). B NON APPLICABILE. C OK, con C538 e C540. D OK. E OK (C533 chiuso). F OK: gli installatori finti ora puliscono come quello vero; mancano i due test qui sopra. Suite intera sulle impronte approvate: **3813 passati**, 0 falliti.

### Il primo uso
Ordine: versione `0536da505b45f41e2483022001fe40cfa7ea1564`, `parti` `["demo2"]`. Passano anche `ed9d5c2a` e `9fd3f1eb`; `b6c37db8` e `3e91336b` si fermano. **Richiesta entro le 17:00 UTC** (le 18 italiane; il programma non parte più dalle 17:10), oppure fra le 17:55 e le 20:00. Dopo, la vendita slitta al 4 gennaio.
Prima il proprietario lancia una volta sola il comando di attivazione, dopo il salvataggio e la pubblicazione.

### Domande aperte
La prima passata ne aveva due. La prima ha ora la sua lettura (`azioni-demo1-spenta`): se risponde con una data, il primo demo stasera vende tutto e va rimesso a mano prima delle 21:25 italiane. La seconda resta: al primo uso di `installer`, provare un comando vietato innocuo.
