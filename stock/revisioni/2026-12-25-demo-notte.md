# Revisione 25 dicembre 2026: la notte fra azioni sul secondo conto demo di Alpaca

## Riepilogo e verdetto
**REQUEST CHANGES.** Nessun Bloccante, tre Alti, sei Medi, undici Bassi.

La struttura regge: solo conto demo, solo quel conto, SPY e IEF intoccabili, stato scritto prima degli ordini, un ordine d'entrata per titolo e per
notte in ogni guasto provato, demo2 non disturbato, installatore pulito. Non reggono tre cose:
1. l'uscita consuma tutti i tentativi del giorno in quattro minuti: se Alpaca rifiuta gli ordini all'apertura, gli altri tre orari non fanno niente;
2. i limiti di grandezza si fidano del prezzo dato da chi sceglie: con un prezzo sbagliato è passato un ordine da 19.500 $ su una parte da 10.000 $;
3. gli allarmi dicono «tutto bene» con 50 titoli ancora in mano, o tacciono quando un'entrata non parte.

Sono correzioni piccole. Due Medi vanno chiusi nello stesso giro: il doppio ordine d'uscita (Medio 1, basta scambiare due letture) e il dato del
fine settimana lungo (Medio 4, si vede già **giovedì 31 dicembre**).

## Oggetto
* File nuovi, non salvati, in `stock/demo_notte/`. Impronte (prime 8 cifre md5): `esegui.py` 0f3e3e0b, `decidi.py` 0a29c743, `avvia.py` 6d92a768,
  `test_demo_notte.py` a39f8fa3, `installa_notte.sh` b5a10a3a, `controllo.py` 9e8c9728, `file.txt` 5bb35dfc, `librerie.txt` 88926db1,
  `trading-stock-notte@.service` 38f03f5d, `...-allarme@.service` 40744714, timer entra 21417a72, esci 2e5a15b1, prepara 93522d64.
* Letti e non cambiati: `stock/demo2/esegui.py`, `stock/demo2/macchina/*`, `stock/paper/notte_t5.py`, `stock/ricerca/{aste,dati_comuni,scarica_opzioni}.py`,
  prove 170, 172, 175, `dashboard/app/components/stock/Stato.tsx`.
* Invarianti coinvolti: solo conto demo; conto riconosciuto dall'impronta; SPY e IEF di demo2; un ordine per titolo e notte; limiti fissi nel codice;
  `FERMO` blocca le entrate e mai le uscite.

## Cosa è stato eseguito
* `python3 -m pytest stock/demo_notte -q -W ignore`: **40 passed**. Insieme a `stock/demo2`: **155 passed**.
* Sonde in `/tmp/claude-0/s/783908924507/scratchpad/rev_notte/`, tutte con la rete vietata nel codice: **nessuna richiesta ad Alpaca, né lettura né ordine**.
  `sonde.py` (ordini, uscite, conti: S1-S17), `allarmi.py` (A1-A6), `orari.py` (quattro valori di `ENTRATA_MIN` per tre di `ATTESA_APERTURA_S`),
  `con_demo2.py`, `installatore.py` (installatore vero, cartelle di sistema finte, `systemctl`, `pip`, `chown` finti), `percorso2.py` e `prezzo.py`
  (`prepara`, `decidi` e `prova` per intero, dati di mercato **inventati**, codice montato in sola lettura).
* `systemd-analyze calendar` e `verify` sulle unità; `pip --dry-run` delle librerie fissate per Python 3.12: si risolvono.
* **Non eseguito**: systemd vero (qui non parte), scritture su Firebase, scarichi veri, `prova` con dati veri, prestito titoli e rifiuti veri di Alpaca.
* Due comandi miei sono stati fermati dai ganci (nome di file letto male; testo che citava il file delle chiavi). Ho usato la sola lettura e, come
  indicato dal gancio, lo strumento di scrittura. Nessuna chiave letta: nella macchina finta c'è un segnaposto.

## Cosa regge
* **Solo il demo e solo quel conto.** Indirizzo controllato a ogni ordine (`esegui.py:64`), rimandi non seguiti (`:66`), impronta riletta prima di entrare
  due volte (`:145`, `:192`, `:205`) e prima di uscire (`:262`). Con un altro conto: rifiuto, nessun ordine.
