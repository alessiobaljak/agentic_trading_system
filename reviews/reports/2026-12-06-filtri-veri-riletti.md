# Revisione del 6 dicembre 2026: la copia dei filtri del conto vero riletta

### Riepilogo e verdetto

**APPROVE** per il commit (e per il riavvio, quando Alessio lo approva). Nessun problema Bloccante, nessun Alto. Due Bassi nuovi
(C318, C319), da mettere nel backlog. La modifica non cambia nessun ordine: i 522 filtri della copia sono identici prima e dopo, e
identici a quelli che si ricavano con `demo_binance.filtri` dal listino scaricato dalla sessione. Cambia solo la data della copia, cioè
quando si accende l'allarme «filtri veri» del demo (dopo il riavvio: dal 5 gennaio 2027 invece che dal 6 dicembre 2026).

### Oggetto

- Branch `claude/brave-albattani-1b12fv`, working tree non committato sopra `d1d127ce` (percorso degli ordini in HEAD = `07b6bff3`).
- File toccati del percorso, con le impronte md5 (prima, in HEAD → dopo, nel working tree):
  - `bot/portafoglio/demo_binance.py` 3cac1aeb → **84a835bf** (una riga, `:127`);
  - `bot/portafoglio/filtri_conto_vero.json` eefff5ae → **e0b83291** (una riga, `:2614`, solo il testo di `fonte`);
  - `tests/test_demo_binance.py` 4dceff5f → **c12226ec** (`:1140-1141` e `:1564`).
- Altri file cambiati nel working tree, fuori dal percorso: `research/notizie/archivio/*` e `research/trader_copiati/hyperliquid/*`
  (raccolta dei dati). Invariati: `bot/main.py` 6448c1a2, `bot/portafoglio/conto_vero.py` 669e5f69, `bot/risk/`, `firebase/`.
- Invariante coinvolto: la data della copia dei filtri del conto vero sul demo (`DATA_FILTRI_VERI`, `demo_binance.py:127`) e
  l'allarme dopo 30 giorni (`:128`, `:1752-1759`).

### Checklist A–F

**A. Limiti fissi e interruttori**
- Valori di `bot/risk/hard_limits.py` invariati: OK (`git diff --name-only HEAD` non contiene `bot/risk/`).
- Nessun limite spostato in configurazione, ambiente o Firebase: OK. `DATA_FILTRI_VERI` resta una costante nel codice
  (`demo_binance.py:127`); verso Firebase va solo da mostrare (`:1379`, `filtri_del_conto_vero_del`).
- Parametri della dashboard controllati contro i limiti: NON APPLICABILE (`bot/main.py` e `firebase/` non toccati).
- Limiti propri di G1 sul demo costanti nel codice: OK. `DATA_FILTRI_VERI` e `ETA_MASSIMA_FILTRI_GIORNI = 30` (`:127-128`) restano
  fissati dal test di guardia `tests/test_demo_binance.py:1564`; stanno fuori da `hard_limits.py`, come gli altri del demo (già
  segnalato nelle revisioni di novembre).
- Pulsante che chiude tutto: NON APPLICABILE (non toccato).

**B. Ordini**
- Passi, quantità minime, valore minimo: OK. I filtri della copia sono identici (controllo con uno script nella cartella di lavoro,
  `rev8dic_filtri/confronta.py`): HEAD contro working tree, `filtri` uguali come oggetti e come testo ordinato, 522 e 522, chiavi in
  alto `filtri` e `fonte` in tutti e due. Dal listino `ex.json` (ora del server 5 dicembre 2026 02:54:10 UTC, 961 simboli), i perpetui
  in USDT in negoziazione sono 522; `demo_binance.filtri` li tratta tutti (nessuno scartato), nessuno nuovo, nessuno sparito, nessun
  valore diverso. Coincidono anche con la parte `vero` di `research/programma7/risultati_ottantaseiesima/filtri_binance_2026-11-06.json`.
  Coerenza del «nessuno nuovo»: l'ultimo perpetuo in USDT quotato è del 25 ottobre 2026 (PREDICTUSDT); dopo il 6 novembre solo
  perpetui in USDC e perpetui di azioni (`TRADIFI_PERPETUAL`), che la copia non ha mai contenuto; nessun simbolo della copia è oggi
  fuori negoziazione. Quindi `piu_severi(f, filtri_veri())` (`demo_binance.py:420-433`) dà lo stesso risultato di prima.
