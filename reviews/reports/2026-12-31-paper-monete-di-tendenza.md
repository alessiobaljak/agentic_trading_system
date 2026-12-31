# Il conto paper delle monete di tendenza, prova 339 (31 dicembre 2026)

**Due passate. Vale la seconda, in fondo: APPROVE.** La prima parte resta com'era.

### Riepilogo e verdetto
**REQUEST CHANGES** (nessun Bloccante, tre Alti: C512, C513, C514). Nessuna strada porta a un ordine vero, a una chiave o al conto vero, e un errore del conto nuovo non ferma gli altri.
I tre Alti non fanno perdere soldi: li metto Alti perché la misura in avanti comincia il 1° gennaio, è una sola, le sue regole vietano ritocchi dopo, e sulla macchina non si può correggere il file a mano. La correzione dei tre
sono una decina di righe: provata su una copia nella cartella temporanea (i 19 test di sempre passano, i guasti spariscono). Da mettere nello stesso commit anche C515 (due righe). Poi basta un controllo breve.

### Oggetto
Branch `claude/brave-albattani-1b12fv`, modifica non committata sopra `daaea762`. Impronte (md5): `bot/portafoglio/paper_tendenza.py` 68a70e9b (nuovo), `bot/main.py` eff6cb63, `scripts/state_snapshot.py` 92767b98, `tests/test_paper_tendenza.py` 2744030b, `ops/paper_tendenza_acceso`;
parte dashboard (`strategie.ts`, `dettagli.ts`, `Dettagli.tsx`) letta, non compilata.
Invariati: `hard_limits.py` 841f04e6, `circuit_breakers.py` 79312a52, `kill_switch.py` 95310757, `demo_binance.py` 29e9b700, `demo_binance_2.py` c4fa354c, `conto_vero.py` 87103879, `borsa_finta.py` 021d95dc, `paper_rete.py` a554399f, `firebase/`.
Invarianti coinvolti: «i conti finti non mandano ordini fuori dalla macchina»; ordine e durata del giro di `main.py`.
Sonde: `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/tendenza/` (`sonde_a.py` guasti, `sonde_b.py` tempi, `sonde_c.py` interruzioni, `sonde_d.py`, `vero.py` dati pubblici veri di Binance di oggi, `cura/paper_tendenza_curata.py` e `sonde_cura.py`). Il mercato delle sonde A-D è finto.

