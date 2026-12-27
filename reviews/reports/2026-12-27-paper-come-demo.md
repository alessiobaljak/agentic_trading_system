# I conti paper che si comportano come il demo (27 dicembre 2026)

## Riepilogo e verdetto

**Seconda passata (in fondo): APPROVE** per il commit e il riavvio; C464-C474 chiusi, due Medi nuovi (C476, C477) e due Bassi (C478, C479).

**Prima passata: REQUEST CHANGES**: 0 Bloccanti, 2 Alti (C464, C465), 4 Medi (C466-C469), 6 Bassi (C470-C475). Da qui fino a «Seconda passata» il testo descrive il codice di prima delle correzioni.

Per gli ordini la modifica è sicura: nessuna strada porta a un ordine o a una richiesta firmata, e niente dei due demo e del conto vero viene
toccato. I due Alti riguardano la fedeltà, cioè quello che il proprietario ha chiesto: (1) dopo uno stop sul conto i conti finti sulla
macchina **non ripartono mai**, al contrario di quanto scritto e di quanto fa il secondo demo; (2) il funding pubblicato da Binance più di due
minuti dopo l'ora **si perde per sempre e in silenzio**, lo stesso difetto già trovato e corretto nei paper il 12 novembre. Sono due correzioni
di poche righe: la seconda passata può essere breve e guardare solo quelle.

**Cosa regge** (provato, non solo letto):
- 142 richieste in una giornata con stop compreso e le chiavi (finte) nell'ambiente: tutte `GET`, tutte su `demo-fapi`, nessuna firma, nessuna
  intestazione con la chiave (sonda P1);
- 56 percorsi di file dei nove conti: nessuno in comune con i 15 dei due demo e del conto vero (P1c); su Firebase solo `/paper_come_demo/...`,
  con l'eccezione del percorso nullo di C464 (P1b);
- 118 morti del processo, a ogni richiesta, prima e dopo il salvataggio: le posizioni finali sono sempre le stesse, mai un ordine doppio (P8);
- disco pieno per 90 minuti: nessun danno, alla fine le posizioni sono giuste (P9);
- le monete che il demo non può avere si saltano davvero allo stesso modo: il demo le salta da trenta giorni con «0 rifiutati», quindi per lo stato
  nell'elenco delle regole, che la borsa finta legge dallo stesso posto;
- le letture del mercato demo funzionano dalla macchina (`ops/results/0887`): 746 regole, 746 prezzi, 609 migliori prezzi, candele e funding, da 0,7
  a 1,1 secondi l'una;
- peso delle richieste: al massimo 226 al minuto su 2.400, in media 10 (simulazione con 746 monete e nove conti).

## Oggetto

