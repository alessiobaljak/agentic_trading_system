# Revisione: secondo conto demo di Alpaca (20-vigilia, 50-VIX9D, 56-incertezza su SPY)
Data: 17 dicembre 2026. Area: azioni. Revisore: live-path-reviewer.

### Riepilogo e verdetto
**REQUEST CHANGES.** Il codice è prudente nel punto che conta di più: manda un solo tipo di ordine (SPY, a mercato, «day», quantità intera),
solo a `paper-api.alpaca.markets`, senza chiavi, con tre fermi indipendenti contro il doppio ordine e la quantità sempre calcolata contro la
posizione vera. Nessun Bloccante. Ci sono però quattro Alti, tutti da chiudere prima del primo giro vero e tutti piccoli da correggere:
1. l'orario si controlla prima di scaricare i dati e non si ricontrolla prima dell'ordine (un ordine può partire a borsa chiusa ed essere eseguito
   all'apertura del giorno dopo);
2. con un dato mancante l'ordine parte lo stesso (la strategia senza dato tiene il peso di prima) e il messaggio resta solo nelle note del giornale;
3. un giro interrotto dopo l'invio dell'ordine non lascia traccia dell'ordine né nello stato né nel giornale;
4. il programma non controlla di essere sul secondo conto e prende come proprie le quote di SPY che trova; con lo stato perso (copia nuova del
   repository) riparte da «primo giro» in silenzio.
Test: `python3 -m pytest stock/demo2 -q` → **22 passed in 0,82 s** (1.211 avvisi di deprecazione da `prova_056/prova.py:95`). Prova in sola
lettura: `python3 -m stock.demo2.esegui --prova` alle 14:32 di New York → pesi 0/0/0, quantità voluta 0, «lo rifiuterebbe: mancano 88,0 minuti»,
nessun file scritto (la cartella contiene solo i file del codice). Nessun ordine mandato dal revisore.

### Oggetto
* File nuovi (storia di git dell'area bloccata dalla regola dell'11 dicembre: commit non verificabile, letti i file di oggi):
  `stock/demo2/esegui.py` (542 righe), `stock/demo2/test_esegui.py` (258), `stock/demo2/README.md` (52), `stock/demo2/__init__.py`.
* Funzioni riusate senza modifiche: `stock/paper/aggiorna.py` (`linea_20` :458, `futuri` :156, `giorni_chiusi` :165, `_Periodo` :562, `_yahoo`
  :173, `_cboe` :203, `_fred_epu` :212, `FESTIVI` :95-98), `stock/ricerca/prova_050/prova.py` (`su_calendario` :54, `segnale` :86),
  `stock/ricerca/prova_056/prova.py` (`serie_e5` :55, `v5_vix` :75, `segnali` :91, `giorni_decisione` :120, `giorno_dati` :132, `eventi` :137).
* Invarianti nuovi: solo demo (`esegui.py:35-38`, `:68-72`, `:78-81`, `allow_redirects=False` :97, :101, :108, :117); un solo tipo di ordine
  (`:111-117`); finestra 5-30 minuti (`:40`, `:464`); tetto 110% del conto (`:41`, `:307-311`); niente leva (`:42`, `:302-305`); niente corti
  (`:312-313`, `:426-427`); un ordine al giorno (`:466`, `:470-474`, id `demo2-AAAA-MM-GG` `:460`).

### Checklist A–F (adattata al conto demo delle azioni)
**A. Limiti e interruttori**
* Limiti come costanti nel codice, non in configurazione né in variabili d'ambiente (`esegui.py:34-46`): OK.
* Parametri dalla dashboard o da Firebase: NON APPLICABILE (il programma non li legge).
* Interruttore per fermare gli ordini senza toccare il codice (come `FERMA` del primo demo, `strategia_vix.py:31`, `:147`): PROBLEMA, non c'è (Medio 5).
* Limiti fissi delle crypto (`bot/risk/hard_limits.py`): NON APPLICABILE (nessun file delle crypto toccato).

**B. Ordini**
* Quantità intera, nessun prezzo (a mercato), valore minimo non applicabile: OK (`:113`, `:115`, `:300`).
* Id del cliente per giorno e fermo sull'id già usato (`:460`, `:473-474`; Alpaca rifiuta un secondo ordine con lo stesso id): OK.
* Riduzioni: una vendita non supera la posizione letta (`:312-313`); la posizione però è arrotondata con `round` (`:428`) e riletta solo
  all'inizio: PROBLEMA Basso 8 (il conto ha la vendita allo scoperto abilitata, `stock/STATO.md:157`).
* Validità «day», mai «cls» (`:115`): OK, coerente con quanto visto sul demo (`stock/STATO.md:158`).
* Leva e margine: limitati nel codice al 99,5% del contante (`:302`), non impostati sul conto: OK nel codice; decisione 2 per il proprietario.
* Stop per posizione: NON APPLICABILE (strategie lungo o fuori su SPY; la protezione è il tetto e il contante).

**C. Stato e resilienza**
* Posizione e ordini aperti letti da Alpaca a ogni giro; la quantità si calcola sulla posizione vera, mai sullo stato (`:418-428`, `:456`, `:470`): OK.
* Orario: letto da Alpaca (`:412-416`) ma una volta sola, prima di scaricare i dati: PROBLEMA Alto 1.
* Decisioni solo su dati chiusi: OK per la 20 (solo date), la 50 (`:184`, `:187`, segnale del giorno prima) e la 56 (`:211`, `:221`, segnale
  con dati fino al giorno prima della decisione); dettagli sotto, in «Cosa regge».
* Dati mancanti: PROBLEMA Alto 2 (`:272-275`).
* Giro interrotto: PROBLEMA Alto 3 (`:505-528`) e Medio 4 (giornale riscritto senza file temporaneo, `:352-357`).
* Errori di Alpaca: ogni risposta diversa da 200/201 solleva (`:88-91`), nessun nuovo tentativo, niente ciclo infinito; l'attesa
  dell'esecuzione è limitata a 60 s (`:397-405`): OK.
* Firebase: NON APPLICABILE.

**D. Separazione fra demo e conto vero**
* `api.alpaca.markets` rifiutato; solo `https`, porta 443, host in elenco; nessun rimando seguito (`:68-72`, `:78-81`, test `test_esegui.py:72-90`): OK.
* Quale dei due conti demo: non controllato: PROBLEMA Alto 4.

**E. Segreti**
* Nessuna chiave nel codice, nessuna intestazione scritta (`:75-86`, test `test_esegui.py:250-258`); messaggi di errore con al massimo 200
  caratteri del corpo della risposta di Alpaca, che non contiene chiavi (`:90`): OK.
* Chiavi del secondo conto nei segreti dell'ambiente: da confermare con il proprietario che siano quelle del secondo conto (vedi Alto 4).

**F. Test**
* 22 test superati; coprono indirizzi, mercato chiuso, finestra, ordine aperto, prova senza file, idempotenza con stato perso, somma delle
  parti, limiti, posizione corta, le tre quote: OK.
* Non coprono: ordine sospeso risolto al giro dopo, esecuzione parziale, errore di rete dopo l'invio, dati mancanti, orologio che scade
  durante lo scarico, primo giro con quote già nel conto: PROBLEMA Medio 6.

### Problemi

**Alto 1 — L'orario si controlla prima di scaricare i dati, non prima dell'ordine.**
`esegui.py:412-416` legge l'orologio di Alpaca; poi `:450` scarica Yahoo, Cboe due volte, FRED con `curl` (fino a 180 s con 4 ripetizioni,
`aggiorna.py:217-218`) e di nuovo Yahoo; poi `:455`, `:470`, `:473` altre chiamate da 30 s ciascuna; solo a `:505` l'ordine. I controlli
`:462-465` usano ancora `minuti` e `is_open` dell'inizio. Scenario: giro lanciato alle 15:54 (dentro la finestra, 6 minuti), FRED lento e un
timeout di Yahoo: l'ordine parte alle 15:59 (meno di 5 minuti) o dopo le 16:00. Alpaca accetta un ordine «day» a borsa chiusa e lo mette in
coda per l'apertura del giorno dopo: il programma aspetta 60 s, lo registra come sospeso (`:518`) e il giorno dopo lo trova eseguito
all'apertura, con il prezzo dell'apertura. È proprio il caso «nessun ordine a mercato chiuso o fuori dalla finestra». Con il lancio alle
15:40 il margine è di circa 8 minuti contro 20, ma il codice permette il lancio fino alle 15:55.
Correzione: rileggere `/v2/clock` subito prima di `cliente.ordina` (dopo tutti gli scarichi) e rifare i due controlli (`is_open` e 5-30
minuti) con quei valori; se uno fallisce, nessun ordine e stato «nessun ordine: finestra scaduta durante lo scarico dei dati». Un test con un
orologio finto che risponde 15:50 alla prima lettura e 15:57 alla seconda.