* **SPY e IEF.** Rifiutati nell'ordine (`:59`), nella scelta (`:170`) e nelle posizioni (`:115`). Non sono nemmeno nell'universo dei 1.500 titoli.
* **demo2 non è disturbato.** Con 50 titoli della notte bloccati nel conto il giro delle 15:43 fa gli stessi ordini, solo su SPY e IEF, e il controllo conto-quote
  torna. I suoi «ordini aperti» guardano solo SPY e IEF (`demo2/esegui.py:840`); il potere d'acquisto della notte resta circa 120.000 $ e ne servono 20.000;
  le richieste (circa 60 in un minuto all'entrata) stanno sotto 200 e cadono dopo le 15:43. Stato, unità, lucchetto e chiave d'allarme sono separati.
* **Entrata mai doppia.** Risposta persa, programma ucciso a metà, secondo lancio: nessun ordine ripetuto, e la mattina si chiude quello che c'è davvero.
* **Uscita sulle posizioni vere.** Esecuzione parziale, titolo sospeso, divisione delle azioni, festa il giorno dopo, macchina spenta la mattina: si chiude, al
  più tardi la mattina dopo. `FERMO` non è mai letto dall'uscita.
* **Conti ripetibili.** Con una caduta fra i file dei conti e lo stato, il lancio dopo rifà gli stessi numeri senza doppie righe (S16).
* **Orari.** Per `ENTRATA_MIN` 1, 1,5, 2,5 e 5 minuti e `ATTESA_APERTURA_S` 10, 60 e 600 secondi: primo ordine al momento giusto, mai oltre 40 secondi dalla
  chiusura, uscita finita prima delle 9:50. Timer giusti, seduta corta compresa.
* **Chiavi.** `requests.get` passa solo verso i due indirizzi di Alpaca, senza rimandi (`avvia.py:36-44`); schermo ed esiti sono oscurati; nessun file le contiene.
* **Installatore.** Non tocca altri file, non accende niente, conserva valore e `FERMO` negli aggiornamenti, con un codice rotto lascia la versione di prima, senza
  stato ma con le notti si ferma.
* **Sola lettura.** `prova`, `prepara` e `decidi` girano per intero con il codice in sola lettura: 220 richieste, circa 45 secondi di calcolo, 540 MB (limite 3.000).
* **Pagina.** `Stato.tsx:10-13` mostra già l'allarme «Notte fra azioni».

## Checklist A-F (adattata alle azioni)
### A. Limiti e interruttori
* OK: limiti costanti nel codice (`esegui.py:28-43`), non parametri. Stanno fuori da `hard_limits.py`, che è delle crypto: NON APPLICABILE.
* PROBLEMA: la grandezza si controlla con il prezzo di chi sceglie (Alto 2).
* OK: `FERMO` funziona senza Firebase, blocca le entrate, mai le uscite.
### B. Ordini
* OK: azioni intere, nome unico, solo a mercato «day», simboli controllati.
* PROBLEMA: uscita che può partire due volte (Medio 1); tentativi d'uscita esauriti (Alto 1); un solo lato respinto (Medio 2).
* Stop per posizione: assente per scelta, vedi decisione 1.
### C. Stato e resilienza
* OK: stato prima degli ordini, posizioni rilette da Alpaca.
* PROBLEMA: allarmi (Alto 3); l'uscita dipende dall'elenco degli ordini (Medio 6); un dato d'ingresso diverso dalla ricerca (Medio 4).
### D. Separazione
* OK.
### E. Segreti
* OK nel codice. Regole pubblicate su Firebase: da confermare con il proprietario.
### F. Test
* PROBLEMA: nessun test copre i tre Alti. Il test «titolo sospeso» usa un ordine accettato, mai un rifiuto ripetuto.

## Problemi

### Alto 1. Se gli ordini d'uscita sono rifiutati all'apertura, quel giorno non si riprova più
* Dove: `esegui.py:286-288`, con `TENTATIVI = 5` (`:42`). I tentativi si contano **per giorno**, ma il ciclo di un solo lancio ne fa cinque di fila, uno ogni 30 secondi
  (`:276-303`). Contano anche quelli mai diventati ordini (rifiuti 403, 422, 429, errori 5xx).
* Prova (S1): 50 titoli in mano, Alpaca risponde 403 dalle 9:31 e poi torna a posto.

| Ora | Ordini tentati | In mano |
|---|---|---|
| 9:25 | 250, finiti alle 9:33:30 | 50 |
| 9:50, guasto finito | **0** | 50 |
| 10:30 | **0** | 50 |
| 12:10 | **0** | 50 |
| 15:45, entrata | bloccata | 50 |
| mercoledì 9:25 | 50 | 0 |

  Uguale con risposte 504. Vale anche per un titolo solo, rifiutato all'apertura e accettabile alle 9:50.
* Perché conta: gli orari 9:50, 10:30 e 12:10 esistono proprio per questo caso, e in questo caso non fanno niente. Il venerdì significa tutto il fine settimana.
* Correzione minima: contare i tentativi **per lancio** (un contatore in memoria dentro `esci`, massimo 3) e tenere un tetto al giorno più alto, per esempio 15, che conti
  solo gli ordini accettati (senza `"no"`). Insieme va chiuso il Medio 6, perché più tentativi possono significare più ordini nell'elenco. Test: la tabella qui sopra.

### Alto 2. I limiti di grandezza usano il prezzo di chi sceglie: con un prezzo sbagliato non fermano niente
* Dove: `esegui.py:166-172`, chiamata a `:196`. `usd = f.qta * f.P1`, e `P1` arriva dalla stessa scelta che ha calcolato `qta`. La quantità è sempre «giusta» rispetto a un prezzo
  sbagliato. Il commento a `:165` e la testata (`:10`) dicono il contrario.
* Prova (S5): prezzo 5 $ invece di 500 $, 39 azioni. La scelta passa, l'ordine vale **19.500 $** contro un tetto di 208 $, esito «fatto», nessun allarme.
* Non è un caso raro per costruzione: il modello **cerca** questi errori, perché un prezzo troppo basso sembra un grande calo da comprare. Su dati inventati, dividendo per 10 il
  prezzo di un titolo alla volta: 25 volte su 30 finisce fra i 25 comprati (a caso sarebbe 0,5) e 25 volte su 25 passa i limiti (`prezzo.py`). Il prezzo viene dalla sola borsa IEX, a volte
  da un solo minuto di scambi (`decidi.py:72`). Quanto spesso IEX dia un prezzo così sbagliato non è misurato.
* Correzione minima:
  1. un prezzo di riferimento che non venga da IEX: `prepara` ha già la barra di oggi di tutte le borse (`G` alla riga di `g`, `decidi.py:56`); un titolo con `P1` sotto la metà o sopra il doppio
     del riferimento esce dalla scelta;
  2. `controlla_scelta` riceve il riferimento e calcola i dollari con il più alto dei due prezzi, con un tetto adatto (per esempio due fette per ordine);
  3. dopo l'entrata, leggere il valore vero da `/v2/positions`: un titolo oltre due fette, o il totale oltre 1,1 volte la parte, dà «fatto_in_parte».

### Alto 3. Gli allarmi dicono «tutto bene» quando non è vero
* **a) 50 titoli in mano e allarme cancellato.** `avvia.py:197-204` riscrive l'allarme a ogni compito guardando solo gli esiti salvati. Se le uscite del mattino non sono mai partite
  (macchina spenta) o sono state uccise, l'ultimo esito di «esci» è quello buono del giorno prima, e `notte_mancante` (`:80`) tace perché la notte risulta «aperta». Prova (A1): alle 14:00 `prepara` finisce
  con uscita 0 e **cancella l'allarme**, con 50 titoli in mano; l'allarme torna solo alle 15:45. Per la stessa strada sparisce l'allarme scritto da systemd quando un compito viene ucciso.
