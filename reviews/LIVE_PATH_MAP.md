# Mappa del percorso degli ordini

Prima versione: 7 nov 2026 (`b29f5713`, primo avvio, `reports/2026-11-07-primo-avvio.md`). **Riscritta l'8 nov sul `1a8522f`** (fase 1
del conto vero, quarto giro, in funzione dal riavvio delle 19:02 UTC); righe di `demo_binance.py` delle sezioni 7-8 di `1a8522f` (nel
`ff89531` `_da_fermo` `:974`, `protezioni` `:951`). Fase 2 `ff89531` (contenuta in `16c5712`, in funzione); approvazione su Firebase: sezione 14.

## 1. Chi manda ordini (grep del 7 nov; ricontrollato l'8 nov sulla fase 2: nessun altro client firmato, python-binance solo in `scripts/verify_keys.py`)

| Parte | Dove | Verso dove | Acceso da |
|---|---|---|---|
| G1 sul conto demo | `bot/portafoglio/demo_binance.py` (`DemoG1`, `ClienteDemo`) | solo `demo-fapi.binance.com` | file `ops/demo_binance_acceso` + chiavi `BINANCE_DEMO_*` |
| **F5 con la tendenza e il tetto al 50% sul secondo conto demo** (20 dic; secondo giro committato, cambio al 50% e interruttore APPROVE) | `bot/portafoglio/demo_binance_2.py` (`DemoF5TC` sottoclasse di `DemoG1`, `ClienteDemo2`) | solo `demo-fapi.binance.com` (`_url` del primo demo) | file `ops/demo_binance_2_acceso` + chiavi `BINANCE_DEMO2_*`; decisione `data/paper_f5tb.json` (tetto 50%, terzo controllo APPROVE); 24 dic (non committato): peso massimo per moneta **0,51** (`:71`), decide il lunedì (`:68`) |
| Conto vero (**spento**; F5 25-28 nov `03ee29e`; G1 28 nov-3 dic `34989ea`, `b9959ac`; **3 dic `448f213`: F5, tetto 1.000; `4ec7d7e`: senza tetto e versamenti; `f7926a6`: lo stop portato avanti dopo un prelievo; `d9304d68`: versamento in proporzione; `07b6bff3`: minimo 500; `55526a4`: ripartenza da sola; `1f4ad62` (15 dic): settimana mai saltata, prelievo subito, copia dello stato; 16 dic, `6c1796e` (non caricato): correzioni C360-C368; 18 dic (`15e8b18`): miscela F5+G11 pronta e spenta, `miscela.py`; 23 dic (`f55a6fd`): F5 con la tendenza e il tetto al 50% pronta e spenta (`STRATEGIA_TENDENZA` `:192`, `paper_f5tb.json` `:191`, 194 h), `STRATEGIE` `:198-210` con `peso_massimo` e `decide_il_lunedi` (24 dic, non committato), `STRATEGIA` «F5» `:211`**, sezione 14) | `bot/portafoglio/conto_vero.py` (`ContoVeroG1`, `ClienteVero`) | solo `fapi.binance.com` | interruttore + `DRY_RUN` falso + codice approvato (tag; dal 12 nov, non committato: Firebase) + saldo USDT leggibile (dal 28 nov) + chiavi (sezione 14) |
| Vecchio esecutore, ramo reale | `bot/execution/executor.py` | **nessuno: bloccato dal `9f47972c`** | `_init_binance` non crea il client e rimette `dry_run` vero (`executor.py:244-254`) |

Nessun ordine fuori dalla macchina (27 dic, non committato, APPROVE alla seconda passata): **nove conti finti** `bot/portafoglio/paper_come_demo.py` (sottoclassi di `DemoF5TC`) con `borsa_finta.py` (`ClienteFinto.chiedi` `:203-226` senza rete; `MercatoDemo` solo `GET` pubblici di `demo-fapi`, `:51`, `:88-124`, al massimo 90 s di letture in 3 minuti), interruttore `ops/paper_come_demo_acceso`, file `data/paper_come_demo/`, ramo `/paper_come_demo/<nome>`, nessun comando in dashboard; **27 dic sera (non committato, APPROVE alla seconda passata, `-paper-rete.md`)**: decimo conto `f5tl` (F5 con la tendenza solo sulle comprate, `f5.py:1047-1055`, `LATI_TENDENZA` `:903`) e due conti `oab`, `oac` in `bot/portafoglio/paper_rete.py` (ordini d'acquisto sotto il prezzo, borsa finta, prezzi pubblici di `fapi.binance.com`, `_ClienteVeroPubblico`, otto letture insieme in `MercatoVero.molte`, un tentativo, stop al primo 429/418, 30 s a chiamata; nessuno stop né pulsante, interruttore `ops/paper_rete_acceso`; ordini e posizioni solo nella borsa finta); **28 dic (non committato, APPROVE, `-paper-mercato-vero.md`)**: le dieci strategie nel gruppo `paper_mercato` sui prezzi pubblici di `fapi` (`paper_rete.MercatoVero`, uno solo con `reti`; `data/paper_mercato/`, `/paper_mercato/<nome>`, `ops/paper_mercato_acceso`), sul demo solo i gemelli `g1` e `f5tb`; gli altri sette conti di ieri fermi. **31 dic (non committato, APPROVE alla seconda passata, `-paper-monete-di-tendenza.md`)**: conto `tendenza` in `bot/portafoglio/paper_tendenza.py` (`BorsaRete` su `MercatoVero`; casi da una venduta e dieci comprate, 12 insieme, stop a +25% e 72 ore nella logica del bot; legge `research/notizie/archivio/tendenze.csv` e importa due file di `research/`, dentro un `try` di `TradingBot.__init__` (`main.py:542-547`); interruttore `ops/paper_tendenza_acceso`, `data/paper_mercato/tendenza*.json`, `/paper_mercato/tendenza`; nel giro dopo `reti`, `main.py:2878-2882`). **1° gen 2027 (non committato, APPROVE alla seconda passata, `2027-01-01-paper-crolli.md`; al massimo 30 letture di scambi e 25 s a giro)**: conto `crolli` in `bot/portafoglio/paper_crolli.py` (prova 348; nessuna borsa finta: calcolo a posteriori sulle candele a 5 minuti di `MercatoVero`, lo stesso oggetto degli altri, più `aggTrades` in `PERCORSI_PUBBLICI` `borsa_finta.py:52`; nessuno stop, liquidazione a fine candela; `try` in `main.py:550-555` e `:2883-2887`, dopo `tendenza`; `ops/paper_crolli_acceso`, `data/paper_mercato/crolli.json`, `/paper_mercato/crolli`). Solo lettura, nessun ordine: i paper `bot/portafoglio/f5.py` (F5, G1, G11, G1N; dal 19 dic G1T e G1TM (`4c21f84`) e F5T (`7502f3f`), dal 20 dic F5TC e F5TB (non committati, tetto del 30% e del 50% `tetto_per_moneta` `f5.py:985-1011`, `:1014-1043`), classe comune `_ConTendenza` `:897-944`, file e rami loro, dalla decisione di G1 o di F5 in memoria `:594`, `:909-921`; **pesi × 1,5 dal 7 dic**, `ESPOSIZIONE` `:301`, `:490`) e `eventi.py` (dati pubblici da `fapi.binance.com`,
`f5.py:47`, `:163-168`), `scripts/verify_keys.py` (legge il conto, `:33-38`), dal 12 nov (`3566bd4`) la fotografia
dello stato (`scripts/state_snapshot.py:1271-1313` `SoloLettura`, numeri del 20 dic con il diff dello «stato»: solo GET su `userTrades`, `commissionRate`, `income`, `positionRisk` e
`time` del conto demo, con la chiave del demo, con la richiesta «stato»; finestra vietata 23:50-01:45 UTC `:830`, stop al primo 429/418
`:862-869`, soglia del peso usato 600 `:822`, tetto 1.000 per sezione `:821`; righe del 17 nov); dal 14 nov (`96c6094`) `positionRisk`
(`:817-818`, `sezione_pesi_g1_oggi`) e un solo cliente per le sezioni (`:120-126`); dal 17 nov (`d5c6708`, APPROVE) una terza sezione,
`sezione_funding_demo_paper` (`:1194-1289`), che rilegge `income` FUNDING_FEE dei 3 giorni con lo stesso cliente (`:232`). **27 nov (non committato)**: anche `GET fapi.binance.com/fapi/v1/markPriceKlines` pubblico, senza chiave,
al massimo 12 per stato, fuori dalle 23:50-01:45, stop al primo 429/418 (`state_snapshot.py:1112`, `:1257-1270`). `bot/risk/portafoglio.py` è una simulazione.

## 2. Il giro del bot (un solo filo)

