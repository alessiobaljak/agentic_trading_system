# Revisione del 19 dicembre 2026: G1 con la tendenza (pieno e a metà peso) nel paper del bot

## Riepilogo e verdetto

**APPROVE per il commit** (nessun problema Bloccante né Alto). **Per il riavvio: dal codice sì**, ma con una decisione di Alessio
(decisione 1): con le due nuove il giro di mezzanotte dura circa 8 minuti e mezzo in più, e in quel tempo lo stop sul conto e il pulsante
«chiudi tutto» del demo non si controllano (C401, Medio).

Cosa regge:
- il filtro è quello della ricerca: stessi giorni, la candela del giorno ancora aperta fuori, regola dei 5, somma 1 per lato, poi il 300%;
- la banda salvata nello stato resta quella pura di G1 (provato per quattro giorni di fila, anche quando le tendenze si girano);
- file di stato, interruttori e rami di Firebase sono separati da quelli di G1; il demo e il conto vero non leggono i file nuovi;
- un errore di una delle due non ferma l'altra né il giro;
- `DRY_RUN` non cambia; il paper fa solo letture pubbliche, senza chiavi.

Cosa non regge del tutto:
- il vincolo «non cambiare i tempi dei giri esistenti» vale solo dentro il giro di mezzanotte. Il giro dopo (demo, battito) parte circa
  8 minuti e mezzo più tardi (C401);
- il paper delle due nuove compra circa 13 e 18 minuti dopo G1 e parte da una banda vuota. Il confronto con G1 non è alla pari, e
  proprio nella prima ora la revisione della prova 275 ha messo metà del vantaggio (C402, Medio).

## Oggetto

- Branch `claude/brave-albattani-1b12fv`. Modifica non committata sopra `adf9fcf` (diff md5 acc09b78, più tre file nuovi). A fine revisione HEAD è `73d3860`: in mezzo solo ricerca (prove 277-279) e battito; i file rivisti hanno le stesse impronte.
- File toccati, con le impronte md5:
  - `bot/portafoglio/f5.py`: 88faf768 → 7652ca5d;
  - `bot/main.py`: 43695ed9 → f23329e1;
  - `tests/test_main_audit.py`: 95d1d691 → 9fadae5a;
  - `tests/test_strategie_restano_accese.py`: → 85b5c3af;
  - `.gitignore`: 892352ea → 47588f60;
  - file nuovi: `tests/test_paper_g1t.py` 38a7d44e, `ops/paper_g1t_acceso` ddbbe8f5, `ops/paper_g1tm_acceso` 6305660b.
- Invariati (controllato con `git diff --quiet HEAD`): `bot/risk/`, `bot/config.py`, `firebase/`, `bot/execution/`,
  `demo_binance.py` (f01ba524), `conto_vero.py` (01c920e6), `miscela.py` (d4aeaf0f).
- Il codice nuovo:
  - `f5.py:854-926`: `tendenza_20` `:858`, `filtro_tendenza` `:867`, `PaperG1T` `:894` (modo «s») e `PaperG1TM` `:919` (modo «m»);
  - `f5.py:531`: una chiave `filtro_tendenza` nel ribilancio pubblicato. Vale None per F5, G1, G11 e G1N, come `neutralita`;
  - `main.py:501-504` crea i due oggetti; `main.py:2782-2789` sono i due giri, ognuno nel suo `try`, dopo gli eventi.
- La macchina:
  - gira `0db259e` dal riavvio del 18 dicembre alle 06:10 UTC (`ops/results/0846-19dic-log-ribilancio.md:85-95`). Contiene già C320,
    C324-C327, `55526a4`, `1f4ad62` e `6c1796e`;
  - il riavvio caricherebbe solo questa modifica e la miscela `15e8b18`. La miscela è spenta e il conto vero pure; le sue impronte sono
    uguali a quelle approvate il 18 dicembre.
- Invarianti coinvolti:
  - l'ordine dei giri del bot;
  - la frequenza dei controlli del demo (stop sul conto ogni minuto, `demo_binance.py:111`, e il pulsante) e del battito;
  - la separazione dei file delle decisioni (`demo_binance.py:102`, `conto_vero.py:189-190`).

## Checklist A–F

**A. Limiti fissi e interruttori**
- Valori di `hard_limits.py`: **OK**, invariati (`bot/risk/` non toccata). Test: `tests/test_risk.py` e `tests/test_sizing.py` 20 passed.
- Nessun limite spostato in configurazione, ambiente o Firebase: **OK** (`config.py` invariato).
- Parametri della dashboard (`user_risk_settings`): **NON APPLICABILE**, invariati (vecchio sistema fermo).
- Limiti di G1 sul demo come costanti: **OK**, invariati (`demo_binance.py:111`, `:120`). Test
  `test_decisione_4_i_limiti_del_demo_sono_fissi` e `test_i_limiti_del_conto_vero_sono_fissati`: 2 passed.
- Pulsante che chiude tutto: **PROBLEMA (C401, Medio)**. Il codice è invariato e funziona anche senza Firebase. Ma a mezzanotte si legge
  circa 8 minuti e mezzo più tardi: oggi il buco va dalle 00:10 alle 00:18:30, poi andrebbe fino alle 00:27 circa.