**Alto 2 — Con un dato mancante l'ordine parte lo stesso, e il messaggio non si vede.**
`esegui.py:121-131` raccoglie gli errori delle fonti; `:253-270` trasforma ogni errore o dato mancante in `None`; `:272-275` sostituisce
`None` con il peso del giro prima, e il giro va avanti fino all'ordine (`:496-505`) senza alcun fermo in `blocchi` (`:461-474`). Il requisito
dato al revisore è «errori di rete o dati mancanti → nessun ordine e un messaggio chiaro, mai un ordine con dati vecchi o parziali». Scenario:
il Cboe non risponde il giorno in cui si entra nella finestra della 20; l'ordine compra per la 20 e la 50 resta dentro con il peso di ieri anche
se il segnale di ieri sera la voleva fuori; il giorno dopo, se il Cboe c'è, la 50 legge il segnale del giorno nuovo e quello mancato non si
esegue mai. Inoltre il messaggio va solo nelle note del giornale e di `STATO_DEMO2.md` (`:522`, `:528`): a schermo si stampa una sola riga
(`:529`) e nessun allarme.
Distinzione da mantenere: l'attesa normale della 56 (il dato FRED arriva di solito dopo la chiusura del venerdì, `:221-223`, `README.md:43-45`)
e la partenza della 50 non sono «dati mancanti» e non devono fermare le altre.
Correzione: aggiungere a `blocchi` ogni errore vero (una chiave in `dati["errori"]` che serve a una strategia, un'eccezione in `quota_*`, la
50 senza il segnale del giorno prima a 15:40) con il nome della fonte; stampare a schermo le note e i blocchi anche nel giro vero; se la
sessione principale preferisce l'ordine parziale (una strategia senza dati non ferma le altre), lo scriva come lettura nel README e lo faccia
approvare al proprietario, e il messaggio diventi comunque visibile. Test: `dati={"errori": {"VIX9D": "..."}}` → nessun POST.

