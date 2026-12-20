# Revisione del 20 dicembre 2026: F5 con la tendenza e il tetto nel paper (30% e 50%) e il secondo conto demo di Binance

Revisore del percorso degli ordini. Lavoro per l'area crypto (brief della sessione principale). Niente è committato: rivisti `git diff`
e i file nuovi sopra `3155b1d`.

## Riepilogo e verdetto

**REQUEST CHANGES** per il commit così com'è (con l'interruttore `ops/demo_binance_2_acceso` dentro) e per il riavvio.

Un problema Alto, nessun Bloccante.

- **C414 (Alto).** Nessun controllo verifica che il secondo conto demo sia davvero un altro conto. Con le stesse chiavi del primo
  demo, o con una seconda chiave dello stesso conto demo, il secondo demo lavora sul conto di G1. Lunedì 21, alla sua prima
  decisione (circa alle 00:15 UTC), annulla tutti gli ordini e chiude a mercato tutte le posizioni del conto, comprese quelle che G1 ha
  appena comprato. L'ho provato con il Binance finto (sonda S1). Da lì in poi i due conti si disfano a vicenda. Il conto vero ha già
  il controllo che manca qui (problema 59, `conto_vero.py:1587-1595`).

Tutto il resto regge, e lo dico con lo stesso peso:
- il secondo demo parla solo con `demo-fapi.binance.com`;
- legge solo le chiavi sue;
- rifiuta il cliente del primo demo e del conto vero;
- ha il suo ramo su Firebase, il suo file di stato, i suoi interruttori, i suoi comandi e il suo nome negli avvisi;
- G1 sul primo demo resta identico con e senza il secondo demo: stesse 220 richieste a Binance e stessi rami su Firebase. Nella sonda
  S7 c'è anche il pulsante del secondo demo premuto;
- la settimana di F5 è giusta: decisione valida 8 giorni e 2 ore, accensione a metà settimana, stop, ripartenza il lunedì dopo, C350,
  C351 e C354, come il conto vero;
- il tetto è identico a quello della ricerca (200 casi a caso nei test);
- i pesi stanno nei limiti del demo (al massimo 0,30 o 0,50 per moneta contro 0,90, somma al massimo 3,0 contro 3,5);
- un errore del secondo demo non ferma il giro.

Medi e Bassi: C416 (Medio: il secondo demo non si vede da nessuna parte), C415, C417, C418, C419 (Bassi). Vanno nel backlog.

Test:
- suite intera: `3353 passed` in 215 s;
- file toccati, demo, conto vero e limiti: `328 passed` in 14,8 s;
- sonde S1-S8: 8 passate;
- mutazioni: 16 su 17 prese dai test, M10 viva (C419).

## Oggetto

- **Branch** `claude/brave-albattani-1b12fv`, base `3155b1d`. Non committato; impronta del `git diff` b92f2df2.
- **File toccati, con le impronte (md5, 8 cifre):**
  - `bot/portafoglio/f5.py` 49b5721f: aggiunte in fondo, `tetto_per_moneta` `:985-1011`, `PaperF5TC` `:1014-1031`, `PaperF5TB`
    `:1034-1043`;
  - `bot/main.py` 72294eec: creazione `:511-524`, giri `:2793-2806`;
  - nuovo `bot/portafoglio/demo_binance_2.py` 179597d5;
  - nuovo `tests/test_demo_binance_2.py` 24fd0226;
  - `tests/test_paper_g1t.py` 8f79c8a4, `tests/test_main_audit.py` 6bfe7189, `tests/test_strategie_restano_accese.py` f60df5a0;
  - `.gitignore` ff8803c9;
  - nuovi `ops/demo_binance_2_acceso` ed2b8e72, `ops/demo_binance_2_capitale` ad865d2f (`1000`), `ops/paper_f5tc_acceso` adfe3524,
    `ops/paper_f5tb_acceso` 33af53b4;
  - dashboard: `Profitto.tsx`, `globals.css`, `lib/strategie.ts`. Sono solo voci e colori, non toccano il percorso.
- **Invariati:**
  - `bot/risk/` (`hard_limits.py` 841f04e6, uguale a HEAD);
  - `bot/config.py`, `firebase/`, `scripts/`;
  - `demo_binance.py` f01ba524, `conto_vero.py` 01c920e6, `miscela.py` d4aeaf0f.
