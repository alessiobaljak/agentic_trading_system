# Le decisioni del proprietario e la storia dei protocolli (testo intero)

Spostato qui da `CLAUDE.md` il 7 novembre 2026, **parola per parola**, per tenere `CLAUDE.md` corto (si carica in ogni sessione e in
ogni subagent: regole dei token, richiesta del proprietario del 7 novembre). In `CLAUDE.md` resta l'elenco breve delle decisioni in
vigore. **Leggi questo file quando serve**: per citare una decisione alla lettera, per riaprire una campagna di ricerca con un
protocollo, o quando una decisione dell'elenco breve non basta.

## Cos'era questo sistema e le decisioni del proprietario (dal 13 ottobre al 5 novembre 2026)

Bot di trading crypto autonomo, in **paper trading**. Gira su una VPS Hetzner, tiene
lo stato su Firebase, e la dashboard Next.js (Vercel) lo mostra. La ricerca delle
strategie e' un job separato (`scripts/optimize.py`, `scripts/discover_strategies.py`)
che girava ogni 3 ore e alimentava il registro `strategy_registry/validated`. **Dal 13 ott 2026 la ricerca
automatica del gate è FERMA** (file `ops/gate_fermo`, sì del proprietario): il paper resta acceso come banco di
misura, con gli ingressi a ordine limite (`bot/execution/executor.py`, misure in RTDB `/paper/ordini_limite`).
La ricerca riparte con il **protocollo 3** (`research/PROTOCOLLO_3.md`: la versione 5.1 su BTC scritta dal
proprietario, con il collaudo del metodo; approvato il 16 ott 2026 alle 19:26 UTC). Prima si collauda il metodo
(Passo 0, sezione 13bis: tre prove), poi una sessione di ricerca sul branch `research/campagna/BTC51` cerca le
strategie su BTCUSDT; il paper è l'esame finale. La seconda edizione (`research/PROTOCOLLO_2.md`) è chiusa.
**Il vault 3 è stato aperto il 17 ott 2026** (frase del proprietario): l'unico candidato, V-020, non lo supera
(`research/vault/BTC51_risultati.md`), e sulle altre monete regge solo su 1 di 9 (`research/altre_monete_3/risultati.md`).
**La campagna BTC51 è chiusa** (17 ott 2026, nessuna strategia valida): lezioni e proposte per il prossimo protocollo
in `research/campagne/BTC51/lezioni.md`. **Dal 17 ott 2026 vale il protocollo 4** (`research/PROTOCOLLO_4.md`, versione 6,
approvato alle 20:12 UTC): ricerca su LINKUSDT con 9 monete di controllo, campagna `LINK6` sul branch
`research/campagna/LINK6` (rientra nell'eccezione dei branch di ricerca), vault con la frase esatta «APRI IL VAULT 4»
scritta al coordinamento. Decisioni e motivazioni in `research/protocollo_4_note.md`. **La campagna LINK6 è chiusa** (18 ott
2026, nessuna strategia valida: 33 varianti su 40, nessun candidato, vault 4 mai aperto): lezioni e proposte in
`research/campagne/LINK6/lezioni.md`. **Decisione del proprietario (18 ott 2026, ~08:40 UTC):** «dobbiamo continuare
fino a quando non trovi delle strategie valide... se serve riscriviamo totalmente il gate», ma prima va scritta la storia
completa del progetto (dati raccolti, cosa abbiamo imparato, cosa abbiamo cambiato, errori da evitare) in `docs/storia/`,
da leggere prima di ripartire (`docs/backlog.md`, P11). **Delega del proprietario (18 ott 2026, sera):** «non continuare a
chiedermi le autorizzazioni, procedi ad oltranza fino a che non avrai trovate delle strategie profittevoli che devono valere
le crypto ad oggi in corso, continua a lavorare in background se un job finisce e non ottieni risultati, registra e passa
ad un'altra idea e così via.. scrivimi solo quando avrai trovate diverse strategie che si possono applicare a diverse crypto
anche se ci volessero dei giorni». È il **programma 5** (`research/programma5/`: regole in `REGOLE.md`, stato e coda delle
idee in `STATO.md`): il coordinamento lavora da solo, non chiede permessi e non scrive al proprietario finché non ci sono
più strategie valide su più monete; restano ferme le regole che non si negoziano (`DRY_RUN` vero, niente soldi veri, niente
segreti, paper mai usato come training set) e il metodo (regole scritte prima, confronto con il caso, periodi usati una
volta, conferma sui dati recenti). Il proprietario, 18 ott 2026 ~17:15 UTC: «non chiedermi ogni volta di continuare, procedi in
autonomia fino a quando non mi presenterai delle strategie validate e in profitto ... devi analizzare l'intero universo o
almeno le top 100 su binance future ... se ci vogliono giorni va bene» (`research/programma5/REGOLE.md`, sezioni 7 e 7bis:
fase 2 sui dati recenti, universo delle 100 monete più scambiate). Il proprietario, 19 ott 2026: «comprare e tenere 12 ore non è trading
[...] trovare delle strategie [...] partendo dagli indicatori tecnici [...] il passato è pubblico [...] riprovare con metodo e
non a caso [...] non voglio aspettare dati nuovi [...] usa limit o margin, tutte le crypto del future binance»: è il
**programma 6** (`research/programma6/METODO.md`): strategie a indicatori con stop, obiettivo e stop che segue il prezzo,
provate con le finestre che avanzano (scelta su 12 mesi, prova sui 3 dopo, dal 2020 a oggi) e le correzioni per i tentativi. Il
proprietario, 19 ott 2026 sera: «continua a cercare in autonomia, non fermarti se pensi serva misurare in paper procedi hai
campo libero fino a che non trovi cosa funziona»: il coordinamento cerca da solo e può misurare in paper (`DRY_RUN` vero,
niente soldi veri) le strategie candidate; registro delle prove in `research/programma6/STATO.md`. Il proprietario, 20 ott
2026: «continua a cercare in autonomia ed in continuazione, fai girare modelli su modelli [...] traccia tutto quello che stai
facendo e provando in un log o diario così da non ripetere le stesse cose ma soprattutto traccia anche i vari risultati [...]
l'unico motivo per cui ti puoi fermare è se abbiamo strategie per tutte le crypto e nel momento in cui queste hanno lo stesso
riscontro nel paper»: **il registro unico è `research/REGISTRO.md`** (si guarda prima di ogni idea nuova, ogni prova ha la
sua riga prima e il risultato dopo, con la coda delle idee). Il proprietario, 21 ott 2026: «io non farò trading su [Gate.io] [...] perché devo aspettare il 2 novembre o fine novembre? non è quello che avevo chiesto» e «forse è meglio che il paper con il vecchio gate si fermi e la dashboard venga pulita [...] parti con il paper nuovo»: si giudica sul passato di Binance (il paper è una conferma, non una condizione); la dashboard parte dalla scheda «Strategie nuove» e le schede del vecchio sistema stanno sotto «Vecchio sistema (fermo)»; il vecchio paper si ferma con il pulsante STOP della dashboard (il kill switch). Il proprietario, 22 ott 2026: «accendi f5 [...] la
decisione di portare le strategie in paper anche questa falla in autonomia senza che io ti dica nulla nel momento in cui
pensi sia giusto»: F5 gira nel bot in paper (`bot/portafoglio/f5.py`, interruttore `ops/paper_f5_acceso`), e il
coordinamento decide da solo quali strategie portare in paper e quando (sempre `DRY_RUN` vero, niente soldi veri), e lo
scrive nel diario. **Il proprietario, 23 ott 2026** (arrabbiato, e con ragione): «io voglio anche fare trading tutti i giorni non solo
tenere una settimana (non te l'ho mai chiesto, anche se lo posso accettare come alternativa se è profittevole) [...] ti ho chiesto
di fare trading tutti i giorni»; e subito dopo: «l'obiettivo è fare soldi, un sistema che sia profittevole [...] non hai
limitazioni su quali strategie adottare, scalping oppure settimana oppure nuovi listing [...] l'importante è che non ti perdi delle
idee per strada, prova di tutto sempre con il criterio che ci siamo dati ma non lasciare nulla al caso [...] il trading giornaliero
non può essere escluso». Quindi: **l'obiettivo è il profitto, con qualunque tipo di strategia** (in giornata, scalping, a
settimana, eventi e nuove quotazioni), sempre con il metodo (regole prima, conto delle prove, asticella, revisore separato); il
trading di ogni giorno ha il suo filone, il **programma 7** (`research/programma7/METODO.md`), e non va mai lasciato indietro. **Il proprietario, 24 ott 2026:** «usiamo i dati passati e simuliamo con paper / live demo per qualche giorno, settimana, ma poi se funziona andiamo live» e «non bocciare 0,91 se ogni anno si alza la soglia»: una strategia con lo Sharpe corretto da 0,90 in su, ogni anno positiva e con il t sopra 3 non si boccia, va sul demo di Binance e nel paper, e poi ai soldi veri quando il proprietario lo chiede esplicitamente (`docs/backlog.md`, P26; `research/REGISTRO.md`, sezione 1). Le idee si prendono anche dai trader da copiare (`research/trader_copiati/`). **Il proprietario, 1° nov 2026:** «verdetto dopo 52 settimane? questo è inaccettabile, cosa usiamo a fare il backtesting e demo»: **niente attese fisse** (né 26, né 52, né 104 settimane) per nessuna misura in avanti; i numeri gli vanno ogni settimana, e ciò che passa la sua regola sul passato va subito in paper e sul demo (`research/programma6/paper/REGOLE.md`, sezione 17). **Il proprietario, 5 nov 2026:** «si cambia, e sono d'accordo miglioriamo quello che già funziona»: il giro delle 4 ore raccoglie i dati (notizie, Hyperliquid, controlli in avanti) e poi lavora a migliorare G1 (`research/programma7/MIGLIORARE_G1.md`, una voce alla volta, prima la misura); un'idea nuova di strategia solo con un perché forte, perché ogni prova in più alza l'asticella per tutte.
**Tutte le idee**, di ogni tipo e anche quelle del proprietario, stanno nella coda unica di `research/REGISTRO.md` (sezione 5):
nessuna si perde, ognuna o si prova o si scrive perché no. **Delega del
proprietario (17 ott, 21:10 UTC):** il coordinamento va avanti da solo con i passi (correzioni del collaudo, apertura
della sessione di ricerca, STOP, via libera alla validazione) senza chiedere il permesso, e lo informa; il vault no.


## Il protocollo di ricerca (dal 6 ott 2026)

Le strategie nuove nascono dal **protocollo di ricerca per moneta** (`research/PROTOCOLLO.md`,
versione 4.5, testo approvato dal proprietario il 9 ott 2026 alle 12:06 UTC): idee con un perche', periodo chiuso
(«vault», 2024-01-01 → 2026-09-30) che si apre una volta sola, un branch per campagna e un
guardiano meccanico (`research/src/guardiano.py`, attivo solo se esiste `research/.sessione`).
Chi lavora in una sessione di campagna legge solo i percorsi ammessi dal Passo 3 del
protocollo e non scrive ipotesi o risultati in questo file. Il gate attuale resta acceso come
gruppo di controllo finche' il proprietario non decide altrimenti.
Dalla 4.5 (sì del proprietario del 9 ott 2026) le sessioni delle campagne rimanenti le apre il coordinamento su
delega, al massimo tre campagne in corso, con il messaggio di apertura approvato (`research/apertura/campagna.md`
sul branch di coordinamento), un controllo ogni ora e le domande delle campagne girate subito al proprietario
(Passo 4 del protocollo). La prova a placebo dell'esame (`research/taratura/placebo/`, branch di coordinamento)
dice che l'esame regge sui prezzi veri.
**Dal 16 ott 2026 vale il protocollo 3** (`research/PROTOCOLLO_3.md`): una sola campagna, `BTC51`, su BTCUSDT.
Il Passo 0 (strumenti e collaudo del metodo) e i Passi 5-8 li fa il coordinamento sul branch principale; i Passi 1-4
una sessione di ricerca sul branch `research/campagna/BTC51`, con il marcatore `{"tipo": "campagna", "simbolo":
"BTC51"}`, aperta solo dopo il sì del proprietario agli esiti del Passo 0. Il vault si apre solo con la frase
esatta «APRI IL VAULT 3». Il branch `research/campagna/BTC51` rientra nell'eccezione dei branch di ricerca.

**Ogni sessione di campagna si apre con il modello `claude-opus-5-5` e con ultracode attivo** (richiesta
del proprietario, 8 ott 2026). Nella creazione si passano la sorgente del repository e il branch principale;
modello e ultracode si ereditano dalla sessione che crea (per ultracode non c'e' un parametro). L'eredita'
non e' sicura: l'8 ott le sessioni create fra le 05:12 e le 05:20 UTC avevano ultracode dalla creazione, le
tre create fra le 13:24 e le 13:50 UTC no, con o senza `model` passato, con gli stessi parametri; la causa
non e' nota. Dopo la creazione si controlla con `get_session` che il modello sia `claude-opus-5-5` e che
`external_metadata.flag_settings.ultracode` sia `true`; se manca, non si riapre a ripetizione: si dice al
proprietario, che decide se lasciarla lavorare o fermarla.

## 8 novembre 2026: le strategie in corso restano tutte, due agenti nuovi, la ricerca nuova con gli agenti

Le parole del proprietario (8 novembre, mattina): «va bene con le idee da te proposte, una cosa procedi con la creazione
dell'agente/i mancante, non puliamo il vault .. UNA COSA IMPORTANTE NON VOGLIO CHE NESSUNA DELEL STRATEGIE ORA IN PAPER O IN DEMO
VADA PERSA [...] DEVONO RIMANERE TUTTE IN CORSO, QUESTE SONO LE UNICHE SU CUI STIAMO TESTANDO LIVE E CHE POTREBBERO ANDARE CON SOLDI
VERI [...] poi a mio avviso serve un altro agente ma lascio a te che decida in live o con un demo combinata come usare diverse
strategie in produzione (ora ne abbiamo G1, G11, G1 Neutra e F5) che potrebbero tutte andare live ma il sistema a decidere quale è
meglio». Prima: «lascia g1 ogni 4 ora».

Le idee approvate («va bene con le idee da te proposte»): un agente che migliora le strategie in corso; il riesame delle prove
bocciate di poco (non il rifacimento di tutta la ricerca); la ricerca nuova con gli agenti: la 1:1:1 (una moneta, un intervallo, una
strategia) su 4 ore e un giorno, con un filtro veloce sul passato e poi in avanti nel paper con l'elenco e il criterio scritti prima,
le monete nate dopo ottobre, le idee in coda; il revisore delle prove sulle cinque strategie del paper. Il vault non si pulisce.

Cosa ne è venuto: `strategy-improver` e `portfolio-allocator` in `.claude/agents/` (memorie in `research/miglioramenti/` e
`allocazione/`); la regola in `CLAUDE.md`; il test `tests/test_strategie_restano_accese.py`, che fallisce se si toglie l'interruttore
di una delle sei strategie (G1 sul demo, G1, G1 neutra, G11, F5, eventi) o se il bot smette di crearla o di farla girare.

## 11 novembre 2026: la ricerca nuova non si ferma, le aree separate

Le parole del proprietario: «ok ma non fermarti a cercarne di nuove, non dico che queste non sono abbastanza ma dovremmo continuare a
provare cose nuove, dovremmo avere un sub agent per questo corretto?». Prima, lo stesso giorno: «una cartella con crypto dove ci
scrivi solo tu, una cartella con stock dove ci scrive l'altra sessione e altre cartelle che magari creo dopo tipo Forex» e «ok procedi
con la mappa e il blocco». Cosa ne è venuto: l'agente `strategy-scout` (le idee nuove con le regole scritte prima), il giro delle 4
ore con due binari (migliorare G1 e far avanzare la ricerca nuova), la prova 149 (la 1:1:1) partita; la mappa delle aree `AREE.md` con
il blocco `.claude/hooks/aree.py`. La decisione del 5 novembre («un'idea nuova solo con un perché forte») resta per la qualità delle
idee, non per la loro frequenza.
Più tardi, sempre l'11 novembre, dopo il riesame della prova 28 (`audits/reports/2026-11-11-PROVA28_K2_F5M7K2.md`): «ok va bene così,
famiglie e misurala a tavolino». Lo Sharpe corretto dell'esame si calcola contando le famiglie di prove simili (come per G1 e per
l'asticella del 22-23 ottobre), non le prove una per una; la miscela F5 + M7 + K2 non entra nel bot: si misura a tavolino ogni
settimana così com'è (`research/programma6/paper/PAPER.md`, riga «F5 + M7 + K2 a rischio uguale»), e se conferma si costruiscono nel
bot i due pezzi che mancano (K2 e M7), con le revisioni.

## 21 novembre 2026: basta ricerca da manuale, l'intelligenza artificiale che decide in una sessione sua
Le parole del proprietario: «le strategie in corso lasciale ma per le nuove voglio che abbandoni le ricerche classiche, standard da
manuale che possono provarli tutti [...] inizia a pensare totalmente fuori dagli schemi come un AI farebbe, provare cose che nessun
altro avrebbe pensato e provato, non voglio che tu abbia limiti per trovare strategie vincenti (ti faccio un esempio ma se accetti va
creata un'altra sessione separata, perché non usiamo AI con API di consumo e far fare a lei i trading e decidere quando entrare uscire
etc?)». Cosa cambia:
* Le strategie in corso (G1 sul demo; G1, G11, G1 neutra, F5 ed eventi nel paper) restano tutte, come deciso l'8 novembre.
* **(Superato l'11 dicembre 2026: il proprietario voleva «anche» fuori dagli schemi, «non solo»; vedi la sezione dell'11 dicembre.)** La ricerca nuova delle crypto non propone più idee da manuale (fattori pubblicati, indicatori, varianti di strategie note, eventi già
  battuti): solo idee che un'intelligenza artificiale può fare e un ricercatore classico no, per esempio leggere testi e dati non
  numerici (notizie, annunci, posizioni dei conti grandi) e trasformarli in decisioni, o cercare regole in modo automatico. Le regole
  dell'esame non cambiano (soldi finti, regole scritte prima, giudizio di backtest-auditor, conto delle prove): sono ciò che impedisce
  di ingannarsi.
* Un modello di intelligenza artificiale chiamato a consumo che decide da solo entrate e uscite è un'area nuova del repository,
  `trader_ai/`, con la sua sessione («trading AI»), prima solo a soldi finti simulati (nessun ordine sul conto demo di G1). La chiave
  del servizio la mette il proprietario dove non finisce mai in un commit.
* Un'idea nuova: il passato **dopo** la data di addestramento del modello è un passato che il modello non conosce, quindi su quei mesi
  (e in avanti) le sue decisioni si possono provare senza che «sappia già com'è andata»; prima di quella data no.


## 22 novembre 2026: le idee nuove si provano da sole, senza aspettare il via libera
Le parole del proprietario, dopo la proposta di quattro strade nuove: «Fai 1 e 2 insieme ... mi stai dicendo che hai trovato solo questi
giusti? Niente altro? Con tutti i dati a cui hai accesso non sei riuscito a pensare altro? Poi perché aspetti il mio via libera, le
idee le devi provare in automatico». Cosa cambia:
* Le idee nuove (con un perché forte, non da manuale) si scrivono, si verificano e si provano **senza chiedere il via libera**, con il
  flusso di sempre: regole scritte prima, strategy-researcher, backtest-auditor, conto delle prove.
* Il proprietario si aspetta solo per: spese a consumo (chiavi a pagamento) e registrazioni a servizi esterni, demo, soldi veri, ogni
  riavvio che tocca gli ordini, lo spegnimento di una strategia in corso. E quando il proprietario **fa una domanda**, prima si
  risponde e non si comincia niente di nuovo nello stesso giro (la lezione del 21 novembre, quando le regole della prova del guardiano
  sono state scritte mentre lui chiedeva altro).
* Si cercano più idee, usando tutti i dati gratuiti a cui la sessione arriva (Binance, Hyperliquid, la catena, le notizie, le borse
  azionarie come dato, i mercati delle previsioni), non una o due alla volta quando la coda è vuota.


## 23 novembre 2026: lo sconto per le prove si applica una volta sola, quando una strategia viene scelta
Le parole del proprietario: «come cazzo è possibile che lo Sharpe venga influenzato dalle prove che facciamo [...] fai un'analisi e
dimmi se è veramente così» e, dopo l'analisi (`research/programma6/ANALISI_SHARPE_CORRETTO.md`), «Sì scrivilo». Cosa cambia:
* Il numero che chiamavamo «Sharpe corretto» (`terza.sharpe_corretto`, il Deflated Sharpe Ratio di Bailey e López de Prado) è una
  **probabilità** fra 0 e 1, non uno Sharpe: quanto è probabile che la strategia non sia la migliore fra tante per fortuna. Con il
  proprietario si chiama **«probabilità che non sia fortuna»**; la soglia resta **0,80** (9 novembre), con il conto per famiglie
  (11 novembre).
* **Ogni strategia si giudica con lo sconto una volta sola**, con N = le famiglie di prove fatte **fino a quando è stata scelta**; da lì
  in poi si giudica **in avanti** (paper, demo, confronto settimanale di gate2-reconciler), non di nuovo con lo sconto di oggi.
* **G1**: scelta alla prova 57, probabilità **0,945** contando le prove fino alla 57 (`allocazione/reports/2026-11-16.md`; 0,84 con la
  dispersione delle prove di oggi): sopra 0,80. Il numero non si ricalcola più a ogni prova nuova.
* Le prove nuove si giudicano con N di oggi, come prima: per loro lo sconto pieno è giusto, perché vengono scelte fra tutte.
* Una variante di una strategia in corso (per esempio G11, G1 neutra, le miscele) è una prova nuova: N di quando viene provata.


## 23 novembre 2026: il trading AI parte su un conto demo suo, con Opus e 5 euro al giorno
Le parole del proprietario: «crea un altro conto demo binance con 1000 demo, non collegato a G1 e fai girare il nuovo trading AI con
Opus 5, limite di spesa 5 euro al giorno, per la sessione riaprila». Cosa cambia rispetto al 21 novembre:
* Il trading AI (`trader_ai/`, sessione «trading AI», riaperta il 23 novembre) non resta solo simulato: gira su **un conto demo di
  Binance suo, separato da quello di G1**, con **1.000 USDT** finti. Mai ordini sul conto demo di G1. `DRY_RUN` resta vero, niente soldi veri.
* Il modello è **Claude Opus 5.5** (`claude-opus-5-5`).
* **Tetto di spesa: 5 euro al giorno** per le chiamate al modello, controllato **nel codice** (si conta il costo di ogni chiamata dai
  token dichiarati dalla risposta; raggiunto il tetto, nessuna chiamata fino al giorno dopo e nessuna operazione nuova); in più il tetto
  mensile sulla chiave nella console di Anthropic, che mette il proprietario.
* Il conto demo nuovo e le sue chiavi li crea il proprietario (la sessione non può registrarsi a servizi esterni); le chiavi vanno solo
  nel file delle impostazioni della macchina, mai in chat né nel repository.
* Gira sulla macchina (raggiunge Binance; da GitHub e dalle sessioni cloud Binance risponde 451) con la chiave del modello già presente
  («trading-bot-vps», caricata il 19 settembre). Il codice che manda ordini passa da live-path-reviewer e l'avvio lo approva il proprietario.


## 25 novembre 2026: F5 candidata per il conto piccolo al posto di G1
Le parole del proprietario: «metti F5 come candidata per il conto piccolo», dopo il confronto nel paper (dal 16 al 24 novembre F5 +1,4%,
G1 −4,4%; dalla partenza F5 +8,1%, G1 +6,1%; sul passato pari: F5 +55,4% l'anno, Sharpe 1,88; G1 +54,1%, 1,97). Cosa cambia:
* La strategia che il **conto vero** eseguirà, quando il proprietario lo chiederà, è **F5** (lo stesso motore di G1 deciso il lunedì):
  `bot/portafoglio/conto_vero.py` legge lo stato del paper di F5 (`data/paper_f5.json`) e accetta una decisione vecchia fino a 8 giorni e
  2 ore. Il conto vero resta **spento**; la modifica passa da live-path-reviewer e la versione nuova va approvata dal proprietario.
* Il **demo resta su G1** e nessuna strategia del paper si spegne (8 novembre). Il confronto settimanale guarda F5 e G1 sugli stessi giorni.
* Perché F5 con poco capitale: decide una volta a settimana (spese 4,9% l'anno contro 6,5% sul passato) e fa meno variazioni sotto il
  minimo di Binance. Limite: F5 non ha un demo suo, quindi la parità fra paper e conto con ordini veri per F5 non è misurata.


## 27 novembre 2026: l'esame conta in due modi più giusti, e il bot si riavvia
Le parole del proprietario: «riavvia, F5 sul conto live e non G1 alla fine? l'esame delle prove due modi di contatre un pò più giusti usali»,
dopo il rapporto dell'audit del 26 novembre (`audits/reports/2026-11-26-AUDIT_SISTEMA.md`). Cosa cambia:
* **L'esame delle prove** (`research/programma6/asticella.esame`) usa da oggi i due modi di contare proposti dall'audit, insieme: (1) la
  dispersione V è simmetrica (fuori da V anche le famiglie con il t sopra +3, come già quelle sotto −3; restano in N) e senza le serie
  dei calcoli bocciati dal revisore (157); (2) il t e la probabilità che non sia fortuna contano le **settimane efficaci** (t robusto di
  Newey e West con 4 settimane di ritardo), non le settimane come indipendenti. Restano: netto positivo, ogni anno positivo, t da 3,
  probabilità da 0,80, N = famiglie di oggi, lo sconto una volta sola quando una strategia viene scelta (23 novembre). La regola di
  prima si scrive accanto. **Riserva** (ASTICELLA.md, sezioni 4-6): i due modi nascono dopo aver visto i numeri delle prove 162-169;
  per questo le prove già viste che ora passerebbero vanno dal revisore delle prove prima del paper.
* **Il riavvio del bot** con le correzioni dell'audit (commit `16c5712`): approvato. Con il riavvio il vecchio sistema (fermo dal 13
  ottobre) smette di girare nel bot quando il vecchio paper non ha niente aperto; resta il suo pulsante, e per riaccenderlo si toglie
  `ops/gate_fermo`.


## 28 novembre 2026: il conto vero torna a G1, con 250 dollari
Le parole del proprietario: «ok per cui ora cosa accendiamo in produzione live G1 o F5 ho 250 USD» e, dopo la risposta (con 250-300 USDT
F5 si vede rifiutare circa 6 variazioni su 10 per i minimi di Binance e nel 2026 fa fra −5% e +1%, `audits/reports/2026-11-27-F5_CONTO_VERO.md`;
G1 a 280 USDT con i minimi veri ha fatto +57,8% l'anno con ogni anno positivo, `audits/reports/2026-11-12-G1_CONTO_VERO.md`): «se mi dici che
con 250USD è meglio G1 procedi». Cosa cambia:
* Il **conto vero** (spento) eseguirà **G1** al posto di F5 (annulla la scelta del 25 novembre); capitale **250 USDT**. F5 resta nel paper.
* Prima dell'accensione: il codice rivisto da live-path-reviewer (G1 al posto di F5, le correzioni rimaste dall'audit), la revisione di G1 a
  250 USDT come la esegue il bot (backtest-auditor), il confronto di paper e demo (gate2-reconciler) e l'allocatore, con il modello più
  potente; poi le cose che deve fare il proprietario (`docs/conto_vero.md`) e la sua richiesta esplicita di accendere. `DRY_RUN` resta vero
  fino ad allora.
* Il proprietario, subito dopo: «solo una nota non è il valore esatto, il sistema deve leggere quello che il valore in binance future»:
  il capitale non si scrive a mano, il bot lo legge dal saldo del portafoglio dei future del conto vero (con il tetto di sicurezza nel
  codice: sopra il tetto non usa mai di più).


## 3 dicembre 2026: il conto vero su F5, con 1.000 USDT; i supporti e le resistenze si provano
Le parole del proprietario: «In pratica non hai trovato niente ? E stai ancora lavorando usando fonti esterne ma sono sorpreso che non hai
mai riprovato con indicatori, supporti residenze come un vero trader ... inoltre mi sembra che F5 performò sempre meglio di G1 per cui nel
caso in live andremo con quella e partiremo con 1k live solo per tua info». Cosa cambia:
* Il **conto vero** (spento) eseguirà **F5** al posto di G1 (annulla la scelta del 28 novembre) con un tetto di **1.000 USDT**: il capitale
  resta il saldo dei future letto da Binance, al massimo 1.000. Numeri: nel paper F5 +14,64% contro G1 +8,90% (`ops/results/0799`, 3
  dicembre); con 1.000 USDT come la esegue il bot F5 regge (`audits/reports/2026-11-27-F5_CONTO_VERO.md`: Sharpe 1,93 / 1,80 / 1,69), a
  280 no. Il demo resta su G1; nessuna strategia del paper si spegne. Prima dell'accensione: live-path-reviewer sul codice, il riavvio con
  l'ok del proprietario, le cose del proprietario in `docs/conto_vero.md` e la sua richiesta esplicita. `DRY_RUN` resta vero.
* I **supporti e le resistenze come li usa un trader** diventano una prova (171, `research/programma7/CENTONONA.md`), con le regole scritte
  prima e il flusso di sempre: è un'idea del proprietario, quindi entra anche se è da manuale (la decisione del 21 novembre resta per le
  idee della sessione).
* Più tardi, lo stesso giorno: «E questo dove stai sbagliando non esiste un massimo il conto vero userà sempre il valore presente su Binance
  future per USDT». Il conto vero usa **tutto il saldo USDT dei future** letto da Binance, senza tetto: `CAPITALE_MASSIMO` resta solo come
  limite tecnico di 10 milioni contro un saldo letto sbagliato. Anche i **versamenti** entrano: il saldo vero sopra il valore del bot in
  tre letture di fila, alla decisione dopo, si aggiunge al capitale, al capitale di partenza e al massimo dello stop, senza chiudere
  niente (revisione del 3 dicembre: una fase nuova avrebbe azzerato lo stop sul massimo vero). Il file `ops/conto_vero_capitale`, se c'è, resta solo un limite più basso facoltativo.


## 4 dicembre 2026: i giri delle 4 ore restano, senza risposte a schermo
Le parole del proprietario: «Se quello dei 4 ore sono raccolta dati e controlli tienili ma non mostrarli a schermo come risposte».
La routine delle 4 ore (raccolta delle notizie e delle posizioni di Hyperliquid, controlli in avanti, test di GitHub, monitor e stato)
resta; a fine giro nessun messaggio al proprietario, nemmeno «niente di nuovo»: il giro va solo nel diario. Si scrive solo per un
risultato importante o un problema. Il testo della routine è aggiornato con questa regola. Le idee nuove restano una volta al giorno
(giro delle 08:17). Lo stesso giorno il proprietario ha chiesto il riavvio del bot (fatto dopo la finestra del ribilancio del demo) e
un'analisi di G1 e F5 quando il mercato scende o sale (`research/programma7/misure_g1/G1_F5_MERCATO_SU_GIU.md`).
* Più tardi, lo stesso giorno, dopo l'autocritica della sessione («non sto facendo tutto il possibile»: troppe procedure, lavoro a
  pezzi, aspettare invece di spingere, rispondere invece di proporre): «Ok mi piace la tua autocritica sistemi i punti dall 1 al 4».
  Fatto: in `CLAUDE.md` la sezione «Come lavorare» (proporzione nelle revisioni senza toccare le regole di sicurezza; un progetto
  grande alla volta; la lista unica delle cose del proprietario in `docs/da_fare_proprietario.md`; proporre per primi); la routine
  delle 4 ore fa solo raccolta e controlli, il lavoro di ricerca e di miglioramento va nel blocco quotidiano delle 08:17 sul progetto in
  corso (cima di `docs/SESSION_STATE.md`: accendere il conto vero con F5; G1 su un'altra borsa). Le decisioni del 5, 11 e 22 novembre
  (migliorare G1, ricerca nuova, idee provate da sole) restano: cambiano solo il ritmo e il modo, un blocco al giorno invece di ogni 4 ore.

## 7 dicembre 2026: tutte le strategie al 300%
Il proprietario, dopo le prove 174 (F5 al 300% e 400%), 178 (la leva che cambia nel tempo) e il capitale finale al centesimo del 6
dicembre: «Si cambia a 300% per F5 e G1», e alla domanda su dove applicarlo: «Aspetta perché vuoi tenere paper G1 e F5 con 200%. Non è
meglio cambiare tutte le strategie attuali a 300%? Come se fino a ieri era 200 e da oggi 300?».
* G1, G1 neutra, G11 e F5 passano al **300%**: i pesi delle stesse scelte × 1,5 (`bot/portafoglio/f5.py`, `ESPOSIZIONE`); il demo e il
  conto vero (spento) leggono quei pesi, quindi li seguono. Gli eventi (5% a operazione) restano com'erano.
* Limiti: sul conto vero somma dei pesi da 2,0 a 3,0 e 90% per moneta (prima 60%); sul demo somma da 2,5 a 3,5 e 90% per moneta. Leva
  5, stop a −35% dal massimo e pavimento al 65% invariati. Nessun 200% tenuto accanto nel paper: le serie continuano, da 200 a 300.
* Cosa sapeva quando ha deciso: sul passato il 300% rende di più (G1 da 1.000 a 77.766,31 contro 20.405,32 dal 4 gennaio 2021) con
  discese più grandi (circa −40%) e lo stop che scatta qualche volta (G1 1, F5 3); la qualità (Sharpe) non cambia.
* Entra con il riavvio approvato dal proprietario (live-path-reviewer prima): G1 dalla prima mezzanotte dopo, F5 dal primo lunedì dopo.
* Il confronto settimanale fra paper e ricerca (gate2-reconciler) da qui confronta il paper con la ricerca a 300%.
* Più tardi lo stesso giorno, dopo l'allocatore (`allocazione/reports/2026-12-07.md`: F5 al 300% sul conto vero non rispetta le regole
  scritte, stop 3 volte contro 2 e discesa −40% contro −32%; consiglio 200%), il proprietario: «Conto vero 300 F5». Il conto vero (spento)
  resta su F5 al 300%: il codice lo fa già, perché legge i pesi del paper di F5. Ha chiesto poi cosa succederebbe aprendolo subito con 250
  dollari: oggi non partirebbe (minimo di 500 USDT nel codice, ancora da confermare da lui) e mancano i passi dell'accensione.

## 15 dicembre 2026: il conto vero a gennaio parte al 300%
Alla domanda «il conto vero a gennaio parte al 300% o al 200%?» (sul 2025-2026 F5 al 300% +81% l'anno, discesa −39%, uno stop; al 200%
+67%, −17%, nessuno stop: prove 223 e 205), il proprietario: «Parte a 300». Resta F5 al 300% come deciso il 12 dicembre; il codice del conto
vero si finisce per gennaio.

## 15 dicembre 2026, sera: F5 neutra al 300% al revisore e sul 2025-2026
Sulla prova 223 (F5 neutra al 300% con lo stop: «no» per le condizioni scritte, ma sullo sviluppo +136% l'anno contro +128%, discesa −26,5%
contro −40,5%, nessuno stop contro 2), il proprietario: «Fai controllare F5 al revisore e provala su 2025 e 2026». Cosa cambia: revisione di
backtest-auditor; poi il periodo chiuso si apre per la 223 con lo stesso codice (eccezione del proprietario a `research/VAULT.md` regola 4,
come per la 205: l'esame dà 0,67). Poi, sulla 207 A accanto a G1 (prova 224): «Fai lo stesso per G1 monete forti»: revisione, poi il periodo chiuso per la 207 (regole in
`research/programma7/DUECENTOVENTIQUATTRESIMA.md`, sezione del periodo chiuso).

## 15 dicembre 2026, più tardi: la regola delle compagne
Le parole del proprietario: «una strategia che non è profittevole tutti gli anni non è da buttare se per gli anni che perde abbiamo un'altra
strategia che vince, il sistema dovrebbe averne diverse che poi nel caso combina e sceglie quale è meglio usare in quale periodo»; poi, sulla
regola proposta dalla sessione: «sì approvo la regola, provale ma prima di qualsiasi decisione fammi vedere i risultati, ma non limitarti a F5
fai anche G1 ma prova anche nuove strategie combinate». Cosa cambia: una strategia accanto a F5 o a G1 non deve guadagnare ogni anno da sola;
passa se la miscela con quote fisse scritte prima batte la base da sola e la base con il 20% di Bitcoin, sul 2021-2024 e su un periodo diverso;
lo scambio secondo il periodo passa solo se batte le quote fisse. Prova 224 (`research/programma7/DUECENTOVENTIQUATTRESIMA.md`). Lo stesso
giorno ha detto che fa lui le iscrizioni gratuite a Coinalyze (liquidazioni) ed Etherscan (movimenti verso le borse).

## 15 dicembre 2026: il conto vero a gennaio; fino a fine anno strategie nuove o migliori
Le parole del proprietario: «il conto vero si apre a gennaio; da qui a fine anno devi trovare altre strategie o migliorare quelle
attuali: questo è il tuo obiettivo finché non ce la fai». Cosa cambia: il progetto in corso (`docs/SESSION_STATE.md`) è trovare strategie
nuove o migliorare F5 e G1 entro il 31 dicembre; il codice del conto vero si finisce per l'apertura di gennaio (le revisioni e la sua
richiesta esplicita restano). Lo stesso giorno, sulla tabella del demo che partiva dal 15 novembre: «il grafico è sbagliato, la partenza è il
7 novembre»: con il periodo di 30 giorni la prima riga è l'inizio del periodo, ora scritto così.