* **b) Entrata saltata in silenzio.** `avvia.py:171-173`: se il lucchetto è occupato, «esco» con uscita 0, nessun esito e nessun allarme. Prova (A3): una prova a mano in corso alle
  15:45 fa saltare la notte senza dirlo.
* **c) Mai partita.** `avvia.py:80`: finché non c'è una prima notte chiusa il controllo «ieri nessuna entrata» è spento. Prova (A2): con il timer dell'entrata non acceso, tre giorni di fila «tutto bene».
* Correzione minima:
  1. in `principale`, a ogni compito: se `aperta` è di un giorno prima e sono passate le 10:00, il testo dell'allarme contiene «la notte del … è ancora in mano»;
  2. all'inizio di ogni compito scrivere in `esiti.json` «partito e non finito» come esito cattivo, sostituito alla fine (e rimesso quello di prima se il lancio è fuori orario): un compito ucciso resta un allarme finché
     quel compito non torna a posto;
  3. lucchetto occupato: `entra` ed `esci` aspettano fino a qualche minuto; se non basta, esito «bloccato» e allarme;
  4. `notte_mancante` parte da `creato`, non dalla prima notte.

### Medio 1. Un'uscita può partire due volte
* Dove: `esegui.py:277` legge le posizioni, `:282` legge **dopo** gli ordini aperti. Se un ordine rimasto aperto si esegue fra le due letture, il titolo risulta in mano e senza ordini aperti.
* Prova (S2): LA venduta due volte (U1 e U2), poi ricomprata (U3). Il conto torna pari al giro dopo, con costi inutili; se succede all'ultimo tentativo si resta corti fino al lancio dopo.
* Finestra piccola (una frazione di secondo ogni 30), solo per titoli rimasti aperti, e si corregge da sola: per questo Medio. Ma viola «mai due ordini per la stessa cosa».
* Correzione: leggere prima gli ordini aperti e poi le posizioni. Test con la sonda S2.

