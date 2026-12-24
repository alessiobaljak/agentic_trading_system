# I controlli del conto vero prima della scelta di gennaio (C443, C445, C446, il resto di C444) — 24 dicembre 2026

## Riepilogo e verdetto
**APPROVE per il commit** e, dal codice, per il riavvio (con l'ok di Alessio). Nessun problema Bloccante, Alto o Medio. Due Bassi nuovi: C447
(un testo non sempre vero, due test che mancano, due documenti) e C448 (una decisione, non un errore).

Cosa regge, provato:
- **Gli ordini non cambiano nei casi normali.** Stesso copione di cinque settimane (14 dicembre - 18 gennaio, con il cambio d'anno e uno stop con
  ripartenza da sola) sul codice di prima e su quello nuovo: richieste identiche una per una per F5 sul conto vero, secondo demo e G1.
- **La settimana non si salta.** Sbloccando il conto a ogni ora della settimana, la decisione non eseguita parte sempre subito, fino alla domenica
  alle 23:59; dal lunedì alle 00:00 non parte più e si aspetta quella nuova, che si esegue una volta.
- **Il limite del 51% non ferma niente per errore.** 20.000 decisioni a caso passate dal tetto vero del paper: il peso più alto è 0,5 esatto.
- **Le protezioni non c'entrano.** Con la settimana finita o con i pesi rifiutati, stop e pulsante chiudono lo stesso.
- **Il telefono.** Un messaggio solo quando la decisione vecchia si rifiuta, anche se poi il paper resta fermo una settimana intera.

## Oggetto (branch, commit, file toccati, invarianti coinvolti)
Branch `claude/brave-albattani-1b12fv`, non committato sopra `3009ef2` (alla fine `8ca0d76`, il percorso degli ordini uguale).
`git diff -- bot tests dashboard/app` md5 `4f7f52cc`, invariato dall'inizio alla fine della revisione.

| File | md5 | Cosa cambia |
|---|---|---|
| `bot/portafoglio/conto_vero.py` | 22f49585 | `peso_massimo` e `decide_il_lunedi` nelle righe di `STRATEGIE` (`:194-217`), classe (`:425-428`), fase nuova (`:1648`, `:1694-1712`), riga del log (`:1681`) |
| `bot/portafoglio/demo_binance.py` | 29e9b700 | `DECIDE_IL_LUNEDI` falso per G1 (`:675`), `_settimana_persa` (`:1436-1440`), usata in `_decisione_da_non_eseguire` (`:1455-1457`) |
| `bot/portafoglio/demo_binance_2.py` | c4fa354c | `DECIDE_IL_LUNEDI` vero (`:68`), `PESO_MASSIMO_MONETA` 0,51 (`:71`, `:89`) |
| `dashboard/.../ComandiContoVero.tsx` | 81802821 | «Sì, approva» spento se non si può più approvare (`:159`); giorno della decisione non più a mano |
| `dashboard/app/lib/strategie.ts` | 5112a3de | una frase |
| `tests/test_conto_vero.py`, `_f5.py`, `_tendenza.py`, `test_demo_binance_2.py` | 18cfbaa8, 5d834522, 2266765b, c8d69342 | test nuovi |

Invariati: `bot/risk/` (`hard_limits.py` 841f04e6), `bot/config.py` 612bf80a, `bot/main.py` 687b5699, `f5.py` 49b5721f, `miscela.py` d4aeaf0f,
`firebase/`, `ops/`, `scripts/`. Il secondo giro della revisione del 23 è committato come `373f5f5` con le impronte approvate; il bot è stato
riavviato il 23 dicembre alle 09:36 UTC (`ops/results/0870`).

### Le voci del 23 dicembre
| Voce | Esito | Prova |
|---|---|---|
| C443 decisione della settimana finita | **chiuso** | sonde Y2-Y5, Y9; sul codice di prima le stesse sonde falliscono (8 su 104) |
| C445 limite per moneta per strategia | **chiuso** | Y10; cambiando `STRATEGIA` in una copia la classe prende da sola 0,51 (tendenza), 0,90 (miscela); U6-U8, U20 prese |
| C446 rifiniture della scheda | **chiuso** | tipi della dashboard puliti; U13-U16 prese (resta U17, C447) |
| C444 il resto | **chiuso** | i due test usano i veri paper; togliendo il tetto il test fallisce (U18) |
| C442 ordine dei tre paper | aperto, come detto | |

## Le sonde
| Sonda | Cosa | Esito |
|---|---|---|
| Parità | cinque settimane, codice di prima contro nuovo: F5 (con e senza stop), secondo demo (con e senza stop), G1 (con due giorni senza decisione a cavallo di una domenica) | identici |
| Y1 | il lunedì di ogni giorno dal 2024 al 2035 contro il calendario; 28 dicembre 2026 e 4 gennaio 2027 | giusto |
| Y2, Y3 | blocco che finisce a ogni ora fra il 28 dicembre e il 4 gennaio (secondo demo e conto vero) | dentro la settimana parte, dopo no; quella nuova si esegue e l'allarme si toglie |
| Y4, Y5 | fase nuova (numero nuovo nel file; prelievo senza movimenti letti) con una decisione della settimana finita | il lunedì prima delle 00:05 nessuna scrittura; alla decisione nuova chiude, riparte dal capitale giusto (250 e 200) |
| Y6 | moneta finita in margine separato | in settimana si riapre subito; il lunedì fra le 00:00 e la decisione si aspetta (testo dell'allarme non vero: C447) |
| Y7 | stop la domenica alle 23:50, ripartenza da sola il lunedì | nessun allarme, compra alla decisione nuova |
| Y8 | blocco che va e viene per 20 minuti il lunedì | un messaggio per la decisione e uno per il blocco |
| Y9 | paper fermo per tutta la settimana dopo | un messaggio in 7 giorni |
| Y10 | 20.000 decisioni a caso con il tetto vero e il file riletto | peso massimo 0,5; mai rifiutate |
| Y11 | rete caduta a metà del ribilancio la domenica alle 23:50 | un ordine limite già messo resta sul conto fino alla decisione nuova, che lo annulla; stop e pulsante lo annullano comunque |
| Y12 | stop e pulsante con la settimana finita e con i pesi al 70% | chiudono |
| Y13 | sblocco la domenica alle 23:57 | si esegue; la decisione nuova parte alle 00:57 (C448) |

Mutazioni: **17 su 20 prese**. Vive: U5 (numero fisso al posto del collegamento: oggi i valori coincidono, il test dei limiti la prende quando
cambia `STRATEGIA`), U9 e U17 (C447).

## Checklist A–F

### A. Limiti fissi e interruttori
- `hard_limits.py` invariato: **OK** (md5 841f04e6; test dei limiti superati).
- Nessun limite spostato fuori dal codice: **OK**. `peso_massimo` è una costante nella riga della strategia (`conto_vero.py:198-210`), letta una volta
  al caricamento; cambiarla richiede commit, revisione, approvazione della versione e riavvio.
- Il limite per moneta non sale per nessuno: **OK**. F5, miscela e G1 0,90; tendenza e secondo demo da 0,90 a 0,51.
- Parametri della dashboard e regole di Firebase: **NON APPLICABILE** (non toccati).
- I limiti dei demo e del conto vero stanno fuori da `hard_limits.py`: come prima, già segnalato.
- Pulsante che chiude tutto: **OK**. `protezioni` gira prima e non legge la decisione (`demo_binance.py:1262-1284`, Y12); nella scheda dipende solo da `spento`.

### B. Ordini
- Quantità, prezzi, identificativi, «solo riduzione», leva e margine: **OK**, codice non toccato e parità provata.
- Tipo di prezzo degli stop: **NON APPLICABILE** (stop sul conto, come prima).
- Stop per posizione: assente per scelta (strategie a portafoglio); stop sul conto e pulsante presenti e provati.

### C. Stato e resilienza
- Ricostruzione dopo un riavvio o uno stato perso: **OK**, `ultimo_giorno` viene ancora dal file della decisione (`conto_vero.py:1015`).
- Decisioni su dati chiusi: **OK**, non toccato.
- Errori e limiti di Binance: **OK**, non toccati; Y11 l'unico caso in cui cambia l'attesa di un ordine rimasto, raro e coperto dalle protezioni.
- Firebase che non risponde: **OK**, la regola nuova non lo usa.
- Orologio: la regola usa l'ora UTC della macchina (sincronizzata, sezione 11 della mappa).

### D. Separazione fra paper, demo e conto vero
- **OK**. Indirizzi, chiavi, interruttori e `DRY_RUN` non toccati; `STRATEGIA` resta «F5» (`:211`), conto vero spento.

### E. Segreti e sicurezza
- **OK**: nessuna chiave nel diff né nei messaggi. Chiavi senza prelievo e limitate all'indirizzo: da confermare con Alessio, come prima.

### F. Test
- `python3 -m pytest tests/ -q`: **3394 passed** in 210 s. Mirati (conto vero, demo, limiti, paper, giro): 365 passed.
- `python3 -m pytest research/src/tests -q`: 3146 passed, 9 skipped. `tsc --noEmit` della dashboard: nessun errore.

## Problemi

### C447 — Basso — un testo non sempre vero, due test e due documenti
- `demo_binance.py:1456`: «non è mai stata eseguita». Se l'ultimo giorno è a zero perché una moneta era in margine separato (`:1784`) o perché lo
  stato si è perso, la decisione era stata eseguita: sul telefono arriva una frase falsa (Y6). Correzione: «non risulta eseguita».
- `conto_vero.py:1712`: togliendo la condizione dalla fase nuova nessun test se ne accorge (U9). Danno piccolo: gli ordini li ferma comunque il
  secondo controllo; per qualche minuto il log direbbe «fase nuova» e l'allarme `ordini_vietati` si spegnerebbe. La sonda Y5 si può copiare.
- `tests/test_conto_vero.py:2048-2055`: il test guarda solo `disabled`; un «Chiudi tutto» che non si vede senza strategia passerebbe (U17). Il codice di
  oggi è giusto.
- Per l'accensione della tendenza i test da aggiornare sono **11**, non 9: in più `test_p8_dal_paper_di_f5_vero_al_conto_vero` (F5 arriva al 61%, il limite
  sarebbe 51%: basta fissare `PESO_MASSIMO_MONETA` e `DECIDE_IL_LUNEDI` in `_ContoVeroF5`) e `test_file_rami_interruttori_e_comandi_suoi` (secondo demo e conto
  vero leggerebbero lo stesso file, giusto così). `docs/conto_vero.md:63` dice ancora 90% per moneta per tutte.

### C448 — Basso (già presente, conseguenza della regola del 13 dicembre) — lo sblocco nell'ultima ora della domenica
- **Scenario** (Y13): il conto si sblocca la domenica alle 23:57. Esegue la decisione che scade dopo tre minuti; alle 00:57 manda a mercato i suoi
  resti e solo allora parte la decisione nuova. Due ribilanci in un'ora e la decisione nuova in ritardo di circa 50 minuti: lo stesso costo che C443
  toglie al lunedì.
- Non è un errore: è «la settimana non si salta mai» presa alla lettera, e un test la fissa. Correzione solo se Alessio la vuole.

## Invarianti modificati
1. **Più severo**: conto vero (F5 e tendenza) e secondo demo non eseguono più una decisione di una settimana finita e mai eseguita; prima valeva fino a
   194 ore. Le 194 ore restano per l'allarme del paper fermo. G1 e miscela come prima.
2. **Più severo**: limite per moneta 0,51 per la tendenza sul conto vero (spenta) e per il secondo demo; 0,90 per le altre.
3. **Più severo**: la conferma dell'approvazione in dashboard ricontrolla le condizioni.

Limiti fissi, ordini, stop, pulsante, ripartenza, chiusure e margine: invariati.

## Decisioni per Alessio
1. Il riavvio che carica queste righe, quando serve: con il suo ok, mai il lunedì fra le 00:00 e le 01:15 UTC. Non è urgente per il secondo demo.
2. C448: se il conto si sblocca nell'ultima ora della domenica, eseguire la decisione che sta per scadere (come oggi) o aspettare il lunedì?
   Proposta: lasciare com'è, è un caso raro.
3. Restano quelle del 23 dicembre: per comprare lunedì 4 gennaio scelta, revisione, riavvio, approvazione e accensione entro domenica 3 sera.

## Cosa serve prima dell'accensione
- Il commit che cambia `STRATEGIA` (se si sceglie la tendenza), con gli 11 test, `docs/conto_vero.md` e la testata di `conto_vero.py`, e la sua
  revisione; poi riavvio e approvazione di Alessio. Con F5 `STRATEGIA` non cambia, ma questo codice va comunque caricato e approvato.
- Ciò che era già aperto: Alto 54 parte ii (chi ha la chiave di amministratore di Firebase può scrivere l'approvazione della versione); Medi C352,
  C353, C365, C371, C373, 70, 180, 181, C281, C283, C289, C311, C312. C442 facoltativo.

## Domande aperte
1. Le quattro monete che il demo non ha (FF, PIEVERSE, MMT, EVAA) sono accettate dal conto vero di Alessio? Si vede solo con la sua chiave.
2. Il file `data/paper_f5tb.json` della macchina non è visibile da qui: per costruzione nessun peso supera il 50%. Se dopo il riavvio comparisse
   l'allarme `pesi` sul secondo demo, il file non è quello atteso e va guardato prima di lunedì 28.