### Le sei domande
**1. Nessuna strada verso ordini veri: OK.** `BorsaRete` è un `ClienteFinto`: `chiedi` risponde da sola, la rete è `_niente_rete` (`borsa_finta.py:184-186`), un percorso sconosciuto è un errore (`:223-224`). I prezzi passano da `MercatoVero`: solo i cinque percorsi pubblici, senza chiave (`paper_rete.py:63-67`, `:78`).
Il file nuovo non legge chiavi (`environ` solo per i test, `:117`). `crea_tendenza` protetta (`:422-427`), giro in un `try` suo (`main.py`, dopo `reti`), errori presi dentro `tick` con pausa di un minuto (`:122-131`).
- Tempo: a regime 5 millesimi di secondo a giro con 12 casi aperti e una lettura del mark (peso 10) ogni giro, in parte già in memoria. Con entrate nuove: 42 richieste per una, 322 per cinque insieme, 682 per dieci (peso 1 l'una; il limite è 2.400 al minuto; il massimo visto nel primo gruppo è quattro insieme).
- Tempo peggiore: con Binance che risponde in 7 secondi senza mai fallire, cinque entrate insieme allungano un giro di circa 5 minuti e mezzo (C516). Se invece fallisce, tre errori e tutti i conti finti si fermano un minuto.
- File: 13 kB il nostro e 37 kB la borsa con 12 casi; gli ordini si tengono due ore, i casi chiusi 400. Su Firebase `casi/` cresce senza pulizia (circa 1,5 kB a caso): va bene per 300 casi.

**2. Fedeltà alla prova.** Uguali, perché stesso codice o verificati: prima entrata, abbinamento e nomi, rango fino a 1.000, 5 milioni nelle 24 candele prima dell'ora vera, ora d'ingresso (controllata minuto per minuto dal test), paniere «mai in lista» sulle due sigle, esclusioni, 72 ore, uscita del gruppo a fine ora, 12 casi con la precedenza d'ingresso.
Differenze, con il peso sulla media per caso (dove c'è scritto «stima» non è misurato):

| Differenza | Peso |
|---|---|
| Commissioni e differenza fra chi compra e chi vende (oggi mediana 0,036%, media 0,045%): circa 0,145% per lato invece di 0,14% e 0,10% | −0,05 punti |
| Stop guardato ogni mezzo minuto ed eseguito al prezzo di quel momento, invece del massimo dell'ora e +1% fisso; le punte di pochi secondi non si vedono | stima ±0,1 punti (18 stop su 148); se si esce al 5% oltre, −0,6 |
| Dieci monete invece di circa cento | nessuna spinta attesa in un verso, ma rumore (stima: circa 0,7 punti sulla media di 30 casi); il confronto a 30 casi usa le stesse dieci, quindi non pesa lì |
| Oggi 166 monete su 178 si comprano con 6 USDT; restano fuori soprattutto le grandi (Bitcoin, Ether, BNB, LINK, UNI, AAVE, LTC, BCH, ETC, QNT) e due piccole | piccolo; sempre nello stesso verso se le grandi vanno diverse dalle piccole |
| Gambe da 5,04 a 6,00 USDT (mediana 5,98): il conto resta venduto di circa l'1% | nullo sulla media, minimo sul conto |
| Il funding all'ora esatta d'ingresso non si paga (nella prova sì), quello dell'ora d'uscita sì | un regolamento spostato: centesimi di punto |
| Ora vera = quando la riga arriva sulla macchina, non quando è nel commit (circa un minuto dopo) | nullo; se scavalca l'ora si entra un'ora dopo (nella prova: +1,1% invece di +1,7%) |
| Venduta tolta dal listino: qui si chiude subito anche il gruppo, nella prova il gruppo va a 72 ore | rara |
| Casi saltati: col tetto di 12, nel primo gruppo sarebbero 21 su 148; in più «viste tardi» oltre 3 ore, «ingresso tardi» oltre 30 minuti, lista senza 15 posti (411 giri su 411 ne hanno 15) | cambia quali casi si contano, non il singolo |
| Monete comuni a due casi (C514) e liste perse (C513) | vedi sotto |

**3. Interruzioni.**
- **Riavvio dopo ogni singolo ordine, di entrata e di uscita** (22 morti di fila, sempre fra l'ordine nella borsa e il nostro salvataggio): conto finale identico, 11 posizioni aperte e chiuse una volta sola, saldo 999,88. OK.
- File a metà appena scritto: si aspetta; file sparito: niente errore; due giri della lista insieme: tutti e due letti, ognuno con la sua ora. OK.
- Fermo nove ore con la venduta a +50%: alla ripresa si chiude subito a quel prezzo (perdita del 50% invece del 26% della prova), il gruppo a fine ora. È il comportamento giusto; il caso resta riconoscibile dall'ora d'uscita.
- Rete giù mentre si entra: si riprende dallo stesso punto entro mezz'ora. **Rete giù nel giro in cui arriva la lista: entrate perse (C513)**.
- Ordine fatto ma non scritto e bot fermo oltre mezz'ora: la venduta resta nella borsa senza caso (C519, probabilità minima: finestra di millesimi di secondo).

**4. La posizione sommata.** Può succedere solo in un verso: una moneta comprata per un caso entra poi in lista e si vende (la venduta è in lista da meno di 72 ore, quindi non può essere scelta nei panieri dopo). Allora il caso vecchio esce sempre mentre la vendita dell'altro è aperta, e la sua uscita **aumenta** la vendita:
non è «sola riduzione» e valgono minimo di 5 USDT e stato del contratto. Quando va liscia i conti tornano (test e sonda); quando è rifiutata il caso non si chiude (C514). Nel primo gruppo al massimo 0,79 gambe a caso erano di questo tipo (tetto teorico, se tutte le monete fossero state già nel paniere).

**5. Funding, spese, garanzia: OK.** Il funding si conta sulla posizione netta della moneta, che è uguale alla somma dei casi; la foto si fa prima di ogni ordine dopo l'ora piena. Un regolamento letto tardi si recupera fino a 160 minuti dopo. Con 12 casi aperti: 288 USDT impegnati su 1.000, 711 liberi; la liquidazione è fuori portata con queste misure.
Le commissioni stanno nel conto e non in `lordo` (scritto anche in dashboard).

**6. Il codice della ricerca.** Si importano `research/notizie/tendenza_coingecko_lettura.py` e `research/programma6/tipi_contratto.py`, che usano solo la libreria di Python. Manca l'elenco dei nomi: tutte «senza perpetuo», contate. **Se uno dei due file non si carica il bot intero non parte** (provato, C515).

### Checklist A–F
**A. Limiti e interruttori.** `hard_limits.py` invariato: OK. Nessun limite spostato: OK (costanti a `:42-52`). Dashboard che cambia parametri: NON APPLICABILE. Limiti dei demo invariati: OK. Pulsante che chiude tutto: NON APPLICABILE al conto finto (nessun ordine vero); togliere `ops/paper_tendenza_acceso` **ferma** il conto, non lo chiude: finché è spento le posizioni finte restano e lo stop non si guarda.
**B. Ordini (nella borsa finta).** Passi e minimi letti dal simbolo: OK (`:72-80`; oggi nessuna moneta comprabile ha un passo a mercato diverso). Identificativo unico e riusato: OK (`:243-258`). «Solo riduzione»: PROBLEMA C514. Prezzo dello stop: mark, come la prova: OK. Leva 5 impostata prima di ogni prima apertura: OK (`:250-251`). Stop: nella logica del bot, su ogni caso; non guardato nei minuti d'ingresso (C521).
**C. Stato e resilienza.** Ricostruzione dopo un riavvio: OK. Candele chiuse per il volume: OK. Errori di Binance con pausa condivisa: OK. PROBLEMA C513 (lista). Firebase che non risponde non blocca le uscite: OK; ma PROBLEMA C512 e C517 (scritture rifiutate o perse in silenzio).
**D. Separazione fra paper, demo e conto vero.** OK. Nessuna chiave, nessun percorso firmato.
**E. Segreti.** Nessuna chiave nei file nuovi, nei messaggi o su Firebase: OK. Chiavi e regole pubblicate: «da confermare con Alessio», invariato.
**F. Test.** `python3 -m pytest tests/ -q`: **3752 passati, 2 falliti** in 474 s. I due (`test_asticella_mazzo.py`, `test_vault.py`) vengono dai file non committati delle prove 341 e 342 che girano accanto, non da questa modifica: rilanciati da soli falliscono per `risultati_trecentoquarantunesima` e per un registro in `research/trials/`. **Quei file non vanno nello stesso commit** finché i test non passano.
Limiti, dimensioni, conto nuovo e giro di `main.py`: 85 passati. Suite della ricerca: 3146 passati, 9 saltati (566 s).

### Problemi
**C512 — Alto. Una vendita rifiutata spegne per sempre lo stato in dashboard e nel rapporto.** `paper_tendenza.py:309` conta il rifiuto con il testo di Binance come nome («ordine rifiutato (-4140 Invalid symbol status for opening position.)»). Tutti i messaggi di Binance finiscono con un punto, e Firebase rifiuta i nomi con il punto. `non_fatti` sta dentro `stato` (`:416`), quindi da quel momento
**tutto** `stato` viene rifiutato, a ogni scrittura e per sempre (il conteggio resta nel file); `set_rtdb` torna False senza sollevare (`firebase_client.py:679-682`), quindi `_scrivi` non stampa niente e nel log Firebase risulta «irraggiungibile». Provato con un Firebase finto che applica questa regola (quello vero qui non c'è): 4 scritture su 4 rifiutate nelle quattro ore dopo.
Correzione: nel nome solo il codice (`f"ordine rifiutato {demo.codice_d_errore(exc) or 'sotto i minimi'}"`), il testo nel log.

**C513 — Alto. Se Binance non si legge nel giro in cui arriva la lista, le entrate di quel giro si perdono.** `_nuovi_eventi` segna la lista come letta in memoria (`:193`) ma casi e `ultimo_giro` si salvano solo alla fine del giro (`:152`). In mezzo ci sono letture che possono fallire (il conto, `:146`; l'ingresso di un altro caso, `:292-293`, `:306`). Se una fallisce il file resta quello di prima e la lista non si rilegge fino alla prossima, quattro ore dopo:
allora le entrate sono «viste tardi». Provato: un solo giro con Binance giù, tornata un minuto dopo, nessun caso aperto. Raro in un'ora qualunque, più probabile nelle ore di caos, che sono quelle che contano.
Correzione: `self.salva(st)` in `_nuovi_eventi` subito dopo `st["ultimo_giro"] = ...`, prima di `self._lista_letta = firma`.

**C514 — Alto. Una moneta comune a due casi può non chiudersi: il caso vecchio resta aperto per giorni.** `_chiudi` (`:352-374`) manda un ordine normale quando la posizione della moneta è venduta. Due guasti provati:
(a) la gamba vale meno di 5 USDT (comprata a 6, scesa di circa il 16%: proprio le monete che la strategia si aspetta che scendano): rifiuto −4164 ogni dieci minuti finché l'altro caso non si chiude. Nella sonda il caso è rimasto aperto 140 ore invece di 72, con un prezzo d'uscita di tre giorni dopo; intanto occupa uno dei 12 posti, che nel primo gruppo erano già pochi.
(b) la moneta non è più scambiabile: tutte e due le gambe rifiutate (−4140) finché Binance non la toglie dall'elenco: 80 ore dopo nessuno dei due casi è chiuso, e il prezzo mark di una moneta tolta non vuol dire niente (il Bloccante già trovato nel programma della ricerca).
Stima: (a) qualche caso ogni 100, (b) raro.
Correzione: a questi due rifiuti, se un altro caso aperto ha la stessa moneta in verso opposto e più grande, si compensa dentro il conto: la gamba si chiude al mark di adesso senza ordine e la sua quantità si somma a quella dell'altra (`altra["q"] += g["q"]`), segnando `compensata`. Il conto resta giusto al centesimo, perché la posizione non cambia. Provata: (a) chiude a 72 ore, (b) tutti e due i casi chiusi.

**C515 — Medio. Il bot intero dipende da un file della ricerca.** `bot/main.py:47` importa in testa `paper_tendenza`, che importa `tendenza_coingecko_lettura` (`:34`), un file che gli agenti della ricerca possono toccare senza questa revisione. Se non si carica, `import bot.main` fallisce (provato): al riavvio non parte niente, nemmeno le protezioni dei due demo. Il conto vero avrà lo stesso rischio.
Correzione: importare dentro un `try` (per esempio `crea_tendenza` importata in `TradingBot.__init__` nel `try`, con `self.tendenza = None` se fallisce). Consigliata nello stesso commit.

**C516 — Medio (con C482 e C493). Un giro può allungarsi di circa 5 minuti e mezzo.** Le letture dei volumi si rifanno per ogni caso anche quando l'ora è la stessa (`_volumi` per caso, `:219`), fino a tre blocchi da 30 secondi l'uno per caso, e `molte` non entra nel tetto dei 90 secondi. Correzione: `_volumi` per ora (`fine`) invece che per caso (cinque entrate insieme: da 320 a circa 120 letture) e, oltre una quarantina di secondi nel giro, il resto al giro dopo.

**C517 — Medio. I prezzi d'uscita di un caso si scrivono una volta sola e possono perdersi.** `_archivia` toglie il caso dal file e poi scrive su Firebase (`:389-391`) senza guardare la risposta. Se in quel momento Firebase non risponde (o il bot si ferma in mezzo) su Firebase il caso resta «aperto» senza prezzi d'uscita, e nel file c'è solo il riassunto (provato). Sono i dati che servono al confronto dei 30 casi.
Correzione: tenere nel file i casi non ancora scritti e riprovare finché `set_rtdb` non torna True (in memoria torna None: trattarlo come scritto).

**Bassi.** C518: lo stop visto non si salva subito (`:341`); con la rete giù in quell'istante e il prezzo tornato sotto, lo stop si dimentica (provato; un `self.salva(st)`, già nella cura). C519: venduta orfana dopo un ordine non scritto e più di mezz'ora di fermo (`:281`); basta, prima di lasciare il caso, chiedere alla borsa se quell'ordine c'è. C520: dopo otto giorni senza lista tutte e quindici le monete sono «nuove» e partono insieme (provato; stesso codice della prova): meglio saltare il primo giro dopo un buco di più di un giorno, e contarlo.
C521: finché il gruppo non è completo (al massimo mezz'ora) lo stop della venduta non si guarda (provato con +50%). C522: dei casi saltati resta solo il numero, il nome è solo nel log: per il confronto a 30 casi serve anche il nome.

### Cosa regge
Riavvii in ogni punto degli ordini, uscite prima di tutto il resto, chiusura di una moneta tolta dal listino quando è in un caso solo, rinuncia pulita quando mancano i dati, conto che non rinasce se il suo file sparisce, conti e funding esatti, scelta a sorte ripetibile. Il rapporto della macchina dice i numeri giusti.

### Invarianti modificati
Nessun limite fisso cambiato. **Aggiunto** un conto finto in più nel giro di `main.py`, dopo gli ordini sotto il prezzo e prima di G1 con la tendenza. Nuovo legame: il bot legge a ogni giro un file che la sessione scrive ogni quattro ore (`research/notizie/archivio/tendenze.csv`): se la raccolta si ferma non si aprono casi nuovi, quelli aperti si chiudono lo stesso.

### Decisioni per Alessio
1. Il riavvio: il suo «riavvia il bot quando il revisore approva» vale **dopo** l'approvazione, che oggi non c'è ancora. Il riavvio carica anche `f5.py` di stamattina (già approvato), che tocca le decisioni dei due demo.
2. Nessun'altra: il sì al paper è registrato (`docs/decisioni_del_proprietario.md:538`).

### Domande aperte
1. Il riavvio va fatto entro le 23:30 UTC di stasera: alla prima accensione il conto parte dai giri che verranno, quindi le entrate lette prima dell'accensione non contano. Se si va oltre, si scrive da quale giro si comincia?
2. Con il tetto di 12 si saltano circa 14 casi su 100, scelti dall'affollamento e non a caso: il giudizio a 100 e a 300 casi si fa sul calcolo intero o sul conto? Le regole dicono il calcolo intero; va detto quando si legge la dashboard.

### La cura provata (differenza rispetto al file rivisto)
```
_nuovi_eventi, dopo st["ultimo_giro"] = ...:      self.salva(st)
_entra, rifiuto della venduta:                    print(f"[{self.NOME}] {s}: {demo.errore_breve(exc)}")
                                                  self._lascia(st, c, f"ordine rifiutato {demo.codice_d_errore(exc) or 'sotto i minimi'}")
_chiudi_quelli_da_chiudere, dopo lo stop:         self.salva(st)
_chiudi, primo rigo di except RuntimeError:
    altra = next((x for y in st["casi"].values() for x in y["gambe"] if x is not g and x["s"] == s and "fuori" not in x and x["q"] * g["q"] < 0 and abs(x["q"]) > abs(g["q"])), None)
    if demo.codice_d_errore(exc) in (-4164, -4140) and altra is not None and mark.get(s):
        altra["q"] = round(altra["q"] + g["q"], 10)
        g["fuori"], g["uscita"], g["compensata"] = mark[s], now, True
        g.pop("riprova", None)
        self.salva(st)
        return
```
Aggiungere un test per ognuno (le sonde A1, A2, A3, A4, A6 sono già scritte come test) e `compensata` fra le voci di `_mostra`.

---
## Seconda passata (31 dicembre 2026, 11:16 UTC)

### Riepilogo e verdetto
**APPROVE** per il commit e per il riavvio con l'ok di Alessio. I tre Alti e i tre Medi sono chiusi nel codice e provati; restano solo Bassi (C520 in parte, C521, C523).

### Oggetto
Non committato sopra `25f6b914` (da `daaea762` nessun commit tocca `bot/`, `firebase/` o gli interruttori delle crypto). `paper_tendenza.py` 3f0ff732, `main.py` 28b596d0, `state_snapshot.py` 198f5603, `test_paper_tendenza.py` f006911e (30 test).
Invariati: `hard_limits.py` 841f04e6, `borsa_finta.py` 021d95dc, `paper_rete.py` a554399f, `demo_binance.py` 29e9b700, `demo_binance_2.py` c4fa354c, `conto_vero.py` 87103879. Dashboard letta, non compilata. Sonde nuove: `sonde_e.py`, `sonde_f.py`, `sonde_g.py`.

### Problemi della prima passata
| Problema | Esito |
|---|---|
| C512 | chiuso: solo il codice nel nome, e segni vietati tolti in `_conta` (`:222`) |
| C513 | chiuso: salvato prima di segnare la lista letta (`:217-218`) |
| C514 | chiuso: compensazione (`:408-417`), scritta nello stesso salvataggio per le due gambe, quindi un riavvio non la lascia a metà |
| C515 | chiuso: con il file della ricerca mancante o con un errore di sintassi `TradingBot()` nasce, i due demo ci sono, `tendenza` è None (provato costruendolo davvero) |
| C516 | chiuso: una lettura per ora invece che per caso, e 40 secondi a giro. Con risposte da 7 secondi e sei entrate insieme il giro più lungo è 55 secondi (erano circa 325 con cinque); al peggio circa 80, perché una lettura partita al limite dura fino a 30-38 |
| C517 | chiuso: resta nel file finché Firebase non lo prende |
| C518, C519, C522 | chiusi (C519 per la venduta; per il gruppo resta C523) |
| C520 | in parte: solo sopra i sette giorni. Con un buco da uno a sette giorni entrano insieme tutte le monete arrivate nel frattempo, in ritardo di giorni (la prova dice +0,65% già dopo dodici ore). Basso |
| C521 | resta, accettato: mezz'ora al massimo |

### Le quattro domande
1. **Compensazione con più di due casi: regge.** Due panieri con la stessa moneta (6 e 6) e una vendita da 60 (posizione −48), poi moneta a −30%: sotto i minimi o sospesa, i tre casi si chiudono quando devono e la somma delle gambe è uguale alla posizione della borsa **a ogni giro** per 74 ore. Con l'altra già in chiusura (stop visto, ordine rifiutato): il primo caso si compensa, l'altra compra solo quello che resta, conto a zero.
2. **`da_scrivere` non cresce senza fine.** Una voce per caso, sostituita quando cambia; Firebase giù tre giorni: 12 voci, file da 20 kB, un solo tentativo in più a giro (si ferma al primo no), e al ritorno si svuota in un giro. Se una voce fosse rifiutata per sempre bloccherebbe le altre: con questi campi non può succedere (nomi fissi, numeri veri).
3. **Il tetto di 40 secondi non ferma nessun caso.** Quello che si è letto resta in memoria e a ogni giro almeno un blocco parte: sei casi pronti in otto giri con Binance lentissimo. Se non basta, a mezz'ora dall'ingresso il caso si salta e si conta.
4. **`_gia_fatto` con la borsa che non risponde**: l'errore interrompe il giro e il caso resta lì; provato con Binance giù mezz'ora, al ritorno la venduta si ritrova e si chiude come «incompleto». Mai una rinuncia per errore di rete.

### Problemi nuovi
**C523 — Basso. Una gamba del gruppo comprata, non scritta e seguita da più di mezz'ora di fermo resta nella borsa** (`:312-313` cerca solo la venduta). Dopo, ogni caso con la stessa moneta trova una posizione diversa dalla somma e non vende la sua gamba: l'orfana cresce (provato: da 6 a 12). La finestra è di millesimi di secondo e serve anche il fermo lungo.
Correzione, quando si ritocca il file: nello stesso punto cercare tutti i numeri da 0 a 15 (la venduta e i candidati) e aggiungere le gambe trovate.

### Checklist A–F
Come nella prima passata, con B («solo riduzione»), C (lista, scritture) ora **OK**. F: suite 3767 passati e 2 falliti in 240 s (`test_asticella_mazzo`, `test_vault`), per i file non committati delle prove 341 e 342: su una copia pulita con i soli file di questo commit **passano** (113 su 113 nel gruppo). Limiti fissi, dimensioni, avvio, rapporto della macchina: 102 passati. La suite della ricerca non è stata rilanciata (nessun file suo cambiato; 3146 alla prima passata).

### Invarianti modificati
Nessun limite. Il conto nuovo è importato dentro `TradingBot.__init__` e può mancare senza fermare il bot.

### Decisioni per Alessio
Nessuna nuova. Il riavvio carica anche `f5.py` di stamattina (già approvato), che tocca le decisioni dei due demo: l'ok deve valere anche per quello.

### Domande aperte
Nessuna: le due di prima hanno risposta (riavvio oggi prima delle 23:30 UTC; il giudizio è sul calcolo intero, scritto anche in dashboard).
