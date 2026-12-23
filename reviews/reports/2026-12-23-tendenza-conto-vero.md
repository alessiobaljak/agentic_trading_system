# Revisione del 23 dicembre 2026: F5 con la tendenza pronta e spenta sul conto vero, l'ordine dei giri, il monitor

## Riepilogo e verdetto

**APPROVE per il commit** (tutte e tre le modifiche). Dal codice va bene anche il **riavvio**, che resta da approvare da Alessio.
Nessun problema Bloccante, nessun Alto. Due Medi, tutti e due da chiudere prima di accendere il conto vero, non prima del commit.

- Con `STRATEGIA = "F5"` il conto vero (spento) è lo stesso di prima: nel file cambiano solo due costanti e una riga di `STRATEGIE`.
- La riga nuova legge il file giusto (`data/paper_f5tb.json`, tetto al 50%) e ha l'età massima giusta (194 ore, come F5).
- Lo spostamento fa comprare il secondo demo e il suo paper circa 5 minuti e mezzo prima, il lunedì, e costa circa 30 secondi al conto vero e
  circa 80 secondi al primo demo, solo il lunedì. Le richieste a Binance non crescono.
- Se il lunedì F5 o un filtro fallisce, conto vero e secondo demo non rifanno la decisione vecchia (sonde V3, V4).
- Il monitor non confonde i due demo. Il testo del fermo invece dice una cosa non vera per i conti che ripartono da soli (C440).
- **La data**: il 4 gennaio 2027 è un lunedì. Acceso quel giorno a mezzogiorno, il conto vero compra **l'11 gennaio** (sonda V10). Per
  comprare il 4 serve tutto pronto e acceso entro domenica 3 gennaio sera.

Questo non è un via libera ad accendere la riga: per quello serve una revisione del commit che cambia `STRATEGIA` (elenco più sotto).

## Oggetto

- Branch `claude/brave-albattani-1b12fv`, non committato sopra `f42e46d` (alla fine `8affcb9`, solo ricerca e documenti).
- `git diff -- bot tests scripts`: md5 `e317ecde`.

| File | Impronta |
|---|---|
| `bot/main.py` | 687b5699 |
| `bot/portafoglio/conto_vero.py` | c54b5fd5 |
| `scripts/monitor.py` | 6dad5336 |
| `tests/test_conto_vero_tendenza.py` (nuovo) | 6f6a642b |
| `tests/test_main_audit.py` | e3c1d481 |
| `tests/test_demo_binance_2.py` | 5ee08e26 |
| `tests/test_paper_g1t.py` | 7518e328 |

- Invariati: `demo_binance.py` f01ba524, `demo_binance_2.py` 3ae882bf, `f5.py` 49b5721f, `miscela.py` d4aeaf0f, `bot/risk/hard_limits.py`
  841f04e6, `bot/config.py` 612bf80a, `firebase/` 1a670c4d e 59415a98, `scripts/state_snapshot.py` 1f97a009.
- Invarianti coinvolti: la fonte della decisione del conto vero, l'età massima della decisione, l'ordine dei giri.

## Risposte alle domande del brief

### 1. Con «F5» il conto vero fa le stesse cose di prima?
Sì. La sonda V1 confronta il file intero prima e dopo: tolte le due costanti nuove e la riga nuova di `STRATEGIE`, il codice è identico.
`FILE_STRATEGIA`, età, orario e ripartenza si leggono ancora da `STRATEGIE["F5"]` (`conto_vero.py:209-213`). Il secondo giro dopo G11 parte
solo con la miscela (`main.py:2819`); la mutazione N12 lo conferma.

### 2. Quanto ritarda lo spostamento
Tempi ricostruiti dai secondi misurati nel log di lunedì 21 dicembre (`ops/results/0865`, righe 104-116): G1T con 31 monete impiega 11,5
secondi e G1TM con 58 ne impiega 23, quindi circa 0,4 secondi per moneta. Le tre F5 con la tendenza hanno circa 25 monete l'una.
Lunedì scorso impiegavano un secondo solo perché partivano vuote.