**Alto 3 — Un giro interrotto dopo l'invio dell'ordine non lascia traccia dell'ordine.**
L'ordine parte a `:505`; lo stato si aggiorna in memoria a `:518-520` e si scrive solo a `:527`, dopo il giornale (`:523-526`). Se fra `:505` e
`:527` c'è un errore (timeout di 30 s in `aspetta`, `:398`/`:404`; una risposta 5xx di Alpaca; `completa_chiusure` con una riga strana;
macchina spenta), il programma esce con un errore e su disco restano lo stato e il giornale del giro prima: niente `giri[oggi]`, niente
`ordine_sospeso`, niente riga del giornale, parti non aggiornate, `pesi` e `decisioni_56` non salvati. Il doppio ordine resta impossibile
(l'id del cliente del giorno lo ferma, `:473`; il giorno dopo la quantità si ricalcola sulla posizione vera), ma: (a) il giornale non conterrà
mai quell'ordine né il suo prezzo, cioè la misura per cui il demo esiste; (b) al giro dopo le quote comprate ieri vengono pagate nelle parti al
prezzo di oggi (`:502`, `:327`), e il valore delle parti si separa da quello del conto; (c) le note del giorno spariscono.
Correzione: prima di `cliente.ordina` scrivere su disco (con `scrivi_stato`) un «ordine in volo» con id del cliente, quote volute, posizione
prima e lato; al giro dopo, se c'è, cercarlo con `ordine_per_id_cliente` e chiuderlo come oggi `ordine_sospeso` (`:437-448`), scrivendo
anche la riga del giornale mancante. Stessa protezione se l'invio stesso va in timeout (l'ordine può essere arrivato ad Alpaca). Test con una
sessione finta che solleva dopo il POST.