- Branch `claude/brave-albattani-1b12fv`, non committato sopra `ed439f8` (all'inizio `f22baea`).
- Impronte (md5): `borsa_finta.py` 3d230728, `paper_come_demo.py` 56e880bd, `main.py` 653d9a90, `test_borsa_finta.py` c8185212, `.gitignore` 3a97754a.
- **Invariati** (controllato, stesse impronte della revisione del 25 dicembre): `demo_binance.py` 29e9b700, `demo_binance_2.py` c4fa354c,
  `conto_vero.py` 87103879, `hard_limits.py` 841f04e6; `bot/risk/` e `firebase/` senza differenze.
- Fuori dalla revisione: le modifiche alla dashboard, a `CLAUDE.md` e ai documenti arrivate durante il lavoro. Ho guardato solo un punto: le schede dei
  conti finti non mostrano i pulsanti dei demo veri (`SchedaStrategia.tsx:80-87`, solo per i due rami conosciuti).
- Invarianti coinvolti: separazione fra paper, demo e conto vero; ordine dei giri; ripartenza dopo lo stop.

## Risposte alle sette domande

**1. Può uscire un ordine vero o una richiesta firmata?** No. `ClienteFinto.chiedi` (`borsa_finta.py:182-205`) non chiama mai la rete; una richiesta non
prevista è un errore. La funzione di rete ereditata solleva (`:157-159`). `MercatoDemo` fa solo `GET` su cinque percorsi (`:49`, `:78`), senza
intestazioni (`:54-56`) e senza firma, e l'indirizzo passa da `demo_binance._url`. Le chiavi nell'ambiente non vengono lette: il controllo della chiave è
sostituito (`paper_come_demo.py:64-66`) e `cliente()` ha già il suo cliente. Resta una sola strada teorica, oggi non percorsa (C474).

**2. Toccano qualcosa dei demo o del conto vero?** No per file, rami, interruttori e comandi. Al telefono non arriva niente: l'avviso è una funzione vuota e
`scripts/monitor.py:57` guarda solo i due demo e il conto vero. Due sbavature: il percorso nullo su Firebase (C464) e il segno `telefono` falso
(C472). L'unica cosa condivisa è l'indirizzo della macchina verso `demo-fapi` (C467).

**3. Quanto possono rallentare il giro?**

| Caso | Tempo in più per giro | Peso |
|---|---|---|
| Normale, a riposo | 1-2 letture (1-2 s); a ogni ora circa 90 operazioni su Firebase | 10-20 al minuto |
| Lunedì 00:09, primo acquisto dei quattro conti di F5 (132 ordini) | meno di 7 s | sotto 95 |
| 01:09-01:23, il resto dopo l'ora | al massimo 15 s per gruppo | massimo 226 al minuto |
| Rete giù o attesa scaduta | 8-16 s, una prova sola al minuto | 1 richiesta |
| 429 con attesa di 10 s | 30 s fermi dentro il giro, poi almeno 60 s di pausa | 4 richieste |
| 418 | una richiesta, poi di nuovo **ogni ora** anche se il blocco dura giorni (C467) | — |
| 451 o errore 5xx | nove richieste a giro invece di una (C466) | — |
| Letture riuscite ma lente, 3 s | 75 s per il gruppo di F5 | — |
| Letture riuscite ma lente, 7 s | **33 minuti** per il gruppo di F5, 15 per ogni G1 (C468) | — |

Il conto vero (oggi spento) rigira fra un gruppo e l'altro, mai dentro un gruppo; i due demo girano una volta per giro: il ritardo è tutto loro.

**4. Fedeltà**: tabella più sotto. **5. Coerenza dello stato**: regge (P8, P9), con C471. **6. Minuto per minuto**: più sotto. **7. Crescita**: C473.

### Fedeltà: differenze fra la borsa finta e Binance

| Punto | Borsa finta | Conto demo di Binance | Quanto cambia i numeri |
|---|---|---|---|
| Ripartenza dopo lo stop | mai (C464) | il secondo demo riparte il lunedì dopo | **tutto, da quello stop in poi** |
| Funding pubblicato oltre 2 minuti dopo l'ora | perso (C465) | sempre accreditato | **fino a 0,27-0,40% del conto al giorno** (il funding del demo, `0885`) |
| Tassi del funding | archivio pubblico di `demo-fapi` | quelli applicati al conto | non si sa: il demo incassa 0,10% al giorno più dei tassi veri (A21) |
| Errore 4xx o 5xx in una lettura | ordine rifiutato fino alla decisione dopo (C466) | l'errore può toccare un ordine, non una lettura | una moneta; se dura quanto il giro, la settimana intera di F5 |
| Garanzia | il conto ha solo 1.000 USDT (C469) | circa 5.400 USDT con il capitale ridotto a 1.000 | con un ricambio del 70% 1 apertura su 14 in ritardo di un'ora, col 100% 7 su 20 |
| Sotto il 65% del capitale | morto (C469) | si riparte con un capitale nuovo | da quel momento in poi |
| Ordine a mercato oltre il primo livello | +0,05% al massimo, sempre eseguito per intero | libro sottile, esecuzioni parziali, rifiuto per prezzo lontano dal mark | sul demo a mercato va il 5% degli ordini: sotto 0,01% al giorno |
| Ordine limite | eseguito se superato in una candela o raggiunto a una lettura; mai a metà | coda del libro, esecuzioni a metà | 97-100% eseguiti nella simulazione, 95% sul demo (1.392 su 1.468) |
| Commissioni | 0,02% e 0,04% | le stesse, misurate il 12 novembre | nulla |
| Funding di un ordine eseguito fra l'ultima lettura e l'ora piena | non contato (la foto non lo vede) | contato | trascurabile (solo monete con funding ogni ora, alle 01:00) |
| Prezzi | memoria di 10 secondi | immediati | rumore senza segno |
| Moneta tolta dal listino | C470 | chiusa al prezzo di regolamento | raro sul demo (le monete tolte restano nell'elenco) |
| Codici d'errore, passi, minimi, «solo riduzione», leva, ora | uguali | uguali | nulla |

### Che cosa succede minuto per minuto

- **Domenica, primo giro dopo il riavvio**: ogni conto scrive l'avvio, mette in attesa i 1.000 USDT, legge il conto vuoto, scrive stato, giorno, diario, margine
  e lettura dell'ora: 135 operazioni su Firebase in quel giro (misurate; stima 10-25 secondi in più, una volta).
- **Da lì a mezzanotte, ogni minuto**: 1 lettura del mercato, una lettura e una scrittura su Firebase per conto. Stato «in attesa della decisione di lunedì 28
  dicembre». I file di domenica hanno la decisione del 21 (F5) e del 27 (G1), tutte e due sotto 20815: nessun ordine (simulazione grande e `test_partono_tutti...`).
- **00:05-00:09**: il paper di F5 decide; subito dopo F5 con la tendenza e i due tetti, il conto vero (spento), il secondo demo, poi i quattro conti finti di F5:
  archivio dei valori di domenica in `/fasi/`, capitale 1.000, ordini limite.
- **Circa 00:14-00:23**: G1, poi G1 con la tendenza, a metà, G11, G1 neutra: ogni conto finto subito dopo il suo paper e dopo il demo vero.
- **01:09-01:23**: ogni conto annulla ciò che resta e lo fa a mercato. **01:00, 04:00, 08:00**: i primi regolamenti
  del funding (monete a 1, 4 e 8 ore).
- Se il riavvio slitta a dopo il lunedì mattina, i conti di F5 comprano subito la decisione di lunedì ai prezzi di quel momento: non partono più tutti alla
  stessa ora. Il controllo della data non lo impedisce (`paper_come_demo.py:69`).

## Checklist A–F

**A. Limiti fissi e interruttori**
- Limiti fissi invariati: OK (`hard_limits.py` 841f04e6).
- Nessun limite critico spostato: OK. I limiti di peso dei conti finti stanno nel codice (`paper_come_demo.py:35-45`); 160% per le due versioni senza tetto è più
  largo dei demo ma vale solo per soldi finti.
- Parametri della dashboard: NON APPLICABILE.
- Limiti del demo come costanti: OK, invariati.
- Pulsante che chiude tutto: OK per demo e conto vero (invariati). Conti finti: solo a file, come dichiarato.

**B. Ordini**
- Arrotondamenti e minimi letti dalle regole: OK (`borsa_finta.py:282-310`; confronto con il secondo demo in `test_gli_stessi_ordini...`).
- Identificativo riusato: OK (P8). Solo riduzione: OK (`:290-295`, `:373-378`). Leva e margine espliciti: OK. Prezzo dello stop: mark del demo, come il demo: OK.
- Protezione delle strategie a portafoglio: lo stop c'è e chiude; **la ripartenza no**: PROBLEMA (C464).

**C. Stato e resilienza**
- Ricostruzione dopo un riavvio: OK (P8). Flussi in tempo reale: NON APPLICABILE. Candele chiuse: OK (`:124`).
- Limiti di frequenza: PROBLEMA (C467); errori HTTP: PROBLEMA (C466); durata del giro: PROBLEMA (C468).
- Firebase che fallisce non blocca: OK, ma lo stesso filo fa più operazioni (C473).

**D. Separazione**: OK (domande 1 e 2; C474 come rinforzo).

**E. Segreti**: OK, nessuna chiave in codice, file, log o Firebase. Chiavi di Binance e regole pubblicate: da confermare con Alessio, come prima.

**F. Test**: eseguiti. `python3 -m pytest tests/` in due parti: 1.526 + 1.986 = **3.512 passati**, 0 falliti. `research/src/tests` in tre parti: 1.140 passati e 3
saltati, 345 passati, 1.661 passati e 6 saltati: **3.146 passati**, 0 falliti. PROBLEMA di copertura: il test dello stop non controlla la
ripartenza, e il Firebase finto dei test risponde diversamente da quello vero (C464).

## Problemi

### C464 — Alto — Dopo uno stop i conti finti non ripartono mai
`paper_come_demo.py:52` mette `COMANDO_RIPARTI = None`. Nella ripartenza da sola il codice ereditato consuma il comando con
`self.fb.set_rtdb(self.COMANDO_RIPARTI, False)` (`demo_binance.py:1707`), cioè scrive al percorso `None`. La libreria di Firebase fissata nel repo
(`firebase-admin` 6.5.0, `db.py:72-75`) solleva `ValueError` se il percorso non è un testo; `FirebaseClient.set_rtdb` lo prende e torna `False`
(`firebase_client.py:675-679`); `_riparti` legge «comando non consumato» e non riparte. Si ripete ogni minuto, per sempre.
- **Prova** (P14): stesso scenario, valore 899 dopo lo stop, sopra il pavimento. Con il Firebase dei test riparte; con uno che risponde come quello vero, cinque
  giri dopo il lunedì è ancora fermo, con cinque scritture a percorso nullo. Con i nomi dei comandi veri (P14b) riparte.
- **Perché i test non lo vedono**: `_InMemoryStore.set_rtdb` torna `None`, che non è `False`; e `test_lo_stop_chiude_tutto_e_il_conto_riparte_da_solo`, nonostante il
  nome, controlla solo il fermo.
- **Scenario**: a esposizione 300% uno stop a −35% è atteso (due in due anni per G1 con la tendenza nella prova 275). Da quel giorno il conto finto resta vuoto, il secondo
  demo riparte, e il confronto fra strategie è falsato. Su Firebase c'è scritto «riparte da solo», al telefono non arriva niente. In più ogni minuto il log dice
  «RTDB irraggiungibile» e il bot segna Firebase come guasto fino alla lettura dopo.
- **Fortuna, non progetto**: `reference('')` in quella libreria è la radice del database. Con un percorso vuoto invece che nullo, quella scrittura avrebbe messo `false`
  al posto di **tutto** il database.
- **Correzione**: in `PaperComeDemo`, `def _riparti(self, st): return self._riparti_da_solo` (nessun comando da consumare; il «riparti» da file passa già da un'altra
  strada). Provata in R1: riparte, nessun percorso nullo. Test con un Firebase finto che torna `False` per un percorso non valido e che controlla gli ordini del lunedì
  dopo. Consigliato a parte: `FirebaseClient.set_rtdb` rifiuta un percorso nullo, vuoto o «/».

### C465 — Alto — Il funding pubblicato oltre due minuti dopo l'ora si perde, in silenzio
`borsa_finta.py:51` e `:238-259`: i tassi si leggono una volta sola, alla prima richiesta dopo ora + 2 minuti; poi la foto si butta e `funding_fino` avanza. Una moneta non ancora
pubblicata non viene più riletta. Il commento dice che «l'archivio arriva qualche secondo dopo», ma il repo dice il contrario: `f5.py:70-74` («Binance pubblica il
regolamento di ogni moneta anche minuti dopo l'ora») e il diario del 12 novembre («il funding del paper si perdeva»). È lo stesso difetto già corretto nei paper.
- **Prova** (P2, Q2, Q1): tasso pubblicato dopo 0 o 1 minuto, contato; dopo 3 o 10 minuti, **zero, anche tre ore dopo**. Con metà delle monete in ritardo di 4 minuti si
  conta metà del funding. Nessuna riga nel log, nessun allarme.
- **Quanto vale**: G1 e F5 vivono di funding; il demo ne incassa 0,27-0,40% del conto al giorno (`ops/results/0885`). Il caso peggiore è perderlo tutto. Il ritardo vero
  su `demo-fapi` non è misurato (domanda aperta 1), ma l'errore sarebbe invisibile e sempre nella stessa direzione.
- **Correzione**: come `f5.py`, tenere il punto letto moneta per moneta, oppure più semplice: tenere le foto delle ultime 2-3 ore e rileggere il periodo a ogni ora o
  ogni 10 minuti, contando ogni coppia (ora, moneta) una volta sola. Più una riga nel log quando alle 00:00, 08:00 o 16:00 con posizioni aperte arrivano zero righe.
  Test con una moneta pubblicata dopo 10 minuti.

### C466 — Medio — Un errore HTTP in una lettura diventa il rifiuto dell'ordine
`borsa_finta.py:88-96` trasforma in guasto di rete solo 429, 418 e gli errori di `requests`. Un 451, 403 o 5xx esce da `ClienteDemo.chiedi` come `RuntimeError`
(`demo_binance.py:658-659`), e il ribilancio lo legge come ordine rifiutato (`:1940-1973`). Prova P4: 503 (o 451) sul miglior prezzo mentre F5 compra, poi tutto torna normale: **nessuna
posizione per l'intera settimana**, decisione segnata come eseguita. Con un 503 solo (R3) si perde una moneta. Contraddice il commento di `:90`. In più senza la pausa ogni conto riprova
(9 richieste a giro, Q5). Correzione: prendere anche `RuntimeError` in `_leggi` e trattarlo come guasto con la pausa (R2: le posizioni tornano giuste).

### C467 — Medio — Durante un blocco dell'indirizzo i conti finti richiedono ogni ora
`borsa_finta.py:92` taglia l'attesa a un'ora anche per il 418. La regola del progetto è l'opposto (`demo_binance.py:135-136`, problema 44: «chi riprova durante il blocco lo allunga, da 2
minuti fino a 3 giorni») e i due demo aspettano tutto il blocco. L'indirizzo è lo stesso: con un blocco di 3 giorni partono 24 richieste in un giorno (P3), e a rimetterci sono stop e
pulsante dei due demo. Inoltre ognuno scopre il limite da solo. Correzione: nessun tetto per il 418; meglio ancora, i conti finti non leggono finché uno dei due demo ha
`_protezioni_ferme_fino` nel futuro per un limite di Binance.

### C468 — Medio — Nessun tetto di tempo per il giro dei conti finti
`paper_come_demo.py:91-96` e `main.py:2639`. Una lettura fallita mette in pausa, una **lenta ma riuscita** no; sopra i 5 secondi la memoria di 10 secondi non serve più e ogni ordine rilegge
prezzi e libro. Simulazione: a 3 secondi il gruppo di F5 dura 75 secondi, a 7 secondi **33 minuti** (lunedì 00:09), e tutto il giro oltre un'ora e mezza. In quel tempo i due demo non hanno
stop né pulsante, e la guardia direbbe «bot fermo» dopo 10 minuti (`scripts/guardia.py:26`). Oggi sono soldi finti; **va chiuso prima di accendere il conto vero**. Correzione: un tetto
per giro (per esempio 20 secondi: chi non ha girato gira al giro dopo), una lettura oltre 3 secondi vale come guasto, e `_fra_un_giro_e_l_altro()` anche fra un conto finto e l'altro.

### C469 — Medio — Il conto finto ha 1.000 USDT, i demo circa 5.400 con il capitale ridotto a 1.000
`borsa_finta.py:44`. Due effetti: (a) con molto ricambio alcune aperture sono rifiutate per garanzia insufficiente e rifatte a mercato un'ora dopo, sul demo mai (P12); (b) sotto i 650 USDT il conto è
morto: la ripartenza è rifiutata (giusto), ma anche un capitale nuovo nel file è rifiutato perché «sopra il valore vero» (P10), e il file del capitale è uno per tutti e nove. Si uscirebbe
solo cancellando i file a mano. Correzione più fedele al demo: saldo iniziale 5.000, capitale ridotto 1.000. Se si preferisce il conto da 1.000 (più simile al futuro conto vero), scriverlo fra le
differenze e dare un modo di ripartire conto per conto.

### Bassi
- **C470** — Moneta sparita dal listino: senza prezzo mark la posizione vale il prezzo d'ingresso (`:212`; P5: da 1.150 a 1.000 USDT in un colpo), non si chiude più (-1121) e «chiudi tutto» non svuota mai il
  conto; se sparisce nell'ora degli ordini limite, l'errore delle candele blocca quel conto per sempre (P5b). Raro: sul demo le monete tolte restano nell'elenco (746 regole, 609 con un libro).
  Correzione: chiudere all'ultimo prezzo mark noto; un errore sulle candele vale «non eseguito».
- **C471** — Se il file della borsa sparisce e quello del conto resta, nasce un conto nuovo da 1.000 USDT senza avviso (`:169-172`, P9). Correzione: errore se l'altro file ha `acceso_dal`.
- **C472** — Gli allarmi portano il segno `telefono` anche se nessun messaggio è partito (`paper_come_demo.py:62` torna `None`, `demo_binance.py:836` lo legge come riuscito; P6). Basta `lambda _t: False`.
- **C473** — Sprechi: `limit` 1500 nelle candele pesa 10 invece di 1 (`:127`: bastano i minuti chiesti); la memoria si svuota solo a 2.000 voci, circa 80 KB l'una, cioè circa 160 MB in un mese (`:98`); `funding_fino`
  cambia a ogni richiesta, quindi ogni lettura riscrive il file (`:203`, `:259`: 270 scritture in 30 minuti a riposo, 513 MB in 56 ore); fino a lunedì una scrittura e una lettura su Firebase al minuto per conto
  (7.155 e 6.714 da domenica alle 16). Da lunedì circa 1.950 scritture e 220 letture al giorno e 0,43 MB al giorno di letture dell'ora, mai cancellate (circa 155 MB l'anno).