- **Sulla macchina** gira `7f90de5` dal riavvio del 19 dicembre alle 20:48 UTC (`ops/results/0851-19dic-log-dopo-riavvio-f5t.md:118-128`).
  Dentro ci sono F5T (`7502f3f`) e la miscela (`15e8b18`); il codice di `bot/` è uguale a HEAD.
- **Impronte di F5T (terzo giro del 19 dicembre)**: committato come `7502f3f` con le impronte approvate (`f5.py` b4942a11,
  `main.py` 54ec04be, `test_main_audit.py` 70f9d5c8, `test_strategie_restano_accese.py` 944809c4, `ops/paper_f5t_acceso` d7eb13d5,
  `.gitignore` 3490bae5). Fa eccezione `test_paper_g1t.py`, 8b55672f invece di 20f62396: ho ricostruito l'approvato dalla patch del
  terzo giro, e l'unica differenza è il controllo più stretto della fonte (espressione regolare per riga). Quindi **C410 è chiuso**.
- **Invarianti coinvolti:**
  - un **nuovo conto che manda ordini** (secondo demo, `demo-fapi`);
  - l'**ordine dei giri** (F5TC, F5TB e il secondo demo dopo F5T e prima di G11);
  - i **limiti del demo** ereditati;
  - la **settimana di F5** del conto vero portata sul demo;
  - i pulsanti che chiudono tutto (uno nuovo).
  - Limiti fissi invariati.

## Checklist A–F

### A. Limiti fissi e interruttori

- **Valori fissi di `hard_limits.py`.** OK: il file è invariato (841f04e6, uguale a HEAD).
- **Nessun limite critico in configurazione.** OK: i limiti del secondo demo sono costanti nel codice. La parte ereditata è
  `demo_binance.py:661-678`: stop 0,35, pavimento 0,65, somma 3,5, 0,90 per moneta, leva 5, 10.000. La parte sua è
  `demo_binance_2.py:56-57`: età 8 giorni e 2 ore e ripartenza da sola. Sono fissate da `tests/test_demo_binance_2.py:128-131`.
  Stanno fuori da `hard_limits.py`, come quelli del primo demo e del conto vero (cosa già nota). Il capitale `1000` sta nel file
  `ops/demo_binance_2_capitale`, sotto il tetto di 10.000 nel codice.
- **Parametri della dashboard.** NON APPLICABILE: `user_risk_settings` e le regole non sono toccati.
- **Limiti propri del demo.** OK: sono costanti, ereditate. Il tetto per moneta del 30% o del 50% lo applica il paper, non il demo. Il
  demo accetta fino a 0,90, quindi il limite stretto sta solo nel paper (C419 d).
- **Pulsante che chiude tutto.**
  - OK il file: `ops/demo_binance_2_chiudi_tutto` (`demo_binance_2.py:48`), letto da `_comando_file` (`demo_binance.py:1172-1183`),
    vale anche senza Firebase.
  - OK lo stop sul conto ogni minuto (`demo_binance.py:1483-1491`).
  - PROBLEMA Medio C416 il comando su Firebase (`/commands/demo_binance_2_chiudi_tutto`): esiste nel codice, ma non c'è un pulsante
    in dashboard e non c'è una regola (`firebase/database.rules.json:18-25` ha solo il primo demo). Oggi il proprietario lo chiude solo
    chiedendo alla sessione di scrivere il file.

### B. Ordini

Il codice degli ordini è quello del primo demo, invariato (`ribilancia` `demo_binance.py:1847`, `chiudi_ordini` `:2098`):
- filtri da `exchangeInfo`, resi severi come la copia del conto vero;
- identificativi `id_ordine` e `id_mercato`;
- «solo riduzione» sulle chiusure e sulle riduzioni;
- una posizione per moneta, con la modalità a due lati spenta se serve (`:1855-1856`);
- margine unico e leva 5 impostati per moneta.

In dettaglio:
- **Arrotondamenti, identificativo, solo riduzione, leva e margine.** OK, per eredità; G1 identico (sonda S7).
- **Tipo di prezzo dello stop.** OK: lo stop si misura sul valore del conto di Binance (`totalMarginBalance`, che usa il prezzo
  mark). La prova 282 misura lo stop al minuto sul mark, e la sua revisione ha trovato la parità con il bot («Parità dello stop con il
  bot», `audits/reports/2026-12-20-PROVA282.md:140`).
- **Stop per posizione.** OK: è una strategia a portafoglio. La protezione è lo stop sul conto più il pulsante. Esistono e
  funzionano: test `:225-334`, sonde S8 e S7. L'assenza di stop per posizione resta una decisione di Alessio, già nota.