### Medio 2. Se è respinto un lato solo, si resta scoperti
* Dove: `esegui.py:211-227`: il contatore dei rifiuti si azzera a ogni acquisto riuscito; `:236` guarda solo quanti titoli ci sono in tutto.
* Prove (S4): tutti i 25 corti respinti → 50 ordini tentati, 25 comprati e 0 venduti, cioè 5.000 $ esposti al mercato; l'esito è almeno «fatto_in_parte». Con 10 corti respinti su 25 l'esito è **«fatto»**, nessun allarme.
* Correzione: fermarsi quando la differenza fra comprati e venduti accettati supera 3; «fatto_in_parte» se alla fine i due lati differiscono di più di 3.

### Medio 3. Conti sbagliati senza avviso quando le quantità non tornano
* Dove: `esegui.py:329-335`: basta che entrata e uscita siano diverse da zero.
* Prova (S6): due azioni comprate e una sola uscita con un nostro ordine (l'altra chiusa a mano, o ordine letto prima dell'aggiornamento): −100,62 $ inventati, «fatto», nessun allarme. Il valore della
  parte resta sbagliato per sempre e decide la grandezza delle notti dopo.
* Correzione: se `qe` e `qu` sono diverse, una nota (quindi «fatto_in_parte») che dica «divisione delle azioni o uscita a mano, da guardare»; prima di chiudere, rileggere gli ordini se l'ultimo non è in uno stato finale.

### Medio 4. Prima di un fine settimana lungo il modello riceve un dato sbagliato (dal 31 dicembre)
* Dove: `decidi.py:85` usa `M0.pannello` con un calendario che finisce oggi (`K`). `lungo` vale 1 se la seduta dopo è a più di 3 giorni (`prova_170/prova.py:29`), ma in diretta la seduta dopo non c'è: vale
  **sempre 0**. Nel paper e nella ricerca vale 1. La testata (`decidi.py:6`) dichiara solo due differenze: questa è una terza.
* Prova (`percorso2.py`, dati di mercato inventati): il 30 dicembre 50 titoli uguali su 50; il 31 dicembre (seduta dopo il 4 gennaio) **23 su 50**. Con dati veri la differenza non è misurata.
* Riguarda circa nove notti l'anno; la prima è giovedì 31 dicembre 2026, poi il 15 gennaio.
* Correzione: in `righe`, dopo `pannello`, calcolare i giorni fino alla seduta dopo con `E.giorni_borsa` e scrivere `lungo`. Test sul 30 e sul 31 dicembre.

### Medio 5. Dopo le 12:10 nessuno chiude più
* Dove: `trading-stock-notte-esci.timer:6-9`. Macchina riaccesa alle 13:00, o titolo sospeso che riapre nel pomeriggio: la posizione resta un'altra notte, o il fine settimana. E se l'ordine sospeso si esegue alle 14:00 il
  conto è vuoto ma la notte resta «aperta», e l'entrata delle 15:45 è bloccata (A5).
* Correzione: aggiungere un'uscita alle 15:20 (nelle sedute corte trova la borsa chiusa e non fa niente).

