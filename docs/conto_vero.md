# Il conto vero di Binance: il piano e la lista di chi fa cosa

Il proprietario, 8 novembre 2026: «procedi anche con il setup del trade live e nel caso dimmi cosa devo fare io su firebase o altri
spazi che non puoi fare tu, se puoi fare tu procedi». Il piano viene da `docs/backlog.md`, voce P26 e le sue aggiunte. **Preparare
non è accendere**: il codice del conto vero nasce spento e si accende solo con la richiesta esplicita, ripetuta e consapevole del
proprietario (la regola di `DRY_RUN` in `CLAUDE.md`). Strategia: **F5** (di nuovo dal 3 dicembre 2026; dal 28 novembre al 3 dicembre
G1, dal 25 al 28 novembre F5), partenza da conto vuoto al lunedì a mezzanotte UTC, eventi spenti. Capitale (28 novembre 2026, il
proprietario: «il sistema deve leggere il valore in Binance future»): il saldo USDT del portafoglio dei future letto da Binance a ogni
fase nuova, **tutto, senza tetto** (3 dicembre 2026, il proprietario: «non esiste un massimo il conto vero userà sempre il valore
presente su Binance future per USDT»; prima 300, poi 1.000; resta solo un limite tecnico di 10 milioni contro un saldo letto sbagliato);
anche i versamenti entrano: alla decisione dopo si aggiungono al capitale, al capitale di partenza e al massimo dello stop,
senza chiudere niente; il file `ops/conto_vero_capitale` non serve più (se c'è, è solo un limite più basso
facoltativo).

**3 dicembre 2026** (decisione del proprietario, `docs/decisioni_del_proprietario.md`): «F5 performò sempre meglio di G1 per cui nel caso
in live andremo con quella e partiremo con 1k live». Il codice esegue F5 con il tetto di 1.000 USDT e gira subito dopo il paper di F5;
il demo resta su G1. Con 1.000 USDT la revisione di F5 come la esegue il bot (`audits/reports/2026-11-27-F5_CONTO_VERO.md`) dà Sharpe
1,93 / 1,80 / 1,69 e nel 2026 +25% / +22% / +18% secondo quanto il limite deve essere superato (PASS tecnico per quella taglia); a 280 USDT
F5 non reggeva per i minimi di Binance. Il demo non esegue F5: la parità fra paper e conto con ordini veri per F5 non è misurata.

**28 novembre 2026** (decisione del proprietario, `docs/decisioni_del_proprietario.md`): dopo il passaggio a F5 del 25 novembre, il
conto vero **torna a G1**, con **250 USDT**. In corso: il codice (G1 al posto di F5, le chiusure sotto il minimo con «solo riduzione», i
problemi 211, 213, 219 e 220 del bot), la revisione di G1 a 250 USDT come la esegue il bot, poi live-path-reviewer, il confronto di paper e
demo e l'allocatore con il modello più potente. Le cose del proprietario qui sotto (Firebase, l'approvazione della versione, la chiave di
Binance, le decisioni sì o no) restano da fare; al punto 6, 250 USDT al posto di 280.

## Le fasi