- **C474** — `cliente()` ereditato (`demo_binance_2.py:131-138`) costruirebbe un cliente vero con le chiavi del secondo demo se `_cliente` fosse vuoto. Oggi non può succedere; con una riga che torna solo `self._cliente` non potrà mai.
- **C475** — Ordini a mercato ottimisti con un libro sottile (Q7: mille volte la quantità esposta costa 0,05%). Da misurare nel confronto con i due demo.

## Invarianti modificati
- **Nuovo**: nove conti finti nel giro del bot, senza ordini né chiavi; sorgente dei prezzi `demo-fapi`, stesso indirizzo di rete dei due demo.
- **Cambiato**: l'ordine dei giri. Dopo il secondo demo girano i quattro conti finti di F5, dopo il demo di G1 quello di G1, e uno dopo ogni paper che segue (`main.py`, sei chiamate). I demo veri girano sempre prima della loro copia.
- Limiti fissi, protezioni e ordini dei demo e del conto vero: invariati.

## Decisioni per Alessio
1. Saldo dei conti finti: 5.000 USDT con capitale ridotto a 1.000, identico al demo (consigliato, è quello che ha chiesto), oppure 1.000 veri, più simile al futuro conto vero (C469).
2. Riavvio di domenica: solo dopo le correzioni di C464 e C465 e una seconda passata. Se non si fa in tempo, è meglio partire alla decisione del lunedì dopo che a metà settimana.
3. Quale limite di differenza fra la copia e i due demo veri rende la copia «fedele»: va scritto prima di guardare i numeri (proposta: scarto medio entro 0,1% al giorno su 20 giorni, funding a parte).