### C. Stato e resilienza

- **Stato da Binance.** OK: il secondo demo rilegge posizioni e ordini dal conto ogni minuto, in eredità. Ha il suo file
  `data/demo_binance_2.json` (ignorato da git, `.gitignore`) e il suo massimo dello stop su `/demo_binance_2/massimo`.
- **Flussi in tempo reale.** NON APPLICABILE: niente flussi, solo richieste.
- **Candele chiuse.** OK: F5TC e F5TB decidono il lunedì dalle 00:05 UTC, con le chiusure fino alla domenica, come F5T già approvato
  (`f5.py:861-868`, `:924-944`).
- **429, 418 ed errori d'orario.** OK, per eredità. Basso C418: il blocco 418 vale per l'indirizzo della macchina, ma ogni demo lo
  scopre da sé.
- **Chiavi sbagliate.** OK: errore nelle protezioni, una richiesta al minuto, e dopo 3 minuti l'allarme `errori_ripetuti` al telefono
  (sonda S6). Il giro va avanti.
- **Chiavi mancanti.** PROBLEMA (dentro C416): resta solo lo stato su `/demo_binance_2/stato`, nessun avviso, e lo stato non si vede da
  nessuna parte.
- **Firebase che fallisce.** OK: `_scrivi` non solleva (`demo_binance.py:1123-1131`). La ripartenza da sola aspetta che Firebase
  consumi il comando, come il conto vero.
- **Orologio.** OK: `systemd-timesyncd` (mappa, sezione 11).

### D. Separazione fra paper, demo e conto vero

- **Indirizzo.** OK: solo `demo-fapi`. `ClienteDemo2` eredita `_url` dal modulo del demo (`demo_binance.py:164-168`), che rifiuta ogni
  altro indirizzo (test `:66-78`).
- **Cliente.** OK: il costruttore rifiuta ogni cliente che non sia `ClienteDemo2` (`demo_binance_2.py:83-84`), quindi né
  `ClienteDemo` né `ClienteVero`.
- **Chiavi.** OK: le legge solo da `BINANCE_DEMO2_API_KEY` e `BINANCE_DEMO2_API_SECRET` (`:99-104`), mai dai nomi del primo demo né
  del conto vero (test `:81-102`; mutazione M2 presa). Con le chiavi vere messe per errore lì, le richieste vanno comunque a
  `demo-fapi`, che le rifiuta.
- **Log d'avvio.** OK: indirizzo, strategia, file della decisione, età e ripartenza (`_ambiente`, `:116-117`).
- **DRY_RUN.** Il demo non dipende da `DRY_RUN`, per scelta, come il primo.
- **PROBLEMA Alto C414:** niente dice che sia un **altro conto**.

### E. Segreti e sicurezza

- **Nel codice.** OK: nessuna chiave in codice, nei test o nei file versionati. Nei testi ci sono solo i nomi delle variabili.
  L'agente della macchina oscura i valori con `api_key` e `secret` nel nome (`scripts/ops_agent.py:70`).
- **Chiavi del secondo conto.** Da confermare con Alessio che siano di un conto demo diverso dal primo (C414).
- **Regole di Firebase.** NON APPLICABILE: non sono toccate. Utente segnaposto; quali regole siano pubblicate resta da confermare con
  Alessio.

### F. Test

- **Comandi ed esiti:**
  - `python3 -m pytest tests/ -q`: **3353 passed in 215,30 s**, nessun fallimento;
  - mirati, `tests/test_demo_binance_2.py tests/test_paper_g1t.py tests/test_main_audit.py tests/test_strategie_restano_accese.py
    tests/test_demo_binance.py tests/test_conto_vero.py tests/test_conto_vero_f5.py tests/test_risk.py tests/test_sizing.py`:
    **328 passed in 14,78 s** (dentro ci sono i test dei limiti: `test_risk.py`, `test_sizing.py:104`, `test_demo_binance.py:1560`,
    `test_conto_vero.py:173-200`, `test_demo_binance_2.py:128-131`);
  - ricerca, `python3 -m pytest research/src/tests -q`: **3142 passed, 9 skipped in 481,44 s**.
