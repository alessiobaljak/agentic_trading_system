# Revisione del 3 dicembre 2026, pomeriggio: il conto vero senza tetto e i versamenti

Revisore del percorso degli ordini. Modifica non committata sopra `e3cf3d6`; il percorso in HEAD è `448f213` (la revisione di stamattina,
`reports/2026-12-03-conto-vero-F5-1000.md`, impronte uguali: `conto_vero.py` 92d0ba3e, `main.py` 6448c1a2; C280 corretto nel commit).
La macchina esegue `d4ce6c0` (contiene `448f213`), riavviata alle 08:39 del 3 dicembre. Conto vero spento, `DRY_RUN` vero. Niente riavvio.

### Riepilogo e verdetto

**REQUEST CHANGES per il commit.** Oggi non parte nessun ordine vero (conto spento), ma la regola nuova dei versamenti porta due problemi
Alti nel codice che Alessio approverà:

- **C286 (Alto)**: con il file `ops/conto_vero_capitale` più basso del saldo, il bot vede sempre «un versamento». Ogni lunedì chiude tutto
  a mercato e riparte, e le perdite della settimana si ricaricano dal resto del conto (prova V1: limite 500, perdita 150, il lunedì dopo
  di nuovo 500; prova V1b: tre lunedì, tre fasi, tre chiusure intere). Il limite più basso non limita più niente.
- **C287 (Alto)**: un versamento, anche di 10 USDT, fa partire una fase nuova che rimette il massimo dello stop al capitale nuovo. Dopo
  una discesa del 31% lo stop passa da 845 a 591,5 USDT (prova V11). La regola di Alessio «chiude tutto a −35% dal massimo del conto» non
  vale più. Il prelievo fa la stessa cosa dal 28 novembre (non scritto allora).

Il resto della regola fa quello che dice il brief: prelievo e versamento uno dopo l'altro, blocco duro, spento, ribilancio in corso,
prima della prima fase, utile scritto in ritardo (prove V3-V8): la fase nuova parte una volta sola e le chiavi si puliscono. Suite: **3141
passed** in 178 s.

Risposte alle domande del brief:

1. **10 milioni invece di `None` o infinito**: sì, un numero finito è la scelta giusta. `None` rompe i confronti (`0 < cap <=
   CAPITALE_MASSIMO`, `conto_vero.py:957`, `:1093`; `min`, `:660`); l'infinito finisce come `Infinity` nel file di stato e su Firebase
   (non è JSON valido). Ma 10 milioni ferma solo un numero assurdo: un saldo letto 3 volte più grande del vero passa. Se si vuole un
   controllo vero contro la lettura sbagliata: confrontare due numeri della stessa risposta (`walletBalance` della riga USDT e
   `totalWalletBalance`, uguali senza il margine a più valute) prima di fissare il capitale. Proposta, non obbligatoria.
2. **(a) versamento e prelievo**: V3 (versamento, poi prelievo più grande) e V3b (prelievo, poi versamento più grande): una sola fase al
   lunedì, con il motivo giusto e il saldo giusto; dopo nessuna chiave resta (`prelievo`, `saldo_sotto`, `versamento`, `saldo_sopra`,
   `fase_nuova`, `capitale_in_attesa`). Alla prima lettura sotto, il versamento si toglie (`:954-956`); alla prima lettura sopra, il
   prelievo si toglie e gli ordini si riaprono subito (`:941-942`). Mai i due insieme.
3. **(b) da fermo**: il controllo non gira (`motivo_niente_ordini` non si chiama da fermo); un versamento visto prima dello stop resta e fa
   accettare il «riparti» sotto il pavimento (V2, **C288**). **Spento**: non si vede; si vede alla riaccensione e parte al lunedì (V6).
   **Blocco duro**: nessun ordine in settimana, fase nuova al lunedì (V5). **Ribilancio in corso**: il resto a mercato parte come prima,
   fase nuova al lunedì dopo (V7). **Prima della prima fase**: nessuna chiave, la prima fase prende tutto (V8). **Margine separato**: con un
   versamento in attesa il bot chiude tutto e riparte di giovedì (V9, il 182 si allarga).
4. **(c) falsi versamenti**: un utile realizzato che Binance scrive nei redditi in ritardo fa un versamento falso che si toglie da solo
   (V4); fa danno solo se il lunedì cade in mezzo (una fase nuova inutile). Il funding è nei redditi (`:134`): non è un versamento. Premi e
   rimborsi (`COMMISSION_REBATE`, `REFERRAL_KICKBACK`, `API_REBATE`, e `WELCOME_BONUS` se entra nel saldo USDT) non sono nel valore, si
   sommano nel saldo e, passato lo 0,5%, fanno un «versamento» (C290). Lo scarto `valore_vero_all_avvio` non entra: con una fase il valore
   è capitale più redditi (`:842-849`). Il falso versamento vero è il file (C286).
5. **(d) il lunedì**: aspettare la decisione va d'accordo con la regola del 7 novembre (niente entrate a metà settimana). Il problema è il
   modo: chiudere tutto e riaprire costa (C290) e rimette lo stop (C287). Alzare il capitale al lunedì senza chiudere risolve tutti e due.
6. **(e) taglie grandi**: tolleranza relativa (0,5%) ok; il valore massimo per gli ordini (20 milioni) di fatto non c'è più; chiusure in
   20 pezzi al massimo (`demo_binance.py:133`, il resto al tentativo dopo); scaglioni di leva di Binance e liquidità delle monete piccole di
   F5 mai misurati: la prova di F5 «regge» solo a 1.000 USDT (**C289**).
7. **(f) C285 e C283**: C285 non cambia (nessun minimo); il versamento lo attenua solo dopo (chi accende con 250 e versa 750 lavora con
   1.000 dal lunedì dopo; prima mai). C283 non cambia: dopo un prelievo lo stop guarda ancora il valore del bot fino al lunedì. Un
   versamento non lo peggiora (le posizioni restano sul capitale più piccolo), ma porta il suo problema dello stop (C287).

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, modifica non committata sopra `e3cf3d6`; percorso in HEAD `448f213`.
- Impronte dei file rivisti (md5):
  - `bot/portafoglio/conto_vero.py` a8eade6f (HEAD 92d0ba3e);
  - `tests/test_conto_vero.py` 7bd32056, `tests/test_conto_vero_g1.py` d6d295d3;
  - `dashboard/app/components/strategie/SchedaStrategia.tsx` aa7b1fec, `dashboard/app/lib/strategie.ts` 4047ccb8;
  - `docs/conto_vero.md` 3b710436, `docs/decisioni_del_proprietario.md` d0f7b1f3, `CLAUDE.md` 25c3d0f4;
  - invariati: `bot/main.py` 6448c1a2, `bot/portafoglio/demo_binance.py`, `bot/risk/`, `firebase/` (`git diff` vuoto).
- Cosa cambia nel codice (`conto_vero.py`):
  - `CAPITALE_MASSIMO` 1.000 → 10.000.000 (`:145-147`), quindi `VALORE_MASSIMO_PER_ORDINI` 2.000 → 20.000.000 (`:148`);
  - `_saldo_sopra` (`:995-1005`): il saldo USDT sopra il valore del bot di oltre lo 0,5% (almeno 1 USDT), in 3 letture a un minuto;
  - in `motivo_niente_ordini` (`:943-956`): `st["versamento"]` e la fase nuova (`_fase_dal_saldo`, motivo «versamento», `:649-650`);
    nessun motivo che fermi gli ordini; tolto quando il saldo torna nella tolleranza;
  - `parti_da_zero` toglie anche `versamento` e `saldo_sopra` (`:860`);
  - testi (`:58-66`, `:667-669`, `:958-962`).
- Invarianti coinvolti: il capitale massimo, il valore massimo per gli ordini, lo stop sul conto (−35% dal massimo), il pavimento del
  «riparti» (65%), il file del capitale come limite più basso.

### Checklist A–F

**A. Limiti fissi e interruttori**
- `bot/risk/hard_limits.py` invariato (`git diff` vuoto). **OK.**
- Nessun limite spostato in configurazione: `CAPITALE_MASSIMO` resta una costante con il test di guardia (`tests/test_conto_vero.py:174-175`);
  il file facoltativo c'era già. **OK.**
- Parametri della dashboard (`user_risk_settings`): non toccati. **NON APPLICABILE.**
- Limiti propri del conto vero: costanti nel codice, fuori da `hard_limits.py` (come prima, mappa sezione 14). Due valori cambiati con la
  decisione di Alessio scritta (`docs/decisioni_del_proprietario.md`, ultima sezione). **OK** per i valori.
- **PROBLEMA**: tre protezioni si indeboliscono senza che sia stato chiesto: lo stop si rimette a ogni versamento (C287), il pavimento
  del «riparti» salta con un versamento in attesa (C288), il file non limita più le perdite (C286).
- Pulsante che chiude tutto: non toccato (`conto_vero.py:111`, `:113`; `demo_binance.py:1391-1402`). **OK.**

**B. Ordini**
- Arrotondamenti, filtri, identificativi, «solo riduzione», leva e margine: codice non toccato. **OK.**
- La fase nuova del versamento usa `parti_da_zero`: annulla gli ordini, chiude a mercato con «solo riduzione» (`demo_binance.py:993-1003`,
  `:1570-1577`), rilegge il saldo, riapre. **OK** nel funzionamento; **PROBLEMA** nel quando: con il file ogni lunedì (C286).
- Stop per posizione: non applicabile (strategia a portafoglio). La protezione è lo stop sul conto: c'è ed è provato (V2), ma si rimette a
  ogni versamento (C287). **Decisione per Alessio.**

**C. Stato e resilienza**
- Chiavi nuove `versamento` e `saldo_sopra` nel file di stato; tolte alla fase nuova (`:860`) e quando il saldo torna (`:954-956`); lo
  stato perso le cancella con tutto il resto (`:684`). Il versamento viene dal saldo letto da Binance: Binance prevale. **OK.**