**Alto 4 — Nessun controllo di essere sul secondo conto; quote già presenti prese come proprie; stato perso senza allarme.**
Le chiavi le aggiunge il proxy dell'ambiente (`esegui.py:11-12`, `:75-86`); il primo e il secondo demo rispondono allo stesso indirizzo
`paper-api.alpaca.markets` (il primo ha 42 SPY della regola sul VIX, `stock/STATO.md:131-133`). Il programma legge `/v2/account` (`:417`) ma
non ne controlla l'identità, e al primo giro (`:431-434`) divide il valore del conto in tre parti «tutte in contanti» anche se nel conto ci
sono già quote di SPY (`:425`). Scenario A: i segreti dell'ambiente vengono cambiati con quelli del primo conto, o il programma viene messo
sulla macchina con le chiavi del primo demo (il README a `:52` lascia aperta l'idea di un servizio sulla macchina): al primo giro le 42 quote
della regola sul VIX diventano «posizione prima», e con pesi a zero il programma le vende (`:312-313`); le due strategie si annullano a vicenda
e i due giornali diventano falsi. Scenario B: il programma gira in una copia nuova del repository a ogni lancio (come le routine dell'ambiente
cloud) e `stato.json`/`giornale.csv` (`:55-57`, nella cartella del codice) non vengono salvati: ogni giorno è un «primo giro», le parti si
rifanno a terzi uguali, `decisioni_56` si perde, il giornale riparte vuoto; l'unico avviso è una nota (`:434`).
Correzione: (1) al primo giro rifiutare se c'è già SPY in posizione o un ordine aperto, salvo una conferma scritta; (2) salvare in
`stato.json` un'impronta dell'identità del conto (per esempio i primi caratteri di un hash di `account_number`, non il numero in chiaro: il
repository è pubblico) e rifiutare ogni giro in cui non coincide; (3) se `stato.json` manca ma il giornale ha righe, o se Alpaca ha ordini
`demo2-*` passati, rifiutare invece di ripartire da «primo giro»; (4) decidere dove vivono stato e giornale prima di automatizzare il lancio
(salvati nel repository a ogni giro, o una cartella stabile).

**Medio 1 — La 56 si esegue in ritardo rispetto alla prova; la prova stessa può contare su un dato non ancora pubblicato.**
`esegui.py:219-223` aspetta il dato fino al giovedì; FRED lo pubblica di solito dopo la chiusura del venerdì (`README.md:43-45`,
`stock/STATO.md:146` «~2 giorni di ritardo»), quindi l'ordine parte lunedì o martedì. È onesto (nessuno sguardo nel futuro nel demo), ma il
demo non misura la strategia provata: misura una versione con 1-2 giorni di ritardo. Il paper (`aggiorna.py:597-601`) scrive invece la
decisione del venerdì a posteriori. Se la prova 56 suppone di conoscere alla chiusura del venerdì il dato del giovedì che si pubblica dopo,
il suo risultato contiene un'informazione che in tempo reale non c'era: è materia del revisore delle prove (domanda aperta 1).

**Medio 2 — Giorni di chiusura anticipata.** Il 24/12/2026 e il 26/11/2027 la borsa chiude alle 13:00. Con il lancio alle 15:40 (`:4`,
`README.md:7`) il giro trova la borsa chiusa (`:462-463`) e non fa niente; il 26/11/2027 è un venerdì, giorno di decisione della 56, e i
cambi della 20 e della 50 di quei giorni slittano di un giorno. Correzione: il lancio automatico deve partire da `next_close` di Alpaca (per
esempio 20 minuti prima), non da un'ora fissa; oppure un elenco delle chiusure anticipate accanto a `FESTIVI`.

**Medio 3 — Prezzo di riferimento senza controllo dell'età.** `:106-109` usa l'ultimo scambio di SPY sul circuito IEX senza guardare il
campo dell'ora. Se il dato fosse vecchio (guasto del circuito), quantità e tetto si calcolano su un prezzo sbagliato; il danno è limitato dal
99,5% del contante, ma il giornale scriverebbe un prezzo di riferimento falso. Correzione: rifiutare se l'ora dello scambio è più vecchia di
qualche minuto o non è di oggi.

**Medio 4 — Il giornale si riscrive per intero senza file temporaneo.** `:352-357` apre `giornale.csv` in scrittura e lo riempie da capo: un
giro interrotto a metà scrittura lascia il giornale tagliato e la storia persa. `scrivi_stato` (`:339-342`) usa invece file temporaneo e
`replace`. Correzione: stesso schema per il giornale (o scrittura in coda).

**Medio 5 — Nessun interruttore.** Il primo demo ha il file `FERMA` letto prima di ogni ordine (`stock/revisioni/2026-12-13-servizio-v2.md`);
qui per fermare gli ordini bisogna togliere il lancio o cambiare il codice. Correzione: un file di fermo (in una cartella leggibile, vedi
`KNOWN_PITFALLS.md` punto 10) letto subito prima di `cliente.ordina`; illeggibile = fermo.

**Medio 6 — Test mancanti sui casi difficili.** Mancano test per: ordine sospeso risolto al giro dopo (`:437-448`), esecuzione parziale
(`:512-516`), errore dopo l'invio (Alto 3), dati mancanti (Alto 2), orologio riletto (Alto 1), primo giro con quote nel conto (Alto 4). La
sessione finta esegue sempre tutto e subito (`test_esegui.py:57-65`).

**Basso 7 — Avvisi di deprecazione.** 1.211 avvisi da `prova_056/prova.py:95` («will raise an error in the future»): con un numpy più nuovo
`quota_56` solleverebbe sempre, e oggi l'errore diventerebbe in silenzio «peso di prima» (`:267-268`, `:272-275`). Va insieme all'Alto 2.

**Basso 8 — Posizione arrotondata e letta solo all'inizio.** `:428` usa `round`: con una posizione frazionaria (per esempio 10,6 da un ordine a
mano) la vendita totale chiederebbe 11 quote. Il conto ha la vendita allo scoperto abilitata (`stock/STATO.md:157`): una vendita oltre la
posizione, o una vendita della posizione letta all'inizio dopo una vendita a mano nel frattempo, può aprire un corto. Correzione: rifiutare
posizioni non intere; rileggere la posizione insieme all'orologio prima dell'ordine; decisione 1 per il proprietario.