## Domande aperte
1. Dopo quanti minuti `demo-fapi` pubblica il tasso di ogni moneta? Si misura dalla macchina con una lettura a ora + 1, + 3, + 10 minuti.
2. I tassi dell'archivio pubblico di `demo-fapi` sono quelli che il conto demo paga davvero? Se no, la copia non riproduce lo 0,10% al giorno in più della voce A21. Si vede confrontando i `FUNDING_FEE` del demo con la copia nei primi giorni.
3. Il conto vero approva la versione su tutti i file caricati (`conto_vero.py:249`): da questo riavvio ci sono anche i due file nuovi. L'approvazione finale va data dopo le correzioni.

## Sonde
In `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/paper_come_demo/`: `sonde_a.py` (P1-P6, P10), `sonde_b.py` (P8, P9, P12-P14), `sonde_c.py` (Q1-Q7), `sonde_d.py` (R1-R3, le
correzioni provate), `grande.py` (simulazione; `LENTO` = secondi per lettura). La libreria di Firebase letta senza eseguirla è in `../fb650/`. Dal mio ambiente `demo-fapi` risponde 451: le letture vere sono solo quelle della risposta 0887.

---

# Seconda passata (27 dicembre, mattina): solo le correzioni

## Riepilogo e verdetto
**APPROVE** per il commit e per il riavvio di oggi: 0 Bloccanti, 0 Alti. Due Medi nuovi, nati dalle correzioni (C476, C477): non fermano il commit, ma C476 è una riga sola e
conviene metterla prima del riavvio, perché il suo momento delicato è proprio lunedì alle 00:09. Il riavvio resta da approvare da Alessio.

