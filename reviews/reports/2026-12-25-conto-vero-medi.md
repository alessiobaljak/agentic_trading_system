# I Medi dell'accensione del conto vero (C371, C372, C373, C312, C353, C281) — 25 dicembre 2026

## Riepilogo e verdetto
**APPROVE per il commit** e, dal codice, per il riavvio (con l'ok di Alessio; il conto vero è spento e il codice nuovo non gira finché lo
resta). Nessun problema Bloccante o Alto. Due **Medi per l'accensione**: C449 (c'era già, la frase nuova del piano lo racconta al contrario) e
C450 (nasce con questa modifica). Quattro Bassi: C451-C454.

Cosa regge, provato:
- **Il pulsante non resta più bloccato da una copia storta.** Ho guastato 70 campi della copia in 12 modi (840 copie): con il codice di prima 33
  copie tenevano fermo il pulsante per sempre e 42 lo stop; con quello nuovo **zero per il pulsante** e 2 per lo stop (un capitale o una somma
  dei redditi di 1 seguito da 308 zeri, C454). Le chiusure arrivano al terzo giro, circa due minuti dopo il primo.
- **Un guasto di Binance non chiude tutto.** Rete giù, errori 500, blocchi 429 e pagine non leggibili per dieci minuti subito dopo la ripresa:
  nessuna chiusura, e poi tutto riprende.
- **Il ribilancio a metà si finisce.** File perso in 24 minuti diversi fra le 00:06 e le 01:10: alla fine le posizioni sono sempre quelle della
  decisione, niente ordini doppi, anche perdendo il file quattro volte di fila.
- **Gli ordini normali non cambiano.** Cinque settimane con lo stesso copione, codice di prima contro nuovo: richieste identiche una per una per
  F5 sul conto vero (con e senza stop), secondo demo e G1. Demo e paper non sono toccati (i loro file sono invariati).
- **Durante le sei ore di attesa** pulsante e stop funzionano.

## Oggetto (branch, commit, file toccati, invarianti coinvolti)
Branch `claude/brave-albattani-1b12fv`, non committato; all'inizio sopra `e3aeb0d`, alla fine sopra `e28370a` (i commit in mezzo non toccano
`bot/`). Durante la revisione è cambiata una riga del piano (minimo di 500 «confermato il 13 dicembre», giusto): rivista.

| File | md5 | Cosa cambia |
|---|---|---|
| `bot/portafoglio/conto_vero.py` | 9df15c4d | `_passo_dopo_la_copia` (`:769-790`), `conto_ridotto` (`:760-767`), `_stato_perso` (`:905-923`), forma dei redditi (`:936-942`), decisione da rifare (`:1012-1019`), `protezioni` (`:1166-1180`), `_prelevato` (`:1503-1521`), `_fase_nuova_adesso` (`:1767-1796`), `ribilancia` (`:1856-1859`), avvio (`:1888`) |
| `tests/test_conto_vero_medi_dicembre.py` (nuovo) | ebb4b4d6 | 15 test |
| `tests/test_conto_vero_correzioni.py` | 7809f4d0 | il test di C366 adattato: controllato, nessuna sicurezza tolta |
| `docs/conto_vero.md` | 8b29ffcc | sezione 4 riscritta, punto 6 |

`git diff` md5 **66de1098034700ae2478786f7259af31**; `git diff -- bot tests` md5 **3721d7be14349bf9c41bde8a5b4dfaf6**; più il file nuovo qui sopra.
Invariati: `hard_limits.py` 841f04e6, `config.py` 612bf80a, `main.py` 687b5699, `demo_binance.py`, `demo_binance_2.py`, `f5.py`, `miscela.py`, `firebase/`.

### Le voci
| Voce | Esito | Prova |
|---|---|---|
| C371 copia che dà errore a ogni giro | **chiuso** | 840 copie guaste per tre comandi (subito e al sesto giro); W4, W6, Y8 (disco pieno), Y10 |
| C372 una risposta storta chiude tutto | **chiuso** | una o due risposte storte: niente; W1 |
| C373 ribilancio a metà dopo la ripresa | **chiuso** | Z1-Z9, K2-K5 |
| C312 attesa senza fine dei redditi | **chiuso** come attesa; costo nuovo C450 | Y1-Y7, Y11 |
| C353 testi sulla ripartenza | **chiuso** | avvio `:1888`, testata `:12-13`, piano lettera h; telefono e scheda c'erano già |
| C281 lista delle decisioni | **chiuso in parte** | lettere giuste salvo c e d; mancano cinque decisioni (C453) |