### Medio 6. L'uscita dipende dall'elenco degli ordini
* Dove: `esegui.py:275` e `:132-133`. Con 500 ordini dal giorno dell'entrata ogni uscita si ferma con un errore, e resta ferma perché l'elenco parte sempre da quel giorno (S7: 50 titoli in mano). Un errore 500 sulla
  prima lettura ferma il lancio (S12), poi si riprova all'orario dopo.
* Oggi ne servono circa 100 al giorno: per arrivarci occorrono più giorni di ordini creati e annullati. Diventa più vicino con la correzione dell'Alto 1.
* Correzione: `leggi_entrate` a `:275` non deve poter fermare l'uscita; l'elenco completo serve solo ai conti e va letto a pagine.

### Bassi
1. `decidi.py:47`, `avvia.py:137-139`: la **prova a mano cancella i dati pronti di oggi** (A6). Dopo le 14:00 di New York (le 20:00 svizzere) costa la notte, con allarme. Inoltre a notte aperta la prova dice sempre «PROBLEMI».
2. `trading-stock-notte@.service:7`: una prova finita male scrive un allarme su Firebase, mentre `avvia.py:6` dice «niente su Firebase». Serve un'unità a parte, come in demo2.
3. `installa_notte.sh:25-27`: durante un compito un servizio «oneshot» è «activating», e per `is-active` non è attivo: il controllo non scatta mai. Comportamento noto di systemd, **non verificato qui**. Usare
   `systemctl show -p ActiveState --value`. Danno piccolo: la versione di prima resta sul disco.
4. `esegui.py:83-86`: manca lo scarico forzato su disco. Se la corrente cade nei primi secondi degli ordini, i titoli risultano «sconosciuti» e non si chiudono da soli (S17). Aggiungere `os.fsync`; meglio, riconoscere i propri titoli dal nome dell'ordine.
5. `avvia.py:212-215`: se la pagina non si scrive, uscita 0 e nessun allarme (A4). demo2 lo segnala.
6. `esegui.py:356-363`, `avvia.py:58-61`: una notte non misurabile ferma la misura di tutte le successive, e la nota si perde se i dati di oggi ci sono già.
7. `esegui.py:320-338`: i dividendi della notte non sono nei conti; nella ricerca sì. Da scrivere nella pagina.
8. `prova_006/prova.py:18` crea una cartella all'importazione. Sulla macchina funziona solo perché `controllo` gira prima, da root. Senza quel passo ogni compito cadrebbe: da scrivere accanto a `installa_notte.sh:45`.
9. Testi: `avvia.py:5` dice 9:45 e 12:00, i timer 9:50 e 12:10; `decidi.py:4` dice 14:30. Manca una pagina di istruzioni con cosa fare per un titolo sconosciuto.
10. Con `ENTRATA_MIN` a 1 minuto restano 20 secondi per 50 ordini: sopra 0,4 secondi l'uno la notte resta a metà (a coppie pari). Meglio non scendere sotto 1,5.
11. `test_demo_notte.py:386-392` cerca solo parole nel testo delle unità: non vede i Bassi 2 e 3.

## Invarianti modificati
Nessun invariante delle crypto. Nuovi per le azioni, da tenere:
* SPY e IEF solo di demo2; ogni altro titolo del conto è della notte;
* parte da 10.000 $, 25 e 25 titoli, ordine fino a 1/48, somma fino a 1,02 volte, valore fra 3.000 e 30.000 $ (validi solo se il prezzo è giusto: Alto 2);
* ordini con nome `notte-<giorno>-<titolo>-E` e `-U<n>`.

## Decisioni per Alessio
1. **Nessuno stop.** Non c'è uno stop per titolo né uno di giornata: l'unico freno è il valore sotto 3.000 $, cioè dopo avere perso il 70%. Per soldi finti si può accettare; propongo un blocco delle entrate, con allarme, molto prima (per esempio a −20%).
2. **Gennaio.** Il programma ha solo il modello del 2026. Dal 4 gennaio le entrate si fermano, con allarme (le uscite no), finché non si aggiunge il modello del 2027 e si rilancia l'installatore.
3. **Fusioni.** Un titolo che cambia nome nella notte non si chiude da solo: resta l'allarme e va chiuso a mano sul sito di Alpaca. Va bene così?