**B. Ordini**
- Passi, minimi, identificativo, «solo riduzione», tipo di prezzo, leva e margine: **NON APPLICABILE** per le due nuove. Non mandano
  ordini: solo GET pubbliche a `fapi.binance.com` (`f5.py:198-212`), niente chiavi né firme (grep sul file e sul diff).
- Il codice degli ordini del demo e del conto vero è invariato.
- Stop per posizione: **NON APPLICABILE** (paper). La concentrazione della variante (revisione della 275, Medio 3: una moneta all'88,5%)
  conta solo prima di un demo (decisione 3).

**C. Stato e resilienza**
- Stato:
  - **OK**. Al primo avvio senza stato la nuova fa una prova a secco e scrive «in attesa» (`f5.py:366-374`, sonda S1). Decide alla prima
    mezzanotte, fra le 00:05 e le 01:00 (`f5.py:784-786`), con capitale 10.000 e banda vuota;
  - non legge lo stato di G1, nemmeno da Firebase (`carica` legge solo il suo ramo, `f5.py:328-333`, sonda S9);
  - lo stato di Binance che prevale: **NON APPLICABILE** (paper).
- Candele chiuse: **OK**. `tendenza_20` usa i giorni da m-20 a m-1 (`f5.py:858-864`) e la candela del giorno m, ancora aperta, non
  entra. La volatilità è la stessa di G1 (`sigma_30` sugli stessi dati).
- Errori delle interfacce: **OK**.
  - I 429 e i 418 hanno le attese di prima (`f5.py:203-205`, al massimo 30 secondi, 3 tentativi).
  - Le richieste in più restano in fila, mai insieme: il peso al minuto non cresce.
  - `fundingRate` ha un tetto di 500 ogni 5 minuti per indirizzo: circa 160 per paper a mezzanotte, al massimo due paper in 5 minuti.
  - Un ribilancio non riuscito si riprova dopo 30 minuti. Ogni tentativo riscarica tutto: C404, Basso.
- Firebase che non risponde non blocca: **OK**. `set_rtdb` e `get_rtdb` non sollevano (`firebase_client.py:652-700`). Ma ogni chiamata
  può durare a lungo (problema 14). Fino alla prima mezzanotte le due nuove fanno 2 letture e 2 scritture a ogni giro (C406, Basso).
- Tempo del giro: **PROBLEMA (C401, Medio)**.
- Orologio: **NON APPLICABILE** (invariato).

**D. Separazione fra paper, demo e conto vero**
- **OK.** `DRY_RUN` invariato. File di serie separati (`f5.py:903`, `:925`); i file provvisori sono `data/paper_g1t.tmp` e
  `data/paper_g1tm.tmp`, nel `.gitignore`.
- Rami `/paper_g1t` e `/paper_g1tm`. Niente scarto, funding per regolamento né lettura oraria (`f5.py:901`, ereditati da G1TM).
- Il demo legge solo `data/paper_g1.json` (`demo_binance.py:102`). Il conto vero legge solo `paper_f5.json` e `paper_g11.json`
  (`conto_vero.py:189-190`). Nessuno cerca i file con un nome parziale (grep su `bot/`, `scripts/`, `dashboard/app`, `.github`).
- Nei test l'interruttore del repo non conta (`f5.py:322-326`, sonda S7).

**E. Segreti e sicurezza**
- **OK.** Nessuna chiave nel diff, né nei testi degli interruttori o nei messaggi. Regole di Firebase invariate.
- «Da confermare con Alessio», come prima: permessi delle chiavi del conto vero e regole pubblicate.

**F. Test**
- `python3 -m pytest tests/ -q`: **3326 passed, 1 failed** in 237,6 s.
  - Il test caduto è `tests/test_asticella_mazzo.py::test_ogni_cartella_con_una_serie_salvata_e_letta`, per la cartella
    `research/programma7/risultati_duecentosettantottesima`. È una prova in corso, non tracciata e fuori da questo diff.
  - Sulla copia senza quei file lo stesso test passa: 4 passed.
- `python3 -m pytest research/src/tests -q`: 3142 passed, 9 skipped.
- File toccati (`test_paper_g1t.py`, `test_strategie_restano_accese.py`, `test_main_audit.py`, `test_paper_f5.py`): 62 passed.
- Limiti: 20 passed (rischio e dimensioni) più 2 passed (demo e conto vero).
- Sonde del revisore (`scratchpad/g1t/sonde_g1t.py`): S1-S9 passate.
  - S1: primo avvio senza stato.
  - S2 e S3: quattro giorni con G1, G1T e G1TM sugli stessi dati finti. Banda uguale a G1 ogni giorno, anche dopo che le tendenze si
    girano; pesi uguali al filtro dei pesi di G1 per 1,5; somma 1,5 per lato; il filtro applicato davvero.
  - S4: un errore di G1T non ferma G1TM né il demo.
  - S5: letture di Binance identiche a G1 per ognuna (1 exchangeInfo, una klines per moneta, un fundingRate per moneta, 1 premiumIndex).
  - S6: senza interruttore, nessuna chiamata.
  - S8: Binance senza dati, niente stato.
- Mutazioni (`scratchpad/g1t/mutazioni.py`, sulla copia): **12 su 14 prese**.
  - Prese: N1 candela aperta, N2 regola dei 4, N3 banda filtrata nello stato, N4 metà peso a zero, N5 ordine, N7 file di G1, N8 modo,
    N9 misura dello scarto, N11 verso del venduto, N12 tendenza mancante come contro, N13 somma, N14 oggetto.
  - Vive: **N6** (il giro di G1T senza il suo `try`) e **N10** (volatilità di un giorno prima): le prendono solo le sonde S4 e S2 (C403).

## Problemi

### C401 — Medio — `bot/main.py:2782-2789`, `bot/portafoglio/f5.py:894-926`: il giro di mezzanotte dura circa 8 minuti e mezzo in più

- **Cosa**:
  - G1T e G1TM riscaricano da sole tutto quello che scarica G1: candele di circa 520 contratti, funding di 100 monete, prezzi
    (sonda S5);
  - nei log un paper che ribilancia ci mette 4 minuti e 10-30 secondi (`0846-19dic-log-ribilancio.md:118-121`: G1 alle 00:09:40,
    G11 alle 00:14:07, G1N alle 00:18:20);
  - le due nuove girano per ultime: G1T finirebbe verso le 00:22:45 e G1TM verso le 00:27;
  - il giro dopo, con il battito, il demo e il conto vero, parte verso le 00:27 invece delle 00:18:30. Il lunedì, con F5 davanti,
    verso le 00:31.
- **Scenario di guasto**:
  - il demo manda gli ordini alle 00:10. Dalle 00:10 alle 00:27 circa lo stop sul conto e il pulsante «chiudi tutto» non si
    controllano: 17 minuti invece di 8 e mezzo. Il controllo dovrebbe girare ogni minuto (`demo_binance.py:111`);
  - una moneta venduta al 90% del conto che sale del 40% in quei minuti (succede alle monete piccole) toglie il 36% del conto. Lo stop
    del −35% scatterebbe con fino a 17 minuti di ritardo;
  - il battito resta più vecchio di 900 secondi dalle 00:20 alle 00:27 ogni giorno (oggi solo il lunedì, dalle 00:20 alle 00:23,
    `scripts/monitor.py:44-45`). La dashboard mostra «bot fermo?», e il controllo delle 00:15 di GitHub, se parte in ritardo, manda un
    falso «bot OFFLINE»;
  - con il conto vero acceso (gennaio) il buco di ogni notte sale da circa 13 a circa 22 minuti (26 il lunedì);
  - è lo stesso difetto del problema 14 del primo avvio e di salute-2 dell'audit del 26 novembre, che sono Medi e aperti: qui cresce del
    60% circa.
- **Correzione suggerita alla sessione principale**, una a scelta:
  1. G1TM usa i dati appena scaricati da G1T nello stesso giro: hanno gli stessi ingressi e cambia solo il modo. Toglie circa 4 minuti.
  2. G1T e G1TM partono dai dati di G1 già in memoria (le chiusure di `paper_g1._ultime_giornaliere`, la banda di `paper_g1.json` in
     sola lettura). Il tempo in più va quasi a zero e comprano subito dopo G1 con la sua banda: risolve anche C402. Però lega le due
     nuove a G1: serve un controllo che i dati siano del giorno, altrimenti si salta.
  3. La correzione vera del problema 14: un solo scaricamento per tutti i paper, oppure un filo a parte per i conti. Va fatta comunque
     prima del conto vero.

  Senza correzione, lo decide Alessio (decisione 1).

### C402 — Medio (misura, non sicurezza) — `bot/main.py:2782-2789`, `f5.py:784-790`: il paper delle due nuove non è alla pari con G1 né con la prova

- **Cosa**:
  - G1T compra verso le 00:22 e G1TM verso le 00:27; G1 alle 00:09. Il lunedì tutte e due 4 minuti più tardi;
  - la revisione della prova 275 (`audits/reports/2026-12-19-PROVA275.md:176-188`, Alto 2) ha misurato che il vantaggio sta nella
    prima ora: fra le 00:05 e le 01:00 vale +0,0284 punti al giorno (t 2,62), la prima ora intera il 59%;
  - la banda delle due nuove parte vuota, mentre quella di G1 viene dal 23 ottobre. Finché le monete vecchie di G1 non escono, la loro
    banda è un pezzo di quella di G1: quanto dura non è misurato;
  - il primo giorno le due nuove comprano tutto il portafoglio, e pagano una spesa che G1 non paga.
- **Scenario**:
  - il paper misura meno vantaggio di quello vero (meglio così che di più);
  - la differenza fra G1T e G1 mescola il filtro con 13 minuti di ritardo e con un'altra banda;
  - G1TM compra 4-5 minuti dopo G1T, quindi anche il confronto fra le due non è pulito;
  - su questi numeri si deciderà il demo.
- **Correzione suggerita**:
  - la correzione 2 di C401;
  - oppure scrivere nelle regole di lettura del paper (gate2-reconciler, backtest-auditor) che il confronto parte dal secondo giorno e
    che conta l'ora di `prezzi_letti`, già pubblicata nel ribilancio (`f5.py:532`).

### C403 — Basso — `tests/test_paper_g1t.py`: mancano tre test

- Nessun test prova che un errore di G1T non fermi G1TM e il giro: la mutazione N6 (via il `try`) resta viva.
- Nessun test fa girare G1T intero, senza il finto al posto di `PaperG1.pesi_del_lunedi`: la mutazione N10 (volatilità di un giorno
  prima) resta viva.
- Non c'è il primo avvio senza stato.
- Correzione: copiare le sonde S1, S2-S3 e S4 da `scratchpad/g1t/sonde_g1t.py`.

### C404 — Basso — `f5.py:69`, `:366-378`: un ribilancio che non riesce dopo lo scarico si ripete ogni 30 minuti, e ora sono cinque paper

- Se `salva` non scrive (disco pieno) o manca il regolamento, ogni paper riscarica tutto ogni 30 minuti.
- Con G1, G11, G1N, G1T e G1TM il giro resterebbe fermo circa 21 minuti ogni 30 (oggi 13). Per tutto il guasto lo stop e il pulsante del
  demo si leggerebbero ogni 21-30 minuti.
- Il difetto c'era già e qui cresce. Oggi sul disco ci sono 60 GB liberi (`0841-18dic-disco.md:11`).
- Correzione: insieme al problema 14.

### C405 — Basso — `f5.py:525`, `:609`: nel ribilancio «long» e «short» contano la banda, non le monete tenute

- Per G1T le monete tolte dal filtro restano contate. Chi legge `/paper_g1t/ribilanciamenti` vede più monete di quelle comprate.
- `/paper_g1t/stato` invece conta i pesi (`f5.py:751`).
- Correzione: pubblicare anche il numero delle monete con peso, oppure scriverlo dove si legge.

### C406 — Basso — `f5.py:328-333`, `:371`: prima della prima mezzanotte, 4 chiamate a Firebase in più a ogni giro

- Senza file, `carica` legge `/paper_g1t/stato_interno` a ogni giro e `tick` scrive «in attesa» a ogni giro. Per le due nuove sono
  4 chiamate ogni 30 secondi, fino alla prima mezzanotte dopo il riavvio.
- Con Firebase lento ogni chiamata rallenta il giro, compreso il demo (problema 14).
- Dura meno di un giorno. Correzione, se si vuole: scrivere «in attesa» una volta sola.

### C407 — Basso — `ops/paper_g1t_acceso`, `ops/paper_g1tm_acceso`: testo impreciso

- Il testo dice «cancellare questo file e riavviare il bot». In realtà `acceso()` (`f5.py:322-326`) legge il file a ogni giro:
  cancellarlo ferma la strategia al giro dopo, senza riavvio.
- Non fa danni. Va corretto il testo.

## Invarianti modificati

- Nessun limite fisso cambiato, né del vecchio bot né del demo né del conto vero. Codice degli ordini invariato.
- **Cambiato**: l'ordine dei giri. Due giri nuovi in fondo: F5, conto vero, G1, demo, G11, (conto vero con la miscela), G1 neutra,
  eventi, **G1T, G1TM** (`main.py:2744-2787`).
- **Peggiorato**: il giro di mezzanotte passa da circa 13 minuti e mezzo a circa 22 (il lunedì da circa 18 a circa 26). In quel tempo:
  - stop sul conto e pulsante del demo (e domani del conto vero) non si controllano;
  - il battito resta fermo.

  Il controllo «ogni minuto» (`demo_binance.py:111`) a mezzanotte non valeva già prima; ora vale ancora meno (C401).
- La mappa è aggiornata nelle sezioni 1, 2 e nella storia.

## Decisioni per Alessio

1. **Il riavvio con le due nuove** allunga ogni notte il tempo in cui il demo non guarda stop e pulsante: dalle 00:10 alle 00:27 circa,
   il lunedì fino alle 00:31; oggi fino alle 00:18:30.
   - Accettarlo così?
   - Oppure chiedere prima una delle correzioni di C401? La seconda risolve anche la misura (C402).
2. **Il riavvio carica anche la miscela F5+G11** (`15e8b18`, spenta, approvata il 18 dicembre). Il demo non cambia: la macchina gira già
   `0db259e`.
3. **Prima di un demo di G1T o G1TM**:
   - un tetto per moneta nella variante: la revisione della 275 ha visto una moneta all'88,5%, e il demo rifiuta tutta la decisione del
     giorno sopra lo 0,90 (`demo_binance.py:120`, `:178-200`);
   - la misura con l'entrata alle 00:05 e il limite del bot (revisione della 275, Alti 1 e 2).
4. **Per il conto vero di gennaio** il problema 14 (un filo o un processo a parte per i conti) diventa più urgente: con queste due il buco
   di ogni notte sarebbe di circa 22 minuti.

## Domande aperte

1. **Il riavvio del 18 dicembre alle 06:10 UTC.**
   - La macchina gira `0db259e` (`0846-19dic-log-ribilancio.md:85-95`), non più `4ecc0e06`: sono partite anche le correzioni C320,
     C324-C327, `55526a4`, `1f4ad62` e `6c1796e`, che aspettavano l'ok di Alessio per il riavvio.
   - Il diario (`docs/andremo_live.md:1632`) dice che il riavvio è avvenuto senza una richiesta nel canale e che la domanda è già stata
     fatta al proprietario.
   - Chi l'ha fatto e con quale ok? Finché non si sa, segno le revisioni del 7, 8 e 16 dicembre come «in funzione dal 18 dicembre», non
     come «riavvio approvato».
2. **Il commit deve contenere i tre file non tracciati** (`tests/test_paper_g1t.py`, `ops/paper_g1t_acceso`, `ops/paper_g1tm_acceso`).
   - Senza gli interruttori, sulla macchina le due restano spente e `tests/test_strategie_restano_accese.py` cade su GitHub.
   - I file delle prove 277-279 in corso non fanno parte di questa revisione. Se entrano nello stesso commit senza aggiornare il mazzo
     (`FUORI_DAL_MAZZO` o le serie lette), `tests/test_asticella_mazzo.py` cade su GitHub. La sessione principale vuole tenerli in un
     commit a parte?
3. **I rami `/paper_g1t` e `/paper_g1tm` su Firebase** sono vuoti oggi? Se ci fosse uno `stato_interno` vecchio, al primo avvio senza file
   la nuova ripartirebbe da lì (`f5.py:328-333`). Per un paper non fa danni, ma il confronto partirebbe sbagliato. Si verifica solo dalla
   macchina o dalla dashboard.

---

# Secondo giro (19 dicembre 2026, sera): G1T e G1TM partono dalla decisione di G1

## Riepilogo e verdetto

**APPROVE per il commit e, dal codice, per il riavvio.** Nessun problema Bloccante né Alto. C401, C402 e C407 sono chiusi. La decisione 1 del
primo giro non serve più: ora il giro di mezzanotte cresce di circa 35 secondi, non di 8 minuti e mezzo. Resta una cosa da sapere: il
primo giro dopo il riavvio dura circa 9 minuti in più, una volta sola.

Cosa regge:
- G1 non cambia in niente. Ho fatto girare G1 per quattro giorni, con e senza le due nuove, sugli stessi dati finti: stato salvato
  identico byte per byte e le stesse letture di Binance (sonda P1).
- Quando G1 ha appena deciso, G1T e G1TM non scaricano niente: niente candele, niente elenco dei contratti (P1b). Usano la banda di
  G1 fin dal primo giorno, e i loro pesi sono il filtro dei pesi di G1.
- Una decisione di G1 di un altro giorno non passa (`f5.py:921`, `r[0] == m`; mutazione M1 presa).
- I pesi di G1 in memoria sono copie (`f5.py:594`) e G1T li copia di nuovo (`:934`): se G1T li toccasse, un test cadrebbe (M13 presa).
- Riavvio a metà giornata: G1 ha già deciso, ma la memoria è vuota, quindi le due scaricano da sole una volta. La banda è comunque
  quella di G1 (P3; M3 presa).
- Con G1 spento le due scaricano da sole (M4 presa). Se G1 non ha ancora deciso, aspettano (M2 presa).
- Un errore di G1T non ferma G1TM né G11 (P8).

## Oggetto

- Sopra `70200b2`: dopo `73d3860` solo ricerca e diario, nessun file di `bot/`, `tests/`, `ops/`, `firebase/` o `scripts/`.
- Impronte md5:
  - `bot/portafoglio/f5.py`: 0ff66398;
  - `bot/main.py`: d1cd3409;
  - `tests/test_paper_g1t.py`: 9da2af44;
  - `tests/test_main_audit.py`: 922b3e96;
  - `tests/test_strategie_restano_accese.py`: 85b5c3af;
  - `.gitignore`: 47588f60;
  - `ops/paper_g1t_acceso`: df4b19fd; `ops/paper_g1tm_acceso`: 72ca6740.
- Invariati: `bot/risk/`, `config.py`, `firebase/`, `bot/execution/`, `demo_binance.py`, `conto_vero.py`, `miscela.py`.
- Cosa è cambiato rispetto al primo giro:
  - `f5.py:594`: G1 tiene in memoria la decisione del giorno, con copie di pesi e banda;
  - `f5.py:911-948`: `fonte`, `_dalla_fonte` (`:913-925`) e il nuovo `pesi_del_lunedi`;
  - `main.py:505-506`: le due collegate a G1;
  - `main.py:2764-2773`: i due giri subito dopo il demo, prima di G11.

## Checklist A–F (solo dove cambia rispetto al primo giro)

- **A.** Limiti e interruttori invariati. Il pulsante e lo stop del demo tornano ai tempi di prima, più circa 35 secondi a mezzanotte:
  **OK**. Il testo degli interruttori è giusto (C407 chiuso).
- **B.** **NON APPLICABILE** (paper, nessun ordine).
- **C. Stato e resilienza.**
  - G1T e G1TM ricominciano da soli (P3), non usano un giorno diverso (M1) e non toccano G1 (P1, M13): **OK**.
  - Tempo del giro: **OK**. A mezzanotte ognuna fa 1 lettura dei prezzi e una lettura del funding per ogni moneta tenuta, circa 50
    (P1b). Stima dal log: G1 impiega 21 secondi dalla lettura dei prezzi alla fine (`0846-19dic-log-ribilancio.md:118-119`). G1T e
    G1TM insieme fanno circa 35 secondi: G11 e G1 neutra partono circa 35 secondi più tardi (00:14:45 invece di 00:14:07), e il giro
    finisce verso le 00:19 invece delle 00:18:30.
  - Limiti di Binance: **OK, ma con meno margine** (C409).
- **D.** Separazione invariata: **OK**. G1T legge di G1 solo l'interruttore, la memoria e il file di stato, e solo per leggere
  (`f5.py:915-923`).
- **E.** **OK**: niente di nuovo.
- **F. Test.**
  - `python3 -m pytest tests/ -q`: **3331 passed** in 205,2 s, nessun fallimento.
  - File toccati più i test dei limiti: 88 passed.
  - `research/src/tests`: non rilanciati in questo giro, perché non importano `bot/portafoglio` (grep). Al primo giro: 3142 passed.
  - Sonde `scratchpad/g1t/sonde_g1t_2.py` P1-P9: passate.
  - Mutazioni (`scratchpad/g1t/mutazioni2.py`): **10 su 13 prese dai test**.
    - Prese: M1, M2, M3, M4, M5, M8, M10, M11, M13.
    - M12 (via il `try` del giro): viva nei test, presa dalle sonde. C403 resta aperto per questo.
    - **M14** (`fonte = self.paper_g11` al posto di `self.paper_g1`): viva anche nelle sonde, C410.
    - M9 (giornaliere vuote accettate): viva, ma in pratica equivalente: G1 scrive le giornaliere prima della decisione.

## Problemi del secondo giro

- **C401 — chiuso.** Mezzanotte: +35 secondi circa invece di +8 minuti e mezzo. Restano due casi rari in cui le due scaricano da sole,
  circa 4 minuti ciascuna, prima di G11:
  - il primo giro dopo un riavvio fatto dopo la decisione di G1 (prova a secco o decisione del giorno). Succederà al riavvio di questa
    modifica;
  - G1 spento, cosa che richiede l'ok di Alessio. In quel caso G11 e G1 neutra comprerebbero circa 8 minuti e mezzo più tardi ogni
    giorno.
- **C402 — chiuso per la parte grande.**
  - G1T compra circa 40 secondi dopo G1, G1TM circa 15 secondi dopo G1T, con la banda di G1 fin dal primo giorno.
  - Resta la spesa del primo giorno, quando le due comprano tutto il portafoglio: da togliere nel confronto.
- **C403 — in parte.** I test nuovi coprono riuso, attesa e scaricamento da soli. Manca ancora il test che un errore di G1T non fermi il
  giro (M12).
- **C404 — chiuso per le due nuove.** Con la decisione di G1 in memoria un loro ritentativo non riscarica niente. Per G1, G11 e G1 neutra
  resta com'era.
- **C405, C406 — aperti**, come al primo giro (Bassi).
- **C407 — chiuso.**
- **C408 — Basso — `f5.py:913-925`, `:943-947`: niente controllo che la volatilità sia un numero.**
  - Se nelle giornaliere in memoria di G1 manca una moneta dei pesi, la volatilità di quella moneta non è un numero, e tutto quel lato
    di G1T diventa «non un numero» (P6: le 10 monete del lato venduto).
  - Può succedere solo se G1 riscarica nello stesso giorno e il secondo scaricamento si interrompe con un errore dopo aver scritto le
    giornaliere. Rarissimo.
  - L'effetto resta nel paper di G1T: quantità e valore illeggibili da quel giorno in poi. Nessun effetto su G1, sul demo o sul conto
    vero.
  - Correzione: se una volatilità dei pesi non è finita, scaricare da soli o saltare il giorno.
- **C409 — Basso — `main.py:2764-2773`: meno margine sul limite di Binance per il funding.**
  - Secondo la documentazione di Binance, `fundingRate` ha un tetto di 500 richieste ogni 5 minuti per indirizzo (da confermare).
  - Fra le 00:09 e le 00:14 ci sono ora circa 400 richieste: G1 circa 155, G1T circa 45, G1TM circa 55, G11 circa 150. Prima della
    modifica erano circa 310.
  - Se si superasse il tetto, G11 potrebbe decidere senza dirlo con il funding a zero per al massimo il 10% delle monete
    (`f5.py:584-588`). Il file di G11 serve anche alla miscela del conto vero, oggi spenta.
  - Correzione, se si vuole margine: una pausa più lunga fra le richieste del funding di G1T e G1TM, oppure far leggere loro il funding
    dopo G11.
- **C410 — Basso — `tests/test_paper_g1t.py:117`: il test del collegamento accetta anche `self.paper_g11`.**
  - Il test cerca il testo `self.paper_g1t.fonte = self.paper_g1`, che è contenuto anche in `= self.paper_g11`.
  - Con quell'errore di battitura G1T diventerebbe «G11 con il filtro» senza che nessun test cada (M14).
  - Correzione: controllare l'oggetto (`b.paper_g1t.fonte is b.paper_g1` su un bot costruito nel test) o la riga intera.
- **C411 — Basso — `f5.py:927-935`, `:378`: G1T può eseguire una decisione che G1 non ha eseguito.**
  - Se G1 calcola i pesi ma il ribilancio si ferma dopo (prezzi non letti), G1T usa quella decisione nello stesso giro (P2).
  - G1 riprova dopo 30 minuti: se nel frattempo è arrivato un regolamento in ritardo, la sua decisione può essere un po' diversa.
  - La banda si riallinea il giorno dopo, perché G1T riparte sempre dalla decisione di G1.
  - Correzione, se si vuole: tenere in memoria la decisione solo dopo il salvataggio di G1, oppure segnarla come «eseguita».
- **C412 — Basso — `f5.py:368-374`: al primo avvio fra le 00:00 e le 00:05 la prima decisione slitta di 30 minuti.**
  - La prova a secco trova G1 non ancora deciso, aspetta, e fa partire l'attesa di 30 minuti: G1T decide verso le 00:32.
  - Succede solo al primo avvio.

## Invarianti modificati (secondo giro)

- Ordine dei giri: F5, conto vero, G1, demo, **G1T, G1TM**, G11, (conto vero con la miscela), G1 neutra, eventi (`main.py:2744-2787`).
- Il giro di mezzanotte cresce di circa 35 secondi. Il primo giro dopo un riavvio senza la memoria di G1 cresce di circa 8 minuti e
  mezzo, una volta.
- G1 tiene in memoria la decisione del giorno (`f5.py:594`): nessun effetto sui suoi pesi, sui suoi file o sui suoi tempi (P1).
- Limiti fissi e codice degli ordini: invariati.

## Decisioni per Alessio (secondo giro)

1. La decisione 1 del primo giro non serve più. Al riavvio con questa modifica:
   - il primo giro durerà circa 9 minuti in più, perché G1T e G1TM fanno la prova a secco scaricando da sole. In quei minuti lo stop e
     il pulsante del demo non si controllano;
   - meglio riavviare lontano dalla mezzanotte e non fra le 00:00 e le 00:05 (C412).
2. Restano le decisioni 2, 3 e 4 del primo giro: miscela caricata con il riavvio; tetto per moneta e misura dell'entrata prima di un
   demo; problema 14 prima del conto vero.

## Domande aperte (secondo giro)

- Restano le tre del primo giro: chi ha riavviato il bot il 18 dicembre alle 06:10 e con quale ok; i tre file non tracciati da mettere
  nel commit; i rami `/paper_g1t` e `/paper_g1tm` vuoti su Firebase.

---

# Terzo giro (19 dicembre 2026, notte): la classe comune della tendenza e F5 con la tendenza (F5T)

## Riepilogo e verdetto

**APPROVE per il commit e, dal codice, per il riavvio.** Nessun problema Bloccante né Alto.

Cosa regge:
- **G1T e G1TM non cambiano** dopo lo spostamento nella classe comune.
  - Ordine delle classi: G1T, classe comune, G1, F5.
  - Attributi uguali a quelli del commit `4c21f84`. Corpo dei metodi uguale salvo i testi (sonda Q1).
  - Quattro giorni sugli stessi dati finti con il codice di `4c21f84` e con quello nuovo: stato di G1, G1T e G1TM identico e stesse
    letture (Q2).
- **F5 non cambia**: tre settimane con e senza F5T, stato e letture di F5 identici (Q3). Il conto vero, il demo, `bot/risk/`, `config.py`,
  `firebase/` e `scripts/` sono invariati.
- **F5T usa la decisione di F5 del lunedì giusto**:
  - ogni giorno della settimana ha lo stesso lunedì e la stessa banda di F5 (Q4);
  - non scarica né candele né l'elenco dei contratti;
  - dal martedì alla domenica non ribilancia: solo le valutazioni di ogni ora;
  - i pesi sono il filtro dei pesi di F5, con le chiusure fino alla domenica, prima del 300% (Q4);
  - la decisione del lunedì prima non passa, e se F5 ha deciso prima di un riavvio F5T scarica da sola (Q5; mutazione M1 presa).
- **Riavvio a metà settimana**: F5T scarica da sola una volta, con la stessa banda di F5 (Q6).
- **Primo avvio di sabato**: prova a secco, poi il lunedì parte dalla decisione di F5 (Q7).
- Un errore di F5T non ferma G11 né il demo (Q8).
- **Le richieste della revisione della 278** (`audits/reports/2026-12-19-PROVA278.md:219-225`):
  - filtro prima del 300%: **sì**;
  - chiusure fino alla domenica, con m = lunedì: **sì**;
  - volatilità di F5 e regola dei 5 per lato: **sì**;
  - nessun ripiego sul sabato: **sì, per costruzione**. Ogni moneta nei pesi di F5 ha per forza la candela della domenica, perché
    l'universo la richiede (`f5.py:132-137`). Un buco nei 20 giorni dà «d'accordo», mai la chiusura del sabato.

## Oggetto

- Non committato sopra `5498427`. Dopo `b7f205a` solo diario e ricerca: nessun file di `bot/`, `tests/`, `ops/`, `firebase/` o `scripts/`.
- Il secondo giro è committato come `4c21f84` con le impronte approvate: `f5.py` 0ff66398, `main.py` d1cd3409, `test_paper_g1t.py`
  9da2af44, `test_main_audit.py` 922b3e96.
- Impronte md5 del terzo giro:
  - `bot/portafoglio/f5.py`: b4942a11;
  - `bot/main.py`: 54ec04be;
  - `tests/test_paper_g1t.py`: 20f62396;
  - `tests/test_main_audit.py`: 70f9d5c8;
  - `tests/test_strategie_restano_accese.py`: 944809c4;
  - `.gitignore`: 3490bae5;
  - nuovo `ops/paper_f5t_acceso`: d7eb13d5.
- Codice:
  - `_ConTendenza` `f5.py:897-944`;
  - `PaperG1T` `:947`, `PaperG1TM` `:959`, `PaperF5T` `:969-979`;
  - `main.py:508-509` (F5T collegato a F5), `:2777-2780` (il giro dopo G1TM e prima di G11).

## Checklist A–F (solo dove cambia)

- **A.** Limiti e interruttori invariati: **OK**. L'interruttore di F5T dice che basta cancellare il file: vero, `acceso()` lo legge a
  ogni giro.
- **B.** **NON APPLICABILE** (paper, nessun ordine).
- **C. Stato e resilienza.**
  - Lunedì, giorni della settimana, riavvio e primo avvio: **OK** (Q4-Q7).
  - Tempo del giro: **OK**.
    - Il lunedì F5T aggiunge circa 15 secondi: 1 lettura dei prezzi e circa 50 del funding. Compra verso le 00:15, circa 6 minuti dopo
      F5. La revisione della 278 dice che entrare alle 01:00 tiene il 99,6% del vantaggio.
    - Le valutazioni di ogni ora aggiungono circa 15 secondi una volta l'ora.
    - Il lunedì verso le 01:15 il controllo degli ordini limite costa circa 15 secondi.
  - Funding (C409): **OK, invariato nella sostanza**. Ho rifatto il conto: nella finestra peggiore di 5 minuti a mezzanotte ci sono
    circa 330-400 richieste di `fundingRate`, con F5T che ne aggiunge al massimo circa 50. Nel secondo giro avevo stimato circa 400 per
    eccesso: il funding di G11 arriva circa 4 minuti e 50 secondi dopo quello di G1. Il tetto è 500 ogni 5 minuti, da confermare.
- **D.** **OK.** File `data/paper_f5t.json` (nel `.gitignore`, anche `.tmp`), ramo `/paper_f5t`, interruttore suo. Il conto vero e la
  miscela leggono solo `paper_f5.json` (`conto_vero.py:189`). Nessuno legge `/paper_f5t` né l'etichetta `dati` (grep su `scripts/`,
  `dashboard/app`, `bot/learning`).