**Basso 9 — Somma delle parti a zero con posizione vera positiva.** `:321-328`: se un'uscita totale viene eseguita in parte, le parti segnano
zero quote e incassano al prezzo di oggi quote non vendute; al giro dopo si vendono a un altro prezzo. La quantità resta giusta (si calcola
sulla posizione vera); solo la contabilità delle parti si sposta di poco. Segnalato nella nota (`:324`).

**Basso 10 — Controllo dei segreti nei test limitato.** `test_esegui.py:250-258` cerca solo chiavi che iniziano con PK, AK, CK e il nome
dell'intestazione del segreto; non guarda `giornale.csv` e `STATO_DEMO2.md` scritti dal giro vero. Oggi non contengono nulla di sensibile.

### Cosa regge
* **Solo il conto demo.** Un solo indirizzo per gli ordini (`:35`, `:79-86`), elenco chiuso di due host, `https` e porta 443 obbligatori,
  `api.alpaca.markets` vietato in due modi, nessun rimando seguito in nessuna chiamata (`:97`, `:101`, `:108`, `:117`); percorsi solo `/v2/`
  (`:94-95`). I test provano cinque indirizzi sbagliati e che ogni chiamata del giro va ai due host (`test_esegui.py:72-97`).
* **Nessuna chiave.** Nessuna intestazione nel codice, nessuna variabile d'ambiente letta; le chiavi restano nel proxy.
* **Un ordine al giorno, tre fermi indipendenti.** Giro già fatto nello stato (`:466`), ordini aperti su SPY (`:470-472`), id del cliente del
  giorno già usato su Alpaca (`:473-474`); il test toglie lo stato e il terzo fermo regge (`test_esegui.py:146-152`). Due giri lanciati insieme
  mandano lo stesso id, e Alpaca rifiuta il secondo.
* **Quantità sempre contro la posizione vera.** `piano` (`:291-314`) parte da `pos_prima` letta da Alpaca, quindi un'esecuzione parziale o
  un ordine perso non si raddoppiano mai al giro dopo: si chiede solo la differenza.
* **Niente corti, niente leva, tetto.** Quantità finale fra 0 e la posizione più il 99,5% del contante (`:302-305`), vendita mai oltre la
  posizione letta (`:312-313`), valore dell'ordine al massimo il 110% del conto (`:307-311`), posizione corta = fermo (`:426-427`); provati
  con numeri (`test_esegui.py:167-197`).