| Fase | Cosa | Chi | Stato |
|---|---|---|---|
| 1 | Chiudere i problemi rimasti del demo che il conto vero erediterà (36-38 della revisione del 7 novembre; Medi 10, 12, 13, 15, 16; Bassi 21-23), con test | sessione principale, poi live-path-reviewer | **fatta l'8 novembre**: approvata al quarto giro (`reviews/reports/2026-11-08-fase1-conto-vero-4.md`); il riavvio del demo aspetta l'ok del proprietario |
| 2 | Il codice del conto vero, spento: modulo suo accanto al demo, solo l'indirizzo vero di Binance, chiavi sue, interruttore suo, tetto del capitale scritto nel codice, partenza da vuoto alla mezzanotte, stop sul conto, limiti di G1 come costanti protette con test, rifiuto dell'avvio se i file del percorso degli ordini non sono quelli della versione approvata (un tag che si sposta solo con l'ok del proprietario) | sessione principale, poi live-path-reviewer | **codice spento committato l'8 novembre** (approvato al terzo giro, `reviews/reports/2026-11-08-fase2-conto-vero-3.md`); restano da chiudere prima dell'accensione i punti nel diario |
| 3 | I controlli finali: backtest-auditor su G1 nella configurazione finale; gate2-reconciler su paper e demo; portfolio-allocator con le regole approvate | agenti | da fare (primo giro lunedì 9 novembre) |
| 4 | L'accensione: la richiesta esplicita del proprietario, i 280 USDT nel portafoglio dei future, un riavvio approvato; il primo ingresso alla mezzanotte dopo | proprietario | dopo le fasi 1-3 |

## Cosa deve fare il proprietario (riletta il 12 novembre 2026 sui tre rapporti della fase 2, sezione «Decisioni per Alessio»)

La sessione non può: niente accesso a Binance, a Firebase e alla macchina.

1. **Firebase, per primo.** Mandare una foto delle due pagine «Regole» (Firestore e Realtime Database) oppure l'identificativo utente
   (Firebase, «Authentication», «Users», colonna «User UID»); la sessione prepara le regole da incollare e pubblicare
   (l'identificativo non va nel repo). Perché per primo: nel repo le regole hanno ancora il segnaposto e nessuno sa quali sono
   pubblicate; il pulsante «chiudi tutto» del demo passa da Firebase; servono alle azioni (`stock/avanti/FIREBASE.md`) e al canale di
   approvazione del punto 2.
2. **Chi approva la versione del codice per i soldi veri** (obbligatoria prima dell'accensione). **Una regola di GitHub con il
   proprietario fra le eccezioni non basta**: il 12 novembre gli strumenti GitHub di questa sessione rispondono come l'utente del
   proprietario (`get_me`: il suo login), quindi una regola che lui può scavalcare la scavalcano anche le sessioni. **Scelta del
   proprietario (12 novembre): il pulsante in dashboard**, costruito e committato spento (a267c40): «Approva questa versione» nella
   scheda del conto vero scrive il commit in `/commands/conto_vero_versione_approvata`; il bot confronta ogni minuto il codice che
   esegue con quel commit. **Resta aperto (problema 54, parte ii, Alto)**: la chiave di amministratore di Firebase, che ignora le
   regole, la hanno anche l'agente della macchina e quattro flussi di GitHub che girano il codice del branch, quindi una sessione
   potrebbe scrivere l'approvazione al posto del proprietario. Raccomandazione del revisore per i soldi veri: un'installazione del
   bot che non esegue da sola il codice del branch (la aggiorna solo il proprietario) e la chiave di amministratore fuori da GitHub.
3. **Binance.** Sulla chiave del conto vero: togliere il permesso di prelievo (restano lettura e future) e limitarla all'indirizzo
   della macchina (console di Hetzner, il server, «Networking», «Public IP»). Nel conto dei future: future USDⓈ-M attivi, una
   posizione per moneta (modalità unidirezionale), margine solo in USDT (niente «multi-assets»), niente «portfolio margin», niente BNB
   per le commissioni, nessuna posizione aperta: il conto dei future serve solo al bot.
4. **Le decisioni sì o no** (riscritte il 25 dicembre 2026 per il conto di oggi: F5 al 300%, saldo intero; la lista di prima, per G1 a 280
   USDT, è nella storia di git. Ogni riga dice cosa fa il codice; «deciso» ha la data del proprietario, «proposta» aspetta il suo sì):
   a. **spento con posizioni aperte**, il bot manda solo ordini di chiusura, anche con `DRY_RUN` vero. Proposta: sì (è un'eccezione alla regola
      «in paper nessun ordine al conto vero»);
   b. **i limiti**: capitale il saldo USDT dei future, senza tetto (deciso il 3 dicembre; 10 milioni è solo un limite tecnico), minimo 500 USDT
      (confermato il 13 dicembre); posizioni fino al 300% del conto (deciso il 7 e il 12 dicembre); una moneta fino al 90% con F5, 51% con F5 con la tendenza;
      leva 5; stop a −35% dal massimo, con il pavimento al 65% del capitale di partenza; una decisione di F5 vale la sua settimana;
   c. **prelievo**: vale subito, non chiude niente, e lo stop scende della stessa cifra (deciso il 13 dicembre). Se porta il conto sotto i 500 USDT,
      il lunedì dopo il bot chiude tutto e resta vuoto finché non si versa. **Versamento**: entra il lunedì dopo, lo stop sale della stessa cifra
      (deciso il 13 dicembre). Se il saldo è sceso e i movimenti di Binance non si leggono, la decisione del lunedì aspetta al massimo sei ore, poi
      il bot chiude, rilegge il saldo e riparte da lì, con un avviso al telefono che dice di quanto è sceso lo stop; appena i movimenti si leggono
      rifà il conto: un prelievo resta un prelievo, una perdita torna nello stop (25 dicembre; proposta: sì). Un prelievo con il conto già
      vicino allo stop può farlo scattare (proposta: va bene); prelevare tutto: con zero USDT rimasti il bot non chiude
      niente e resta solo lo stop, con qualche USDT rimasto chiude tutto il lunedì dopo; per uscire si preme prima «Chiudi tutto»;
   d. **ogni commit che tocca un file caricato dal bot** ferma gli ordini nuovi finché la versione non è riapprovata; la decisione della settimana, anche
      un ribilancio rimasto a metà, si finisce appena il blocco si toglie (dal 25 dicembre). Spento e riacceso a metà settimana compra subito
      (proposta: sì). Proposta: dal giorno dell'accensione niente commit sul codice
      del bot fra la domenica sera e il lunedì mattina;
   e. **stato perso**: si riprende dalla copia su Firebase, senza chiudere niente (deciso il 13 dicembre); un ribilancio rimasto a metà si rifà
      dalla decisione della strategia (proposta, nel codice dal 25 dicembre); se la copia dà errore per tre minuti, chiude tutto e aspetta «riparti»; con il file
      e la copia persi tutti e due, lo stop riparte dal saldo di Binance (deciso il 13 dicembre);
   f. **F5 non decide** (file vecchio, pesi vuoti o fuori dai limiti, codice non approvato): il conto tiene le posizioni della settimana prima,
      protette dallo stop, senza limite di tempo. Proposta: sì. Il conto vero dipende dal paper di F5 acceso;
   g. **prima della prima accensione** il conto dei future deve essere vuoto: se non lo è il bot non compra e lo stop non tocca quelle posizioni.
      Proposta: va bene così (il revisore preferirebbe che lo stop le chiudesse, problema 70);
   h. **dopo lo stop sul conto** riparte da solo e compra il lunedì dopo (deciso il 12 dicembre), a conto vuoto, sopra il pavimento del 65% e con
      almeno 500 USDT (confermato il 13 dicembre); sotto, serve lui. «Tieni fermo» nella dashboard lo impedisce. Dopo il pulsante «Chiudi tutto» serve il suo «Riparti» in due passi;
   i. **niente stop per singola moneta, e la protezione vive nel bot**: proteggono lo stop sul conto e il pulsante, finché il bot gira. Se la
      macchina si spegne o il bot si blocca resta solo la liquidazione: un messaggio al telefono entro dieci minuti (dal 25 dicembre la guardia
      sulla macchina; per la macchina spenta serve il servizio esterno, passo del proprietario). Il riavvio da solo dopo venti minuti di blocco c'è
      ma è spento, e non si accende prima di altre correzioni (C461); se Binance blocca l'indirizzo della macchina, in quel tempo
      resta solo la liquidazione. Proposta: sì;
   j. **ordini**: limite per un'ora, poi a mercato; una chiusura intera sotto il minimo di Binance parte con «solo riduzione», le altre variazioni
      sotto il minimo si saltano. Proposta: sì;
   k. **una moneta oltre il suo limite** ferma tutta la decisione della settimana (posizioni come prima e allarme). Proposta: sì.
   Da sapere, non da decidere: quanto i nostri ordini muovono il prezzo è stimato, non misurato con ordini veri (27 dicembre, `research/miglioramenti/misure_f5/capitale_massimo.md`): circa 5 punti l'anno in meno a 100.000 USDT, 7 a 250.000,
   15 a un milione; oltre 250.000 l'ora di mezzanotte non basta più per tutti gli ordini.
5. **FATTO il 16 novembre 2026, 07:36 UTC** (ok del proprietario «ok riavvio», richiesta 0747, versione 884b9b1a; conto vero spento,
   `DRY_RUN` vero; paper e demo ripartiti, `ops/results/0753-16nov-stato-un-ora-dopo-riavvio.md`). **Il riavvio che carica la fase 2** sulla macchina (il bot gira ancora il codice della fase 1; il conto vero resta spento): con il
   suo ok, in un'ora tranquilla. Finché non c'è, un riavvio per un guasto caricherebbe comunque l'ultimo codice del branch.
6. **Alla fine, l'accensione**: la richiesta esplicita, i soldi (USDT) nel portafoglio dei future, l'ok al riavvio; tutto entro la domenica sera per
   comprare il lunedì.

## Diario
* 8 novembre 2026: piano scritto; fase 1 iniziata.
* 8 novembre 2026: fase 1 approvata da live-path-reviewer al quarto giro (rapporti `reviews/reports/2026-11-08-fase1-conto-vero*.md`):
  chiusi i problemi 36-38, 10, 12, 13, 15, 16, 21-23 e quelli nati nelle correzioni (40-50; restano due Bassi, 51 e 52). Scelte
  della sessione da confermare dal proprietario: stop anche al 65% del capitale della fase (la perdita resta entro il 35%), «riparti»
  solo a conto vuoto e con la riapertura alla decisione di G1 dopo (la mezzanotte), limiti nuovi come costanti con un test di
  guardia, una moneta oltre il 60% fa saltare la decisione del giorno, quando G1 non decide il demo tiene le posizioni di ieri, con
  Binance che blocca l'indirizzo si rispetta tutto il blocco (in quel tempo il bot non protegge il conto). 2.624 test passano.
* 8 novembre 2026, 19:02 UTC: riavvio del bot con la fase 1, ok del proprietario; nessun errore all'avvio (`ops/results/0723-*`).
  Il proprietario: la strategia per i soldi veri (G1 o G1 neutra) la decide portfolio-allocator lunedì 9 novembre, con le regole che
  approva lui. Prossimo: fase 2 (il codice del conto vero, spento).
* 8 novembre 2026, sera: fase 2, il codice del conto vero (`bot/portafoglio/conto_vero.py`) committato **spento**, approvato da
  live-path-reviewer al terzo giro (più il controllo del problema 71). Senza `ops/conto_vero_acceso` e con `DRY_RUN` vero non fa
  richieste e non legge le chiavi. `scripts/ops_agent.py` porta sulla macchina il tag `conto-vero-approvato` (entra in funzione al
  primo `git pull`, senza riavvio). Il bot lo carica al prossimo riavvio, che si fa con l'ok del proprietario. **Da chiudere prima
  dell'accensione**: la protezione del tag (54, decisione del proprietario: firma o regola di GitHub); il 70 (stato e traccia su
  Firebase persi: le posizioni restano senza stop) con la decisione se lo stop chiude le posizioni trovate prima della prima
  accensione; pulsante, stato e regole di Firebase del conto vero in dashboard (60); 66, 72, 73 (bassi); le decisioni del proprietario
  qui sopra; la verifica con una lettura vera dei redditi di Binance; poi una revisione nuova prima dell'accensione.
* 12 novembre 2026: lista del proprietario riletta sui rapporti del revisore: la regola di GitHub non basta (la sessione agisce su
  GitHub come il proprietario), mancavano quattro decisioni (stato perso, G1 che non decide, codice separato, monete per lato) e il
  riavvio che carica la fase 2; Firebase passa al primo posto. Lanciata la revisione di G1 con backtest-auditor (fase 3).
* 12 novembre 2026, le regole di Firebase pubblicate (foto del proprietario): Firestore e Realtime Database sono **chiusi e con il suo
  identificativo** (lettura solo sua; scrittura solo dei comandi `kill_switch` e `close_position` e, per l'utente dedicato delle azioni,
  di `/azioni`). **Mancano** i blocchi `commands/demo_binance_chiudi_tutto` e `commands/demo_binance_riparti`, che il file del repo ha dal
  7 novembre: i pulsanti «Chiudi tutto» e «Riparti» del demo in dashboard oggi sono rifiutati da Firebase (lo stop automatico sul conto e
  i comandi da file funzionano). Il testo dei due blocchi da aggiungere è stato dato al proprietario in conversazione (l'identificativo
  non va nel repo). Punto 2: il proprietario ha scelto «pulsante in dashboard»; lavoro avviato (implementatore, poi live-path-reviewer).
* 12 novembre 2026, **la revisione di G1 con backtest-auditor** (fase 3; `audits/reports/2026-11-12-G1_CONTO_VERO.md`): **PASS
  tecnico** (Sharpe 1,98, a 280 USDT con i minimi 1,90, ogni anno positivo, nessun dato del futuro, il bot calcola gli stessi pesi
  della ricerca in 60 giorni su 60), **con 4 problemi Alti da chiudere prima dell'accensione**: (1) l'esame a 0,80 passa solo se gli
  ordini limite pagano davvero la commissione bassa (0,81; tutto a mercato 0,77): va misurata sul demo, e l'ordine al prezzo mark può
  eseguirsi subito come ordine a mercato; (2) la soglia scritta prima era 0,95, scesa a 0,90 e poi a 0,80 per decisione del
  proprietario: l'esame non è più quello scritto prima; (3) concentrazione: una moneta venduta è arrivata al 43,7% del capitale (un
  rialzo del 100% costerebbe il 44% del conto prima dello stop), 67 giorni con meno di 10 monete vendute, e i limiti fissi del vecchio
  bot (perdita giornaliera 5%, 3% a posizione) non valgono per G1; (4) il funding del demo è circa il 40% sotto quello del paper il 10
  e l'11 novembre. In corso: gate2-reconciler su (1) e (4), le regole della prova 152 su (3).
* 12 novembre 2026, **il pulsante di approvazione** (punto 2) committato spento (a267c40): la versione si approva dalla dashboard
  (Firebase), il bot la controlla ogni minuto (Firebase muto = non approvata); il tag di GitHub e il suo trasporto sono tolti; «riparti»
  del conto vero in due passi dalla dashboard; chiusi i problemi 66, 72 e 73. live-path-reviewer
  (`reviews/reports/2026-11-12-conto-vero-versione-firebase.md`): **APPROVE per il commit del codice spento, REQUEST CHANGES per
  l'accensione**: 54 parte ii (Alto, la chiave di amministratore, vedi punto 2) e 74 (Medio: un buco di Firebase di pochi secondi fa
  saltare o dimezza il ribilancio del giorno), più i Bassi 75-77 e il Medio 70. Correzioni del 74 e della parte «subito» del 54 in
  corso. Al proprietario: pubblicare i quattro blocchi nuovi delle regole (`conto_vero_*`, testo dato in conversazione). Il bot non
  carica questo codice fino al riavvio, che approva lui.

