# I conti paper come il demo passano ai dati del mercato vero (28 dicembre 2026)

## Riepilogo e verdetto

**APPROVE** per il commit e per il riavvio di oggi: 0 Bloccanti, 0 Alti, 1 Medio (C493, da chiudere prima del conto vero), 3 Bassi (C494-C496).

Nessun ordine può uscire, nessuna chiave viene letta, i due gemelli continuano dai file di ieri senza comprare né chiudere niente, e per i due demo veri e il conto vero (spento) cambiano solo i tempi.

## Oggetto

- Branch `claude/brave-albattani-1b12fv`, non committato sopra `7a77890`. Impronte (md5): `paper_come_demo.py` 2a79ac77, `borsa_finta.py` 021d95dc, `paper_rete.py` a554399f, `main.py` 21a5e9b6, `state_snapshot.py` 53aa1aa4, `test_borsa_finta.py` 4f04520a.
- **Invariati**: `f5.py` 0e7c51c4, `demo_binance.py` 29e9b700, `demo_binance_2.py` c4fa354c, `conto_vero.py` 87103879, `hard_limits.py` 841f04e6; `bot/risk/` e `firebase/` senza differenze. Nel codice committato ieri `paper_rete.py` è quello approvato, con la sola costante di C490 a 50 minuti (chiuso).
- Il riavvio carica anche il commit di ieri sera (`021bde8`), approvato e non ancora in funzione.
- Invarianti coinvolti: separazione fra paper, demo e conto vero; chi legge `fapi.binance.com`; ordine dei giri.

## Risposte alle sei domande

**1. I gemelli continuano dai file di ieri? Sì.** Prova D1: nove conti nati con il codice in funzione (`50d3fb9`), la decisione di stanotte con le stesse ore del log 0894, alle 10:00 il codice nuovo sugli stessi file. Confronto con gli stessi conti lasciati sul codice vecchio fino a mercoledì alle 02:00,
due decisioni di G1 comprese: saldo, posizioni, prezzi medi, numero di ordini, scambiato, funding e commissioni ora per ora, massimo, giorno eseguito, capitale di partenza e data d'accensione **identici** per tutti e due. Fra il cambio e la decisione dopo zero ordini (56 e 56, 22 e 22). Nessun allarme. Nel
log esce solo la riga di avvio, senza «capitale nuovo» né «prima accensione». Gli altri sette file restano dove sono e nessuno li tocca.

**2. Accesi oggi in pieno giorno: comprano subito? Sì, tutti e dieci.** Decisione del 28 dicembre, 0 rifiutati, primo giro dopo il riavvio. F5 con la tendenza solo sulle comprate compra 4-5 minuti dopo: prima il suo paper scarica i dati e scrive il file. Finché il file non c'è: nessun ordine e nessun allarme.
Con il file vuoto o rotto: nessun ordine, un errore nel log e una nuova prova dopo 30 minuti. Con pesi vuoti: nessun ordine e l'allarme giusto. Una decisione della settimana prima non si esegue. Vale solo se il riavvio è oggi (vedi C495). Una differenza da sapere: i due conti con gli ordini
in attesa **non partono oggi** (C494).

**3. Peso su `fapi`** (600 contratti, dieci conti e i due con gli ordini in attesa, 17 ore simulate; il tetto è 2.400 al minuto):

| Momento | Peso al minuto |
|---|---|
| Normale | 33 in media |
| Cambio d'ora | 295-350 |
| Un'ora dopo gli acquisti, nessun ordine limite eseguito (il caso peggiore) | 330 |
| Mezzanotte: i paper che scaricano (circa 120-150) più i conti | circa 200; alle 00:00:30, prima degli scaricamenti, 330 |
| Primo caricamento delle storie orarie (martedì 00:10) | 530, con i paper circa 680 |