## Oggetto
Non committato sopra `ed439f8`. Impronte (md5): `borsa_finta.py` d2e43a3d, `paper_come_demo.py` 2fd25b1e, `firebase_client.py` ad29230c, `test_borsa_finta.py` f449b64a; `main.py` 653d9a90 come nella prima passata.
Invariati: `demo_binance.py` 29e9b700, `demo_binance_2.py` c4fa354c, `conto_vero.py` 87103879, `hard_limits.py` 841f04e6. Test: **3.527 passati** (1.526 + 2.001), 0 falliti. I test della ricerca non
sono stati rilanciati in questa passata (3.146 passati nella prima; `research/src` non è cambiato).

## Le correzioni, una per una
| Problema | Esito | Prova |
|---|---|---|
| C464 ripartenza | **Chiuso**. Con un Firebase che risponde come quello vero riparte e compra il lunedì dopo; nessun percorso nullo | P14, test nuovo |
| `set_rtdb` con percorso vuoto | **OK**. Rifiuta nullo, vuoto, «/» prima di toccare anche lo specchio in memoria; nessuna chiamata nel repo passa un percorso vuoto o la radice, le cancellazioni (`None` come valore) restano uguali | ricerca su `bot`, `scripts`, `ops`, `backtesting`; suite |
| C465 funding in ritardo | **Chiuso**. Ritardi di 0, 1, 3, 10 minuti e monete sfasate: contato tutto, una volta sola | P2, Q2, E4 |
| C466 errori HTTP | **Chiuso**. 451 e 503 a metà ribilancio: posizioni giuste dopo 30 minuti; una richiesta a giro invece di nove | P4, Q5 |
| C467 blocco 418 | **Chiuso**. Blocco di 3 giorni: una richiesta in 24 ore (prima 24) | P3, Q3 |
| C468 tetto di tempo | **Chiuso**. A 7 secondi per lettura il gruppo più lungo dura 91 secondi (prima 2.009) e i conti arrivano lo stesso alle posizioni volute | simulazione grande |
| C469 saldo 5.000 | **Chiuso**. Nessuna apertura rifiutata per garanzia nemmeno col ricambio intero; sotto il pavimento riparte con il capitale suo e il file «riparti» | P10, P12 |
| C470 moneta sparita | **Chiuso**. Posizione chiusa, «chiudi tutto» svuota, il ribilancio non resta aperto | P5, P5b |
| C471 file sparito | **Chiuso** nel suo caso, ma vedi C476 | P9 |
| C472 segno `telefono` | **Chiuso** | P6 |
| C473 sprechi | **Chiuso**. Zero scritture della borsa a riposo (prima 270 in 30 minuti); domenica 468 scritture su Firebase invece di 7.155 | Q6, simulazione |
| C474 `cliente()` | **Chiuso** | test nuovo |
| C475 libro sottile | Aperto, dichiarato | — |

