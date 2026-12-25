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

---

# Seconda passata (25 dicembre 2026)

## Riepilogo e verdetto
**APPROVE per il commit** e, dal codice, per il riavvio (con l'ok di Alessio; conto vero spento). Nessun problema Bloccante o Alto **nella modifica**. Un
problema **Alto per l'accensione** trovato guardando i lavori di GitHub, che c'era già: **C456**, il controllo che avvisa se il bot è fermo gira ogni
molte ore, non ogni 15 minuti. Bassi C455, C457-C460.

Primo gruppo committato come `36b2bf5` con le impronte approvate (`conto_vero.py` 9df15c4d in HEAD). Impronte di questa passata, sopra `36b2bf5`:

| File | md5 |
|---|---|
| `bot/portafoglio/conto_vero.py` | f384125e |
| `docs/conto_vero.md` | d470f27d |
| `tests/test_conto_vero.py` | 2835625d |
| `tests/test_conto_vero_f5.py` | e1b404fe |
| `tests/test_conto_vero_medi_dicembre.py` | c3b58401 |

`git diff -- bot docs tests` md5 **9183ba17012b9897f159da1f2bb88938**; `git diff -- bot tests` md5 **1e01869957398581bc929c0249c160e6**. Invariati `hard_limits.py`,
`main.py`, `config.py`, `demo_binance.py`, `demo_binance_2.py`, `f5.py`, `miscela.py`, `firebase/`. Suite: **3.436 superati** in quattro parti (1.015, 771, 856, 794).

### Le voci
| Voce | Esito | Prova |
|---|---|---|
| C449 blocco dentro l'ora | **chiuso** | K1, K6, P1 (apertura rifiutata per margine), P2 (resto a mercato interrotto), N9 (versione che va e viene per 24 ore: 15 ordini, niente doppioni), N10 (spento e riacceso); resto N6 in C457 |
| C450 perdita scambiata per prelievo | **chiuso** | Y1, Y11 (lo stop ora scatta), N3, N8 (80 giorni, 12 fasi: 920 atteso e ottenuto), N11 (stato perso nel mezzo), P3, P4 (movimenti già letti, versamento più perdita) |
| C451 test | **chiuso in parte** | V9 e V10 ora presi; V5 e V5b ancora vivi (C459) |
| C452 attesa di errori di fila | **chiuso** | W2: 1.000, prima 800 |
| C453 piano | **chiuso**, salvo una frase (C458) | lettere c, d, e, h rilette sul codice |
| C454 ora del controllo nella copia | **chiuso**; il resto accettato | ma il suo test non lo prova (C459) |
| C352, C311 «da 500 in su» | **chiusi** | N5: con 480 resta fermo, anche con il «Riparti»; versati 1.000 e «Riparti», compra il lunedì dopo |
| C367, 180 | **chiusi come decisi** il 13 dicembre (punti 9 e 7 di `docs/da_fare_proprietario.md`) | |
| C283 | **chiuso**: resta solo C375 (prelievo di tutto) | |
| C365, riaccensione a metà settimana | proposte scritte nel piano, aspettano il suo sì | |

### La lettura nuova dei redditi (`_righe_dei_redditi` `:1193-1212`, `_aggiorna_redditi` `:1117-1152`)
Regge, ed è più sicura di prima: prima raccoglie tutte le righe, poi conta. Se una richiesta fallisce non conta niente e rilegge tutto alla volta
dopo (R2: tre letture fallite alla seconda richiesta, somma ferma; poi 20 esatti). Prova R1: 60 storie a caso, da 50 a 9.000 righe, da un'ora a 70 giorni, con
righe alla stessa ora, il 15% di richieste fallite e giri a distanze a caso: somma e movimenti **sempre uguali al vero** (scarto sotto un miliardesimo).
Dopo 90 giorni fermi bastano due letture (10 e 6 richieste). Nei giri normali una richiesta sola, come prima; cinque settimane di ordini identiche a prima per F5,
secondo demo e G1.

## Problemi

### C456 — Alto (c'era già, fuori dalla modifica; per l'accensione, non ferma il commit) — chi avvisa che il bot è fermo gira ogni molte ore
- Dove: `.github/workflows/monitoring.yml:6-7` («ogni 15 minuti») e `scripts/monitor.py` (bot spento, e la rete di sicurezza degli avvisi).
- Misurato sui giri veri: gli ultimi 100 giri partiti da soli vanno dal 20 novembre al 25 dicembre; fra uno e l'altro passano **7,1 ore di mediana e fino a
  26,5 ore**. GitHub salta quasi tutti i giri programmati. Contando anche quelli lanciati a mano o dalle sessioni (60 su 100 dal 16 dicembre): mediana 2,3
  ore, massimo 4,1.
- Guasto concreto: con i soldi veri lo stop sul conto e il pulsante vivono solo dentro il bot. La macchina si spegne, o il processo resta appeso (il
  servizio si riavvia da solo se il processo muore, non se si blocca): posizioni fino al 300% del conto senza nessuna protezione, e l'unico
  avviso arriva dopo ore. Un ribasso del mercato in quel tempo porta alla liquidazione, non allo stop del 35%.
- Correzione suggerita: (a) un servizio esterno gratuito che si aspetta un segnale dal bot ogni minuto e avvisa al telefono dopo dieci minuti di
  silenzio (serve la registrazione di Alessio, cinque minuti; poche righe di codice nel giro del bot); (b) un controllo di vita del servizio sulla macchina,
  che riavvia il processo se il battito si ferma; (c) scriverlo nella lettera i del piano, che parla solo del blocco di Binance.

### C455 — Basso (introdotto; una riga, da fare prima dell'accensione) — un periodo storto nella copia può di nuovo bloccare pulsante e stop
`conto_vero.py:1154-1190`: `_riconta_lo_stop` gira prima delle protezioni e lascia salire ogni errore che non sia di Binance. Sonda N2: copia con
`stop_da_ricontare` senza un campo, redditi illeggibili nel primo giro (così la copia passa l'esame) e poi leggibili: errore a ogni giro, **pulsante e stop mai
eseguiti**. Servono una copia falsa o di un'altra versione e i redditi rotti proprio alla ripresa: improbabile. Correzione: in
`_riconta_lo_stop` prendere ogni errore salvo `LimiteBinance`, scriverlo nel log e andare avanti; il riconto non deve mai fermare le protezioni.

### C457 — Basso — tre angoli di C449 e C450
- N6: un ordine tolto dal libro da Binance (non dal bot) durante un blocco non conta come «non finito»: la gamba manca fino al lunedì. Più sicuro
  confrontare posizioni e obiettivi invece dello stato degli ordini.
- N7: con più fasi alla cieca di fila, al telefono va solo il primo avviso («sceso di 100»), poi il testo su Firebase cambia (300) senza messaggio.
- N1: se fra la fase alla cieca e il ritorno dei redditi c'è stato uno stop con ripartenza, il massimo torna quello di prima dello stop invece di
  restare quello della ripartenza. Conta solo se il conto era salito sopra il capitale di partenza; è il verso prudente.

### C458 — Basso — il piano, lettera c: «prelevare tutto chiude tutto» non è quello che fa il codice
Sonda N4: con saldo zero e posizioni in utile il bot **non chiude niente**, né subito né il lunedì (il saldo a zero è un blocco), e lo stop scatta solo
quando dell'utile resta poco; con 3 USDT rimasti chiude il lunedì dopo. Scrivere cosa fa oggi, o farlo davvero (C375: chiude tutto e aspetta «Riparti»). Raro:
Binance lascia togliere tutto il saldo solo con utili grandi.

### C459 — Basso — test che non provano quello che dicono
Mutazioni nuove: 10 su 25 prese. Le vive che contano: X19 (tolta la correzione di C454 il suo test passa lo stesso, perché al primo giro lo stop lo guarda anche la
valutazione dell'ora: serve `ultima_valutazione` recente nella copia); X2 e X3 (pagine piene e recupero oltre le dieci richieste: nessun test, qui R1 e R3);
X14 e X5 (movimenti già letti e doppioni nel riconto, P3); X15 (margine e resto interrotto, P1 e P2); X26 (il riconto che fallisce); V5b (la rete giù
**dopo** una ripresa riuscita: nel test nuovo la ripresa stessa non riesce, quindi il ramo non gira; sonda W1). Il codice è giusto su tutte.

### C460 — Basso — i lavori di GitHub
- `scripts/connectivity_check.py:33-48`: ogni errore di scrittura vale «rifiutata, come deve essere», anche una rete caduta o la quota finita. È la prova con cui si
  chiuderà il 54: deve guardare che l'errore sia di permesso.
- La memoria del monitor: vedi sotto. `learning.yml` resta lanciabile a mano: con la chiave nuova fallirà, bene così.
- Il controllo dei collegamenti oggi è rosso (`8dc8e10`): giusto, la chiave è ancora quella piena.

## I lavori di GitHub (`8dc8e10`, `4694ee5`) e il 54 (ii)
- **La parte della sessione è fatta**: nessun lavoro a orario scrive più su Firebase; il monitor legge e basta; il paper del programma 6 va in un file; le
  chiavi di Binance non sono in nessun lavoro. I due ruoli indicati ad Alessio sono quelli giusti (lettura di Realtime Database e di Firestore).
- **Il 54 (ii) si chiude quando**: Alessio cambia la chiave (punto 2b) e il controllo mostra che le scritture sono rifiutate per permesso.
  Resta, già accettato da lui il 13 dicembre («niente copia separata»), che sulla macchina c'è la chiave piena e lì gira il codice del branch. Consiglio:
  dopo il cambio, rifare anche la chiave della macchina, perché quella vecchia è passata da GitHub.
- **Un allarme acceso può non arrivare per colpa della memoria nuova?** Quasi mai, e **mai per un fermo o uno stop** (la memoria segna l'ora del fermo:
  M1, due fermi due messaggi). Memoria persa, vuota o rotta: si rimanda, non si perde. Un caso solo, per gli altri allarmi: si spegne, proprio in quel giro GitHub non
  riesce a salvare la memoria, poi lo stesso allarme si riaccende e il bot non è riuscito a mandarlo da sé (M1: un messaggio su due). Servono tre guasti
  insieme. I giri veri dopo il cambio salvano e rileggono la memoria. Il rischio grande è un altro: quanto di rado gira (C456).

## Invarianti modificati (seconda passata)
- **Riferimento dello stop dopo una fase alla cieca**: provvisorio; alla prima lettura buona torna quello di prima, più i versamenti e meno i prelievi veri.
- **Ribilancio fermato da un blocco**: si finisce appena il blocco si toglie, dentro la settimana (superato il 56, «resta a metà»).
- **Lettura dei redditi**: tutto o niente, finestre di sei giorni, al massimo dieci richieste per giro, il resto dopo (prima oltre dieci pagine le righe si perdevano).
- **«Riparti» e ripartenza da sola**: solo con almeno 500 USDT di saldo vero, oltre al pavimento del 65%.
- Un effetto da sapere (N3): redditi illeggibili per oltre sei ore di un lunedì con una perdita realizzata, il conto chiude e riapre lo stesso giorno
  (circa lo 0,4% di spese) invece di aspettare una settimana.
- Limiti fissi, leva, stop 35%, pavimento 65%, pesi, strategia F5: **invariati**.

## Cosa resta davvero prima dell'accensione
**Codice**: C456 (segnale di vita verso un servizio esterno); **14 del primo avvio** (Medio), misurato oggi: ogni notte fra le 00:05 e le 00:19 un solo giro
scarica i dati dei paper e in quei 14 minuti stop e pulsante non girano (`ops/results/0876-25dic-log-ribilancio.md`); il rimedio piccolo è richiamare
`conto_vero.tick` fra un paper e l'altro in `main.py:2794-2830` (un solo buco di circa 4 minuti), quello intero un filo suo; C455; C458 con C375; il commit di
`STRATEGIA` se sceglie la tendenza; la revisione finale. Gli altri Bassi non servono per accendere.

**Decisioni di Alessio** (sì o no, nel piano al punto 4): a, d, f, g (70), i, j, k; prelievo vicino allo stop (C365); riaccensione a metà settimana; prelievo di
tutto (C375); quanto capitale oltre i 1.000 USDT senza una misura (C289); F5 o F5 con la tendenza.

**Suoi passi**: chiave di sola lettura per GitHub (2b, chiude il 54 ii); registrazione al servizio di avviso (C456); chiave di Binance senza prelievo e legata
all'indirizzo; impostazioni dei future; soldi in USDT entro la domenica sera; «Approva questa versione»; «accendi il conto vero»; ok al riavvio.

**Verifiche**: «solo riduzione» sotto i 5 USDT sul demo; quota degli ordini limite eseguiti al 300%.

## Domande aperte (seconda passata)
1. «Il pavimento scende del prelevato» confermato dalla sessione e non da Alessio: resta aperta dal 15 dicembre; basta metterla con la lettera c.
2. Il bot sulla macchina ha un avviso per lo spazio su disco prima che sia pieno? Aperta dal 16 dicembre.

---

# Terza passata (25 dicembre 2026)

## Riepilogo e verdetto
**APPROVE per il commit** e, dal codice, per il riavvio (con l'ok di Alessio; conto vero spento). Nessun problema Bloccante o Alto. Un **Medio che vale
solo se si accende il riavvio da solo** (C461: da correggere prima di accenderlo; oggi è spento). Bassi C462, C463.

Secondo gruppo committato come `a315f0c` (`conto_vero.py` f384125e in HEAD, l'approvata). Impronte di questa passata, sopra `a315f0c`:
`git diff -- .gitignore bot docs scripts tests` md5 **cc3d36dfd667a5d3e831f3aad9e659a7**; `git diff -- bot` md5 **15f4675cf776c2ddba86d50a5cab48f4**.

| File | md5 | File | md5 |
|---|---|---|---|
| `bot/main.py` | 46f59a56 | `scripts/ops_agent.py` | a699e16b |
| `bot/config.py` | 8eeb7d5e | `scripts/connectivity_check.py` | 93d5548e |
| `bot/core/segnale_di_vita.py` | 123d84d7 | `tests/test_guardia.py` | b10977f1 |
| `bot/portafoglio/conto_vero.py` | 87103879 | `tests/test_conto_vero_medi_dicembre.py` | a9ef98af |
| `scripts/guardia.py` | a7ab7597 | `tests/test_github_sola_lettura.py` | d8cde13d |
| `docs/conto_vero.md` | 0811e3ee | `tests/test_paper_g1t.py` | 568ed44c |

Invariati `hard_limits.py`, `demo_binance.py`, `demo_binance_2.py`, `f5.py`, `miscela.py`, `firebase/`. In `config.py` solo l'indirizzo nuovo. Suite: **3.453
superati**, nessun fallito (803, 920, 766, 964).

### Le voci
| Voce | Esito | Prova |
|---|---|---|
| C456 avviso se il bot è fermo | **codice fatto**; si chiude con il riavvio (la guardia parte dal primo segnale) e il servizio esterno di Alessio | sotto |
| 14 del primo avvio | **chiuso**: il buco più lungo passa da circa 14 minuti (24 il lunedì) a quello di un paper solo, 4-5 minuti | G5 e il test nuovo |
| C455 | **chiuso** | N2: pulsante e stop chiudono in tutti i casi |
| C457 | N7 chiuso (tre discese, tre messaggi); N6 e N1 nel backlog, va bene | N7 |
| C458, C460 | **chiusi** | piano riletto; i nomi degli errori di permesso sono quelli delle due librerie (qui non installate: provati solo con errori finti) |
| C459 | **chiuso** per i casi che contano | mutazioni H7-H10 ora prese |

## Le quattro domande
**1. La guardia subito in funzione.** Non può bloccare l'agente: ogni errore si prende, il messaggio ha un tempo massimo di 8 secondi, git e le richieste vanno
avanti. Non fa danni: legge un file e lo spazio su disco, scrive solo `data/guardia.json`. Finché il bot non riparte con il codice nuovo il segnale non c'è
e tace. Sul disco ci sono 60 GB liberi: nessun messaggio oggi. Messaggi a ripetizione in due casi soli: se non riesce a scrivere il suo stato (G1: 120 in un'ora) e se il
bot si ferma e riparte di continuo (G2: 130 in un giorno, tutti veri). Vedi C462.

**2. L'interruttore del riavvio.** «Lo accende solo il proprietario» è una regola, non un blocco: `ops/guardia_riavvia_acceso` non è ignorato da git, quindi chi spinge sul
branch lo può creare. **Non è peggio** di una richiesta `riavvia-bot`, che riavvia subito, né di cambiare `scripts/guardia.py`, che la macchina esegue da sola. Una
differenza: la richiesta vale una volta, il file resta. Meglio metterlo in `/etc/trading-ops/`, dove git non arriva (già usato per le aree).

**3. I giri in più del conto vero.** G5: tre settimane simulate con i giri in più a mezzanotte, ordini **identici** per F5, F5 con la tendenza e miscela. Il conto vero non gira
fra F5 e la tendenza (`main.py:2787`). Richieste in più: una ventina a notte. I paper chiedono i dati con una pausa fra una moneta e l'altra e non vicino al limite;
il conto vero gira fra un paper e l'altro, mai insieme.

**4. L'indirizzo del servizio.** Non finisce nel log (solo il tipo dell'errore, provato con un errore che lo contiene), né su Firebase, né nei risultati
dell'agente con le voci di oggi. Un buco possibile: l'oscuramento dei risultati non riconosce quel nome (provato: `SEGNALE_DI_VITA_URL=...` passa in chiaro). Vedi C463.

## Problemi

### C461 — Medio, solo se si accende il riavvio da solo — tre guasti da togliere prima (`scripts/guardia.py:84-94`, `:36-45`)
- **Riavvii senza fine** (G1): «una volta per episodio» è scritto solo nel file di stato. Se il file non si scrive (disco pieno o di sola lettura) il bot si
  riavvia **ogni minuto** (60 in un'ora) e non arriva mai a un giro intero: niente stop e niente pulsante, proprio nel guasto che doveva curare.
- **Bot fermato apposta** (G3): il comando di riavvio fa partire anche un servizio fermato a mano. Alessio ferma il bot e dopo venti minuti riparte da solo.
- **Telefono giù** (G4): il segno «riavviato» si toglie solo se arriva il messaggio «tornato vivo»; al secondo blocco non riavvia più.
- Correzione: scrivere lo stato **prima** di riavviare e non riavviare se non si scrive; riavviare solo se il servizio risulta attivo e la
  manutenzione è spenta; togliere «riavviato» quando il segnale torna, anche senza messaggio. Test: G1, G3, G4. Fino ad allora, nel piano (lettera i) non
  proporre di accenderlo.

### C462 — Basso — la guardia: ripetizioni e ritardo
- Con lo stato non scrivibile i messaggi si ripetono ogni minuto: tenere una copia dell'ultimo invio in memoria della macchina (`/run`).
- L'agente fa una cosa alla volta: mentre esegue una richiesta (fino a 15 minuti) la guardia non gira. «Entro dieci minuti» diventa fino a circa 25. Dirlo nel piano
  o dare alla guardia un orologio suo.

### C463 — Basso — rifiniture
- Aggiungere `segnale_di_vita` ai nomi oscurati di `ops_agent.py:70`. Chi conoscesse l'indirizzo potrebbe tenere verde il controllo con il bot fermo.
- Interruttore del riavvio fuori dal repository (domanda 2).
- Mutazioni: 10 su 14 prese. Vive: H6 (l'avviso rimandato di N7 non ha un test), H5 (il limite di Binance nel riconto), H12 (la guardia prima di git), H2
  (il conto vero fra F5 e la tendenza: non cambia gli ordini).

## Checklist (cosa cambia rispetto alle prime due passate)
- **A**: limiti fissi invariati. **B**: nessun ordine diverso (G5). **C**: stop e pulsante anche durante gli scarichi di mezzanotte; bot appeso segnalato. **D**: il conto vero
  resta spento; la guardia non ha chiavi di Binance. **E**: C463; il controllo della chiave di GitHub ora pretende un rifiuto per permesso. **F**: sopra.

## Invarianti modificati (terza passata)
- **Frequenza di stop e pulsante sul conto vero**: a mezzanotte ogni 4-5 minuti al massimo (prima 14, il lunedì 24); negli altri giri come prima.
- **Nuovo**: segnale di vita a ogni giro e guardia dell'agente (avviso dopo dieci minuti di silenzio, disco sotto 2 GB). Riavvio da solo: spento.

## Elenco finale: cosa resta prima dell'accensione
**Codice**
1. Niente di obbligatorio con F5 e il riavvio da solo spento, oltre alla **revisione finale** del commit che lui approverà.
2. Solo se accende il riavvio da solo: C461. Solo se sceglie F5 con la tendenza: il commit di `STRATEGIA` e la sua revisione.

**Decisioni di Alessio** (sì o no, `docs/conto_vero.md` punto 4)
1. F5 o F5 con la tendenza.
2. Lettera c: prelievo con i movimenti illeggibili; prelievo vicino allo stop (C365); prelevare tutto (C375); il pavimento che scende del prelevato.
3. Lettere a, d (riacceso a metà settimana compra subito; niente commit fra domenica sera e lunedì mattina), f, g (70), i, j, k.
4. Quanto capitale oltre i 1.000 USDT senza una misura (C289).

**Suoi passi**
1. Ok al riavvio (carica questo codice e fa partire la guardia).
2. Chiave di sola lettura per GitHub (2b): chiude il 54 (ii).
3. Servizio esterno di avviso: registrarsi e mettere l'indirizzo nel file delle chiavi della macchina: chiude C456.
4. Chiave di Binance senza prelievo e legata all'indirizzo della macchina; impostazioni dei future; soldi in USDT entro la domenica sera.
5. «Approva questa versione» e «accendi il conto vero».

**Prove della sessione, dopo i suoi passi**: la guardia con un fermo vero del bot (deve arrivare il messaggio, e quello del servizio esterno); il controllo della chiave di
GitHub («rifiutate per permesso»); «solo riduzione» sotto i 5 USDT e quota degli ordini limite eseguiti, sul demo.

## Domande aperte (terza passata)
Nessuna nuova. Quella sul disco è chiusa dalla guardia; quella sul pavimento è nella decisione 2.