- Nessuna dipendenza nuova da Firebase; nessun errore nuovo delle interfacce. **OK.**
- Candele, flussi, orologio: **NON APPLICABILE.**

**D. Separazione fra paper, demo e conto vero**: non toccata (`motivo_spento` `:449-454`, indirizzo `:106-107`, `_url` `:170-176`). **OK.**

**E. Segreti**: nessuna chiave nuova; i log scrivono saldi, non segreti. Chiavi e regole di Firebase: da confermare con Alessio, come prima. **OK.**

**F. Test**
- `python3 -m pytest tests/ -q` (lanciato dal revisore sul working tree): **3141 passed in 178.35 s**, nessun fallimento.
- Test di guardia dei limiti aggiornati (`tests/test_conto_vero.py:174-175`, `tests/test_conto_vero_g1.py:70`).
- Due test nuovi del versamento (`tests/test_conto_vero_g1.py:219-267`).
- **PROBLEMA Basso (C292)**: tre mutazioni sopravvivono (sotto), nessun test con il file oltre i 3 minuti, nessun test dello stop o del
  pavimento con un versamento.

### Le prove del revisore

Nella copia della cartella di lavoro (`scratchpad/rev3dic_b/copia/tests/test_prove_3dic_b.py`, con il Binance finto `_Vero` dei test e
la classe di serie F5); `copia_head` con `conto_vero.py` di HEAD (`448f213`) per il confronto. 14 prove, tutte eseguite.

| Prova | Cosa | Esito con la modifica | Con HEAD |
|---|---|---|---|
| V1 | File 500, saldo 3.000; mercoledì perdita realizzata 150 | «versamento» (saldo 2.850 sopra il bot a 350); lunedì chiude tutto a mercato, fase nuova di **500** (perdita ricaricata) | nessun versamento; stessa fase; lunedì riduce a 350 |
| V1b | File 500, saldo 3.000, nessuna perdita, tre lunedì | ogni lunedì chiusura intera a mercato, 3 fasi | 1 fase, nessuna chiusura |
| V2 | Capitale 1.000, versati 500, poi stop (bot a 600, pavimento 650), poi «riparti» | **accettato** (capitale in attesa per il versamento); lunedì fase di 1.100 | — |
| V2b | Come V2 senza versamento | «riparti» rifiutato: «non sopra il 65%» | uguale |
| V3 | Versati 200, poi prelevati 500 | alla prima lettura sotto il versamento si toglie; poi prelievo; lunedì fase di 700 «prelievo»; nessuna chiave resta | — |
| V3b | Prelevati 300, poi versati 600 | alla prima lettura sopra il prelievo si toglie e gli ordini si riaprono; dopo 3 letture versamento; lunedì 1.300 | — |
| V4 | Utile di 60 sul saldo, riga dei redditi 4 minuti dopo | versamento falso, poi tolto da solo con la riga (capitale in attesa tolto) | — |
| V5 | Versamento con la versione non approvata, approvata giovedì | nessun ordine in settimana; lunedì 1.500 | — |
| V6 | Versamento da spento (posizioni aperte), poi riacceso | non visto da spento; visto da acceso; lunedì 1.500 | — |
| V7 | Versamento nell'ora degli ordini limite del lunedì | il resto a mercato parte come prima; lunedì dopo 1.500 | — |
| V8 | Versamento prima della prima fase | nessuna chiave; la prima fase prende 1.500 | — |
| V9 | Versamento in attesa, margine separato di giovedì | chiude tutto e riparte di giovedì con 1.500 e i pesi del lunedì (182) | — |
| V10 | Testi | log «tetto 1e+07»; `/conto_vero/avvio` «al massimo 1e+07»; stato «tetto 10000000» | «1000» |
| V11 | Massimo 1.300, poi bot a 900 (stop a 845), versati 10 | lunedì fase di 910: **stop a 591,5**, «dal massimo» 0% | stop resta a 845 |

Mutazioni (`scratchpad/rev3dic_b/mutazioni.py`, test del conto vero; base: 2 fallimenti che dipendono da git nella copia):
- W1 (il versamento non chiede la fase nuova): 1 test cade. W5 (`parti_da_zero` non toglie le chiavi): 1. W6 (una lettura basta): 4.
  W7 (limite 1e12): 9. W8 (il versamento ferma gli ordini): 3.
- **Sopravvivono**: W2 (nessuna tolleranza verso l'alto), W3 (il saldo tornato non toglie il versamento), W4 (controllo del versamento
  anche con un prelievo in attesa).

### Problemi

**C286 — Alto — `bot/portafoglio/conto_vero.py:943-956`, `:995-1005`, `:649-650`, `:660`**
- Cosa fa il codice: il versamento è «saldo USDT sopra il valore del bot» (capitale più redditi). Con il file `ops/conto_vero_capitale`
  più basso del saldo il capitale è il file, e il saldo è sempre sopra: per il codice è sempre un versamento.
- Guasto concreto (prove V1 e V1b, confronto con HEAD):
  - Alessio scrive 500 nel file, il portafoglio ha 3.000 USDT; la fase parte con 500;
  - tre minuti dopo il bot segna «versamento» (falso: nessuno ha versato niente);
  - ogni lunedì chiude tutto a mercato e riapre da zero: con le spese delle prove (0,05% a mercato, 0,02% limite, scarto 0,02%) circa lo
    0,2% del capitale a settimana, circa il 10% l'anno (stima del revisore);
  - se la settimana perde 150, il lunedì dopo la fase riparte da 500: la perdita si ricarica dal resto del conto. Ogni settimana fino al
    −35% e poi di nuovo 500: le perdite non hanno più un limite oltre il saldo. Con HEAD lo stop chiudeva a 325 (65% di 500) e il
    «riparti» sotto il pavimento era rifiutato.
- Lo stesso succede con un saldo sopra 10 milioni (il limite tecnico), che oggi non è realistico.
- Il file oggi non c'è (`ops/` senza `conto_vero_capitale`), ma il codice, `docs/conto_vero.md:11-12` e la scheda dicono che è un limite
  più basso che si può usare.
- Correzione suggerita alla sessione principale:
  - misurare il versamento come denaro entrato da fuori: saldo di adesso meno (saldo letto all'inizio della fase,
    `cr["saldo_usdt_letto"]`, più i redditi), oltre la tolleranza; oppure dalle righe `TRANSFER` dei redditi (già sommate in
    `non_contati`, `:740-741`);
  - nessuna fase nuova per un versamento quando la fase è limitata dal file (`limitato_dal_tetto`): il capitale non cambierebbe;
  - oppure togliere il file, se Alessio dice che non serve più;
  - test: V1 e V1b (file 500, saldo 3.000: perdita di 150, lunedì stessa fase e nessuna chiusura; tre lunedì, una fase).

**C287 — Alto — `bot/portafoglio/demo_binance.py:1015-1016` (in `parti_da_zero`), `conto_vero.py:943-956`**
- Cosa fa il codice: ogni fase nuova rimette `capitale_iniziale` e il massimo dello stop al capitale nuovo (`_fissa_massimo(...,
  nuova_serie=True)`). Una fase nuova parte anche per un versamento di poco più dello 0,5% del valore (5 USDT su 1.000).
- Guasto concreto (prova V11):
  - capitale 1.000, il conto sale a 1.300 (massimo), poi scende a 900: stop a 845 (−35% da 1.300);
  - Alessio versa 10 USDT; il lunedì il bot chiude tutto e riparte con 910;
  - lo stop ora è a 591,5 (−35% da 910): 253 USDT di perdita in più prima che il bot chiuda. Rispetto al massimo vero (1.310 con i 10
    versati) il bot chiuderebbe a −55%.
- Anche un versamento falso lo fa (C286 con il file; premi e rimborsi oltre lo 0,5%, C290; un utile scritto in ritardo a cavallo del
  lunedì, V4).
- Il prelievo fa la stessa cosa dal 28 novembre (`reports/2026-11-28-conto-vero-G1.md`), e non era scritto.
- La regola di Alessio (1° novembre): «chiude tutto a −35% dal massimo del conto». Con questo codice basta un versamento per spostarla.
- Correzione suggerita (la sceglie Alessio, poi un test con V11):
  - (a) consigliata: al lunedì il versamento si aggiunge al capitale, a `capitale_iniziale` e al massimo, senza chiudere niente; il
    ribilancio normale ingrandisce le posizioni. Costa meno (C290) e lo stop resta dov'era più il versamento. Per il prelievo lo stesso,
    togliendo;
  - (b) se resta la fase nuova: il massimo della fase nuova = il massimo di prima più il versamento, il pavimento sul capitale di prima
    più il versamento.

**C288 — Medio (decisione per Alessio) — `bot/portafoglio/conto_vero.py:808-817`, `demo_binance.py:1521`**
- Cosa fa il codice: il «riparti» sotto il pavimento del 65% è rifiutato, salvo con un capitale in attesa. Il conto vero tiene il
  pavimento solo se il capitale in attesa viene da un prelievo; un versamento in attesa lo toglie.
- Guasto concreto (V2 e V2b): capitale 1.000, Alessio versa 500, poi le posizioni perdono 400 e lo stop chiude (il bot vale 600, sotto
  650). Con il versamento il «riparti» è accettato e il lunedì il conto riparte con 1.100; senza, è rifiutato. Su 1.500 messi, dopo il
  secondo stop (65% di 1.100) la perdita è 785, il 52%.
- La regola dell'8 novembre: sotto il pavimento serve la sua richiesta. Un versamento è un gesto suo, ma non dice «riparti sotto il
  pavimento»; e un versamento visto prima dello stop resta valido anche se era falso (da fermo il controllo non gira).