## Le sonde
| Sonda | Cosa | Esito |
|---|---|---|
| Copie guaste | 70 campi, 11 valori sbagliati e il campo tolto; pulsante, stop, prelievo con pulsante | sopra |
| Parità | cinque settimane, prima e dopo | identiche |
| Z1, Z2 | file perso in ogni momento dell'ora; perso quattro volte | posizioni giuste; dopo l'ora niente si rifà |
| Z3 | versione non approvata alla ripresa: sblocco giovedì, o il lunedì dopo alle 00:01 | giovedì la finisce; il lunedì dopo no, aspetta quella nuova |
| Z4 | saldo sotto alla ripresa (perdita di 100) | nessun ordine per cinque minuti, poi sul valore giusto (900) |
| Z5 | fase del prelievo, redditi illeggibili e decisione da rifare insieme | sei ore, poi una chiusura sola e riapertura con 600 |
| Z6 | prelievo che porta a 400 con la decisione da rifare | chiude dopo pochi minuti invece del lunedì dopo; resta vuoto |
| Z7 | stop o pulsante fra la ripresa e la decisione rifatta | non ricompra la stessa settimana; compra il lunedì dopo |
| Z8 | miscela persa a cavallo della mezzanotte | rifà quella di ieri e un'ora dopo quella di oggi: posizioni giuste, un giro di commissioni in più (C454) |
| Z9 | perso anche il file della strategia | niente ordini e allarme; quando torna, finisce |
| K1, K6 | blocco o redditi illeggibili **dentro l'ora** del ribilancio | una gamba manca per una settimana, senza allarme (C449) |
| K2 | copia vecchia, ribilancio già finito | solo piccoli aggiustamenti |
| K3 | F5 con la tendenza; pesi nel file oltre il 51% | uguale a F5; oltre il limite non si rifà e l'allarme resta |
| K4 | la macchina torna la domenica alle 23:30 | si rifà, poi la decisione nuova alle 00:30: giusto (come C448) |
| K5 | versamento o prelievo letti insieme alla ripresa | il prelievo vale subito, il versamento il lunedì dopo |
| Y1, Y2, Y11 | saldo sceso per una **perdita** con i redditi illeggibili | lo stop scende con la perdita e la dimentica (C450) |
| Y3, W2, W3 | redditi che vanno e vengono con un blocco in mezzo | il conto delle sei ore non riparte (C452) |
| Y7 | pulsante e stop nelle sei ore | chiudono |

Mutazioni: **19 su 30 prese**; delle 11 vive, 4 contano (C451).

## Checklist A–F

### A. Limiti fissi e interruttori
- `hard_limits.py` invariato: OK. Limiti del conto vero (`conto_vero.py:161-181`: leva 5, stop 35%, pavimento 65%, somma 300%, 90% per moneta, minimo
  500) invariati, test di guardia superato: OK. `STRATEGIA = "F5"` (`:212`): OK. Le due soglie nuove (`:234`, `:237`) sono nel codice: OK.
- **PROBLEMA** (Medio, C450): lo stop del 35% resta un numero fisso, ma il massimo da cui si misura ora può scendere anche per una perdita.
- Parametri della dashboard: NON APPLICABILE (nessuno nuovo). Pulsante con Firebase muto: OK (file `ops/conto_vero_chiudi_tutto`, codice non toccato).

### B. Ordini
- Passo, prezzo e minimo letti da Binance: OK, non toccati. Identificativo: OK, quello della decisione rifatta contiene l'ora
  (`demo_binance.py`, `id_ordine(giorno, s, int(now))`), non si confonde con quello degli ordini annullati; prima di rifare, gli ordini aperti si
  annullano e le posizioni si rileggono (Z1, Z2: niente doppioni).