- **Sonde** (`scratchpad/secondo_demo/sonde_d2.py`): S1-S8, 8 passate. Sono descritte nei problemi.
- **Mutazioni** (`scratchpad/secondo_demo/mutazioni.py`, su una copia): 16 su 17 prese, elencate per numero.
  - M1 cliente qualunque;
  - M2 chiavi del primo demo;
  - M3 età di G1;
  - M4 niente ripartenza;
  - M5 pulsante dalla dashboard non visto;
  - M6 pavimento non forzato (C351);
  - M7 entrate dal 24 ottobre;
  - M8 senza C354;
  - M9 ripartenza lo stesso giorno;
  - M11 file di F5T;
  - M12 tetto senza ridistribuire;
  - M13 F5TC senza tetto;
  - M14 F5TB al 30%;
  - M15 demo prima dei paper;
  - M16 eventi accesi;
  - M17 fonte di G1 per F5TC.
  - **Viva M10**: la ripartenza da sola tentata senza il conto vuoto (C419 a).

## Problemi

### C414 — Alto — il secondo demo può essere lo stesso conto del primo, e allora gli chiude tutte le posizioni

- **Dove:**
  - `demo_binance_2.py:99-104` prende qualunque chiave trovi in `BINANCE_DEMO2_*`, senza controlli;
  - il primo giro (`demo_binance.py:1237-1305`) non guarda se il conto è vuoto;
  - alla prima decisione `parti_da_zero` (`demo_binance.py:986-1037`, chiusure `:1004-1014`) annulla gli ordini e chiude **tutte** le
    posizioni del conto. Senza capitale nel file lo fa `ribilancia`, che porta a zero le monete fuori dai suoi pesi.
  - Il conto vero ha lo stesso caso coperto: alla prima accensione, con posizioni o ordini sul conto, niente ordini e l'allarme
    `conto_non_vuoto` (problema 59, `conto_vero.py:1587-1595`). Il secondo demo non lo eredita, perché il controllo sta nel conto vero.
- **Scenario.** Alessio mette nel file d'ambiente le chiavi del primo demo, o crea una seconda chiave sullo stesso conto demo pensando
  che sia un conto nuovo. È possibile: ha chiesto «dimmi dove mettere le KEY», e nessuno l'ha controllato. Poi, nell'ordine:
  1. riavvio di domenica: nessun allarme;
  2. lunedì 21 alle 00:09 G1 compra sul primo demo;
  3. alle 00:15 circa il secondo demo, sullo stesso conto, annulla tutti gli ordini limite di G1 e chiude a mercato le sue posizioni.
     Sonda S1: AUSDT 4,999 → 0, SELL a mercato con «solo riduzione», un annullo di tutti gli ordini;
  4. poi compra le sue;
  5. un'ora dopo G1 ricompra a mercato i suoi resti;
  6. il giorno dopo G1 porta a zero le monete di F5TC che non sono nei suoi pesi;
  7. lo stop di ciascuno si misura sul valore di tutti e due e può chiudere anche le posizioni dell'altro.
- **Cosa si perde.** Si perde la prova di G1 sul demo, quella che `gate2-reconciler` confronta con la ricerca per il conto vero,
  contro la regola dell'8 novembre (nessuna strategia del demo si perde). Si perde anche la misura di F5TC. Sono soldi finti, ma il
  vincolo del brief («i due demo non devono potersi confondere») non è garantito dal codice.
- **Correzione suggerita alla sessione principale:**
  - (a) Alla prima accensione del secondo demo, se sul conto ci sono posizioni o ordini: niente ordini, niente `parti_da_zero` e
    niente stop su posizioni non sue. Si scrive l'allarme `conto_non_vuoto` al telefono, finché il conto non è vuoto o il
    proprietario non conferma. La prima accensione è uno stato senza `conto_ridotto` e senza `ultimo_giorno`, e nemmeno
    `/demo_binance_2/conto_ridotto` su Firebase. Lo stesso testo del problema 59, magari con la frase «forse è il conto del primo
    demo».
  - (b) Rifiutare il cliente se `BINANCE_DEMO2_API_KEY` è uguale a `BINANCE_DEMO_API_KEY` o a `BINANCE_API_KEY`. Basta confrontarle,
    senza mai stamparle. Stato «chiave uguale a quella del primo demo» e allarme. Il test `:100-102` va allargato a quei due nomi, usati
    solo nel confronto.
  - (c) Un test con un solo Binance finto condiviso dai due demo, cioè la sonda S1 rovesciata: il secondo non tocca niente.
- **Intanto:** non committare `ops/demo_binance_2_acceso` finché (a) e (b) non ci sono. Il servizio riparte da solo con l'ultimo
  codice del branch dopo un crash (`Restart=always`), quindi committare l'interruttore vale come accenderlo al primo riavvio, anche non
  approvato.