Con la connessione unica ho rifatto anche la prova delle firme (F1): 377 richieste, tutte `GET`, nessuna firma né intestazione con la chiave.

## Le tre domande del brief
- **Tetto di 90 secondi alle 01:10**: non scatta. Con 160 ordini tutti ancora in attesa nei quattro conti di F5 il giro più lungo dura 13 secondi a 0,3 s per lettura e 32 a 0,7 (E3): i quattro conti hanno le stesse
  monete e si dividono le candele. Nella simulazione normale 16 secondi al massimo. Se scattasse, i conti dopo si fermano nelle protezioni e riprovano un minuto dopo; solo quello in corso aspetta 30 minuti, senza perdere gli ordini già controllati.
- **Foto del funding e ordini a cavallo dell'ora**: un limite eseguito alle 00:30 ma visto solo dalle candele alle 01:10 non è nella foto dell'01:00 (E6). Conta solo per le monete con funding ogni ora, un'ora per ribilancio: trascurabile (C479).
- **Recupero dopo un fermo lungo**: 80 ore ferme, 73 regolamenti contati una volta sola (il tetto è 72 ore più quella in corso, E4). Con nove conti e letture da 0,3-0,7 secondi si fa in un giro, 35-66 secondi. Con letture da 1,5 secondi in su **non finisce mai** (C477).