Al massimo il 28% del tetto. Il funding, che ha un limite suo (500 richieste in 5 minuti), ne usa 2-5. Il conto vero avrebbe spazio in abbondanza.
**Un 429 preso qui**: i conti finti si fermano insieme, con al massimo 4 richieste al minuto e poi la pausa; con un 418 una richiesta sola e poi tutta l'attesa chiesta (D4: 1 richiesta in 6 ore); con errori 503 una al minuto. Alla fine ripartono con le posizioni al loro posto e nessun fermo. Gli altri
lettori di `fapi` (i paper di F5 e G1, gli eventi, domani il conto vero) non sanno della pausa: se Binance limita l'indirizzo prendono anche loro il rifiuto. I paper rimandano la decisione di 30 minuti, quindi il primo demo compra più tardi. È così già oggi.

**4. Memoria e pausa condivise: giusto così.** Una lettura sola serve dodici conti, e un limite di Binance vale per l'indirizzo, quindi devono fermarsi tutti. Tre candele perse dagli ordini in attesa fermano per un minuto anche i dieci conti: innocuo. Un guasto del demo tocca solo i gemelli, uno di `fapi` non tocca i
gemelli (provato nei due sensi). La durata massima di un giro, solo per questi conti (D3):

| | Prima (conti sul demo) | Dopo |
|---|---|---|
| Tempi normali (0,3 e 0,8 s a risposta) | 34 s | 28 s |
| Tempi normali, nessun limite eseguito | 101 s | 147 s |
| 1 s a risposta, nessun limite eseguito | 132 s | **304 s** |
| Tutti e due lenti, 3 s | 294 s | 213 s |
| Tutti e due lenti, 7 s | 295 s | **477 s** |
| Solo `fapi` lento, 7 s | — | 142 s |
| Solo il demo lento, 7 s | — | 94 s |

**5. Demo veri e conto vero.** Nessun file, ramo, interruttore, comando o ordine in comune. L'ordine dei giri è lo stesso: secondo demo e conto vero prima di tutti i conti finti, primo demo subito dopo il paper di G1. Con tempi normali il giro è un po' più corto di ieri, perché una lettura del demo ne serve meno.
Le richieste dei conti finti verso `demo-fapi` calano di circa la metà.

**6. Un ordine vero o una chiave?** No. `ClienteFinto` non ha rete; `MercatoVero` fa solo `GET` su cinque percorsi pubblici, senza intestazioni e senza firma (controllato su ogni richiesta delle simulazioni, circa 8.000 per corsa); `cliente()` torna sempre la borsa finta; le uniche letture dell'ambiente fatte da questi conti sono quelle dei test (D6).
Un gruppo con il mercato sbagliato non nasce (`ContiPaper.__init__`). In dashboard i pulsanti escono solo per i due demo veri (`SchedaStrategia.tsx:81`).

## Checklist A-F

**A. Limiti fissi**: valori invariati, OK; nessun limite spostato, OK; parametri della dashboard, non applicabile; leva 5, stop −35%, somma 3,5 e pesi massimi come i demo, OK. Pulsante: non c'è, come ieri; restano i file `ops/paper_mercato_<nome>_chiudi_tutto`.
**B. Ordini**: passi e minimi dall'elenco delle regole del mercato vero (`_filtri_degli_ordini`), come il conto vero, OK; identificativi, «solo riduzione», leva e margine: codice dei demo, invariato, OK. Commissioni 0,02% e 0,05%, OK. Protezione: stop sul conto, OK.
**C. Stato e resilienza**: ripartenza dai file, OK (D1); limiti di frequenza ed errori, OK (D4); durata del giro, **PROBLEMA** (C493); Firebase che fallisce non ferma, OK.
**D. Separazione**: OK (domanda 6); nome del gruppo e indirizzo nella riga di avvio.
**E. Segreti**: OK; `data/paper_mercato/` è fuori da git. Regole di Firebase: il ramo nuovo è coperto dalla regola di lettura in cima, nessuna scrittura dalla dashboard.
**F. Test**: suite 3.557 superati (1.139 + 1.043 + 1.375); ricerca 3.146 superati e 9 saltati (1.140 + 345 + 1.661). I test nuovi coprono i due gruppi, l'accensione in pieno giorno e il mercato sbagliato; non coprono il passaggio dei gemelli dal codice vecchio (coperto dalla sonda D1).

## Problemi