### C415 — Basso — il primo giro dopo il riavvio dura circa 11-12 minuti se il riavvio è prima di lunedì 21 alle 00:05

- **Dove:** `f5.py:362-371` e `prova` `:601-614`. Senza stato e fuori dal lunedì, ogni paper fa la «prova a secco». Con la fonte che
  ha già deciso prima del riavvio, `_dalla_fonte` restituisce None (`:920-921`) e il paper scarica tutto da sé (sonda S5: 30 contratti
  finti, 30 letture delle candele).
- **Misura sulla macchina** (`ops/results/0851-19dic-log-dopo-riavvio-f5t.md`, giro dopo le 20:48:49): 3 minuti e 50 secondi per
  ogni prova (G1T 20:52:40, G1TM 20:56:27, F5T 21:00:16). Oggi G1T e G1TM hanno lo stato. Un riavvio prima di lunedì farebbe tre
  prove: F5T, F5TC e F5TB, circa 11,5 minuti. In quel tempo stop e pulsante dei due demo non si guardano e il battito supera i 900
  secondi. È lo stesso tempo del riavvio del 19, già accettato.
- **Riavvio dopo lunedì 00:05.** Niente prove, ma F5TC e F5TB decidono da soli: due scaricamenti, e la banda di partenza della
  ricerca al posto di quella di F5 (C413).
- **Correzione (backlog):** nelle classi con la tendenza, con la fonte accesa, la prova non riscarica: si segna come fatta, o si
  aspetta la fonte. **Per il riavvio:** meglio prima di lunedì 21 alle 00:05 (sabato o domenica). Si accettano gli 11-12 minuti una
  volta, e lunedì F5TC e F5TB partono dalla decisione di F5, alla pari.

### C416 — Medio — il secondo demo non si vede da nessuna parte

- **Dove:**
  - `scripts/monitor.py:49` (`CONTI` ha solo `demo_binance` e `conto_vero`): se Telegram non risponde, nessuno manda gli allarmi del
    secondo demo;
  - `scripts/state_snapshot.py` non ha una sezione per `/demo_binance_2`;
  - la dashboard non ha né la scheda né il pulsante;
  - `firebase/database.rules.json` non ha i suoi due comandi.
  - Con le chiavi mancanti resta solo `/demo_binance_2/stato` («manca la chiave del secondo conto demo...»), scritto ogni 30 secondi e
    letto da nessuno.
- **Scenario.** Le chiavi non sono nell'ambiente del processo, per esempio perché sono state scritte in un file diverso da quello che
  legge il bot. Il secondo demo non fa niente per settimane, e il proprietario crede che stia girando.
- **Correzione (backlog, prima del secondo lunedì):** aggiungere `("demo_binance_2", "secondo demo")` a `CONTI` del monitor; mettere
  una riga nello «stato»; con l'interruttore acceso e le chiavi mancanti, un allarme `chiave` al telefono una volta; poi la scheda e
  il pulsante in dashboard, con le regole. **Subito dopo il riavvio:** una richiesta «log» che mostri la riga
  `[demo_binance_2] avvio:` e nessun «manca la chiave».

### C417 — Basso — la domenica del primo avvio arrivano due avvisi con testi sbagliati

- Sonda S3, primo giro di domenica 20 senza il file della decisione. Arrivano due allarmi al telefono:
  - «Demo 2 di Binance (F5 con la tendenza e il tetto): allarme decisione g1 — nessuna decisione [...] nel file»;
  - «allarme pesi — pesi [...] fuori dai limiti, niente ordini: pesi di G1 vuoti».
- Il secondo è falso: i pesi non sono vuoti, la decisione non c'è ancora. Nomi e testi dicono «G1», ereditati da
  `_decisione_da_non_eseguire` (`demo_binance.py:1433-1450`) e da `pesi_fuori_dai_limiti`.
- Si spengono da soli lunedì, dopo la prima decisione. **Correzione:** senza file nessun allarme `pesi`; testi con `self.STRATEGIA`.

### C418 — Basso — il blocco 418 dell'indirizzo non è condiviso fra i due demo

- I due demo usano lo stesso indirizzo della macchina verso `demo-fapi`. Un 418 visto dal primo non ferma il secondo: al giro dopo
  il secondo fa una richiesta, prende il suo 418 e da lì aspetta. Binance allunga il blocco a chi insiste, e qui l'insistenza è di
  una richiesta per demo.
- **Correzione (backlog):** l'attesa del 418 in un valore del modulo, condiviso dai clienti del demo.

### C419 — Basso — test

