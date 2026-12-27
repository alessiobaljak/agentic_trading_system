# Tre strategie nuove nel paper: F5 con la tendenza solo sulle comprate, ordini d'acquisto molto sotto il prezzo (27 dicembre 2026)

## Riepilogo e verdetto

**Seconda passata (in fondo): APPROVE** per il commit e il riavvio; C480, C481, C483-C489 chiusi, C482 in parte; un Medio nuovo (C490) e due Bassi (C491, C492).

**Prima passata: REQUEST CHANGES**: 0 Bloccanti, 1 Alto (C480), 4 Medi (C481-C484), 5 Bassi (C485-C489). Da qui fino a «Seconda passata» il testo descrive il codice di prima delle correzioni.

Per i soldi e per i conti che ci sono la modifica è sicura: nessun ordine può uscire, il secondo demo, il conto vero e i paper di oggi prendono le stesse identiche decisioni.
La parte di F5 con la tendenza solo sulle comprate si può mettere anche da sola.

Quello che non va è tutto in `bot/portafoglio/paper_rete.py`: il conto non confronta mai quello che crede di avere con quello che la borsa finta ha davvero. Se il giro si
interrompe mentre mette gli ordini, quegli ordini restano nel libro per sempre, vengono comprati nel crollo dopo e **non si vendono mai, senza nessun avviso**. È raro (numeri
sotto), ma quando succede i numeri del conto sono falsi da lì in poi e nessuno se ne accorge: per un conto che serve solo a misurare è l'errore che conta. Gli altri quattro
punti pesano soprattutto nelle ore di crollo: per la versione da 4 ore, 63 ore in quattro anni fanno l'81% del guadagno. La correzione è piccola e la seconda passata può essere breve.

**Cosa regge** (provato, non solo letto; sonde R1-R14):
- filtro della tendenza: 15.000 decisioni a caso, prima e dopo, identiche per le cinque strategie di oggi (R1);
- richieste: solo `GET`, solo `fapi.binance.com`, cinque percorsi pubblici, nessuna firma, nessuna intestazione con la chiave; ordine, conto, leva e ora sono rifiutati prima di partire (R3, R9);
- fedeltà alla prova: stessi prezzi dati al codice del paper e alla funzione dell'ombra, 543 acquisti dell'ombra e 546 del paper, 539 in comune; prezzo d'acquisto uguale al passo (R6);
- 380 morti del processo, prima e dopo ogni salvataggio: mai una vendita doppia, mai un acquisto contato due volte, il saldo cambia solo negli scenari di C480 (R2);
- crollo con 100 acquisti in un minuto: garanzia sufficiente, zero rifiuti; liquidazione che svuota il conto senza portare il saldo sotto zero (R7);
- un conto rotto non ferma l'altro né il giro del bot; un file illeggibile è un errore, non un conto nuovo.

## Oggetto

- Branch `claude/brave-albattani-1b12fv`, non committato sopra `1e45820`.
- Impronte (md5): `paper_rete.py` 2037cf8f (nuovo), `f5.py` ff15e686, `borsa_finta.py` b8db2ed8, `paper_come_demo.py` 0f98dc95, `main.py` 9089196d, `state_snapshot.py` 373afb84,
  `test_paper_rete.py` a72e85ba (nuovo), `.gitignore` 9fd3652b.
- **Invariati**: `demo_binance.py` 29e9b700, `demo_binance_2.py` c4fa354c, `conto_vero.py` 87103879, `hard_limits.py` 841f04e6; `bot/risk/` e `firebase/` senza differenze.
- Dashboard: guardata solo per i comandi. I pulsanti escono solo per i due demo veri (`SchedaStrategia.tsx:81`): per i conti nuovi nessuno.
- Invarianti coinvolti: separazione fra paper, demo e conto vero; ordine dei giri; chi usa l'indirizzo della macchina verso `fapi.binance.com`.

## Risposte alle sette domande