- Correzione: in `_riparti_ammesso` trattare «versamento» come «prelievo» (il pavimento resta) finché Alessio non decide altro; test V2.

**C289 — Medio (decisione per Alessio e per backtest-auditor) — `bot/portafoglio/conto_vero.py:145-148`**
- Il tetto di 1.000 era anche la taglia provata: la revisione delle prove di F5 dice PASS tecnico «per quella taglia»
  (`docs/conto_vero.md:16-18`; `audits/reports/2026-11-27-F5_CONTO_VERO.md`).
- Senza tetto il bot userà qualunque saldo. Sopra 1.000 nessuno ha misurato lo scarto di prezzo sulle monete piccole di F5 (fino al 44%
  del capitale su una moneta), gli scaglioni di leva di Binance (ordini rifiutati, F5 eseguita a metà), il resto a mercato dopo l'ora.
- Non è un errore del codice: è la decisione di Alessio. Ma deve sapere che la prova copre 1.000 USDT.
- Proposta: chiedere a backtest-auditor F5 a 2.500, 5.000 e 10.000 USDT come la esegue il bot, oppure tenere un tetto alla taglia
  provata e alzarlo quando la prova c'è.

**C290 — Basso — `bot/portafoglio/conto_vero.py:165-167`, `:943-956`, `:134-135`**
- Un versamento piccolo costa una chiusura intera: 6 USDT versati su 1.000 fanno chiudere 2.000 di posizioni a mercato e riaprirle;
  circa 1,2-1,5 USDT di spese in più del ribilancio normale (stima del revisore con le spese delle prove), un quarto del versamento.
- Premi e rimborsi che non contano nel valore (`REDDITI_DEL_CONTO`) si sommano nel saldo; dopo mesi passano lo 0,5% e fanno un
  «versamento».
- Nessun segno del versamento fuori dal log: niente allarme, niente telefono; `/conto_vero/capitale_in_attesa` la dashboard non lo mostra.
  Alessio versa e non vede niente fino al lunedì; un versamento falso nessuno lo vede.
- Correzione: una soglia più alta per il versamento (per esempio il 5% del capitale o 50 USDT), una riga visibile (stato o avviso una
  volta al telefono); con la correzione (a) di C287 il costo sparisce.

**C291 — Basso — testi**
- `conto_vero.py:893`, `:896` (log «tetto 1e+07»), `:666` (nota di `/conto_vero/capitale_in_attesa`), `:1094` (errore del ribilancio),
  `:1119-1120` (`/conto_vero/avvio`: «al massimo 1e+07»): il formato `:g` scrive 10 milioni come `1e+07`.
- `scripts/state_snapshot.py:946`: lo stato scrive «tetto $10,000,000» per una cosa che non è più un tetto.
- Docstring rimasti al tetto: `conto_vero.py:54-56` («Saldo sopra il tetto: il conto lavora con il tetto»), `:632`, `:884`.
- `docs/conto_vero.md:15` («Il codice esegue F5 con il tetto di 1.000 USDT»); `:60-61` (lettera b: «capitale al massimo 300», «valore
  massimo 600»); `:64-65` (lettera c: «Un versamento non si usa da solo»): la lista delle decisioni sì o no dice il contrario del codice
  (si aggiunge a C281). Manca la riga del diario del pomeriggio (`:158-166`).
- Test con i commenti al contrario: `tests/test_conto_vero.py:412-413` («250 USDT versati non diventano posizioni»),
  `tests/test_conto_vero_g1.py:284` («un versamento di 10: non si usa da solo»). Passano solo perché leggono il saldo una volta.

**C292 — Basso — test**
- Mancano: il file con più di 3 letture (V1, V1b), lo stop dopo un versamento (V11), il «riparti» con un versamento in attesa (V2), il
  versamento che si toglie (V4, mutazione W3), la tolleranza verso l'alto (W2), il versamento con un prelievo in attesa (W4).

**182 — si allarga, Basso — `demo_binance.py:1687-1688`, `conto_vero.py:1051-1060`**
- V9: con un versamento in attesa, un margine separato trovato di giovedì fa chiudere tutto e ripartire di giovedì, con i pesi del lunedì.
  Prima succedeva con un prelievo in attesa (prova R4 di stamattina); ora anche con un versamento.

### Invarianti modificati

- **Capitale**: da «al massimo 1.000 USDT» a «tutto il saldo USDT dei future» (limite tecnico 10 milioni). Decisione di Alessio.
- **Valore massimo per gli ordini**: da 2.000 a 20 milioni: di fatto tolto. Decisione di Alessio.
- **Nuovo**: un versamento (saldo sopra il valore del bot di oltre lo 0,5%, almeno 1 USDT, in 3 letture) fa partire una fase nuova alla
  decisione dopo: chiude tutto, rilegge il saldo, riparte. Prima il versamento restava fuori.
- **Indeboliti senza che sia stato chiesto** (da correggere o da far decidere):
  - lo stop −35% dal massimo si rimette a ogni versamento (C287);
  - il pavimento del 65% per il «riparti» salta con un versamento in attesa (C288);
  - il file come limite più basso non limita più le perdite (C286).
- Invariati: demo, limiti fissi, pulsanti, indirizzi, `DRY_RUN`, approvazione della versione, ordine dei giri.

### Decisioni per Alessio

1. **Quanto capitale senza prova**: la prova di F5 regge a 1.000 USDT. Senza tetto il bot userà anche 5.000 o 50.000, mai provati. Tenere
   un tetto alla taglia provata, o chiedere la prova a taglie più grandi prima? (C289)
2. **Un versamento deve spostare lo stop?** Oggi 10 USDT versati spostano lo stop di 253 USDT più in basso (V11). Proposta: no; il
   versamento si aggiunge al capitale e al massimo senza chiudere. Lo stesso per il prelievo. (C287)
3. **Un versamento vale come «capitale nuovo» per ripartire dopo uno stop sotto il 65%?** (C288)
4. **Versamento minimo** per usarlo (proposta: 5% del capitale o 50 USDT), e un avviso quando lo vede. (C290)
5. **Il file `ops/conto_vero_capitale` serve ancora?** Se no, si toglie e C286 sparisce. Se sì, il limite deve limitare.
6. **Aspettare il lunedì** (fino a 7 giorni) per usare un versamento va bene? Le alternative comprano a metà settimana.
7. Restano quelle di stamattina: capitale minimo per F5 (C285), il prelievo e lo stop (C283), i pesi controllati solo al lunedì (180), le
   attese fino al lunedì (181), la lista delle decisioni da riscrivere (C281, ora anche b e c).

### Domande aperte

1. I premi di Binance (`WELCOME_BONUS`, buoni, rimborsi delle commissioni) entrano nel `walletBalance` della riga USDT? Se sì, il bot li
   usa dal lunedì dopo come un versamento. Non si vede dal codice: da guardare sul conto di Alessio o chiedere a lui.
2. Per la sessione principale: quale correzione di C286 (misura dal saldo della fase più i redditi, righe `TRANSFER`, o togliere il file)?
   E per C287 la (a) o la (b)? La (a) cambia `parti_da_zero` anche per il prelievo: serve un giro di revisione nuovo.
3. Il «limite tecnico» di 10 milioni deve fermare anche un saldo letto 2-3 volte più grande del vero? Se sì, serve il confronto fra due
   numeri della stessa risposta (risposta 1 del riepilogo); 10 milioni da solo no.

### Cosa manca per l'accensione con soldi veri

