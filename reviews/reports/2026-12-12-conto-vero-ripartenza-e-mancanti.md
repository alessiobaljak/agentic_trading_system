# Conto vero: la ripartenza da sola dopo lo stop e quello che manca all'accensione (12 dicembre 2026)

Revisore: live-path-reviewer. Rapporto non committato (lo committa la sessione principale, se vuole).

### Riepilogo e verdetto

**Punto 1, la ripartenza da sola (patch `reviews/in_attesa/2026-12-12-ripartenza-da-sola.patch`): REQUEST CHANGES per il commit.**
Il cuore è giusto: riparte solo dopo lo stop sul conto, mai lo stesso giorno UTC dello stop, solo a conto vuoto riletto da Binance, mai
con lo stato perso, e compra solo alla decisione di F5 con data dopo il giorno dello stop. Un rifiuto sotto il pavimento non riprova.
Ma due buchi Alti, tutti e due con una correzione di poche righe:
- **C350 (Alto)**: il pulsante «chiudi tutto» premuto **durante** il fermo dello stop (dal file `ops/conto_vero_chiudi_tutto` o scritto su
  Firebase) si consuma e non fa niente: il giorno dopo il conto riparte da solo e il lunedì compra. La dashboard, da fermo, non mostra
  nemmeno il pulsante: il proprietario non ha un modo semplice per tenerlo fermo.
- **C351 (Alto)**: sotto il pavimento la ripartenza da sola passa se nello stesso giorno dello stop cambia (o si toglie) il file
  `ops/conto_vero_capitale`, che una sessione può committare: il conto vero riparte sotto il 65% del capitale senza il proprietario,
  contro la regola «nessun file del repository fa ripartire il conto vero» (`conto_vero.py:75-76`).
Medi nuovi (non fermano il commit, ma vanno chiusi prima dell'accensione): C352 (la ripartenza non è quella della prova, e sotto 500 USDT
riparte lo stesso), C353 (i testi che legge il proprietario dicono ancora «resta fermo fino a riparti»), C354 (una ripartenza dopo le
00:05 del lunedì salta la settimana). Bassi C355 (test), C356 (piccole cose).

**Punto 2, la lista per l'accensione**: oggi il conto vero non è pronto. Dalla parte della sessione restano 2 Alti nuovi (C350, C351),
un Alto vecchio da decidere col proprietario (54 parte ii), 10 Medi e circa 30 Bassi; dalla parte del proprietario 7 passi pratici e
11 decisioni. Lista completa nella sezione «Decisioni per Alessio» e qui sotto in «La lista per l'accensione».

Test eseguiti: `python3 -m pytest tests/test_conto_vero.py tests/test_conto_vero_f5.py tests/test_conto_vero_g1.py tests/test_demo_binance.py -q`
→ **260 passed in 12.66 s**, nessun fallimento. Limiti fissi e avvio: `tests/test_risk.py tests/test_sizing.py tests/test_sicurezza_avvio.py
tests/test_strategie_restano_accese.py` → **36 passed**. La suite intera non l'ho rilanciata (la sessione dice 3219 passati).
Sonde del revisore S1-S10 e mutazioni M1-M8 (sotto), nello scratchpad, mai nel repository.

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, HEAD `d374ad7` (durante la revisione è passato a `03cf158` con soli commit della ricerca: `git diff d374ad7 HEAD -- bot/ tests/ firebase/ dashboard/ scripts/ ops/` vuoto). Modifica non committata: working tree = patch in attesa (confrontate riga per
  riga, uguali a meno delle righe `index`; md5 della patch 67a3e616).
