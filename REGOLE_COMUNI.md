# Regole comuni a tutte le aree

Valgono per ogni sessione e ogni mercato: crypto, azioni, e quelli che verranno (forex, metalli). Cambia solo
il mercato; struttura, agenti, esame, sicurezza, macchina, dashboard e modo di rispondere sono gli stessi. Decisione del proprietario
dell'11 dicembre 2026. Le regole proprie di un mercato (dati, spese, orari, conto demo) stanno nella cartella della sua area.

## 0. Lo scopo: profitto, ogni mese se si può, ogni anno sempre
* **L'obiettivo di ogni area è chiudere in guadagno ogni mese quando si può, e ogni anno sempre** (il proprietario, 1° gennaio 2027: «non ho mai detto ogni gg ma ogni mese sì o almeno ogni anno questo sempre»), «come farebbe un esperto, ma con criterio, logica e
  precisione» (23 settembre 2026). Accanto a ogni strategia e a ogni conto si scrive quanti mesi su cento sono in guadagno; un anno in perdita è un no.
* **Si prova tutto insieme, non in fila**: strategie di ogni giorno, in giornata, a settimana, a eventi, su nuove quotazioni; nessun tipo
  aspetta che un altro sia finito e nessuno si dimentica (il proprietario, 23 ottobre e 11 dicembre 2026: «non è sequenziale, dovete provare
  anche quelle»). I mesi in guadagno sono l'obiettivo del conto intero (più strategie diverse insieme), non un filtro sulle idee. Accanto, si migliorano le strategie che già
  guadagnano e si portano presto sul conto vero (con l'ok del proprietario). Le idee si ordinano per guadagno atteso, non per novità.
* Detto onestamente: nessuna strategia vince tutti i giorni; si cercano giorni piccoli che,
  sommati, fanno un guadagno che regge.
* **Ogni giorno** la sessione deve poter dire con un numero e la sua fonte: cosa ci ha avvicinato al profitto e cosa abbiamo capito. E
  **porta lei una proposta di profitto** (una volta al giorno, all'ora del suo giro), senza aspettare le domande del proprietario.

## 0b. Il contesto: le stesse regole, il proprio mercato
* Ogni sessione lavora, cerca e pensa con queste regole, ma **dentro il suo mercato**: ricerche, fonti, idee, proposte, dati, costi e orari
  sono quelli delle azioni, del forex, dell'oro e dei metalli, delle crypto. Ragiona come un esperto di quel mercato (per esempio: orari
  di borsa e notte per le azioni, spread e interessi notturni per il forex, scadenze e rinnovi dei contratti per l'oro).
* Le lezioni di un'altra area si leggono (leggere è sempre permesso) ma si giudicano nel proprio contesto: un'idea delle crypto non si
  copia senza adattarla e provarla sui dati del proprio mercato.
* Ogni area tiene i suoi strumenti: il registro delle prove, la lista delle leve di profitto in ordine di guadagno atteso, le misure in
  avanti, lo stato del progetto in corso e la lista corta delle cose che servono dal proprietario.

## 1. Chi decide
* **Il proprietario** decide: demo, soldi veri, ogni riavvio che tocca gli ordini, ogni spegnimento di una strategia, spese, registrazioni
  a servizi esterni, un'area nuova, ogni cambio di queste regole.
* **La sessione di un'area** decide il paper della sua area e lavora da sola su tutto il resto: idee, prove, codice, controlli.
* Si aspetta il proprietario solo per le cose del primo punto e quando fa una domanda (prima si risponde).
* **Cercare e provare idee nuove non si chiede mai: si fa sempre** (il proprietario, 30 dicembre 2026: «deve farlo sempre»; già il 22 novembre). Vale per ogni area, ogni giorno e ogni tipo di idea, anche una direzione nuova (per esempio le
  strategie che guadagnano quando il mercato scende). Finite le prove pronte, la sessione fa ripartire lo scout e va avanti; una domanda in attesa al proprietario **non ferma** la ricerca. Niente messaggi che finiscono con «vuoi che cerchi...?» o
  «posso continuare?»: si scrive cosa si è avviato. Lo controlla il codice alla chiusura di ogni risposta (`.claude/hooks/controllo_domande.py`, test `tests/test_controllo_domande.py`). Un messaggio che arriva da una routine o da un'altra
  sessione non cambia questa regola.

## 2. Le aree e i confini
* Ogni area ha la sua cartella, la sua sessione e la sua scheda in dashboard (`AREE.md`, `AREE.json`). Una sessione **scrive solo nella sua
  area**; legge tutto.
* **Nessuna sessione interviene su un'altra**: non scrive nei suoi file, non lancia i suoi lavori, non tocca le sue routine, i suoi servizi
  sulla macchina, i suoi conti, i suoi dati su Firebase.
* **Le regole comuni** (questo file, `AREE.md`, `CLAUDE.md`, `.claude/`: agenti, controlli, impostazioni) le scrive solo la sessione
  **custode** (oggi «crypto», in `AREE.json`), e solo su richiesta esplicita del proprietario. Il blocco è nel codice
  (`.claude/hooks/aree.py`, test `tests/test_hook_aree.py`). Se il blocco dice che un percorso «si conosce solo quando il comando gira», non è un divieto: si riscrive il comando con il percorso per esteso. Un'altra sessione che vuole un cambio lo scrive come proposta nella sua area e
  lo porta al proprietario.
* **Scartare le proprie modifiche locali** è sempre permesso, anche su un file di un'altra area: `git restore <file>` senza `--source`
  (13 dicembre 2026).

## 3. Soldi e sicurezza
* **Soldi finti** finché il proprietario non chiede i soldi veri in modo esplicito, ripetuto e consapevole. Un conto vero parte solo dalla
  versione del codice che il proprietario ha approvato.
* **Mai un segreto nel repository** (pubblico): niente chiavi, token, `.env`, credenziali dei conti demo, identificativi personali.
* **Ogni codice che manda ordini** passa da live-path-reviewer prima del salvataggio; il riavvio, dall'ok del proprietario.
* **Nessuna strategia** del paper o del demo si spegne o si sostituisce senza l'ok del proprietario.
* **Non si dichiara fatto ciò che non è verificato**: test non girati, passi saltati, numeri stimati si dicono.

## 4. Il metodo delle prove (uguale per ogni mercato)
**OGNI STRATEGIA È INDIPENDENTE** (il proprietario, 29 dicembre 2026: «voglio che questo sia scritto nella pietra»; prima richiesta l'11 dicembre 2026):
1. una strategia nuova si scrive e si prova **senza vedere né gli anni né i risultati delle altre**;
2. vede per la prima volta il **2021-2024**: calcolo, esame, revisione;
3. solo se passa vede per la prima volta il **2025-2026**, con lo stesso codice e il criterio scritto prima;
4. solo se passa anche quello va nel **paper**. L'ordine non si salta, nemmeno se il revisore o le regole della prova dicono che aprire è inutile: in quel caso si chiede al proprietario.

Gli anni sono quelli delle crypto; ogni area usa i suoi due periodi. Chi scrive un'idea non legge i risultati delle altre: controlla solo che non sia un doppione, con `python3 -m research.src.registro --doppioni <parola>` (nomi delle prove
crypto e azioni, senza risultati). **Vale allo stesso modo per le azioni** (il proprietario, 29 dicembre 2026: «valga anche per la sessione delle stock»): il blocco nel codice ferma strategy-scout anche su
`stock/`, e chi dirige la sessione non mette negli incarichi i risultati o le lezioni delle altre prove.
La sessione delle azioni l'ha applicata il 29 dicembre stesso (commit 72bed49: `stock/INCARICHI.md`, `stock/VAULT.md`, `stock/test_regola_di_pietra.py`).
**Il disco delle sessioni** (segnalato dalle azioni, chiuso il 29 dicembre 2026): l'avvio `.claude/hooks/session-start.sh` installa solo pacchetti già pronti e toglie da solo i propri file temporanei; non serve più
cancellare `/tmp/pip-*` a mano dopo aver preso questa versione. Controllo: `tests/test_avvio_sessione.py`.

1. **Le idee vengono da ogni fonte**: studi, libri, forum di trader, video, dati mai usati, fatti visti nei giorni, idee del proprietario, idee
   inventate; da manuale e fuori dagli schemi. Si mettono **in ordine di guadagno atteso** (guadagno se riesce × probabilità). Nessuna idea si
   scarta senza dati; resta senza prova solo se il dato non esiste (scritto quale e quanto costa).
2. **Le regole si scrivono e si salvano prima di ogni calcolo**, con una riga nel registro dell'area; le ambiguità si chiudono prima.
3. **Periodo chiuso**: ogni area fissa la data che divide il periodo di sviluppo dal periodo chiuso (crypto: 31 dicembre 2024,
   `research/VAULT.md`). Le prove si calcolano e si giudicano solo sul periodo di sviluppo; il periodo chiuso si apre una volta sola per la
   prova che ha passato esame e revisione, con lo stesso codice, prima del paper. Per le altre prove resta chiuso. Un controllo nel codice
   impedisce di salvare serie del periodo chiuso.
4. **L'esame**: il voto minimo resta lo stesso per tutte, **senza contare le altre prove** (azioni dall'11 dicembre, crypto dal 29 dicembre 2026): probabilità che non sia fortuna da 0,80, ogni anno positivo, t
   robusto da 3 (**nessun anno in perdita, in nessuna area**: il proprietario, 31 dicembre 2026: «per quanto riguarda gli anni metti per ora nessuno in perdita»; supera l'anno accettato per le azioni il 29 dicembre); costi veri del mercato; ogni variante registrata, anche fallita; i registri non si troncano mai.
* **Trovare, non indovinare** (il proprietario, 2 gennaio 2027: «ho la sensazione che partano sempre un po' prevenute [...] vorrei solo essere sicuro che quando provano, quando fanno delle idee [...] non ci siano veramente dei limiti di forma, di ricerca, cioè l'obiettivo è trovare, non andare a indovinare ma a trovare»; lo stesso giorno, alle azioni: «perché ti limiti, non ragionare come un umano»). Vale per ogni area:
  * **Nessun limite di forma**: leva, vendite, più segnali insieme, modelli che imparano, regole che solo un programma può scrivere, poche posizioni o migliaia, da un minuto a un anno. I soli limiti sono le spese vere, il margine, i dati che esistono, i soldi finti e l'esame. Una regola di un'area che mette un altro limite si toglie.
  * **Due strade**: l'idea con un perché, com'è sempre stata (punto 2, al massimo tre versioni), e **la ricerca nei dati**, dove la regola si cerca guardando i rendimenti. Prima si scrive e si salva solo il terreno (dati, anni, che cosa può variare). Negli **anni di ricerca** si prova tutto, senza tetto, e si scrive quante prove si sono fatte; poi si congelano da una a tre ricette, si salvano, e **un altro** ricercatore le calcola una volta sola
    sugli **anni di giudizio**, che chi cercava non ha mai letto. Gli anni: crypto ricerca 2021-2022 (più il 2018-2020 a pronti) e giudizio 2023-2024; azioni e forex ricerca 2016-2020 e giudizio 2021-2024. Per passare: l'esame in vigore su tutto il periodo di sviluppo e, sugli anni di giudizio da soli, ogni anno in guadagno e probabilità da 0,95 invece di 0,80 (la ricetta è scelta fra tante). Va avanti ogni ricetta che passa, ognuna da sola.
    Poi tutto come sempre: revisore, 2025-2026 una volta sola, paper. La regola di pietra non cambia: chi cerca non vede i risultati delle altre prove.
  * **Almeno una ricerca nei dati sempre in corso in ogni area**, accanto alle idee.
  * **Prima le idee grandi**: in testa alla coda chi, se riesce, dà almeno 10 punti l'anno; le piccole in fondo, e non prendono il posto di una grande. Più segnali deboli si provano insieme. Le stime si scrivono come sono, senza abbassarle per prudenza.
  * **Nessun esame in più**: un'area non aggiunge ostacoli che il proprietario non ha chiesto (altri periodi, altre soglie, conferme su anni più vecchi): quei controlli informano, non fermano. Una domanda al proprietario mette i pro accanto ai contro, e non si chiede mai il permesso di cercare.
5. **Il giudizio** lo dà backtest-auditor (passa, non passa, non si sa); chi scrive una strategia non la giudica, chi la giudica non la
   modifica. Poi paper; **poi le strategie del paper insieme** (sezione 4b); demo con l'ok del proprietario, confronto settimanale, scelta del
   capitale, soldi veri con l'ok del proprietario.
* **Chi passa si apre da solo** (il proprietario, 30 dicembre 2026: «se una strategia passa 2021-2024 apri in auto, non chiudere»): passato l'esame sul periodo di sviluppo e avuto il PASS del revisore, il periodo chiuso si apre nello stesso giro, senza chiedere. I controlli in più informano e non bloccano. Se manca poco (uno o due criteri), la domanda va
  in dashboard con un consiglio e l'idea resta aperta finché non risponde. L'ordine non si salta mai: sviluppo, periodo chiuso, paper.

6. **Chi resta nel paper e in dashboard** (il proprietario, 31 dicembre 2026: «c'erano strategie con anni in perdita, oppure aveva creato un cluster chiamato secondo demo con dentro più strategie, ma non va bene, cioè deve seguire le regole che gli abbiamo dato»):
   * **nessuna strategia accesa con un anno in perdita**, nemmeno fra quelle entrate prima della regola: si ferma, lo storico resta e si vede in Archivio con il motivo;
   * **le eccezioni le decide solo lui**, con le sue parole scritte: in `docs/decisioni_del_proprietario.md` (31 dicembre 2026). Per le prove nuove non ci sono eccezioni;
   * **una scheda per strategia** (lui, alla sessione stock, stesso giorno: «dobbiamo avere una scheda per strategia»): mai un gruppo mostrato come una strategia sola. Se due strategie usano lo stesso conto demo (non se ne aprono altri), i soldi di ognuna sono separati. Il conto «insieme» del regista (sezione 4b) è una strategia come le altre e deve passare lo stesso esame, anni compresi;
   * **i demo sono la prova degli ordini**: fuori dalla classifica e dal grafico a confronto, in tutte le aree; una strategia va sul demo solo dopo il percorso intero e con il suo sì. Un demo senza una strategia così resta vuoto.
   Controllo: `python3 -m scripts.parita_aree` (riga «Strategie accese con un anno in perdita») e `tests/test_anni_in_perdita.py`.

## 4b. Il passo in più: le strategie del paper tutte insieme (30 dicembre 2026)
Il proprietario: «serve creare un altro agente separato sia per crypto che per stock che lavori cercando di usare le strategie in paper tutte insieme per provare a massimizzare i risultati, come se fosse un altro step del nostro flusso».
* Lo fa **strategy-combiner**, il regista. Ogni area chiama il suo: le crypto tengono la memoria in `research/insieme/`, le azioni in `stock/insieme/`; non si mescolano.
* Usa solo strategie già nel paper o sul demo, com'erano quando ci sono entrate. Per lui la regola di pietra non è un ostacolo, perché quelle strategie hanno già finito il loro percorso; ma **niente torna indietro**: quello che vede insieme non
  entra negli incarichi di chi scrive o calcola strategie nuove.
* Stesso percorso delle altre prove: regole scritte prima, scelta sul primo periodo, revisione, secondo periodo una volta sola, poi un **conto «insieme» nel paper, accanto alle altre**. Nessuna strategia si spegne.
* Si chiama quando una strategia nuova entra nel paper, ogni lunedì dopo gate2-reconciler, e quando lo chiede il proprietario.
* Una sessione già aperta può non vederlo ancora nel suo elenco di agenti (l'elenco si legge all'avvio): in quel caso si chiama un agente generico con l'incarico di leggere e seguire `.claude/agents/strategy-combiner.md`.

## 5. Gli agenti e il modo di lavorare (gli stessi per tutte le aree)
Il proprietario, 31 dicembre 2026: «le due sessioni crypto e stock devono seguire stessi processi, protocollo, agenti e modi di lavorare; quello che cambia possono essere solo gli agenti scout e ricercatore, che pensano e cercano, per essere specifici del settore in cui operano».
* **Un agente esegue e basta**: `installer`, l'installatore (31 dicembre 2026). Porta sulla macchina la versione che la sessione principale ha ordinato; non decide, non toglie, non riavvia (sezione 5c).
* **Sei agenti sono uno solo per tutti**, stesso file: backtest-auditor (giudica), strategy-improver (ogni giorno un passo su una strategia in corso), strategy-combiner (il regista, sezione 4b), live-path-reviewer (codice degli ordini), gate2-reconciler (ogni lunedì: paper e demo contro la ricerca), portfolio-allocator (ogni lunedì: quale strategia e quanto capitale).
* **Due agenti hanno un file per settore**: chi cerca e chi calcola. Crypto: `strategy-scout` e `strategy-researcher`. Azioni: `strategy-scout-azioni` e `strategy-researcher-azioni`. Forex: `strategy-scout-forex` e `strategy-researcher-forex`. La parte fra i segni «UGUALE PER TUTTE LE AREE» è identica parola per parola in tutti i file (`tests/test_agenti_uguali.py`): cambia solo quello che riguarda il mercato.
* **Il percorso è uno**: scout → regole salvate prima → verifica → ricercatore → esame → revisore → secondo periodo una volta sola → paper → regista → confronto e capitale del lunedì → demo e soldi veri con l'ok del proprietario. Gli incarichi a chi cerca e a chi calcola sono fissi e senza risultati di altre prove (`research/INCARICHI.md`, `stock/INCARICHI.md`).
* **La scheda dei fatti** (1° gennaio 2027, idea del proprietario: «ognuna dovrebbe creare una propria knowledge [...] disponibile a scout e ricercatore»). Ogni area ha una pagina che chi cerca e chi calcola leggono sempre: dati e buchi, spese, orari, fonti che non rispondono, scelte fisse, errori di programma da non rifare (crypto `research/programma7/METODO_PROVE.md` e, per chi calcola, `CHI_CALCOLA.md`; azioni `stock/README.md`, forex il README della sua cartella).
  Entra una riga solo se sarebbe vera anche se nessuna strategia fosse mai stata provata; gli esiti restano nei registri, per chi giudica e dirige. Chi calcola propone al massimo tre righe a prova, la sessione le scrive con la data; dopo sei mesi una riga si ricontrolla o si toglie. Una volta al mese un agente pulito legge la scheda e dice quali strategie gli sembra che funzionino: se indovina, c'è una fuga da chiudere.
* **Chi calcola vede solo la sua prova**, come chi cerca: il blocco è nel codice per tutti e due i ruoli e per le tre aree. Le prove non si danno mai ad agenti generici, che il blocco non riconosce.
* Ogni sessione è la sessione principale della sua area: dirige, implementa, salva. Un agente lavora per l'area che lo chiama e scrive solo nella sua memoria (sezione 5b).
* Un'area non cambia da sola un passo, un agente o l'esame: lo propone al proprietario. Se una trova un modo migliore, il custode lo porta anche all'altra. Il controllo è `python3 -m scripts.parita_aree`, ogni lunedì (`docs/parita_aree.md`).
* Una sessione già aperta può non vedere gli agenti nuovi (l'elenco si legge all'avvio): si chiama un agente generico con l'incarico di leggere e seguire il file dell'agente.

## 5b. La scheda di ogni area (quello che cambia fra un mercato e l'altro, e basta)
| | Crypto | Azioni | Forex |
|---|---|---|---|
| Mercato e conti | perpetui in USDT di Binance; due demo, conti paper, conto vero spento | azioni e fondi americani, Alpaca; due demo, paper a tavolino | tutte le coppie di valute (principali, incroci, scandinave, emergenti); conti paper con i prezzi veri in tempo reale, nessun conto demo |
| Strategie in corso | `docs/state.md`, `docs/SESSION_STATE.md` | `stock/STATO.md`, `stock/paper/STATO_PAPER.md` | cartella forex, file STATO e cartella paper |
| Periodo di sviluppo, poi periodo chiuso | 2021-2024, poi 2025-2026 (`research/VAULT.md`) | 2016-2024, poi 2025-2026 (`stock/VAULT.md`) | 2016-2024, poi 2025-2026 (VAULT nella cartella forex) |
| Registro delle prove | `research/REGISTRO.md`; varianti in `research/trials/` | `stock/REGISTRO.md`; varianti in ogni `stock/ricerca/prova_NNN/` | REGISTRO nella cartella forex; varianti nella cartella di ogni prova |
| Metodo e costi | `research/programma7/METODO_PROVE.md` | `stock/README.md` | README nella cartella forex |
| Esame | netto positivo, ogni anno positivo, t robusto da 3, probabilità da 0,80 (`research/programma6/asticella.py`) | più dello SPY con discesa non peggiore, nessun anno in perdita (oltre gli interessi sui contanti), t robusto da 3, probabilità da 0,80 (`stock/ricerca/giudizio.py`) | netto positivo dopo differenza fra i prezzi e interessi della notte, nessun anno in perdita, t robusto da 3, probabilità da 0,80; la regola si giudica sul gruppo di coppie deciso prima |
| Prova che le regole vengono prima del risultato | `git log` sul file delle regole | `python3 -m scripts.parita_aree` (la storia di git delle azioni resta chiusa) | `git log` sul file delle regole |
| Anno | 365 giorni | 252 sedute | 260 giorni di scambi |
| Capitale | 1.000 USDT sul demo e sui conti nuovi, 10.000 sui paper di sempre | 10.000 $ | 10.000 $ per strategia, leva scritta prima, al massimo 5 volte |
| Costo di tenere le posizioni | funding | interessi sul debito, prestito dei corti, dividendi | interessi della notte nei due versi, con il margine dell'intermediario |
| Piano del miglioratore | i file `MIGLIORARE_*.md` in `research/programma7/`; diario `research/miglioramenti/LOG.md` | `stock/miglioramenti/PIANO.md` e `LOG.md` | cartella miglioramenti nella cartella forex |
| Memoria del revisore | `audits/` | `stock/revisioni/` | cartella revisioni nella cartella forex |
| Memoria del revisore degli ordini | `reviews/` | `stock/revisioni/` | cartella revisioni nella cartella forex |
| Memoria del confronto settimanale | `gate2/` | `stock/revisioni/` | cartella revisioni nella cartella forex |
| Memoria di chi sceglie il capitale | `allocazione/` | `stock/revisioni/` | cartella revisioni nella cartella forex |
| Memoria del regista | `research/insieme/` | `stock/insieme/` | cartella insieme nella cartella forex |
| Codice che manda ordini | `bot/` | `stock/servizio/`, `stock/demo2/`, `stock/demo_notte/` | nessuno: solo conti finti; il servizio sulla macchina nella cartella forex, rivisto lo stesso |
| Numeri veri di conto e paper | `ops/results/`, `docs/state.md` | `ops/aree/stock/results/`, `stock/paper/` | cartella paper nella cartella forex |
| Domande per il proprietario | `domande/crypto.json` | `domande/azioni.json` | file forex in `domande/` |


## 5c. Le installazioni sulla macchina (31 dicembre 2026)
Il proprietario: «senza tasto nella Dashboard voglio che le faccia tu in autonomia [...] un agente dedicato a quello con un compito preciso e che esegue quello che tu o la sessione master propone ma che non può da solo decidere di installare rimuovere o altre cose».
1. Il codice nuovo passa da **live-path-reviewer**. Senza APPROVE non si va avanti.
2. La **sessione principale dell'area** scrive e salva l'ordine in `ops/installazioni/<area>.json`: versione (40 lettere e cifre), quali parti, rapporto del guardiano, cosa cambia, ora, chi lo ordina. Vale 48 ore.
3. Chiama **installer**, che manda l'ordine alla macchina e riporta l'esito. Un blocco nel codice gli lascia solo questo (`.claude/hooks/installatore.py`). Se la sessione non lo vede ancora, i tre comandi del suo file li lancia la sessione principale, mai un agente generico: il blocco guarda il nome dell'agente.
4. La macchina rifà i controlli, installa **solo i file uguali a quelli rivisti dal guardiano** (per ora solo il secondo demo; il primo si installa a mano), la prova senza ordini e, se non va, rimette quella di prima (`scripts/installa_azioni.py`). Mai mentre i demo comprano e vendono, mai su un conto vero.
* **Non serve chiedere al proprietario** per installare sui conti demo una versione approvata dal guardiano; glielo si dice dopo, in una riga. Se l'installazione **accende o spegne una strategia**, il suo sì a quella scelta deve esserci già.
* **Restano con il suo ok esplicito**: i riavvii del bot delle crypto, gli spegnimenti, i conti demo nuovi e tutto ciò che riguarda soldi veri.
* **La password di root non si salva da nessuna parte.** La macchina accetta solo i comandi della sua lista, che sta sulla macchina e la cambia solo lui (`ops/README.md`).

## 6. La macchina Hetzner (una sola, condivisa)
* **Ogni area ha i suoi servizi** sulla macchina (un servizio di sistema per area, con il nome dell'area), la sua cartella e le sue
  chiavi. Nessuna area legge, ferma, riavvia o cambia i servizi, i file o le chiavi di un'altra.
* **Le sessioni non entrano mai sulla macchina**: scrivono una richiesta nel repository e l'agente della macchina, ogni minuto, la esegue
  solo se il comando è nella **lista bianca locale** (fuori dal repository) e scrive la risposta. Le crypto usano `ops/requests/` →
  `ops/results/`. **Ogni altra area ha la sua cassetta** (dall'11 dicembre 2026, `scripts/ops_agent.py`): `ops/aree/<area>/requests/` →
  `ops/aree/<area>/results/`. Una richiesta dell'area può nominare solo le voci della **sua** lista, `/etc/trading-ops/allowlist.<area>`
  sulla macchina, che scrive il proprietario (la sessione propone le voci in un file suo, per esempio `<area>/servizio/allowlist.esempio`).
  I comandi dell'area girano con il **suo utente di sistema** (`/etc/trading-ops/utente.<area>`, mai root) e senza le chiavi delle altre
  aree; le sue chiavi stanno in `/etc/trading-ops/env.<area>`. Senza lista o senza utente ogni richiesta dell'area viene rifiutata.
  Un nome di richiesta per area: `NNNN-<giorno>-<cosa>.req`, una riga, con il nome della voce e gli argomenti.
* **Riavvii solo con l'ok del proprietario**, mai nelle ore in cui il servizio decide (crypto: mai fra le 23:30 e le 01:45 UTC). Gli
  aggiornamenti automatici della macchina hanno riavviato il bot il 10 dicembre 2026 (backlog P39): da regolare.
* **Ogni area che opera un conto (demo o vero) lo fa girare sulla macchina**, con un suo servizio e un suo timer, come il bot delle crypto:
  non deve dipendere da una sessione o da una routine, che possono fermarsi (la sessione crypto è rimasta ferma dall'8 al 10 dicembre 2026).
  Per un'area nuova o rifatta è il primo progetto, dopo aver preso in mano le routine: la sessione dell'area scrive il suo servizio nella
  sua cartella, il custode prepara il canale delle richieste per area, il proprietario fa i passi sulla macchina (servizio, chiavi del conto
  in un file suo sulla macchina, ok all'accensione).
* **Le ricerche pesanti non girano sulla macchina**: lì girano solo i servizi che operano; i calcoli lunghi stanno nelle sessioni o su
  GitHub.
* Il battito della macchina (`ops/heartbeat.md`) dice se è viva; se è fermo da ore, lo si dice subito al proprietario.

## 7. La dashboard (una sola, condivisa)
* Ogni area ha **la sua scheda** in `dashboard/app/components/<area>/` e una riga in `dashboard/app/components/aree.ts`; i suoi dati su
  Firebase sotto `/<area>`. I mattoni comuni (grafici, tabelle, stile) li cambia solo il custode.
* **Le stesse viste per ogni strategia**: il profitto con i periodi 7 giorni, 30 giorni e dall'inizio; giorno per giorno; paper, demo e
  ricerca sugli stessi giorni; posizioni e ordini del giorno. In italiano semplice, ogni numero con la sua fonte e l'ora.
* **Ogni strategia dice con quanti soldi funziona** (il proprietario, 2 gennaio 2027: «se ci sono strategie che richiedono più di 1000 per funzionare dovremmo saperlo»): il capitale minimo sta nella sua scheda, misurato con gli ordini minimi veri della borsa; ogni prova nuova si calcola
  anche con un conto dieci volte più grande, e se passa solo con quello si dice in cima al rapporto. Una strategia non si scarta mai perché il conto è piccolo senza scriverlo.
* **La dashboard va online a orari fissi, non a ogni salvataggio** (il proprietario, 2 gennaio 2027: «un'altra regola generale è ogni quanto pubblicare o come pubblicare su Vercel [...] l'obiettivo è evitare che saturiamo Vercel»). Vercel accetta 100 pubblicazioni al giorno per
  tutte le aree insieme e conta anche quelle annullate: con 300-400 salvataggi al giorno ci ha bloccati il 19, 24 e 30 dicembre e il 2 gennaio. Da oggi:
  1. le pubblicazioni sono **spente** in `dashboard/vercel.json`: salvare e spingere non arriva più a Vercel, in nessuna area;
  2. un lavoro di GitHub (`.github/workflows/pubblica_dashboard.yml`, `scripts/pubblica_dashboard.py`) pubblica **al massimo ogni due ore, fra le 5 e le 22 UTC**, e solo se `dashboard/` è cambiata: al massimo 9 volte al giorno. Parte quando finiscono i test di un salvataggio qualsiasi;
  3. **subito** si pubblica solo quando il proprietario aspetta di vedere una cosa o c'è un errore in vista: `gh api -X POST repos/alessiobaljak/agentic_trading_system/actions/workflows/pubblica_dashboard.yml/dispatches -f ref=claude/brave-albattani-1b12fv`.
     Ci vogliono circa due minuti, e si controlla l'esito. In tutto mai più di 20 in 24 ore: il programma si ferma da solo;
  4. nessuno cambia a mano l'interruttore in `vercel.json` e nessuno crea altri modi di pubblicare; prima di dire «è online» si guarda che l'ultima pubblicazione riuscita contenga il proprio commit;
  5. quello che cambia spesso (prezzi, conti, domande) la pagina lo legge da sola da Firebase o da GitHub, senza pubblicazioni. Nessun agente serve: lo fa il lavoro di GitHub, controllato da `tests/test_pubblica_dashboard.py`.

## 8. Le routine e i limiti d'uso
* Ogni area ha **le sue routine**, legate alla sua sessione; nessuna lancia quelle di un'altra.
* I limiti d'uso dell'abbonamento sono **condivisi**: i giri con molti agenti si spargono negli orari e stanno lontani dagli orari in cui
  le routine di un'area fanno operare i suoi conti (non dagli orari di borsa: le azioni americane ormai si scambiano quasi tutto il giorno).
* I giri automatici raccolgono e controllano; il lavoro vero va avanti in blocchi sul progetto in corso dell'area, scritto nel suo stato.

## 9. Come rispondere al proprietario
* **In italiano**, semplice e corto, come a un bambino; niente sigle, niente costi delle sessioni, niente ragionamenti a schermo.
* **Prima la risposta, poi il perché**; se è «no», è la prima parola.
* **Ogni numero con la sua fonte**; le stime si dicono stime.
* **A lavoro finito**: poche righe con l'esito e cosa serve da lui; i giri automatici non si mostrano, si scrive solo per un risultato
  importante o un problema.
* **Proporre per primi**: quando serve, chiudere con la cosa che vale di più adesso. Quello che serve dal proprietario sta in una lista sola
  dell'area, corta, con cosa sblocca ogni passo.
* **Le domande stanno anche in dashboard** (il proprietario, 30 dicembre 2026: «se hai delle domande per me mettile da qualche parte nella Dashboard, altrimenti con tutte queste conversazioni rischio di perderle»): ogni domanda che aspetta una sua risposta si scrive subito in `domande/<area>.json` (`domande/README.md`: corta, con
  il consiglio, cosa succede se non risponde, le risposte pronte), oltre che in chat; quando risponde si sposta fra le risposte con quello che è stato fatto. Le cose che si possono decidere da soli non sono domande.

## 9b. Avviare la sessione di un'area (nuova o rifatta)
1. Registrarsi: `python3 .claude/hooks/aree.py registra <area>`, poi salvare `AREE.json` (senza, la sessione scrive solo nei file in comune).
2. Leggere questo file e il `README.md` della propria cartella; fissare la data del periodo chiuso del proprio mercato, se manca.
3. Creare le proprie routine, legate alla propria sessione: i giri di controllo, la proposta di profitto quotidiana, il riepilogo del
   lunedì (le routine legate a una sessione cancellata si fermano: vanno ricreate dalla sessione nuova).
4. Scrivere la propria lista delle leve di profitto e mettere davanti al proprietario la prima proposta.

## 10. Cambiare queste regole
Solo il proprietario, in modo esplicito. Il cambio lo scrive la sessione custode, qui sotto, con la data e le sue parole.

### Registro dei cambi
* **11 dicembre 2026**: prima versione, dalla richiesta del proprietario: «scrivi le regole comuni che devono avere anche la dashboard e
  anche le logiche di risposta [...] ma soprattutto la macchina Hetzner perché anche loro dovranno usarla [...] queste sessioni non potranno
  intervenire su sessioni non proprie oppure cambiare le regole comuni».
* **11 dicembre 2026, più tardi**: aggiunti lo scopo (profitto ogni giorno, anche piccolo) e il contesto (le stesse regole dentro il proprio
  mercato) e i passi per avviare una sessione: «c'è un tema fondamentale sulle regole comuni che è il contesto, ogni sessione lavora cerca
  pensa seguendo quelle regole ma per lo specifico contesto [...] altra cosa da piantare nelle regole fondamentali è il profitto [...]
  l'obiettivo di fare profitti giornalmente anche se piccoli come fai tu per le crypto».
* **11 dicembre 2026, sera**: lo scopo non mette in fila i tipi di strategia: «non è che prima le strategie ogni giorno e poi le altre, non è
  sequenziale, dovete provare anche quelle, non dimenticarlo».
* **11 dicembre 2026, mattina**: i giri pesanti stanno lontani dagli orari delle routine, non dagli orari di borsa («la borsa ora è aperta
  23 ore su 24»); chi opera un conto lo fa girare sulla macchina, ed è il primo progetto di un'area («la prima cosa da fare è proprio fare
  il setup di tutto server, alpaca»).
* **11 dicembre 2026, mattina**: tolte l'area del trading con l'intelligenza artificiale e la sua scheda, su richiesta del proprietario
  («nella dashboard vedo ancora trader AI, per favore pulisci anche quello da tutto»).
* **11 dicembre 2026, mattina**: acceso il canale della macchina per area (sezione 6), dopo tre giri di revisione: cassetta per area, lista
  e utente separato fuori dal repository; i passi sulla macchina li fa il proprietario.
* **12 dicembre 2026**: anche i video sono una fonte di idee (il proprietario: «tra le fonti di idee per favore aggiungi anche i video che
  trovi online»); i guadagni detti nel video non sono una prova.
* **13 dicembre 2026**: `git restore` senza sorgente permesso su ogni file (scarta solo le modifiche locali) e gli agenti scrivono memoria e
  rapporti nell'area che li chiama, su richiesta del proprietario dopo i tre file di `audits/` cambiati per sbaglio da un revisore chiamato
  dalla sessione delle azioni, che la bloccavano.
* **16 dicembre 2026**: il revisore (backtest-auditor, uguale per tutte le aree) dice con lo stesso peso cosa regge e cosa no: il suo compito
  è dire se un risultato è vero o falso, non dimostrare che è falso; spiegare da dove viene un guadagno non è un difetto; ogni dubbio va con
  il suo numero; la checklist resta intera (il proprietario: «non è che ha l'obbligo di smontare tutto», «sì fai i tre cambi al revisore»).
* **30 dicembre 2026**: (1) cercare e provare idee nuove non si chiede mai, si fa sempre, in ogni area («fare in modo che la sessione stock smetta di continuare a chiedere conferma di cercare nuove idee, deve farlo sempre»), con un
  controllo nel codice; (2) un passo in più nel flusso, le strategie del paper tutte insieme, con un agente nuovo, strategy-combiner, uno per area (sezione 4b).
* **30 dicembre 2026, sera**: due cambi. «Se una strategia passa 2021-2024 apri in auto, non chiudere» (sezione 4) e «se hai delle domande per me mettile da qualche parte nella Dashboard» (sezione 9, cartella `domande/`).
* **31 dicembre 2026**: sezione 5 riscritta e sezione 5b nuova, dal proprietario: «le due sessioni crypto e stock devono seguire stessi processi, protocollo, agenti e modi di lavorare [...] quello che cambia possono essere solo gli agenti scout e ricercatore». Sei agenti uguali per tutti, due divisi per settore, un controllo ogni lunedì.
* **31 dicembre 2026, più tardi**: «Sì correggi» (il controllo delle aree fermava per errore i comandi delle azioni: riscritta la lettura dei comandi, nessun permesso in più) e «per quanto riguarda gli anni metti per ora nessuno in perdita» (sezione 4, punto 4, tutte le aree, dalle prove nuove).
* **31 dicembre 2026, tarda mattina**: sezione 4, punto 6, tutte le aree: fuori dal paper e dalla dashboard chi ha un anno in perdita, una scheda per strategia, i demo solo come prova degli ordini (il proprietario: «deve seguire le regole che gli abbiamo dato»). Controllo nuovo in `scripts/parita_aree.py`.
* **1° gennaio 2027**: terza area, il forex, dal proprietario: «una nuova sessione questa volta dedicata a fare trading su forex (GBP/JPY, etc) provando tutte le valute [...] seguendo esattamente lo stesso processo tuo e delle stock, quello che cambia sarà ricercatore e scout». Agenti di settore, colonna in 5b, `docs/avvio_sessioni/forex.md`.
* **1° gennaio 2027, più tardi**: sezione 0, l'obiettivo è ogni mese quando si può e ogni anno sempre, non ogni giorno (parole del proprietario nella sezione). «Fai tutte e 5»: le cinque aggiunte della revisione degli agenti (`audits/reports/2027-01-01-REVISIONE_AGENTI.md`): scheda dei fatti, blocco dei risultati anche per chi calcola, dati mai usati, revisione degli strumenti del forex, soglie per i soldi veri.
* **2 gennaio 2027**: sezione 4, «Trovare, non indovinare»: la ricerca nei dati accanto alle idee, nessun limite di forma, prima le idee grandi, nessun esame in più (parole del proprietario nella sezione). Chi cerca le idee usa il modello più potente. L'esame e la regola di pietra non cambiano.
