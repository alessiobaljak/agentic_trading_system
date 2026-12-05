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


## Quarto giro (4 dicembre 2026, mattina)

### Riepilogo e verdetto

**REQUEST CHANGES per il commit così com'è** (un problema Alto nuovo, C304, nato con il capitale minimo); **REQUEST CHANGES per
l'accensione**. Conto vero spento, `DRY_RUN` vero, niente riavvio: oggi nessuno di questi problemi può dare un ordine.

- Le tre correzioni del terzo giro fanno quello che dicono nei casi per cui sono nate:
  - **C298 chiuso per due prelievi** (W2: prelevato 110, massimo 1.141,11, nessuno stop; W2b: prelevato 410, massimo 590, stop a
    383,5, nessuno stop). Ma con un solo errore di lettura dei redditi nel giro della decisione il prelevato diventa zero e un prelievo
    vero di 400 fa scattare lo stop subito, con il «riparti» rifiutato (Z5): **C307**, Medio. Era una delle due strade che avevo
    proposto io nel terzo giro («oppure prelevato = 0»): era sbagliata, mi correggo.
  - **C299 chiuso** (W3: fase «numero nuovo nel file (300)», massimo 300, nessuno stop; il test nuovo cade con il vecchio ordine e
    con Y14).
  - **C300, la proporzione nei due versi**: versare e riprendere la stessa somma riporta lo stop dov'era (W4: 845 → 1.783,89 → 845).
    Ma la quota del versamento si calcola sul saldo del bot (capitale più redditi), non sul suo valore con gli utili non realizzati:
    con utili non realizzati il massimo sale più del conto e lo stop si avvicina, fino a scattare subito (Z1: −39,8% dal massimo nel
    giro dopo il versamento, ordini limite appena mandati e subito chiusi): **C305**, Medio. Con la quota sul valore (controprova C4)
    Z1 non si ferma.
  - **C285, il capitale minimo di 500 USDT**: alla prima accensione con 280 USDT niente ordini e l'allarme lo dice (test nuovo,
    cade se si toglie il controllo). Ma:
    - **C304 (Alto)**: un prelievo che porta il saldo sotto 500 a metà settimana, con le posizioni aperte, **blocca anche la fase nuova
      del prelievo**: il lunedì non si chiude niente, le posizioni della settimana prima restano aperte per settimane anche quando F5
      vuole l'opposto, e lo stop continua a guardare il valore del bot (1.000) invece dei 400 rimasti. Nella prova scatta solo quando
      sul conto restano 40 USDT (−90% di quello che c'era dopo il prelievo). L'allarme intanto dice «alla prossima decisione di F5 il
      bot chiude tutto»: non è vero (Z2). Senza il minimo, come nel commit di adesso, il lunedì chiude tutto e riparte da 400 (Z2b).
    - **C306 (Medio)**: il minimo guarda il saldo, non il capitale con cui F5 lavora: con il file a 300 e il saldo a 1.000 F5 gira
      con 300 (Z3, Z3b), proprio il caso che il minimo doveva evitare.
- Due strade per il commit (sceglie la sessione principale):
  1. correggere C304 (sotto) e rimandarmi solo quella parte con la prova Z2 come test;
  2. committare adesso **senza il minimo** (via la costante, l'attributo della classe, il controllo in `motivo_niente_ordini`, la riga
     nell'aiuto dei test, l'asserzione del test di guardia e il test del minimo): per quel commit **APPROVE**, a condizione che il
     resto del diff resti identico a questo (le parti di C298, C299, C300) e la suite passi. C285 resta allora Medio aperto, come prima.
- La domanda della sessione principale su C300 («un caso in cui la proporzione è peggio della somma?»): **sì, due**. (1) C305 sopra.
  (2) Per scelta: un versamento grande fatto durante una perdita eredita la perdita. In W4 dopo 1.000 versati su 900 lo stop è a
  1.783,89 su 1.900 (6,1% di margine, come prima del versamento); con la somma era 1.495 (21%). Basta un calo del 6% e si chiude
  tutto, anche il denaro appena versato. È coerente con «le quote di un fondo», ma è una scelta di Alessio (Decisioni, punto 2).
- Suite (lanciate dal revisore sul working tree): `python3 -m pytest tests/ -q` **3148 passed** in 177,8 s; `python3 -m pytest
  research/src/tests -q` **3142 passed, 9 skipped** in 444,2 s. Prove del revisore: 17 del terzo giro e 23 del secondo rifatte, 10 nuove, 16 mutazioni, 3
  controprove.

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, working tree non committato sopra `295ad53`; il percorso in HEAD è `f7926a6` (terzo giro:
  `conto_vero.py` a159324f, uguale all'impronta approvata; contenuto anche in `afa7c94`, il commit che gira dalle 01:16 del 4 dicembre).
- Impronte (md5; invariate dall'inizio alla fine della revisione):
  - `bot/portafoglio/conto_vero.py` **588117eb095f58ebb4a83a91770abeea** (HEAD a159324f);
  - `tests/test_conto_vero.py` **f54acc3393adf13876000a052e74c709** (HEAD 7bd32056);
  - `tests/test_conto_vero_f5.py` **81f341ef85cc5a421fb1e44911673fcc** (HEAD 18fae591);
  - `tests/test_conto_vero_g1.py` **f51f4e381eedee0e67e1ad803f136a27** (HEAD 0b64cb32);
  - invariati rispetto a HEAD: `bot/main.py` 6448c1a2, `bot/portafoglio/demo_binance.py` 3cac1aeb, `bot/risk/`, `bot/config.py`,
    `bot/execution/`, `firebase/` (`git diff HEAD` vuoto).
- Cosa cambia (`conto_vero.py`):
  - `CAPITALE_MINIMO = 500.0` (`:154-156`), nella classe (`:370`); in `motivo_niente_ordini` un saldo USDT sotto il minimo è un motivo
    che la fase nuova non toglie (`:1031-1033`);
  - `_fase_dal_saldo` (`:652-655`): il numero nuovo nel file (o il file tolto) viene prima del prelievo;
  - `parti_da_zero` (`:865`): il saldo si rilegge prima di calcolare il prelevato;
  - `_prelevato` (`:940-952`): con i redditi in errore o il saldo non letto zero; altrimenti il più basso fra i movimenti in uscita
    non ancora aggiunti e quanto il saldo di adesso è sotto il valore del bot;
  - `_aggiungi_versamento` (`:918-923`): quota = (capitale + redditi + versato) / (capitale + redditi); capitale di partenza e massimo
    moltiplicati per la quota.
- Test: aiuto `_conto` con il minimo a zero (`tests/test_conto_vero.py:124-126`), guardia della costante e della classe (`:179`,
  `:200`); `test_due_prelievi_nella_stessa_settimana_contano_tutti_e_due` (`tests/test_conto_vero_f5.py:334-375`);
  `test_prelievo_e_numero_nuovo_nel_file_vince_il_file_senza_stop_portato` (`tests/test_conto_vero_g1.py:281-300`);
  `test_capitale_minimo_sotto_i_500_niente_ordini` (`:303-312`); il test del versamento piccolo aggiornato alla proporzione
  (`tests/test_conto_vero_f5.py:238-284`).
- Invarianti coinvolti: stop sul conto (massimo e capitale di partenza dopo un versamento), capitale della fase dopo un prelievo, un
  limite nuovo (capitale minimo). Leva, pesi, indirizzi, `DRY_RUN`, pulsanti, limiti fissi: non toccati.

### Checklist A–F (quarto giro)

**A.** `bot/risk/hard_limits.py` invariato (`git diff` vuoto): **OK**. Limiti del conto vero costanti con test di guardia
(`tests/test_conto_vero.py:170-200`, passati); il minimo nuovo è una costante del codice con test (`:179`, `:200`), fuori da
`hard_limits.py` come gli altri limiti del conto vero: **OK** (segnalato). Il valore 500 non viene da una misura (l'audit di F5 ha
misurato i rifiuti a 280-300 USDT): **decisione per Alessio**. Stop sul conto: dopo un versamento con utili non realizzati si alza
troppo e può scattare subito (C305) **PROBLEMA**; sotto il minimo dopo un prelievo resta sul valore del bot senza limite di tempo (C304)
**PROBLEMA**. Pulsante e chiusure da fermo: non toccati, funzionano anche sotto il minimo (Z2: lo stop chiude) **OK**. Parametri della
dashboard: **NON APPLICABILE**.

**B.** Ordini: filtri, identificativi, «solo riduzione», leva, margine non toccati **OK**. **PROBLEMA**: sotto il minimo le posizioni
della fase vecchia restano aperte e non si ribilanciano più, anche con F5 che chiede l'opposto (Z2, Z4); con il file sotto 500 F5 lavora
sotto il minimo (Z3). In Z1 e Z5 ordini limite mandati e chiusi nel giro dopo dallo stop (spese inutili). Stop per posizione: non
applicabile (strategia a portafoglio).

**C.** Stato: Binance prevale (prelevato dai movimenti letti e dal saldo riletto alla decisione) **OK**. **PROBLEMA** (C307): un solo
errore dei redditi alla decisione azzera il prelevato. Il Basso C301 (arresto a metà della fase nuova) resta. Firebase che fallisce:
lo stop usa il file **OK**.

**D.** Separazione fra paper, demo e conto vero: non toccata **OK**.

**E.** Segreti: nessuna chiave nuova; i testi nuovi scrivono solo saldi **OK**.

**F.** Test: 3148 passed. I test nuovi cadono con le modifiche sbagliate più importanti (A1, B1, B2, C1, D1, D3, D4, D5); sopravvivono A2,
A3, A4, A5, C3, D2 (sotto). Il minimo con la classe vera lo provano solo il test della prima accensione e la guardia: nessun test prova
il minimo con le posizioni aperte, con un prelievo, con il file, con le perdite (C308).

### Le prove del quarto giro

Nella copia della cartella di lavoro (`scratchpad/rev4dic/copia/`, Binance finto `_Vero`, F5 di serie; `conto_vero.py` 588117eb).

**Prove dei giri di prima, rifatte** (`test_prove_3dic_d.py`, 17; `test_prove_3dic_c.py`, 23):

| Prova | Terzo giro | Quarto giro |
|---|---|---|
| W2 (prelievi di 10 e 100 da 900, massimo 1.300) | prelevato 10, massimo 1.283,75, stop nel giro del lunedì | prelevato **110**, massimo **1.141,11**, capitale di partenza 877,78, nessuno stop (chiusure della fase e ordini nuovi a 790) |
| W2b (dal massimo, 10 e 400) | stop subito, «riparti» rifiutato | prelevato **410**, massimo **590**, stop a 383,5, nessuno stop |
| W3 (prelievo di 10, poi 300 nel file) | fase «prelievo», stop subito | fase **«numero nuovo nel file (300)»**, massimo 300, nessuno stop |
| W4 (versati 1.000 in perdita, poi ripresi) | stop 845 → 1.495 → 708,16 | stop 845 → **1.783,89** → **845** (massimo 1.300, capitale di partenza 1.000: com'era) |
| W12 (redditi in errore per giorni, funding −50) | prelevato 50 (stima), stop 798 | prelevato **0**, massimo 1.300, stop 845 su un conto di 850, nessuno stop |
| W13 (arresto a metà) | stop 578,5 al riavvio | uguale (C301) |
| W14 (conto raddoppiato, prelevati 1.000) | capitale di partenza 500, pavimento 325, «riparti» a 640 accettato | uguale (decisione di Alessio, C300) |
| V11 (versati 10 su 900, massimo 1.300) | massimo 1.310 | massimo **1.314,44** (la proporzione: 1.300 × 910/900), stop 854,39 |
| Le altre (W1, W2c, W3b, W5-W11; V1-V16 salvo V11) | | uguali al terzo giro; le 3 prove W che chiamavano il «riparti» dopo lo stop ora falliscono perché lo stop non c'è più (atteso) |

**Prove nuove** (`tests/test_prove_4dic.py`, 10, tutte eseguite; «commit» = HEAD `f7926a6`):

| Prova | Cosa | Codice nuovo | Commit o controprova |
|---|---|---|---|
| **Z1** | Massimo 1.300; valore 900 = saldo 700 + 200 non realizzati; versati 1.000 | quota 1.700/700: massimo **3.157,14**, capitale di partenza 2.428,57; ordini limite mandati; giro dopo **stop «−39,8% dal massimo»**, chiusure | somma (regola del commit, calcolo; in W4 del terzo giro 1.495 provato): stop 1.495, nessuno stop; quota sul valore (controprova C4, eseguita): massimo 2.744,44, stop 1.783,89, nessuno stop |
| Z1b | Come Z1 senza non realizzati | massimo 2.744,44, stop 1.783,89, nessuno stop | |
| Z1c | Valore 900 = saldo 800 + 100; versati 200, poi ripresi | stop 845 → 1.056,25 → 845 nel finto (il finto non realizza gli utili alla chiusura; su Binance, calcolo: 864,2) | quota sul valore: 1.032,78 → 826,22 nel finto; su Binance, calcolo: 845 esatto |
| **Z2** | Minimo vero; da 1.000 con posizioni F5 (AUSDT +5, BUSDT −10) prelevati 600 a metà settimana (saldo 400) | blocco duro; lunedì M2 (F5 rovescia i pesi) **nessuna chiusura, nessun ordine**, posizioni uguali; lunedì M3 lo stesso; allarme «alla prossima decisione di F5 il bot chiude tutto»; a valore del bot 660 (conto vero 60) **nessuno stop**; a 640 (conto vero 40) stop | senza minimo (Z2b): lunedì chiude tutto, capitale 400, massimo 400, ordini nuovi |
| Z2c | Dopo Z2, versati 300 (saldo 700) | il lunedì dopo fase del prelievo: prelevato 300, capitale 700, massimo 700, chiusure e ordini nuovi | |
| **Z3** | Minimo vero; saldo 1.000, file 300 a metà settimana | lunedì fase «numero nuovo nel file (300)», **ordini a 300**, nessun allarme | |
| Z3b | Prima accensione con file 300 e saldo 1.000 | capitale 300, ordini | |
| Z4 | Minimo vero; capitale 700, perdite realizzate: saldo 490 al lunedì (F5 rovescia i pesi) | nessun ribilancio, posizioni uguali; a 450 stop «−35,7%» (giusto: nessun prelievo) | |
| **Z5** | Dal massimo 1.000, prelievo vero di 400 (saldo 600); un errore dei redditi nel giro della decisione | prelevato **0**: massimo 1.000, capitale 600, ordini limite mandati; giro dopo **stop «−40,0%»**; «riparti» rifiutato: «serve un capitale nuovo dal proprietario» | commit (dal codice, non eseguito): la stima, 400; controprova A5 (la differenza del saldo con i redditi in errore, eseguita): massimo 600, nessuno stop |

**Il minimo nell'aiuto dei test** (domanda della sessione principale): con il minimo vero nell'aiuto `_conto` cadono **47 test di
logica** (33 in `tests/test_conto_vero.py`, 14 in `tests/test_conto_vero_g1.py`), tutti con 280 USDT o meno; in
`tests/test_conto_vero_f5.py` non ne cade nessuno: nessun test a 1.000 USDT scende mai sotto 500. Togliere il minimo nell'aiuto è
corretto (il cambio si annulla a ogni test), ma il minimo con la classe vera lo provano solo `test_capitale_minimo_sotto_i_500_niente_ordini`
(prima accensione a 280) e la guardia `test_i_limiti_del_conto_vero_sono_fissati`. I casi nascosti sono Z2 (C304), Z3 e Z3b (C306), Z4.

**Mutazioni** (`scratchpad/rev4dic/mutazioni_e.py`; test `test_conto_vero_g1.py`, `test_conto_vero.py`, `test_conto_vero_f5.py`,
`test_portafoglio_audit.py`, `test_demo_binance.py`; base: i 2 fallimenti che dipendono da git nella copia, tolti dal conto):

| Mutazione | Test che cadono |
|---|---|
| A1 prelevato dalla prima lettura (com'era) | 1 (`test_due_prelievi_nella_stessa_settimana_contano_tutti_e_due`) |
| A2 saldo non riletto alla decisione | 0 (innocua nel finto: il saldo è quello di pochi secondi prima) |
| A3 prelevato = movimenti, senza il tetto del saldo | 0 |
| A4 prelevato = saldo sotto, senza i movimenti | 0 |
| A5 redditi in errore: la differenza del saldo (la correzione di C307) | 0 |
| B1 il prelievo prima del file (com'era) | 1 (`test_prelievo_e_numero_nuovo_nel_file_vince_il_file_senza_stop_portato`) |
| B2 stop portato avanti in ogni fase nuova (Y14) | 1 (lo stesso) |
| C1 versamento sommato (com'era) | 1 (`test_versamento_piccolo_il_massimo_cresce_in_proporzione`) |
| C2 versamento: capitale di partenza non toccato | 1 (test del 3 dicembre sul pavimento) |
| C3 versamento: capitale di partenza sommato, massimo in proporzione | 0 |
| C4 quota sul valore con i non realizzati (la correzione di C305) | 0 (giusto: senza non realizzati è uguale) |
| D1 nessun minimo | 1 (`test_capitale_minimo_sotto_i_500_niente_ordini`) |
| D2 minimo con «<=» | 0 |
| D3 minimo fra i motivi della fase | 1 |
| D4 minimo solo con una fase in corso | 1 |
| D5 minimo a 250 | 2 (anche la guardia) |

**Controprove** (`scratchpad/rev4dic/controprova.py`): con C4, Z1 senza stop; con A5, Z5 senza stop (massimo 600); con D3 da sola Z2
chiude al lunedì ma **riapre a 400** (non basta: serve anche il ribilancio saltato sotto il minimo, vedi C304).

### Problemi del quarto giro

**C304 — Alto (per l'accensione; nato con questo diff) — `bot/portafoglio/conto_vero.py:1031-1033`, `:1123-1140`, `:1158-1167`**
- Cosa fa il codice: un saldo USDT sotto 500 è un motivo «duro» (`ragioni`), quindi `_solo_della_fase` è falso, `blocco_duro` resta e
  `_fase_nuova_adesso` non parte mai. La fase nuova chiesta dal prelievo (che chiude tutto e rilegge il saldo) non arriva.
- Guasto concreto (Z2): conto da 1.000 con le posizioni di F5 aperte; Alessio preleva 600 a metà settimana (Binance lo permette: il
  margine iniziale di quelle posizioni a leva 5 è circa 200). Il lunedì dopo non si chiude niente, F5 rovescia i pesi e il conto tiene
  le posizioni vecchie; il lunedì dopo ancora lo stesso, senza fine finché non si versa. Lo stop continua a guardare il valore del bot
  (capitale 1.000 + redditi + non realizzati: il problema C283, che prima durava al massimo fino al lunedì): con il bot a 660 sul conto
  vero restano 60 USDT e lo stop non scatta; scatta a 640, con 40 USDT rimasti, cioè −90% dei 400 che c'erano dopo il prelievo
  (il limite è −35%). Intanto l'allarme `ordini_vietati` dice «alla prossima decisione di F5 il bot chiude tutto, rilegge il saldo di
  Binance e riparte da zero»: Alessio legge che il bot chiuderà e non interviene. Senza il minimo, come nel commit di adesso (Z2b), il
  lunedì chiude tutto e riparte da 400 con lo stop sui 400.
- Anche senza prelievo (Z4: perdite fino a 490 su un capitale di 700) le posizioni restano quelle della settimana prima, senza
  ribilancio; lì lo stop è giusto (valore vero), quindi solo un Medio di scelta: tenere o chiudere (Decisioni, punto 1).
- Correzione suggerita alla sessione principale: (1) con una fase in corso il minimo non deve fermare la fase nuova del prelievo: la
  fase chiude tutto come oggi, e dopo le chiusure, se il capitale nuovo è sotto il minimo, **niente ribilancio** (conto vuoto, allarme
  «sotto il minimo: conto vuoto finché non si versa»; la decisione resta da eseguire quando il saldo torna sopra); il minimo resta
  «duro» solo senza posizioni del bot (prima accensione, dopo un «riparti»); (2) l'allarme non deve promettere chiusure che non
  arrivano; (3) per Z4 la scelta di Alessio. Test: Z2 (al lunedì chiusure, nessun ordine limite, conto vuoto, allarme vero) e Z2c.
  Oppure: commit senza il minimo (sopra, strada 2).

**C305 — Medio (per l'accensione) — `conto_vero.py:897`, `:921-923`**
- Cosa fa il codice: quota = (base + versato) / base con base = capitale + redditi (il saldo del bot, senza gli utili non realizzati);
  il massimo dello stop invece segue il **valore** (con i non realizzati). Con utili non realizzati positivi la quota è più grande di
  quella del conto e lo stop si avvicina; con perdite non realizzate si allontana.
- Guasto concreto (Z1): massimo 1.300, valore 900 di cui 200 non realizzati (saldo 700); versati 1.000. Massimo 3.157,14, stop 2.052
  sopra il valore 1.900: gli ordini limite del ribilancio partono e al giro dopo lo stop chiude tutto («−39,8% dal massimo»). Con la
  somma (commit) e con la quota sul valore non succede. In Z1c (100 non realizzati) il margine dallo stop scende dal 6,1% al 4%, e
  «versa e riprendi» non torna esatto su Binance (calcolo: 864,2 invece di 845).
- Correzione: quota = (valore + versato) / valore, con valore = base + (`totalMarginBalance` − `totalWalletBalance`), lo stesso valore
  dello stop (`_valori`); controprova C4: Z1 senza stop, Z1b uguale. Test: Z1.

**C306 — Medio (per l'accensione) — `conto_vero.py:1027-1033`**
- Il minimo guarda il saldo USDT, non il capitale con cui F5 lavora (il più basso fra saldo e file). Con il file a 300 e il saldo a
  1.000 F5 gira con 300 (Z3 a metà settimana, Z3b alla prima accensione), senza allarme: il caso che il minimo doveva evitare.
- Correzione: confrontare con il minimo il più basso fra saldo e file (e il capitale in corso con una fase aperta); o rifiutare un file
  sotto il minimo come `capitale_errato`. Test: Z3b.

**C307 — Medio (per l'accensione) — `conto_vero.py:946-948`**
- Con l'ultima lettura dei redditi in errore il prelevato è zero. Basta **un** errore nel minuto della decisione (il contatore
  `errori` torna a zero a ogni lettura riuscita): un prelievo vero di 400 dal massimo 1.000 lascia massimo e capitale di partenza a
  1.000 su un capitale di 600, gli ordini partono, lo stop scatta nel giro dopo e il «riparti» è rifiutato («serve un capitale
  nuovo»): il guasto di W2b torna da un'altra porta (Z5). Il commit usava la stima e non si fermava. La strada «prelevato = 0» l'avevo
  proposta io nel terzo giro come alternativa: era sbagliata.
- Correzione suggerita: con i redditi in errore **rimandare** la fase del prelievo al giro dopo (tutto il giro degli ordini, non solo
  `parti_da_zero`, perché subito dopo parte `ribilancia` con il capitale vecchio), con un allarme dopo qualche ora; oppure, se si
  vuole non rimandare, la differenza del saldo di adesso (controprova A5: Z5 senza stop; nel caso W12 lo stop scende di 47 USDT). Test:
  Z5, che deve cadere con la versione di adesso.

**C308 — Basso — test e testi**
- Sopravvivono A3, A4 (nel test nuovo movimenti e saldo danno lo stesso 110), A5, C3 (il pavimento dopo un versamento), D2.
- Nessun test del minimo con la classe vera oltre la prima accensione (sopra).
- Testi vecchi: la docstring di `_prelevato` (`:941-942`: «quando il prelievo si è visto; ... quella differenza»), di
  `_aggiungi_versamento` (`:887-891`: «si aggiunge ... al massimo dello stop ... −35% dal massimo vero più il versamento») e in cima
  (`:57-66`), `docs/conto_vero.md:11` e `:65`: non dicono la proporzione nei due versi né il minimo di 500.
- Correzione: test Z1, Z2, Z3b, Z5 e un caso con movimenti diversi dal saldo (W2 con un premio); testi aggiornati.

**Stato dei problemi dei giri di prima**
- **C298**: chiuso per due prelievi (W2, W2b); resta il caso dei redditi in errore (C307).
- **C299**: chiuso (W3; test che cade con B1 e B2).
- **C300**: scelta fatta dalla sessione (proporzione nei due versi), W4 torna com'era; resta C305 e la conferma di Alessio (W4 dopo il
  versamento, W14).
- **C285**: chiuso per la prima accensione; aperti C304, C306.
- **C283**: peggiorato da C304 finché C304 non si corregge (senza limite di tempo sotto il minimo).
- **C303**: Y14 ora preso (B2), Y6 preso come A1; il resto in C308.
- Invariati: 54 (ii) Alto; 70, 180, 181, C281, C289 Medi; 78, 182, 217, 221, 271-273, 275, C282, C284, C290-C292, C295-C297, C301, C302
  Bassi.

### Invarianti modificati (quarto giro)

- **Nuovo: capitale minimo 500 USDT** (`conto_vero.py:154`): con il saldo USDT dei future sotto, niente ordini nuovi; oggi blocca anche
  la fase nuova del prelievo (C304). Il valore lo decide Alessio.
- **Versamento**: massimo dello stop e capitale di partenza moltiplicati per (saldo del bot + versato) / saldo del bot, non più
  sommati: la distanza dallo stop resta quella di prima solo senza utili non realizzati (C305).
- **Prelievo**: il prelevato si misura alla decisione (secondo prelievo contato); con i redditi in errore zero (C307). Un numero nuovo
  nel file vince sul prelievo: fase pulita, massimo dal capitale nuovo.
- Invariati: limiti fissi, demo, pulsanti, indirizzi, `DRY_RUN`, approvazione della versione, ordine dei giri, i 10 milioni tecnici.

### Decisioni per Alessio (quarto giro)

1. **Capitale minimo**: 500 USDT va bene? (L'audit di F5 ha visto i rifiuti di Binance a 280-300 USDT; 500 non è misurato.) E sotto
   il minimo con posizioni aperte: **chiudere tutto alla decisione e restare vuoti** finché non si versa (proposta del revisore), o
   tenere le posizioni della settimana prima (oggi)?
2. **Versamenti e prelievi in proporzione** (scelta della sessione principale per C300): un versamento fatto durante una perdita la
   eredita (W4: dopo 1.000 versati su 900 lo stop è a 1.783,89 su 1.900, un calo del 6% chiude tutto); dopo un prelievo di guadagni il
   pavimento del «riparti» scende (W14: 325 invece di 650). Va bene così, o preferisce la somma (più spazio al denaro nuovo, ma
   versa-e-riprendi abbassava lo stop)?
3. Restano dai giri di prima: premi di Binance come versamento; quanto capitale senza prova (C289); file più alto del saldo (C297);
   versamento con il margine separato (182); stop sul valore del bot dopo un prelievo (C283); pesi solo al lunedì (180); attese fino al
   lunedì (181); decisioni da riscrivere (C281).

### Domande aperte (quarto giro)

1. Per la sessione principale: C304, strada 1 (correggere) o strada 2 (commit senza il minimo, che poi rientra corretto)?
2. Per la sessione principale: C307, rimandare la fase del prelievo con i redditi in errore (proposta) o usare la differenza del saldo
   alla decisione?
3. Per la sessione principale: C306, un file sotto il minimo deve fermare gli ordini (minimo sul capitale) o essere rifiutato come
   file che non vale?
4. Dai giri di prima: i premi di Binance entrano nel `walletBalance` della riga USDT dei future? Il limite tecnico di 10 milioni deve
   fermare anche un saldo letto 2-3 volte più grande del vero?

### Cosa manca per l'accensione con soldi veri (aggiornato)

Alti: 54 (ii), **C304**. Medi: 70, 180, 181, C281, C283, C289, **C305, C306, C307**. Bassi: 78, 182, 217, 221, 271-273, 275, C282, C284,
C290-C292, C295-C297, C301, C302, **C308**. Fuori dal codice: regole di Firebase pubblicate e pulsanti provati; la «solo riduzione»
sotto il minimo vista sul demo; margine di mantenimento delle monete di F5; prove S1b, S2b, S4 e `mutazioni2.py` rifatte; W13, Z1, Z2,
Z3b, Z5 rifatte dopo le correzioni; le decisioni di Alessio sul minimo e sulla proporzione; revisione nuova sul commit dell'accensione.

## Quinto giro (5 dicembre 2026, mattina)

### Riepilogo e verdetto

**REQUEST CHANGES per il commit così com'è** (un problema Alto nuovo, C309, nato con il minimo rifatto); **REQUEST CHANGES per
l'accensione**. Conto vero spento, `DRY_RUN` vero, niente riavvio: oggi nessuno di questi problemi può dare un ordine.

- Le correzioni del gruppo fanno quello che dicono nei casi per cui sono nate (prove rifatte sul codice nuovo, tabella sotto):
  - **C304 chiuso per il caso Z2**: il lunedì dopo il prelievo che porta il saldo a 400 si chiude tutto con «solo riduzione», non si
    riapre, la decisione si segna fatta; dal giro dopo l'allarme dice «il conto resta vuoto finché il saldo non torna sopra»; con un
    versamento (Z2c, Z12: saldo 700) il lunedì dopo si riparte con tutto, fase «saldo tornato sopra il minimo», massimo 700.
  - **C285** (prima accensione): 499,99 non parte, 500 sì (Z15).
  - **C306 chiuso**: il file a 300 con il saldo a 1.000 non vale; alla prima accensione niente ordini (Z3b); a metà settimana niente
    ordini nuovi e posizioni tenute con l'allarme `capitale` (Z3), come per ogni file sbagliato dal 28 novembre.
  - **C305 chiuso**: Z1 ora dà massimo 2.744,44, stop 1.783,89, nessuno stop (nel quarto giro: stop subito, «−39,8%»).
  - **C307 chiuso per Z5**: con i redditi in errore la fase aspetta; al giro con i redditi letti prelevato 400, massimo 600, nessuno
    stop; lo stesso dopo tre giorni di redditi rotti (Z13).
  - `sopra_il_minimo` non resta appeso: saldo che riscende sotto 500 prima del lunedì (Z10: niente fase, niente ordini), file scritto
    dopo (Z11: vince il file, 800), il lunedì dopo la ripartenza (Z9: nessuna fase nuova, solo il ribilancio), pulsante e «riparti» da
    vuoto (Z12).
- Ma:
  - **C309 (Alto, nato con questo diff)**: se alla fase nuova sotto il minimo Binance rifiuta una chiusura, quella posizione resta
    aperta senza fine: `ribilancia` segna la decisione fatta senza guardare il conto, nessuno la richiude e l'allarme dice «il conto
    resta vuoto». Se poi Alessio, leggendo «vuoto», preleva quello che Binance gli lascia prelevare, il minimo (motivo duro) blocca la
    fase nuova del prelievo e lo stop guarda il valore del bot: nella prova il conto vero arriva a zero (Binance liquida) mentre il bot
    vale ancora 300 sopra lo stop a 260 (Z7, Z7b). Senza il minimo, come nel commit di adesso, il ribilancio sistema la posizione
    nello stesso giro (Z7c).
  - **C310 (Medio)**: con il file del capitale e la fase sotto il minimo il conto resta vuoto per sempre anche con il saldo di nuovo
    sopra, e l'allarme chiede un versamento già fatto (Z8).
  - **C311 (Medio)**: il minimo guarda il capitale della fase, non il valore: dopo un «riparti» (Z6, 480 USDT) o con le perdite (Z4,
    490) F5 lavora sotto 500, fino al pavimento (325 con un capitale di 500).
  - **C312 (Medio)**: con i redditi illeggibili a lungo la fase del prelievo aspetta senza limite, con le posizioni della fase vecchia
    e lo stop sul valore del bot (C283 senza la fine del lunedì).
  - **C313 (Basso)**: testi, prove e test (sotto).
- Strade per il commit (sceglie la sessione principale):
  1. correggere C309 (proposta sotto, controprova eseguita) con Z7 come test e rimandarmi solo quella parte; nello stesso commit,
     se si vuole, C310 (una condizione tolta, controprova eseguita) e il test Z9 (C313);
  2. committare **solo C305 e C307** (il calcolo della quota sul valore, l'attesa con i redditi in errore e i loro due test), senza
     niente del minimo (costante, attributo, `capitale_voluto`, i tre punti di `motivo_niente_ordini`, `_fase_dal_saldo`, la riga di
     `parti_da_zero`, il ramo di `ribilancia`, i tre test `test_minimo_*` e ogni riga dei test che nomina `CAPITALE_MINIMO`: l'aiuto
     `_conto`, `test_p8`, la guardia, il ramo `minimo` di `_acceso_al_primo_lunedi`; `monkeypatch.setattr` su un attributo che non c'è
     fallisce): per quel commit **APPROVE**, a condizione che il resto resti identico a questo diff e la suite passi.
- Suite (lanciata dal revisore sul working tree): `python3 -m pytest tests/ -q` **3152 passed** in 228,8 s. `research/src/tests` non
  lanciata: il diff tocca solo `conto_vero.py` e i suoi test, e nessun file di `research/src/` importa `conto_vero` (ricerca nel codice).
  Prove del revisore: 10 del quarto giro rifatte, 12 nuove, 16 mutazioni, 3 controprove.

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, working tree non committato sopra `2abb8716`; il percorso in HEAD è `d9304d68` (quarto giro
  senza il minimo). Controllato: il `conto_vero.py` di `d9304d68` è quello del quarto giro (588117eb) meno le sole righe del minimo, la
  condizione della strada 2 è rispettata.
- Impronte (md5; uguali all'inizio e alla fine della revisione):
  - `bot/portafoglio/conto_vero.py` **a1b78e6bcb70c305f95e93eb4f65c74b** (HEAD 3bebcde7b593c282ddf68b70a5e9b91e);
  - `tests/test_conto_vero.py` **df5862b6bdf61cfa3a97989812ec15cd** (HEAD 7bd32056);
  - `tests/test_conto_vero_f5.py` **a7fdd38cdc2ce366bd1342045ce9e42f** (HEAD 81f341ef);
  - invariati rispetto a HEAD: `tests/test_conto_vero_g1.py` 4f461c71, `bot/main.py` 6448c1a2, `bot/portafoglio/demo_binance.py`
    3cac1aeb, `bot/risk/`, `bot/config.py`, `bot/execution/`, `firebase/` (`git diff` vuoto).
- Cosa cambia (`conto_vero.py`):
  - `CAPITALE_MINIMO = 500.0` (`:154-158`), nella classe (`:372`);
  - `capitale_voluto` (`:637-645`): un numero nel file sotto il minimo è `capitale_errato` (C306);
  - `_fase_dal_saldo` (`:668-669`): la fase nuova «saldo tornato sopra il minimo»; `parti_da_zero` (`:886`) toglie `sopra_il_minimo`;
  - `_aggiungi_versamento` (`:935-936`): quota sul valore con gli utili non realizzati (C305);
  - `motivo_niente_ordini`: senza fase, saldo sotto il minimo = motivo duro (`:1046-1048`); con una fase sotto il minimo (`:1079-1092`),
    saldo di nuovo sopra e nessun file → `sopra_il_minimo` e fase nuova (motivo della fase), altrimenti motivo duro «resta vuoto»;
  - `_fase_nuova_adesso` (`:1192-1195`): la fase del prelievo aspetta con i redditi in errore (C307);
  - `ribilancia` (`:1235-1242`): con il capitale della fase sotto il minimo nessuna apertura, la decisione si segna fatta.
- Test: l'aiuto `_conto` toglie il minimo (`tests/test_conto_vero.py:124-126`); guardia della costante e della classe (`:179`);
  `test_p8` lo toglie (`tests/test_conto_vero_f5.py:209`); nuovi `test_minimo_la_prima_accensione_sotto_500_non_parte`,
  `test_minimo_un_file_sotto_il_minimo_non_vale`, `test_minimo_un_prelievo_sotto_il_minimo_chiude_tutto_resta_vuoto_e_riparte_con_un_versamento`
  (Z2), `test_versamento_con_utili_non_realizzati_la_quota_sul_valore` (Z1), `test_prelievo_con_i_redditi_in_errore_la_fase_aspetta`
  (Z5) (`tests/test_conto_vero_f5.py:379-488`).
- Invarianti coinvolti: un limite nuovo (capitale minimo) con i suoi tre effetti (prima accensione, fase sotto il minimo, file);
  stop sul conto dopo un versamento (quota); quando parte la fase del prelievo. Leva, pesi, indirizzi, `DRY_RUN`, pulsanti, limiti
  fissi: non toccati.

### Checklist A–F (quinto giro)

**A.** `bot/risk/hard_limits.py` invariato (`git diff` vuoto): **OK**. Il minimo è una costante del codice con test di guardia
(`tests/test_conto_vero.py:179`, la costante e l'attributo della classe), fuori da `hard_limits.py` come gli altri limiti del conto
vero: **OK** (segnalato). Il valore 500 non viene da una misura: **decisione per Alessio**. Stop sul conto: dopo un versamento con utili
non realizzati ora giusto (Z1) **OK**; con una posizione rimasta sotto il minimo e un prelievo dopo, lo stop guarda il valore del bot e
il conto si liquida prima (Z7b, C309) **PROBLEMA**. Pulsante e chiusure da fermo: non toccati; da vuoto sotto il minimo il pulsante
a file ferma, il «riparti» riaccende e il conto resta vuoto (Z12) **OK**. Parametri della dashboard: **NON APPLICABILE**.

**B.** Filtri, identificativi, «solo riduzione», leva, margine: non toccati **OK**; le chiusure della fase sotto il minimo sono «solo
riduzione» (Z2) **OK**. **PROBLEMA** (C309): una chiusura rifiutata alla fase sotto il minimo non si ritenta mai (Z7). **PROBLEMA**
(C311): dopo un «riparti» o con perdite F5 apre sotto il minimo (Z6, Z4). Stop per posizione: non applicabile (strategia a portafoglio).

**C.** Stato: il capitale e il prelevato vengono da Binance **OK**; ma alla fase sotto il minimo il bot non rilegge le posizioni prima
di dire il conto vuoto (C309) **PROBLEMA**. Redditi in errore: la fase aspetta, giusto per un giro (Z5, Z13), senza limite se l'errore
dura (C312) **PROBLEMA** (Medio). Firebase che fallisce: lo stop usa il file **OK**.

**D.** Separazione fra paper, demo e conto vero: non toccata **OK**.

**E.** Segreti: nessuna chiave nuova; i testi nuovi scrivono solo saldi e capitali **OK**.

**F.** Test: 3152 passed. I test nuovi cadono con le modifiche sbagliate più importanti (A, C, D, E, G, H, L, M, O, sotto);
sopravvivono B, F, I, K, N, P (sotto); la mutazione I (dimenticare di togliere `sopra_il_minimo` alla fase nuova) fa chiudere e
riaprire tutto ogni lunedì e nessun test la prende (C313).

### Le prove del quinto giro

Nella copia della cartella di lavoro (`scratchpad/rev5dic/copia/`, Binance finto `_Vero`, F5 di serie; `conto_vero.py` a1b78e6b).

**Prove del quarto giro, rifatte** (`tests/test_prove_4dic.py`, 10):

| Prova | Quarto giro | Quinto giro |
|---|---|---|
| Z1 (massimo 1.300; valore 900 = saldo 700 + 200 non realizzati; versati 1.000) | massimo 3.157,14, stop subito «−39,8%» | massimo **2.744,44**, stop **1.783,89**, nessuno stop (C305 chiuso) |
| Z1b (senza non realizzati) | 2.744,44, stop 1.783,89 | uguale |
| Z1c (versa 200 e riprendi, 100 non realizzati) | 845 → 1.056,25 → 845 | 845 → **1.032,78** → **826,22** nel finto (il finto non realizza gli utili alla chiusura; su Binance, calcolo del quarto giro: 845 esatto) |
| Z2 (minimo vero; prelievo di 600 a metà settimana, F5 rovescia i pesi) | lunedì: nessuna chiusura, posizioni tenute | lunedì M2: **chiusure** AUSDT e BUSDT «solo riduzione», **nessun ordine limite**, `blocco_duro`; lunedì M3: niente; allarme «resta vuoto» (le righe dello stop di Z2 non valgono più: il finto tiene utili non realizzati su posizioni chiuse) |
| Z2b (senza minimo) | chiude, riparte da 400 | uguale |
| Z2c (dopo Z2 versati 300) | fase del prelievo, 700 | lunedì M3: fase **«saldo tornato sopra il minimo»**, capitale 700, massimo 700 (serie nuova), ordini limite |
| Z3 (file 300 a metà settimana, saldo 1.000) | ordini a 300 | **nessun ordine**, fase di prima (1.000), allarme «capitale nel file (300 USDT) sotto il minimo» |
| Z3b (prima accensione, file 300) | capitale 300, ordini | **nessuna fase, nessun ordine** (C306 chiuso) |
| Z4 (capitale 700, saldo 490 al lunedì, F5 rovescia) | nessun ribilancio | **ribilancio a 490** (ordini limite), stop a 450 «−35,7%» (C311) |
| Z5 (prelievo vero di 400; un errore dei redditi alla decisione) | prelevato 0, stop subito, «riparti» rifiutato | alla decisione **niente**; al giro dopo chiusure e fase del prelievo, nessuno stop (vedi Z13) |

**Prove nuove** (`tests/test_prove_5dic.py`, 12, tutte eseguite):

| Prova | Cosa | Esito |
|---|---|---|
| **Z6** | Capitale 700, massimo 750, perdite fino allo stop (480, «−36%»), «riparti» in due passi | «riparti» accettato (480 > 455); lunedì **ordini limite con 480 USDT**, stop a 455, nessun allarme (C311) |
| **Z7** | Come Z2, con la chiusura di BUSDT rifiutata una volta al lunedì | AUSDT chiusa, **BUSDT −9,998 resta** (`errori_di_chiusura` nel `conto_ridotto`); per tutta la settimana nessun tentativo, allarme «il conto resta vuoto»; lunedì M3 ancora aperta (C309) |
| **Z7b** | Dopo Z7, prelevati altri 300 (saldo 100); BUSDT va contro di 100 e di 150 | dopo il prelievo `prelievo` e `fase_nuova` ci sono ma c'è anche `blocco_duro` (il minimo); a −100 il conto vero è **0**, il bot vale 300, stop a 260, **nessuno stop**; a −150 il conto vero è −50 e lo stop scatta solo adesso (su Binance la liquidazione arriva prima) |
| Z7c | Z7 senza il minimo (commit `d9304d68`) | il ribilancio dello stesso giro porta BUSDT a −4 (il peso su 400): sistemata |
| **Z8** | File 600, saldo 1.000 (capitale 600); prelievo di 700 (saldo 300); versati 500 (saldo 800) | lunedì M2 chiude, capitale 300, vuoto; dopo il versamento `blocco_duro`, allarme «resta vuoto finché il saldo non torna sopra» con il saldo a 800; lunedì M3 e M4 **niente** (C310) |
| Z9 | Dopo la ripartenza (Z2c), il lunedì M4 | nessuna fase nuova, nessuna chiusura, solo il ribilancio: `sopra_il_minimo` tolto |
| Z10 | Vuoto sotto il minimo; versati 300 (700), poi ripresi 250 (450) prima del lunedì | `sopra_il_minimo` tolto, motivo duro; lunedì M3 niente fase, niente ordini |
| Z11 | Vuoto sotto il minimo; versati 500 (900), poi il file 800 | lunedì M3 fase «numero nuovo nel file (800)», capitale 800, ordini |
| Z12 | Vuoto sotto il minimo; pulsante a file, «riparti», poi versati 300 | fermo «comando chiudi tutto» senza niente da chiudere; «riparti» accettato, il conto resta vuoto con il motivo duro; lunedì M3 fase «saldo tornato sopra il minimo», 700, ordini |
| Z13 | Z5 per intero; e con i redditi rotti per tre giorni | alla lettura buona: prelevato 400, quota 0,6, massimo 600, nessuno stop; con tre giorni: allarme `redditi` dopo 4 letture, ordini vietati con il testo «alla prossima decisione chiude tutto», fase il giovedì con i pesi del lunedì |
| Z14 | Massimo 1.300, valore 900 (stop 845); prelevati 500 (saldo 400); poi versati 500 | dopo il prelievo massimo 577,78, stop 375,56 su 400, vuoto; dopo il versamento fase nuova con **serie nuova**: massimo 900, stop **585** su 900 (senza i due passaggi: 845) |
| Z15 | Prima accensione a 500 e a 499,99 | 500: capitale 500, ordini; 499,99: niente, allarme del minimo |

**Il minimo nell'aiuto dei test** (domanda della sessione principale): con il minimo vero nell'aiuto `_conto` cadono **71 test**
(73 meno i 2 che dipendono da git nella copia: 47 in `tests/test_conto_vero.py`, 16 in `tests/test_conto_vero_g1.py`, 6 in
`tests/test_conto_vero_f5.py`, P1-P5, e 2 in `tests/test_portafoglio_audit.py`); nel quarto giro erano 47: in più ora cadono i test con il
file a 280 e il saldo finto a 10.000, perché il file sotto il minimo non vale (C306). Tutti si fermano alla prima accensione, come devono:
togliere il minimo nell'aiuto è corretto (il cambio si annulla a ogni test) e non nasconde un guasto di quei test. Quello che nessun test
prova con il minimo vero: Z6 (C311), Z7 (C309), Z8 (C310), Z9 (la mutazione I), Z10.

**Mutazioni** (`scratchpad/rev5dic/mutazioni_f.py`; test `test_conto_vero_g1.py`, `test_conto_vero.py`, `test_conto_vero_f5.py`,
`test_portafoglio_audit.py`, `test_demo_binance.py`; base: i 2 fallimenti che dipendono da git nella copia, tolti dal conto):

| Mutazione | Test che cadono |
|---|---|
| A prima accensione senza minimo | 1 (`test_minimo_la_prima_accensione_sotto_500_non_parte`) |
| B prima accensione con «<=» | 0 (il confine: 500 esatti, provato a mano in Z15) |
| C minimo duro anche con una fase (C304 com'era) | 1 (`test_minimo_un_prelievo_sotto_il_minimo_chiude_tutto_resta_vuoto_e_riparte_con_un_versamento`) |
| D file sotto il minimo accettato (C306 tolto) | 1 (`test_minimo_un_file_sotto_il_minimo_non_vale`) |
| E `ribilancia` riapre sotto il minimo | 1 (il test di Z2) |
| F `ribilancia` sotto il minimo senza segnare la decisione | 0 (innocua: il motivo duro del giro dopo ferma lo stesso) |
| G blocco della fase sotto il minimo tolto | 1 (il test di Z2) |
| H «sopra il minimo» non chiede la fase | 1 (il test di Z2) |
| I `sopra_il_minimo` non tolto dalla fase nuova | **0**: nella controprova ogni lunedì una fase nuova chiude e riapre tutto (Z9) |
| J «sopra il minimo» anche con il file | 0 (giusto: è la correzione di C310) |
| K «sopra il minimo» con «>» | 0 (il confine) |
| L C305: quota sul saldo (com'era) | 1 (`test_versamento_con_utili_non_realizzati_la_quota_sul_valore`) |
| M C307 tolto | 1 (`test_prelievo_con_i_redditi_in_errore_la_fase_aspetta`) |
| N C307 per ogni fase nuova | 0 (più prudente, innocua) |
| O minimo a 250 | 4 (la guardia e i tre test del minimo) |
| P sotto il minimo con una fase: motivo della fase invece che duro | 0 (con una fase in attesa la lascerebbe partire: con una posizione rimasta, C309, sarebbe meglio, ma solo al lunedì) |

**Controprove** (`scratchpad/rev5dic/controprova_f.py`): 
- C309 (nel ramo del minimo di `ribilancia`, con posizioni o ordini ancora su Binance, `chiudi_tutto` con il motivo «capitale della fase
  sotto il minimo con posizioni rimaste»): Z7 al lunedì M2 fermo e BUSDT chiusa al secondo tentativo dello stesso giro; Z7b senza
  posizioni, nessuna esposizione; test del conto vero: solo i 2 fallimenti di git della copia.
- C310 (condizione del file tolta, J): Z8 al lunedì M3 fase «saldo tornato sopra il minimo», capitale 600 (il file), ordini; test del
  conto vero: solo i 2 di git.
- Mutazione I: Z9 al lunedì M4 fase nuova con chiusure e riaperture (e così ogni lunedì): un test come Z9 la prende.

### Problemi del quinto giro

**C309 — Alto (per il commit e per l'accensione; nato con questo diff) — `bot/portafoglio/conto_vero.py:1235-1242`, `:1079-1092`**
- Cosa fa il codice: alla fase nuova sotto il minimo `parti_da_zero` chiude a mercato e mette i rifiuti in `errori_di_chiusura` senza
  fermarsi (`demo_binance.py:998-1003`); poi `ribilancia` vede il capitale sotto il minimo, segna la decisione fatta e torna, **senza
  rileggere le posizioni**. Prima del minimo era il ribilancio dello stesso giro a sistemare le posizioni rimaste (Z7c); adesso nessuno:
  `confronta` non guarda senza obiettivi, il fermo non c'è, e dal giro dopo il motivo duro dice «il conto resta vuoto».
- Guasto concreto (Z7, Z7b): conto da 1.000 con F5 aperto, Alessio preleva 600. Al lunedì Binance rifiuta la chiusura di BUSDT (un
  rifiuto vero capita: il filtro di prezzo sugli ordini a mercato in un momento agitato, un errore interno). BUSDT, 500 USDT di
  posizione corta su un conto di 400, resta aperta per settimane; l'allarme dice «vuoto». Alessio, che legge «vuoto» e «sotto il
  minimo», preleva quello che Binance gli lascia (circa 300: il margine della posizione è circa 100) e restano 100 USDT. Il bot vede il
  prelievo, ma il minimo è un motivo duro e la fase nuova non parte; lo stop guarda il valore del bot (400 + utili non realizzati):
  con BUSDT contro di 100 il conto vero è a zero e il bot vale 300, sopra lo stop a 260. Binance liquida prima che lo stop scatti.
  È il guasto di C304 che torna da un'altra porta.
- Correzione suggerita alla sessione principale: nel ramo del minimo di `ribilancia`, prima di segnare la decisione, rileggere
  posizioni e ordini aperti da Binance; se resta qualcosa, non dire «vuoto»: per esempio `chiudi_tutto` con un motivo chiaro («capitale
  sotto il minimo con posizioni rimaste dopo le chiusure»), così il fermo richiude ogni minuto con «solo riduzione», allarma dopo 3
  tentativi e chiede un «riparti» (controprova eseguita: Z7 senza posizioni rimaste dal minuto dopo); oppure richiudere a ogni giro
  finché il conto è vuoto. Test: Z7 (un rifiuto alla fase sotto il minimo: al giro dopo la posizione è chiusa, nessun ordine limite,
  nessun allarme «vuoto» finché non lo è).

**C310 — Medio (per l'accensione) — `conto_vero.py:1083`**
- Con il file del capitale (valido, quindi da 500 in su) il ramo «saldo tornato sopra» non vale (`cr.get("limite_del_file") is None`):
  file 600, prelievo che porta il saldo a 300, fase a 300 e conto vuoto; Alessio versa 500 (saldo 800): il conto resta vuoto per
  sempre e l'allarme dice «finché il saldo non torna sopra (un versamento)» con il saldo a 800 (Z8). Esce solo cambiando o togliendo il
  file. Non c'è rischio di perdita (il conto è vuoto), ma F5 non lavora e l'allarme chiede una cosa già fatta.
- La condizione non serve: con il file da 500 in su e il saldo da 500 in su il capitale della fase nuova (il più basso dei due) è
  sopra il minimo, nessun giro a vuoto. Correzione: togliere la condizione del file (controprova J: Z8 riparte al lunedì M3 con 600;
  la suite del conto vero passa). Test: Z8.

**C311 — Medio (per l'accensione; decisione di Alessio) — `conto_vero.py:1079`, `:1235`**
- Il minimo guarda il capitale della fase, non il valore del bot. Con un capitale da 500 in su: dopo uno stop e un «riparti» accettato
  (il pavimento è il 65% del capitale di partenza) F5 riapre con quello che c'è (Z6: 480 USDT, stop a 455); con le perdite F5 continua
  a ribilanciare sotto 500 (Z4: 490). Il fondo è il pavimento: 325 USDT con un capitale di 500. È proprio la zona in cui, secondo
  l'audit di F5, i minimi di Binance rifiutano molte variazioni. Nel quarto giro Z4 teneva le posizioni senza ribilanciare; ora le
  ribilancia: è una scelta, non scritta.
- Correzione suggerita: decidere con Alessio (Decisioni, punto 2). La proposta del revisore: almeno il «riparti» sotto il minimo non
  riapre (resta vuoto finché non si versa, come dopo un prelievo); per le perdite a metà fase, la sua scelta. Test: Z6.

**C312 — Medio (per l'accensione) — `conto_vero.py:1192-1195`**
- La fase del prelievo aspetta finché l'ultima lettura dei redditi è in errore, senza limite di tempo. Per un errore di un giro è
  giusto (Z5, Z13). Ma se l'errore dura (Binance cambia qualcosa, la finestra della lettura troppo lunga dopo una macchina ferma: vedi
  Domande), la fase non parte mai: le posizioni restano quelle del capitale di prima e lo stop guarda il valore del bot (C283, che
  finiva al lunedì, ora senza fine). Intanto l'allarme `ordini_vietati` dice «alla prossima decisione il bot chiude tutto» (Z13: falso
  finché i redditi non tornano) e quello `redditi` non dice che una fase aspetta.
- Correzione suggerita: un limite all'attesa (per esempio alla decisione dopo, o dopo qualche ora di errori di fila) oltre il quale
  il prelevato si misura dalla differenza del saldo (controprova A5 del quarto giro: Z5 senza stop); e un allarme che dica «fase del
  prelievo in attesa dei redditi». Test: Z13 con i redditi rotti oltre il limite.

**C313 — Basso — testi, prove e test**
- L'allarme del prelievo promette «riparte da zero» anche quando il saldo è sotto il minimo (Z2: chiude e resta vuoto) (`:1057-1059`).
- Le docstring di `_prelevato` (`:955-957`: «senza movimenti letti ... quella differenza», ora zero), di `_aggiungi_versamento`
  (`:901-905`: «si aggiunge ... al massimo dello stop», ora in proporzione sul valore) e di `_fase_dal_saldo` (`:647-653`: non nomina
  la fase «saldo tornato sopra il minimo»); `docs/conto_vero.md` non nomina il minimo; `_ambiente` (avvio e `/conto_vero/avvio`) non
  scrive il minimo. Restano da C308.
- Test che mancano: la mutazione I sopravvive (sopra); B, F, K (i confini e il segno della decisione), N (C307 per ogni fase nuova),
  P sopravvivono senza danno visibile; nessun test con il minimo vero per Z6, Z7, Z8, Z9, Z10.
- Z14: prelevare sotto il minimo e poi riversare fa ripartire la serie dello stop (585 invece di 845 sullo stesso conto da 900); con
  il prelievo e il versamento in proporzione (C300) «versa e riprendi» invece torna com'era. Ci vogliono due azioni di Alessio e una
  settimana a conto vuoto: va solo detto (Decisioni, punto 3).

**Stato dei problemi dei giri di prima**
- **C304**: chiuso nel working tree (Z2, Z2c; il suo test cade con le mutazioni C, E, G, H); C309 è il caso della chiusura rifiutata.
- **C305**: chiuso nel working tree (Z1; test che cade con L).
- **C306**: chiuso nel working tree (Z3, Z3b; test che cade con D).
- **C307**: chiuso nel working tree per un errore e per tre giorni (Z5, Z13; test che cade con M); resta C312.
- **C285**: chiuso per la prima accensione (Z15) e dopo un prelievo (Z2); aperto per il «riparti» e le perdite (C311).
- **C308**: in parte (i test di Z1, Z2, Z5 ci sono; Z3b c'è come prima accensione con il file); testi in C313.
- Invariati: 54 (ii) Alto; 70, 180, 181, C281, C283, C289 Medi; 78, 182, 217, 221, 271-273, 275, C282, C284, C290-C292, C295-C297,
  C301, C302 Bassi.

### Invarianti modificati (quinto giro)

- **Capitale minimo 500 USDT** (`conto_vero.py:154`), rifatto: alla prima accensione (senza fase) il saldo sotto il minimo è un motivo
  duro; una fase nuova sotto il minimo (dopo un prelievo) chiude tutto e non riapre; il conto resta vuoto finché il saldo non torna
  sopra, poi alla decisione dopo una fase nuova «saldo tornato sopra il minimo» con serie nuova dello stop; un numero nel file sotto il
  minimo non vale. Non guarda il valore del bot (C311). Il valore lo decide Alessio.
- **Versamento**: la quota si calcola sul valore del bot con gli utili non realizzati (lo stesso valore dello stop).
- **Prelievo**: la fase nuova del prelievo parte solo con l'ultima lettura dei redditi buona.
- Invariati: limiti fissi, demo, pulsanti, indirizzi, `DRY_RUN`, approvazione della versione, ordine dei giri, i 10 milioni tecnici.

### Decisioni per Alessio (quinto giro)

1. **Capitale minimo**: 500 USDT va bene? (Non è misurato: l'audit di F5 ha visto i rifiuti a 280-300.) Sotto il minimo dopo un
   prelievo ora il bot **chiude tutto e resta vuoto** finché non si versa (la proposta del quarto giro): va bene così?
2. **Sotto il minimo con le perdite o dopo un «riparti»** (C311): oggi F5 continua fino al pavimento (325 con un capitale di 500). Tenere
   così, chiudere e restare vuoti, o almeno non riaprire con un «riparti» sotto il minimo (proposta del revisore)?
3. **Prelevare sotto il minimo e poi riversare** fa ripartire lo stop da capo (Z14). Va bene?
4. Restano dai giri di prima: versamenti e prelievi in proporzione (C300, W4, W14); premi di Binance come versamento; capitale senza
   prova (C289); file più alto del saldo (C297); margine separato (182); stop sul valore del bot dopo un prelievo (C283); pesi solo al
   lunedì (180); attese fino al lunedì (181); decisioni da riscrivere (C281).

### Domande aperte (quinto giro)

1. Per la sessione principale: C309, strada 1 (correggere, con Z7 come test) o strada 2 (commit solo di C305 e C307)?
2. Per la sessione principale: C310 nello stesso commit (una condizione tolta, controprova eseguita)?
3. Binance: `/fapi/v1/income` accetta una finestra fra `startTime` e `endTime` di più di 7 giorni? Dopo una macchina ferma per oltre una
   settimana il bot chiede tutto in una volta (`conto_vero.py:736-745`); se Binance rifiuta, i redditi restano in errore per sempre e,
   con C307, la fase del prelievo non parte mai (C312). Da provare sul demo prima dell'accensione.
4. Dai giri di prima: i premi di Binance entrano nel `walletBalance` della riga USDT dei future? Il limite tecnico di 10 milioni deve
   fermare anche un saldo letto 2-3 volte più grande del vero?

### Cosa manca per l'accensione con soldi veri (aggiornato)

Alti: 54 (ii), **C309**. Medi: 70, 180, 181, C281, C283, C289, **C310, C311, C312**. Bassi: 78, 182, 217, 221, 271-273, 275, C282, C284,
C290-C292, C295-C297, C301, C302, C308, **C313**. Fuori dal codice: regole di Firebase pubblicate e pulsanti provati; la «solo riduzione»
sotto il minimo vista sul demo; margine di mantenimento delle monete di F5; la finestra di `/fapi/v1/income` (Domande, 3); prove S1b,
S2b, S4, `mutazioni2.py`, W13 rifatte; Z6, Z7, Z8, Z13 rifatte dopo le correzioni; le decisioni di Alessio sul minimo e sulla
proporzione; revisione nuova sul commit dell'accensione.


## Sesto giro (5 dicembre 2026, pomeriggio)

### Riepilogo e verdetto

**REQUEST CHANGES per il commit così com'è** (un problema Alto, C314: è il resto di C309). Rivista solo la differenza rispetto al quinto
giro, nella copia `scratchpad/rev6dic/copia` (mai nel repository). Impronte rivedute: `bot/portafoglio/conto_vero.py`
**31b5c8792f77e5dee664d54b416fa859**, `tests/test_conto_vero_f5.py` **ec029279e22d52be6736ed04d5b2f652**; invariati rispetto al quinto
giro `tests/test_conto_vero.py` df5862b6, `tests/test_conto_vero_g1.py` 4f461c71, `bot/main.py` 6448c1a2, `demo_binance.py` 3cac1aeb,
`bot/risk/`, `firebase/` (controllato con `diff -rq` di `bot/` e `tests/` fra la copia del quinto giro e il working tree: solo i due file).

- **C309: chiuso per il caso del quinto giro.** Alla fase nuova sotto il minimo, con la chiusura di BUSDT rifiutata, `ribilancia`
  rilegge il conto, trova BUSDT e chiama `chiudi_tutto`: BUSDT si chiude nello stesso giro, il conto è fermo con il motivo «capitale
  della fase 400.00 USDT sotto il minimo di 500 con posizioni o ordini rimasti dopo le chiusure: si richiude ogni minuto», nessun ordine
  limite, nessun allarme «vuoto» (Z7 rifatta). Dopo un altro prelievo il conto è fermo e vuoto (niente liquidazione, Z7b rifatta); il
  «riparti» è accettato e il conto resta vuoto con l'allarme giusto; con un versamento riparte al lunedì dopo con 700.
- **C314 (Alto, nuovo: il resto di C309)**: il controllo è **una lettura sola, in un giro solo**. Se quella lettura fallisce (un 503, un
  errore di rete, i limiti di Binance) l'errore risale, il giro dopo `motivo_niente_ordini` blocca prima di `ribilancia` e il controllo
  non torna mai più: BUSDT resta aperta tutta la settimana e il lunedì dopo, senza fermo, con l'allarme «il conto resta vuoto» (Z7d con
  un 503, Z7e con un errore di rete). È esattamente il guasto di C309, più raro (servono due guasti di fila) ma con lo stesso danno.
  Correzione di poche righe, controprova eseguita (K, sotto).
- **C310: chiuso.** Con il file a 600 e il saldo tornato a 800 il lunedì dopo riparte con 600, «saldo tornato sopra il minimo», ordini
  limite (Z8 rifatta; test che cade solo con la condizione del file rimessa, R2).
- **Test Z9**: cade solo con la mutazione I (R3). La parte «mutazione I sopravvive» di C313 è chiusa.
- **Test**: suite intera `python3 -m pytest tests/ -q` nel repository (working tree con queste impronte): **3155 passed in 211 s**, nessun fallimento (impronte uguali prima e dopo). Nella copia
  i test del conto vero, del demo e dell'audit del portafoglio: 278 passati e i soliti 2 di git (la copia non è un repository).

Strade per la sessione principale:
1. applicare la correzione di C314 (controprova K o un'altra forma che non dipenda da una lettura sola quando una chiusura è stata
   rifiutata), con un test come Z7d, e rimandarmi solo quella parte;
2. oppure non committare il minimo e restare a `d9304d68`.

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, non committato sopra `d6864315` (percorso in HEAD = `d9304d68`).
- `bot/portafoglio/conto_vero.py`: `:1082-1084` (C310: tolta `and cr.get("limite_del_file") is None`, più il commento);
  `:1237-1243` (C309: nel ramo del minimo di `ribilancia`, `_conto` e `openOrders`; se resta qualcosa `return self.chiudi_tutto(...)`).
- `tests/test_conto_vero_f5.py:489-563`: `M4`, `_prelievo_sotto_il_minimo`, `_versa`; tre test:
  `test_minimo_chiusura_rifiutata_alla_fase_sotto_il_minimo_si_richiude` (`:513`, Z7),
  `test_minimo_con_il_file_si_riparte_dopo_un_versamento` (`:529`, Z8),
  `test_minimo_dopo_la_ripartenza_il_lunedi_dopo_niente_fase_nuova` (`:546`, Z9).
- Invarianti coinvolti: capitale minimo (fase sotto il minimo), conto fermo e «riparti», «Binance prevale».

### Checklist A–F (sesto giro, solo la differenza)

**A. Limiti fissi e interruttori.** `bot/risk/hard_limits.py` non toccato **OK**. Nessun limite spostato in configurazione **OK**.
Parametri della dashboard e limiti del demo **NON APPLICABILE**. Pulsante: il ramo nuovo usa `chiudi_tutto` (`demo_binance.py:1111-1150`),
che scrive e salva il fermo su file prima delle chiusure, anche senza Firebase **OK**.

**B. Ordini.** Nel ramo nuovo nessun ordine che apre; le chiusure sono a mercato con «solo riduzione» dalla posizione letta
(`demo_binance.py:1570-1577`) **OK**. Leva, passi, identificativi: non toccati **NON APPLICABILE**. Stop per posizione: **NON APPLICABILE**
(F5 a portafoglio: stop sul conto e pulsante, invariati).

**C. Stato e resilienza.** Binance prevale con una lettura buona (Z7) **OK**; con la lettura fallita una volta, o con un riavvio fra la
fase salvata e il controllo, il bot dice «vuoto» e Binance ha una posizione per settimane **PROBLEMA** (C314; Z7d, Z7e, Z7f). Errori delle
interfacce: un errore in quella lettura non si riprova mai **PROBLEMA** (C314). Firebase che non risponde: il fermo si salva su file
**OK**. Lo `stato` su Firebase può dire «acceso» con il conto fermo (Z7g) **PROBLEMA** Basso (C316).

**D. Separazione.** Indirizzi, chiavi, `DRY_RUN`: non toccati **NON APPLICABILE**.

**E. Segreti.** Nessun segreto nel diff (testi, test) **OK**.

**F. Test.** Tre test nuovi; R1, R2, R3 cadono ciascuna in un test solo, quello giusto **OK**; manca un test con la lettura fallita dopo il
rifiuto (Z7d) **PROBLEMA** (C314); il ramo «solo ordini aperti, nessuna posizione» non ha test (R4 sopravvive) **PROBLEMA** Basso (C315).
Suite: **3155 passed in 211 s**, nessun fallimento (impronte uguali prima e dopo).

### Le prove del sesto giro (`scratchpad/rev6dic/copia/tests/test_prove_6dic.py`)

| Prova | Cosa | Esito |
|---|---|---|
| Z7 rifatta | Prelievo di 600 (saldo 400), al lunedì M2 Binance rifiuta una volta la chiusura di BUSDT | BUSDT chiusa al secondo tentativo nello stesso giro; fermo «capitale della fase 400.00 USDT sotto il minimo ...»; nessun ordine limite; il fermo segna «vuoto»; lunedì M3 niente |
| Z7b rifatta | Dopo Z7 altri 300 prelevati (saldo 100); «riparti»; versati 600 | fermo e vuoto (niente esposizione); «riparti» accettato, `blocco_duro`, allarme «resta vuoto» (vero); lunedì M3 niente; lunedì M4 fase da 700 «saldo tornato sopra il minimo», 2 ordini limite |
| **Z7d** | Come Z7, e la lettura del conto subito dopo `parti_da_zero` risponde 503 una volta | **BUSDT −9,998 resta** tutta la settimana e il lunedì M3; nessun fermo; allarme «il conto resta vuoto»; l'errore del giro sparisce al giro dopo (C314) |
| **Z7e** | Come Z7d con un errore di rete (timeout) | come Z7d (C314) |
| Z7f | Come Z7, il processo si ferma fra la fase salvata e il controllo (simulato: `ribilancia` non gira in quel giro) | come Z7d (C314, residuo anche con K: Basso, C315) |
| Z7g | Z7 con la valutazione dell'ora nello stesso giro | `/conto_vero/stato` dice «acceso» con il conto fermo, e resta così fino al «riparti» (C316) |
| Z8 rifatta | File 600, saldo 1.000; prelievo di 700 (saldo 300); versati 500 (saldo 800) | lunedì M2 capitale 300, vuoto; dopo il versamento fase chiesta; lunedì M3 capitale **600**, «saldo tornato sopra il minimo», ordini |

**Mutazioni** (`scratchpad/rev6dic/mutazioni_g.py`, log `mutazioni_g.log`; test del conto vero, del demo e dell'audit del portafoglio,
280 test; base: i 2 di git):

| Mutazione | Test che cadono |
|---|---|
| R1 correzione di C309 tolta | 1 (`test_minimo_chiusura_rifiutata_alla_fase_sotto_il_minimo_si_richiude`) |
| R2 condizione del file rimessa | 1 (`test_minimo_con_il_file_si_riparte_dopo_un_versamento`) |
| R3 mutazione I (`sopra_il_minimo` non tolto) | 1 (`test_minimo_dopo_la_ripartenza_il_lunedi_dopo_niente_fase_nuova`) |
| R4 solo le posizioni, non gli ordini aperti | 0 (C315) |
| R5 `chiudi_tutto` senza `return` | 0 (innocua: il fermo c'è lo stesso; poi stampa «resta vuoto») |

**Controprova K** (correzione di C314 applicata alla copia, poi rimessa com'era; impronta della copia dopo: 31b5c879):

```python
            errori = (st.get("conto_ridotto") or {}).get("errori_di_chiusura")
            try:
                _, _, rimaste = self._conto(c)
                aperti = c.chiedi("GET", "/fapi/v1/openOrders", firmata=True)
            except (RuntimeError, OSError, demo.LimiteBinance):   # requests.RequestException è un OSError
                rimaste = aperti = None
            if errori or rimaste or aperti or rimaste is None:
                return self.chiudi_tutto(...)                       # stesso motivo di adesso
```

Esito: Z7d e Z7e fermi, BUSDT chiusa nello stesso giro; Z7, Z7b, Z8 uguali; i 280 test come prima (solo i 2 di git). Z7f resta (il
riavvio in quei secondi). Con K anche una lettura fallita senza rifiuti ferma il conto: prudente, costa un «riparti» a un conto già vuoto.

### Problemi del sesto giro

**C314 — Alto (per il commit e per l'accensione; il resto di C309) — `bot/portafoglio/conto_vero.py:1236-1243`**
- Cosa fa il codice: alla fase nuova sotto il minimo `parti_da_zero` (`demo_binance.py:996-1003`) mette i rifiuti in
  `errori_di_chiusura` e salva la fase; poi `ribilancia` rilegge `/fapi/v2/account` e, se servono, gli ordini aperti. Se quella lettura
  solleva (`RuntimeError` per un 503 o un -1001, `requests.RequestException` per la rete, `LimiteBinance`), l'eccezione risale a `_giro`
  (`demo_binance.py:1217-1227`): «si riprova fra 30 minuti». Ma al giro dopo `motivo_niente_ordini` vede il capitale sotto il minimo e il
  saldo sotto il minimo, dà un motivo duro (`conto_vero.py:1090-1093`) e `ribilancia` non gira più: il controllo non si ripete mai. Lo
  stesso se il processo si ferma in quei secondi (fra il salvataggio della fase e il controllo ci sono una scrittura su Firebase e una
  lettura da Binance).
- Guasto concreto (Z7d, Z7e): conto da 1.000 con F5 aperto, Alessio preleva 600. Lunedì alle 00:05 Binance ha un momento difficile:
  rifiuta la chiusura di BUSDT (-1001, errore interno) e, un attimo dopo una lettura andata bene, risponde 503 anche alla lettura del
  conto. BUSDT (circa 500 USDT di posizione corta su 400) resta aperta per settimane; l'allarme dice «il conto resta vuoto»; l'errore del
  giro sparisce al giro dopo. Se Alessio, leggendo «vuoto», preleva quello che resta, si torna a Z7b del quinto giro: lo stop guarda il
  valore del bot, Binance liquida prima. Rispetto a `d9304d68` (senza il minimo) è una regressione: lì la lettura fallita si riprova dopo
  30 minuti e il ribilancio sistema la posizione.
- Perché Alto e non Medio: servono due guasti di fila, quindi è più raro di C309; ma i due guasti non sono indipendenti (i rifiuti per
  errore interno o sovraccarico arrivano a gruppi, insieme alle letture che falliscono), il danno è quello di C309, si rompe l'invariante
  «lo stato di Binance prevale» per settimane, e la correzione è di poche righe e già provata.
- Correzione suggerita alla sessione principale: non far dipendere il controllo da una lettura sola quando una chiusura è stata
  rifiutata: con `errori_di_chiusura` della fase non vuoti, `chiudi_tutto` senza bisogno di leggere; se la lettura fallisce, trattarla
  come «non si sa» e chiudere lo stesso (come `_da_fermo`, problema 36): controprova K. `chiudi_tutto` salva il fermo prima di leggere,
  quindi anche se la sua lettura fallisce `_da_fermo` richiude ogni minuto. Più robusta (copre anche Z7f): una chiave «da verificare»
  scritta da `parti_da_zero` quando il capitale è sotto il minimo, tolta solo dopo una lettura vuota, controllata dalle protezioni a ogni
  minuto. Test: Z7d (rifiuto e 503 sulla lettura dopo: fermo, BUSDT chiusa entro il minuto dopo, nessun allarme «vuoto»).

**C315 — Basso — test e residuo**
- Il ramo «ordini aperti senza posizioni» del controllo nuovo non ha test (R4 sopravvive).
- Con K resta il riavvio del processo nei secondi fra la fase salvata e il controllo (Z7f): raro; lo copre la variante con la chiave
  «da verificare».

**C316 — Basso — testi dopo il fermo sotto il minimo**
- `_giro` dopo `_ordini_del_giro` fa la valutazione dell'ora anche se il giro ha appena fermato il conto (`demo_binance.py:1212-1215`):
  se cade nello stesso minuto (circa una volta su 60), `/conto_vero/stato` dice «acceso» con il conto fermo fino al «riparti» (Z7g).
  La scheda della dashboard mostra il fermo dal suo nodo (`ComandiContoVero.tsx:174-177`), quindi il danno è solo nel testo dello stato.
  È il primo `chiudi_tutto` chiamato dentro il giro degli ordini: prima non succedeva.
- Il secondo passo del «riparti» sulla dashboard dice che il conto «riapre le posizioni con soldi veri» (`ComandiContoVero.tsx:192`):
  dopo questo fermo, sotto il minimo, resta vuoto finché non si versa.

**Stato dei problemi dei giri di prima**
- **C309**: chiuso per il caso del quinto giro (Z7, Z7b; test che cade con R1); il resto è C314.
- **C310**: chiuso (Z8; test che cade con R2).
- **C313**: chiusa la parte «mutazione I sopravvive» (test Z9, cade con R3); il resto (testi, docstring, Z14) aperto.
- C311, C312: aperti, non toccati.

### Invarianti modificati (sesto giro)

- **Fase sotto il minimo con posizioni o ordini rimasti dopo le chiusure**: il conto vero si **ferma** (`chiudi_tutto`), richiude ogni
  minuto e riparte solo con il «riparti» di Alessio (`conto_vero.py:1236-1243`). Stato nuovo che chiede un'azione sua.
- **Con il file del capitale**, il saldo tornato sopra il minimo fa ripartire il conto alla decisione dopo con il numero del file, o con
  il saldo se più basso (`conto_vero.py:1084`).
- Invariati: limiti fissi, demo, pulsanti, indirizzi, `DRY_RUN`, approvazione della versione, i 10 milioni tecnici.

### Decisioni per Alessio (sesto giro)

1. Dopo una chiusura rifiutata sotto il minimo il conto vero si ferma e aspetta il suo «riparti», anche se la posizione si è chiusa al
   secondo tentativo nello stesso minuto; finché non preme «riparti» anche un versamento non lo fa ripartire. Va bene così? (L'altra
   strada è richiudere a ogni giro senza fermarsi.)
2. Restano le decisioni del quinto giro (minimo 500 e conto vuoto sotto il minimo; C311; Z14; i punti dei giri di prima).

### Domande aperte (sesto giro)

1. Per la sessione principale: C314 con la controprova K (o la variante con la chiave «da verificare»), con il test Z7d; oppure strada 2
   (niente commit del minimo)?
2. Restano dal quinto giro: la finestra di `/fapi/v1/income` oltre 7 giorni dopo una macchina ferma (C312); i premi di Binance nel
   `walletBalance` della riga USDT; il limite tecnico di 10 milioni contro un saldo letto 2-3 volte più grande del vero.

### Cosa manca per l'accensione con soldi veri (aggiornato)

Alti: 54 (ii), **C314**. Medi: 70, 180, 181, C281, C283, C289, C311, C312. Bassi: 78, 182, 217, 221, 271-273, 275, C282, C284, C290-C292,
C295-C297, C301, C302, C308, C313 (in parte), **C315, C316**. Fuori dal codice: regole di Firebase pubblicate e pulsanti provati; la «solo
riduzione» sotto il minimo vista sul demo; margine di mantenimento delle monete di F5; la finestra di `/fapi/v1/income`; prove S1b, S2b,
S4, `mutazioni2.py`, W13, Z6, Z13, Z7d rifatte dopo le correzioni; le decisioni di Alessio sul minimo e sulla proporzione; revisione
nuova sul commit dell'accensione.


## Settimo giro (5 dicembre 2026, sera): solo C314

### Riepilogo e verdetto

**APPROVE** per questa parte. Impronte rivedute: `bot/portafoglio/conto_vero.py` **669e5f693b544fa045bacd1da1af0d59**,
`tests/test_conto_vero_f5.py` **c4a179ef3b38786d9ef411501318b720**; il resto di `bot/` e `tests/` è uguale al sesto giro
(`diff -rq` con la copia del sesto giro; invariati `test_conto_vero.py` df5862b6, `test_conto_vero_g1.py` 4f461c71, `main.py` 6448c1a2,
`demo_binance.py` 3cac1aeb, `bot/risk/`, `firebase/`). Copia di lavoro `scratchpad/rev7dic/copia`, mai il repository.

- **C314: chiuso** (tranne il riavvio nella finestra, Z7f, che la sessione principale manda nel backlog come Basso dentro C315). La
  correzione è la controprova K, identica (`conto_vero.py:1241-1250`), con «forse rimasti» nel motivo e un commento. Z7d (503 sulla
  lettura dopo il rifiuto) e Z7e (errore di rete) ora fermano il conto e BUSDT si chiude nello stesso giro; Z7, Z7b, Z8 uguali al
  sesto giro; Z7f resta come prima.
- **Test nuovo** `test_minimo_chiusura_rifiutata_e_lettura_fallita_si_ferma_lo_stesso` (`tests/test_conto_vero_f5.py:566`): cade con K
  tolta (H1, solo lui), come detto dalla sessione principale. Il falso allarme (fermo sempre, H5) lo prendono tre test.
- **Basso nuovo C317**: i due inneschi di K (errori di chiusura, lettura fallita) si coprono a vicenda e nessun test li separa (H2, H3
  sopravvivono); restringere le eccezioni al solo `RuntimeError` (H4) sopravvive ai test e rimette C314 per un errore di rete (Z7e).
  Solo una guardia per il futuro: il codice di oggi è giusto.
- **Test**: suite intera rilanciata da me nel repository: **3156 passed in 219 s, nessun fallimento (impronte uguali prima e dopo)**. Test del conto vero, del demo e dell'audit del portafoglio
  nella copia: 279 passati e i soliti 2 di git.

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, non committato sopra `d6864315` (percorso in HEAD = `d9304d68`).
- `bot/portafoglio/conto_vero.py:1236-1250` (ramo del minimo di `ribilancia`); `tests/test_conto_vero_f5.py:566-588`.
- Invarianti coinvolti: fase sotto il minimo, conto fermo e «riparti», «Binance prevale».

### Checklist A–F (settimo giro, solo la differenza)

**A.** Limiti fissi e pulsanti non toccati **OK**; il ramo usa `chiudi_tutto`, che salva il fermo su file prima di leggere **OK**.
**B.** Nessun ordine che apre; chiusure con «solo riduzione» dalla posizione letta **OK**.
**C.** Binance prevale anche con la lettura fallita (Z7d, Z7e) **OK**; un riavvio in quei secondi no (Z7f) **PROBLEMA** Basso, già nel
backlog (C315). Limiti di Binance nella lettura: si va al fermo; `chiudi_tutto` rilegge, il limite risale e il fermo riprova ogni minuto,
come `_da_fermo` **OK** (con un blocco 418 parte al massimo una richiesta in più, la stessa del fermo).
**D.** Indirizzi, chiavi, `DRY_RUN` non toccati **NON APPLICABILE**.
**E.** Nessun segreto nel diff **OK**.
**F.** Test di Z7d presente e utile (H1) **OK**; inneschi e tipi di errore non separati dai test **PROBLEMA** Basso (C317). Suite:
**3156 passed in 219 s, nessun fallimento (impronte uguali prima e dopo)**.

### Prove e mutazioni (`scratchpad/rev7dic/mutazioni_h.py`, log `mutazioni_h.log`; 281 test; base: i 2 di git)

| Mutazione | Test che cadono | Z7d / Z7e |
|---|---|---|
| H1 K tolta (correzione del sesto giro) | 1 (il test nuovo) | BUSDT resta / resta |
| H2 senza gli errori di chiusura | 0 | fermo / fermo |
| H3 senza la lettura fallita | 0 | fermo / fermo |
| H4 eccezioni: solo `RuntimeError` | 0 | fermo / **BUSDT resta** |
| H5 sempre fermo (falso allarme) | 3 (C304, Z8, Z9) | fermo / fermo |

### Problemi del settimo giro

**C317 — Basso — `tests/test_conto_vero_f5.py:566`**: il test usa un rifiuto più un 503, quindi i due inneschi di K scattano insieme e un
503 è un `RuntimeError`. Togliere uno dei due inneschi (H2, H3) o restringere le eccezioni (H4) non fa cadere niente; con H4 un errore
di rete rimette C314 (Z7e). Correzione suggerita per il backlog: un secondo test con un errore di rete (`requests.exceptions.ReadTimeout`)
sulla lettura e nessun rifiuto, che controlli il fermo.

**Stato**: C314 chiuso (Z7f resta come Basso in C315); C315, C316 nel backlog come Bassi (decisione della sessione principale).

### Invarianti modificati (settimo giro)

- Fase sotto il minimo: il conto vero si ferma anche quando una chiusura è stata rifiutata o quando la lettura dopo le chiusure fallisce
  (prima: solo con posizioni o ordini letti). Una lettura fallita senza rifiuti ferma un conto già vuoto: costa un «riparti».
- Invariati: limiti fissi, demo, pulsanti, indirizzi, `DRY_RUN`, i 10 milioni.

### Decisioni per Alessio (settimo giro)

1. La decisione 1 del sesto giro (fermo fino al «riparti» anche se la posizione si chiude al secondo tentativo) la porta la sessione
   principale; ora vale anche per una lettura fallita dopo le chiusure, senza rifiuti. Finché non risponde resta il comportamento prudente.
2. Restano quelle del quinto giro.

### Domande aperte (settimo giro)

1. Restano dal quinto giro: la finestra di `/fapi/v1/income` oltre 7 giorni dopo una macchina ferma (C312); i premi di Binance nel
   `walletBalance` della riga USDT; il limite tecnico di 10 milioni contro un saldo letto 2-3 volte più grande del vero.

### Cosa manca per l'accensione con soldi veri (aggiornato)

Alti: 54 (ii). Medi: 70, 180, 181, C281, C283, C289, C311, C312. Bassi: 78, 182, 217, 221, 271-273, 275, C282, C284, C290-C292, C295-C297,
C301, C302, C308, C313 (in parte), C315, C316, **C317**. Fuori dal codice: regole di Firebase pubblicate e pulsanti provati; la «solo
riduzione» sotto il minimo vista sul demo; margine di mantenimento delle monete di F5; la finestra di `/fapi/v1/income`; prove S1b, S2b,
S4, `mutazioni2.py`, W13, Z6, Z13 rifatte; le decisioni di Alessio sul minimo, sul fermo sotto il minimo e sulla proporzione; revisione
nuova sul commit dell'accensione.