## Problemi nuovi
### C476 — Medio — Un riavvio fra l'accensione e il primo ordine blocca il conto per sempre
Da C473 il file della borsa si scrive solo se il conto cambia (`borsa_finta.py:224`), quindi un conto nuovo non viene scritto alla nascita: il primo salvataggio è alla prima richiesta di margine. Ma `acceso_dal` è già nello stato
da `parti_da_zero` (`demo_binance_2.py:211-216`). Se il processo muore in mezzo, al riavvio C471 (`:188-189`) vede «ha già comprato» e nessun file: errore a ogni giro, per sempre. Prova E1: 19 punti di morte su 118. Prova E2: succede anche se la rete
cade proprio in quel momento (30 minuti di attesa con il conto solo in memoria) e il bot viene riavviato in quei 30 minuti. La finestra è di pochi secondi per conto, lunedì alle 00:09-00:23; si esce solo cancellando a mano `data/paper_come_demo/<nome>.json`, e al
telefono non arriva niente. Correzione, provata (F3: 0 blocchi su 118): `self._salva()` quando il conto nasce, nell'ultimo ramo di `_carica`.

### C477 — Medio — Una lettura del funding che non riesce ferma tutto il conto
`_funding` gira prima di ogni richiesta (`:219`) e un suo errore annulla la richiesta e il funding già contato (`:221-223`).
- **Solo `fundingRate` non si legge** (per esempio un 403 o un limite suo): nove conti fermi finché dura, compreso lo stop. E5: dopo un −50% lo stop non era scattato tre ore dopo.
- **Fermo lungo con letture lente**: servono 73 letture di fila entro i 90 secondi di C468. A 1,5 s per lettura non ci si arriva, si riparte ogni volta da capo: dopo 5 ore ancora fermo (F2). Con 0,7-1,1 secondi, i tempi misurati, il fermo che lo provoca è oltre le 80 ore.
Correzione, provata (sonda G): (a) un errore di `funding_dell_ora` non esce da `_funding`, si segna «riprova fra 5 minuti» e si va avanti; (b) il funding contato si salva prima di fare la richiesta, così resta anche se quella fallisce. Con le due insieme lo stop scatta e il
recupero finisce (36 minuti a 1,5 s, 85 a 3 s). Può andare nel backlog, da fare prima di usare questi numeri per scegliere la strategia dei soldi veri.