## 13 dicembre 2026, mattina: il carry di Bitcoin ed Ether diventa una strategia a parte
Alla domanda se portare avanti il funding incassato su Bitcoin ed Ether coperto a pronti (prova 211, variante A: +10,1% l'anno sul
capitale, ogni anno positivo, discesa −0,5%, esame 1,00; «no» per la condizione scritta della miscela con F5), il proprietario: «si porta
avanti come strategia a parte eth e BTC». Cosa cambia: la variante A della 211 segue il flusso di una strategia nuova, da sola e non in
miscela con F5: revisione di backtest-auditor → se PASS, periodo chiuso aperto una volta (`research/VAULT.md`, regola 4) → se regge, paper
(lo decide la sessione principale) → demo e soldi veri solo con il suo ok.
Poi, dopo la revisione (FAIL del calcolo: margine non simulato; dal 2022 circa +5% l'anno, +2,6% senza l'interesse fisso di Binance, quasi
come l'interesse sulla garanzia scartato il 12 dicembre; il bot non sa comprare a pronti), il proprietario: «lasciala stare, avanti con le
altre strategie». Il carry è chiuso.

## 13 dicembre 2026: le decisioni per il conto vero (1, 4, 6, 7, 8)
Le parole del proprietario sulle dieci decisioni: «punto 8 [...] non è accettabile che la settimana si salti, dobbiamo nel caso fare in
modo che il bot non sia mai bloccato»; «7 quantità ferme per una settimana, perché dovrebbe essere un problema in live e non sul paper?»;
«6 [...] il valore deve essere sempre il disponibile su binance non un valore che dici tu al bot [...] l'unico valore è che si parte con
1000»; «4 [...] se verso più soldi il lunedì dopo questi verranno usati come nuovo base corretto?»; «1 non capisco la copia del codice e
non la voglio [...] non sei tu che gestisci gli sviluppi e rilasci?». Cosa cambia (`docs/da_fare_proprietario.md`):
* 8: la decisione del lunedì si esegue appena un blocco finisce, mai saltata.
* 7: le quantità ferme restano (come paper e prove).
* 6: il valore è sempre il saldo di Binance; un prelievo abbassa il riferimento dello stop della stessa cifra, senza chiudere niente.
* 4: confermato, il versamento entra al lunedì dopo come capitale nuovo.
* 1: niente copia separata; i lavori di GitHub avranno una chiave di Firebase di sola lettura.

## 12 dicembre 2026, sera: strategie per quando il mercato sale; il periodo chiuso aperto per la 205
Le parole del proprietario: «ho capito che la migliore è F5 ma voglio trovare altre perché quando il mercato sale questa strategia non
performa come quando scende» (misura: F5 +2,75% a settimana quando Bitcoin scende oltre il 5%, +0,51% quando sale oltre il 5%). Poi, sulla
miscela F5 + 20% Bitcoin (prova 205: PASS tecnico, esame 0,66 e 0,69 sotto 0,80, miglioramento che viene dal rialzo di Bitcoin): «si apri
lo stesso così vediamo come va... devi per forza trovare qualcosa per fare bene quando il mercato sale, in pratica altre strategie».
Cosa cambia:
* Il periodo chiuso (2025-settembre 2026) si apre per la prova 205 anche se l'esame non la promuove (`research/vault/aperture.json`):
  eccezione del proprietario a `research/VAULT.md` regola 4, solo per questa prova.
* La ricerca ha una priorità in più: strategie che guadagnino quando il mercato sale, per un motivo proprio (non solo perché Bitcoin sale),
  da affiancare a F5.

## 12 dicembre 2026, pomeriggio: «voglio maggiori risultati»
Le parole del proprietario: «voglio maggiori risultati, non ti stai impegnando a fondo a mio avviso». Cosa cambia: sempre tre prove in
calcolo insieme, rilanciate appena una finisce (non solo nei giri delle 08:17 e delle 20:17); il conto vero con F5 si porta fino in fondo
dalla parte della sessione (correzioni in un blocco e una revisione sola). `docs/SESSION_STATE.md` in cima.

## 12 dicembre 2026: il conto vero parte al 300%
Le parole del proprietario: «si parte al 300%, confermi che F5 da lunedi sarà al 300% in paper?». Il conto vero (spento) partirà con F5 al
300% e non al 200% proposto dalla revisione dell'8 dicembre (`audits/reports/2026-12-08-F5_300_CONTO_VERO.md`): sul passato il 300% tocca lo
stop entro un anno nel 27% delle partenze, il 200% mai; un anno tipico ×1,68 contro ×1,47. Il codice è già al 300% (decisione del 7
dicembre). Poi, lo stesso giorno: «va bene il lunedì dopo»: dopo uno stop il conto vero riparte da solo il primo lunedì dopo il giorno
dello stop (oggi serve un «riparti» a mano: il codice cambia prima dell'accensione, con la revisione del percorso degli ordini); «si lancia
una prova sul passato al 40%»: il tetto per moneta va prima provato (prova 187: no, nessuno stop in meno). Alla domanda «ogni quanto
trovi idee ora?» (risposta: una volta al giorno, 16 idee in 10 giorni) ha detto «si almeno due volte al giorno»: lo scout lavora nei giri
delle 08:17 e delle 20:17 (prompt della routine delle 4 ore, `.claude/agents/strategy-scout.md`) e la migliore idea si prova subito.
Poi, sulla prova in avanti del programma 5: «ma chi ha deciso 400? per cui se una strategia fa 300 trade ed è super positiva la
scartiamo?» (i 400 li aveva scelti la sessione a ottobre, senza aggiornarli dopo il 1° novembre) e «sì cambiala così»: prima dei 400 trade
una procedura passa subito se supera tutti i criteri con una soglia più severa, soglia × (n/400)², da 100 trade; il «no» resta a 400 trade
o al 31 marzo 2027 (`research/programma5/REGOLE.md`, sezione 9).

## 12 dicembre 2026: niente BFUSD, prima le strategie; anche i video
Le parole del proprietario, dopo la proposta del mattino dell'11 dicembre (l'interesse sulla garanzia con BFUSD, circa 7% l'anno): «La
proposta su BFUSD per ora scartala, il 7% anno non è male se ho 100000 dollari da investire che non è il caso, io sto cercando strategie
come F5 dove ho punti percentuale ogni giorno ... una cosa tra la fonti di idee per favore aggiungi anche i video che trovi online». Cosa
cambia:
* La leva dell'interesse sulla garanzia (BFUSD) è scartata per ora; il conto vero resta in USDT, senza «multi-assets».
* Le proposte del giro delle 08:17 mettono prima le strategie che possono rendere decine di punti l'anno sul conto piccolo (idee nuove,
  varianti di F5 e G1); i ritocchi dei costi e i rendimenti fissi vengono dopo (`docs/leve_di_profitto.md`).
* Anche i video (YouTube e simili) sono una fonte di idee; i guadagni detti nel video non contano come prova
  (`.claude/agents/strategy-scout.md`, `REGOLE_COMUNI.md` sezione 4).

## 11 dicembre 2026: le idee da ogni fonte, anche da manuale
Le parole del proprietario, dopo aver letto nello schema degli agenti che dal 21 novembre lo scout non proponeva idee da manuale: «Che
cazzo ho letto dal 21 non porti idee da manuale? E chi ti ha detto di non farlo, io ti ho solo chiesto di pensare anche fuori dagli schemi
non SOLO, sistema immediatamente? Inoltre le tue idee devono venire anche da fonti come papers, books, forum oppure inventarle tu ... per
favore aggiorna». Cosa cambia:
* Il divieto delle idee da manuale del 21 novembre è tolto: era una lettura sbagliata della sessione di «abbandoni le ricerche classiche».
* Le idee vengono da ogni fonte: studi e articoli, libri, forum e comunità di trader, i dati che raccogliamo e quelli mai usati, i fatti
  visti nei giorni, le idee del proprietario e quelle inventate dalla sessione o dallo scout. Da manuale e fuori dagli schemi, tutte e due.
* Si mettono in ordine di guadagno atteso (8 dicembre, `docs/leve_di_profitto.md`); il giro delle 08:17 fa partire la migliore.
* Le regole dell'esame non cambiano. Istruzioni dello scout aggiornate (`.claude/agents/strategy-scout.md`).

### 11 dicembre 2026, lo stesso giorno: il periodo chiuso
Le parole del proprietario: «Inoltre devi fare in modo che ogni idea non veda i dati delle altre strategie il periodo iniziale e anche il
periodo che apriamo deve rimanere vincolato per ogni idea che passa al backtest e poi quando apriamo il vault prima del paper o demo
chiaro?». Cosa cambia (supera «nessun vault per data» del 7 novembre):
* Le prove dalla 184 si calcolano e si giudicano solo sul periodo di sviluppo, fino al 31 dicembre 2024 (data proposta dalla sessione: circa
  quattro anni per sviluppare e quasi due chiusi; il proprietario può cambiarla).
* Dal 1° gennaio 2025 il periodo resta chiuso per ogni idea; si apre una volta sola per la prova che ha passato l'esame e la revisione, con
  lo stesso codice senza cambiamenti, prima del paper o del demo. L'apertura per una prova non lo apre per le altre.
* Regole: `research/VAULT.md`; codice: `research/src/vault.py`; controllo: `tests/test_vault.py`; istruzioni di scout, ricercatore e
  revisore aggiornate.

## 16 dicembre 2026: il revisore dice cosa regge e cosa no, con lo stesso peso

Il proprietario (15 dicembre, sulla revisione di F5 neutra): «va bene che il revisore deve fare challenge, ma non è che ha l'obbligo di
smontare tutto»; il 16 dicembre, dopo la proposta dei tre cambi: «sì fai i tre cambi al revisore».

* **Il compito**: dire se un risultato è vero o falso, con la stessa cura nelle due direzioni (prima: «dimostrare che un risultato è
  falso»). La checklist si fa sempre per intero; smontare un risultato vero è un errore come approvarne uno falso.
* **«Cosa regge»**: una sezione nuova del rapporto, con lo stesso spazio dei problemi, con i punti solidi e i loro numeri.
* **Spiegare non è bocciare**: dire da dove viene il guadagno (per esempio dagli stop evitati) è un'informazione; è un problema solo ciò che
  rende falso o gonfiato il numero. Ogni dubbio sul futuro va con quanto cambierebbe il risultato; un dubbio senza numero non abbassa il
  verdetto.
* Restano uguali: il revisore non riceve la motivazione né giudizi sul risultato; il verdetto resta passa / non passa / non si può dire.
  Vale per tutte le aree (lo stesso revisore). File: `.claude/agents/backtest-auditor.md`.

## 16 dicembre 2026, sera: la folla che paga (prova 185 B) sul 2025-2026

Il proprietario, dopo i risultati della prova 185 (B: +247% contro F5 +208% sullo sviluppo, discesa −22% contro −27%, esame non
passato: probabilità 0,59): «Prova B sul 2025-2026». Eccezione alla regola 4 di `research/VAULT.md`, come per le prove 205, 207 e 223:
prima la revisione di backtest-auditor, poi l'apertura del periodo chiuso una volta sola per la 185, con lo stesso codice
(`centottantacinquesima_chiuso.py`); nessun ritocco dopo. Lo stesso giorno, prima: «non ti preoccupare ora del conto vero, devi trovare
strategie capito?»: il lavoro va sulle strategie; il conto vero resta com'è (correzioni del 16 committate).

## 17 dicembre 2026: la folla che paga misurata ogni lunedì accanto a F5

Dopo il periodo chiuso della prova 185 (B +152,3% contro F5 +150,0%, discesa −16,4% contro −17,3%, quasi uguale), alla proposta di
misurarla a parte ogni lunedì senza toccare il bot: «Misura B ogni lunedì». Regole della misura in `research/programma7/MIGLIORARE_F5.md`
(sezione delle misure in avanti), dal 21 dicembre 2026; nessun ritocco; i numeri nel riepilogo del lunedì.

## 17 dicembre 2026: F5 e G11 insieme, poi il paper

Il proprietario, dopo il confronto di G11 con G1 e F5 dal 2021 (`research/programma7/confronto_g11/CONFRONTO.md`): «non accetto un no,
DEVI TROVARE UN MODO [...] ci deve essere un modo per usare G11 solo quando serve»; poi «prova F5 e G11 insieme e poi paper». Prova 239
(metà e metà, regola delle compagne; `research/programma7/DUECENTOTRENTANOVESIMA.md`); il paper si misura ogni giorno dalle equity di F5 e
G11 del paper del bot, senza toccare il bot (`research/miglioramenti/misure_f5/f5_g11_paper.py`, nel giro delle 04:17); un conto del paper
dedicato solo se lo chiede.

## 18 dicembre 2026: il periodo chiuso aperto per le soglie dentro la giornata (prova 258)
«Perché F5 non basta per esame? Apri per tutte 2025 e 2026 e prima di qualsiasi decisione scrivi». Il periodo chiuso si apre una volta
per la prova 258 (le 8 regole scelte sul 2021-2024: stop e presa di guadagno, uscita dal picco, per G1, G11, F5 e G1 neutra), anche se
nessuna ha passato l'esame; i numeri vanno al proprietario prima di qualunque decisione (`research/programma7/DUECENTOCINQUANTOTTESIMA.md`).

## 18 dicembre 2026: F5 per gennaio, e si prepara la miscela F5 e G11
Dopo il confronto (`allocazione/CONFRONTO_GENNAIO_RISULTATI.md`) e la proposta dell'allocatore (`allocazione/reports/2026-12-18.md`), alla
domanda «Tieni F5 per gennaio, e intanto preparo il codice per F5 e G11 metà e metà?»: **«F5 e prepara la miscela»**. Il conto vero (spento)
resta su F5 al 300% per l'apertura di gennaio; si prepara il codice della miscela F5 e G11 metà e metà su un conto solo, che si accende
solo con il suo sì dopo l'apertura (revisione del codice degli ordini e la versione approvata da lui). Resta aperta la sua scelta della
regola che decide la miscela (l'esame in vigore, che la promuove, o la regola delle compagne, che no).

## 19 dicembre 2026: il funding fra Binance e Bybit sul periodo chiuso, e Bybit come seconda borsa
«Quella interessante: il funding preso fra le due borse, senza rischio di prezzo portala avanti anche nel 2025 e 2026 anche se un anno è andato
in perdita... poi io ho bybit dimmi dove mettere le chiavi API per il suo conto demo ma soprattutto se ti serve un API per scaricare i dati
[...] potremmo fare trading anche su bybit nessuno ci obbliga a stare solo su binance». Il periodo chiuso si apre una volta per la prova 264
(`research/programma7/DUECENTOSESSANTAQUATTRESIMA.md`); Bybit diventa una borsa possibile per il trading (prima il demo, con il codice rivisto e il
suo ok; le chiavi mai in chat né nel repository).

## 19 dicembre 2026: G1 su Bybit sul periodo chiuso
Alla domanda «Provo G1 su Bybit sul 2025-2026, quando Bybit ha 100 monete, come eccezione?»: «Prova G1 Bybit 2025-26». Il periodo chiuso si apre una volta
per la prova 270 (`research/programma7/DUECENTOSETTANTESIMA.md`); i numeri al proprietario prima di ogni decisione.

## 19 dicembre 2026: la presa a 3 volte la volatilità sul periodo chiuso
Alla domanda «Provo la presa a 3 volte la volatilità, senza stop, sul 2025-2026 come eccezione?»: «Prova sul 2025-2026». Il periodo chiuso si apre una volta
per la prova 273 (`research/programma7/DUECENTOSETTANTATREESIMA.md`); i numeri al proprietario prima di ogni decisione.

## 19 dicembre 2026: il filtro della tendenza su G1 sul periodo chiuso
Alla domanda «Apro il periodo chiuso 2025-2026 per il filtro della tendenza su G1?»: «Apri periodo chiuso». Il periodo chiuso si apre una volta per la prova
275 (`research/programma7/DUECENTOSETTANTACINQUESIMA.md`), anche se la variante non passa il punto 3 (i giorni in perdita); con accanto le esecuzioni della
revisione (tutto a mercato, entrata alle 01:00); i numeri al proprietario prima di ogni decisione.

## 19 dicembre 2026: il filtro della tendenza su G11 e F5 sul periodo chiuso
Alla domanda «Apro il periodo chiuso anche per il filtro su G11 e su F5?»: «Apri G11 e F5». Il periodo chiuso si apre una volta per la prova 278
(`research/programma7/DUECENTOSETTANTOTTESIMA.md`): G11 con la sua scelta del 2021 (T1_s) e F5 con T1_s, che non era la scelta del 2021 (proposta della
sessione dopo aver visto il 2022-2024); i numeri al proprietario prima di ogni decisione. Lo stesso giorno, prima: «metterle tutte e due nel paper accanto a
G1, senza toccare niente di quello che gira adesso» (G1T e G1TM nel paper dalle 18:40 UTC, con il riavvio del bot).

## 20 dicembre 2026: le strategie con 1.000 e con 10.000 USDT sul 2025-2026
Sulle tabelle del 2025-2026 delle prove 275 e 278: «la tabella considera il 300%? fai due simulazioni con 1000 e con 10000». La simulazione con i minimi degli
ordini di Binance si fa anche sul periodo chiuso, aperto per la prova 283 per sua richiesta (`research/programma7/DUECENTOTTANTATREESIMA.md`).

## 20 dicembre 2026: la simulazione con lo stop e F5 con la tendenza e il tetto sul periodo chiuso
«ti ho chiesto una simulazione per cui deve anche calcolare ogni volta che le strategie hanno toccato lo stop che chiudeva tutto, poi aggiungi alla simulazione
anche F5 con tendenza e tetto»: la simulazione dal 2021 a oggi si fa con le serie del motore con lo stop (`research/programma7/analisi_tendenza/
simulazione_con_stop.py`), e il periodo chiuso si apre per la prova 282 dopo la sua revisione. «Per la casistica quando il conto diventa troppo grande dovremmo
valutare il capitale massimo per il quale questa strategia non muove il prezzo (ma lo facciamo dopo)»: in coda (idea 283). Lo stesso giorno, sulla versione con
il tetto: «appena revisore termina se è ok mettila in paper / demo» (il demo: chiesto se un secondo conto o al posto di G1).

## 20 dicembre 2026: il secondo conto demo con F5 con la tendenza e il tetto al 50%, e la decisione del 4 gennaio
«Si usa F5 su demo con tetto al 50... la 30 lasciala in paper per ora .. sul demo secondo è diverso dal primo e lavora con 1000 ... dopo aver avviato il tutto
riavvia il bot quanto serve e poi monitoriamo tutto fino al 4 di gennaio dove decideremo con quale andare live». Il secondo conto demo di Binance (un conto
diverso dal primo, 1.000 USDT) esegue F5 con la tendenza e il tetto del 50% per moneta (`bot/portafoglio/demo_binance_2.py`, decisione di `data/paper_f5tb.json`);
il tetto del 30% resta nel paper; il primo demo resta su G1; il bot si riavvia quando serve. **Fino al 4 gennaio 2027 si misura tutto** (paper, i due demo, F5 e G1
a confronto); **il 4 gennaio il proprietario decide con quale strategia andare con i soldi veri**.

## 20 dicembre 2026: tolta dal giro del mattino la copia dei trader di Hyperliquid
Alla domanda «Tolgo la copia dei trader di Hyperliquid dal giro del mattino?»: «sì toglila». Il giro delle 06:13 UTC non lancia più
`research.trader_copiati.conto_hyperliquid` (prove 175 e 176: no); la raccolta delle posizioni e delle liquidazioni di Hyperliquid resta nella raccolta
(la mappa delle liquidazioni serve alla prova 220, dal 1° marzo 2027). Il riepilogo del lunedì ora mette i due demo e le versioni con la tendenza.

## 25 dicembre 2026: il conto vero può partire anche dopo gennaio, prima più dati
«Riavvia ... per gennaio aspettiamo possiamo partire anche dopo preferisco avere più dati da confrontare». Dopo i primi cinque giorni di F5 con la tendenza e il tetto al 50% (−6,5% nel paper, 4 giorni su 5 in perdita; F5 −2,3% negli stessi
giorni). Cade la data del 4 gennaio 2027: **il conto vero resta spento, senza una data**, e nessuna strategia è scelta. Il paper e i due demo vanno avanti; ogni lunedì il confronto. Come il 1° novembre, nessuna attesa fissa scelta dalla sessione:
quando partire lo dice lui. Il bot riavviato alle 18:36 UTC con il suo ok (`ops/results/0880`).

## 27 dicembre 2026: niente conti demo nuovi, il paper si comporta come il demo
«No, basta terzi conti demo, cioè voglio che però fai una cosa, non mi continui a far aprire conti demo. Ora, sai benissimo come un conto demo funziona, rilogico e tutto, fai in modo che i conti paper siano esattamente replicanti quelli del demo, così ogni
volta non devo aprire un conto demo.» In risposta alla proposta di un terzo conto demo per la prova 305. Da oggi: **nessuna sessione chiede più un conto demo**; ogni strategia ha un conto paper da 1.000 USDT che esegue lo stesso codice dei due demo contro una borsa finta con i prezzi,
i minimi, le spese e il funding del demo (`bot/portafoglio/borsa_finta.py`, `paper_come_demo.py`), tutti dalla decisione di lunedì 28 dicembre. I paper di prima restano accesi (prendono le decisioni) e in dashboard stanno in fondo. I due demo veri restano: G1 e F5 con la tendenza
(tetto 50%) girano in tutti e due i posti, e la differenza dice quanto la copia è fedele.

* **28 dicembre 2026 (crypto)**: alla domanda «Passo i conti paper ai dati del mercato vero e riavvio il bot, accendendo anche le tre strategie nuove?» il proprietario: «Riavvia il bot ed accendi». I conti paper da 1.000 USDT usano prezzi, monete, funding e commissioni del mercato vero di Binance, con lo stesso codice dei demo; due gemelli restano sui dati del demo per controllo. Motivo: il demo paga un funding circa doppio di quello vero e non ha tutte le monete (`gate2/reports/2026-12-28.md`).

* **29 dicembre 2026 (crypto)**: «chi ti ha detto di azzerare tutti i valori del paper di F5? [...] dovrei vedere mesi», poi «non puoi modificare i conti di sempre, quelli originali, e adattarli per i secondi conti? Lasciando anche gli importi di partenza originali tipo 10k dove erano». **Una strategia, un conto solo in dashboard**: lo storico e gli importi di sempre restano, e dal 28 dicembre il valore prosegue con le regole d'ordine del demo e i prezzi veri (`dashboard/app/lib/strategie.ts`, `VALORE_AL_28`). Un cambio non nasconde mai lo storico di una strategia. Errore della sessione: il 27 dicembre i conti nuovi avevano preso il posto dei paper, e nella tabella dei mesi mancavano 14 giorni (14-27 dicembre). Lo stesso giorno, sui mesi del 2025 e del 2026 delle tre strategie nuove: «Si ma ordini sotto manca tutto 2025 e 2026 come è possibile ?» → il periodo chiuso si apre per le prove 302 e 305, per mostrarli. Poi: «come hai potuto aprire in paper prima di aprire 2025 e 2026? Questo è un errore gravissimo di processo, abbiamo sempre detto prima 2021-2024 con periodo 2025 e 2026 sempre chiuso, poi si apre se la strategia passa e poi paper». L'ordine non ha eccezioni; l'esito del 2025-2026 decide se le tre strategie restano.

* **29 dicembre 2026 (tutte le aree), la regola di pietra**: «voglio che questo sia scritto nella pietra: le nuove strategie non possono assolutamente vedere gli anni ed i risultati delle altre strategie, ognuna è gestita indipendente, ognuna deve vedere per la prima volta 2021 e 2024 e poi se passa sempre per la prima volta 2025 e 2026, che era già la mia richiesta iniziale ma sembra che te la sia dimenticata, verifica che sia così e mettilo nelle Claude.md e ovunque tu non possa mai dimenticare». Verifica: calcoli a posto, idee no (chi le scriveva leggeva i risultati delle altre). Scritta in `CLAUDE.md`, `REGOLE_COMUNI.md`, `research/VAULT.md`, `research/programma7/METODO.md`, nei tre agenti della ricerca e nel promemoria di ogni avvio; controllata da `tests/test_prove_indipendenti.py` e dal blocco `.claude/hooks/prove_indipendenti.py`. Dalla prova 309. Poi, alla domanda «Tolgo dall'esame delle crypto il conto delle altre prove?»: «Si voto minimo resta lo stesso e per favore fai in modo che la modifica fatta prima degli anni delle idee nuove che non possono vedere le altre valga anche per la sessione delle stock». Fatto: esame in `research/programma6/ASTICELLA.md` sezione 8, blocco e ricerca dei doppioni anche sulle azioni, `REGOLE_COMUNI.md` sezione 4. La sera, alla domanda se togliere dal paper «Ordini sotto 4 ore» e «Ordini sotto 24 ore»: «Se ordini sotto non hanno passato toglile ma questa idea degli ordini sotto XX ore mi piaceva, cercane altre così». Fatto: interruttore `ops/paper_rete_acceso` tolto (niente riavvio), in dashboard restano sotto «Tolte dal paper» con lo storico; quella da 24 ore si ferma con quattro monete finte mai vendute, perché il bot non sa vendere e poi spegnersi senza un riavvio. Lo scout cerca altre idee con ordini in attesa.

* **30 dicembre 2026 (tutte le aree)**: «puoi inoltre fare in modo che la sessione stock smetta di continuare a chiedere conferma di cercare nuove idee, deve farlo sempre». Cercare e provare idee non si chiede mai (`REGOLE_COMUNI.md`, sezione 1; controllo `.claude/hooks/controllo_domande.py`, che ferma la risposta con quella domanda).
* **30 dicembre 2026 (tutte le aree)**: «a mio avviso serve creare un altro agente separato sia per crypto che per stock che lavori cercando di usare le strategie in paper tutte insieme per provare a massimizzare i risultati, come se fosse un altro step del nostro flusso». Nasce strategy-combiner, uno per area (`REGOLE_COMUNI.md`, sezione 4b; `research/insieme/`, `stock/insieme/`).
* **30 dicembre 2026 (crypto)**: «a livello di paper quelle ordini sotto li teniamo o no?», poi con una foto «Ordini sotto sono ancora in dashboard»: le due strategie, già tolte dal paper il 29, non si vedono più neanche in dashboard; definizione, storico e dati restano salvati.
* **30 dicembre 2026 (crypto)**: «Non aspettare stasera, cerca subito strategie che guadagnano quando F5 perde». La ricerca parte subito, con le circostanze in cui F5 perde sul 2021-2024 date a chi scrive le idee (solo quelle: `research/VAULT.md`); esame come compagne (regola del 15 dicembre).
* **30 dicembre 2026 (tutte le aree)**: «riesci per favore a cambiare la Dashboard con qualcosa di più professionale tipo Jarvis ma senza perdere nessuno dei dettagli presenti ad oggi anzi nel caso aggiungilo, la modifica va fatta anche per quelle del stock [...] una sezione nella Dashboard che mostra tutti gli agenti cosa stanno facendo e come lavorano tra di loro, ma deve essere interattiva dinamica non statica come se fosse live».
  La Plancia si apre scura (il chiaro resta nel pulsante), con il riassunto a parole, la ruota e la classifica in cima alle Strategie, e la pagina «Agenti» per crypto e azioni. Tutte le schede e i grafici di prima restano sotto.
* **30 dicembre 2026, sera (tutte le aree)**, sulla dashboard nuova: «mi piace ma la sezione dettagli è rimasta come prima riesci a rifare anche quella? [...] g1 demo contro g1 paper serve ancora? Forse si può rimuovere! Il grafico strategia a confronto perché sta in strategie e non dettagli? Quello che voglio essere sicuro che ogni sezione abbia
  la propria dignità senza ripetizione di informazioni ... adatta anche stock ... ora che vedo la sezione agente vedo che c'è allocatore e miglioratore fermi». Fatto: Dettagli rifatti con l'elenco a sinistra, il confronto fra tutte spostato lì, le schede dei paper e G1 demo contro paper tolti dalla prima pagina, uguale per le azioni; il miglioratore lavora ogni giorno.
* **30 dicembre 2026, sera (tutte le aree)**: «Ho visto la domanda delle F5 con sorelle, hai aperto il 2025-2026? Comunque se una strategia passa 2021 2024 apri in auto non chiudere ... inoltre se hai delle domande per me mettile da qualche parte nella Dashboard altrimenti con tutte queste conversazioni rischio di perderle». La sessione apre il 2025-2026 per F5 con le sorelle
  e la marea (prova 331, 5 criteri su 7: la scelta era sua), poi in automatico per chi passa; le domande stanno in `domande/` e nella pagina «Domande per te».
* **30 dicembre 2026, sera (tutte le aree)**: «Mi piace, non puoi fare in modo che le domande quando seleziono la risposta venga salvata e tu la leggi da qualche parte senza che la copio?». Un tocco nella pagina «Domande» salva la risposta su Firebase (`/risposte`, regola da pubblicare una volta), GitHub la porta in `domande/risposte.json` e la sessione la legge a ogni giro
  (`scripts/leggi_risposte.py --nuove`); soldi veri, riavvii e spegnimenti si confermano prima in chat.
* **30 dicembre 2026, 21:56 e 21:57 UTC (crypto, prime due risposte date dalla dashboard)**: «Tieni i demo solo come prova degli ordini, fuori dalla classifica» (i due conti demo restano accesi e con i loro pulsanti; il guadagno si guarda nel paper con i prezzi veri) e «Sì, prepara la pubblicazione separata della dashboard» (un ramo che si aggiorna solo quando cambia la dashboard; proposta del 24 dicembre).
* **31 dicembre 2026 (tutte le aree)**: «ho bisogno di un controllo serio sulla sessione stock che verifichi che segua esattamente le stesse regole che abbiamo deciso, che usi gli stessi agenti [...] Come ci siamo sempre detti le due sessioni crypto e stock devono seguire stessi processi, protocollo, agenti e modi di lavorare quello che cambia a mio avviso [...] possono essere solo gli
  agenti scout e ricercatore che pensano e cercano per essere specifici del settore in cui operano». Fatto: controllo (`docs/parita_aree.md`, diario del 31 dicembre), sei agenti uguali per tutti, scout e ricercatore divisi per settore con la parte comune identica, scheda di ogni area (`REGOLE_COMUNI.md`, 5b), incarichi fissi anche per le crypto, controllo ogni lunedì.
* **Decisioni sulle azioni dal 15 al 30 dicembre 2026**, date nella chat «trading stock» e riportate da quella sessione (`stock/PROPOSTA_CLAUDE_MD.md`, `stock/STATO.md`): 15, «sì, misura il guadagno al netto degli interessi»; 17, «focalizziamoci solo dal 2016 ad oggi» e «Teniamo lo sconto» (dal 29 contano solo le versioni della stessa prova); 18, «10k è la base di partenza»;
  21, «l'obiettivo è fare meglio dello S&P 500 dal punto di vista del profitto» (più dello SPY con una discesa non peggiore); 22, «Accendi leva 2» sul secondo demo; 24, «se devi aprire il vault 2025 e 2026 fallo da solo»; 29, «Si rimuovile» (le due misure entrate nel paper senza il percorso), «Per ora tienile, 1 anno in perdita lo possiamo accettare» (le strategie nel paper da prima della regola);
  30, «Non continuare a chiedere di cercare nuove strategie, continua a cercale sempre e in continuo».
* **31 dicembre 2026, 07:30 UTC (tutte le aree)**, alle due domande lasciate dal controllo delle sessioni: «Sì correggi, per quanto riguarda gli anni metti per ora nessuno in perdita». (1) Il controllo delle aree non ferma più per errore i comandi delle azioni (provato su 10.996 comandi veri del passato). (2) L'esame chiede ogni anno in guadagno in tutte e due le aree, dalle prove nuove:
  supera, «per ora», l'anno in perdita accettato per le azioni il 29 dicembre. Le strategie già nel paper restano («Per ora tienile»): nessuna si spegne.
* **31 dicembre 2026, dalla dashboard (crypto)**: «Sì, usa le vecchie entrate con le regole nuove scritte prima» (prova 339, le entrate dal 7 novembre al 17 dicembre nella lista di tendenza, mai guardate) e «No, lasciamo un ramo solo» (niente ramo a parte per la dashboard: tolto quello che era pronto).

**31 dicembre 2026, mattina (sessione crypto).** «Metto nel paper la vendita delle monete di tendenza, con 1.000 USDT finti?» → «Si». Prova 339, regole del giudizio in avanti in `research/programma7/TRECENTOTRENTANOVESIMA.md`. Nello stesso messaggio: «rivedi la sezione domande non capisco quali sono domande, cosa è passato cosa è presente e anche il numero in alto e fuorviante dice 3 ma ne vedo due, io voglio vedere solo le domande aperte e per ogni domande devi poter anche prevedere un campo libero di testo di risposta ... sistema sia crypto che stock». Fatto: la pagina mostra solo le domande aperte, un numero solo per area, un campo libero; il passato è in cima all'Archivio (`domande/README.md`).

**31 dicembre 2026, tarda mattina (tutte le aree).** «Allora, via il bot, sì, sì, quando il revisore approva. Poi una cosa, assicurati per favore che Stock segue le regole anche nelle dashboard, perché io ho visto che nei suoi dettagli c'erano strategie con anni in perdita, oppure aveva creato un cluster lei chiamato secondo demo con dentro più strategie, ma non va bene, cioè deve seguire le regole che gli abbiamo dato». Fatto: (1) riavvio con le monete di tendenza autorizzato, dopo l'APPROVE; (2) alla stock lui ha detto anche «dobbiamo avere una scheda per strategia sistema immediatamente»: fatto dalla sessione stock alle 11:01 (20, 50 e 96 separate, il conto Alpaca resta uno); (3) fermare le strategie stock con un anno in perdita (153, 224, 20, 50, 96, la regola sul VIX) aspetta il suo sì, chiesto in chat con le conseguenze: resterebbe solo la 176, che nel 2018 fa +0,6% con lo scarto dello 0,01% e −3,7% con lo 0,02%; (4) regola fissa in `REGOLE_COMUNI.md`, sezione 4 punto 6, con un controllo automatico; (5) i demo delle azioni fuori dalla classifica, come le crypto. Fra le crypto accese una sola ha un anno in perdita, «Eventi» (2021 −1,2%): domanda in dashboard.

**31 dicembre 2026, 12:28 UTC (azioni, detto nella chat crypto).** «Sì, togli dalla stock tutte quelle con anni in perdita». Vale per il paper (153 e il conto insieme 224) e per i demo (20, 50, 96 e la regola sul VIX), con una revisione degli ordini e una installazione sola; la 176 resta solo se con il costo ufficiale del suo esame il 2018 è in guadagno. I conti demo restano vuoti finché una strategia non passa tutto il percorso. Messaggio alla sessione stock delle 12:33 UTC.

**31 dicembre 2026, 13:00 UTC (tutte le aree).** Alla proposta di installare con un tocco dalla dashboard: «Senza tasto nella Dashboard voglio che le faccia tu in autonomia , ecco perché [...] Pensavo ad un agente dedicato a quello con un compito preciso e che esegue quello che tu o la sessione master propone ma che non può da solo decidere di installare rimuovere o altre cose». Nasce **installer**, l'installatore (`REGOLE_COMUNI.md` sezione 5c). La password di root non si salva: la macchina accetta una voce nuova nella sua lista, che lui aggiunge una volta sola. Vale per i conti demo delle azioni; riavvii del bot, spegnimenti e soldi veri restano con il suo ok.

**31 dicembre 2026, 13:02 UTC (azioni, nella chat delle azioni).** «Ok solo queste 4», alla domanda «Tengo accese le quattro con un solo anno in perdita?» con davanti guadagno, borsa, discesa e anno in perdita. Restano accese la notte con il modello (176, 2018), la regola sul VIX (2018), le feste a leva 2 (20, 2022) e il conto insieme (224, 2022): per queste quattro supera il «togli tutte» delle 12:28. Spente la 153, la 50, la 96 e la 88. Per le prove nuove resta: nessun anno in perdita. Verificato in `stock/STATO.md`.

**31 dicembre 2026, 12:30 UTC (crypto, dalla dashboard).** «No, Eventi resta accesa», alla domanda se toglierla dal paper perché nel 2021 ha perso l'1,2%. Resta nel paper come eccezione decisa da lui (`scripts/parita_aree.py`, `TENUTE_DA_LUI`). Per le prove nuove: nessun anno in perdita.

**1° gennaio 2027 (terza area, il forex).** «Mi serve per favore che apri una nuova sessione questa volta dedicata a fare trading su forex (GBP/JPB, etc) provando tutte le valute e trovando anche qui strategie seguendo essettamente lo stesso processo tuo e delle stock, quello che cambia sarà ricercatore e scout che dovranno essere specifici come crypto e stock ... per favore crea la sessione e crea il prompt di partenza (fammelo leggere prima)»; letto il testo, alle 10:17 UTC: «Apri sessione forex va bene il prompt».
Sessione «trading forex» aperta alle 10:17 UTC con il testo di `docs/avvio_sessioni/forex.md`. Scelte della sessione crypto accettate con il testo: prove sul 2016-2024 e poi 2025-2026; 10.000 dollari finti per strategia, leva scritta prima e al massimo 5 volte; nessun conto demo.

**1° gennaio 2027, 12:00 UTC (crypto).** «Riavvia il bot quando il revisore approva»: revisore degli ordini APPROVE alla seconda passata, riavvio alle 12:27 UTC (`ops/results/0917`), acceso il conto paper «comprare i crolli» (prova 348).
Poi: «deve fare una revisione degli agenti e capire se manca qualcosa per permetterci di raggiungere il nostro obbietto? [...] ognuna dovrebbe anche creare una propria knowledge [...] e che renda questo disponibile a scout e ricercatore ... ma questa è solo una idea voglio che sia tu ad elaborare ulteriormente». Rapporto: `audits/reports/2027-01-01-REVISIONE_AGENTI.md`; la proposta accettata alle 12:33 UTC.

**1° gennaio 2027, 12:33 UTC (tutte le aree).** «Fai tutte e 5, per i guadagni non ho mai detto ogni gg ma ogni mese si o almeno ogni anno questo sempre». Le cinque aggiunte: (1) una scheda dei fatti per ogni area, per chi cerca e chi calcola, mai i risultati; (2) il blocco dei risultati delle altre prove anche per chi calcola; (3) i dati mai usati scaricati quando la macchina è ferma; (4) il revisore sugli strumenti del forex; (5) una pagina con le soglie per i soldi veri, da approvare insieme. Non si aggiungono: i risultati a scout e ricercatore, un bibliotecario, un agente del rischio, più giri degli scout.
L'obiettivo nelle regole passa da «ogni giorno» a «ogni mese quando si può, ogni anno sempre».

## 2 gennaio 2027: soglie approvate, niente regole sul valore di partenza, Vercel
* Dalla dashboard, 06:31-06:35 UTC. Sui cinque semafori prima dei soldi veri (`docs/soglie_soldi_veri.md`): «**Sì, approvo**».
* Sulle nove regole del conto vero: «Non capisco il punto 9 sopra i mille si cresce un passo alla volta … **io vorrei che non ci fossero regole fisse sul valore di partenza .. se decido di mettere 1000-2000 o 10k per il bot non deve cambiare**». Il punto 9 è tolto; il codice
  usa già tutto il saldo dal 3 dicembre (`bot/portafoglio/conto_vero.py`, `CAPITALE_MASSIMO`), con il solo minimo di 500 USDT. Le altre otto regole restano.
* Sulle quattro idee a cui mancano uno o due criteri (352, 349, 363, 364): «Sì, lasciale da parte».
* Su F5 e «Comprare i crolli» sullo stesso conto (357): «**Si misurala** però mi hai fatto anche venire in idee, **se ci sono strategie che richiedono più di 1000 per funzionare dovremmo saperlo** e la domanda è non è che ci sono strategie scartate in passato perché 1000 usdt non era
  abbastanza» (refusi corretti): si misura a tavolino ogni lunedì; la domanda sul capitale è in `audits/reports/2027-01-02-CAPITALE.md`.
* In chat, 08:25 UTC: «Un'altra regola generale è ogni quanto pubblicare o come pubblicare su Vercel, non so se c'è ma nel caso creala o non so se serve un agente ma **l'obiettivo è evitare che saturiamo Vercel**» (refusi corretti): `REGOLE_COMUNI.md` sezione 7, nessun agente: lo fa un lavoro di GitHub.

## 2 gennaio 2027: trovare, non indovinare
* In chat, 11:59 UTC (dettato, testo suo): «volevo farti un commento, perché ho visto che le altre 2 sessioni continuano, è come se facessero delle proposte sempre molto conservative, cioè sempre quasi al risparmio [...] come con il freno a mano [...] vorrei solo essere sicuro che quando provano, quando fanno delle idee e tutto, cioè **non ci siano veramente dei limiti di forma, di ricerca, cioè l'obiettivo
  è trovare, non andare a indovinare ma a trovare**. Invece ho la sensazione che partano sempre un po' prevenute».
* Che cosa si è trovato guardando: chi cerca scriveva l'idea senza poter guardare i dati, al massimo tre versioni, con il modello medio; nel forex 129 idee con un guadagno sperato di 3 punti l'anno (mediana) e solo 8 sopra 10. Che cosa è cambiato: `REGOLE_COMUNI.md` sezione 4, «Trovare, non indovinare». L'esame e la regola di pietra restano.
* Sulla leva del conto paper di prova: «poi ti faccio sapere».

## L'elenco breve com'era in CLAUDE.md fino al 1° gennaio 2027
Copiato parola per parola quando `CLAUDE.md` è stato ridotto alle sole regole (quel file arriva da solo anche a chi cerca e a chi calcola, e diceva quali strategie erano andate bene). Le decisioni intere sono sopra, con la loro data.


* **18-19 ottobre**: autonomia — si cerca da soli, senza chiedere permessi, finché ci sono strategie valide; il paper si può usare
  per misurare (`research/programma5/REGOLE.md`, `research/programma6/METODO.md`).
* **20 ottobre**: un solo registro di tutte le prove e di tutte le idee, `research/REGISTRO.md` (coda unica nella sezione 5:
  nessuna idea si perde, ognuna o si prova o si scrive perché no).
* **21 ottobre**: si giudica sul passato di Binance; il paper è una conferma, non una condizione.
* **23 ottobre**: l'obiettivo è il profitto, con qualunque tipo di strategia (in giornata, scalping, a settimana, eventi, nuove
  quotazioni); il trading di ogni giorno non va mai lasciato indietro (`research/programma7/METODO.md`).
* **24 ottobre**: «non bocciare 0,91 se ogni anno si alza la soglia»: una strategia ogni anno positiva, con il t sopra 3 e lo
  Sharpe corretto intorno a 0,90 non si boccia → paper e demo; i soldi veri solo quando il proprietario lo chiede esplicitamente
  (`docs/backlog.md`, P26). **L'8 novembre il proprietario ha chiarito**: lo 0,90 l'ha fissato la sessione, non lui; non è un muro
  («se era di qualche punto sotto potevamo procedere, non essere così severo»): conta il profitto, sul passato e in avanti.
* **1° novembre**: niente attese fisse (né 26, né 52, né 104 settimane); i numeri vanno al proprietario ogni lunedì.
* **5 novembre**: «si cambia, e sono d'accordo miglioriamo quello che già funziona»: ogni giro delle 4 ore raccoglie i dati e
  migliora G1 (`research/programma7/MIGLIORARE_G1.md`); un'idea nuova solo con un perché forte.
* **6-7 novembre**: il capitale per i soldi veri è piccolo (250 euro, poi la prova a 1.000 USDT sul demo); eventi spenti sul demo;
  il conto vero partirà vuoto e comprerà alla mezzanotte, senza copiare a metà giornata il paper (backlog P26).
* **7 novembre**: «chi scrive una strategia non la valuta, chi la valuta non la modifica, e il passaggio di gate lo decido io»; poi
  «decidi tu il passaggio al paper, confermo niente vault e branch, valori per le prove confermati»: il **paper lo decide la sessione
  principale**; demo, soldi veri e ogni riavvio che tocca gli ordini li approva il proprietario. Nelle prove: commissioni 0,05% a
  mercato e 0,02% con ordine limite, scarto di prezzo 0,01% su BTC, ETH e SOL e 0,02% sulle altre; nessun vault per data (superato
  l'11 dicembre: torna il periodo chiuso).
* **8 novembre**: «non voglio che nessuna delle strategie ora in paper o in demo vada persa [...] devono rimanere tutte in corso»:
  G1 sul demo, G1, G1 neutra, G11, F5 ed eventi restano accese (spegnerne una solo con il suo ok; test
  `tests/test_strategie_restano_accese.py`). Il vault non si pulisce. Due agenti nuovi: chi migliora le strategie in corso e chi
  sceglie quale usare in produzione. La ricerca nuova la fanno gli agenti: la 1:1:1 (una moneta, un intervallo, una strategia) su 4
  ore e un giorno, il riesame delle prove bocciate di poco, le monete nate dopo ottobre, le idee in coda.
* **9 novembre**: «va bene sharpe»: la soglia dello Sharpe corretto per l'esame è **0,80** (proposta dell'allocatore,
  `allocazione/REGOLE.md`), con ogni anno positivo e t da 3; sotto i 500 USDT una strategia sola. La revisione di G1 del 12 novembre
  (`audits/reports/2026-11-12-G1_CONTO_VERO.md`) ricorda che le regole di G1 scritte prima dicevano 0,95: la soglia è scesa dopo il
  risultato, per decisione del proprietario.
* **11 novembre**: «non fermarti a cercarne di nuove [...] dovremmo continuare a provare cose nuove»: la ricerca nuova va avanti a
  ogni giro accanto al miglioramento di G1 (strategy-scout propone, strategy-researcher esegue, backtest-auditor giudica); le aree del
  repository separate (`AREE.md`).
  Lo stesso giorno: lo Sharpe corretto si calcola contando le **famiglie di prove simili** (`research/programma6/asticella.py`), non le
  prove una per una; la miscela F5 + M7 + K2 (prova 28, PASS tecnico al riesame) si misura a tavolino ogni settimana, senza ritocchi.
* **21 novembre**: «voglio che abbandoni le ricerche classiche, standard da manuale [...] inizia a pensare totalmente fuori dagli schemi come
  un AI farebbe»:
  la ricerca nuova pensa **anche** fuori dagli schemi (corretto l'11 dicembre: il divieto delle idee da manuale era una lettura sbagliata); un'intelligenza artificiale chiamata a consumo che decide entrate e
  uscite è un'area a sé (`trader_ai/`, sessione «trading AI», prima a soldi finti simulati). Le strategie in corso restano; le regole
  dell'esame non cambiano (`docs/decisioni_del_proprietario.md`).
* **22 novembre**: «perché aspetti il mio via libera, le idee le devi provare in automatico»: le idee nuove si provano da sole con il
  flusso di sempre; si aspetta il proprietario solo per spese, registrazioni a servizi esterni, demo, soldi veri, riavvi e spegnimenti, e
  quando fa una domanda (prima si risponde).
* **23 novembre**: «Sì scrivilo»: il «Sharpe corretto» è una **probabilità che non sia fortuna** (soglia 0,80); ogni strategia si
  giudica con lo sconto per le prove **una volta sola, quando viene scelta** (G1: prova 57, 0,945), poi solo in avanti; le prove nuove con
  il conto di oggi (`research/programma6/ANALISI_SHARPE_CORRETTO.md`).
* **23 novembre**: il trading AI (`trader_ai/`) gira su **un conto demo di Binance suo** (1.000 USDT, separato da G1) con
  **Opus 5.5** e un **tetto di 5 euro al giorno** controllato nel codice; conto e chiavi li crea il proprietario; sessione «trading AI» riaperta.
* **25 novembre**: «metti F5 come candidata per il conto piccolo»: il conto vero (spento) eseguirà **F5** al posto di G1; il demo resta
  su G1 e nessuna strategia si spegne.
* **27 novembre**: «l'esame delle prove due modi di contare un pò più giusti usali»: dispersione V simmetrica e settimane efficaci (t
  robusto) insieme, la regola di prima accanto; le prove già viste che ora passano vanno dal revisore prima del paper. Riavvio del bot con
  le correzioni dell'audit approvato (il vecchio sistema smette di girare nel bot).
* **28 novembre**: «se mi dici che con 250USD è meglio G1 procedi»: il conto vero (spento) torna a **G1** al posto di F5, capitale
  il saldo vero dei future di Binance (circa 250 USDT, letto dal bot, sotto un tetto di sicurezza); prima dell'accensione le revisioni
  e la sua richiesta esplicita.
* **3 dicembre**: «F5 performò sempre meglio di G1 per cui nel caso in live andremo con quella e partiremo con 1k live»: il conto vero
  (spento) torna a **F5** con il saldo letto da Binance; il demo resta su G1. «sono sorpreso che non hai mai riprovato
  con indicatori, supporti residenze come un vero trader»: i supporti e le resistenze diventano la prova 171.
  Poi: «non esiste un massimo il conto vero userà sempre il valore presente su Binance future per USDT»: niente tetto (solo un limite
  tecnico di 10 milioni), e i versamenti entrano alla decisione dopo, senza chiudere niente.
* **7 dicembre**: «Si cambia a 300% per F5 e G1 [...] Non è meglio cambiare tutte le strategie attuali a 300%? Come se fino a ieri era
  200 e da oggi 300»: G1, G1 neutra, G11 e F5 (paper, demo e conto vero spento) passano dal 200% al **300%** (ogni lato 150% del valore;
  prove 158, 174 e il capitale finale del 6 dicembre); i limiti salgono di 1,5 volte (somma dei pesi 3,0 sul conto vero e 3,5 sul demo,
  90% per moneta). Gli eventi restano com'erano. Dalla prima decisione dopo il riavvio (G1 a mezzanotte, F5 il lunedì).
* **11 dicembre**: «io ti ho solo chiesto di pensare anche fuori dagli schemi, non SOLO [...] le tue idee devono venire anche da fonti come
  papers, books, forum oppure inventarle tu»: le idee nuove vengono da ogni fonte (studi, libri, forum di trader, dati, idee inventate dalla
  sessione; dal 12 dicembre anche i video), da manuale e fuori dagli schemi, in ordine di guadagno atteso (`docs/leve_di_profitto.md`,
  `.claude/agents/strategy-scout.md`).
  Lo stesso giorno, **il periodo chiuso**: le prove dalla 184 si calcolano e si giudicano solo fino al 31 dicembre 2024; dal 1° gennaio 2025
  il periodo resta chiuso per ogni idea e si apre una volta sola per la prova che ha passato esame e revisione, con lo stesso codice, prima
  del paper o del demo (`research/VAULT.md`, `research/src/vault.py`, `tests/test_vault.py`).
* **7 dicembre (azioni)**: «non è lo scettico [...] ma i dati che devono dirci se una strategia è valida oppure no»: nessuna idea si
  scarta prima del calcolo con una stima; ogni idea si prova sui dati, e resta senza prova solo se il dato non esiste (scritto quale e
  quanto costa). Le 72 idee delle azioni scartate senza dati si riaprono. Vale come principio per ogni area.
* **8 dicembre (azioni)**: «Se l'abbiamo sistemato sulle crypto perché qui no?»: lo Sharpe corretto delle azioni si conta come quello delle
  crypto dal 27 novembre (dispersione simmetrica, giorni efficaci), soglia 0,80; la regola di prima accanto; le prove già fatte si ricontano
  e quelle che passassero vanno dal revisore (oggi: `stock/ricerca/giudizio.py`).
* **11 dicembre (azioni)**: «l'asticella deve sempre rimanere stabile [...] ogni nuova idea deve vedere solo i propri dati chiusi»,
  «Sì procedi»: niente sconto per il numero delle prove; un'idea passa se batte lo SPY con probabilità almeno 0,80 sui suoi dati del
  2016-2024 e poi batte lo SPY anche sui suoi dati chiusi (2025-settembre 2026); il revisore controlla il programma, non l'idea
  (oggi: `stock/VAULT.md` e `stock/README.md`; dal 29 dicembre contano solo le versioni della prova stessa).
* **12 dicembre**: «La proposta su BFUSD per ora scartala [...] io sto cercando strategie come F5 dove ho punti percentuale ogni giorno»:
  l'interesse sulla garanzia è scartato; le proposte del mattino mettono prima le strategie che rendono punti percentuali, poi i ritocchi
  dei costi; anche i video sono una fonte di idee (`docs/leve_di_profitto.md`, `.claude/agents/strategy-scout.md`). Lo stesso giorno: «si
  parte al 300%»: il conto vero (spento) partirà con F5 al 300%, non al 200% proposto dalla revisione dell'8 dicembre; dopo uno stop
  riparte da solo il lunedì dopo; lo scout cerca idee «almeno due volte al giorno» (giri delle 08:17 e delle 20:17).
  La sera: «devi per forza trovare qualcosa per fare bene quando il mercato sale, in pratica altre strategie»: priorità alle strategie che
  guadagnano nei rialzi per un motivo proprio, da affiancare a F5; il periodo chiuso aperto per la prova 205 (F5 + 20% Bitcoin) anche
  sotto l'esame, per sua scelta.
* **15 dicembre**: «il conto vero si apre a gennaio; da qui a fine anno devi trovare altre strategie o migliorare quelle attuali: questo è
  il tuo obiettivo finché non ce la fai»: il progetto in corso fino al 31 dicembre è questo (`docs/SESSION_STATE.md`).
  Lo stesso giorno, **la regola delle compagne**: una strategia che perde in qualche anno va bene se, accanto a F5 o G1 con quote fisse, batte
  la base da sola e la base + 20% Bitcoin, anche su un periodo diverso; «prima di qualsiasi decisione fammi vedere i risultati» (prova 224).
* **16 dicembre**: «va bene che il revisore deve fare challenge, ma non è che ha l'obbligo di smontare tutto», poi «sì fai i tre cambi al
  revisore»: il revisore dice se un risultato è vero o falso (non «dimostra che è falso»), scrive «cosa regge» con lo stesso spazio dei
  problemi, e spiegare da dove viene un guadagno non è un difetto; la checklist resta intera (`.claude/agents/backtest-auditor.md`).
* **25 dicembre**: «per gennaio aspettiamo possiamo partire anche dopo preferisco avere più dati da confrontare»: cade la data del 4 gennaio
  2027; il conto vero resta spento finché lo dice lui, nessuna strategia è scelta; paper e demo avanti, il confronto ogni lunedì.

* **27 dicembre**: «basta terzi conti demo [...] fai in modo che i conti paper siano esattamente replicanti quelli del demo, così ogni volta
  non devo aprire un conto demo»: **non si chiedono più conti demo nuovi**. Ogni strategia ha un conto paper da 1.000 USDT con lo stesso
  codice dei due demo contro una borsa finta, dal 28 dicembre («Riavvia il bot ed accendi») con prezzi, monete e funding del mercato vero, più due
  gemelli sui dati del demo per controllo (`bot/portafoglio/paper_come_demo.py`, `borsa_finta.py`); una strategia
  nuova entra lì. I due demo che ci sono restano, e misurano quanto la copia è fedele.
* **29 dicembre**: «dovrei vedere mesi [...] lasciando anche gli importi di partenza originali»: in dashboard **un conto solo per strategia**, con lo storico
  e gli importi di sempre; dal 28 dicembre prosegue con le regole del demo e i prezzi veri. Un cambio non nasconde e non azzera mai lo storico.
  Lo stesso giorno, **l'ordine non si salta mai**: 2021-2024 → esame e revisione → 2025-2026 → paper («errore gravissimo di processo»: il 28 dicembre le prove
  302 e 305 erano entrate nel paper senza il 2025-2026; controllo in `tests/test_paper_dopo_il_periodo_chiuso.py`, regola in `research/VAULT.md`).
  Poi: «voto minimo resta lo stesso»: l'esame **non conta più le altre prove** (né il numero né le famiglie; supera l'11, il 23 e il 27 novembre): ogni anno positivo, t robusto
  da 3, probabilità da 0,80 sulla sola serie della strategia (`research/programma6/ASTICELLA.md`, sezione 8). La regola di pietra vale anche per le azioni.
  La sera: «se ordini sotto non hanno passato toglile ma questa idea [...] mi piaceva, cercane altre così»: i due conti con gli ordini sotto il prezzo (prova 305) sono tolti dal
  paper e restano in dashboard con lo storico; lo scout cerca altre idee con ordini in attesa.