`main()` (`bot/main.py:2656-2659`): prima `controlla_avvio` (`config.py:787-800`), poi `TradingBot.run` (`main.py:2514`), un giro ogni 30
secondi. In ordine: vecchio bot (scansione, `trading_cycle`), battito `/bot_status/heartbeat`, poi ognuno nel suo `try`: paper F5, G1,
G11, G1N, demo, conto vero, eventi. Dal 27 nov (`16c5712`): F5, conto vero, G1, demo, G11, G1N, eventi; 28 nov (`34989ea`): F5, G1,
conto vero, demo...; **3 dic (`448f213`, in funzione con `d4ce6c0`)**: di nuovo F5, conto vero, G1, demo, G11, G1N, eventi (`main.py:2739-2758`); 18 dic (`15e8b18`) conto vero di nuovo dopo G11 solo con la miscela; 19 dic G1T e G1TM (`4c21f84`) e F5T (`7502f3f`) subito dopo il demo e prima di G11, mezzanotte circa +35 s, il lunedì +50 s; 20 dic F5TC, F5TB e il secondo demo dopo F5T e prima di G11; **23 dic (`f55a6fd`, da caricare con il riavvio)**: F5, F5T, F5TC, F5TB, conto vero, secondo demo, G1, demo, G1T, G1TM, G11 (e conto vero solo con la miscela), G1N, eventi (`main.py:2761-2831`): il lunedì conto vero circa +30 s, primo demo +80 s, giro intero uguale (24 minuti e mezzo), funding 316 su 500 in 5 minuti; riavvio fra F5 e i filtri = tre scarichi prima del conto vero (C442); macchina su `7f90de5` dal 19 dic 20:48 UTC (dentro F5T e la miscela; prova a secco di 3 min 50 s per paper senza stato, log 0851); vecchio bot saltato con `ops/gate_fermo` e niente aperto nel vecchio paper (`:2560-2608`). **25 dic (non committato)**: dopo ogni paper e ogni conto `_fra_un_giro_e_l_altro` (`main.py:2635-2652`): segnale di vita (`bot/core/segnale_di_vita.py`, `data/battito_bot`, servizio esterno se c'è l'indirizzo) e conto vero di nuovo se è passato un minuto (buco massimo un paper, 4-5 minuti; prima 14, il lunedì 24); `scripts/guardia.py`, ogni minuto dall'agente ops, avvisa dopo 10 minuti di silenzio; riavvio da solo spento (`ops/guardia_riavvia_acceso`, C461). Il demo aspetta degli
scaricamenti dei paper (alla mezzanotte minuti); ogni chiamata a Firebase può durare fino a 120 s (nessun `httpTimeout`,
`bot/core/firebase_client.py:420-425`). Unico avvio: `python -m bot.main`. Servizio (secondo `docs/hetzner_setup.md:117-118`):
`Restart=always`, `RestartSec=10`: dopo un crash riparte con l'ultimo codice scaricato dal branch.

## 3. Paper, demo e conto vero

- `DRY_RUN` e `BINANCE_TESTNET` con `_get_bool_sicuro` (`config.py:78-90`, usati a `:105`, `:110`): **solo «false»** li spegne;
  assente, vuoto, errori di battitura → vero, con un avviso (`:88-89`). `BACKTEST_PARITY` vero solo con «true». `/bot_status/dry_run`
  (stato, dashboard): dal riavvio col codice del 27 nov a ogni avvio e ogni ora col vecchio fermo (`main.py:1101-1104`, `:2603`).
- Tarature (`carica_tuning`, `config.py:34-52`): tutto **tranne** `DRY_RUN`, `BINANCE_TESTNET`, `BACKTEST_PARITY` (`:30`) e i nomi con
  KEY, SECRET, TOKEN, PASSWORD, CREDENTIAL, FIREBASE (`:31`). Elenco di vietate, non di ammesse.
- Avvio (`controlla_avvio`, `config.py:791-813`, da `ff89531`, in funzione con `16c5712`): con `DRY_RUN` falso il bot parte sempre (senza
  interruttore il conto vero fa solo le protezioni), salvo `BACKTEST_PARITY` vero (rifiutato); fino a `1a8522f` lo rifiutava (29; 35 chiuso).