- Il conto vero non usa la copia: OK (`conto_vero.py:1262-1266`, sostituisce `_filtri_degli_ordini` e legge `exchangeInfo` del conto
  vero a ogni ribilancio).
- Identificativo dell'ordine, «solo riduzione», tipo di prezzo degli stop, leva e margine, stop per posizione: NON APPLICABILE (non
  toccati).

**C. Stato e resilienza**
- L'allarme della copia vecchia (`demo_binance.py:1752-1759`): OK. Stesso calcolo, data nuova; dopo il riavvio si spegne e torna dal 5
  gennaio 2027 (età sopra 30 giorni). Fino al riavvio la macchina tiene la data vecchia e l'allarme acceso.
- Ricostruzione da Binance, flussi, candele chiuse, errori delle interfacce, Firebase che non risponde, orologio: NON APPLICABILE.

**D. Separazione fra paper, demo e conto vero**: NON APPLICABILE (nessun cliente, indirizzo o chiave toccato).

**E. Segreti**: OK. Il testo di `fonte` contiene solo indirizzo pubblico, date e conteggi («Dati pubblici, senza chiavi»); `ex.json`
resta nella cartella di lavoro e non entra nel repo. Non ho letto file di segreti.

**F. Test**
- `python3 -m pytest tests/ -q`: **3156 passed in 176,23 s**, nessun fallimento (6 dicembre, sul working tree con le impronte qui sopra).
- Test di guardia (`:1564`): resta significativo, la data è scritta per intero.
- `test_16` (`:1136-1154`): resta significativo. Prove a mano con lo stesso test e un valore cambiato
  (`rev8dic_filtri/mutazioni.py`): soglia 40 giorni → cade; data del codice portata al 2027-01-05 senza file nuovo → cade (è il caso
  pericoloso: la data rinfrescata senza riscaricare i filtri); data al 2026-12-05 → cade (non è scritta così nella fonte). Data del codice
  riportata al 2026-11-06 → **passa** (C318; la ferma solo la guardia `:1564`). Soglia 33 → passa: il confine dei 30 giorni non è
  provato, com'era già prima di questa modifica.

### Problemi

**C318 — Basso** (`tests/test_demo_binance.py:1150-1154`, `bot/portafoglio/filtri_conto_vero.json:2614`). La parte del test che lega la
data del codice a quella del file cerca «6 dicembre 2026» nel testo di `fonte`, ma ora `fonte` porta anche la storia («Prima: ... 6
novembre 2026 ...»): qualunque data passata scritta nella storia va bene. Scenario: al prossimo rinnovo (per esempio il 5 gennaio) chi
aggiorna il file e dimentica la costante non viene fermato da `test_16`; l'effetto è un allarme falso sul demo (copia nuova che risulta
vecchia), cioè la direzione innocua. La direzione pericolosa (costante rinfrescata, file vecchio) cade ancora. Correzione suggerita:
controllare che la data stia nella prima frase di `fonte` (prima di «Prima:»), oppure spostare la storia in una chiave a parte.

**C319 — Basso** (`bot/portafoglio/demo_binance.py:127`). La costante dice 6 dicembre, ma il listino è delle 02:54 UTC del 5 dicembre
(circa 27 ore prima dello scaricamento: con ogni probabilità una copia in cache di www.binance.com). L'età della copia risulta più
giovane di un giorno e l'allarme arriva il 5 gennaio invece del 4. Con filtri identici a quelli di un mese fa non conta nulla. Inoltre
`ex.json` resta solo nella cartella di lavoro: la prova della rilettura vive nel testo di `fonte` (a novembre la copia era in
`research/`). Correzione suggerita, al prossimo rinnovo: data della costante = giorno del listino, e il listino (o i filtri ricavati)
salvati in `research/` come a novembre.

### Invarianti modificati

- `DATA_FILTRI_VERI` (`demo_binance.py:127`): `2026-11-06` → `2026-12-06`. I filtri della copia sono invariati; la soglia dei 30 giorni
  (`:128`) è invariata. Aggiornato `LIVE_PATH_MAP.md` (riga delle costanti del demo).

### Decisioni per Alessio

- Il riavvio che porta in funzione la data nuova (e spegne l'allarme «filtri veri» del demo) va approvato da lui, come ogni riavvio che
  tocca gli ordini. Nessun'altra decisione nuova.

### Domande aperte

- Nessuna.