- «Solo riduzione» per chiusure e riduzioni: OK (Z6, K2). Leva e margine: OK, non toccati. Stop per posizione: assente come scelto (piano, lettera i).
- **PROBLEMA** (Medio, C449, c'era già): il resto a mercato di un ribilancio fermato da un blocco si perde per la settimana.

### C. Stato e resilienza
- Ripresa dello stato: OK. Binance prevale: le posizioni si rileggono, gli obiettivi della copia non contano (Z1, Z4).
- Primo codice nuovo prima del pulsante e dello stop (`:760-790`): con uno stato non ripreso dalla copia fa una lettura di un campo e poi il codice
  di prima. OK. Ritardo delle protezioni: due minuti circa, solo dopo un riavvio con lo stato perso; al massimo quattro o cinque se prima fallisce la
  ripresa due volte e poi il giro tre. Il conto dei giri è in memoria: un bot che si riavvia da solo ogni minuto non ci arriva mai (non realistico:
  l'errore non ferma il processo).
- Limiti e guasti di Binance: OK, non contano come giri storti (W1). Firebase che fallisce: OK. Disco pieno con copia storta: OK (Y8).
- Candele chiuse e flussi in tempo reale: NON APPLICABILE.

### D. Separazione fra paper, demo e conto vero
- OK: indirizzo, chiavi, interruttore e `DRY_RUN` non toccati; da spento con la copia storta partono solo chiusure (W6).

### E. Segreti e sicurezza
- OK: gli errori nel log e nell'allarme passano da `senza_firma`; nessuna chiave. Chi scrive la copia resta sotto il 54 (ii).
- Permessi delle chiavi di Binance e regole di Firebase pubblicate: da confermare con Alessio (invariato).

### F. Test
- `python3 -m pytest tests/ -q` in quattro parti: **3.420 superati** (999, 771, 856, 794), nessun fallimento. Test dei limiti fissi compresi. **OK**, con i
  buchi di C451. La suite della ricerca non l'ho rifatta (nessun file della ricerca toccato).

## Problemi

### C449 — Medio (c'era già, identico sul codice di prima; per l'accensione) — un blocco dentro l'ora del ribilancio lascia il conto a metà fino al lunedì dopo, senza allarme
- Dove: `conto_vero.py:1811-1822` (`_ordini_scaduti_senza_mercato`: annulla e toglie il ribilancio, ma la decisione resta segnata come fatta) e
  `:1743-1757` (alla fine del blocco esegue solo una decisione mai eseguita). Il piano, lettera d, dice: «un ribilancio in corso resta a metà e la
  decisione della settimana si esegue appena il blocco finisce»: chi legge capisce che si finisce, e non è così.
- Scenario 1 (K1): lunedì 00:06 ordini piazzati, alle 00:10 la versione non è più approvata (un commit) o Firebase tace oltre dieci minuti, fino
  alle 02:00. Alle 01:06 gli ordini non eseguiti si annullano. Tolto il blocco: niente. Una gamba manca per sette giorni.
- Scenario 2 (K6): i redditi non si leggono fra le 00:05 e le 03:00 e il ribilancio realizza una perdita del 3% (normale quando F5 gira le
  posizioni): il saldo sembra un prelievo, il resto a mercato non parte. Nella sonda il conto resta **venduto su tutte e due le monete** per una
  settimana. Finito il blocco non resta nessun allarme; lo scarto si vede solo nel confronto dello stato.
- Quanto pesa: sul demo gli ordini limite eseguiti nell'ora sono 1.368 su 1.444, quindi di solito manca circa il 5%; pesa di più in un
  mercato che scappa e quando un'apertura rifiutata per margine aspetta la riprova dopo l'ora.
- Era accettato l'8 novembre (problema 56) con G1, che ridecide ogni giorno; con F5 dura una settimana, e il 13 dicembre Alessio ha deciso «la settimana
  non si salta mai».
- Correzione suggerita: lo stesso rimedio di C373. In `_ordini_scaduti_senza_mercato`, se la decisione nel file è ancora quella
  (`_giorno_g1(now) == ultimo_giorno`), rimettere `ultimo_giorno` indietro di uno: alla fine del blocco il ribilancio normale fa solo la
  differenza. L'ho provato in una copia del codice: con quelle due righe K1 e K6 finiscono con le posizioni giuste; cadono tre test che fissano la
  regola di prima e vanno riscritti (`test_dopo_un_blocco_la_decisione_non_eseguita_si_esegue_appena_finisce`, `test_p4_...`,
  `test_c443_blocco_finito_il_lunedi_dopo_...`). Test nuovi: K1 e K6. Se invece si lascia così, correggere la lettera d e dare un allarme che resti acceso
  finché le posizioni non sono quelle volute.

### C450 — Medio (introdotto; per l'accensione) — dopo le sei ore una perdita non letta vale come un prelievo: lo stop scende e la perdita si dimentica
- Dove: `conto_vero.py:1514-1517` (tutta la differenza fra valore del bot e saldo diventa «prelevato») con `:1523-1544` (massimo e capitale di partenza
  scendono) e i redditi che ripartono da zero dalla fase nuova.
- Scenario (Y11): redditi illeggibili per tre settimane, perdite realizzate da 1.000 a 599. **Codice di prima**: quando i redditi tornano, lo stop
  scatta subito (−40,1% dal massimo). **Codice nuovo**: massimo 599, stop a 389, nessun fermo; la perdita non torna più nel conto. Con una sola
  perdita del 30% (Y1): stop da 650 a 455, cioè −54% dal massimo vero. Con il 6% a settimana (Y2) il riferimento scende ogni lunedì e lo stop non
  scatta mai.
- Quanto è probabile: poco. I redditi devono essere illeggibili dalla perdita fino a sei ore dopo la decisione successiva (di solito una settimana), e i
  messaggi «redditi» e «ordini vietati» sono già andati al telefono. Ma nel momento in cui lo stop scende non parte nessun messaggio.
- Perché non ferma il commit: per un prelievo vero è la cosa giusta (Y4), con zero il conto si chiuderebbe da solo contro la sua regola; e finché
  i redditi non si leggono lo stop nuovo, nei soldi veri, è più stretto di quello di prima.
- Correzione suggerita: (a) subito, un messaggio al telefono quando la fase parte così: «il riferimento dello stop è sceso di X senza poter leggere
  i movimenti: se non hai prelevato X è una perdita»; (b) segnare nella fase X, il massimo di prima e l'inizio del periodo non letto; alla prima
  lettura buona sommare i prelievi veri di quel periodo e rimettere nel massimo e nel capitale di partenza la parte che non era un prelievo.
  Test: Y1 e Y11. (c) dirlo nel piano, lettera c.

### C451 — Basso — tre rami nuovi senza test
Mutazioni vive che contano: V9 (la protezione nuova attorno a `conto_ridotto`, il caso vero di C371, si può togliere senza che un test cada: i campi
provati li ferma prima il controllo della copia; basta un test con `conto_ridotto.dal` uguale a un testo, sonda W4); V5 e V5b (un guasto di rete o un errore di
Binance dopo la ripresa contato come giro storto chiuderebbe tutto; sonda W1); V10 (decisione rifatta anche senza un ribilancio a metà: ribilancerebbe
a metà settimana a ogni ripresa). Le altre vive (V6, V7, V11, V12, V13, V18, V20b) non cambiano niente di visibile.

### C452 — Basso (introdotto) — il conto delle sei ore non riparte quando i redditi tornano
`conto_vero.py:1787-1789`: `aspetta_i_redditi_dal` si mette al primo errore e resta. Se nel frattempo un altro blocco (versione non approvata) tiene ferma la
fase per ore con i redditi sani, un solo errore dopo lo sblocco vale come sei ore di attesa e il riferimento scende (W2: 800 invece di 1.000). Correzione:
togliere il campo a ogni lettura buona dei redditi.

### C453 — Basso — il piano: due frasi e cinque decisioni che mancano
Lettera d (C449) e lettera c («con i movimenti illeggibili la decisione aspetta»: vale solo se il saldo è sceso; senza prelievo la decisione parte
subito, Y6; e manca C450). Mancano dalla lista: un prelievo con il conto già vicino allo stop può farlo scattare (C365); spento e riacceso a metà settimana
compra subito; con file e copia persi lo stop riparte dal saldo e non dal massimo su Firebase (C367); il prelievo di tutto (C375); dopo uno stop
con capitale fra 500 e 769 si riparte anche sotto i 500, mentre lui ha confermato «da 500 in su» (C352, C311). Resti vecchi nel testo: «tetto
di 1.000 USDT» (3 dicembre) e «280 USDT» (fase 4 della tabella).

### C454 — Basso (c'erano già o costano poco)
- Una copia con numeri assurdi ma validi spegne lo stop senza errore: capitale di 1 seguito da 308 zeri (per sempre) o `ultimo_controllo_stop` nel futuro
  (fino alla valutazione dell'ora). Serve la chiave di amministratore (54 ii). Una riga: alla ripresa togliere dalla copia `ultimo_controllo_stop`.
- La decisione rifatta riscrive `/conto_vero/ribilanciamenti/{giorno}` e il registro del primo tentativo si perde (il confronto della settimana vede solo
  il secondo).
- Miscela (non per gennaio): persa a cavallo della mezzanotte ribilancia due volte in un'ora (Z8).

## Invarianti modificati
- **Stato perso, ripresa non riuscita**: il fermo con le chiusure ora vale al terzo giro storto di fila (prima al primo); **nuovo**: lo stesso fermo se lo
  stato ripreso dalla copia dà errore per tre giri prima di aver passato un giro intero di protezioni (prima: errore senza fine).
- **Ribilancio a metà dopo la ripresa**: la decisione si rifà dal file della strategia, dentro la sua settimana (prima restava a metà).
- **Fase nuova del prelievo con i redditi illeggibili**: aspetta al massimo sei ore dalla decisione (prima senza fine).
- **Riferimento dello stop**: può scendere di tutta la differenza fra valore del bot e saldo senza un movimento letto (C450; prima solo per movimenti letti).
- Limiti fissi, leva, stop 35%, pavimento 65%, pesi, minimo 500, strategia F5, conto vero spento: **invariati**.

## Decisioni per Alessio
1. **I movimenti illeggibili per ore dopo un calo del saldo (C450)**: il bot non può sapere se è un prelievo o una perdita. Proposta: come ora (vale un
   prelievo, niente chiusure), ma con un messaggio al telefono che dice di quanto è sceso lo stop, e il ricalcolo quando i movimenti si leggono.
2. **Un blocco dentro l'ora del lunedì (C449)**: finire il ribilancio appena il blocco finisce? Proposta: sì («la settimana non si salta mai»).
3. Restano dal 16 dicembre: prelievo vicino allo stop (C365), riaccensione a metà settimana, massimo su Firebase (C367), prelievo di tutto (C375);
   dal 12: ripartenza sotto i 500 e dopo gli stop di sabato e domenica (C352, C311).

## Cosa serve ancora prima dell'accensione
- **Alto**: 54 (ii), la chiave di Firebase che può scrivere l'approvazione (la parte di GitHub in sola lettura è committata oggi con `8dc8e10`, fuori da questa
  revisione; la chiusura dipende dalla chiave nuova e dalle regole pubblicate da Alessio).
- **Medi di codice**: C449, C450; 180 (limiti dei pesi solo al lunedì); C283 per il resto (prelievo di tutto, C375); 14 del primo avvio.
- **Medi che sono decisioni**: C365, C352, C311, 70 (lettera g), C289 (sopra i 1.000 USDT nessuna misura).
- **Chiusi oggi**: C371, C372, C373, C312, C353; 181 (deciso il 12-13 dicembre; il resto è C449). C281 resta solo come C453.
- Verifiche fuori dal codice: «solo riduzione» sotto i 5 USDT sul demo, quota dei limiti eseguiti al 300%, permessi e indirizzo della chiave, regole
  pubblicate; revisione finale prima dell'accensione.

## Domande aperte
1. La domanda del 15 dicembre resta: «il pavimento scende del prelevato» l'ha confermato la sessione principale, non Alessio; va chiesto con la decisione 3?
2. Il codice della chiave in sola lettura (`8dc8e10`) tocca `scripts/monitor.py` e i lavori di GitHub: la sessione vuole una revisione per il 54 (ii)?