- Con `DRY_RUN` falso nel vecchio sistema (verificato l'8 nov): esecutore sempre in prova (`executor.py:244-254`); riconciliatore acceso
  (`reconciler.py:230-239`, `main.py:2515`) ma senza client «irraggiungibile» (`main.py:1204-1205`) → solo `exchange_down`/`wait`, nessuna azione
  (`reconciler.py:93-100`, `main.py:1235-1255`); Telegram «🔴 LIVE» sulle operazioni del vecchio paper (`main.py:1442`, `:1488`, `:1548`,
  `:1976`); paper esplorativo spento (`adaptation.py:427`); `ops/gate_fermo` ferma solo la ricerca del gate, non il vecchio giro.
- Demo: indipendente da `DRY_RUN` per scelta; indirizzo fisso `DEMO`/`HOST_DEMO` (`demo_binance.py:64-65`), `_url` rifiuta ogni altro
  host (`:116-120`); chiavi `BINANCE_DEMO_API_KEY`, `BINANCE_DEMO_API_SECRET` o il file `BINANCE_DEMO_PRIVATE_KEY_PATH` (`:390-397`,
  `:655-660`); firma HMAC, Ed25519 o RSA (`:373-388`). **Secondo demo** (20 dic, non committato): stesso `_url`, solo `ClienteDemo2` (`demo_binance_2.py:83-84`), chiavi `BINANCE_DEMO2_API_KEY`/`SECRET` (niente file PEM); ramo `/demo_binance_2`, stato `data/demo_binance_2.json`, capitale `ops/demo_binance_2_capitale` (1000); secondo giro: prima del primo acquisto (`acceso_dal`, anche su Firebase) conto non vuoto → niente ordini, chiusure, pulsante, stop né margine (`demo_binance_2.py:158-212`, `:228-236`); chiave uguale a `BINANCE_DEMO_API_KEY` o `BINANCE_API_KEY` rifiutata (`:112-144`); resta C420 (conto vuoto alla prima accensione, poi G1 sullo stesso conto: non visto).
- Chiavi del conto vero: `BINANCE_API_KEY`, `BINANCE_API_SECRET` (`config.py:108-109`, nell'ambiente del processo con `load_dotenv`);
  **non limitate all'indirizzo della macchina** (proprietario, 7 nov); prelievo non detto. Nel codice committato nessuno le usa per ordini. 29 nov (non committato): lo «stato» dice solo se ci sono (`state_snapshot.py:889-902`; C276).

## 4. Limiti fissi (`bot/risk/hard_limits.py`, invariati l'8 nov; righe corrette di uno rispetto alle versioni prima)

| Invariante | Valore | Riga | Dove si applica |
|---|---|---|---|
| Leva massima | `MAX_LEVERAGE = 5.0` | `:17` | `safety_leverage_cap`; `risk_manager.py:77,83,93`; `:212-214` (ultimo cancello) |
| Rischio per operazione | `MAX_RISK_PER_TRADE = 0.03` | `:18` | `safety_risk_cap`; `risk_manager.py:79,94,215-217` |
| Perdita giornaliera massima | `DAILY_LOSS_LIMIT = 0.05` | `:21` | `circuit_breakers.py:79` (fermo del giorno), `:57-58` (messaggio) |
| Stop di fila prima della pausa | `CONSECUTIVE_SL_LIMIT = 6` | `:25` | `circuit_breakers.py:85` |
| Durata della pausa | `CONSECUTIVE_SL_PAUSE = 2 h` | `:26` | `circuit_breakers.py:86` (la nota a `:88` dice «4h»: testo sbagliato) |
| Rischio dimezzato in alta volatilità | `HIGH_VOL_SIGMA = 3.0`, `HIGH_VOL_SIZE_FACTOR = 0.5` | `:27-28` | `safety_risk_cap` |
| Finestra senza posizioni attorno agli eventi macro | `MACRO_FLAT_HOURS = 2.0` | `:29` | `circuit_breakers.py:92-101` |
| Leva ridotta con la volatilità | 3σ→2x, 2σ→3x, 1.5σ→4x | `:33-37` | `safety_leverage_cap` |

Valgono **solo per il vecchio bot** (`RiskManager`): nessun file di `bot/portafoglio/` importa `hard_limits`.
Da variabile d'ambiente (vecchio bot): `MAX_OPEN_POSITIONS` 5 (`config.py:217`), `MAX_POSITION_EQUITY_FRACTION` 1,0, `MAX_STOP_PCT` 6%,
`RISK_PER_COIN_DAY` 1,5%, rischio per direzione 3%, correlazione 0,85 e 3 posizioni.
**Test di guardia** (il loro fallimento è un allarme): `tests/test_risk.py:32`, `:41`, `:75`, `:84`, `:94`, `:103`; `tests/test_sizing.py:104`;
demo `tests/test_demo_binance.py:1560`; conto vero `tests/test_conto_vero.py:173` (3 dic). Avvio: `tests/test_sicurezza_avvio.py`.

## 5. Interruttori del vecchio bot (`bot/risk/circuit_breakers.py`)

- Stato in RTDB `/risk_state`, caricato a `main.py:516`, salvato da `_persist_risk_state`. `register_trade_result` (`:72-90`) a ogni
  chiusura; entra nell'ultimo cancello (`risk_manager.py:220`).
- **`BACKTEST_PARITY=true`**: `blocking_reason` sempre `None` (`circuit_breakers.py:50-52`) e niente tetto delle posizioni. Con `DRY_RUN`
  falso l'avvio è rifiutato in ogni caso (`config.py:792-800`).

## 6. Parametri della dashboard (vecchio bot, invariati)

Catena: `RiskControl.tsx:55,108` → Firestore `user_risk_settings/current` → `read_user_risk` (`main.py:610-619`) → `RiskSettings`
(`bot/core/models.py:187-196`: nessun controllo, accetta `nan` e `inf`) → `risk_manager.py:63-94`. Dashboard `hardLimits.ts:13-17` taglia
a 1-5x e 0,5-3% (comodità); regole `firestore.rules:32-41` (leva 1-5, rischio (0, 3%], utente segnaposto `:27`); bot: documento
illeggibile → 2x e 1% in silenzio; oltre il limite → tagliato, non rifiutato; rischio `nan` → approvato con quantità `nan` (7 nov).
Il bot usa l'Admin SDK: le regole non lo limitano.

## 7. G1 sul conto demo (`bot/portafoglio/demo_binance.py`, codice di `1a8522f`)

**Costanti** (`:71-99`, fissate da `tests/test_demo_binance.py:1560`): `LEVA = 5` (`:73`), `STOP_CONTO = 0.35` (`:80`), `PAVIMENTO_RIPARTI =
0.65` (`:95`), `SOMMA_PESI_MASSIMA = 3.5`, `PESO_MASSIMO_MONETA = 0.90` (7 dic, `:118-121`; prima 2,5 e 0,60), `ETA_MASSIMA_DECISIONE_S = 26 h` (`:86`),
`CAPITALE_MASSIMO = 10.000` (`:92`), filtri del conto vero del `2026-12-06` (riletti identici, 6 dic) con allarme dopo 30 giorni (`:127-128`), 429/418 con 3
ritentativi 1-2-4 s (`:87-91`), tetto di 600 s per il 429, il 418 rispettato per intero (`:97`), chiusure in 20 pezzi al massimo (`:99`),
`OGNI_CONTROLLO_STOP_S = 60`, `ATTESA_DOPO_ERRORE_S = 1800` (`:76-77`).

**Ingressi**: decisione di G1 da `data/paper_g1.json` (scritta da `PaperG1` alle 00:05 UTC; universo senza `ESCLUSI` di
`research/programma6/esclusi.py`, `f5.py:41`, `:240`; 31 dic, non committato: candele o funding non letti = moneta fuori, mai zero, dopo al massimo due rinvii da 30 minuti (oltre il 10% di mute rinvio senza limite, C509), nessun peso con posizioni aperte = rinvio, `:70-71`, `:584-602`, `:617-650`; decisione fino alle 01:20, il lunedì 01:45); pesi controllati (`pesi_fuori_dai_limiti` `:130-156`, vuoti rifiutati) ed età e
data nel futuro (`_decisione_da_non_eseguire` `:872-889`; 24 dic `:1442-1462`: per le strategie del lunedì anche la decisione mai eseguita di una settimana finita, `_settimana_persa` `:1436-1440`; G1 e miscela no). Capitale ridotto dal file `ops/demo_binance_capitale` (`capitale_voluto`
`:521-542`, fino a 10.000 e non oltre il valore vero `conto_ridotto` `:572-593`, `parti_da_zero` `:598-645`); oggi `1000`.

**Il giro `tick`** (`:763-846`): acceso e chiave; allarmi già scritti letti all'avvio; **attesa dopo un errore delle protezioni o un
limite di Binance** (`:784`); **protezioni** (`:786-797`: `carica` `:662-666`, `conto_ridotto`, `protezioni` `:903-924`, salvataggio;
`LimiteBinance` → `_limite_di_binance` `:848-870`, nessuna richiesta per l'attesa chiesta, allarme `allarmi/limiti_binance`); da fermo il
giro finisce; **30 minuti dopo un errore** solo per il ribilancio (`:803`); poi resto a mercato dopo l'ora (`chiudi_ordini` `:807`),
giorno nel futuro azzerato, decisione nuova → `parti_da_zero` + `ribilancia` (`:820-826`), eventi; ogni ora `valuta` (`:834`,
`:1386-1408`), `controlla_margine` (`:1164-1205`), `confronta` (`:1207-1228`); errore → `_ultimo_tentativo` e `/demo_binance/errore`.

**Protezioni** (`protezioni` `:903-924`): pulsante RTDB `/commands/demo_binance_chiudi_tutto` (`:104`, `:906`) o testo nuovo nel file
`ops/demo_binance_chiudi_tutto` (`:108`, `_comando_file` `:717-728`) → `chiudi_tutto` (`:730-761`: fermo scritto e salvato **prima**
delle chiusure, un errore segna il tentativo e risale; **16 dic, `6c1796e`, non caricato**: un file che non si scrive non ferma le chiusure, stato in memoria (`carica`/`salva` `:1054-1082`, `_salva_senza_fermare` `:1084-1090`), allarme `stato_non_salvato` `:1092-1121`); **stop sul conto ogni minuto** (`:918-923`): massimo nel file e in
`/demo_binance/massimo` (`_fissa_massimo` `:679-687`, `_unisci_massimo` `:689-707`), livello = max(65% del massimo, 65% del capitale
della fase; 0 solo con un capitale in attesa a conto vuoto) (`livello_di_stop` `:228-233`, `_pavimento` `:219-226`).
**Da fermo** (`_da_fermo` `:926-996`): «riparti» a file senza Firebase o dalla dashboard con il falso confermato; ammesso solo a conto
vuoto e sopra il pavimento (`_riparti_ammesso` `:1006-1032`; un errore di lettura rimanda il comando); poi il conto resta vuoto fino
alla decisione di G1 dopo (`riparti_attende_g1`, `_giorno_g1` `:1079-1085`). Altrimenti ogni minuto posizioni e ordini riletti
(lettura degli ordini in errore o guasto di rete = «non si sa», si richiude e si annulla anche sulle monete dell'ultimo ribilancio,
`:956-964`), chiusure (`_chiudi_posizioni` `:1034-1061`, in pezzi `_chiudi_moneta` `:1070-1077`), allarme `/demo_binance/allarme` dopo 3
tentativi (`:998-1004`), `vuoto` solo con lettura riuscita e niente aperto.

**Ordini** (`ribilancia` `:1230-1304`): filtri da `exchangeInfo` (`filtri` `:174-186`, valore minimo obbligatorio), resi severi come la
copia del conto vero (`piu_severi` `:314-328`), quantità massime (`filtri_mercato` `:188-202`), prezzi mark; una posizione per moneta
(`:1246-1248`); ordini aperti annullati prima di contare le posizioni; `ordini_del_giorno` (`:265-285`) al passo verso zero, «solo
riduzione» se riduce; LIMIT GTC con `id_ordine` nuovo a ogni tentativo (`:1271-1272`); margine unico e leva alla prima volta per moneta
(`_margine_unico` `:1155-1162`); un rifiuto non ferma gli altri; **C320 (`7670b75`)**: un'apertura rifiutata con -2019 entra nella lista senza ordine e va a mercato dopo l'ora come resto, una volta (`:1869-1878`); **8 dic (non committato)**: solo con la leva impostata (`:1874`), per ultima nei resti (`:2057`), fuori dall'allarme finché non è rifiutata di nuovo (`:1914`), `ordini` del registro senza riprove (`:1894-1895`). **Resti** (`chiudi_ordini` `:1306-1384`): annullo rifiutato con ordine
ancora aperto → `_ordini_bloccati` (`:1118-1133`, allarme dopo 2 ore) e giro fermo; niente mercato con ordini aperti sulle monete della
lista; resto = obiettivo − posizione vera, `id_mercato` fisso (`:257-262`) controllato con `_ordine_esiste` (`:1135-1144`).

**Errori**: `ClienteDemo.chiedi` (`:446-487`): `timeout=15`, finestra 5 s, 429/418 ritentati e poi `LimiteBinance`, -1021 con l'ora di
Binance riletta una volta (`:470`), errori senza firma (`senza_firma` `:123-127`). Nessun avviso sul telefono nel modulo.
**27 nov (non committato)**: aperture e aumenti saltati sulle monete «non disponibili sul demo» (stato ≠ TRADING, o -1121/-4140 negli ultimi
7 giorni; chiusure e riduzioni partono (sulle monete non disponibili), `demo_binance.py:1608`; conto vero mai); allarme `ordini_rifiutati`; `/demo_binance/ore`; telefono.
Telefono: per tipo, uno all'ora; **28 nov (`34989ea`)**: `telefono` solo a invio riuscito, segnato dal giro (`demo_binance.py:790-869`),
fermo e stop sempre (`:156`), 429 oltre 30 minuti una volta (`:1281-1311`); monitor per tipo, 429 dopo 30 minuti (`monitor.py:136-227`), dal 23 dic anche il secondo demo (`CONTI` `:50`; testo del fermo per chi riparte da solo `:53`, `:109-117`, C440 chiuso).
**28 nov, minimi (demo e conto vero)**: sotto il valore minimo parte «solo riduzione» solo la **chiusura intera** (`ordine_saltato` `:347-355`,
`:382`, `:407`, resto `:2053`; riduzioni saltate, 269 chiuso, 3cac1aeb); inversione su moneta in sola riduzione → solo la chiusura (`:1813-1860`).
**Conto ridotto**: valore = `totalMarginBalance` − scarto (`_conto` `:1146-1153`). Chi legge i rami del demo: dashboard `PaperBot.tsx`
(fermo, confronto, stato, allarmi per tipo), fotografia `scripts/state_snapshot.py`.

## 8. Pulsanti che chiudono tutto

| Sistema | Comando | Senza Firebase | Ritardo massimo |
|---|---|---|---|
| Demo | RTDB `/commands/demo_binance_chiudi_tutto` (regola nel repo `database.rules.json:18-21`; pubblicata? sezione 10) | no | un giro (30 s + vecchio ciclo); un minuto dopo un errore delle protezioni; **tutto il blocco con un 418** |
| Demo | file `ops/demo_binance_chiudi_tutto`, testo nuovo | sì (con il `git pull` dell'agente, ogni minuto) | 1 min + un giro; come sopra |
| Demo | stop sul conto −35% dal massimo o sotto il 65% del capitale della fase | sì | 1 minuto + un giro; come sopra; dal 16 dic (`6c1796e`, non caricato: oggi il disco pieno la ferma) anche con il disco pieno (G8, H1) |
| Demo, da fermo | conto rimasto aperto, ordini rimasti | sì | richiuso ogni minuto, allarme al terzo tentativo, anche con la lettura degli ordini in errore |
| Secondo demo (20 dic) | file `ops/demo_binance_2_chiudi_tutto`; RTDB `/commands/demo_binance_2_chiudi_tutto` e `_riparti`: dal 20 dic sera pulsanti in dashboard (`ComandiDemo.tsx:28-29`, ramo da `SchedaStrategia.tsx:78`) e regole nel repo (`database.rules.json:26-33`), committati `736d670`; regole pubblicate da Alessio il 20 dic (non viste: le controlla la «Prova i pulsanti», `ProvaPulsanti.tsx`, che scrive solo `false` con una transazione nei cinque comandi dei tre conti); da bloccato (C414) il pulsante resta e vale allo sblocco (C430); niente «Tieni fermo» (C429); stop come il demo, ripartenza da sola il giorno dopo lo stop come il conto vero, ma non dopo uno stop sul pavimento (P5, C428) | file sì | come il demo |
| Conto vero (fase 2) | RTDB `/commands/conto_vero_chiudi_tutto`, file `ops/conto_vero_chiudi_tutto`, stop | file sì | come il demo; anche spento, se acceso una volta e non vuoto (53); pulsante in dashboard e regola nel repository dal 12 nov; regole pubblicate il 20 dic (da provare); da spento e mai acceso il pulsante non si legge: un `true` rimasto scatta alla prima accensione (`conto_vero.py:670-674`) |
| Vecchio bot | RTDB `/commands/kill_switch` e `/commands/bot_state` (`kill_switch.py:40-59`) | **no** | valutato dopo tre uscite anticipate del giro; chiude solo posizioni di prova |

## 9. Vecchio ramo reale (`bot/execution/executor.py`): **bloccato dal `9f47972c`**
`_init_binance` (`:244-254`) non crea il client e rimette `dry_run` vero; test `tests/test_sicurezza_avvio.py`. Il codice sotto resta,
raggiungibile solo dai test con un client finto; difetti noti, da non riusare: leva per moneta e LIMIT GTC con `round(..., 6)`
(`:620-624`), protezioni `STOP_MARKET` sull'ultimo prezzo (`:718-726`), chiusure sulla quantità interna (`:1050-1068`), margine mai
impostato, nessun identificativo d'ordine. Tutte le chiamate passano da `self.dry_run`/`self._client` (`:620-761`, `:1036-1070`).
`bot/execution/error_handler.py` non usato. Riconciliatore (`reconciler.py`, filo suo ogni 60 s): senza client «irraggiungibile».

## 10. Firebase
- `set_rtdb` non solleva mai, restituisce vero o falso e aggiorna sempre lo specchio in memoria (`firebase_client.py:652-679`);
  `get_rtdb` su errore restituisce lo specchio (`:681-702`). Il demo guarda il valore restituito solo per il «riparti». 16 dic (`6c1796e`): `_scrivi` del demo e del conto vero non sollevano mai (`demo_binance.py:1123-1131`, `conto_vero.py:666-670`).
- Regole nel repo: `firebase/firestore.rules` (solo `user_risk_settings` scrivibile), `firebase/database.rules.json` (`kill_switch`,
  `close_position`, i due comandi del demo, `close_position_meta`; dal 12 nov, non committati, i quattro del conto vero e `/azioni`),
  utenti segnaposto. **Pubblicate** (foto di Alessio, 12 nov, `docs/conto_vero.md:85-90`): chiuse e con il suo identificativo, ma senza
  i blocchi del demo e del conto vero (i loro pulsanti in dashboard sono rifiutati). 20 dic sera: ripubblicate da Alessio con i comandi dei due demo e del conto vero (detto, non visto). **30 dic (non committato, APPROVE)**: `/risposte/<area>/<domanda>` (`database.rules.json:66-83`), scrive solo il proprietario; il bot non lo legge, `scripts/leggi_risposte.py` da GitHub lo copia in `domande/risposte.json` (C497-C501); resto delle regole identico.
- **La chiave di amministratore ignora le regole**: ce l'hanno il bot, `scripts/ops_agent.py:419-423` (27 nov; riletto dal branch ogni minuto)
  e i flussi di GitHub `connectivity.yml:24`, `monitoring.yml:24`, `learning.yml:25`, `snapshot.yml:33,43` (anche a ogni push).

## 11. Il canale `ops/`
- `scripts/ops_agent.py` ogni minuto: `git fetch origin <branch>` e avanti veloce (`:543-547`, 27 nov; altrimenti rebase con annullo,
  `:341-373`), richieste contro la lista bianca della macchina, oscuramento dei segreti (27 nov: anche chiavi intere, `:50-146`), battito in `ops/heartbeat.md`. Committato: non
  scarica i tag (provato l'8 nov, git 2.43: 55); `ff89531` porta il tag del conto vero forzato, il cambio del 12 nov lo toglie. Lo script
  si rilegge a ogni giro: un suo cambio vale dal primo `git pull`, senza riavvio, e può fare qualunque cosa sulla macchina. **11 dic** (C332, S15, git 2.43): un commit con `git add -f ops/allowlist` sostituisce la lista della macchina e il suo comando parte (git sovrascrive i file ignorati); richiesta e rifiuto pubblicati senza oscuramento, collegamenti simbolici seguiti (C330); servizio come root con il file delle chiavi nell'ambiente (`install_ops_agent.sh:40`). Anche con `ops/allowlist` committata come collegamento (C342, R03h) e battito collegato che riscrive un file (C344). Patch non committata, terzo giro APPROVE (`reports/2026-12-11-canali-per-area-3.md`): lista collegata, tracciata o con git muto non vale; battito e risposte senza seguire collegamenti (resti Bassi C348, C349); canali per area (`ops/aree/<area>/`; lista, utente non root e ambiente in `/etc/trading-ops`; `runuser`, solo da root). Preesistente, backlog: risposte spostate → richieste rieseguite (C347). **31 dic** (non committato, APPROVE alla seconda passata, `-installatore.md`): voce `installa-azioni` (`scripts/installa_azioni.py`, da root, fino a 13 minuti: intanto niente guardia del bot né file `chiudi_tutto`, C536) porta sul secondo demo delle azioni la versione scritta in `ops/installazioni/azioni.json`, solo se uguale a quella del rapporto; memoria in `/var/lib/trading-installazioni`; più otto letture `azioni-*`; bot, conto vero e demo delle crypto non toccati. La macchina segue
  `claude/brave-albattani-1b12fv`: ciò che si spinge lì entra in funzione al riavvio, anche dopo un crash.
- File letti dal demo nel repo: `ops/demo_binance_acceso`, `ops/demo_binance_capitale` (`1000`), `ops/demo_binance_chiudi_tutto` e
  `ops/demo_binance_riparti` (assenti), `ops/demo_binance_eventi_acceso` (assente). Chi può scrivere sul branch comanda il demo.
- Stato del demo e del conto vero in `data/` (non tracciato e non ignorato). Orologio: `systemd-timesyncd` attivo. **18 dic** (non committato, APPROVE, `-bybit-dalla-macchina.md`): voci `bybit-prova`, `bybit-esito` (primo piano) e `bybit-scarica` (`systemd-run` come `replay-gate`, root, senza l'ambiente dell'agente, in sottofondo): solo GET a Bybit, `.cache/bybit/` e alla fine `ops/results/bybit/` (50-85 MB, committati dall'agente); nessun controllo del disco (C377: senza C360 caricato un disco pieno ferma stop e pulsante del demo).

## 12. Test del percorso
`tests/test_demo_binance.py` (81 test al `1a8522f`; Binance finto `_Demo`, guasti una volta sola, `HOST` dalla fase 2), `tests/test_conto_vero.py`
(fase 2, secondo giro: 790 righe), `tests/test_sicurezza_avvio.py`, `tests/test_g1_poco_capitale.py`, `tests/test_demo_contro_paper.py`,
`tests/test_paper_f5.py`, `tests/test_risk.py`, `tests/test_sizing.py`, `tests/test_kill_switch_levels.py`, `tests/test_reconciler.py`,
`tests/test_live_orders.py`, `tests/test_execution.py`, `tests/test_strategie_restano_accese.py`; trader AI `trader_ai/tests/` (sezione 15). Suite intera il 20 dic: `3353 passed` in 215 s; secondo demo `tests/test_demo_binance_2.py`.

## 13. Punti noti aperti
Demo (`1a8522f`): Bassi 51 («riparti» controllato prima della richiusura) e 52 (tentativi che non crescono con un «riparti» in attesa);
dal primo avvio 11 (nessun avviso), 14 (stesso filo del vecchio bot), 17-20 e 24 (vecchio bot), 34 (identificativi degli eventi), 35
(`DRY_RUN` falso ferma anche il demo; chiuso al riavvio con `ff89531`). Fuori dal codice: chiavi vere non limitate all'indirizzo,
prelievo non detto; regole pubblicate senza i comandi del demo e del conto vero; servizio che riparte da solo con l'ultimo codice
spinto. Conto vero: 54 ii Alto; miscela (18 dic, solo se accesa) C392-C395 Bassi e decisioni; **25 dic: C456 Alto (monitor di GitHub ogni 7 ore: codice fatto, mancano riavvio e servizio esterno), C461 Medio solo con il riavvio da solo acceso, C457 (N1, N6), C462, C463 Bassi**; C365, C375, 70, C289 (decisioni), C374, C376, C368-C370 Bassi (16 dic; C374 anche demo); 78, 182, 271-273, 275, C282, C284, C290-C292, C295-C297, C301, C302, C308, C313, C315-C317 Bassi (sezione 14). Paper: 83 Basso latente; 300% (7 dic): C321-C323 Bassi; C320: C326, C327 in parte, C328, C329 Bassi (C324, C325 chiusi l'8 dic). Fotografia dello stato:
89 chiuso (`96c6094`); 17 nov (`d5c6708`, APPROVE; 90-92 corretti dalla sessione principale) Bassi 90-94 (testi e conteggi della sezione del funding, letture doppie, test). 27 nov: 203-207, 218 chiusi (riavvio del 27); bot: 217, 221 Bassi aperti (211, 213, 219, 220 corretti il 28, non committati). Secondo demo (20 dic): C414, C416 chiusi; C415, C417-C422 Bassi. 23 dic: C440, C441 chiusi (la dashboard approva solo con la strategia pubblicata dal bot, `ComandiContoVero.tsx:68`), C442 Basso. 24 dic: C443-C446 chiusi; C447 (testo «mai stata eseguita», test U9 e U17, documenti) e C448 (sblocco nell'ultima ora della domenica: due ribilanci, decisione) Bassi. Chiusi: 1-9, 12, 15, 21, 25-27, 29-33, 36-50; 10, 13, 16, 22 in parte; 23 come chiesto; 28 nel 13.

## 14. Il conto vero: fase 2 (`ff89531`), versione approvata su Firebase (`a267c40`), secondo giro del 12 nov non committato
Rapporti: `reports/2026-11-08-fase2-conto-vero*.md`, `reports/2026-11-12-conto-vero-versione-firebase.md` (committato come `a267c40`),
`-2.md` (secondo giro). Righe del primo giro (`a267c40`); il secondo giro sposta di circa +30 righe da `:90` in poi.
- Indirizzo solo `https://fapi.binance.com` (`_url` `:126-131`); chiavi `BINANCE_API_KEY`/`SECRET` lette solo da acceso (`:397-402`);
  stato `data/conto_vero.json`, ramo `/conto_vero`; pulsante `/commands/conto_vero_chiudi_tutto` o file `ops/conto_vero_chiudi_tutto`.
- **Limiti** (`f7926a6`: `conto_vero.py:141-157`, test `tests/test_conto_vero.py:170-200`): leva 5, capitale tecnico 10 milioni (`4ec7d7e`), valore 20 milioni, minimo 500 (5 dic, non committato, `:154`),
  stop 35%, pavimento 65%, pesi 300% e 90% per moneta (7 dic; prima 200% e 60%; **24 dic, non committato: per strategia, `:198-217`, F5 e miscela 0,90, tendenza 0,51**), età 194 h (F5; con G1 26 h); tolleranza del saldo 0,5% (almeno 1) in 3 letture; redditi fino a 60 s fa con 15 minuti riletti.
- **Spento** (senza interruttore o con `DRY_RUN` vero, `motivo_spento` `:390-395`): mai acceso o già vuoto → nessuna richiesta né chiave
  (`_protezioni_da_spento` `:476-491`); acceso una volta e non vuoto → protezioni con soli ordini «solo riduzione».
- **Codice approvato, dal 12 nov (non committato)**: all'avvio HEAD, data e titolo (`commit_in_esecuzione` `:168-179`) e file caricati
  uguali a HEAD, nessuno cambiato dopo l'avvio (`:346-351`), altrimenti blocco fino al riavvio; ogni minuto, anche da spento
  (`_controlla_versione` `:438-448`), il commit di `/commands/conto_vero_versione_approvata` letto **davvero** da Firebase
  (`leggi_rtdb_davvero`, `firebase_client.py:704-721`; `_letto_davvero` `:182-193`; seconda lettura subito `:427-430`) deve essere
  uguale al commit in memoria e ai file di adesso (`codice_approvato` `:222-287`). Firebase muto = non approvato; allarme
  `versione_approvata` dopo 3 controlli. `/conto_vero/versione` per la dashboard (`:457-474`). In `ff89531`: il tag forzato.
  **Secondo giro (non committato)**: con Firebase muto vale il commit dell'ultima lettura vera fino a 10 minuti, sempre con git; una
  lettura vera senza approvazione (revoca) vale subito, una revoca non letta fino a 10 minuti (`_verifica_versione` `:441-466`); da
  spento controllo ogni 10 minuti, all'accensione subito; fermo riscritto finché arriva; «non ancora letta» prima del primo controllo.
  **Chi scrive l'approvazione**: Alessio dalla dashboard, ma anche la chiave di amministratore (sezione 10): 54 ii aperto.
- **Condizioni degli ordini** (`motivo_niente_ordini` `:728-773`): codice, Firebase che ha risposto sullo stato dell'accensione (66),
  capitale fino al tetto (dal 28 nov: saldo USDT, sotto), saldo non sotto il valore, valore fino a 2 volte il tetto, conto vuoto alla prima accensione.
  Con un motivo (`_ordini_nuovi_ammessi` `:787-815`): `blocco`, freno del cliente, ordini limite annullati allo scadere senza resto;
  alla fine del blocco, dal 15 dic (non committato), la decisione non ancora eseguita parte subito, una volta (`_ordini_nuovi_ammessi` `:1506-1525`; prima, ed è ancora così alla prima accensione e al «riparti», la decisione dopo).
- **«Riparti», dal 12 nov**: solo dalla dashboard, richiesta `/commands/conto_vero_riparti` vera e conferma
  `/commands/conto_vero_riparti_conferma` uguale all'ora del fermo in secondi interi (`codice_riparti` `:211-219`, `_riparti_confermato`
  `:666-678`); pulite all'entrata nel fermo (`:691-701`), la conferma tolta dopo l'uso (`:680-689`); nessun file (`:656-659`, `:316`).
  In `ff89531`: solo dal file `ops/conto_vero_riparti`. **12 dic (`55526a4`: la patch approvata, md5 bec36b59, salvo il testo dell'avviso)**: dopo lo **stop sul conto** riparte da solo (`RIPARTENZA_DA_SOLA` `conto_vero.py:152`, `_da_fermo` `:807-829`, `_ripartenza_da_sola_dovuta` `:831-845`, `_comando` `:878`): giorno UTC dopo lo stop, fermo `vuoto`, niente `stato_perso` né `pulsante`, controllo del «riparti» del demo con il pavimento sempre (`_riparti_ammesso` `:911`), compra alla decisione con data dopo il giorno dello stop (15 dic: `ultimo_giorno` = max(eseguita prima dello stop, giorno dello stop), `:1042`, `:1083`, C354 chiuso); rifiuto = non riprova. Pulsante (dashboard o file) durante il fermo → `fermo.pulsante` (`:808-814`), serve il «riparti» in due passi; dashboard «Tieni fermo» (`ComandiContoVero.tsx:179-190`). C350, C351 chiusi; C357 (consumo prima del salvataggio) Basso.
- **Stato perso** (15 dic, `1f4ad62`): copia `/conto_vero/stato_copia` (testo JSON) dopo l'accensione, dal 16 dic (non committato) una volta per giro alla fine di `tick` (`:503-508`, `:745-756`); ripresa non riuscita per un dato → fermo dello stato perso (**25 dic, non committato, righe del 25: al terzo giro storto di fila `:234`, `:905-923`; lo stesso se lo stato ripreso dalla copia dà errore per tre giri prima di un giro intero di protezioni, `da_provare` `:769-790`, `:1166-1180`; controllo della copia con i redditi `:926-945`**); dalla copia ribilancio in corso tolto e ordini aperti annullati, **e la decisione a metà si rifà dal file (`ultimo_giorno` indietro di uno, `:1012-1019`, allarme fino alla decisione dopo `:1856-1859`)**; file perso → memoria del processo, poi copia (letture vere; fermo di Firebase diverso → fermo del 57; saldo sotto → 5 minuti senza ordini), senza copia né fermo ricostruito dal saldo senza chiusure (`:753-888`); prima fermo e chiusure. Stop spento prima della prima accensione (`:956-961`): 70 aperto.
- Creazione protetta (`crea_conto_vero` `:891-913`, allarme `/conto_vero/allarmi/creazione`), giro subito dopo il demo (`main.py:2655-2661`).
- Dashboard (non committata): `ComandiContoVero.tsx` (approva `:132-154`, chiudi tutto `:205-223`, riparti in due passi `:170-204`; disattivati da spento), dati da `lib/strategie.ts:259-268`.
- Test di guardia del 54 (secondo giro): nessun file fuori da conto vero, test e dashboard nomina i quattro comandi; non vede la costante importata (78).
- **Miscela F5+G11 (18 dic, non committata, secondo giro APPROVE, `-miscela-f5-g11-2.md`)**: con `STRATEGIA` «F5+G11» `_aggiorna_miscela` (`:533-545`, guardia sul file `:541`) compone `data/miscela_f5_g11.json` da `paper_f5.json` e `paper_g11.json` (solo con F5 del lunedì del giorno di G11), età 26 h; dopo lo stop `compra_dal` = primo lunedì dopo (`:547-573`, `:1232`, `:1698`, copia `:882`), `ultimo_giorno` nel passato; secondo giro dopo G11 (`main.py:2762-2769`). Con F5 invariato. Bassi C393-C395.
- Problemi aperti (**25 dic, `reports/2026-12-25-conto-vero-medi.md`**: C371-C373, C312, C353, C449-C454, C283, C311, C352 chiusi, 180, 181, C367 decisi; seconda passata non committata (righe sue): blocco dentro l'ora → decisione da finire `:1901-1925`, riconto dello stop dopo una fase alla cieca `:1154-1190`, `:1508-1536`, redditi in finestre di 6 giorni tutto o niente `:1193-1212`, «riparti» solo da 500 USDT di saldo `:1440-1446`; terza passata: C455, C458-C460 e il 14 del primo avvio chiusi; restano C456 (servizio di Alessio), C461-C463, C457 in parte); (16 dic, `reports/2026-12-16-conto-vero-correzioni.md`): C360-C364 chiusi, C366 chiuso; C365 (decisione); Bassi C368-C370 (C369 in parte), C374-C376; (12 dic, `-ripartenza-e-mancanti.md`, `-2.md`) C355, C356, C357-C359 Bassi; 54 (ii) Alto fino alla chiave di sola lettura per GitHub (passo 2b di Alessio); 70, C289 Medi (C324 chiuso l'8 dic); resti di C320: C326, C327 in parte, C328, C329 Bassi; 78, 182, 271-273, 275, C282, C284, C290-C292, C295-C297, C301, C302, C308, C313 (in parte), C315-C317 Bassi. Chiusi: C298-C300, C303 (`d9304d68`); C304-C307, C285 (prima accensione, prelievo) nel quinto giro, C309 (per Z7), C310 nel sesto, C314 nel settimo, non committati; 53, 55, 57,
  59-68, 71-77, 268-270, 274, C286-C288 (C287 per un prelievo solo), C293, C294; 56, 58, 69 come scelto.
- 25-28 nov: F5 (`03ee29e`, 194 ore, il lunedì; 180-182 superati). **28 nov (`34989ea`, `reports/2026-11-28-conto-vero-G1.md`)**: di nuovo
  **G1** (`conto_vero.py:152-155`: `paper_g1.json`, 26 h). **Capitale** = min(saldo USDT `walletBalance` della riga USDT letto dopo le chiusure,
  300, file facoltativo) a ogni fase nuova (`:874-889`); saldo illeggibile o ≤ 0 → niente ordini (`:919-921`). Fase nuova (`_fase_dal_saldo`
  `:625-662`): prima accensione, prelievo, numero nuovo o file tolto; mai dopo stop e «riparti». **Prelievo** (riga USDT, `:956-971`): niente
  ordini subito, alla decisione dopo chiude tutto e riparte dal saldo; prelievo e valore oltre 600 non fermano la fase nuova, gli altri motivi
  sì (`:941`, `:980-999`, `blocco_duro`); pavimento tenuto con il prelievo (`:800-809`). Test del 270 in `b9959ac`.
- **3 dic (`448f213`, `reports/2026-12-03-conto-vero-F5-1000.md`)**: **F5** (`conto_vero.py:154-160`, `paper_f5.json`, 194 h, il lunedì; `ops/paper_f5_acceso`), tetto 1.000, valore 2.000. Attese fino al lunedì (181); prelievo: stop sul valore del bot (C283, R7); nessun minimo (C285); margine separato (182, R4).
  **`4ec7d7e`** (`-senza-tetto.md`, secondo giro): `CAPITALE_MASSIMO` 10 milioni (`:146`); versamento (saldo sopra in 3 letture, non con il file, `:1037-1048`) → alla decisione `_aggiungi_versamento`: capitale, partenza, massimo, senza chiudere.
  **`f7926a6`** (terzo giro): versato = min(movimenti USDT di `non_contati` non aggiunti, saldo sopra), niente con i redditi in errore; prelievo: massimo e capitale di partenza × capitale/(capitale + prelevato), stessa serie. **`d9304d68`** (quarto giro senza il minimo): file prima del prelievo; prelevato alla decisione; versamento: massimo e capitale di partenza in proporzione. **5 dic, non committato (settimo giro, APPROVE)**: `CAPITALE_MINIMO` 500 (`:154`): senza fase saldo sotto = motivo duro (`:1046`); fase sotto il minimo: `ribilancia` non apre; con un rifiuto segnato dalla fase, posizioni o ordini riletti, o la lettura fallita, `chiudi_tutto` e fermo fino al «riparti» (`:1236-1250`; un riavvio in quei secondi no, C315), altrimenti segna la decisione; poi motivo duro o, saldo di nuovo sopra (anche con il file), fase «saldo tornato sopra il minimo» (`:1079-1093`); file sotto il minimo = `capitale_errato` (`:637-645`); non guarda il valore (C311); quota del versamento sul valore (`:935`); fase del prelievo solo con i redditi letti (`:1192-1195`; **25 dic: dalla decisione al massimo sei ore, `:237`, `:1787-1796`, poi il prelevato è tutta la differenza dal saldo, provvisorio fino alla prima lettura buona, C450 chiuso**). **15 dic (non committato)**: un prelievo letto nei movimenti vale subito, senza chiudere (capitale = saldo, massimo e capitale di partenza meno il prelevato; `_prelievo_subito` `:973-994`, `_applica_prelievo` `:996-1031`, anche da fermo); senza movimenti la regola di prima; versamento: più il versato (`:1255-1257`). **16 dic (non committato)**: prelievo di tutto (resta ≤ tolleranza) → regola di prima con `prelievo.tutto` (`:1071-1083`, C375); serie nuova del massimo dopo un prelievo (`:1096`, `:1377`).

## 15. Il trader AI (area `trader_ai/`, dal 23 nov; versione 9 = `5aaf950`, diciannovesima e riesame; righe di `bcf284d`, della 9 nei suoi punti)
Programma suo sulla macchina (`trader_ai/vps/installa.sh`); dati in `/opt/trader-ai-dati` (solo `trader_ai/avanti` va in git, `vps/salva.sh`),
messaggi interi in `.../trader_ai/messaggi_modello` (`avvio.py:59-60`, `:123`, `:1206`). Dal 24 nov **conto simulato** (`conto_simulato.py`:
solo GET pubblici su `fapi.binance.com`, nessuna chiave, `:42`, `:62-78`); demo suo pronto ma spento (`conto_demo.py`: solo
`demo-fapi.binance.com` `:30-45`, chiavi `TRADER_AI_DEMO_*` diverse da G1 e conto vero `:34`, `:52-63`; `config.json` «simulato»).
* leva intera 1-10 (`limiti.py:16`, `:99-100`; `schema.py:19`); margine separato (`conto_demo.py:237-243`) più commissione dentro il
  disponibile (`limiti.py:105-110`); una sola operazione o un solo limite in attesa (`:94-98`);
* stop obbligatorio sul conto: controllo (`limiti.py:66-81`, `:119-124`, `:134-149`), messo subito (`avvio.py:889-904`; limite eseguito
  subito `:871-878`), rimesso o chiusura a ogni passo (`:251-259`, `:762-780`), spostato senza scoprire (`:924-947`, `:987-1031`); limite
  sparito: esito e rilettura, errore = nessuna azione, «eseguito» del demo confermato al passo dopo (`:546-580`; non in `_annulla_limite`:
  198); obiettivo di un limite sul conto all'esecuzione (`:782-798`); ordini rimasti annullati a inizio passo e prima di aprire
  (`:217-222`, `:838-840`; demo: 199); **annullando un limite si toglie prima il solo limite** (`avvio.py:954`; `conto_simulato.py:433-438`;
  `conto_demo.py:272-279`), stop e obiettivo solo se non si è eseguito (`avvio.py:975`), se no chiusura con `_chiudi_ora` (`:976-985`;
  demo: provare che `allOpenOrders` lasci gli ordini «algo»);
* fermo a mano (`avvio.py:162-163`, `:190`, `:801`, `:865`, `:880`); `chiudi` del proprietario (`:1033-1076`): fermo a file, chiusura, poi
  nel blocco registra anche l'operazione chiusa da sola sul conto e il limite eseguito e chiuso (letture nel blocco: 241); conto estraneo
  → fermo senza toccare niente (`:169-184`, `:198-207`, `:805`); intenzione salvata prima dell'invio (`:854-863`, `:235-241`);
* obiettivo del 3% del conto della mezzanotte UTC, al centesimo, **dopo le spese di chiusura** (`limiti.py:15`, `:51-63`; `avvio.py:309-366`):
  fermo fino a mezzanotte solo se il guadagno letto dopo la chiusura arriva al 3% (`:341-348`), se no evento e modello subito (`:349-366`);
  fermo tolto se durante il fermo il conto scende sotto il 3% senza niente di aperto (`:290-308`); limite in attesa annullato come dal
  modello (`:314-321`); stato e motivo salvati dopo ogni chiusura del programma (`_ricorda` `:144-156`, `:260-263`, `_chiudi_ora`
  `:751-760`); nessuna perdita massima; tetto di 5 dollari prima di ogni chiamata (`costi.py:22`, `giro.py:33-44`);
* quando chiamare (versione 9): sveglia in ogni risposta (`schema.py:17-21`, `:42-43`), salvata con la risposta letta anche se scartata,
  tolta senza (`avvio.py:438-443`); prezzo mark sopra o sotto, 1-240 minuti, almeno uno (`sveglia.py:21-22`, `:53-74`); in più limite
  eseguito e mezzanotte (`avvio.py:383-390`; buco 271); senza sveglia ogni candela da 15 minuti; chiusure e richiami subito; freno solo il tetto;
* «azzera» (`avvio.py:1101-1129`, `conto_simulato.py:433-445`, `installa.sh:91-94`): solo simulato, fermo a mano, niente di aperto (due
  controlli), sotto il blocco, rifiutato con un'operazione da registrare nello stato (268); inizio, mezzanotte e discesa nuovi, memoria tenuta;
  quel giorno resoconto e messaggio dalla ripartenza (`messaggio.py:211-214`, `:232-234`, `:348-353`; 269); restano 270 in parte, 273, 275;
* esito dal conto (`conto_simulato.py:310-331`; demo `conto_demo.py:162-182`, solo «eseguito»); chiusura registrata anche con l'annullamento
  in errore (`avvio.py:666-670`); uscita stimata corretta (`:673-693`); memoria ricostruita una volta senza l'operazione aperta (201).
Gira la 8 (`5b7dde6e`, 28 nov 06:33 UTC); la 9 con l'ok di Alessio (procedura del riesame). Aperti (`README.md`; i 268-275 del trader non
sono quelli del conto vero): Bassi 173, 175, 200, 201, 240-245, 260-267, 270 e 274 in parte, 271-273, 275; Medi solo demo 198, 199. Prima
di un demo 212 misurato, 234, 242, la prova di `allOpenOrders`, una revisione nuova; prima dei soldi veri 146, 147 (settima), una revisione nuova.

## Storia degli invarianti
- 7 nov 2026: leva 10 e perdita giornaliera dalla dashboard: REQUEST CHANGES, niente cambiato; primo avvio: demo mappato. `9f47972c`: stop ogni
  minuto, pulsante e stop anche dopo un errore, chiusure da fermo ritentate, «riparti» pulito e consumato, resti dalla posizione vera, `DRY_RUN` solo
  da «false», tarature senza modo, parità e segreti, vecchio ramo reale bloccato. `5d5d26ad`, `013f9426`: annullo rifiutato → giro fermo; niente
  mercato con ordini aperti; «riparti» a file; avvio rifiutato con `DRY_RUN` falso; lettura degli ordini in errore da fermo non ferma le chiusure.
- 8 nov, fase 1 (APPROVE al quarto giro, **`1a8522f`**, riavvio 19:02 UTC): limiti del demo come costanti con test; 429/418 con attese; massimo dello
  stop anche su Firebase; stop anche al 65% del capitale della fase; fermo salvato prima delle chiusure; «riparti» a conto vuoto, sopra il pavimento,
  riapertura alla decisione di G1 dopo; capitale non oltre il saldo; chiusure in 20 pezzi; -1021 con l'ora di Binance. Limiti fissi invariati.
- 8 nov, fase 2 (APPROVE al terzo giro per il commit spento): **invariante cambiato**, con `DRY_RUN` falso il bot parte; G1 sul conto vero con quattro
  condizioni, freno del cliente, limiti propri con test; con `DRY_RUN` vero solo «solo riduzione» se acceso e non vuoto; codice approvato su tutti i file
  caricati; valore = capitale + redditi; stop spento prima della prima accensione; prelievo con tolleranza e tre letture. Limiti fissi invariati.
- 12 nov (`a267c40`, `da91124`; APPROVE da spento): codice approvato da un commit su Firebase scritto dalla dashboard, letto davvero ogni minuto
  (muto: la lettura vera degli ultimi 10 minuti; da spento ogni 10); «riparti» solo dalla dashboard in due passi; agente senza tag. Limiti invariati.
- 12 nov notte (`3624baa`): funding dei paper per moneta; 14 e 17 nov (`96c6094`, `d5c6708`): lo «stato» legge `positionRisk` e `income` del demo. Invariati.
- 25 nov (non committato; secondo giro APPROVE per il commit): **invarianti cambiati** del conto vero: fonte della decisione da G1 (ogni giorno) a
  F5 (ogni lunedì); età massima da 26 a 194 ore; attese fino al lunedì (fino a 7 giorni); posizioni tenute 7 giorni con i limiti dei
  pesi controllati solo al lunedì. Demo e limiti fissi invariati. Secondo giro: nessun invariante nuovo; strategia dichiarata da una costante di classe.
- 26-27 nov, trader AI: versione 7 (`c52fbab`, `82baadc`; APPROVE con condizioni per il simulato, 188 e seguenti) a valori invariati; versione 8
  (`bcf284d`; sedicesima-diciottesima, APPROVE con condizioni): **invarianti cambiati**, il 3% dopo le spese di chiusura e al centesimo; fermo solo
  con il 3% letto sul conto dopo la chiusura, se no si continua; fermo tolto se il conto ci scende sotto durante il fermo. **Rafforzato**: lo stop
  resta mentre si annulla un limite; il «chiudi» del trader registra le chiusure non viste. Tetto, leva, stop obbligatorio e limiti fissi invariati.
- 27 nov (`16c5712`, APPROVE con condizioni): demo, aperture saltate sulle monete non disponibili (chiusure no); paper, ordini limite dal minuto dopo
  i prezzi; giro F5, conto vero, G1, demo, G11, G1N, eventi; vecchio bot fermo con `ops/gate_fermo`; telefono; monitor senza il 429 e il riacceso
  entro l'ora; `DRY_RUN` scritto all'avvio; stato e agente (`e824f22`): prezzi mark pubblici, oscuramento più forte. Limiti fissi e ordini invariati.
- 28 nov, trader AI versione 9 (`5aaf950`; diciannovesima e riesame, APPROVE con condizioni): **invariante cambiato**, il ritmo delle chiamate
  lo decide il modello (1-240 minuti, almeno uno; limite eseguito e mezzanotte), freno solo il tetto di 5 dollari; **nuovo** il conto simulato
  rimesso a 1.000 USDT con il fermo a mano («azzera»). Stop, leva, 3%, «chiudi» e limiti fissi invariati.
- 28 nov (`34989ea` e `b9959ac`; APPROVE con condizioni per il commit spento): **invarianti cambiati**: conto vero su G1 (26 h), capitale dal saldo
  USDT con tetto 300, prelievo → fase nuova alla decisione dopo; demo e conto vero, sotto il minimo solo la chiusura intera con «solo riduzione» (`b9959ac`, 269). Limiti fissi invariati.
- 3 dic (`448f213`, APPROVE con C280 corretto): conto vero su F5 (194 h, il lunedì), tetto 300 → 1.000, valore 600 → 2.000; giro F5, conto vero, G1, demo.
  Sera (`4ec7d7e`): **cambiati**: niente tetto (10 milioni tecnico); versamento aggiunto senza chiudere. Notte (`f7926a6`): **cambiato**: dopo un prelievo massimo e capitale di partenza in proporzione; versato dai movimenti letti. 4 dic (`d9304d68`): **cambiati** versamento in proporzione, prelevato alla decisione, file prima del prelievo. 5 dic (non committato, quinto-settimo giro, APPROVE nel settimo): **nuovo** capitale minimo 500 USDT (prima accensione; fase sotto il minimo vuota; con posizioni rimaste fermo fino al «riparti»); **cambiati** quota del versamento sul valore, fase del prelievo dopo i redditi letti. 7 dic (non committato, APPROVE, `reports/2026-12-07-trecento.md`): **cambiati** esposizione di G1, G1N, G11 e F5 200 → 300% (pesi × 1,5 nei paper; demo e conto vero dai file), pesi del demo 3,5 e 0,90, del conto vero 3,0 e 0,90; garanzia al ribilancio 60% (committato `189fdf9b`). C320 (non committato, APPROVE, `-c320.md`): **cambiato** apertura rifiutata per margine → a mercato dopo l'ora (con un blocco del conto vero no). 8 dic (non committato, APPROVE, `-c324-c327.md`): **cambiati** riprove per ultime nei resti, riprova solo con la leva, nell'allarme solo se rifiutata di nuovo. Limiti fissi invariati. 11 dic (canali per area dell'agente, tre giri, APPROVE al terzo, `928f938`): percorso degli ordini invariato. 12 dic (`55526a4`, APPROVE al secondo giro): **nuovo** il conto vero riparte da solo dopo lo stop sul conto (giorno dopo, conto vuoto, sopra il pavimento, decisione dopo il giorno dello stop). 15 dic (`1f4ad62`, APPROVE per il commit, `-gennaio.md`): **cambiati** blocco finito → decisione non eseguita subito; prelievo subito senza chiudere (meno la cifra); versamento più la cifra; stato perso → copia su Firebase, ripresa o ricostruzione senza chiusure. 16 dic (non committato, APPROVE, `-correzioni.md`): **cambiati** salvataggio prima delle chiusure (un file che non si scrive non le ferma: stato in memoria), `_scrivi` che non solleva, prelievo di tutto, serie nuova del massimo dopo un prelievo, stato perso (ripresa non riuscita → fermo; copia a fine giro; ordini della copia annullati). Limiti fissi invariati. 18 dic (scaricatore di Bybit dalla macchina, APPROVE; committato `dce72a7` con impronte diverse): percorso degli ordini invariato. 18 dic (miscela F5+G11, non committata; REQUEST CHANGES per C387, poi APPROVE al secondo giro): **nuova** fonte spenta della decisione del conto vero (ogni giorno, 26 h, dopo lo stop `compra_dal` il lunedì dopo, secondo giro dopo G11); con F5 nessun invariante cambiato. Bybit riletto al secondo giro (APPROVE). 19 dic (G1T e G1TM nel paper, non committati, APPROVE per il commit, `-paper-g1-tendenza.md`): **cambiato** l'ordine dei giri (due in fondo, dopo gli eventi), **peggiorato** il giro di mezzanotte (circa 8,5 minuti in più senza stop e pulsante del demo, C401); limiti fissi e ordini invariati. Secondo giro dello stesso giorno (APPROVE): G1T e G1TM dopo il demo, dalla decisione di G1 in memoria; G1 identico (P1); mezzanotte circa +35 s; C401, C402 chiusi. Terzo giro (APPROVE): F5T dalla decisione di F5 del lunedì; F5, demo e conto vero invariati (Q3). 20 dic (F5TC, F5TB e il secondo demo, non committati, REQUEST CHANGES per C414, poi APPROVE al secondo giro senza l'interruttore, `-secondo-demo.md`; **nuovo** conto non vuoto alla prima accensione → il secondo demo non tocca niente): **nuovo** un secondo conto che manda ordini (`demo-fapi`, `BINANCE_DEMO2_*`, settimana di F5 del conto vero) con il suo pulsante; **cambiato** l'ordine dei giri; G1 sul demo identico (S7); limiti fissi invariati. 23 dic (`f55a6fd`, APPROVE, `-tendenza-conto-vero.md`): **nuova** fonte spenta della decisione del conto vero (F5 con la tendenza e il tetto al 50%); **cambiato** l'ordine dei giri (sezione 2); il monitor guarda il secondo demo; limiti fissi, ordini e protezioni invariati. 24 dic (non committato, APPROVE, `-controlli-conto-vero.md`): **cambiati**, più severi: conto vero (F5, tendenza) e secondo demo non eseguono una decisione mai eseguita di una settimana finita (prima fino a 194 ore); limite per moneta 0,90 → 0,51 per la tendenza e il secondo demo; ordini di F5, G1 e secondo demo identici su cinque settimane (parità). Limiti fissi e protezioni invariati. 27 dic (non committato, APPROVE alla seconda passata, `-paper-come-demo.md`): **rafforzato** `FirebaseClient.set_rtdb` rifiuta un percorso nullo, vuoto o radice; **nuovi** nove conti finti nel giro, ognuno subito dopo il suo paper e dopo il demo vero (`main.py:2639`, `:2831`, `:2842`, `:2850`, `:2856`, `:2862`, `:2876`), con lo stesso indirizzo di rete dei demo verso `demo-fapi`; ordini, limiti e protezioni dei demo e del conto vero invariati. 27 dic sera (non committato, APPROVE alla seconda passata, `-paper-rete.md`): **nuovo** un secondo lettore di `fapi` con otto richieste insieme (316 di peso al cambio d'ora; stesso indirizzo del futuro conto vero: C482 resta in parte); **cambiato** l'ordine dei giri: F5TL dopo il secondo demo e prima di G1 (`main.py:2839-2843`), `reti` dopo il primo demo (`:2855-2859`), i conti finti ora a `:2646`, `:2838-2893`; ordini chiusi della borsa finta ricordati davvero 3 giorni; limiti fissi, ordini e protezioni invariati. 28 dic (non committato, APPROVE, `-paper-mercato-vero.md`): **nuovo** dieci conti finti leggono `fapi` (33 di peso medio al minuto, 350 al cambio d'ora; memoria e pausa comuni con `reti`), due `demo-fapi`; un giro con due mercati lenti fino a 5-8 minuti (C493, prima del conto vero); ordine dei giri, limiti fissi, ordini e protezioni invariati. 31 dic (non committato, APPROVE, `reports/2026-12-31-funding-non-letto.md`): **nuovo** nella decisione dei paper: candele o funding non letti mai zero e mai chiusura di tutto, rinvii; limiti e ordini invariati.