* **Somma delle tre parti.** Le quote volute sono peso × valore della parte / prezzo (`:298`), sommate e arrotondate per difetto (`:300`); dopo
  l'ordine le parti si scalano sulla posizione vera (`:317-329`) e il totale delle parti resta uguale al conto (`test_esegui.py:155-164`).
  Con parti già investite le quote volute restano quasi ferme da un giorno all'altro (il residuo in contanti è meno di una quota), quindi
  niente ordini di ribilancio ogni giorno (l'errore del punto 11 di `KNOWN_PITFALLS.md` non c'è).
* **Nessuno sguardo nel futuro.** La 20 dipende solo dalle date (prezzi tutti a 1, `:169-170`), con le finestre del paper e il calendario
  pubblicato; entrata ≤ oggi < uscita riproduce «compra alla chiusura dell'entrata, vende alla chiusura dell'uscita» anche quando un'uscita è
  l'entrata dopo (`test_esegui.py:206-215`). La 50 usa solo giorni di borsa prima di oggi (`:153`), solo valori del Cboe di giorni chiusi
  (`:184`), cancella i segnali dopo l'ultimo dato comune (`:187`) e prende il segnale di ieri per l'ordine di oggi, come la prova
  (`aggiorna.py:490-491`); senza il dato di ieri non inventa niente (`:193-194`). La 56 usa il VIX solo prima di oggi (`:211`), l'indice
  fino al giorno prima della decisione (`:219-221`), funzioni di media che guardano solo indietro (`prova_056/prova.py:55-60`, `:75-78`,
  `:91-97`); una decisione presa non cambia più (`:217-218`).
* **Prova davvero senza effetti.** In `--prova` nessun POST e nessun file (`:483-493`, test `:132-136`); verificato a mano oggi.
* **Errori di Alpaca fermano tutto.** Ogni risposta non 200/201 solleva prima dell'ordine; nessun tentativo ripetuto di un ordine.

### Invarianti modificati
Nessuno di quelli esistenti (il primo demo, `stock/servizio/`, non è toccato; nessun file delle crypto toccato). Invarianti nuovi elencati
in «Oggetto».

### Decisioni per il proprietario
1. Spegnere la vendita allo scoperto sul secondo conto demo (impostazione del conto Alpaca): «niente corti» diventa garantito anche da
   Alpaca, non solo dal codice.
2. Portare il moltiplicatore di margine del secondo conto a 1 (impostazione del conto Alpaca): «niente leva» garantito anche da Alpaca.
3. Confermare che le chiavi nei segreti dell'ambiente sono quelle del secondo conto e non del primo (Alto 4).
4. Dove gira il programma e dove vivono stato e giornale (copia nuova a ogni lancio o macchina con cartella stabile), prima del lancio
   automatico.
5. La lettura della 56 eseguita lunedì o martedì invece che venerdì: va bene come misura «vera», sapendo che il demo non replica la prova?

### Domande aperte
1. (Per il revisore delle prove) La prova 56 decide alla chiusura del venerdì con l'indice FRED fino al giovedì: quel dato era davvero
   pubblicato prima della chiusura del venerdì nel 2016-2026? Se no, il risultato della prova conta su un dato non ancora disponibile, e il
   ritardo di 1-2 giorni del demo va provato sul passato.
2. In caso di dato mancante si vuole «nessun ordine per nessuna strategia» (requisito del brief) o «la strategia senza dato tiene il peso di
   prima, le altre vanno avanti» (lettura del codice)? Il codice oggi fa la seconda senza dirlo a schermo.
3. A che ora parte il lancio automatico e chi lo fa partire? Il controllo 5-30 minuti è giusto solo se il lancio parte da `next_close`.

---

## Seconda revisione (17 dicembre 2026, sera): correzioni degli Alti e `giro.sh`