**1. Il cambio di `filtro_tendenza` tocca gli altri?** No. Ho fatto girare `f5.py` di prima e di adesso sugli stessi 3.000 casi (da 2 a 44 monete, lati squilibrati o vuoti, giorni mancanti):
G1 con la tendenza, G1 con la tendenza a metà, F5 con la tendenza, con il tetto al 30% e al 50% danno 15.000 decisioni identiche, pesi, ordine delle monete e riassunto compresi. Il secondo demo e il
conto vero leggono `data/paper_f5tb.json`, scritto dalla classe che non cambia. La strategia nuova ha il lato comprato di quella al 50% e il lato venduto di F5 con il tetto (uguali in 3.000
casi su 3.000), e nessuna moneta passa il 50% del capitale. File, ramo e interruttore sono suoi.

**2. Che cosa esce verso `fapi`, e può fermare gli altri?** Solo letture pubbliche (sopra). Il peso (100 monete, 522 contratti, una giornata simulata):

| Quando | Peso al minuto (il tetto di Binance è 2.400) |
|---|---|
| Giro normale | 15-30 |
| Cambio d'ora | 316, 288 richieste in un giro |
| Avvio, primo minuto | 521 |
| Media | 34-37 al minuto, 2.000-2.250 l'ora |

Alle 00:00 il cambio d'ora cade intorno alle 00:00:30, **prima** degli scaricamenti dei paper (dalle 00:05, circa 120-150 al minuto): non si sommano. Al primo avvio possono sovrapporsi: circa 700 al
minuto. Quindi un 429 per colpa di questo codice, da solo, non è atteso. Ma **se arriva, il codice insiste** (C481): 385 richieste in 93 secondi dopo il primo rifiuto, o 100 richieste a un indirizzo già
bloccato. Un blocco vale per tutta la macchina: i paper di F5 e G1 non leggerebbero i dati, quindi il primo demo non avrebbe la decisione di G1, e domani il conto vero non potrebbe né chiudere né proteggersi.
Il funding ha un limite a parte (500 richieste in 5 minuti): gli ordini in attesa ne usano circa 7 l'ora; la F5 nuova ne aggiunge una per posizione ogni ora (circa 50, stima).

**3. Quanto rallenta il giro?**

| Caso | Tempo in più |
|---|---|
| Giro normale | 0,3-0,6 s |
| Cambio d'ora, 0,15 / 0,3 s a risposta | 8 / 15 s |
| Avvio con 100 monete da caricare | due giri da 3-4 s |
| F5 nuova: valutazione ogni ora | circa 20 s (stima: 50 richieste da 0,4 s, come i paper di oggi) |
| F5 nuova: prova a secco dopo il riavvio | 4-5 minuti, una volta |
| 429 senza attesa scritta / con 5 s | **93 / 189 s** |
| La prima risposta arriva, le altre scadono | **211 s** |
| Risposte buone ma lente, 3 / 7 s l'una | **201 / 374 s**, a ogni ora |

Sì, il tetto serve anche per `molte` (C482): quello dei 90 secondi non la vede.

**4. Fedeltà alla prova 305.** Il livello, lo scarto e il passaggio dello 0,1% sono quelli della prova. Con prezzi inventati e crolli messi apposta (40 monete, 3 giorni, 2 semi):

| | OA-B (4 ore) | OA-C (24 ore) |
|---|---|---|
| Acquisti ombra / paper / in comune | 327 / 330 / 323 | 216 / 216 / 216 |
| Prezzo d'acquisto, scarto massimo | 0,0002% | 0,0002% |
| Netto medio sui comuni, ombra e paper | −0,193% e −0,160%; +1,886% e +1,912% | −4,981% e −4,948%; −5,802% e −5,769% |
| Venduta più tardi, mediana e massimo | 0,1-0,2 minuti; 48 (C487) | 0,2-0,3 minuti; 15 |

(I rendimenti sono di prezzi inventati: conta solo la differenza, circa +0,03% a operazione.) Le differenze, dalla più grande:

