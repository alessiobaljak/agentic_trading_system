# Revisione: ordine «day» a mercato al posto di «cls» (servizio delle azioni, conto demo Alpaca)
Data: 16 dicembre 2026. Area: azioni. Revisore: live-path-reviewer.

### Riepilogo e verdetto
**APPROVE.** La modifica cambia solo la validità dell'ordine (da «cls», asta di chiusura, a «day», a mercato subito) e il test che
la controlla. Resta un solo tipo di ordine, solo SPY, solo conto demo; un secondo ordine nello stesso giorno è fermato da tre
controlli indipendenti. Nessun Bloccante, nessun Alto. Due Medi (esecuzione parziale e esito dell'ordine mai riletto; racconto del 14
dicembre in `stock/STATO.md` che contraddice l'ordine visto dal proprietario) e quattro Bassi: non fermano la modifica, vanno nel
backlog dell'area. Test: `cd stock/servizio && python3 -m pytest -q -p no:cacheprovider` → **25 passed in 0,29 s**.

### Oggetto
* Modifica non committata su `stock/servizio/` (la storia di git dell'area è bloccata dalla regola dell'11 dicembre: il commit di
  partenza non si verifica; si è letto `git diff` e i file di oggi).
* File: `stock/servizio/servizio_azioni.py:98-106` (docstring, commento, `"time_in_force": "day"`), `stock/servizio/test_servizio_azioni.py:96`
  (`'"time_in_force": "day"' in testo and '"cls"' not in testo`).
* Invarianti coinvolti: unico ordine possibile (`servizio_azioni.py:97-110`), solo SPY (`:100`), solo demo (`:64`, `:107` con
  `allow_redirects=False`), un ordine al giorno (`strategia_vix.py:144`, `:167-169`, `:178`, `:188` id `vix-premio-<giorno>`), mai oltre
  il conto (`strategia_vix.py:28-29`, `:55-58`, `:180`), interruttore `FERMA` (`strategia_vix.py:31`, `:147`).

### Checklist A–F (adattata al servizio delle azioni)
**A. Limiti e interruttori**
* QUOTA_MASSIMA 1,0 e MARGINE 0,02 invariati (`strategia_vix.py:28-29`): OK.
* Nessun limite spostato in configurazione: l'unica variabile d'ambiente resta l'accensione `STRATEGIA_VIX` (`servizio_azioni.py:312`): OK.
* Parametri dalla dashboard: NON APPLICABILE (il servizio non legge parametri da Firebase).
* Interruttore `FERMA` letto prima di ogni ordine, illeggibile = fermo (`strategia_vix.py:61-69`, `:147`), indipendente da Firebase: OK.

**B. Ordini**
* Quantità intera (`strategia_vix.py:58`, controllo `servizio_azioni.py:100`); prezzo non serve (a mercato): OK.
* Id del cliente per giorno `vix-premio-AAAA-MM-GG` (`strategia_vix.py:188`): OK. Con «day» la protezione contro il doppio ordine cambia
  forma (prima contava il controllo degli ordini aperti, perché l'ordine «cls» restava aperto fino alle 16:00; ora conta soprattutto la
  posizione): vedi sotto «Doppio ordine», OK.
* Riduzioni: la vendita è esattamente `attuali` (`strategia_vix.py:183`), corti rifiutati (`:175-176`): OK. Modalità di posizione:
  NON APPLICABILE (azioni, una posizione per titolo).
* Tipo di prezzo degli stop: NON APPLICABILE (nessuno stop; regola «lungo o fuori», protezione = interruttore e vendita al cambio di stato).
* Leva e margine: non impostati esplicitamente; il tetto è nel calcolo delle quote. Vedi Basso 5.
* Stop per posizione: NON APPLICABILE come per G1; la protezione è l'interruttore e la regola stessa (decisione già presa dal proprietario
  il 13 dicembre).

**C. Stato e resilienza**
* Posizioni e ordini aperti riletti da Alpaca a ogni giro della finestra (`strategia_vix.py:157`, `:167`, `:170`): OK.
* Decisioni su chiusure di ieri (`strategia_vix.py:122-129`): OK, invariato.
* Errori: un solo tentativo, nessuna ripetizione automatica dell'ordine; un errore diventa allarme (`servizio_azioni.py:258-263`): OK.
* Firebase che fallisce non blocca l'ordine (l'ordine parte prima della scrittura, `servizio_azioni.py:313-318`): OK.
* Esito dell'ordine dopo l'invio: **PROBLEMA** (Medio 1).

**D. Separazione demo / conto vero**
* `config_alpaca` rifiuta ogni indirizzo diverso da `https://paper-api.alpaca.markets` (`servizio_azioni.py:63-65`), rinvii non seguiti
  (`:107`), test `test_rifiuta_conto_vero` e `test_rifiuta_indirizzi_simili`: OK, invariato.