* 12 novembre 2026, pomeriggio, **secondo giro** committato spento (da91124), APPROVE di live-path-reviewer per il commit
  (`reviews/reports/2026-11-12-conto-vero-versione-firebase-2.md`): chiusi 74 (con Firebase muto vale l'approvazione letta davvero
  negli ultimi 10 minuti, sempre confrontata con il codice in esecuzione; una revoca letta vale subito; una revoca **non** letta per un
  buco di Firebase lascia gli ordini ammessi fino al decimo minuto), 75, 76 e 77; corretti i commenti sulla chiave di amministratore e
  aggiunto un test di guardia. **Per l'accensione restano**: 54 parte ii (Alto, decisione del proprietario: installazione per i soldi
  veri aggiornata solo da lui e chiave di amministratore fuori da GitHub), 78 (Basso: il test di guardia va allargato a import,
  costanti e nomi a pezzi), 70 (Medio, decisione del proprietario), il pulsante «Revoca» e il verdetto del revisore accanto ad
  «Approva», le regole pubblicate con i pulsanti provati fino in fondo, una revisione nuova. Il bot carica questo codice al riavvio,
  con l'ok del proprietario.
* 28 novembre 2026: **il conto vero torna a G1** (decisione del proprietario: «se mi dici che con 250USD è meglio G1 procedi») e **il
  capitale si legge da Binance** («250 non è il valore esatto, il sistema deve leggere il valore in Binance future»): il saldo USDT
  del portafoglio dei future (``walletBalance`` della riga USDT, non il margine disponibile) a ogni fase nuova, al massimo 300 USDT.
  Nello stesso gruppo, non committato, da rivedere con live-path-reviewer: le chiusure sotto il minimo con «solo riduzione» (audit di
  F5, Alto 2), i problemi 211, 213, 219 e 220 delle revisioni del 27 novembre e i testi «F5» rimasti (183); il giro del conto vero
  subito dopo il paper di G1 (`bot/main.py`). Spento; `DRY_RUN` vero. Restano per l'accensione i punti già scritti qui sopra e nel
  backlog (P36), la revisione di G1 a 250 USDT come la esegue il bot (backtest-auditor), gate2-reconciler e l'allocatore.