### Bassi
- **C478** — La connessione unica non ha ritentativi (`:57-66`, E8): se il server la chiude mentre è ferma, quella lettura fallisce e tutti si fermano un minuto (30 se era a metà ribilancio). Basta montare un `HTTPAdapter(max_retries=1)`: sono solo letture.
- **C479** — Piccole cose da sapere: la prima lettura dell'ora di lunedì (`ore/2026-12-28/00`) dice 5.000 e quella dopo 1.000 (E9), da non prendere per una perdita dell'80%; togliere il file `ops/paper_come_demo_<nome>_capitale` rimette in attesa i 1.000 di tutti e alla decisione
  dopo il conto riparte da zero (E7); la moneta sparita si chiude al prezzo dell'ultima ora piena, non dell'ultimo minuto; il funding degli ordini a cavallo dell'ora (sopra); sopra i 5 secondi per lettura la memoria di 10 secondi scade prima di servire, perché l'ora segnata è quella di partenza (`:119`).

## Il riavvio di oggi pomeriggio
A posto, con questi tempi:
1. Prima del commit: la riga di C476. Il riavvio va finito entro le 23:30 UTC; **mai fra le 00:00 e le 01:30 UTC** di lunedì (C476 e ribilanci in corso).
2. Primo giro: circa 126 operazioni su Firebase (stima 10-25 secondi in più, una volta). Poi, ogni minuto, una lettura del mercato e nove letture di Firebase; ogni ora la valutazione.
3. Nel log nove righe `[paper_come_demo/<nome>] avvio`. Nello stato, fino a lunedì: equity 5.000, capitale in attesa 1.000, nessun ordine. Con la decisione di lunedì ogni conto archivia questi valori e riparte da 1.000.
4. Lunedì 00:09 i quattro conti di F5, 00:14-00:23 quelli di G1; 01:09-01:23 il resto a mercato (16 secondi al massimo per gruppo).
5. Da guardare lunedì mattina: nove conti `acceso` con `conto_ridotto` 1.000, nessun `errore`, e le righe «nessun tasso di funding letto» (non devono esserci dopo le 10:40 UTC, cioè 160 minuti dopo le 08:00).

## Invarianti modificati
`FirebaseClient.set_rtdb` rifiuta un percorso nullo, vuoto o radice (**rafforzato**, vale per tutto il bot, compresi i demo e il conto vero). Nient'altro oltre alla prima passata.

## Decisioni per Alessio e domande aperte
Decisione 1 della prima passata: chiusa (5.000 con capitale 1.000, identico ai demo). Decisione 2: serve il suo sì al riavvio. Decisione 3 (quale scarto vale «copia fedele», scritto prima di guardare i numeri) e le tre domande aperte della prima passata restano.

Sonde nuove nella stessa cartella: `sonde_e.py` (E1-E9), `sonde_f.py` (F1-F3), `sonde_g.py` (correzione di C477), `grande2_0.8.txt`, `grande2_7.txt`.