- File toccati: `bot/portafoglio/conto_vero.py` (HEAD d77613f1 → working tree af76a0c1, +62 righe), `tests/test_conto_vero_f5.py`
  (→ bd91bd1b, +70 righe, 4 test). Invariati: `demo_binance.py` 623c421f (= revisione dell'8 dicembre, committato come `9415ab7`),
  `main.py` 6448c1a2, `test_conto_vero.py` 41f72d74, `test_conto_vero_g1.py` 4f461c71, `bot/risk/` (`hard_limits.py` 841f04e6, valori
  `:17-37` uguali alla mappa), `bot/config.py`, `firebase/`, dashboard. Nel working tree anche due file della ricerca, fuori dal percorso.
- Codice nuovo: costante `RIPARTENZA_DA_SOLA = True` (`conto_vero.py:152-156`, `:375`); `_da_fermo` (`:799-813`) con
  `_ripartenza_da_sola_dovuta` (`:816-830`) e `_dopo_la_ripartenza_da_sola` (`:832-852`); `_comando` (`:860-863`) che dà il «riparti»
  senza Firebase quando la ripartenza è dovuta; `_riparti_ammesso` (`:879-892`) che ne tiene l'esito.
- Invarianti coinvolti: il «riparti» solo dal proprietario in due passi (12 novembre), il pavimento del 65% (`:151`), il pulsante che
  chiude tutto, «nessun file fa ripartire il conto vero», il capitale minimo di 500 (`:161`), il «compra solo alla decisione».

### Come funziona la modifica (letta riga per riga)

1. Ogni giro, con il conto fermo, `_da_fermo` del conto vero calcola se la ripartenza è dovuta: fermo con motivo che comincia per «stop
   sul conto», niente `stato_perso`, fermo già `vuoto` (scritto dal controllo di ogni minuto quando Binance non ha posizioni né ordini),
   nessun rifiuto già segnato, giorno UTC di adesso dopo quello dello stop.
2. Se sì, `_comando(COMANDO_RIPARTI)` risponde vero senza leggere Firebase e il demo fa il suo «riparti» di sempre
   (`demo_binance.py:1427-1443`): rilegge conto e ordini aperti (`_riparti_ammesso`, `:1508-1534`: pavimento e conto vuoto), consuma il
   comando su Firebase (`_riparti`, `:1606-1618`: se la scrittura non arriva, niente ripartenza e si riprova al giro dopo), toglie il
   fermo, segna `riparti_attende_g1`, porta `ultimo_giorno` alla decisione nel file e fa partire una serie nuova del massimo dello stop.
3. Poi `_dopo_la_ripartenza_da_sola` porta `ultimo_giorno` almeno al giorno dello stop, scrive `/conto_vero/ripartenza_da_sola`, manda il
   messaggio al telefono e salva. Se il controllo ha rifiutato (falso), segna `ripartenza_da_sola_rifiutata` nel fermo: non riprova più.

Chi può scrivere un fermo «stop sul conto»: solo `chiudi_tutto` chiamato con `_motivo_dello_stop` (`demo_binance.py:1413`, `:2114`). Gli
altri fermi hanno motivi diversi («pulsante della dashboard», «comando chiudi tutto», «capitale della fase ... sotto il minimo», «stato
del conto vero perso»). Il fermo vive solo nel file locale `data/conto_vero.json`: Firebase non lo riporta mai nello stato (`_stato_perso`
fa un fermo nuovo con il suo motivo e `stato_perso`, `conto_vero.py:699-724`). Quindi un fermo falso «stop sul conto» si può scrivere solo
sulla macchina, nel file di stato. Un massimo falso su Firebase (`_unisci_massimo`) può far scattare uno stop vero, poi la ripartenza:
chiude e riapre al lunedì, non apre niente che F5 non abbia deciso.

### Le prove del revisore (sonde nello scratchpad, classe e Binance finto dei test)

| Sonda | Cosa | Esito |
|---|---|---|
| S1 | stop mercoledì, poi `/commands/conto_vero_chiudi_tutto` vero lo stesso giorno | comando consumato (falso), motivo resta «stop sul conto»; giovedì riparte da solo; lunedì 2 ordini limite. **C350** |
| S1b | lo stesso con il file `ops/conto_vero_chiudi_tutto` | file consumato (`eseguito_chiudi`), giovedì riparte. **C350** |
| S2 | stop domenica 20:00; Firebase non scrive dalle 00:00 alle 00:30 del lunedì; F5 decide alle 00:05 | riparte alle 00:30 con `ultimo_giorno` = quel lunedì: **nessun ordine il lunedì**, compra il lunedì dopo. **C354** |
| S2c | stop domenica, ripartenza alle 00:00:30 (prima della decisione) | compra il lunedì: giusto |
| S3 | stop lunedì alle 10 dopo il ribilancio | fermo fino alle 23:59; martedì riparte; nessun ordine fino al lunedì dopo; poi compra: giusto |
| S3b | stop al giro della decisione del lunedì, prima del ribilancio | martedì riparte; la decisione di quel lunedì non si esegue (regola «dopo il giorno dello stop»): giusto |
| S4 | stop a −65% (150, pavimento 182); lo stesso giorno il file del capitale passa da 280 a 250 | giovedì **riparte** (nessun rifiuto); lunedì fase nuova a 250 e 2 ordini. **C351** |
| S5 | minimo 500 vero; fase 600, massimo 700, stop a 450 | giovedì riparte (450 sopra 390); lunedì compra con 450, sotto 500; stop a 390, −13% dalla ripartenza. **C352** |
| S6 | Firebase che non scrive al momento della ripartenza | niente ripartenza; ogni giro di 30 s rilegge conto e ordini (35 richieste in 5 minuti) e scrive nel log ««riparti» non eseguito: il comando non si è potuto consumare»; con Firebase di nuovo, riparte. C356 (a) |
| S7 | un ordine aperto sul conto quando la ripartenza è dovuta | rifiutata e segnata: resta fermo per sempre anche dopo che il fermo l'ha annullato (prudente). C356 (b) |
| S8 | interruttore tolto dopo lo stop, rimesso 9 giorni dopo | da spento resta fermo; rimesso l'interruttore riparte subito e compra al lunedì dopo, senza «riparti». C356 (d) |
| S9 | livello dello stop dopo la ripartenza | massimo 270, capitale di partenza 280: stop a 182 (il pavimento vecchio) |
| S10 | prelievo di 150 durante il fermo (con la riga TRANSFER) | dopo la ripartenza il prelievo si vede in 3 minuti; il lunedì fase nuova a 130, massimo e capitale di partenza portati avanti (× 0,4643): giusto |

Mutazioni sulla copia separata (test di F5 e del conto vero): **prese** M1 (niente controllo del giorno), M2 (niente controllo del
motivo), M4 (niente giorno dello stop in `ultimo_giorno`), M7 (niente segno del rifiuto), M8 (lo stesso giorno ammesso); **non prese**
M3 (niente controllo del conto vuoto), M5 (riprova dopo il rifiuto); M6 (niente controllo dello stato perso) è equivalente, perché il
fermo dello stato perso ha un altro motivo. Impronta della copia rimessa uguale (af76a0c1).

### Checklist A–F (per la modifica)

**A. Limiti fissi e interruttori**
- Valori di `bot/risk/hard_limits.py` invariati: **OK** (`:17-37`, uguali alla mappa, sezione 4; il file non è nel diff).
- Nessun limite spostato in configurazione, ambiente o Firebase: **OK**. `RIPARTENZA_DA_SOLA` è una costante nel codice (`conto_vero.py:152`).
  Manca un test di guardia sul suo valore (C355 c).
- Parametri della dashboard (`user_risk_settings`): **NON APPLICABILE** (la modifica non legge parametri nuovi).
- Limiti propri del demo e del conto vero come costanti: **OK** (`conto_vero.py:141-165` invariati salvo la costante nuova; `demo_binance.py` invariato).
- Pulsante che chiude tutto anche con Firebase muto: **PROBLEMA** (C350). Da acceso funziona come prima (S1 di controllo, test
  `test_dopo_il_pulsante_non_riparte_da_solo`); durante il fermo dello stop il pulsante (dashboard o file) si consuma senza effetto
  (`demo_binance.py:1396-1404`) e non ferma più la ripartenza.

**B. Ordini**
- Quantità, prezzi, minimi, identificativi, «solo riduzione», leva e margine: **NON APPLICABILE** (nessuna riga cambiata; il ribilancio è quello di sempre).
- Prezzo che fa scattare lo stop coerente con la prova: **OK** per lo stop (valore del bot, `_valori` `conto_vero.py:917-924`, invariato).
  La regola di ripartenza però **non** è quella della prova: **PROBLEMA** (C352, Medio).
- Stop per posizione: **NON APPLICABILE** come prima (strategia a portafoglio: lo stop sul conto c'è, `demo_binance.py:1405-1414`; la
  scelta di non avere stop per posizione resta una decisione per Alessio).

**C. Stato e resilienza**
- Conto e ordini riletti da Binance prima di ripartire: **OK** (`demo_binance.py:1517-1520`; S7). Lo stato della ripartenza (rifiuto, giorno)
  sta nel file locale e nel fermo su Firebase; un riavvio del processo nel mezzo non lo perde (il fermo resta finché il «riparti» non è salvato).
- Candele chiuse: **NON APPLICABILE**.
- Errori: Firebase che non scrive ferma la ripartenza e si riprova a ogni giro (S6): prudente, senza tetto di tentativi ma con un costo
  piccolo (circa 90 di peso al minuto contro 2.400): **OK** con il Basso C356 (a). `LimiteBinance` risale come prima.
- Una scrittura su Firebase che fallisce non blocca protezioni e chiusure: **OK** (le chiusure del fermo girano comunque, `:1444-1487`).
- Orologio: **NON APPLICABILE** (giorni UTC dall'ora del bot, la stessa dello stop).

**D. Separazione fra paper, demo e conto vero**: **OK**, invariata (`ClienteVero` solo `fapi.binance.com`; spento senza interruttore o con
`DRY_RUN` vero, `conto_vero.py:466-471`). Nota S8: dopo uno stop, riaccendere l'interruttore fa ripartire senza «riparti» (C356 d).

**E. Segreti e sicurezza**: **OK** per la modifica (nessuna chiave, nessun testo con chiavi). Chiavi senza prelievo e limitate
all'indirizzo: **da confermare con Alessio**. Regole di Firebase: `REPLACE_WITH_YOUR_FIREBASE_UID` ancora in `firebase/database.rules.json`
(19 volte) e `firebase/firestore.rules` (2): quali regole sono pubblicate è **da confermare con Alessio**.

**F. Test**: 4 test nuovi (`tests/test_conto_vero_f5.py:612-660`) che passano e prendono 5 mutazioni su 8; mancano i casi di C350, C351,
C354 e S3, e il «non riprova» non è davvero provato (M5 viva): **PROBLEMA** (C355, Basso). Comandi ed esiti in cima.

### Problemi

**C350 — Alto (per il commit) — il pulsante premuto durante il fermo dello stop non tiene fermo il conto**
- Dove: `demo_binance.py:1396-1404` (`protezioni`: con un fermo già acceso il pulsante della dashboard si rimette a falso e quello del file
  si segna eseguito, senza toccare il fermo); `conto_vero.py:816-830` (la ripartenza guarda solo il motivo del fermo);
  `dashboard/app/components/strategie/ComandiContoVero.tsx:174-209` (con il fermo la scheda mostra solo «Riparti»; «Chiudi tutto» compare
  solo senza fermo).
- Scenario concreto (S1, S1b): domenica alle 20:00 scatta lo stop. Il proprietario legge al telefono «fermo: stop sul conto ...; il conto
  resta fermo fino a «riparti»» e chiede alla sessione di tenere il conto fermo; la sessione scrive `ops/conto_vero_chiudi_tutto`. Il bot lo
  consuma e non fa niente. Lunedì alle 00:00 il conto riparte da solo e alle 00:05 compra F5 al 300% con soldi veri. Con uno stop di
  mercoledì la finestra per accorgersene è fino al lunedì (dopo la ripartenza la dashboard rimostra «Chiudi tutto», che crea un fermo nuovo
  «pulsante» e lì la ripartenza da sola non vale). Il test della patch dice proprio «il pulsante è un comando del proprietario: serve il
  suo «riparti»»: la modifica non rispetta la sua stessa regola in questo caso.
- Correzione suggerita: nel conto vero, quando il pulsante (dashboard o file) arriva con un fermo già acceso, segnarlo nel fermo
  (`fermo["pulsante"] = now`, scritto su Firebase con il fermo) e in `_ripartenza_da_sola_dovuta` tornare falso se c'è; in dashboard,
  durante il fermo dello stop con la ripartenza in attesa, mostrare il giorno della ripartenza e un pulsante «tieni fermo» (lo stesso
  comando `conto_vero_chiudi_tutto`). Test: S1 e S1b copiati in `tests/test_conto_vero_f5.py`.

**C351 — Alto (per il commit) — sotto il pavimento il file del capitale fa ripartire il conto vero senza il proprietario**
- Dove: `conto_vero.py:879-892` (`_riparti_ammesso`: tiene il pavimento solo per la fase nuova del prelievo); `demo_binance.py:1523` (il
  pavimento non conta con `capitale_in_attesa`); `conto_vero.py:672-697` (`_fase_dal_saldo` gira anche da fermo: un numero nuovo nel file o
  il file tolto mettono `capitale_in_attesa`).
- Scenario concreto (S4, e in produzione): capitale 1.000 USDT; lo stop scatta prima che il conto salga sopra la partenza, quindi al
  pavimento (650) e il valore dopo le chiusure è sotto: la ripartenza dovrebbe essere rifiutata. Lo stesso giorno una sessione committa
  `ops/conto_vero_capitale` con 600 (o lo toglie) «per preparare il capitale nuovo», come suggerisce il testo dell'allarme del «riparti»
  (`demo_binance.py:1524-1526`: «serve un capitale nuovo ... poi «riparti»»). Alla mezzanotte il conto riparte da solo e il lunedì compra
  F5 al 300% con il saldo (fino a 600). Prima della patch serviva comunque il «riparti» in due passi del proprietario. È contro la regola
  del 12 novembre «nessun file del repository fa ripartire il conto vero (lo potrebbe scrivere una sessione)» (`conto_vero.py:75-76`) e
  contro il senso del pavimento (`:151`). La finestra è dallo stop alla mezzanotte UTC dopo (o fino al conto vuoto): dopo, il primo
  rifiuto chiude la ripartenza per quel fermo.
- Correzione suggerita: nella ripartenza da sola il pavimento conta sempre: in `_riparti_ammesso`, con `self._riparti_da_solo`, togliere
  per il controllo `capitale_in_attesa` qualunque sia il perché della fase nuova (come già per il prelievo). Test: S4 e la variante «file tolto».

**C352 — Medio (per l'accensione; decisione per Alessio) — la ripartenza da sola non è quella della prova, e riparte anche sotto 500**
- Dove: la prova (174, base delle 187-188: `research/programma7/centosettantaquattresima.py:153-157`) alla ripartenza rimette **il capitale
  della fase e il massimo al valore di quel momento** (`cap_fase, massimo, nuova = cap, cap, True`) e riparte **sempre**, senza pavimento.
  Il bot rifiuta sotto il 65% del capitale di partenza della fase vecchia (`demo_binance.py:1523`) e, dopo la ripartenza, tiene quel
  capitale di partenza: rimette solo il massimo (`demo_binance.py:1440`). Il commento `conto_vero.py:152-155` dice «come la ripartenza
  delle prove 187-188»: non è esatto.
- Cosa cambia in pratica: se lo stop arriva prima che il conto salga sopra la partenza, il livello dello stop è il pavimento stesso, e la
  ripartenza da sola è sempre rifiutata (serve il proprietario). Se il conto era salito di poco, riparte con lo stop vicino: S5, ripartenza
  a 450 con lo stop a 390 (−13%, con il 300% basta un −4,4% del paniere); nella prova lo stop sarebbe a 292 (−35%). Sul passato i due stop
  della prova (2021 e 2024) sono arrivati con il conto sopra la partenza («pavimento superato: no»,
  `RISULTATI_CENTOTTANTASETTESIMA.md:56-58`), quindi lì le due regole coincidono; contano nelle partenze con uno stop presto (il 34% delle
  partenze tocca lo stop entro un anno, stessa fonte, `:61`). In più (S5) il conto riparte e compra anche con il valore sotto i 500 USDT del
  minimo, perché il minimo guarda il capitale della fase (C311, che prima chiedeva un «riparti» a mano e ora succede da solo).
- Correzione: la sceglie Alessio. (a) Tenere il bot com'è (più prudente: al massimo −35% del capitale della fase, poi lui) e far rifare il
  conto della prova con la regola del bot; (b) come la prova: alla ripartenza una fase nuova sul valore di quel momento (niente rifiuto,
  pavimento rifatto), sapendo che con stop di fila la perdita può superare il 35% del capitale (1.000 → 650 → 423); (c) una via di mezzo.
  Per il minimo, la proposta del revisore: la ripartenza da sola solo con il valore da 500 in su. Poi correggere il commento.

**C353 — Medio (per l'accensione) — i testi che il proprietario legge dicono ancora che dopo lo stop serve il suo «riparti»**
- Dove: il messaggio al telefono dello stop «il conto resta fermo fino a «riparti»» (`demo_binance.py:1149-1150`, lo stesso per demo e conto
  vero); `/conto_vero/avvio`, che la scheda dell'approvazione mostra: «riparti: in due passi dalla dashboard (richiesta e conferma), nessun
  file» (`conto_vero.py:1342`), senza la costante nuova; il testo in cima a `conto_vero.py` (`:12`, `:69-76`); la scheda della dashboard da
  fermo (solo «Riparti», nessuna data della ripartenza, `ComandiContoVero.tsx:174-207`); `docs/conto_vero.md:77-78` (lettera h).
- Guasto: il proprietario approva una versione che dice «riparti in due passi»; allo stop legge «resta fermo fino a «riparti»» e non fa
  niente; il conto riparte e compra. Il suo sì sui soldi veri non è informato da quello che vede.
- Correzione: testi presi dalla costante (per lo stop: «riparte da solo il <giorno>, compra alla decisione di F5 del lunedì dopo; per
  tenerlo fermo: chiudi tutto»), `RIPARTENZA_DA_SOLA` in `_ambiente`, la dashboard con la data e il pulsante di C350, il piano.

**C354 — Medio (per l'accensione) — una ripartenza dopo le 00:05 del lunedì salta la settimana**
- Dove: `demo_binance.py:1438` (`ultimo_giorno` = la decisione nel file al momento della ripartenza), prima di `conto_vero.py:838`.
- Scenario (S2): stop domenica sera; alla mezzanotte Firebase non scrive per mezz'ora (o le chiusure finiscono dopo le 00:05, o il bot si
  riavvia a mezzanotte, o Binance limita le richieste). La ripartenza arriva alle 00:30, quando F5 ha già scritto la decisione di quel
  lunedì: `ultimo_giorno` diventa quel lunedì e il conto resta fuori fino al lunedì dopo. La regola del proprietario (e della prova) è
  «il primo lunedì dopo il giorno dello stop», cioè proprio quello. Senza ritardi (S2c) funziona. È il verso prudente (nessuna perdita), ma
  una settimana fuori dal mercato e un conto diverso dal paper e dalla prova.
- Correzione suggerita: nella ripartenza da sola `ultimo_giorno` = il più alto fra quello di prima e il giorno dello stop; la decisione
  nel file si conta come già fatta solo se non è di oggi (così una ripartenza in ritardo di lunedì compra quella decisione, una in ritardo
  di giorni aspetta il lunedì dopo, mai a metà settimana). Test: S2.

**C355 — Basso — test**
- (a) M3 (niente controllo del conto vuoto) e M5 (riprova dopo il rifiuto) non cadono: `test_sotto_il_pavimento_la_ripartenza_da_sola_non_riprova`
  controlla che resti fermo, non che non riprovi (contare le letture di `/fapi/v2/account` o le scritture dell'allarme `riparti` dopo il rifiuto).
- (b) Mancano S1, S1b (C350), S4 (C351), S2 (C354), S3 (stop di lunedì: riparte martedì, compra il lunedì dopo), S7 (conto non vuoto).
- (c) `test_i_limiti_del_conto_vero_sono_fissati` (`tests/test_conto_vero.py:173-200`) non fissa `RIPARTENZA_DA_SOLA`.

**C356 — Basso — piccole cose**
- (a) Con Firebase che non scrive la ripartenza riprova a ogni giro (30 s), con due letture e una riga nel log che parla di «comando» che
  il proprietario non ha dato (S6). Basta una riga diversa e un controllo al minuto.
- (b) Un rifiuto per «conto non vuoto» (S7) chiude la ripartenza da sola per quel fermo; l'allarme dice «poi «riparti» di nuovo» e solo il
  log dice che serve il proprietario; la docstring di `_dopo_la_ripartenza_da_sola` (`conto_vero.py:833-835`) nomina solo il pavimento.
- (c) Il messaggio della ripartenza va al telefono con il nodo `("ripartenza_da_sola", ...)`, che `_segna_telefono` non segna
  (`demo_binance.py:848-873`) e che il monitor non legge: se Telegram non risponde, nessuno lo rimanda.
- (d) Dopo uno stop, togliere l'interruttore (o mettere `DRY_RUN` vero) e riaccenderlo giorni dopo fa ripartire subito, senza «riparti»
  (S8). Va detto al proprietario.

### Invarianti modificati

- **Nuovo (non committato)**: dopo lo stop sul conto il conto vero riparte da solo dal giorno UTC dopo lo stop, a conto vuoto riletto e
  sopra il pavimento, senza il «riparti» in due passi; compra alla prima decisione di F5 con data dopo il giorno dello stop; un rifiuto
  non riprova (`conto_vero.py:152-156`, `:799-852`). Prima: dopo ogni fermo serviva il «riparti» del proprietario.
- **Indeboliti senza che sia stato chiesto** (da correggere): il pulsante durante il fermo dello stop (C350); il pavimento con il file del
  capitale (C351).
- Invariati: limiti fissi, leva 5, stop 35%, pavimento 65%, minimo 500, pesi 3,0 e 0,90, indirizzo, `DRY_RUN`, demo.

### La lista per l'accensione (punto 2)

Stato nel codice di oggi (HEAD `d374ad7` più la patch; `conto_vero.py` di HEAD = d77613f1, lo stesso dell'8 dicembre; `demo_binance.py`
623c421f). «Chiuso» vuol dire chiuso nel codice e già visto da una revisione.

**Già chiusi** (non servono altro): 53, 55, 57, 59-68, 71-77, 183, 210, 211, 213, 215, 216, 219, 220, 268-270, 274, C280, C285 (nel codice,
`conto_vero.py:161`; il valore lo conferma il proprietario), C286, C287, C288 (il versamento non fa più una fase nuova), C293, C294,
C298-C300, C303-C307, C309, C310, C314, C320 (caso principale), C322, C324, C325. C312 per la parte della finestra di lettura (Binance non
limita l'intervallo con le date; storico di tre mesi, verificato il 6 dicembre). 56, 58, 69 come scelto.

**Dalla parte della sessione (codice, testi, test)**

| Voce | Stato oggi | Dove | Peso per l'accensione |
|---|---|---|---|
| C350 pulsante durante il fermo dello stop | aperto (nuovo) | `demo_binance.py:1396-1404`, `conto_vero.py:816-830`, `ComandiContoVero.tsx:174-209` | **Alto** |
| C351 file del capitale e pavimento | aperto (nuovo) | `conto_vero.py:879-892`, `demo_binance.py:1523` | **Alto** |
| C353 testi «resta fermo fino a riparti» | aperto (nuovo) | `demo_binance.py:1149-1150`, `conto_vero.py:1342`, `:12`, `:69-76`, dashboard, piano | Medio |
| C354 ripartenza in ritardo il lunedì | aperto (nuovo) | `demo_binance.py:1438`, `conto_vero.py:838` | Medio |
| C352 ripartenza come la prova | aperto (nuovo), dopo la decisione | `demo_binance.py:1440`, `:1523`; commento `conto_vero.py:152-155` | Medio |
| 54 (ii) chiave di amministratore e approvazione | aperto; il codice da scrivere dipende dalla decisione | `conto_vero.py:253-266`, `:502-528`; `firebase/database.rules.json:38` | **Alto** |
| C281 il piano dice G1, 300, 600, 26 ore, «riparti» in due passi | aperto | `docs/conto_vero.md:15-16`, `:34`, `:61-65`, `:73-78`, `:83-93` | Medio (prima di chiedere l'approvazione) |
| C312 fase del prelievo che aspetta senza limite con i redditi in errore | aperto in parte | `conto_vero.py:1251-1254` (`_fase_nuova_adesso`) | Medio |
| 181 settimana saltata: almeno l'allarme «settimana saltata» | aperto | `conto_vero.py:1228`, `:1238`; test P5 `tests/test_conto_vero_f5.py:157` | Medio (la regola la decide il proprietario) |
| 78 test di guardia che non vede la costante importata | aperto | `tests/test_conto_vero.py:1669-1710` | Basso |
| 182 margine separato → decisione rieseguita a metà settimana | aperto | `demo_binance.py:1690` | Basso |
| C282 testi «G1» e «mezzanotte», allarme `decisione_g1` | aperto | `conto_vero.py:42-43`, `:50-58`, `:1241`; `demo_binance.py:1373` | Basso |
| C284 (b) il file della decisione non è un attributo della classe | aperto ((a) chiuso, `tests/test_conto_vero_f5.py:288`, `:335`) | `conto_vero.py:392` | Basso |
| C290 versamento senza segno visibile | in parte (non chiude più) | `conto_vero.py:958-1005` | Basso |
| C291 «1e+07» nei testi, docstring del tetto | aperto | `conto_vero.py:693`, `:695`, `:1070`; `docs/conto_vero.md:15-16` | Basso |
| C292 test dei versamenti | in parte (`tests/test_conto_vero_g1.py:219-330`) | da ricontrollare alla revisione finale | Basso |
| C295 stato vecchio fino a 59 minuti dopo un versamento | aperto | `_aggiungi_versamento` `conto_vero.py:958-1005` | Basso |
| C296 la dashboard conta il versamento come guadagno | aperto | `dashboard/app/lib/conti.ts` | Basso (prima dei numeri del lunedì) |
| C297 versamento ignorato in silenzio con il file più alto | aperto | `conto_vero.py:1125` | Basso |
| C301 ordine dei salvataggi nella fase del prelievo | aperto | `demo_binance.py:1024`, `conto_vero.py:926-956` | Basso |
| C302 versamento rimandato di una settimana con i redditi in errore | aperto | `conto_vero.py:958-1005` | Basso |
| C308, C313 testi del minimo, `_ambiente` senza il minimo, allarme del prelievo | aperto in parte | `conto_vero.py:1331-1343`, docstring | Basso |
| C315, C316, C317 test e testi del fermo sotto il minimo | aperti | `tests/test_conto_vero_f5.py:566`, `demo_binance.py:1212-1215` | Basso |
| C321 commenti al 200% | aperto | `conto_vero.py:145`, `demo_binance.py:16-17` | Basso |
| C323 righe dello stato senza il 300% | aperto (solo lettura) | `f5.py:597-611`, `state_snapshot.py:1101-1117` | Basso |
| C326 (resto), C327 (resto), C328, C329 riprove nei conteggi e nei test | aperti | `demo_binance.py:1356`, `:2119`, `:2061`; `conto_vero.py:1274-1286`; `state_snapshot.py` | Basso |
| 217 rami di ogni ora | aperto per il demo; sul conto vero non vale (`LETTURA_ORARIA = False`, `conto_vero.py:389`) | `demo_binance.py:1329-1356` | Basso |
| 221 test che risulta saltato invece che fallito | aperto | `tests/test_demo_binance.py:228-232` | Basso |
| 271 voce «chiusa con solo riduzione» scritta prima dell'esito | aperto | `demo_binance.py:1827-1833` | Basso |
| 272 `_fase_nuova_adesso` guarda solo il giorno | aperto | `conto_vero.py:1246-1259` | Basso |
| 273 nessun controllo di margine a più valute e BNB per le commissioni | aperto (il proprietario li imposta a mano) | nessuna lettura di `multiAssetsMargin`/`feeBurn` | Basso |
| 275 testo in cima al demo sulle riduzioni sotto il minimo | aperto | `demo_binance.py:65-67`, `:354` | Basso |
| Ordini del lunedì in ordine alfabetico (revisione delle prove dell'8 dicembre) | in parte (le riprove a mercato ci sono, C320, C324) | `demo_binance.py:374` | Basso |
| Verifiche: chiusura «solo riduzione» sotto i 5 USDT vista sul demo | da fare: nessuna traccia di -4164 nelle risposte della macchina | `ops/results/` | Medio (prima dei soldi veri) |
| Verifiche: quota vera degli ordini limite eseguiti sul demo al 300% | da fare (revisione delle prove dell'8 dicembre, Alto 3) | gate2-reconciler | Medio |
| Revisione finale: rifare S1b, S2b, S4, `mutazioni2.py`, W13, Z6, Z13 e le sonde S1-S10 di oggi sul commit dell'accensione | da fare | live-path-reviewer | condizione |
| Controlli prima dei soldi veri: gate2-reconciler e portfolio-allocator col modello più potente; backtest-auditor sulla regola di ripartenza scelta (C352) e sopra i 1.000 (C289) | da fare | agenti | condizione |

**Dalla parte del proprietario**: vedi «Decisioni per Alessio».

### Decisioni per Alessio

Passi pratici (la sua lista `docs/da_fare_proprietario.md:9-18`):
1. Mandare l'identificativo utente di Firebase; pubblicare le regole (oggi nel repository c'è ancora il segnaposto); poi provare a conto
   vuoto i tre pulsanti (chiudi tutto, riparti in due passi, approva).
2. Chiave del conto vero su Binance senza permesso di prelievo e limitata all'indirizzo della macchina (non si vede dal codice).
3. Conto dei future: una posizione per moneta, niente margine a più valute, niente «portfolio margin», niente BNB per le commissioni,
   nessuna posizione aperta (il bot oggi non lo controlla, 273).
4. I soldi in USDT nei future (almeno il minimo).
5. Approvare la versione finale dalla dashboard, dopo la revisione finale.
6. Chiedere esplicitamente l'accensione e approvare il riavvio.

Decisioni (sì o no, con la proposta):
1. **54 parte ii (Alto)**: chi ha la chiave di amministratore di Firebase (il bot, l'agente della macchina, i flussi di GitHub) può
   scrivere l'approvazione della versione. Proposta: un'installazione per i soldi veri che non esegue da sola il codice del branch, e la
   chiave di amministratore fuori da GitHub.
2. **La ripartenza (C352)**: tenerla com'è nel bot (più prudente della prova: sotto il 65% della partenza serve lui; dopo la ripartenza
   lo stop resta sul 65% della partenza) o come la prova (si riparte sempre, con una fase nuova)? E sotto i 500 USDT (C311): ripartire o
   aspettare un versamento? Proposta: com'è, ma solo da 500 in su.
3. **Il capitale minimo**: 500 USDT (proposta della sessione).
4. **Versamenti e prelievi in proporzione** (C300, come le quote di un fondo): conferma.
5. **Chiusura rifiutata sotto il minimo**: fermo e «riparti» a mano (proposta) o richiudere senza fermarsi.
6. **Prelievo con posizioni aperte (C283)**: oggi lo stop guarda il valore del bot fino al lunedì; scegliere fra chiudere subito, lo stop
   sul più basso fra valore del bot e conto vero, o ridurre subito in proporzione. Proposta: chiudere subito.
7. **Pesi fermi fino a 7 giorni (180)**: basta lo stop sul conto? (la prova 187 dice che un tetto al 40% non toglie stop).
8. **Settimana saltata dopo un blocco (181)**: tenere «compra solo alla decisione» con un allarme, o eseguire se il blocco finisce
   entro un'ora dal lunedì.
9. **Stop prima della prima accensione (70)**: con stato e traccia di Firebase persi e posizioni sul conto, nessuno stop finché il conto
   non riparte; accettarlo.
10. **Taglia (C289)**: F5 come la esegue il bot è provata a 1.000 USDT; sopra non è misurata. Partire con 1.000 e misurare prima di
    crescere.
11. **Da sapere**: F5 non è mai passata da un conto demo (il demo esegue G1); nessuno stop per posizione (la protezione è lo stop sul
    conto e il pulsante); dopo uno stop, riaccendere l'interruttore fa ripartire senza «riparti» (C356 d); i premi di Binance entrano nel
    saldo USDT, e quindi come versamento?

### Domande aperte

1. Il proprietario ha detto «va bene il lunedì dopo»: intendeva anche «sopra il pavimento» (il bot oggi) o «sempre, come la prova»? Il
   testo della decisione (`docs/decisioni_del_proprietario.md:297-299`) non nomina il pavimento: la condizione l'ha aggiunta la sessione.
2. Quali regole di Firebase sono pubblicate oggi, e con quale utente? (Nel repository c'è il segnaposto.)
3. La chiave del conto vero è senza prelievo e limitata all'indirizzo della macchina?
4. Sul demo si è mai vista una chiusura «solo riduzione» sotto i 5 USDT accettata da Binance (o rifiutata con -4164)?
5. La revisione del 7 novembre sulla leva a 10 e sulla perdita giornaliera da Firestore (modifica mai applicata) si chiude come «non applicata»?