| Lunedì | Prima | Adesso |
|---|---|---|
| il conto vero guarda la decisione | 00:09:20 | circa 00:09:50 |
| il secondo demo | 00:15:23 (vero: 00:14:59-00:15:55) | circa 00:09:50 (un minuto dopo, con il conto vero acceso) |
| G1 decide e il primo demo parte | 00:13:32 (vero) | circa 00:14:50 (00:15:50 con il conto vero acceso) |
| fine del giro | 00:24:37 | uguale |
| richieste di funding in 5 minuti (limite di Binance 500) | 322 | 316 |

- Gli altri giorni i tre paper fanno solo la valutazione di ogni ora (circa 10 secondi l'uno): cambia il posto nel giro, non la durata.
- **Stop e pulsante**: il tempo fra due controlli dipende dalla durata del giro intero, che non cambia. Il buco più lungo del primo demo, il
  lunedì, passa da circa 11 minuti e mezzo a circa 10 e mezzo; quello del conto vero resta intorno ai 15.
- **Primo demo contro il suo paper**: niente cambia, G1 e il demo restano attaccati. Il lunedì G1 compra circa 80 secondi più tardi.
- **Dopo l'ora degli ordini limite** (verso le 01:10) i tre paper leggono le candele al minuto: circa 20 secondi l'uno, misurati. Il resto
  a mercato del conto vero può partire un minuto dopo.
- **Binance lento o che limita**: ogni richiesta dei paper può aspettare fino a 51 secondi (tre tentativi da 15) o 90 (tre attese da 30 dopo
  un 429), `f5.py:_chiedi_http`. F5 da sola ne fa già circa 650 prima del conto vero; i tre paper ne aggiungono circa 80. Il rischio cresce di
  poco e non è nuovo.
- **Caso raro**: un riavvio dopo che F5 ha deciso e prima che i filtri abbiano deciso: C442.

### 3. I filtri leggono la decisione di F5 dello stesso giro, e se qualcosa fallisce?

| Sonda | Cosa succede | Ordini vecchi rifatti |
|---|---|---|
| V2 | tutto bene: il conto vero (nella prova, con la tendenza) manda le quantità dei pesi di F5TB, al centesimo; il secondo demo anche | — |
| V3 | F5 fallisce (elenco dei contratti o prezzi): i filtri aspettano, dopo 30 minuti decide tutto | 0 |
| V4 | F5 decide e F5TB no: conto vero e secondo demo restano fermi, dopo 30 minuti eseguono la decisione nuova | 0 |
| V5 | F5 ha i pesi ma non i prezzi: i filtri decidono 30 minuti prima di F5, con i pesi di F5 in memoria. Innocuo (C411, già noto) | 0 |
| V7 | un conto bloccato da prima del lunedì passato si sblocca il lunedì nuovo prima che il paper decida: esegue la decisione vecchia | **12** (C443; uguale con F5 e prima di questa modifica) |
| V8 | il paper F5TB spento: niente ordini, allarme dopo 194 ore con il nome giusto | 0 |

### 4. Il file della decisione
`FILE_PAPER_F5TB` = `data/paper_f5tb.json` = `PaperF5TB.FILE_DI_SERIE` = `demo_binance_2.FILE_DECISIONE`; `PaperF5TB.TETTO` = 0,50. I test
prendono lo scambio con il 30% (N1), il tetto cambiato (N3, N4), le 26 ore (N2) e la fonte sbagliata (N11). I pesi del paper sono già al 300% e
con il tetto: al massimo 0,50 per moneta e 3,0 in tutto, dentro i limiti del conto vero (0,90 e 3,0).

### 5. Il monitor
- **Chiavi**: distinte (`demo_binance-fermo`, `demo_binance_2-fermo`, `conto_vero-fermo`, e così gli allarmi). Con gli stessi 6 nodi accesi su
  tutti e tre i conti partono 18 messaggi diversi, una volta sola (W1). Il limite di uno all'ora (W2) e il 429 che dura (W3) restano separati per
  conto. Mutazioni N7, N8, N9 prese.
- **Testo del fermo**: sbagliato per secondo demo e conto vero dopo lo stop sul conto (W4): C440.
- La modifica vale dal push (lavoro di GitHub ogni 15 minuti), senza riavvio del bot.
- **C416 chiuso**, salvo un resto Basso: con le chiavi del secondo demo mancanti il bot scrive solo lo `stato` (`demo_binance.py:1245-1247`),
  nessun allarme, e il monitor non lo vede.

## Checklist A–F

### A. Limiti fissi e interruttori
- Valori fissi di `hard_limits.py`: **OK**, invariati (impronta 841f04e6).
- Nessun limite spostato in configurazione, ambiente o Firebase: **OK**. La riga nuova è una costante nel codice.
- Parametri dalla dashboard: **NON APPLICABILE**, nessuno toccato.
- Limiti propri del demo e del conto vero: **OK**, costanti con i test di guardia; stanno fuori da `hard_limits.py`, come sempre. Il limite di
  90% per moneta non conosce il tetto del 50% (**PROBLEMA** Basso C445).
- Pulsante che chiude tutto: **OK**, invariato; con la tendenza valgono gli stessi comandi e lo stesso file.

### B. Ordini
- Passi, prezzi, minimi, identificativi, «solo riduzione», leva e margine: **OK**, nessuna riga toccata. A parità di pesi la tendenza manda gli
  stessi ordini di F5 (test nuovo) e, dalla catena vera dei paper, le quantità giuste (V2).
- Prezzo dello stop: **OK**, il valore del conto al prezzo mark, come nella prova 282.
- Stop per posizione: non c'è, come per F5. La protezione è lo stop sul conto più il pulsante: scelta già presa da Alessio.

### C. Stato e resilienza
- Lo stato di Binance prevale: **OK**, invariato.
- Decisioni su candele chiuse: **OK**, la tendenza usa le chiusure fino alla domenica (`f5.py`, `tendenza_20`).
- Errori delle interfacce: **OK**, tentativi limitati e attesa di 30 minuti (V3, V4).
- Un errore di un paper non ferma il conto vero: **OK** nel codice, ogni giro ha il suo `try` (`main.py:2767-2778`, V9); **PROBLEMA** Basso
  C444, nessun test lo protegge (N5 viva).
- Decisione della settimana prima: **PROBLEMA** Basso C443, già presente.
- Ripartenza dopo lo stop: **OK**, uguale a F5. I 52 test del ciclo del lunedì e delle correzioni, rifatti con la strategia nuova, passano in 50;
  i 2 falliti controllano solo il nome.
- Firebase che fallisce: **OK**, invariato; una scrittura lenta di un paper ritarda il conto vero di quel giro, come già F5.
- Orologio: **OK** (mappa, sezione 11).

### D. Separazione fra paper, demo e conto vero
- **OK**. Il conto vero resta spento (manca l'interruttore, `DRY_RUN` vero); indirizzi, chiavi e clienti invariati. Il monitor legge soltanto e
  scrive solo in `/monitor/`.

### E. Segreti e sicurezza
- Nessuna chiave nel diff: **OK**.
- Chiavi senza prelievo e limitate all'indirizzo della macchina: **da confermare con Alessio** (punto 3 della sua lista).
- Regole di Firebase: invariate; pubblicate il 20 dicembre e provate il 21, come scrive la lista del proprietario.

### F. Test
- `python3 -m pytest` sui file toccati più conto vero, demo e limiti: **325 passed**.
- Tutti i test che nominano monitor, conti, paper, limiti e interruttori: **1052 passed** in 36 s, con il monitor nuovo.
- Suite intera (3.369) riportata dalla sessione, prima del monitor: non rilanciata da me.
- Sonde V1-V10, W1-W4: tutte come scritto qui. Stanno in `scratchpad/tendenza_vero/`.
- Mutazioni: **11 su 12 prese**; viva N5 (C444).

## Cosa regge
- La strategia è già eseguita con ordini veri a soldi finti dal secondo demo, con lo stesso file e lo stesso motore degli ordini: il
  21 dicembre 21 ordini limite, 0 rifiutati. È più di quanto avesse F5, che nessun conto demo esegue.
- La riga è inerte: si accende solo cambiando una costante, e allora 9 test falliscono e serve l'approvazione di Alessio dalla dashboard.
- Lo spostamento toglie un ritardo vero: secondo demo e paper con la tendenza compravano 6 minuti dopo il prezzo di F5, adesso circa uno.
- Nomi nei messaggi al telefono, nel log e nel titolo dello stato: giusti da soli, seguono `STRATEGIA`.
- La copia dello stato su Firebase e la ripresa non dipendono dalla strategia; un cambio a conto acceso vale dal lunedì dopo.

## Problemi

### C440 — Medio (per l'accensione; sui demo Basso) — il monitor dice «per farlo ripartire: Riparti» a conti che ripartono da soli
- **Dove**: `scripts/monitor.py:105-111`. Per il conto vero c'era già dal 12 dicembre (stessa famiglia di C353); questa modifica lo estende al
  secondo demo.
- **Scenario**: il conto vero fa lo stop a −35%. Il messaggio del bot non parte (Telegram non risponde), quindi parte quello del monitor: «FERMO
  [...] Per farlo ripartire: «Riparti»». Alessio vuole stare fuori e non fa niente, perché crede che il conto resti fermo. Il giorno dopo il conto
  riparte e il lunedì ricompra al 300% con soldi veri.
- **Correzione**: la stessa condizione della dashboard (`ComandiContoVero.tsx:179`): per `demo_binance_2` e `conto_vero`, con il motivo che
  comincia per «stop sul conto», senza `pulsante` né `ripartenza_da_sola_rifiutata`, scrivere «riparte da solo dal giorno dopo, se il conto è sopra
  il 65%, e compra il lunedì dopo; per tenerlo fermo premi «Tieni fermo»». Negli altri casi il testo di oggi. Un test con i due casi.

### C441 — Medio (per l'accensione) — la dashboard non dice quale strategia Alessio sta approvando
- **Dove**: il bot scrive la strategia in `/conto_vero/versione` (`conto_vero.py:660`), ma la scheda non la mostra: il campo manca nel tipo
  (`dashboard/app/lib/strategie.ts:231-246`) e nella conferma (`ComandiContoVero.tsx:142-147`, solo commit e titolo). «F5» è scritto a mano in
  `strategie.ts:71-73` e `ComandiContoVero.tsx:183`, `:194`, `:205`.
- **Scenario**: a gennaio ci sono due strategie possibili nello stesso file. Alessio sceglie una, il commit porta l'altra (o il riavvio non ha
  caricato quello nuovo). La scheda dice comunque «F5 sul conto vero», lui approva e parte l'altra con soldi veri.
- **Correzione**: mostrare `versione.strategia` accanto a «In esecuzione» e nella domanda di conferma; nome, descrizione e i tre testi presi da lì.

### C442 — Basso — i tre paper davanti al conto vero: circa 30 secondi ogni lunedì, fino a 11,5 minuti dopo un riavvio sfortunato
- **Dove**: `main.py:2767-2778`.
- **Scenario**: F5 decide, i filtri non leggono i prezzi (riprovano dopo 30 minuti) e intanto il bot si riavvia. La decisione di F5 non è più in
  memoria e ogni filtro riscarica tutto (V6: tre scarichi interi; il 20 dicembre 3 minuti e 50 l'uno, log 0865). Conto vero e primo demo fanno il
  primo controllo di stop e pulsante dopo quei minuti; prima del cambio lo facevano subito.
- **Correzione, se si vuole**: prima del conto vero basta F5TB. F5T e F5TC, che nessun conto esegue, possono girare dopo il secondo demo: il
  ritardo scende a un terzo. In ogni caso non riavviare il lunedì fra le 00:00 e le 01:15 UTC.

### C443 — Basso (già presente, uguale con F5 e sul secondo demo) — una decisione mai eseguita della settimana prima parte il lunedì nuovo
- **Dove**: `demo_binance.py:1433-1450`, con l'età di 194 ore di `conto_vero.py:198-202` e `demo_binance_2.py`.
- **Scenario** (V7): il conto è bloccato da prima di un lunedì e si sblocca il lunedì dopo fra le 00:00 e la decisione nuova (di solito 00:09; ore,
  se il paper non riesce). Esegue la decisione di 7 giorni prima (12 ordini nella sonda); quella nuova aspetta che finisca l'ora di quegli ordini.
  Costa due ribilanci invece di uno e un'ora con le monete vecchie. Vale anche accendendo il secondo demo in quei minuti. La prima accensione del
  conto vero non c'entra: aspetta sempre la decisione dopo.
- **Correzione**: per le strategie del lunedì, non eseguire una decisione con data prima del lunedì della settimana in corso; le 194 ore restano per
  l'allarme.

### C444 — Basso — test che mancano
- Togliendo il `try` intorno a F5TB (N5) tutti i test passano: un suo errore fermerebbe conto vero e demo di quel giro. Serve un test come quello
  del secondo demo (`test_nel_bot_un_errore_del_secondo_demo_non_ferma_il_giro`).
- Nessun test sulla catena F5 → F5TB → conto vero né sul lunedì in cui F5 o F5TB fallisce (V2-V4 si possono copiare). Nessuno sul testo del fermo.

### C445 — Basso (per l'accensione) — il controllo dei pesi del conto vero non conosce il tetto della strategia
- **Dove**: `conto_vero.py:174` (90% per moneta), uguale per tutte le strategie; il secondo demo ha lo stesso 90%.
- **Scenario**: un errore futuro nel tetto del paper lascia una moneta al 70%. Il controllo indipendente, nato per questo, la lascia passare.
- **Correzione**: un `peso_massimo` nella riga di `STRATEGIE`: 0,50 per la tendenza, 0,90 per F5.

## Cosa blocca questa modifica
Niente. C440 si corregge in poche righe: conviene farlo nello stesso commit, ma non è una condizione.

## Cosa serve solo prima di accendere quella riga con soldi veri

| Cosa | Stato |
|---|---|
| Limiti, stop, pulsante, ripartenza, copia su Firebase, titolo dello stato, telefono | pronti, seguono `STRATEGIA` da soli |
| Dashboard: strategia visibile nell'approvazione, nome e testi | **manca** (C441) |
| Testo del fermo nel monitor | **manca** (C440) |
| Limite per moneta della strategia | manca (C445), consigliato |
| Test da aggiornare quando si cambia `STRATEGIA`: 9 | `test_i_limiti_del_conto_vero_sono_fissati`, `test_p6_file_di_serie`, `test_versamento_piccolo_il_massimo_sale_della_stessa_cifra`, i due di `test_conto_vero_g1.py`, `test_la_strategia_di_serie_resta_f5_e_la_miscela_e_fissata`, `test_la_tendenza_e_pronta_ma_spenta_e_legge_il_file_del_suo_paper`, `test_ogni_conto_legge_solo_la_decisione_del_paper_che_lo_precede`, `test_il_conto_vero_mostra_l_ultimo_ribilancio`: solo nomi e file, nessuno sugli ordini |
| Documenti: `docs/conto_vero.md`, testata di `conto_vero.py` | mancano |
| La prova con i minimi veri di Binance a 1.000 USDT (numero 283) | fatta per F5 e per F5 con la tendenza **senza** tetto e senza stop (guadagno con i minimi 0,99-1,02 di quello senza, 2021-2024); non per il tetto al 50% |
| Revisione del commit che cambia `STRATEGIA`, poi riavvio e approvazione di Alessio | da fare |
| Tutto ciò che era già aperto per F5 (Alto 54 parte ii; Medi C352, C353, C365, C371, C373, 70, 180, 181, C281, C283, C289, C311, C312) | vale uguale |

## Invarianti modificati
- **Nuova fonte possibile, spenta**, della decisione del conto vero: «F5 con la tendenza e il tetto al 50%», il lunedì, 194 ore, ripartenza come F5.
- **Cambiato l'ordine dei giri**: F5, F5T, F5TC, F5TB, conto vero, secondo demo, G1, primo demo, G1T, G1TM, G11, G1N, eventi. Resta la regola «ogni
  conto subito dopo il paper che esegue», ora vera anche per il secondo demo.
- **Il monitor** guarda anche il secondo demo.
- Limiti fissi, limiti del conto vero e dei demo, ordini e protezioni: invariati.

## Decisioni per Alessio
1. **Il riavvio** che carica il nuovo ordine dei giri: con il suo ok, prima di lunedì 28 dicembre, non il lunedì fra le 00:00 e le 01:15 UTC.
2. **La data della scelta**: scegliendo lunedì 4 gennaio durante il giorno, il primo acquisto è lunedì 11. Per comprare il 4 la scelta, la
   revisione, il riavvio, l'approvazione e l'accensione vanno finiti entro domenica 3 gennaio sera.
3. Per la tendenza, il limite per moneta sul conto vero al 50% invece del 90%? Proposta: sì (C445).

## Domande aperte
1. La prova con i minimi di Binance a 1.000 USDT (numero 283) copre F5 con la tendenza, ma non il tetto al 50% né lo stop. Basta per la scelta del
   4 gennaio, o serve rifarla con la strategia esatta? (La validità delle prove spetta a backtest-auditor.)
2. Sul conto demo mancano 4 monete su 25 della tendenza (FF, PIEVERSE, MMT, EVAA). Sul conto vero esistono, ma nessun conto le ha mai comprate con
   il bot: accettate dal conto di Alessio? Si vede solo con la sua chiave, in lettura (voce P54 del backlog).
3. Il conto vero acceso userà F5 o la tendenza: nel frattempo il secondo demo resta sulla tendenza in tutti e due i casi?

## Secondo giro (23 dicembre): le correzioni di C440, C441 e C444

**APPROVE per il commit.** Le tre correzioni fanno quello che dicono e i pulsanti del conto vero funzionano come prima. Nessun Bloccante, Alto o
Medio nuovo; un Basso (C446).

**Oggetto.** Non committato sopra `10eae5f`; `git diff -- scripts dashboard/app tests` md5 `691944d9`. `monitor.py` 7343991a,
`ComandiContoVero.tsx` 5206797a, `strategie.ts` 259b4e3b, `test_conto_vero.py` b1926dc9, `test_main_audit.py` 5dad0b89. Il primo gruppo è committato
(`f55a6fd`) con le impronte approvate di `main.py` e `conto_vero.py`; `bot/` e `firebase/` non hanno altre modifiche.

| Problema | Esito | Prova |
|---|---|---|
| C440 testo del fermo nel monitor | **chiuso** | i fermi scritti davvero dai due conti (sonde X1-X4): dopo lo stop «Riparte da solo [...] Per tenerlo fermo: «Tieni fermo»»; dopo il pulsante o la ripartenza rifiutata resta «Riparti». Il pulsante «Tieni fermo» esiste nelle due schede (`ComandiContoVero.tsx:195`, `ComandiDemo.tsx:86`). Sotto il 65% il messaggio dice la condizione e il giorno dopo arriva l'allarme «riparti non eseguito» (X5) |
| C441 strategia nella dashboard | **chiuso** | riga «Strategia», nome nella conferma e nei tre testi; senza `versione.strategia` «Approva questa versione» è spento (`:68`). Il bot scrive già quel campo (`conto_vero.py:660`), quindi l'approvazione non resta bloccata |
| C444 errore di un paper | **chiuso per il `try`** | tolto il `try` a ognuno dei tre paper, il test fallisce. Restano aperti i test della catena del lunedì |

**I pulsanti del conto vero.** «Chiudi tutto», «Tieni fermo» e «Riparti» in due passi: stessi percorsi, stessi valori, stesse condizioni
(`spento`, `codice`); nessuno dipende dalla strategia. Se il bot non la scrive, si ferma solo l'approvazione. Le regole di Firebase non cambiano.

**Test.** 344 passed (conto vero, demo 2, monitor, stato, limiti); tipi della dashboard puliti (`tsc --noEmit`); sonde X1-X5 passate. Mutazioni 8 su 9
prese; viva R7: legando «Chiudi tutto» alla strategia nessun test se ne accorge (il codice di oggi è giusto).

### C446 — Basso — rifiniture della scheda del conto vero
- `ComandiContoVero.tsx:159`: il pulsante «Sì, approva» non ha `disabled={!puoApprovare}`. Se la strategia sparisce (o i file risultano cambiati)
  mentre la conferma è aperta, si approva lo stesso, con il nome vuoto. Quasi impossibile: il bot riscrive sempre tutto il nodo insieme.
- `strategie.ts:73`: «nella riga «Strategia» qui sotto» non è vero nella pagina Dettagli (`Dettagli.tsx:214`), che non ha quella riga.
- «(il lunedì a mezzanotte UTC)» resta scritto a mano (`:203`, `:214`): giusto per F5 e per la tendenza, sbagliato con la miscela (C392).
- Un test che «Chiudi tutto» dipenda solo da `spento` (R7).

**Invarianti modificati**: uno, più severo: dalla dashboard si approva una versione solo se il bot dice quale strategia esegue.
**Restano aperti** per il commit dell'accensione: C442, C443, il resto di C444, C445, C446.
**Decisioni e domande**: quelle di sopra, invariate.