- **C493 — Medio — Con due mercati lenti un giro del bot può durare 5-8 minuti.** Il tetto dei 90 secondi (`borsa_finta.py`, `TETTO_DI_RETE_S`) vale per ogni mercato e per ogni finestra di 3 minuti, e non conta le letture insieme di `molte`. Adesso i mercati sono due e in più ci sono gli ordini in attesa: 304 secondi con 1 secondo
  a risposta e nessun limite eseguito, 477 con 7 secondi (prima 132 e 295). In quel tempo i due demo non guardano lo stop; il conto vero, quando ci sarà, gira fra un paper e l'altro ma può aspettare fino a 288 secondi (conti di G1 più ordini in attesa). Oggi va bene: soldi finti e tempi normali di 0,3 secondi. **Prima del conto
  vero**, insieme a C482 (backlog P68): un tetto solo per giro, per tutti i conti finti e per i due mercati; quello che manca al giro dopo.
- **C494 — Basso** — Dopo un riavvio di oggi i due conti con gli ordini in attesa restano senza monete fino alla decisione di G1 di martedì alle 00:09: l'elenco viene dalla memoria dei paper di F5 e G1, che al riavvio è vuota, e il file non è mai stato scritto. Partono da soli stanotte. Per farli partire oggi basta passare anche `self.paper_f5tl` a
  `self.reti.tick`: oggi scarica i dati e ha lo stesso elenco di 100 monete (provato, D5). Se cambia solo quella riga in `main.py`, con il test che la cita, non serve un'altra revisione.
- **C495 — Basso** — F5 con la tendenza solo sulle comprate parte oggi con dati scaricati da sé e la fascia di F5 del paper di ricerca della settimana scorsa (26 comprate e 24 vendute, contro 26 e 25 del bot): nella prima settimana una moneta può essere diversa da F5; con la stessa fascia la scelta è identica anche in pieno giorno (D5), e dal 4 gennaio lo è sempre. Se il riavvio slitta a martedì parte il 4 gennaio.
- **C496 — Basso** — Testi: nel log dei conti sul mercato vero escono ancora «saltati perché non disponibili sul demo» e la data della copia dei filtri, che non usano. Su Firebase i sette conti di ieri restano «acceso» con i numeri fermi; lo stato e la dashboard non li mostrano.

## Invarianti modificati

- **Nuovo**: dieci conti finti leggono `fapi.binance.com` (memoria e pausa comuni con gli ordini in attesa), l'indirizzo del futuro conto vero: 33 di peso medio al minuto, 350 al cambio d'ora. Verso `demo-fapi` ne restano due.
- **Nuovo**: gruppo `paper_mercato` (`data/paper_mercato/`, `/paper_mercato/<nome>`, `ops/paper_mercato_acceso`, `ops/paper_mercato_capitale`).
- Ordine dei giri, limiti fissi, ordini e protezioni dei demo e del conto vero: invariati.

## Decisioni per Alessio

Nessuna nuova: il passaggio e il riavvio li ha già approvati (lo scrivono `ops/paper_mercato_acceso` e la sessione principale). Prima del conto vero vanno chiusi C482 e C493, oppure si spengono i conti finti durante le prime settimane.

## Domande aperte

1. I due conti con gli ordini in attesa devono partire oggi o va bene stanotte (C494)?

## Riavvio

**Fra le 09:00 e le 22:00 UTC di oggi è a posto**, dopo commit e test di GitHub. Entro le 22:00 gli ordini limite del primo acquisto (un'ora) e il resto a mercato finiscono prima delle 23:15. Il giro si ferma 4-5 minuti una volta sola, per la F5 nuova. Da guardare nel log dopo: dieci righe «prima accensione» di `paper_mercato`, nessuna di
`paper_come_demo`, dieci decisioni con 0 rifiutati.

## Prove

Sonde in `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/paper_mercato/`: `gemelli.py` (D1), `avvio.py` (D2, D6), `due.py` e `due_fermo.py` (D3: due mercati finti da 600 contratti, orologio finto), `limiti.py` (D4), `terza_fonte.py` (D5). I tempi di risposta sono scelti, non misurati; i pesi sono quelli dei documenti
di Binance.