- (a) Nessun test della ripartenza da sola con il conto non vuoto il giorno dopo (M10 viva). Con la mutazione la ripartenza viene
  tentata, rifiutata e segnata: il conto resta fermo per sempre.
- (b) Il test di S1, con C414.
- (c) Il cambio al 50% deve cambiare `tests/test_demo_binance_2.py:143-144` (vuole F5TC) e l'etichetta di
  `tests/test_strategie_restano_accese.py:29`.
- (d) Il demo accetta fino a 0,90 per moneta. Un limite del secondo demo uguale al tetto scelto (0,30 o 0,50, con un piccolo margine)
  direbbe che il file viene davvero dalla variante con il tetto. Oggi lo dice solo il test M11.

### Il cambio al tetto del 50% (chiesto nel brief)

È davvero solo quello, ed è sicuro.
- Cambia `FILE_DECISIONE` (`demo_binance_2.py:50`), che è anche il valore predefinito del costruttore.
- Non cambiano i limiti: al massimo 0,50 per moneta contro 0,90, somma al massimo 3,0 contro 3,5 (sonda S4).
- Non cambia l'ordine dei giri: `paper_f5tb` gira prima di `demo_f5tc` (`main.py:2797-2806`).
- Non cambiano stato, ramo, capitale e comandi.
- Da cambiare insieme: i testi (`STRATEGIA`, i commenti che dicono 30%) e i due test di C419 (c).
- Vale dal primo lunedì dopo il riavvio con il codice nuovo. A metà settimana il file di F5TB ha lo stesso lunedì già eseguito, quindi
  niente ordini fino al lunedì dopo.
- Il registro del secondo demo mescolerà le settimane delle due varianti: il file in uso è scritto in `/demo_binance_2/avvio`, con la
  data.
- È un cambio nel percorso degli ordini: serve il diff per un controllo veloce e l'ok del riavvio.

## Invarianti modificati

- **Nuovo:** un secondo conto che manda ordini, `demo-fapi` con le chiavi `BINANCE_DEMO2_*`. Esegue la decisione di F5TC
  (`data/paper_f5tc.json`), con i limiti del primo demo e la settimana di F5 del conto vero (194 ore, ripartenza da sola il giorno
  dopo lo stop, compra alla prima decisione con data dopo il giorno dello stop).
- **Nuovo:** un pulsante che chiude tutto. File `ops/demo_binance_2_chiudi_tutto`, comando `/commands/demo_binance_2_chiudi_tutto`
  senza dashboard né regola. Stop sul conto ogni minuto.
- **Cambiato:** l'ordine dei giri. F5TC, F5TB e il secondo demo dopo F5T e prima di G11 (`main.py:2793-2806`). Il lunedì a mezzanotte
  sono pochi secondi in più per i due paper, che leggono dalla memoria di F5, e circa 30-60 secondi la prima volta per il secondo
  demo (leva e margine per moneta).
- **Invariati:** G1 sul primo demo (sonda S7), il conto vero spento, F5, i paper, i limiti fissi.

## Decisioni per Alessio

1. **Confermare che il secondo conto demo è un conto diverso dal primo.** Un altro accesso a Binance, non una seconda chiave dello
   stesso conto demo. Va confermato anche dopo la correzione di C414.
2. **Quale tetto per il secondo demo:** 30% (variante C, oggi nel codice) o 50% (variante B). La revisione della prova lo lascia a te;
   il cambio è sicuro, vedi sopra.
3. **Il riavvio:** meglio prima di lunedì 21 alle 00:05 UTC (C415), dopo le correzioni di C414.
4. Restano le decisioni già aperte, che valgono anche qui:
   - la ripartenza dopo lo stop non è quella della prova. La prova rifà il pavimento sul valore della ripartenza e riparte sempre;
     il bot tiene il pavimento della fase (C352);
   - gli stop di sabato e domenica nella prova ripartono una settimana dopo (Basso 3 della revisione 282);
   - nessuno stop per posizione nelle strategie a portafoglio.

## Domande aperte

1. Il secondo conto demo è un conto Binance diverso dal primo, o una seconda chiave sullo stesso conto demo?
2. Quanti USDT ha il secondo conto demo? Con meno di 1.000 il capitale del file viene rifiutato («capitale oltre il saldo») e il demo
   lavora con tutto il conto.
3. Le chiavi sono nel file d'ambiente che legge il bot, con i nomi `BINANCE_DEMO2_API_KEY` e `BINANCE_DEMO2_API_SECRET` (il segreto
   HMAC, o il testo PEM con `\n`)? Il file di una chiave PEM (`BINANCE_DEMO_PRIVATE_KEY_PATH`) qui non si legge.