* 3 dicembre 2026: **il conto vero torna a F5, con 1.000 USDT** (decisione del proprietario, sopra). `bot/portafoglio/conto_vero.py`:
  `STRATEGIA = "F5"`, il file del paper di F5, la decisione vecchia al massimo 8 giorni e 2 ore, `CAPITALE_MASSIMO = 1000`
  (`VALORE_MASSIMO_PER_ORDINI` 2.000); `bot/main.py`: il conto vero gira subito dopo il paper di F5, prima del paper di G1 e del demo.
  Spento; `DRY_RUN` vero; il bot carica questo codice al riavvio, con l'ok del proprietario. I punti 51-63 qui sopra che dicono G1 e 300
  valgono con F5 e 1.000.
* 3 dicembre 2026, 08:39 UTC: **riavvio del bot** con l'ok del proprietario (`ops/results/0800`): il processo esegue il commit d4ce6c0
  (con F5 e il tetto di 1.000); conto vero spento (manca l'interruttore), DRY_RUN vero, nessun errore (`ops/results/0801`, `0802`).

**18 dicembre 2026: la miscela F5 e G11 pronta, spenta.** Il proprietario: «F5 e prepara la miscela». Il conto vero resta su F5 per
l'apertura di gennaio. Pronto `bot/portafoglio/miscela.py`: con `conto_vero.STRATEGIA = "F5+G11"` il giro del conto vero compone ogni giorno
`data/miscela_f5_g11.json` (0,5 × F5 del lunedì + 0,5 × G11 del giorno, posizione netta per moneta) dai file del paper e lo esegue come la
decisione di F5; età massima della decisione 26 ore; dopo lo stop sul conto riparte il lunedì dopo, come F5. Accendere la miscela vuol dire
cambiare quella riga in un commit, la revisione del codice degli ordini e la versione approvata dal proprietario dalla dashboard; prima,
la sua scelta della regola che decide la miscela (esame in vigore o regola delle compagne). Numeri: `allocazione/CONFRONTO_GENNAIO_RISULTATI.md`
(«come il bot»); la versione con la parte di F5 che deriva nella settimana rende di più (backlog P48).