- **E.** **OK**: niente di nuovo.
- **F. Test.**
  - `python3 -m pytest tests/ -q`: **3333 passed** in 231,1 s.
  - File toccati più i test dei limiti: 90 passed.
  - Sonde `scratchpad/g1t/sonde_f5t.py` Q1-Q9: passate.
  - Mutazioni (`scratchpad/g1t/mutazioni3.py`): **8 su 10 prese dai test**, le altre 2 dalle sonde.
    - Prese: T1 (G1 davanti alla classe comune), T2 (F5 davanti), T3b (F5T collegato a G1), T4 (metà peso), T6 (giro di F5T tolto),
      T9 (la classe comune misura lo scarto), M1, M3.
    - **T3** (F5T collegato a se stesso) e **T8** (via il `try` del giro): vive nei test, prese dalle sonde.

## Problemi del terzo giro

- Nessun Bloccante, Alto o Medio nuovo.
- **C410 — Basso, si allarga.** Il test del collegamento cerca un pezzo di testo, quindi accetta anche
  `self.paper_f5t.fonte = self.paper_f5t` (T3). Con quell'errore F5T aspetterebbe per sempre la propria decisione: non deciderebbe mai, e
  scriverebbe solo «in attesa». Correzione: confrontare la riga intera, come la sonda Q9, oppure gli oggetti su un bot costruito nel test.