4. Tetto al 30% o al 50% sul secondo demo?
5. Per la sessione principale: il riavvio va chiesto ad Alessio con l'ora (prima di lunedì 00:05)? Dopo, una richiesta «log» con la
   riga d'avvio del secondo demo, per vedere che le chiavi ci sono (C416).

## Secondo giro (20 dicembre 2026, correzione di C414)

### Riepilogo e verdetto

**APPROVE** per il commit (senza l'interruttore) e, guardando il codice, anche per il riavvio. Nessun Bloccante, Alto o Medio nuovo.
**C414 è chiuso**: con lo stesso conto del primo demo, il secondo non tocca niente.

Restano due condizioni, fuori dal codice:
- `ops/demo_binance_2_acceso` entra solo con l'ok di Alessio al riavvio;
- Alessio conferma che il secondo conto demo è un conto diverso (decisione 1).

Il motivo della seconda condizione è il limite rimasto, C420: se il controllo trova il conto vuoto, poi non guarda più chi compra
sullo stesso conto.

### Oggetto

- **Codice cambiato:** solo `bot/portafoglio/demo_binance_2.py` (179597d5 → 8450a3c4).
- **Test cambiati:** `tests/test_demo_binance_2.py` (24fd0226 → a086f4b7, 23 test) e `tests/test_strategie_restano_accese.py`
  (f60df5a0 → 1e034caf).
- **Il secondo demo esce da `IN_CORSO`** finché l'interruttore non c'è. Il commento a `:29-33` dice cosa rimettere.
- **`ops/demo_binance_2_acceso` è tolto.** Senza quel file il secondo demo non fa niente, nemmeno una richiesta.
- **Invariati dal primo giro:** `main.py` 72294eec, `f5.py` 49b5721f, `demo_binance.py` f01ba524, `conto_vero.py` 01c920e6, `bot/risk/`,
  `firebase/`. Impronta del diff senza `reviews/`: be073046.

### Cosa regge

- **(a) Il conto deve essere vuoto prima del primo acquisto.**
  - Finché `acceso_dal` non c'è, né nello stato né su `/demo_binance_2/acceso_dal`, a ogni giro si leggono posizioni e ordini aperti
    (`demo_binance_2.py:158-184`).
  - Se il conto non è vuoto: niente ordini (`:193-194`), niente pulsante e niente stop (`:232-233`), niente valutazione e niente
    margine (`:196-200`). Arriva l'allarme `conto_non_vuoto`, al telefono una volta. Quando il conto torna vuoto si sblocca da solo.
  - Prima del primo acquisto lo stop non scatta (`:186-191`).
  - `acceso_dal` si scrive su Firebase e nel file **prima** del primo ordine (`:202-212`; sonda T6: scritto con 0 ordini partiti).
  - Con il file di stato perso, `acceso_dal` si riprende da Firebase e lo stop resta acceso (test `:425-438`).
  - Con solo ordini aperti di G1 e nessuna posizione, il secondo demo blocca lo stesso (sonda T1).
- **(b) La chiave di un altro conto si rifiuta.**
  - Se la chiave è uguale a `BINANCE_DEMO_API_KEY` o a `BINANCE_API_KEY`, il confronto è fatto con `hmac.compare_digest`
    (`:112-123`).
  - In quel caso: nessun cliente e nessuna richiesta (`:125-144`), l'allarme `chiave_di_un_altro_conto` una volta, e la chiave non va
    mai su Firebase, nel log o al telefono (test `:441-465`).
  - Le due chiavi degli altri conti compaiono solo nella riga `CHIAVI_DEGLI_ALTRI` (test `:102-105`).
- **(c) Lo stesso Binance finto per i due demo** (test `:384-408`). Il secondo demo fa solo letture, anche con il pulsante premuto
  (dalla dashboard e dal file), con il valore sceso a 3.000 e con un margine separato. Le posizioni di G1 restano intatte.
- **G1 sul primo demo resta identico** con e senza il secondo demo (sonda T7, 220 richieste uguali).
- **Le richieste di prima** (settimana, stop, ripartenza, C350, C351, C354) danno gli stessi esiti: i 23 test passano.

### Test

- **Mirati:** 334 passed in 12,41 s, sugli stessi file del primo giro, con dentro i test dei limiti.
- **Suite intera:** `python3 -m pytest tests/ -q`, **3359 passed in 193,97 s**.
- **Ricerca:** non rieseguita. Il secondo giro cambia solo `demo_binance_2.py` e i suoi test; al primo giro: 3142 passed, 9 skipped.
- **Sonde:** `scratchpad/secondo_demo/sonde_d2_2.py`, T1-T7, 7 passate.
- **Mutazioni:** `mutazioni2.py` sulla copia, 12 su 15 prese.
  - Vive N2 (il controllo guarda solo le posizioni) e N13 (l'allarme della chiave non si spegne mai): C419.
  - N15 è equivalente: un errore di lettura ferma comunque il giro.

### Problemi nuovi (tutti Bassi, nel backlog)

- **C420 — il limite che resta (scritto anche dall'autore).** Sonda T2:
  - il secondo demo trova il conto vuoto e compra;
  - poi G1 compra sullo stesso conto;
  - il secondo demo non se ne accorge. Lo scarto finisce solo in `/demo_binance_2/confronto` e nel log («posizioni diverse da quelle
    volute: AUSDT»).
  - Il lunedì dopo chiuderebbe le monete di G1 che non sono nei suoi pesi.
  - Succede solo se, alla prima accensione, il primo demo è senza posizioni né ordini, cioè fermo. Oggi G1 è sempre investito.
  - *Correzione:* nel confronto di ogni ora, una moneta tenuta che non è mai stata nei suoi obiettivi né nei suoi ordini accende un
    allarme al telefono e ferma gli ordini nuovi.
  - Intanto basta la conferma di Alessio che i conti sono due.
- **C421 — doppio guasto: file di stato perso e Firebase che non risponde al riavvio.** Sonda T3:
  - il conto ha le sue posizioni, ma il secondo demo non trova `acceso_dal`;
  - lo tratta come una prima accensione con il conto pieno, quindi niente stop e niente pulsante (valore −50% senza chiusura);
  - quando Firebase risponde di nuovo riprende e lo stop chiude.
  - *Correzione:* leggere `acceso_dal` con una lettura vera (`leggi_rtdb_davvero`). Con «non si sa» si tengono stop e pulsante e si
    fermano solo gli ordini nuovi. Si riscrive `acceso_dal` su Firebase quando manca e il file ce l'ha.
- **C422 — piccole cose.**
  - Prima del primo acquisto, e per sempre se il conto è di un altro, partono due letture a ogni giro di 30 secondi: il conto e gli
    ordini aperti senza moneta, che pesano 40 (sonda T5: 20 letture in 10 giri). Basta una al minuto, come lo stop.
  - Un «chiudi tutto» scritto mentre il secondo demo è bloccato vale quando il conto torna vuoto: il conto va fermo fino al «riparti»
    (sonda T4). È prudente, ma il testo dell'allarme dovrebbe dirlo.
- **C419 si allarga:** test per N2 (solo ordini aperti, come T1) e per N13.

Restano aperti dal primo giro: C416 Medio, C415, C417, C418, C419.

### Invarianti modificati (secondo giro)

- **Nuovo:** il secondo demo non agisce su un conto non vuoto prima del suo primo acquisto, e rifiuta la chiave del primo demo o del
  conto vero.
- **Il resto è come nel primo giro.**

### Decisioni per Alessio e domande aperte

Restano quelle del primo giro: 1-4 delle decisioni, 1-5 delle domande. Il conto diverso (domanda 1) resta necessario per C420.

## Terzo controllo (20 dicembre 2026, cambio al tetto del 50%): **APPROVE** per il commit e il riavvio
Il secondo giro è committato in HEAD con le impronte approvate (`demo_binance_2.py` 8450a3c4, test a086f4b7, 1e034caf). Il diff cambia solo `FILE_DECISIONE` (`data/paper_f5tb.json`, `:58`), `STRATEGIA` e il testo (3ae882bf), i test (bb615691, 2f33b237: secondo demo in `IN_CORSO`) e aggiunge `ops/demo_binance_2_acceso` (19a94b61); `main.py`, `f5.py`, demo, conto vero e limiti sono invariati, e `paper_f5tb` gira prima di `demo_f5tc`. Mirati 192 passed; suite 3359 passed in 243,51 s.
Basso C423: in `demo_binance_2.py:5` e nella docstring di `_decisione` dei test c'è ancora «F5TC»; il nome della classe e dell'attributo (`DemoF5TC`, `demo_f5tc`) resta quello del 30%. Il conto diverso e l'ok del riavvio li riporta la sessione principale: questo controllo non li verifica.