* **30 dicembre**: «fai in modo che la sessione stock smetta di continuare a chiedere conferma di cercare nuove idee, deve farlo sempre»: cercare e provare idee **non si chiede mai**, in ogni area (`REGOLE_COMUNI.md` sezione 1, controllo in
  `.claude/hooks/controllo_domande.py`). Lo stesso giorno: «creare un altro agente separato sia per crypto che per stock che lavori cercando di usare le strategie in paper tutte insieme per provare a massimizzare i risultati, come se fosse un altro step del
  nostro flusso»: nasce **strategy-combiner** (il regista), un passo fra il paper e la scelta del capitale (`REGOLE_COMUNI.md` sezione 4b, `research/insieme/`). Gli ordini sotto il prezzo restano fuori dal paper (tolti il 29).
  La sera, dopo la dashboard nuova: «ogni sezione abbia la propria dignità senza ripetizione di informazioni» (Strategie: come vanno tutte; Dettagli: il confronto e una alla volta; Agenti; Domande per te; Archivio); «vedo che c'è allocatore e miglioratore fermi»: **strategy-improver lavora ogni giorno** nel giro
  delle 08:17, un passo vero alla volta; l'allocatore resta il lunedì. «Se una strategia passa 2021-2024 **apri in auto, non chiudere**»: dopo l'esame e il PASS del revisore il 2025-2026 si apre senza chiedere, i controlli in più informano e non bloccano (`research/VAULT.md` regola 4). «Se hai delle domande per me
  **mettile nella Dashboard**»: ogni domanda in attesa va anche in `domande/crypto.json` (`domande/README.md`).

* **31 dicembre**: «le due sessioni crypto e stock devono seguire stessi processi, protocollo, agenti e modi di lavorare, quello che cambia possono essere solo gli agenti scout e ricercatore [...] per essere specifici del settore»: sei agenti uguali per tutti, due per settore (`strategy-scout`, `strategy-researcher` per le crypto; `-azioni` per le azioni),
  la scheda di ogni area in `REGOLE_COMUNI.md` sezione 5b, incarichi fissi in `research/INCARICHI.md`, il controllo ogni lunedì con `python3 -m scripts.parita_aree`. Le decisioni sulle azioni dal 15 al 30 dicembre sono in `docs/decisioni_del_proprietario.md`.
  Poi: «per quanto riguarda gli anni metti per ora **nessuno in perdita**»: nell'esame delle prove nuove ogni anno in guadagno, per le crypto e per le azioni.

Da `REGOLE_COMUNI.md`, tolti lo stesso giorno: G1 ha perso 996 giorni su 2.156 sul passato. Eccezioni sugli anni in perdita decise dal proprietario il 31 dicembre 2026: per le azioni la 176, la regola sul VIX, la 20 e il conto insieme («Ok solo queste 4», 13:02 UTC); per le crypto «Eventi» («No, Eventi resta accesa»).