**E. Segreti**
* Nessun segreto nel diff; errori oscurati (`servizio_azioni.py:261`): OK. Permessi delle chiavi del demo: da confermare con il
  proprietario (non verificabile dal codice), invariato.

**F. Test**
* 25 passed. Il test nuovo controlla il testo del file (`"day"` presente, `"cls"` assente in `servizio_azioni.py`), non il corpo
  realmente spedito: Basso 4.

### Le domande del brief, una per una
1. **Un solo tipo di ordine, solo SPY, solo demo**: sì. Un solo `.post(` nel file (test `:95`), simbolo e lato controllati (`:100`),
   indirizzo del demo (`:64`). L'ordine «cls» non esiste più nel servizio.
2. **Doppio ordine «day» nella finestra** (20-12 minuti, timer di 5 minuti: uno o due giri): dopo l'invio `gia_fatto.add(oggi)`
   (`strategia_vix.py:190`) e il file `vix_giorni_fatti.json` (`servizio_azioni.py:249`) fermano il secondo giro a `strategia_vix.py:144`.
   Se la scrittura del file fallisce (l'errore è ignorato, `servizio_azioni.py:250-251`) o se l'invio va in tempo scaduto dopo che Alpaca
   l'ha accettato (eccezione prima di `:190`), il giro dopo trova: ordine ancora aperto → fermo (`:167-169`); ordine eseguito → posizione
   maggiore di zero → nessun acquisto (`:178`); ordine scaduto o annullato senza esecuzione → stesso id del cliente → Alpaca lo rifiuta
   come doppione (comportamento dichiarato da Alpaca, non provato nei test). Tre barriere: nessun Bloccante.
3. **Esecuzione parziale**: vedi Medio 1. Sì, con un acquisto parziale resta mezza posizione finché il segnale non si spegne; la vendita
   parziale invece si ripara da sola il giorno dopo (`:182-183` vende tutto quello che c'è).
4. **Differenza dalla prova 34**: testo pronto per `stock/STATO.md` qui sotto (lo scrive la sessione principale).
5. **Prezzo di riferimento e QUOTA_MASSIMA con un ordine a mercato**: il prezzo usato è il più alto fra la chiusura di ieri e l'ultimo
   scambio IEX (`strategia_vix.py:161-166`). Con un ordine eseguito subito il prezzo pagato è vicinissimo all'ultimo scambio, quindi il
   margine del 2% è più largo di prima (con «cls» doveva coprire anche i 15 minuti fino all'asta): la modifica migliora questo punto. Resta
   il caso già noto: se l'ultimo scambio non si legge e lo SPY oggi è salito più del 2%, la spesa supera di poco il valore del conto (Basso 5).

### Testo proposto per `stock/STATO.md` (scarto atteso rispetto alla prova 34)
> Dal 16 dicembre l'ordine della regola sul VIX è a mercato, valido per il giorno, mandato fra 20 e 12 minuti prima della chiusura
> (l'ordine «cls» del 14 dicembre era scaduto sul demo senza esecuzione). La prova 34 compra e vende alla chiusura del giorno dopo il
> segnale: il demo invece compra e vende circa 15 minuti prima. Scarto atteso: nei giorni di cambio (18,1 all'anno nella prova,
> `ricerca/prova_034/RISULTATI.md:11`) il demo si prende, o perde, il movimento dello SPY degli ultimi 12-20 minuti, che la prova non ha.
> In media dovrebbe essere vicino a zero; la sua ampiezza va misurata (stima non misurata: qualche decimo di punto all'anno). Il segnale
> non cambia: usa sempre le chiusure di ieri, nessuno sguardo al futuro. Per ogni cambio si confronta il prezzo pagato (pagina degli ordini
> del demo) con la chiusura ufficiale del giorno.

### Problemi
**Medio 1 — Esecuzione parziale e esito dell'ordine mai riletto.** `strategia_vix.py:144` ferma ogni giro dopo l'invio prima dei controlli
(`:167`, `:170`); lo stato scritto su Firebase prende lo stato della risposta all'invio (`:189`, di solito «accettato», non «eseguito»).
Scenario: il demo esegue 20 quote su 41; il resto resta aperto fino alla chiusura e poi si annulla; il giorno dopo `attuali = 20`, segnale
acceso → nessun ordine (`:178`), nessun allarme. La regola resta a metà esposizione per giorni o settimane, finché il segnale si spegne, e
il confronto con la prova 34 si sporca senza che nessuno lo veda (lo si scopre solo come il 14 dicembre, guardando la pagina del demo). Con
un ordine scaduto a zero (come il 14) invece la regola si ripara il giorno dopo, con un giorno di ritardo, anche questo senza allarme.
Correzione suggerita (prossimo gruppo di modifiche, niente ordini in più): nei giri dopo l'invio, rileggere l'ordine del giorno con il suo
id del cliente (`GET /v2/orders:by_client_order_id`) e scrivere un allarme se non è «filled» per intero entro la chiusura; e nel giro della
finestra, se il segnale è acceso e `0 < attuali < 0,9 × quote_da_comprare(valore, prezzo)`, scrivere un allarme «posizione parziale» senza
comprare (completare la posizione sarebbe un cambio della regola, da decidere a parte). Più un test per ciascuno.

**Medio 2 — Il racconto del 14 dicembre non torna.** Il proprietario ha visto un ordine «cls» del 14 dicembre alle 21:40:55 ora italiana
(15:40:55 a New York, dentro la finestra); `stock/STATO.md:81-83` dice invece «nessun ordine il 14 dicembre» per colpa della fonte del VIX,
e `:110-112` dice nessun ordine il 15 per il 403 delle barre. Con il codice di oggi un ordine parte solo dopo aver letto VIX e barre
(`strategia_vix.py:154-156`), quindi almeno uno dei due racconti è sbagliato, o l'ordine è partito da altro (prova a mano, servizio
diverso). Scenario: la diagnosi delle due correzioni precedenti poggia su fatti non verificati, e il file `vix_giorni_fatti.json` sulla
macchina può contenere il 14 senza che nessuno lo sappia. Correzione suggerita: chiedere al proprietario lo schermo o l'id del cliente
dell'ordine (atteso `vix-premio-2026-12-14`), leggere `vix_giorni_fatti.json` e `strategie/vix_premio` su Firebase, e correggere
`STATO.md`. Non tocca la sicurezza di questo diff.

**Basso 3 — Testi rimasti a «cls».** `strategia_vix.py:10` («ordine all'asta di chiusura ... con un ordine cls»), `:29` («l'asta»), `:30`
(«le aste cls chiudono 10 minuti prima»), `:123`, `:133`; nome del metodo `ordina_alla_chiusura` (`servizio_azioni.py:97`);
`stock/README.md:33`. Chi legge crede che la regola esegua all'asta. Correzione: aggiornare i testi (il nome del metodo si può tenere, ma con
un commento).

**Basso 4 — Il test non guarda il corpo spedito.** `test_servizio_azioni.py:93-96` controlla il testo del file. Scenario: un ritocco che
costruisce il corpo in un altro modo passa il test. Correzione: un test con una sessione finta che registra il `json` del `post` e controlla
`{"symbol": "SPY", "type": "market", "time_in_force": "day", "client_order_id": "vix-premio-..."}` e l'indirizzo del demo.

**Basso 5 — Il controllo «ordine più grande del conto» è sempre vero.** `strategia_vix.py:180` confronta con lo stesso prezzo usato per
calcolare le quote (98% < 100%), quindi non ferma mai nulla; se l'ultimo scambio manca e lo SPY è salito più del 2%, il conto con potere
d'acquisto doppio accetta una spesa poco sopra il valore. Invariato da prima, reso meno probabile da questa modifica. Correzione: usare
anche `buying_power`/`cash` del conto come tetto, o fermarsi se l'ultimo scambio non si legge.

**Basso 6 — La finestra ora può stare più vicina alla chiusura.** I 20-12 minuti servivano alla scadenza delle aste «cls»; con un ordine a
mercato si potrebbe ordinare più tardi (per esempio 10-3 minuti prima, larga almeno quanto il timer di 5 minuti) e ridurre lo scarto dalla
prova. È un cambio dell'ora della regola: decisione della sessione principale, con una nuova revisione.

### Invarianti modificati
* Validità dell'unico ordine: da «cls» (asta di chiusura) a «day» (a mercato, eseguito subito), `servizio_azioni.py:105`. Prezzo di
  esecuzione: da chiusura ufficiale a prezzo di circa 15 minuti prima. Nessun altro invariante cambia (simbolo, demo, quantità, id per
  giorno, interruttore, tetto).

### Decisioni per il proprietario
* Esecuzione parziale: va bene un allarme senza ordini (proposta), o vuole che la regola completi la posizione il giorno dopo (cambio della
  regola rispetto alla prova 34)?
* Ora dell'ordine: tenere 20-12 minuti prima della chiusura o avvicinarla (Basso 6)?
* Riavvio con la modifica: lo approva lui (installazione dei due file sulla macchina).

### Domande aperte
1. L'ordine del 14 dicembre alle 21:40:55 ora italiana aveva l'id del cliente `vix-premio-2026-12-14`? Se sì, `stock/STATO.md` (righe 81-83:
   «nessun ordine il 14 dicembre») è sbagliato e va capito come il servizio abbia letto il VIX quel giorno; se no, da dove è partito?
2. Il file `/var/lib/trading-stock/vix_giorni_fatti.json` sulla macchina contiene oggi il 14 dicembre? (Non cambia nulla per il 16:
   la regola decide sullo stato della posizione, che è zero.)
3. Alpaca rifiuta un secondo ordine con lo stesso id del cliente anche quando il primo è già scaduto? È la terza barriera contro i doppioni;
   non è provata da nessun test e non si verifica dal codice.