- **C403 — Basso, si allarga.** Nessun test prova che un errore di F5T (o di G1T) non fermi il giro: T8 e M12 sono vive nei test.
  Correzione: copiare la sonda Q8.
- **C413 — Basso — `f5.py:969`, `:421-431`: senza decisione di F5 in memoria F5T parte da un'altra banda.**
  - Succede al primo avvio senza stato, con F5 spento o con un riavvio il lunedì dopo la decisione di F5.
  - In questi casi F5T scarica da sola e prende la banda di partenza di F5: quella del paper della ricerca (`paper.json`), se è della
    settimana prima, altrimenti vuota. Non è per forza la banda di F5 di quel lunedì.
  - Il lunedì dopo si riallinea, perché riparte dalla decisione di F5. Dura al massimo una settimana.
- **Riavvio** (non è un problema del codice): sulla macchina gira ancora `0db259e`. Al riavvio G1T, G1TM e F5T non hanno stato e la
  memoria di G1 e di F5 è vuota: tutte e tre fanno la prova a secco scaricando da sole, circa 4 minuti ciascuna. Il primo giro dura
  circa 13 minuti in più, una volta sola, e in quel tempo lo stop e il pulsante del demo non si controllano.
- Restano come prima: C405, C406, C408, C409, C411, C412.