### Riepilogo e verdetto
**REQUEST CHANGES, solo per `stock/demo2/giro.sh`.** Le correzioni in `esegui.py` chiudono i quattro Alti della prima revisione e reggono.
Lo script del giro viola due delle richieste date: usa il rebase fra un tentativo e l'altro (la regola del repository è fetch e merge) e non
ha un trailer fisso (copia quello dell'ultimo commit e, se manca, mette una riserva senza la riga `Claude-Session`). Test:
`python3 -m pytest stock/demo2 -q` → **36 passed in 0,93 s** (1.233 avvisi di deprecazione, come prima). Prova in sola lettura alle 14:43 di
New York: pesi 0/0/0, nessun ordine («mancano 76,4 minuti»), uscita 0, nessun file scritto. `bash -n giro.sh`: sintassi giusta. Lo script non è
stato eseguito (farebbe commit e push). Nessun ordine mandato.

### Alti della prima revisione: chiusi
* **Alto 1 chiuso.** Prima dell'ordine si rileggono orologio, giorno di borsa, posizione e interruttore (`esegui.py:585-596`); dopo la
  rilettura c'è solo la scrittura dello stato e l'invio (`:605-609`). Test `test_esegui.py:273-283`.
* **Alto 2 chiuso** con la decisione della sessione principale: ogni errore vero blocca l'ordine (`:249-291` restituisce gli errori,
  `:550` li mette fra i blocchi): fonte non arrivata, calcolo fallito, la 50 senza il segnale di ieri. L'attesa normale del FRED per la 56
  non blocca (`:291`). Note e blocchi stampati a schermo anche nel giro vero (`:632-633`). Test `:285-297`.
* **Alto 3 chiuso.** Lo stato con l'«ordine in volo» si scrive su disco prima dell'invio (`:607-609`); al giro dopo si riconcilia con l'id del
  cliente (`:518-538`): ordine non arrivato vuol dire che lo stesso giorno si può ancora ordinare, ordine chiuso vuol dire parti aggiornate al
  prezzo eseguito e riga del giornale completata (`_metti_riga` `:461-467`). Giornale con file temporaneo (`:366-374`). Test `:299-326`.
* **Alto 4 chiuso.** Impronta del numero di conto (sha256, 16 caratteri, mai il numero in chiaro, `:427-429`) salvata al primo giro e
  controllata a ogni giro (`:493-499`). Il primo giro si rifiuta in quattro casi: SPY già nel conto, ordini aperti, giornale senza stato,
  ordini `demo2-*` passati (`:500-510`). Un rifiuto esce con codice 2 e un messaggio (`:640-645`). Test `:328-379`.
* Chiusi anche: Medio 3 (prezzo più vecchio di 10 minuti blocca, `:554-555`), Medio 4 (giornale), Medio 5 (interruttore `stock/demo2/FERMO`,
  letto due volte, `:551`, `:593`), Medio 6 (test), Basso 8 (posizione non intera rifiutata, `:486-487`; posizione riletta, `:591`).
  Medio 2 (chiusure anticipate): nel giorno corto il giro delle 15:40 trova la borsa chiusa e salta; ora è scritto (`:438`), ma resta un
  giorno di ritardo.

### Problemi nuovi
**Alto R1: rebase fra i tentativi di push (`giro.sh:47`).** `git fetch origin "$RAMO" && git rebase "origin/$RAMO"` riscrive i commit
locali non ancora spinti. In una copia nuova c'è solo il commit dello stato, quindi oggi nessun commit di altri si perde. Però se nella copia ci
fossero commit locali di un'altra sessione, o un commit di merge creato dal passo 1 (`:18`), il rebase li riscriverebbe e appiattirebbe il
merge. È contro la regola del repository (fetch e merge). Correzione: `git fetch origin "$RAMO" && git merge --no-edit "origin/$RAMO" ||
{ git merge --abort 2>/dev/null; ...; exit 1; }`, e nel test di `giro.sh` controllare che il testo non contenga `rebase`.

**Alto R2: trailer non fisso (`giro.sh:9`, `:37-38`).** Il trailer si copia dall'ultimo commit
(`git log -1 --format='%(trailers:only,unfold)'`). Quel commit può essere del proprietario (senza trailer), di un'altra sessione (con un
`Claude-Session` diverso) o un merge, e la copia prende anche trailer di altro tipo. La riserva (`:9`) ha solo `Co-Authored-By`, senza
`Claude-Session`. Ogni giorno partirebbe in automatico un commit con la firma sbagliata. Correzione: due righe fisse nel messaggio,
`Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` e `Claude-Session: https://claude.ai/code/session_01RPSK4moBBmrFiANN18oZ7F`,
senza leggere `git log`. Il test di `giro.sh` deve controllare le due righe esatte. Va corretta anche la frase del README «con il trailer
dell'ultimo commit» (`README.md:41`).