## Domande aperte
1. La `prova` intera con dati veri è già stata fatta? Io ho usato solo dati inventati: prima dell'accensione deve dire «PROVA, TUTTO A POSTO» sulla macchina.
2. La sessione e la macchina usano lo stesso conto per i dati (`stock/STATO.md:274`)? Se sì, dividono le 200 richieste al minuto: niente scarichi grandi fra le 15:30 e le 15:50 di New York.
3. Il conto demo accredita e addebita i dividendi? Se sì, il valore della parte e quello del conto si allontanano con il tempo.
4. Alpaca rifiuta davvero un nome d'ordine già usato? Tutta la protezione dai doppioni fra due programmi si appoggia a questo; anche qui è simulato (già aperta il 23 dicembre).
5. Quanto dura un ordine vero dalla macchina? Decide se `ENTRATA_MIN` può scendere sotto 1,5 minuti.

## Seconda revisione (25 dicembre 2026, sera): le correzioni
**APPROVE.** Nessun Bloccante, nessun Alto. Un Medio nuovo, sei Bassi. I tre Alti e i sei Medi della prima revisione sono chiusi e niente di quello che reggeva si è rotto.
Il giudizio riguarda il codice: l'accensione resta una decisione del proprietario.

### Oggetto ed esecuzione
* Impronte: `esegui.py` 360f5ee5, `decidi.py` bd3132ea, `avvia.py` c002c72c, `test_demo_notte.py` 5c8de4ce, `installa_notte.sh` d154dd95, `controllo.py` 9584d7c8,
  timer esci 6bf04b3b, `trading-stock-notte-prova.service` c00f9c95. Invariati: `file.txt`, `librerie.txt`, `pacchetto.py`, timer entra e prepara, servizio e allarme.
* `python3 -m pytest stock/demo_notte stock/demo2 -q -W ignore`: **168 passed**.
* Sonde aggiornate alla firma nuova, stessi scenari (`sonde2.py`, `allarmi2.py`, `orari2.py`, `con_demo2.py`, `installatore2.py`, `percorso3.py`, `disco.py`). Nessuna richiesta ad Alpaca.
* Ancora **non eseguito**: systemd vero, Firebase, scarichi e `prova` con dati veri.

### Le correzioni, una per una
| Problema | Esito | Prova |
|---|---|---|
| Alto 1, uscita esaurita | chiuso (`esegui.py:45, 304-316`) | rifiuti alle 10:30: 150 tentativi; alle 10:50, guasto finito, 50 ordini e 0 titoli in mano. Uguale con risposte 504 |
| Alto 2, prezzo sbagliato | chiuso (`esegui.py:174-186, 250-258`; `decidi.py:86`) | prezzo diviso 10 o 2,5: 0 titoli su 30 fra i comprati (erano 25). Diviso 1,9: passano 7, ordine più grande 371 $ sotto il tetto di 400. Se sbagliano prezzo **e** riferimento, l'ordine parte ma l'esito è «fatto_in_parte» |
| Alto 3, allarmi | chiuso (`avvia.py:80-87, 114-125, 183-229`) | macchina spenta la mattina: allarme alle 14:00; entrata mai partita: allarme il giorno dopo; lucchetto occupato: «bloccato»; compito ucciso: l'allarme resta |
| Medio 1, doppia uscita | chiuso (`esegui.py:305-306`) | stesso scenario: un solo ordine |
| Medio 2, un lato respinto | chiuso (`esegui.py:230-231, 252-254`) | 25 corti respinti: 3 comprati e poi basta; 10 respinti: 17 e 15, «fatto_in_parte» |
| Medio 3, quantità diverse | chiuso come avviso (`esegui.py:359-360`) | nota e «fatto_in_parte». Il valore della parte resta però sbagliato finché qualcuno non lo corregge a mano |
| Medio 4, fine settimana lungo | chiuso (`decidi.py:89`) | 30 dicembre: 0; 31 dicembre: 1, 4 giorni |
| Medio 5, uscita del pomeriggio | chiuso | timer alle 15:20 |
| Medio 6, elenco degli ordini | chiuso (`esegui.py:134-144`) | 1.460 ordini in più: si esce. Lettura caduta: si esce lo stesso, i conti si fanno al lancio dopo |
| Bassi 1, 2, 3, 4, 5, 6, 8, 11 | chiusi (4: fsync, senza riconoscere i titoli dal nome) | dati pronti di oggi conservati; unità di prova senza allarme; installatore fermo con «activating» |