## Invarianti modificati (terzo giro)

- Ordine dei giri: F5, conto vero, G1, demo, G1T, G1TM, **F5T**, G11, (conto vero con la miscela), G1 neutra, eventi
  (`main.py:2744-2790`).
- Il giro del lunedì a mezzanotte cresce di circa 15 secondi; ogni ora circa 15 secondi.
- Limiti fissi, codice degli ordini, F5, demo e conto vero: invariati.

## Decisioni per Alessio (terzo giro)

1. Il riavvio con G1T, G1TM e F5T: il primo giro durerà circa 13 minuti in più, una volta. Meglio farlo lontano dalla mezzanotte, mai fra
   le 00:00 e le 00:05, e non il lunedì fra le 00:00 e le 00:20.
2. Prima di un demo o del conto vero con F5T:
   - il tetto per moneta: la revisione della 278 ha visto l'82,8% al lunedì e il 99,5% a metà settimana, con il tetto del bot al 90%;
   - lo stop al minuto, che nel periodo chiuso avrebbe dato uno stop in più (problema Alto della 278).
3. Restano le decisioni 2-4 del primo giro.

## Domande aperte (terzo giro)

- Restano quelle del primo giro: chi ha riavviato il bot il 18 dicembre alle 06:10 UTC e con quale ok; i rami `/paper_g1t`, `/paper_g1tm`
  e ora `/paper_f5t` vuoti su Firebase.
- Il commit deve contenere `ops/paper_f5t_acceso`, che oggi non è tracciato.