**Medio R3: push fallito dopo un ordine.** Se i quattro push falliscono (`giro.sh:43-52`), la copia sparisce con lo stato di oggi. Il giorno
dopo `stato.json` è quello di ieri, senza «ordine in volo» e senza il giro di oggi. I controlli di `:500-510` guardano solo il primo giro,
quindi l'ordine di oggi su Alpaca (`demo2-<oggi>`) non viene riconciliato. La quantità resta giusta perché si calcola sulla posizione vera,
ma giornale e parti restano senza quell'ordine. Correzione: a ogni giro, non solo al primo, rifiutare (o riconciliare) se Alpaca ha un ordine
`demo2-*` eseguito che non compare in `giri`. Non ferma il commit.

**Basso R4.** L'impronta è un hash corto di un numero corto: chi vuole può risalire al numero. Il numero di un conto demo è poco sensibile,
quindi va bene così.

### Cosa regge in `giro.sh`
* Aggiunge e committa solo i tre file dello stato, per nome (`:8`, `:30`, `:39`, commit con elenco dei file). Mai `git add -A` o `.`
  (verificato anche dal test `test_esegui.py:391-397`).
* Nessun push forzato: nessun `--force`, `-f` o `+HEAD` (`:44`).
* Se fetch, checkout o merge falliscono prima del giro, il giro non parte (`:14-18`): un giro non usa mai uno stato vecchio. Se il giro
  fallisce, lo stato si salva comunque (`:22-23`), quindi un «ordine in volo» arriva al branch.
* L'interruttore `stock/demo2/FERMO` si accende con un commit sul branch e il passo 1 lo porta nella copia prima del giro.

### Domande aperte
1. `RAMO="claude/brave-albattani-1b12fv"` è il branch giusto? `CLAUDE.md` dice che si lavora sul branch di default. Qui `origin/HEAD` non è
   impostato e l'unico branch remoto visibile è quello, quindi non si verifica. Se la routine clona il branch di default, l'interruttore
   `FERMO` e lo stato vanno messi su `RAMO`, non sul default.
2. Chi imposta nome e indirizzo dell'autore del commit nella routine? Senza, `git commit` fallisce e il giro resta senza stato salvato (lo
   script esce con 1).

---

## Terza revisione (17 dicembre 2026, sera): `giro.sh` dopo R1 e R2

**APPROVE.** Ricontrollati solo `stock/demo2/giro.sh`, il test `test_giro_sh_merge_e_trailer_fisso` (`test_esegui.py:400-406`) e la sezione
«Dove gira» del README (`README.md:38-44`). `python3 -m pytest stock/demo2 -q` → **37 passed**; `bash -n giro.sh` → sintassi giusta. Lo script
non è stato eseguito e non è partito nessun ordine.
* **R1 chiuso.** Fra i tentativi di push ora ci sono fetch e merge, con `merge --abort` e uscita se il merge fallisce (`giro.sh:52`). Nessun
  rebase in tutto il file (il test lo controlla). Un merge non riscrive i commit di altri; un conflitto sui file dello stato ferma lo script
  senza push.
* **R2 chiuso.** Il trailer è fisso, due righe esatte (`giro.sh:9-10`), messo nell'ultimo paragrafo del messaggio (`:40-42`). Lo script non
  legge più `git log` (il test lo controlla).
* L'autore del commit si imposta solo se manca: «Claude», noreply@anthropic.com (`:14-15`), mai l'indirizzo del proprietario. Va bene.
* Restano veri: solo i tre file dello stato aggiunti e committati per nome (`:8`, `:35`, `:43`); nessun push forzato (`:47`); niente giro se
  fetch o merge iniziali falliscono (`:18-22`).
* Domande chiuse: il branch `claude/brave-albattani-1b12fv` è quello di default. Lo dice la sessione principale, che l'ha verificato con
  l'API di GitHub; non l'ho verificato io. L'autore lo imposta lo script.
* Medio R3 (push fallito dopo un ordine) va nel backlog, come deciso dalla sessione principale.