Reggono ancora: demo2 (stessi ordini con 50 titoli bloccati), orari estremi, conti rifatti uguali dopo una caduta, installatore, codice in sola lettura, `FERMO` mai sulle uscite.

### Medio 7 (nuovo). Allarme falso in ogni giorno di festa, dal 1° gennaio
* Dove: `avvia.py:114-116`. `ancora_in_mano` guarda solo la data e l'ora, non se la borsa è aperta. I timer partono anche nelle feste, che cadono sempre fra lunedì e venerdì.
* Prova (B1): notte del 31 dicembre, borsa chiusa il 1° gennaio: alle 11:30 l'allarme dice «la notte del 2026-12-31 è ancora in mano» e resta fino a lunedì 4 alle 10:30. È tutto normale. Succede circa dieci volte l'anno: un allarme
  falso così abitua a non guardarlo. Le posizioni non corrono nessun rischio.
* Correzione minima: l'ultima seduta in cui si doveva uscire è oggi, se oggi è giorno di borsa e sono passate le 11:00, altrimenti `E.giorno_prima(oggi)`; allarme solo se `aperta["giorno"]` viene prima di quella seduta. Il giorno di borsa si
  riconosce con `E.giorni_borsa(oggi, oggi + 1)`. Test sul 1° gennaio e sul 4 gennaio alle 14:00. Meglio prima dell'accensione.

### Bassi nuovi
12. `decidi.py:63`: i dati pronti si scrivono direttamente nel file finale. Se il compito viene ucciso in quel momento resta un file a metà, alle 14:00 `prepara` dice «gia_fatto» e alle 15:45 l'entrata cade (B4; con allarme). Scrivere un file provvisorio e rinominarlo.
13. `avvia.py:200` e `esegui.py:317`: con il disco pieno l'uscita non parte (`disco.py`: 0 ordini, 50 titoli in mano; resta l'allarme di systemd). Per `esci` una scrittura fallita non dovrebbe fermare gli ordini: posizioni e ordini aperti si leggono da Alpaca. C'era già nella prima versione e non l'avevo segnalato.
14. `esegui.py:3-5` e `:379-405` (`misura`): l'uscita ora è alle 10:30, non «poco dopo l'apertura». Il confronto con le aste contiene quindi anche un'ora di movimento dei prezzi: `costo_pb` non è più il solo costo dell'ordine. Da scrivere, o da separare con il prezzo delle 10:30.
15. `avvia.py:101`: se l'entrata viene uccisa a metà, la pagina dice «niente in mano» con 20 titoli in mano (B3). L'allarme c'è.
16. `avvia.py:226-229`: se l'uscita viene uccisa dopo avere chiuso tutto, «partito e non finito» resta fino al giorno dopo (B2). Prudente, va bene così: basta saperlo.
17. Restano aperti, come scritto da voi, il Basso 7 (dividendi) e la pagina di istruzioni del Basso 9. Le istruzioni servono prima dell'accensione, almeno per il titolo sconosciuto dopo una fusione. Il Basso 10 vale ancora: `ENTRATA_MIN` non sotto 1,5.

### Invarianti modificati
* Ordine massimo da 1/48 a **1/25** della parte e somma da 1,02 a **1,1**: più larghi, ma ora contati sul prezzo più alto fra due fonti. La scelta resta a 1/50 per titolo.
* Entrate ferme sotto **8.000 $** (prima 3.000).
* Prima uscita alle **10:30** (prima 9:31): i corti restano aperti nella prima ora di borsa, senza stop.

### Decisioni per Alessio
1. Confermare il blocco delle entrate a −20% (è già nel codice, più prudente di prima) e l'assenza di uno stop per titolo, che con l'uscita alle 10:30 conta di più.
2. `stock/STATO.md:293` stima che sul demo la strategia **perda** fra 0,08% e 0,26% a notte per il costo degli ordini. A quel ritmo il blocco a −20% arriva dopo circa 85-280 notti. Da sapere prima di accendere.
3. Restano aperte la 2 (modello del 2027, dal 4 gennaio) e la 3 (titoli dopo una fusione) della prima revisione.

### Domande aperte
Le cinque della prima revisione restano aperte; la prima (`prova` con dati veri sulla macchina) va chiusa prima dell'accensione.