Tutto quello della revisione di stamattina (54 parte ii Alto; C281, C283, C285, 70, 180, 181 Medi; 78, 182, 217, 221, 271-273, 275, C282,
C284 Bassi; regole di Firebase pubblicate e pulsanti provati; margine di mantenimento delle monete di F5; prove S1b, S2b, S4 e
`mutazioni2.py` rifatte; revisione nuova sul commit dell'accensione), più C286 e C287 (Alti), C288 e C289 (Medi), C290-C292 (Bassi).


## Secondo giro (3 dicembre 2026, sera)

### Riepilogo e verdetto

**APPROVE con una condizione per il commit (conto spento); REQUEST CHANGES per l'accensione.**

- La condizione (**C294**, Medio): il test nuovo dice di provare che il versamento «sposta lo stop», ma non lo prova. Tolta la riga che
  sposta il massimo (mutazione X2), o rimessa la regola di prima che azzera il massimo come una fase nuova (X15, cioè C287 di nuovo),
  la suite passa lo stesso. Va corretto nello stesso commit con la prova V11 (sotto). Senza: REQUEST CHANGES.
- Le correzioni del primo giro funzionano: **C286 chiuso** (V1, V1b: con il file, una fase sola e nessuna chiusura), **C287 chiuso per
  il versamento** (V11: 10 USDT versati, lo stop passa da 845 a 851,5, non a 591,5), **C288 chiuso** (V2: «riparti» sotto il
  pavimento rifiutato anche con un versamento in attesa), la parte del costo di **C290** sparita (nessuna chiusura per un versamento).
- Nuovo **C293** (Medio, per l'accensione): il versato si misura come «saldo meno capitale più redditi» e conta come versamento anche un
  reddito che il bot non ha ancora letto. Poi i redditi lo contano una seconda volta, il bot vale più del saldo vero e il lunedì dopo
  scatta un «prelievo» falso: chiude tutto e rimette lo stop (V4b, V9b, V12).
- **C287 per il prelievo resta Alto** (V16: 10 USDT prelevati spostano lo stop da 845 a 578,5). Esiste dal 28 novembre (`34989ea`), il
  conto è spento: non serve correggerlo prima di questo commit, ma non è una voce facoltativa del backlog. Va corretto prima
  dell'accensione.
- Suite: `python3 -m pytest tests/ -q` **3142 passed** in 172,6 s; `python3 -m pytest research/src/tests -q` 3142 passed, 9 skipped in
  400 s (lanciate dal revisore sul working tree).

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, working tree non committato sopra `e3cf3d6` (percorso in HEAD `448f213`).
- Impronte (md5, prime 8 cifre; invariate dall'inizio alla fine della revisione):
  - `bot/portafoglio/conto_vero.py` **b0966671** (primo giro a8eade6f, HEAD 92d0ba3e);
  - `tests/test_conto_vero_g1.py` **d15f1a04** (primo giro d6d295d3); `tests/test_conto_vero.py` 7bd32056 (uguale al primo giro);
  - `docs/conto_vero.md` 37f5613a, `docs/decisioni_del_proprietario.md` 108240eb, `CLAUDE.md` 504d2795;
  - uguali al primo giro: `SchedaStrategia.tsx` aa7b1fec, `strategie.ts` 4047ccb8;
  - invariati rispetto a HEAD: `bot/main.py` 6448c1a2, `bot/portafoglio/demo_binance.py` 3cac1aeb, `bot/risk/`, `bot/config.py`,
    `firebase/` (`git diff` vuoto).
- Cosa cambia rispetto al primo giro (`conto_vero.py`):
  - `_fase_dal_saldo` (`:631-669`): niente più motivo «versamento»; il testo del log dice «tutto» senza il file;
  - controllo del versamento (`:976-992`): solo senza prelievo e **senza il file** nella fase (`cr["limite_del_file"] is None`,
    `:981`); con il file le chiavi si tolgono (`:990-992`);
  - `parti_da_zero` (`:850-871`): se c'è un versamento e nessuna fase nuova in attesa, prima `_aggiungi_versamento` (`:853-854`);
  - `_aggiungi_versamento` (`:873-903`): rilegge il conto, versato = saldo USDT − (capitale + redditi della fase) (`:883-884`); oltre la
    tolleranza lo aggiunge al capitale, a `saldo_usdt_letto`, a `valore_vero_all_avvio`, a `versamenti`, al capitale di partenza
    (`:895`) e al massimo dello stop (`:896`, stessa serie), salva; nessuna chiusura;
  - testi con le migliaia (`:994`, `:996-998`, `:1130`, `:1156`).
- Invarianti coinvolti: stop sul conto (−35% dal massimo), pavimento del «riparti» (65% del capitale di partenza), file come limite più
  basso, capitale della fase.

### Checklist A–F (secondo giro)

**A.** `bot/risk/hard_limits.py` invariato: **OK**. Limiti del conto vero costanti con test di guardia (`tests/test_conto_vero.py:174-175`):
**OK**. Parametri della dashboard: **NON APPLICABILE**. Stop e pavimento con un versamento: ripristinati (V2, V2c, V11) **OK**; con un
prelievo lo stop si rimette ancora (C287, V16) **PROBLEMA** (Alto per l'accensione). Pulsante: non toccato **OK**.

**B.** Ordini: il versamento non chiude più niente; il ribilancio di sempre apre con il capitale nuovo (V2c, V3b, V5-V7, V11, V13).
Filtri, identificativi, «solo riduzione», leva e margine: non toccati. **OK**. Stop per posizione: non applicabile (strategia a
portafoglio); la protezione è lo stop sul conto, provato (V2c: a 980 niente, a 970 chiude, stop a 975 = 65% di 1.500).

**C.** Stato: file, `/conto_vero/massimo` e `/conto_vero/conto_ridotto` coerenti subito, anche dopo un riavvio (V13); `/conto_vero/stato`
in ritardo fino all'ora dopo (V13b, **C295** Basso). Binance prevale: il versato si rilegge alla decisione, non si usa quello visto
prima (V3, V4, V14). **PROBLEMA**: i redditi non ancora letti diventano versato e poi si contano due volte (**C293**). Un errore di
lettura del saldo alla decisione lascia tutto com'era e si riprova alla decisione dopo (`:881-882`): **OK**.

**D.** Separazione: non toccata (`motivo_spento`, indirizzo, `_url`). **OK**.

**E.** Segreti: nessuna chiave nuova, i log scrivono solo saldi. **OK**.

**F.** Test: 3142 passed. I tre test nuovi prendono la guardia del file (X1) e il capitale di partenza (X3), **non** il massimo (X2,
X15): **PROBLEMA** (C294, la condizione). Altre mutazioni che sopravvivono: C292.

### Le prove del secondo giro

Nella copia della cartella di lavoro (`scratchpad/rev3dic_c/copia/tests/test_prove_3dic_c.py`, Binance finto `_Vero`, F5 di serie;
`conto_vero.py` b0966671, `test_conto_vero_g1.py` d15f1a04). 23 prove, tutte eseguite, tutte passate (dove c'è un'attesa scritta).

| Prova | Cosa | Esito |
|---|---|---|
| V1 | File 500, saldo 3.000, perdita di 150 il mercoledì | nessun versamento; il lunedì la stessa fase, capitale 500, nessuna chiusura, ordini che riducono verso 350 |
| V1b | File 500, saldo 3.000, tre lunedì | una fase, nessuna chiusura |
| V2 | Versati 500 (in attesa), stop con il bot a 600, «riparti» | **rifiutato**: «il conto vale 600,00, non sopra il 65% del capitale di partenza (1.000)»; il lunedì resta fermo, nessuna apertura |
| V2b | Come V2 senza versamento | rifiutato, uguale |
| V2c | Versati 500, aggiunti il lunedì (1.500), poi perdite | stop a 975: a 980 niente, a 970 chiude («−35,3% dal massimo»); capitale di partenza 1.500 |
| V3 | Versati 200, poi prelevati 500 | alla prima lettura sotto il versamento si toglie; dopo tre il prelievo; lunedì fase nuova di 700 «prelievo», chiude tutto, chiavi pulite |
| V3b | Prelevati 300, poi versati 600 | il prelievo si toglie alla prima lettura sopra; dopo tre il versamento; lunedì 1.300 nella stessa fase, nessuna chiusura, massimo e capitale di partenza 1.300 |
| V4 | Utile di 60 scritto nei redditi 4 minuti dopo | versamento falso, tolto da solo quando la riga arriva |
| V4b | Versati 500; utile di 60 realizzato 30 s prima della decisione | capitale **1.560** (versato 560); quando i redditi leggono l'utile, «prelievo» falso; il lunedì dopo **chiude tutto**, fase nuova «prelievo» |
| V5 | Versamento con la versione non approvata, approvata giovedì | nessun ordine in settimana; lunedì 1.500 senza chiusure |
| V6 | Versamento da spento, poi riacceso | non visto da spento, visto da acceso; lunedì 1.500 senza chiusure |
| V7 | Versamento nell'ora degli ordini limite | il resto a mercato come prima (capitale 1.000); il lunedì dopo 1.500 senza chiusure |
| V8 | Versamento prima della prima fase | nessuna chiave; la prima fase prende 1.500 |
| V9 | Versamento in attesa e margine separato il giovedì | chiusa solo la moneta separata; **il giovedì** il versamento entra (1.500) e il ribilancio apre con i pesi del lunedì (182) |
| V9b | Come V9, la chiusura della moneta realizza 60 | capitale 1.560 il giovedì; poi «prelievo» falso; il lunedì chiude tutto, fase nuova «prelievo» (C293) |
| V11 | Massimo 1.300, bot a 900 (stop 845), versati 10 | lunedì: capitale 1.010, capitale di partenza 1.010, massimo 1.310 (file e Firebase, stessa serie), **stop 851,5** |
| V12 | Redditi illeggibili per tutta la settimana, funding +20 nel saldo | versamento falso di 20 aggiunto il lunedì (1.020); quando i redditi tornano, «prelievo» falso; il lunedì dopo chiude tutto (C293) |
| V13 | Versati 500, poi un riavvio (istanza nuova, stesso file e Firebase) | file, `/conto_vero/massimo`, `/conto_vero/stato`, `/conto_vero/conto_ridotto` tutti a 1.500 (stop 975), anche dopo il riavvio |
| V13b | Come V13 con la valutazione dell'ora 10 minuti prima della decisione | file e `/conto_vero/massimo` a 1.500 subito; `/conto_vero/stato` resta a capitale 1.000, stop 650 per 54 minuti (C295) |
| V14 | Massimo 1.300, versati 200 (in attesa), stop a 830, «riparti» (sopra 650), lunedì | lunedì: capitale 1.200, capitale di partenza 1.200, massimo 830 + 200 = 1.030; stop 780 (65% di 1.200) |
| V15 | Versamento in attesa, poi 800 nel file | lunedì fase nuova di 800 «numero nuovo nel file», chiude tutto, chiavi pulite |
| V16 | Massimo 1.300, bot a 890, **prelevati 10** | lunedì chiude tutto, massimo 890, **stop da 845 a 578,5** (C287, parte del prelievo) |
| V18 | File 5.000, saldo 1.000, versati 2.000 | capitale resta 1.000; nessuna riga nel log, nessun avviso (C297) |

Mutazioni (`scratchpad/rev3dic_c/mutazioni_c.py`; test del conto vero `test_conto_vero_g1.py`, `test_conto_vero.py`,
`test_conto_vero_f5.py`, `test_portafoglio_audit.py`; base: 2 fallimenti che dipendono da git nella copia, tolti dal conto):

| Mutazione | Test che cadono |
|---|---|
| X1 senza la guardia del file | 1 (`test_capitale_con_il_file_un_saldo_piu_alto_non_e_un_versamento`) |
| **X2 il massimo non si sposta** | **0** |
| X3 il capitale di partenza non si sposta | 1 |
| X4 il versamento non si aggiunge mai | 1 |
| X5 nessuna tolleranza alla decisione | 0 |
| X6 nessuna tolleranza verso l'alto | 0 |
| X7 il saldo tornato non toglie il versamento | 0 |
| X8 versamento controllato anche con un prelievo in attesa | 0 |
| X9 una lettura sola basta | 2 |
| X10 `parti_da_zero` non toglie le chiavi | 0 |
| X11 si aggiunge anche con una fase nuova in attesa | 0 |
| X12 `valore_vero_all_avvio` non spostato | 0 (innocua: lo scarto non conta nel conto vero, `_valori` `:841-848`) |
| X13 capitale in memoria non aggiornato | 1 |
| X14 il versamento chiude tutto (fase nuova) | 1 |
| **X15 massimo dal capitale nuovo, serie nuova (C287 di nuovo)** | **0** |

### Problemi del secondo giro

**C294 — Medio (condizione per il commit) — `tests/test_conto_vero_g1.py:252`**
- Cosa fa il test: `assert float(st["massimo"]) >= massimo + 100.0`. Nel test il conto è al suo massimo (280) quando arriva il
  versamento; dopo la decisione la valutazione dell'ora (`demo_binance.py:2093`) porta il massimo al valore di adesso (380) anche senza
  `_aggiungi_versamento`. Con «maggiore o uguale» la condizione passa sempre.
- Guasto concreto: chi un giorno riporta il versamento a una fase nuova, o cambia `:896`, rimette C287 (Alto: 10 USDT versati spostano
  lo stop di 253 USDT, V11 del primo giro) e la suite resta verde (X2, X15).
- Correzione suggerita alla sessione principale: aggiungere la prova V11 come test (massimo 1.300, bot a 900, versati 10; dopo la
  decisione `st["massimo"] == 1310`, `/conto_vero/massimo` 1.310 con lo stesso `dal`, `stop_a` 851,5 dopo la valutazione); oppure nel
  test di adesso far scendere il conto sotto il massimo prima del versamento e usare l'uguale. Il test deve cadere con X2 e con X15.

**C293 — Medio (per l'accensione) — `bot/portafoglio/conto_vero.py:883-884`, `:718`, `:756-762`; `demo_binance.py:1688`**
- Cosa fa il codice: alla decisione versato = saldo USDT − (capitale + redditi letti). I redditi si leggono fino a un minuto prima
  (`:718`), una volta al minuto, e con un errore restano quelli di prima (`:756-762`). Tutto quello che è nel saldo ma non ancora nei
  redditi diventa «versato» ed entra nel capitale. Quando la lettura dei redditi lo trova, lo conta di nuovo: il valore del bot supera il
  saldo vero.
- Guasti concreti:
  - V12: la lettura dei redditi fallisce per la settimana (c'è l'allarme `redditi`), il funding porta il saldo a +20: versamento falso,
    il lunedì il capitale diventa 1.020; tornata la lettura, il bot vale 1.040 contro 1.020 veri: «prelievo» falso; il lunedì dopo chiude
    tutto a mercato e riparte, e lo stop si rimette (C287, prelievo). Con HEAD non succede niente (letto nel codice di `448f213`, non provato: il versamento restava fuori).
  - V9b: con un versamento in attesa, una moneta a margine separato si chiude (utile 60) e il giro dopo (30 s, prima che i redditi la
    leggano) parte la decisione (`ultimo_giorno = 0`, `demo_binance.py:1688`): versato 560, poi «prelievo» falso, poi chiusura intera.
  - V4b: lo stesso con un utile realizzato 30 s prima della decisione del lunedì (righe che Binance scrive in ritardo, il motivo dei 15
    minuti riletti, `:138-141`).
  - Con un reddito negativo non letto succede il contrario: versato più piccolo, poi un «versamento» falso che si aggiunge il lunedì dopo
    e alza lo stop di troppo per una settimana.
- Correzione suggerita: misurare il versato dalle righe `TRANSFER` in USDT dei redditi (già sommate in `non_contati`, `:739-741`), cioè
  il denaro entrato davvero, al massimo il saldo meno il valore del bot: `versato = min(saldo − base, TRANSFER non ancora aggiunti)`;
  e niente versamento se l'ultima lettura dei redditi è fallita (`st["redditi"]["errori"] > 0`). Test: V12 e V9b (nessuna fase nuova
  il lunedì dopo). Toglie anche premi e rimborsi dal versato (C290).

**C295 — Basso — `demo_binance.py:2088-2104`, `conto_vero.py:873-903`**
- Dopo il versamento il file e `/conto_vero/massimo` sono giusti subito; `/conto_vero/stato` (capitale di partenza, massimo, stop,
  capitale) si riscrive solo alla valutazione dell'ora: fino a 59 minuti la dashboard e lo «stato» mostrano lo stop di prima (V13b: 650
  invece di 975). Lo stop vero usa il file: nessun ordine sbagliato.
- Correzione: in `_aggiungi_versamento` togliere `ultima_valutazione` (come fa `parti_da_zero` del demo, `:1017`), così la valutazione
  parte nello stesso giro.

**C296 — Basso (prima dell'accensione) — `dashboard/app/lib/conti.ts:130` e seguenti, `/conto_vero/giorni`**
- Prima il versamento faceva una fase nuova (la serie ripartiva). Ora resta nella stessa fase: il valore di fine giorno salta del versato.
  La dashboard calcola «oggi», «7 giorni» e i giorni in su dal valore del giorno prima: 500 versati su 1.000 diventano «+50% oggi».
- Correzione: scrivere i versamenti in un ramo (già in `conto_ridotto.versamenti`) e toglierli nei conti della dashboard, oppure
  scrivere nei giorni il valore senza il versato. Da fare prima che i numeri del conto vero vadano ad Alessio ogni lunedì.

**C297 — Basso — `conto_vero.py:981`**
- La guardia guarda se nella fase c'è un file, non se il file la limita davvero. Con il file più alto del saldo (5.000 su 1.000) un
  versamento non si usa mai e niente lo dice (V18). È il verso prudente (meno soldi in gioco) ed è scritto in `docs/conto_vero.md`
  (lettera c), ma Alessio può aspettarsi il contrario («al massimo 5.000»).
- Correzione: guardia su `cr["limitato_dal_tetto"]`, o versato al massimo fino al file (`min(versato, limite − capitale)`); in ogni
  caso una riga nel log quando un versamento si ignora per il file.

**Stato dei problemi del primo giro**
- **C286 chiuso** (V1, V1b; X1 preso dal test nuovo).
- **C287 chiuso per il versamento** (V11, V2c, V13); **aperto, Alto, per il prelievo** (V16; `demo_binance.py:1015-1016` con la fase
  nuova del prelievo): non prima di questo commit, ma prima dell'accensione. Correzione suggerita: alla decisione dopo un prelievo
  togliere il prelevato da capitale, capitale di partenza e massimo senza chiudere (il ribilancio riduce le posizioni); oppure tenere la
  fase nuova con massimo = massimo di prima − prelevato e capitale di partenza = quello di prima − prelevato. Con un test come V16.
- **C288 chiuso** (V2: il pavimento resta, nessun capitale in attesa da un versamento).
- **C289** aperto, Medio (decisione: la taglia provata è 1.000).
- **C290** in parte: il costo della chiusura è sparito; restano premi e rimborsi oltre lo 0,5% presi come versamento (con C293 corretto
  dalle righe `TRANSFER` spariscono) e nessun segno visibile del versamento oltre il log e `conto_ridotto.versamenti`. Basso.
- **C291** in parte, Basso: restano `conto_vero.py:665` (nota «al massimo 1e+07» in `/conto_vero/capitale_in_attesa`), `:929` (log
  «tetto 1e+07»), la docstring `:54-56` («Saldo sopra il tetto: il conto lavora con il tetto»), `scripts/state_snapshot.py:946` («tetto
  $10,000,000»), `docs/conto_vero.md:16` («Il codice esegue F5 con il tetto di 1.000 USDT») e la riga del diario del pomeriggio;
  i commenti dei test `tests/test_conto_vero.py:413` («250 USDT versati non diventano posizioni»: vero solo perché c'è il file) e
  `tests/test_conto_vero_g1.py:303` («un versamento di 10: non si usa da solo»: vero solo perché la decisione arriva dopo una lettura).
- **C292** in parte, Basso: sopravvivono X5, X6, X7, X8, X10, X11.
- **182** Basso, cambiato: con un versamento in attesa il margine separato fa entrare il versamento il giovedì con i pesi del lunedì
  (V9), senza più la chiusura intera; con un utile nella chiusura porta a C293 (V9b).

### Invarianti modificati (secondo giro, rispetto al primo)

- **Versamento**: niente più fase nuova. Alla decisione dopo si aggiunge al capitale, al capitale di partenza (pavimento del 65%) e al
  massimo dello stop, senza chiudere. Con il file nella fase non conta.
- **Stop sul conto e pavimento**: con un versamento tornano come la regola di Alessio (−35% dal massimo vero più il versato; pavimento
  sul capitale più il versato). Con un prelievo lo stop si rimette ancora (C287).
- **Prelievo**: invariato (fase nuova alla decisione dopo, chiude tutto, massimo rimesso).
- Invariati: limiti fissi, demo, pulsanti, indirizzi, `DRY_RUN`, approvazione della versione, ordine dei giri, i 10 milioni tecnici.

### Decisioni per Alessio (secondo giro)

1. Un **prelievo** deve rimettere lo stop al saldo nuovo? Oggi 10 USDT prelevati lo spostano da 845 a 578,5 (V16). Proposta: no, come il
   versamento. (C287)
2. Quanto capitale senza prova: la prova di F5 regge a 1.000 USDT. (C289, come al primo giro)
3. Con il file più alto del saldo, un versamento va usato fino al file o ignorato? (C297)
4. Un versamento può entrare a metà settimana quando il bot sistema una moneta a margine separato? (182)
5. Restano: capitale minimo per F5 (C285), il prelievo e lo stop sul valore del bot (C283), i pesi controllati solo al lunedì (180), le
   attese fino al lunedì (181), la lista delle decisioni da riscrivere (C281).

### Domande aperte (secondo giro)

1. I premi di Binance (`WELCOME_BONUS`, buoni, rimborsi delle commissioni) entrano nel `walletBalance` della riga USDT? Se sì, oggi il
   bot li prende come un versamento oltre lo 0,5%. Da guardare sul conto di Alessio o chiedere a lui. (Uguale al primo giro.)
2. Per la sessione principale: per C293, il versato dalle righe `TRANSFER` (consigliato) o solo la guardia sui redditi letti? E per il
   prelievo (C287): stessa strada del versamento (togliere senza chiudere) o fase nuova con il massimo portato avanti?
3. Il limite tecnico di 10 milioni deve fermare anche un saldo letto 2-3 volte più grande del vero? (Uguale al primo giro.)

### Cosa manca per l'accensione con soldi veri (aggiornato)

Alti: 54 (ii), C287 (prelievo). Medi: 70, 180, 181, C281, C283, C285, C289, C293. Bassi: 78, 182, 217, 221, 271-273, 275, C282, C284,
C290-C292, C295-C297. Fuori dal codice: regole di Firebase pubblicate e pulsanti provati; la «solo riduzione» sotto il minimo vista sul
demo; margine di mantenimento delle monete di F5; prove S1b, S2b, S4 e `mutazioni2.py` rifatte; revisione nuova sul commit
dell'accensione.

## Terzo giro (3 dicembre 2026, notte)

### Riepilogo e verdetto

**APPROVE per il commit (conto spento, `DRY_RUN` vero, niente riavvio); REQUEST CHANGES per l'accensione.**

- Le due correzioni fanno quello che dicono, per il caso semplice:
  - **C287 per il prelievo, chiuso per un prelievo solo**: 10 USDT prelevati da 900 (massimo 1.300) lasciano lo stop a 835,61 (prima
    del cambio 578,5); file, `/conto_vero/massimo` (stessa serie), `/conto_vero/stato` e `/conto_vero/conto_ridotto` uguali subito
    dopo la decisione e dopo un riavvio (W1). Provati anche il prelievo da fermo con «riparti» (W5), il prelievo che porta il saldo sotto
    il pavimento (W6), il prelievo più grande del capitale di partenza (W7): nessuno stop sbagliato.
  - **C293 chiuso**: con il versato preso dai movimenti letti non c'è più il «prelievo» falso di V4b, V9b e V12 (rifatte: capitale
    1.500, nessuna fase nuova il lunedì dopo); una perdita non letta alla decisione fa entrare il versato in due volte (W11: 440, poi 60).
  - **C294 chiuso** (condizione del secondo giro): il test della prova V11 è nel commit `4ec7d7e` e cade con X2 e X15 (provato).
- Nessun problema Bloccante o Alto nuovo. Tre **Medi nuovi per l'accensione**, tutti nel calcolo del prelievo:
  - **C298**: due prelievi nella stessa settimana: il secondo non conta (la stima del prelevato resta quella della prima lettura). Al
    lunedì il bot apre le posizioni e le richiude subito con lo stop; dal massimo resta fermo e il «riparti» è rifiutato (W2, W2b).
  - **C299**: prelievo in attesa e un numero più basso scritto nel file: la fase resta «prelievo» e lo stop di prima viene portato sul
    capitale del file: stop subito e «riparti» rifiutato (W3).
  - **C300** (decisione per Alessio): il versamento si aggiunge, il prelievo riduce in proporzione. Le due regole non sono una l'inverso
    dell'altra: versare e poi prelevare la stessa somma mentre il conto è in perdita abbassa lo stop (W4: da 845 a 708); dopo un
    prelievo in guadagno il pavimento del «riparti» scende sotto quello di oggi (W14: 325 invece di 650).
- Rispetto al commit di adesso (`b0966671`) il codice nuovo protegge di più in ogni prova sullo stop (W4 708 contro 585, W12 798 contro
  552,5, V16 835,61 contro 578,5); fa peggio in W2, W2b, W3 (fermo da solo dove oggi non si ferma) e nel pavimento di W14. Il conto è
  spento: niente di questo può dare un ordine oggi. Per questo APPROVE per il commit.
- La scelta della proporzione (domanda della sessione principale): **va bene per un prelievo solo**, non va bene insieme alla regola
  del versamento. Serve la stessa regola nei due versi (C300): la sceglie Alessio.
- Suite (lanciate dal revisore sul working tree): `python3 -m pytest tests/ -q` **3145 passed** in 183,5 s; `python3 -m pytest
  research/src/tests -q` **3142 passed, 9 skipped** in 444 s. Prove del revisore: 23 del secondo giro e 17 nuove, tutte eseguite; 18 mutazioni.

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, working tree non committato sopra `234f5e6`; il percorso in HEAD è `4ec7d7e` (secondo giro,
  `conto_vero.py` b0966671, uguale all'impronta approvata).
- Impronte (md5; invariate dall'inizio alla fine della revisione):
  - `bot/portafoglio/conto_vero.py` **a159324f19c53fb771dc3b7dd432973b** (HEAD b0966671);
  - `tests/test_conto_vero_f5.py` **18fae5917e3780455896b61d2ebbcac6** (HEAD 266e3bca);
  - `tests/test_conto_vero_g1.py` **0b64cb32e87c0d8ff610b8963d79e9a1** (HEAD d15f1a04);
  - invariati rispetto a HEAD: `tests/test_conto_vero.py` 7bd32056, `bot/main.py` 6448c1a2, `bot/portafoglio/demo_binance.py`
    3cac1aeb, `bot/risk/`, `bot/config.py`, `bot/execution/`, `firebase/` (`git diff` vuoto).
- Cosa cambia (`conto_vero.py`):
  - `parti_da_zero` (`:850-879`): con la fase nuova di un prelievo, prima di chiamare il demo si tengono massimo, serie, capitale di
    partenza e il prelevato (`:857-862`); dopo, `_porta_avanti_lo_stop` (`:869-870`);
  - `_porta_avanti_lo_stop` (`:942-959`): quota = capitale nuovo / (capitale nuovo + prelevato); massimo = il più alto fra massimo di
    prima × quota e il capitale nuovo; stessa serie (`massimo_dal`); scrittura di `/conto_vero/massimo`; capitale di partenza di prima
    × quota; `conto_ridotto.prelievo_portato_avanti`;
  - `_prelevato` (`:931-940`): il più basso fra i movimenti letti (in uscita) e la stima «valore del bot meno saldo» presa quando il
    prelievo si è visto (`:1024-1025`); con i redditi in errore la stima;
  - `_aggiungi_versamento` (`:881-921`): niente versamento con l'ultima lettura dei redditi in errore (`:890`); versato = il più basso
    fra i movimenti non ancora aggiunti e quanto il saldo è sopra il valore del bot (`:898`); se non c'è niente da aggiungere ma il
    saldo resta sopra, il versamento resta in attesa (`:899-905`); `movimenti_aggiunti` (`:908`);
  - `_movimenti_da_aggiungere` (`:923-929`): la somma delle righe in USDT di `non_contati` meno `movimenti_aggiunti`.
  - Test nuovi: `tests/test_conto_vero_f5.py:286-330` (prova V16), `tests/test_conto_vero_g1.py:255-278` (versato dai movimenti).
- Invarianti coinvolti: stop sul conto (−35% dal massimo), pavimento del «riparti» (65% del capitale di partenza), capitale della fase.
  Limiti fissi, leva, pesi, indirizzi, `DRY_RUN`, pulsanti: non toccati.

### Checklist A–F (terzo giro)

**A.** `bot/risk/hard_limits.py` invariato (`git diff` vuoto): **OK**. Limiti del conto vero costanti con test di guardia
(`tests/test_conto_vero.py:170-185`, passati): **OK**. Parametri della dashboard: **NON APPLICABILE**. Stop sul conto con un prelievo:
non si rimette più per un prelievo solo (W1, W5-W7) **OK**; con due prelievi o con un numero nuovo nel file si alza troppo e scatta
subito (C298, C299) **PROBLEMA**; con un versamento e un prelievo della stessa somma scende (C300) **PROBLEMA**. Pulsante: non toccato **OK**.

**B.** Ordini: nessun cambio a filtri, identificativi, «solo riduzione», leva, margine. **PROBLEMA**: in W2, W2b e W3 il ribilancio del
lunedì manda gli ordini limite e lo stop li annulla e chiude nello stesso giro (ordini inutili, spese, una settimana fuori). Stop per
posizione: non applicabile (strategia a portafoglio); la protezione è lo stop sul conto (sopra).

**C.** Stato: file, `/conto_vero/massimo`, `/conto_vero/stato`, `/conto_vero/conto_ridotto` coerenti subito e dopo un riavvio (W1).
`movimenti_aggiunti` riparte da zero con la fase nuova, con `non_contati` vuoto (W8). Binance prevale: il versato viene dalle righe
lette da Binance, al massimo il saldo letto (OK). **PROBLEMA** (C298): la stima del prelevato è ferma alla prima lettura, non a quella
della decisione. **PROBLEMA** Basso (C301): un arresto del processo fra il salvataggio del demo e quello del conto vero perde lo stop
portato avanti (W13). Firebase che fallisce: lo stop usa il file (OK).

**D.** Separazione: non toccata. **OK**.

**E.** Segreti: nessuna chiave nuova; i log scrivono solo saldi e quote. **OK**.

**F.** Test: 3145 passed. Il test nuovo del prelievo cade con Y1, Y2, Y3, Y4, Y5, Y13; quello del versato con Y8, Y10 (le due affermazioni
della sessione principale: **vere**). Sopravvivono Y6, Y7 (il prelevato), Y9, Y11, Y12, Y14, Y15, Y16 (C303, Basso).

### Le prove del terzo giro

Nella copia della cartella di lavoro (`scratchpad/rev3dic_d/copia/`, Binance finto `_Vero`, F5 di serie; `conto_vero.py` a159324f).

**Le prove dei giri di prima, rifatte sul codice nuovo** (`tests/test_prove_3dic_c.py`, 23 prove): **23 passed**. Cambiano:

| Prova | Secondo giro | Terzo giro |
|---|---|---|
| V4b (versati 500, utile di 60 30 s prima della decisione) | capitale 1.560, «prelievo» falso, il lunedì dopo chiude tutto | capitale **1.500**, nessuna chiave, il lunedì dopo nessuna chiusura, stessa fase |
| V9b (margine separato con utile di 60) | capitale 1.560, poi «prelievo» falso e chiusura intera | capitale **1.500**, nessuna chiave, il lunedì nessuna chiusura |
| V12 (redditi illeggibili per la settimana, funding +20) | versamento falso di 20, poi «prelievo» falso, chiusura | capitale **1.000**, il versamento si toglie quando i redditi tornano, nessuna chiusura |
| V16 (prelievo di 10 da 900, massimo 1.300) | stop da 845 a **578,5** | stop **835,61**, massimo 1.285,56, capitale di partenza 988,89 |
| Le altre 19 (V1-V3b, V4-V9, V11, V13-V15, V18, V13b) | | uguali al secondo giro (V13b: `/conto_vero/stato` ancora in ritardo dopo un versamento, C295) |

**Prove nuove** (`tests/test_prove_3dic_d.py`, 17 prove, tutte eseguite; «commit» = lo stesso giro con `conto_vero.py` di HEAD b0966671):

| Prova | Cosa | Codice nuovo | Commit |
|---|---|---|---|
| W1 | Prelievo di 10 da 900 (massimo 1.300), poi un riavvio | subito e dopo il riavvio: massimo 1.285,56 (stessa serie, file e Firebase), capitale di partenza 988,89, stop 835,61 | stop 578,5 |
| **W2** | Prelievi di 10 (giovedì) e 100 (venerdì) da 900 | prelevato **10** (non 110); massimo 1.283,75, stop 834 contro un conto di 790: al lunedì ordini limite mandati, poi **stop nello stesso giro** («−38,5% dal massimo»), chiusure; «riparti» accettato, conto fuori fino al lunedì dopo | nessuno stop (massimo 790) |
| **W2b** | Dal massimo (1.000), prelievi di 10 e 400 | prelevato 10; massimo 983,33, **stop subito** («−40,0%»); «riparti» **rifiutato**: «il conto vale 590,00 USDT, non sopra il 65% del capitale di partenza (983,33); serve un capitale nuovo» | nessuno stop |
| W2c | Come W2b con un prelievo solo di 410 | massimo 590, stop 383,5, nessuno stop | uguale |
| **W3** | Prelievo di 10 in attesa, poi 300 nel file | la fase resta «prelievo» (tetto 300); massimo 1.258,06 su un capitale di 300: **stop subito** («−76,2%»); «riparti» rifiutato (pavimento 629) | nessuno stop |
| W3b | Solo 300 nel file | fase «numero nuovo nel file (300)», massimo 300, nessuno stop | uguale |
| **W4** | Massimo 1.300, conto a 900; versati 1.000 (aggiunti il lunedì), prelevati 1.000 (lunedì dopo) | dopo il versamento stop 1.495; dopo il prelievo massimo 1.089,47, capitale di partenza 947,37, **stop 708,16** (prima 845) | stop 585 |
| W5 | Stop (fermo), prelievo di 100 da fermo, «riparti», lunedì | «riparti» accettato (840 sopra 650), poi prelievo visto; lunedì massimo 740, capitale di partenza 880,95, stop 572,62, nessuno stop | |
| W6 | Conto a 700 su 1.000, prelevati 100 (saldo vero 600 sotto il pavimento di 650) | lunedì massimo 857,14, capitale di partenza 857,14, stop 557,14, nessuno stop | |
| W7 | Versati 2.000 (capitale 3.000), poi prelevati 2.500 | massimo 500, capitale di partenza 500, stop 325, nessuno stop | |
| W8 | Versati 500 (aggiunti), prelevati 100 (fase nuova), poi versati 200 | fase del prelievo 1.400, `movimenti_aggiunti` assente, `non_contati` vuoto; poi capitale 1.600, `movimenti_aggiunti` 200 | |
| W9 | Premio di benvenuto di 50 USDT e un movimento di 3 BNB | il premio entra (capitale 1.050, `movimenti_aggiunti` 50); il BNB resta in `non_contati` e non conta | |
| W10 | Redditi in errore solo nel giro della decisione | nessun versamento (1.000); entra il lunedì dopo (1.500) | |
| W11 | Versati 500, perdita di 60 30 s prima della decisione | capitale 1.440 (`movimenti_aggiunti` 440); il lunedì dopo +60: 1.500, massimo 1.500 | |
| W12 | Redditi in errore per giorni, funding −50 (un «prelievo» falso) | prelevato = la stima (50): massimo 1.227,78, stop 798 (con la perdita contata: 845) | stop 552,5 |
| W13 | Arresto del processo dentro `_porta_avanti_lo_stop`, poi riavvio | file con massimo 890 (serie nuova) e le chiavi del prelievo; al riavvio la fase nuova riparte, prelevato 0, quota 1: **stop 578,5** come nel commit | |
| W14 | Conto raddoppiato (2.000 su 1.000), prelevati 1.000, poi stop a 640 e «riparti» | massimo 1.000, capitale di partenza **500**, stop 650; «riparti» a 640 **accettato** (pavimento 325) | capitale di partenza 1.000, «riparti» rifiutato |

**Mutazioni** (`scratchpad/rev3dic_d/mutazioni_d.py`; test `test_conto_vero_g1.py`, `test_conto_vero.py`, `test_conto_vero_f5.py`,
`test_portafoglio_audit.py`; base: i 2 fallimenti che dipendono da git nella copia, tolti dal conto):

| Mutazione | Test che cadono |
|---|---|
| Y1 lo stop non si porta avanti | 1 (`test_prelievo_piccolo_lo_stop_resta_alla_stessa_distanza`) |
| Y2 quota 1 | 2 |
| Y3 serie del massimo nuova | 1 |
| Y4 `/conto_vero/massimo` non scritto | 1 |
| Y5 capitale di partenza = capitale nuovo | 1 |
| **Y6 prelevato = sempre la stima** | **0** |
| **Y7 prelevato = sempre i movimenti** | **0** |
| Y8 versato = saldo meno valore (come prima di C293) | 1 (`test_capitale_il_versato_sono_i_movimenti_letti_non_un_reddito_non_ancora_letto`) |
| Y9 nessuna guardia sui redditi in errore | 0 (innocua nei casi provati: senza letture `non_contati` non cresce) |
| Y10 `movimenti_aggiunti` non aggiornato | 1 |
| Y11 contano anche le altre monete | 0 |
| Y12 il versamento si toglie sempre | 0 |
| Y13 sottrazione al posto della proporzione | 1 |
| **Y14 stop portato avanti in ogni fase nuova (anche con un numero nuovo nel file)** | **0** |
| Y15 movimenti già aggiunti non tolti | 0 (quasi equivalente: il versato resta sotto il saldo) |
| Y16 massimo senza il minimo del capitale | 0 (quasi equivalente) |
| X2, X15 del secondo giro (C294) | 1 ciascuna (`test_versamento_piccolo_il_massimo_resta_quello_vero_piu_il_versato`) |

### Problemi del terzo giro

**C298 — Medio (per l'accensione) — `bot/portafoglio/conto_vero.py:931-940` (`_prelevato`), `:1024-1025`**
- Cosa fa il codice: il prelevato è il più basso fra i movimenti letti e la stima «valore del bot meno saldo». La stima si scrive una
  volta sola, alla terza lettura sotto (`if not st.get("prelievo")`, `:1024`), e non si aggiorna più fino alla decisione.
- Guasti concreti:
  - W2: prelievi di 10 e poi di 100 nella stessa settimana. Prelevato 10 invece di 110: il massimo portato avanti è 1.283,75 su un
    conto di 790, lo stop (834) è sopra il conto. Al lunedì il bot manda gli ordini limite del ribilancio e nello stesso giro lo stop li
    annulla e chiude tutto a mercato: spese, conto fermo, fuori almeno fino al lunedì dopo.
  - W2b: dal massimo, 10 e poi 400. Stessa cosa, e in più il «riparti» viene rifiutato («serve un capitale nuovo dal proprietario»):
    il conto resta fermo finché Alessio non scrive un numero nel file. Con un prelievo solo di 410 (W2c) va tutto bene.
  - W12: con i redditi in errore per giorni (c'è l'allarme `redditi`) una perdita non letta diventa «prelevato» e lo stop scende di 47
    (845 → 798). Il commit fa peggio (552,5), ma è il verso meno protetto.
- Correzione suggerita alla sessione principale: misurare il prelevato **alla decisione**: aggiornare `saldo` e `valore_del_bot` di
  `st["prelievo"]` a ogni lettura sotto (tenendo `visto`), oppure calcolare la stima in `parti_da_zero` prima delle chiusure; con
  l'ultima lettura dei redditi in errore non far partire la fase del prelievo (si riprova al giro dopo, come il versamento) oppure
  prelevato = 0. Test: W2b come test (nessuno stop al lunedì, massimo 590) e W12 (stop non sotto 845 o fase rimandata); devono cadere
  con Y6 e Y7.

**C299 — Medio (per l'accensione) — `bot/portafoglio/conto_vero.py:646-653` (`_fase_dal_saldo`), `:857-862`**
- Cosa fa il codice: con un prelievo in attesa il motivo della fase nuova è sempre «prelievo», anche se nel frattempo Alessio scrive
  un numero nuovo nel file (il prelievo viene prima del file, `:648-651`); il tetto della fase è il numero del file. Lo stop di prima
  viene portato avanti con la quota calcolata sul capitale del file, non sul saldo.
- Guasto concreto (W3): massimo 1.300, conto a 900, prelievo di 10, poi «300» nel file. Al lunedì capitale 300, massimo 1.258,06,
  stop a 817,7: lo stop scatta nello stesso giro («−76,2% dal massimo») e il «riparti» è rifiutato (pavimento 629). Con il solo file
  (W3b) la fase è «numero nuovo nel file» e riparte pulita. Il commit non si ferma.
- Correzione suggerita: portare avanti lo stop solo se il limite del file non è cambiato (`self.capitale_voluto() ==
  prima.get("limite_del_file")`), altrimenti fase nuova pulita come «numero nuovo nel file»; oppure dare la precedenza al file in
  `_fase_dal_saldo`. Test: W3 (nessuno stop, massimo 300) e un test che cada con Y14.

**C300 — Medio (per l'accensione; decisione per Alessio) — `conto_vero.py:913-914` (versamento) contro `:947-955` (prelievo)**
- Cosa fa il codice: il versamento si **aggiunge** al massimo e al capitale di partenza; il prelievo li **riduce in proporzione**. Le due
  regole non sono una l'inverso dell'altra.
- Guasti concreti:
  - W4: massimo 1.300, conto a 900 (stop 845). Alessio versa 1.000 (stop 1.495) e la settimana dopo li riprende: stop **708,16**,
    capitale di partenza 947,37. Senza nessuna perdita del conto, lo stop è sceso di 137 USDT. Ogni giro di «verso e riprendo» con il conto in perdita
    lo abbassa ancora, fino al valore del conto (cioè al guasto di C287). Con il conto al massimo non succede niente.
  - W14: il conto raddoppia (2.000 su 1.000) e Alessio preleva 1.000: capitale di partenza 500, pavimento 325. Dopo uno stop a 640 il
    «riparti» è accettato; con il commit sarebbe rifiutato (pavimento 650).
- La proporzione da sola è coerente per un prelievo (W1, W5-W7). Le strade:
  - (a) stessa regola «in soldi» nei due versi: il prelievo toglie il prelevato da massimo e capitale di partenza (l'inverso esatto del
    versamento). Un prelievo grande vicino allo stop lo fa scattare (850 su 1.300, prelievo di 100: 750 contro 780, l'esempio della
    sessione) e un prelievo grande in perdita lascia il pavimento sopra il conto (il «riparti» chiede un numero nel file; calcolo dal
    codice, non provato);
  - (b) stessa regola «in proporzione» nei due versi: anche il versamento alza massimo e capitale di partenza in proporzione. Un
    versamento con il conto in perdita entra già vicino allo stop (come W4: con 1.000 versati su 900 lo stop sarebbe a 1.784 su 1.900;
    calcolo, non provato);
  - (c) lasciare così, con l'ok scritto di Alessio sui due effetti sopra.
- Correzione suggerita: (a) o (b) secondo la scelta di Alessio, con W4 come test (versare e riprendere la stessa somma lascia stop e
  pavimento dov'erano).

**C301 — Basso — `bot/portafoglio/demo_binance.py:1015-1016`, `:1024`; `conto_vero.py:863-878`**
- Il demo salva lo stato con il massimo rimesso al capitale nuovo (serie nuova) e il capitale di partenza nuovo; il conto vero porta
  avanti lo stop e salva solo dopo, con in mezzo due scritture su Firebase (fino a 120 s l'una, nessun limite di tempo). Un arresto del
  processo lì (crash, riavvio) lascia il file con lo stop rimesso e le chiavi del prelievo: al riavvio la fase nuova riparte, prelevato 0,
  quota 1, **stop 578,5** come nel commit (W13).
- Correzione: salvare nello stato i valori da portare avanti prima di chiamare il demo (per esempio in `st["prelievo"]`) e applicarli
  anche al riavvio se la fase del prelievo non li ha; o salvare subito dopo `_porta_avanti_lo_stop` e scrivere su Firebase dopo.

**C302 — Basso — `conto_vero.py:890`, `:898`**
- Un errore di lettura dei redditi proprio nel giro della decisione rimanda tutto il versamento di una settimana (W10, con F5). Una
  perdita non letta fa entrare il versato in due volte (W11: 440, poi 60 il lunedì dopo): per una settimana lo stop è 39 USDT sotto la
  regola (massimo 1.440 invece di 1.500). Il verso è quello prudente per il capitale, non per lo stop.
- Correzione facoltativa: il versamento non chiude niente, si può aggiungere al primo giro dopo la decisione con i redditi letti.

**C303 — Basso — test e testi**
- Sopravvivono Y6, Y7 (il prelevato), Y11 (le altre monete), Y12 (versamento tenuto in attesa), Y14 (stop portato avanti anche con un
  numero nuovo nel file).
- Testi: la docstring in cima (`conto_vero.py:49-50`, `:57-60`: «riparte da zero con quello») e `docs/conto_vero.md:64` (lettera c) non
  dicono che dopo un prelievo massimo e capitale di partenza vengono portati avanti in proporzione.
- Correzione: test W2b, W3 (o W3b con Y14), W9, V4 con la decisione in mezzo; testi aggiornati.

**Stato dei problemi dei giri di prima**
- **C287**: chiuso nel codice per un prelievo solo (V16, W1, W5-W7); quello che resta è in C298-C301.
- **C293**: chiuso (V4b, V9b, V12, W11; Y8 e Y10 presi dal test nuovo).
- **C294**: chiuso (test nel commit `4ec7d7e`; X2 e X15 cadono).
- **C290**: la parte dei premi presi come versamento ora è voluta (W9: il premio di benvenuto entra; il proprietario vuole usare tutto
  quello che c'è sui future); resta il segno visibile del versamento oltre il log e `conto_ridotto.versamenti`. Basso.
- Invariati: 54 (ii) Alto; 70, 180, 181, C281, C283, C285, C289 Medi; 78, 182, 217, 221, 271-273, 275, C282, C284, C291, C292, C295-C297
  Bassi.

### Invarianti modificati (terzo giro)

- **Prelievo**: la fase nuova resta (chiude tutto e riparte dal saldo), ma **massimo dello stop e capitale di partenza non si rimettono
  più al capitale nuovo**: si portano avanti dalla fase di prima, ridotti in proporzione (capitale nuovo / (capitale nuovo +
  prelevato)), con la stessa serie del massimo. Il pavimento del «riparti» dopo un prelievo in guadagno scende sotto quello del commit
  (W14).
- **Versamento**: il versato è il più basso fra i movimenti letti da Binance non ancora aggiunti e quanto il saldo è sopra il valore del
  bot; con i redditi in errore niente versamento; premi e rimborsi in USDT contano come versamento.
- Invariati: limiti fissi, demo, pulsanti, indirizzi, `DRY_RUN`, approvazione della versione, ordine dei giri, i 10 milioni tecnici.

### Decisioni per Alessio (terzo giro)

1. Versamenti e prelievi devono seguire **la stessa regola** per lo stop? Oggi il versamento si aggiunge, il prelievo riduce in
   proporzione: versare e riprendere 1.000 con il conto in perdita abbassa lo stop da 845 a 708 (W4). Le strade sono (a), (b), (c) di
   C300. Proposta del revisore: una delle due regole uguali nei due versi; la scelta fra «in soldi» (a) e «in proporzione» (b) è sua.
2. Dopo un prelievo di guadagni, il pavimento del «riparti» può scendere (W14: da 650 a 325)? Oppure deve restare almeno al 65% del
   capitale nuovo, come oggi? (C300)
3. I premi di Binance in USDT (benvenuto, rimborsi, buoni) entrano nel capitale come un versamento: confermato dalla sessione principale
   come voluto («usare tutto quello che c'è su Binance»); da confermare con Alessio una volta.
4. Restano dai giri di prima: quanto capitale senza prova (C289), file più alto del saldo (C297), versamento a metà settimana con il
   margine separato (182), capitale minimo per F5 (C285), prelievo e stop sul valore del bot (C283), pesi solo al lunedì (180), attese
   fino al lunedì (181), decisioni da riscrivere (C281).

### Domande aperte (terzo giro)

1. Per la sessione principale: in C298, preferisce aggiornare la stima a ogni lettura o calcolarla in `parti_da_zero` prima delle
   chiusure? E con i redditi in errore, rimandare la fase del prelievo o prelevato zero?
2. Per la sessione principale: in C299, il numero nuovo nel file deve vincere sul prelievo (fase pulita), come propone il revisore?
3. I premi di Binance entrano nel `walletBalance` della riga USDT dei future o in un altro portafoglio? Se vanno altrove, `non_contati`
   li conta ma il saldo no: il versato resta sotto il saldo (il minimo lo tiene), nessun danno; va solo saputo. (Dal primo giro.)
4. Il limite tecnico di 10 milioni deve fermare anche un saldo letto 2-3 volte più grande del vero? (Dal primo giro.)

### Cosa manca per l'accensione con soldi veri (aggiornato)

Alti: 54 (ii). Medi: 70, 180, 181, C281, C283, C285, C289, **C298, C299, C300**. Bassi: 78, 182, 217, 221, 271-273, 275, C282, C284,
C290-C292, C295-C297, **C301-C303**. Fuori dal codice: regole di Firebase pubblicate e pulsanti provati; la «solo riduzione» sotto il
minimo vista sul demo; margine di mantenimento delle monete di F5; prove S1b, S2b, S4 e `mutazioni2.py` rifatte; W2b, W3, W4, W13 rifatte
dopo le correzioni; revisione nuova sul commit dell'accensione.