| Regola | Paper | Quanto cambia |
|---|---|---|
| Monete ordinabili | con 1.000 USDT ne restano fuori **sei**, non solo il Bitcoin (C488) | 7,0% degli acquisti e 5,3% del guadagno di OA-B; 7,2% e 5,0% di OA-C |
| Commissione | 0,04% a mercato e miglior compratore vero, contro 0,05% più 0,02% | circa +0,03% a operazione |
| Ora di validità | l'ordine entra 15-55 s dopo l'ora ed esce al cambio d'ora dopo | da 0 a 6 acquisti diversi su 101-193 |
| Acquisto senza lo 0,1% | se a un giro il miglior venditore è già al livello, è comprato | giusto: un ordine vero sarebbe servito |
| Lunedì, ora 00 | monete della settimana prima | 0,3% degli acquisti di OA-B, 1,5% di OA-C (solo le monete cambiate) |
| 2% del conto | sul valore con le posizioni aperte, come la prova (l'ombra usa il conto incassato) | nessuna rispetto alla prova |
| Monete occupate, uscita H ore dopo l'acquisto, funding | uguali o più precisi | trascurabile |

**5. I due file e il riavvio.** Tabella delle interruzioni (R2, R4, R8):

| Punto dell'interruzione | Esito |
|---|---|
| Mentre toglie gli ordini vecchi | si riprende bene |
| **Mentre mette gli ordini nuovi** | **ordini orfani per sempre (C480)**: 68 scenari su 380, tutti qui |
| Fra l'acquisto della borsa e lo stato | si ritrova al giro dopo; se la macchina resta giù più di due ore può bloccarsi per sempre (C484) |
| Fra la vendita della borsa e lo stato | nessuna vendita doppia: Binance finto la rifiuta; nel diario manca il prezzo di vendita (C486) |
| Posizione nella borsa ma non nello stato | nessuno la cerca: resta per sempre (C480) |

**6. Un crollo vero** (100 monete, −6% ogni mezzo minuto). Fino a −40%: 100 acquisti in ogni conto, zero rifiuti, valore al fondo 298 e 271 USDT su 1.000; con il prezzo che risale a −20% i conti tornano a 719 e 674,
in linea con quanto dice la prova (discese fino a −50% e oltre). A −60%: liquidazione, conto a 0 e 20 USDT, poi più niente: la dashboard continua a dire «acceso» (C486). L'uscita di 100 posizioni insieme è
corretta e dura 10,6 secondi con 0,1 secondi per scrittura su Firebase (C489).

**7. Il giro di mezzanotte.** Per il conto vero e il secondo demo niente: girano prima di tutto il codice nuovo. Per il primo demo (G1): il lunedì la F5 nuova e il suo conto girano fra il secondo demo e il
paper di G1, quindi gli ordini di G1 partono circa 25-40 secondi più tardi (i paper con la tendenza ci mettono 24-35 secondi: `ops/results/0889`); gli altri giorni niente. Il cambio d'ora degli ordini in attesa sta dopo
il primo demo. Resta il caso lento: se alle 00:00:30 il mercato risponde piano, i 200-370 secondi di C482 spostano tutto quello che viene dopo.

## Checklist A-F

**A. Limiti fissi**: valori invariati, OK. Nessun limite spostato, OK. Parametri della dashboard: non applicabile. Limiti propri (leva 5, 2% a ordine) costanti nel codice (`paper_rete.py:42-44`), OK. Pulsante che chiude
tutto: non c'è, voluto; spegnendo l'interruttore il conto resta congelato con le posizioni aperte (solo carta).
**B. Ordini**: quantità e prezzo al passo, minimo letto dalle regole del simbolo (`:282-287`), OK. Identificativo univoco, ma non riusato per ritrovare l'ordine: **PROBLEMA** (C480). Vendite con «solo riduzione», OK. Leva
impostata, OK. Nessuno stop, né per posizione né sul conto: come la prova, dichiarato (`:16`); decisione per Alessio se mai andrà oltre il paper.
**C. Stato e resilienza**: ricostruzione da ciò che la borsa ha davvero: **PROBLEMA** (C480, C484). Solo candele chiuse, OK (`:134`). Limiti di frequenza: **PROBLEMA** (C481). Errori e attese: **PROBLEMA** (C482, C483). Firebase che
fallisce non blocca il conto, OK, ma vedi C489.
**D. Separazione**: OK (R9): cliente senza chiavi, elenco chiuso di percorsi, solo l'indirizzo pubblico.
**E. Segreti**: OK, nessuno nei file. `data/paper_come_demo/` e `data/paper_f5tl.*` sono fuori da git.
**F. Test**: suite 3.544 superati (1.128 + 1.041 + 1.375, tre parti di `python3 -m pytest tests/ -q`), ricerca 3.146 superati e 9 saltati. Mancano prove su: interruzione a metà degli ordini, 429, mercato lento, una lettura
persa su cento, liquidazione, vendita rifiutata.

## Problemi

### C480 — Alto — Un'interruzione mentre si mettono gli ordini lascia ordini orfani, che nel crollo dopo diventano posizioni mai vendute, senza avviso
`paper_rete.py:272` (lo stato si salva con zero ordini), `:276-297` (gli ordini entrano nella borsa uno per uno, ma nello stato restano solo in memoria), `:300` (lo stato si salva alla fine), `:293-295` (al nuovo tentativo la
borsa risponde «identificativo già usato» e la moneta finisce fra i rifiutati), `:225-228` (si guardano solo gli ordini che lo stato conosce).

**Scenario** (R4): alle 07:00:20 una sola lettura dei prezzi non riesce mentre si mettono gli ordini. Al tentativo dopo restano 35 ordini nella borsa che lo stato non conosce: non vengono più annullati (un giorno dopo sono
ancora lì e tengono ferma garanzia, 524 USDT invece di 387). Al crollo comprano insieme a quelli nuovi. Tre giorni dopo: **35 posizioni nella borsa, 0 nello stato**, mai vendute. Nessun errore, nessun avviso; il valore del
conto segue quelle posizioni per sempre.

**Quanto è probabile**: poco. La finestra dura circa 0,3-1,4 secondi per conto a ogni ora (R10); in 300 cambi d'ora normali non è mai successo, in 300 con risposte da 2 secondi 2 volte (R11). Anche un riavvio o un disco pieno in quel
momento bastano. È Alto lo stesso perché il danno è permanente e muto, e perché «lo stato della borsa prevale su quello dei file» è un punto obbligatorio della checklist. (Nel caso simile di stamattina, C476, il conto si
fermava con un errore visibile; qui va avanti con numeri falsi.)

**Correzione suggerita**: a ogni giro partire da ciò che la borsa ha davvero.
1. In `_ora_nuova` gli ordini «vecchi» sono tutti quelli di `openOrders`, non solo quelli dello stato; la loro ora si legge dall'istante dell'ordine.
2. Prima di metterne di nuovi, quelli già nella borsa con identificativo `rete-<ora>-...` si adottano nello stato e la moneta si salta.
3. A ogni giro (il conto si legge già alla riga `:215`) le quantità della borsa si confrontano con lo stato: una posizione in più si adotta con la vendita dovuta, e si scrive una riga nel log.
4. Test: morte a ogni salvataggio e una lettura fallita a metà, alla fine ordini e posizioni uguali nei due file.

### C481 — Medio — Dopo un 429 o un 418 partono ancora fino a 385 richieste
`paper_rete.py:86-90`: le otto file continuano a svuotare l'elenco anche dopo il primo rifiuto, e ognuna riprova quattro volte (`demo_binance.py:648-657`). Misurato (R5): 429 senza attesa scritta 385 richieste in 93 secondi; con attesa di 5
secondi 385 in 189 secondi; con attesa di 30 secondi, o con un 418 già in corso, 100 richieste in 2 secondi. È il comportamento che Binance punisce con il blocco dell'indirizzo, da 2 minuti a 3 giorni, e l'indirizzo è quello di tutto il
bot. Oggi un 429 non è atteso (peso al 13% del tetto). **Diventa Alto con il conto vero acceso: va chiuso prima.** Correzione: un segnale comune (`threading.Event`) che al primo 429, 418, 5xx o tempo scaduto ferma le richieste non ancora
partite, e nessun nuovo tentativo dentro `molte`.

### C482 — Medio — `molte` non ha un tetto di tempo: il giro del bot può restare fermo 3-6 minuti
`paper_rete.py:70-93`; il tetto di `borsa_finta.py:115-117` conta solo le letture di `_leggi`. Con risposte da 3 secondi 201 secondi a ogni cambio d'ora, con 7 secondi 374 (R5): in quel tempo i due demo non guardano lo stop e il
conto vero, quando ci sarà, nemmeno. Correzione: una scadenza unica per chiamata (per esempio 30-45 secondi), quello che manca al giro dopo.

### C483 — Medio — Una lettura persa su cento fa buttare via le altre novantanove
`paper_rete.py:91-92`: qualunque errore scarta tutte le risposte già arrivate e fa aspettare un minuto. Con 100 monete (R13): se si perde l'1% delle letture gli ordini entrano in mediana 6 minuti dopo l'ora, con il 2% 19 minuti, con il
3% **il 40% delle ore resta senza ordini** e si fanno 4.772 richieste l'ora invece di 600. Succede quando Binance fatica, cioè nelle ore di crollo lunghe. Correzione: `molte` restituisce quello che ha; la storia tiene le chiusure
arrivate; una moneta senza candela si salta o si riprova da sola al giro dopo, senza fermare le altre.

### C484 — Medio — Due casi in cui il conto resta fermo per sempre
(a) `paper_rete.py:231`: un ordine eseguito che lo stato non ha segnato, con la macchina giù più di due ore, viene dimenticato dalla borsa alla prima vendita (`borsa_finta.py:411`): «l'ordine non esiste» a ogni giro, 200 errori in tre ore e
mezza, zero ordini, posizioni mai vendute (R8 A). (b) `:246-248`: una vendita rifiutata per un motivo diverso dai due previsti (per esempio Binance cambia il passo della quantità mentre la moneta è in mano) ferma anche tutte le
altre: 1.508 errori in un giorno, cinque posizioni mai vendute (R8 B). L'errore si vede su Firebase, per questo è Medio. Correzione: ordine sconosciuto → si toglie dallo stato e decide il confronto delle posizioni di C480; vendita
rifiutata → si scrive, si passa alla moneta dopo e si riprova.

### Bassi
- **C485** — F5 con la tendenza solo sulle comprate è scritta «dal 4 gennaio 2027» (codice, interruttore, dashboard), ma nel codice non c'è una data: se il bot si riavvia prima di mezzanotte o durante lunedì 28 **parte il 28 dicembre** (R9), e in pieno
  lunedì compra a metà giornata. Con il riavvio da martedì parte il 4. Fino alla prima decisione il suo conto come il demo mostra due allarmi falsi («nessuna decisione», «pesi vuoti»; R12).
- **C486** — Dopo una liquidazione, o sotto 250 USDT (quando il 2% vale meno di 5), il conto non fa più niente ma resta «acceso», e per ore mostra posizioni che non ci sono (`:306-307`). Serve lo stato «liquidato» o «fermo: sotto il minimo». Una
  vendita fatta e non segnata finisce nel diario senza prezzo (`:246-249`): basta un identificativo per ritrovarla.
- **C487** — Al cambio d'ora la prima lettura di un ordine fa passare per comprati *adesso* tutti quelli con il prezzo ancora sotto il livello (`:266-268`): comprata alle :60 invece che alle :10, vendita fino a 50 minuti dopo (R14). Prima le candele di
  tutti gli ordini, poi le letture.
- **C488** — Con 1.000 USDT restano fuori Bitcoin, Ethereum, Bitcoin Cash, Litecoin, Ethereum Classic e Chainlink (minimo 50 o 20 USDT): `OMBRA_305.md` dice solo il Bitcoin. Cinque rientrano appena il conto passa i 1.000 USDT e riescono appena scende.
- **C489** — All'uscita di 100 posizioni 100 scritture su Firebase una per una, ognuna **prima** del salvataggio dello stato (`:255-256`): meglio una sola, dopo. Gli errori di questo conto dicono «mercato demo» ma parlano di quello vero. Mancano i test
  elencati al punto F.

## Invarianti modificati

- **Nuovo**: un secondo lettore di `fapi.binance.com` nel bot, fino a otto richieste insieme, 316 di peso al cambio d'ora. L'indirizzo è lo stesso del futuro conto vero.
- **Cambiato** l'ordine dei giri: F5 nuova e il suo conto dopo il secondo demo e prima di G1 (`main.py:2839-2843`); ordini in attesa dopo il primo demo e prima di G1 con la tendenza (`:2855-2859`).
- **Corretto** `ORDINI_TENUTI_S`: gli ordini chiusi si ricordano davvero 3 giorni (prima 4 minuti e 20 secondi, per un errore di millisecondi), anche per i nove conti di oggi; più vicino a Binance, nessun effetto sugli ordini.
- Limiti fissi, ordini, limiti e protezioni dei demo e del conto vero: invariati.

## Decisioni per Alessio

1. Nessuna adesso: il paper lo decide la sessione principale. Il riavvio serve lo stesso.
2. Da sapere: questi due conti non hanno né stop né pulsante, e nella prova scendono di oltre la metà nei crolli. Va bene sul paper; prima di qualunque uso diverso serve una sua scelta.
3. Prima di accendere il conto vero: C481 e C482 chiusi, oppure gli ordini in attesa spenti, perché usano lo stesso indirizzo verso Binance.

## Domande aperte

1. Quando è previsto il riavvio: prima di lunedì 28 (allora la F5 nuova parte il 28, e i testi vanno corretti) o da martedì (allora parte il 4 gennaio)?
2. Quanto impiega davvero `fapi.binance.com` a rispondere dalla macchina, e quante letture perde l'1% peggiore delle ore? I tempi di C482 e C483 dipendono da questo: basta scrivere nel conto la durata di ogni cambio d'ora.

## Prove

Sonde in `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/paper_rete/`: `r1_filtro.py` (parità), `r2_morti.py` e `r2b.py` (morti), `r3_tempi.py` (peso e durata), `r4_guasto.py` (orfani),
`r5_429.py` (429, 418, lentezza), `r6_fedelta.py` (contro l'ombra), `r7_crollo.py`, `r8_bloccato.py`, `r9_altro.py` (richieste, partenza), `r10_finestra.py`, `r11_stress.py`, `r12_f5tl.py`, `r13_tutto_o_niente.py`, `r14_stesso_giro.py`;
mercato finto grande come il vero in `mercato.py`. I pesi delle richieste sono quelli dei documenti di Binance, non misurati dalla macchina. Nessuna lettura del mercato vero da qui.

---

# Seconda passata (27 dicembre, 21:40-22:15 UTC): solo le correzioni

## Verdetto

**APPROVE** per il commit e per il riavvio: 0 Bloccanti, 0 Alti. Il conto ora non tiene copie: ordini e posizioni sono solo quelli della borsa finta, e quello che la prima passata rompeva non si rompe più. Resta un Medio nuovo
(C490), che si corregge con una costante e non ferma il riavvio.

Impronte (md5): `paper_rete.py` 287df8c0, `borsa_finta.py` 0363851f, `f5.py` 0e7c51c4 (cambiati solo i testi), `paper_come_demo.py` 2dac204f, `main.py` 50f12a09, `test_paper_rete.py` 0970648a; `state_snapshot.py` 373afb84 uguale. Invariati
`demo_binance.py` 29e9b700, `demo_binance_2.py` c4fa354c, `conto_vero.py` 87103879, `hard_limits.py` 841f04e6, `firebase/`. Sopra `5f7c72d` (nel frattempo solo `research/` e `docs/`).

## Le correzioni, una per una

| Problema | Esito | Prova |
|---|---|---|
| C480 ordini orfani | **Chiuso**. 364 morti del processo, prima e dopo ogni salvataggio dei due conti: saldo, posizioni e ordini identici a quelli senza morti, mai un doppio, mai una posizione oltre la scadenza. La stessa lettura fallita che lasciava 35 orfani ora ne lascia 0, e dopo il crollo si vende tutto (99 su 99). 82 letture del cambio d'ora fatte fallire una alla volta: 0 casi con ordini mancanti, doppi o vecchi | R2, R4, R10 |
| C481 429 e 418 | **Chiuso**. Dopo il primo rifiuto 13 richieste (prima 385) in 1 secondo (prima 93-189), poi tutta l'attesa chiesta | R5 |
| C482 tetto di tempo | **In parte**. 30 secondi valgono per ogni chiamata, ma in un giro le chiamate sono fino a quattro: con risposte da 3 secondi 116 secondi, da 7 secondi 141 (prima 201 e 374). Con letture scadute 32 secondi (prima 211). Basta un tetto unico per `Reti.tick`; oggi va bene, **da chiudere prima del conto vero** | R5 |
| C483 una lettura persa | **Chiuso**. Con l'1% perso ordini completi in 0,3 minuti (prima 6), col 3% in 2,5 (prima 50, e il 40% delle ore vuote), 499 richieste l'ora invece di 4.772. Col 10% restano fuori poche monete per volta | R13 |
| C484 conto fermo per sempre | **Chiuso**. Passo cambiato con la moneta in mano: le altre quattro si vendono e gli ordini nuovi partono; quella resta e si riprova | R8 |
| C485 data e allarmi | **Chiuso**. Nessun allarme prima della prima decisione; testi senza data | R12 |
| C486 liquidato, conto piccolo | **Chiuso** | R7 |
| C487 minuto dell'acquisto | **Chiuso** al cambio d'ora. Resta il caso raro in cui il prezzo torna sotto il livello più tardi nella stessa ora: il paper lo compra allora (8 casi su 826) | R6, test nuovo |
| C488 sei monete | Dichiarato in `OMBRA_305.md` | — |
| C489 scritture | **Chiuso**: una sola, dopo il salvataggio; gli errori dicono «mercato vero» | R7 |

## Il campo «dal» sui conti già accesi

Nessun effetto. Dieci conti per tre settimane di decisioni e prezzi a caso: con la borsa finta in funzione oggi e con quella nuova saldo, posizioni, numero di ordini e scambiato sono identici; identici anche passando a metà da un file
senza `dal` al codice nuovo. I nove conti non leggono `dal`; una posizione vecchia lo riceve alla prima modifica. Lo leggono solo i due conti nuovi, che nascono con il codice nuovo.

## La sequenza al cambio d'ora

Candele degli ordini vecchi, acquisti alla data della candela, annullo, vendite scadute, ordini nuovi, valore. È giusta: nessuna richiesta prima delle candele fa eseguire «adesso» un ordine vecchio. Peso (316 al cambio d'ora, 526 all'avvio) e durata (13
secondi con 0,3 a risposta) come prima. Fedeltà contro l'ombra su tre semi: 828 acquisti dell'ombra, 826 in comune, prezzo uguale al passo, circa +0,03% a operazione.

## Problemi nuovi

- **C490 — Medio — Dopo dieci minuti senza candele gli ordini dell'ora passata si tolgono senza guardarli, e gli acquisti veri si perdono.** `paper_rete.py`, `_ordini_vecchi` (`tardi`, `MINUTI_PER_RIPROVARE = 10`). Con il mercato muto per 12 minuti al cambio d'ora
  si perdono **298 acquisti da spillo su 298** (R13), mentre con 8 minuti nessuno; col 10% di letture perse 31 su 65; con un riavvio alle :15 e due letture perse, quelle due monete. Le candele dopo si leggono ancora: non c'è motivo di avere fretta, e con il mercato
  muto gli ordini nuovi non partono comunque. Succede nelle ore in cui Binance fatica, quelle che contano per questa strategia. Gli acquisti visti dal miglior venditore durante l'ora non si perdono. Correzione: `MINUTI_PER_RIPROVARE = 50`. L'ho provata: con 12
  minuti di mercato muto 195 acquisti su 195, col 3% perso 197 su 197, i 23 test passano; col 10% perso non basta (26 su 56), ma è un caso estremo. Se cambia solo questa costante non serve un'altra revisione. Scrivere il numero degli ordini tolti in `ultima_ora`, non solo nel log.
- **C491 — Basso** — Se una lettura fallisce a metà delle vendite, quelle già fatte non entrano nel diario (16 su 20 nella sonda) e nel conto delle operazioni; il saldo è giusto. `_vendi_scadute`: salvare in un `finally`.
- **C492 — Basso** — Un acquisto nell'ultimo minuto dell'ora si vende al primo giro dell'ora dopo e la moneta resta ferma un'ora in più della prova (1 acquisto perso su 828). Una moneta che non si riesce a vendere scrive su Firebase a ogni giro (3.192 scritture al giorno).
  La durata del cambio d'ora è su Firebase ma lo «stato» (`state_snapshot.py`) non la stampa.

## Riavvio

A posto se commit, test di GitHub e riavvio sono finiti **entro le 23:15 UTC**, con l'ok del proprietario. La F5 nuova fa subito la prova a secco (500 contratti, 4-5 minuti, una volta) e poi parte lunedì 28 alle 00:05 con le altre, dalla stessa decisione. I due conti
con gli ordini in attesa aspettano l'elenco delle monete: primi ordini fra le 00:09 e le 00:15 di lunedì. Conto vero spento, i due demo e i nove conti non cambiano.

## Test

Suite 3.555 superati (1.139 + 1.041 + 1.375); ricerca 3.146 superati e 9 saltati (1.140 + 345 + 1.661). Sonde nella stessa cartella, versioni `v2_*.py`.
