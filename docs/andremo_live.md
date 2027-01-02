# Diario «Andremo live?» (dal 31 ottobre 2026)

Il diario fino al 30 ottobre 2026, con il documento iniziale «Il sistema è buono? Andremo mai live?», è in
`docs/diario/andremo_live_fino_al_30_ottobre_2026.md` (spostato il 7 novembre 2026, parola per parola, per le regole dei token in
`CLAUDE.md`). Qui si scrive in coda; non si legge mai intero (`tail` o `grep`).

### 31 ottobre 2026 (00:30 UTC)

**Giro delle 00:17.** Notizie: 46 articoli nuovi, tutte e 21 le fonti. Controlli in avanti delle 00:21: niente di nuovo. Chiesto il log
dei ribilanci della notte (0679). **Prova 140, vendere quando una moneta arriva su Hyperliquid** (`programma7/SETTANTOTTESIMA.md`, 00:21
UTC; idea nuova 117): 63 monete già su Binance quotate poi su Hyperliquid, short contro il Bitcoin per 7 giorni. **No**: −0,88% a
operazione (p 0,63). Capito: Hyperliquid quota le monete che stanno già correndo (+27% sul Bitcoin nella settimana prima); dopo, di
solito scendono un po', ma una volta su cinque continuano a salire e l'uscita a +30% si mangia tutto. Nel conto: 238.
**I ribilanci della notte, puliti** (log 0679, nessun errore): G1 alle 00:09 (24 long e 25 short, conto 10.399,79: +4,00% dall'inizio);
G11 alle 00:13 (27 e 23, conto 10.463,71: +4,64%); G1N alle 00:17 (24 e 25, conto 10.632,08: +6,32%); il conto demo alle 00:17 (32 ordini
limite, 1 rifiutato, la solita moneta con il nome in caratteri cinesi). **Chiusa la prima operazione a eventi del bot**: la vendita su
IRYS (E4, aperta il 24 ottobre), uscita a tempo dopo 7 giorni con **+62,74% (+313,71 dollari)**. È un evento solo: E4 sul passato faceva
+11,7% a evento (prova 26), quindi questo è molto sopra la media e non dice niente da solo.
**Giro delle 04:18.** Notizie: 25 articoli nuovi da 20 fonti su 21 (CoinJournal non ha risposto). Controlli in avanti delle 04:21:
niente di nuovo. L'idea 119 (i furti alle borse come evento) non si fa: dal 2020 sono 4. **Prova 141, il funding che diventa negativo
dopo una settimana positiva** (`programma7/SETTANTANOVESIMA.md`, 04:22 UTC; idea nuova 118, trading di ogni giorno): comprare la moneta
il giorno in cui arrivano in fretta tanti short. **No, e al contrario**: −0,98% a operazione su 3.896 eventi, peggio dei giorni in cui il
funding era già negativo (+0,05%). Capito: gli short che arrivano in fretta su una moneta tranquilla di solito hanno ragione; quelli che
perdono, nella regola di G1, sono le folle affollate da tempo, non chi arriva per primo. Nel conto: 239.
**Gli eventi sul conto demo accanto a G1** (il proprietario, 31 ottobre: «ok aggiungi gli eventi sul demo accanto a G1»): le operazioni
aperte del paper degli eventi si sommano ai pesi di G1 sullo stesso conto demo, il 5% del conto ciascuna; quando il paper ne apre o
chiude una, il demo tocca solo quella moneta e il Bitcoin (`bot/portafoglio/demo_binance.py`, interruttore
`ops/demo_binance_eventi_acceso`, 4 test nuovi; tutti i 2.480 test passano). È la prova generale del conto unico per i soldi veri.
Chiesto il riavvio del bot alla VPS (0680).
Il bot è ripartito alle 07:26 UTC (log 0681) con `DRY_RUN=True` e il codice degli eventi sul demo (commit f6ce9a66), senza errori del
paper o del demo; restano solo due avvisi vecchi del sistema fermo (le posizioni aperte di MITOUSDT e PTBUSDT non lette da Binance).
**Mattino del 31 ottobre.** Prova in avanti del programma 5: M-001c 181 su 400, M-002 e M-003 non passano, la seconda tornata ferma.
Conto a tavolino: dati fino al 29 ottobre, le 22 monete nuove dell'universo sono tutte monete; il funding di Hyperliquid letto per 213
monete (HLI parte dal 2 novembre). **Prova 142, G1 dentro ogni settore** (`programma7/OTTANTESIMA.md`, 08:01 UTC; idea 120): il funding
confrontato solo fra monete dello stesso settore (CoinGecko). **No**: Sharpe 1,49 contro 1,98 di G1, con la stessa discesa. Capito: G1
resta in media comprata sulle reti principali e venduta su meme e finanza decentralizzata, e quel confronto fra settori è una parte del
guadagno, non solo un rischio; scritto nel backlog fra i rischi di G1 per i soldi veri (P26). Nel conto: 240.
**Giro delle 08:18.** Notizie: 18 articoli nuovi, tutte e 21 le fonti. Controlli in avanti delle 08:20: niente di nuovo. **Il conto
unico sul passato** (`programma7/conto_unico.py`, `CONTO_UNICO.md`; una misura per capire, non una prova, non entra nel conto): G1 con
tutto il capitale più gli eventi delle prove 32 (monete appena quotate) e 26 (funding al tetto) al 5% ciascuno, al massimo 20 aperti,
come fa ora il demo. Dal 2021 al 4 ottobre 2026: **G1 da sola +65,7% l'anno, Sharpe 1,98, discesa −30,1%; G1 più gli eventi +115,5%,
Sharpe 2,82, discesa −22,3%**; gli eventi da soli +30,2%, Sharpe 3,41, discesa −25,2%; correlazione fra i due 0,03 (664 eventi usati, 11
saltati perché ce n'erano già 20 aperti). Il 2021 è l'unico anno in cui gli eventi tolgono (da +177,6% a +166,5%). Capito: le due
famiglie guadagnano in giorni diversi, quindi insieme la discesa scende invece di salire; è il motivo del conto unico. Le riserve: il
rendimento di ogni evento è spalmato sui suoi giorni (la discesa vera è più grande), e gli eventi su Binance non sono dimostrati come
G1 (la prova 32 è valida sui dati di Gate.io e passa con riserva su Binance; la 26 è promettente, non dimostrata).
**Giro delle 12:18.** Notizie: 43 articoli nuovi, tutte e 21 le fonti. Controlli in avanti delle 12:22: niente di nuovo (su Coinbase
sempre solo STABLE, nessuna chiusura nuova di Binance). L'idea 122 (vendere quando una moneta arriva su Kraken) non si fa: la stessa
idea non ha retto su Coinbase, OKX e Hyperliquid. **Prova 143, il momento dei settori** (`programma7/OTTANTUNESIMA.md`, 12:27 UTC; idea
121, dalla tesi di Luo del 2025): ogni lunedì long le monete dei settori saliti di più nelle 4 settimane prima, short quelle dei settori
saliti di meno. **No**: Sharpe 0,40, discesa −55%, il 2024 a −45%; i settori finti fatti a caso fanno in media −0,11, quindi un po' di
segnale c'è, ma con sei settori ogni lato è una scommessa su uno o due racconti interi, troppo agitata. Capito: nei perpetui il
momento dei settori non regge dopo i costi; non è legato a G1 (correlazione 0,00), ma da solo non vale. Nel conto: 241.
**Giro delle 16:18.** Notizie: 63 articoli nuovi, tutte e 21 le fonti; da oggi la raccolta salva anche le 15 monete di tendenza di
CoinGecko a ogni giro (idea 126: la famiglia dell'attenzione; lo storico gratuito non esiste, si prova in avanti fra 6 mesi). Controlli
in avanti delle 16:19: niente di nuovo. Ricerca nelle pubblicazioni del 2026 con la coda vuota: tre idee nuove. Due non si fanno: le
monete poco agitate (è quasi la scommessa contro il beta, già bocciata) e il momento dell'apertura di Wall Street sul Bitcoin (i controlli
delle prove sulla Fed e sull'inflazione l'hanno già misurato: −0,15% e −0,11% a operazione). **Prova 144, il momento delle salite
continue** («la rana nella pentola», `programma7/OTTANTADUESIMA.md`, 16:21 UTC; idea 123; trading di ogni giorno): comprare le monete
salite a piccoli passi nei 14 giorni, vendere quelle scese a piccoli passi. **No**: Sharpe −0,20, discesa −89%, sotto il momento
semplice (0,15). Capito: nei perpetui il momento non regge in nessuna forma, e il filtro della continuità lo peggiora (lati più piccoli
e il doppio delle spese). Nel conto: 242.
**Giro delle 20:18.** Notizie: 42 articoli nuovi da 20 fonti su 21 (ZyCrypto non ha risposto); 15 monete di tendenza salvate.
Controlli in avanti delle 20:20: niente di nuovo. **Prova 145, le notizie nuove contro quelle ripetute** (`programma7/OTTANTATREESIMA.md`,
20:22 UTC; idea 127, da Tetlock 2011 e Chu e Tsiakas 2026): per ogni articolo su una moneta, quanto è diverso dai 20 articoli precedenti
sulla stessa moneta; comprare le monete con le notizie più nuove, vendere quelle con le notizie più ripetute. **No**: Sharpe −0,36,
discesa −80%, e il segnale mescolato a caso fa quasi lo stesso (13 volte su 20 almeno quanto quello vero). Capito: con i titoli e i
riassunti dei giornali crypto, né quanto si parla di una moneta (prova 138) né quanto è nuovo quello che se ne dice muovono il prezzo
della settimana dopo. Nel conto: 243.

### 1° novembre 2026 (00:50 UTC)

**Giro delle 00:18.** Notizie: 24 articoli nuovi, tutte e 21 le fonti; rifatto l'elenco dei nomi delle monete per novembre. Controlli
in avanti delle 00:20: niente di nuovo. **I ribilanci della notte, puliti** (log 0684): G1 alle 00:09 (25 long e 26 short, conto
10.320,45: +3,20% dall'inizio), G11 alle 00:13 (30 e 23, 10.457,50: +4,58%), G1N alle 00:17 (25 e 26, 10.538,03: +5,38%), il conto demo
alle 00:18 (34 ordini limite, 1 rifiutato, la solita moneta con il nome in caratteri cinesi). La sera del 31 tutti avevano perso circa un
punto e mezzo per la discesa di Tron (−7,8% in 24 ore su CoinGecko), la moneta più comprata (12-13% in G1, 31% in F5).
**Prova 146, vendere dopo un attacco informatico al protocollo** (`programma7/OTTANTAQUATTRESIMA.md`, 00:22 UTC; idea 128, che riapre
la 93 con l'elenco pubblico di DefiLlama). **No**: dei 1.333 attacchi restano 28 eventi con il gettone sul perpetuo di Binance, +3,94% a
operazione ma p 0,071, e senza le 5 migliori è negativo. Capito: dopo un attacco il gettone in media scende ancora un po' contro il
Bitcoin (i 3 attacchi sopra i 10 milioni fanno +26,8% sul nostro short), ma quasi tutti gli attacchi colpiscono protocolli senza gettone
o senza perpetuo, e 28 eventi in sei anni non bastano. Nel conto: 244 (45 a eventi).
**Giro delle 04:18.** Notizie: 14 articoli nuovi da 20 fonti su 21 (CoinJournal non ha risposto). Controlli in avanti delle 04:21:
niente di nuovo. Nessuna prova nuova sul passato: due idee scritte e non provate, con il perché nel registro (129, la regola di HLI con
il funding di dYdX: sul passato non sarebbe indipendente; 130, il Bitcoin tenuto solo fuori dagli orari di Wall Street: i costi di ogni
giorno la mangiano). **Una misura in avanti in più, DXI** (`programma6/paper/REGOLE.md`, sezione 16, scritta alle 04:23 UTC prima di
leggere i dati): la stessa regola di HLI con il funding di dYdX, dal 2 novembre accanto a HLI, verdetto a 52 settimane; se il meccanismo
di HLI è vero deve vedersi anche lì. Scarico provato: 226 monete di dYdX abbinate ai perpetui di Binance, funding ogni ora dal 20
ottobre (`aggiorna.funding_dydx`); tutti i 2.480 test passano. Capito oggi: niente di nuovo sui prezzi; una correzione mia, detta al
proprietario: il tetto del 10% per moneta **non** c'è nella versione per i soldi veri (la prova 61 l'ha bocciato: alzava la discesa).
**Mattino del 1° novembre.** Notizie: 8 articoli nuovi da 20 fonti su 21. Prova in avanti del programma 5: M-001c 215 su 400, M-002 e
M-003 non passano, la seconda tornata N-001 34, N-002 21, N-003 6. Conto a tavolino: dati fino al 30 ottobre, le 22 monete entrate
nell'universo sono le stesse di ieri (tutte monete); il funding letto per 213 monete di Hyperliquid e 226 di dYdX (HLI e DXI partono
dal 2 novembre). Fra le vendite a tavolino sulle monete nuove di Gate.io, PREDICT chiusa a −31,7% (uscita a +30% contro).
**Giro delle 08:17.** Notizie: 16 articoli nuovi, tutte e 21 le fonti. Controlli in avanti delle 08:18: niente di nuovo. Nessuna prova
nuova: la ricerca nelle pubblicazioni del 2025-2026 sugli eventi ha portato solo un'idea, vendere nelle 72 ore dopo uno sblocco (idea
131), che non si fa perché i nostri 513 sblocchi dicono già il contrario per il giorno dello sblocco (la moneta risale contro il
Bitcoin). Capito oggi: niente di nuovo sui prezzi; le idee con dati gratuiti e un perché forte che non abbiamo ancora provato sono
quasi finite, e le prossime verranno soprattutto dalle misure in avanti (notizie, monete di tendenza, HLI e DXI dal 2 novembre).
**Giro delle 12:18.** Notizie: 52 articoli nuovi, tutte e 21 le fonti. Controlli in avanti delle 12:19: niente di nuovo. **Una misura in
avanti nuova: copiare i trader migliori di Hyperliquid** (idea 132, `trader_copiati/HYPERLIQUID.md`, regola scritta alle 12:20 UTC
prima di raccogliere qualunque posizione): la versione automatica dell'idea del proprietario dei trader da copiare. Su Hyperliquid la
classifica (48.270 conti) e le posizioni di ognuno sono pubbliche; dal 2 novembre, ogni lunedì i 20 conti con il rendimento del mese più
alto (almeno 1 milione nel conto), le loro posizioni lette a ogni giro della raccolta e copiate sui perpetui di Binance; verdetto a 52
settimane. Sul passato non si può: la classifica di oggi tiene solo i sopravvissuti. Lettura provata in una cartella di prova: 20 conti
su 20 (`trader_copiati/hyperliquid.py`, chiamata dalla raccolta delle notizie). Idea 133 ferma: le liquidazioni vere per moneta
(Coinalyze) servono una chiave che può creare solo il proprietario.
**Il proprietario, 1° novembre: «perché il 30 novembre? [...] verdetto dopo 52 settimane? questo è inaccettabile».** Ha ragione: le
attese di 52 settimane andavano contro quello che aveva detto il 21 e il 24 ottobre (si giudica sul passato, il demo è una conferma di
qualche giorno o settimana, poi decide lui). Corretto in tutte le regole delle misure in avanti (`programma6/paper/REGOLE.md` sezione 17,
`notizie/REGOLE.md`, `trader_copiati/HYPERLIQUID.md`): niente attese fisse, i numeri al proprietario ogni settimana, i soldi veri quando
li chiede. **E invece di aspettare il 30 novembre, la regola delle notizie si è provata subito sui titoli del 2026** (prova 147, archivio
pubblico katelabs, 25.407 titoli di febbraio-aprile 2026, mai usati): **+0,14% a settimana dopo i costi, contro −0,48% di G1 nelle stesse
8 settimane**, 4 settimane positive su 8. Conferma il verso, ma debole e su poche settimane. Il primo calcolo con la nostra raccolta resta
il 30 novembre solo perché la regola conta gli articoli dei 28 giorni prima. Nel conto: 245.
**La revisione di G1 con le skill** (richiesta del proprietario: «lanciale subito»; `programma7/REVISIONE_SKILL_G1.md`). Revisione del
backtest: nessun errore nel codice (niente dati dal futuro, monete tolte dal listino dentro, costi e funding veri, entrata all'apertura
dopo), ma tre limiti: nessun periodo davvero nuovo, sulle monete 101-200 Sharpe 0,75, una moneta sola può pesare troppo. Il guadagno
separato dal mercato: il mercato spiega il 3,6%, resta +62% l'anno prima delle spese (t 5,1), i settori non lo spiegano; negli ultimi 6
mesi circa la metà. Il rischio: discesa −30,1%, la più lunga 354 giorni, code grasse (curtosi 8,7). I dati: pochi problemi (0,1%). La
critica avversaria di un revisore separato: **oggi no ai soldi veri, sì con condizioni e solo G1**. Ricontrollato da me: **lo Sharpe
corretto di G1 oggi è 0,86, non 0,94** (rifatto il 25 ottobre con più prove nel conto; il valore vecchio era rimasto nel registro e nei
miei messaggi: errore mio, detto al proprietario); **N3 dal 1° luglio 2025 fa −2,30% a evento su 213**, quindi il conto unico G1 più
eventi non è la proposta per i soldi veri; il demo imposta la leva 5 ma non il tipo di margine. Le condizioni sono nel backlog (P26).
Capito oggi: G1 ha un vantaggio vero sul passato che non viene dal mercato, ma è sotto la soglia del proprietario contando tutte le
prove, dipende da pochi periodi e dal funding estremo, e gli eventi nell'ultimo anno tolgono invece di aggiungere.
**Giro delle 16:18.** Notizie: 49 articoli nuovi, tutte e 21 le fonti. Controlli in avanti delle 16:21: niente di nuovo. Una misura per il
piano dei soldi veri (`programma7/REVISIONE_SKILL_G1.md`, sezione 6): con il margine separato per ogni moneta a leva 5 almeno una
posizione di G1 sarebbe stata chiusa a forza in 313 giorni su 2.100 dal lato comprato e in 843 dal lato venduto; con il margine unico per
tutto il conto mai. Quindi il margine unico va impostato e controllato dal codice prima dei soldi veri (oggi non è controllato). Capito
oggi: il tipo di margine non è un dettaglio, decide se il backtest vale o no.
**Le protezioni del conto demo** (il proprietario, 1° novembre: «sì prepara e soglia −35%»; `bot/portafoglio/demo_binance.py`, 6 test
nuovi, tutti i 2.486 test passano): (1) il margine unico per tutto il conto chiesto a Binance per ogni moneta prima della leva, e
controllato ogni ora: una moneta con il margine separato si chiude, passa al margine unico e si riapre subito ai pesi di oggi; (2) il
pulsante «Chiudi tutto sul demo» nella dashboard, con la conferma, e «Riparti»; lo stesso comando anche come file
(`ops/demo_binance_chiudi_tutto`, `ops/demo_binance_riparti`), che la sessione può scrivere su richiesta del proprietario; (3) lo stop
sul conto: a −35% dal massimo il demo chiude tutto da solo e si ferma finché non si preme «Riparti»; (4) ogni ora il confronto fra le
quantità vere e quelle volute all'ultimo ribilancio, con le monete oltre il 2% del conto su RTDB e nello stato della macchina. Il
pulsante della dashboard ha bisogno delle regole del database aggiornate (`firebase/database.rules.json`, da pubblicare con `firebase
deploy`); fino ad allora vale il comando come file. Gli eventi restano solo sul demo, con i soldi finti (conferma del proprietario).
**Giro delle 20:17.** Notizie: 36 articoli nuovi, tutte e 21 le fonti. Controlli in avanti delle 20:20: niente di nuovo. **Il primo
controllo delle protezioni del demo** (stato 0688, 20:07 UTC): il conto demo usava già il margine unico su tutte le monete (niente da
sistemare); lo stop sul conto è attivo, con il massimo contato dalla ripartenza (5.159,32 dollari, si chiude tutto sotto 3.353,55); il
confronto fra posizioni vere e volute parte dopo il ribilancio di stanotte. Conto demo +3,33% dall'inizio. Nessuna prova nuova: la coda
delle idee con dati gratuiti e un perché forte è vuota; le misure in avanti nuove (HLI, DXI, la copia dei trader di Hyperliquid)
partono domani.

### 2 novembre 2026 (00:25 UTC)

**Giro delle 00:18.** Notizie: 31 articoli nuovi, tutte e 21 le fonti. Controlli in avanti delle 00:21: niente di nuovo. **Partita la
copia dei trader di Hyperliquid**: scelti i 20 conti della settimana fra 48.241 in classifica (conto da almeno 1,06 milioni, rendimento
del mese fra +93% e +409%: usano molta leva), lette le posizioni di tutti e 20 (`trader_copiati/hyperliquid/`). Ribilanci della notte
(log 0689): F5 alle 00:09, il ribilancio del lunedì (26 long e 25 short, conto 9.852,92: −1,47% dall'inizio); G1 alle 00:13 (27 e 25,
10.274,39: +2,74%); G11 alle 00:17 (30 e 22, 10.404,61: +4,05%); G1N e il demo dopo le 00:20, nel prossimo stato. Da oggi contano i
giorni di HLI e DXI.
**Giro delle 04:17.** Notizie: 27 articoli nuovi da 20 fonti su 21; posizioni dei 20 trader di Hyperliquid lette. Controlli in avanti
delle 04:21: niente di nuovo. **Il primo confronto del demo fra le posizioni vere e quelle volute** (stato 0690, 03:22 UTC): 52 monete,
scarto totale 2,5% del conto, nessuna moneta oltre il 2% (dentro c'è la moneta con il nome in caratteri cinesi che Binance rifiuta);
margine unico su tutte le monete; ribilancio del demo del 2 novembre: 46 ordini, 45 eseguiti a limite e 1 a mercato. Conto demo +2,92%
dall'inizio, G1N nel paper +4,33%.
**Mattino del 2 novembre.** Prova in avanti del programma 5: M-001c 224 su 400, M-002 e M-003 non passano, la seconda tornata N-001 35,
N-002 23, N-003 6. Conto a tavolino: dati fino al 31 ottobre, le 22 monete entrate nell'universo sono le stesse (tutte monete);
funding letto per 213 monete di Hyperliquid e 226 di dYdX. Stato del mattino (0691): conto demo +2,23%, G1 +1,60%, G1N +4,01%, F5 −2,30%
dall'inizio; nelle 24 ore sono scese alcune monete piccole comprate (POL −3,4%, ALGO −2,6% su CoinGecko) mentre il Bitcoin venduto è salito
un poco (+0,2%).
**Giro delle 08:28.** Notizie: 25 articoli nuovi, tutte e 21 le fonti; posizioni dei trader di Hyperliquid lette (4 giri da stanotte).
Controlli in avanti delle 08:30: niente di nuovo. Scritto il conto della copia dei trader (`trader_copiati/conto_hyperliquid.py`): dei
20 conti scelti, 14 hanno posizioni sui perpetui (gli altri 6 hanno i soldi altrove); la loro leva media è circa 7,5 volte il conto, il
portafoglio copiato si scala a 2 come G1; 94 monete in tutto. Il primo conto si fa domani, quando l'archivio di Binance pubblica le
candele di oggi.
**Giro delle 12:36.** Notizie: 116 articoli nuovi, tutte e 21 le fonti (il lunedì i giornali scrivono di più); posizioni dei 20 trader di
Hyperliquid lette. Controlli in avanti delle 12:39: niente di nuovo. Nessuna prova nuova.
**Giro delle 16:53.** Notizie: 138 articoli nuovi da 20 fonti su 21; la pagina di Crypto Briefing era tutta nuova (qualche articolo
fra un giro e l'altro può essere sfuggito: il giro è partito con mezz'ora di ritardo). Posizioni dei 20 trader di Hyperliquid lette.
Controlli in avanti delle 16:56: niente di nuovo. Nessuna prova nuova.
**Giro delle 20:18.** Notizie: 90 articoli nuovi, tutte e 21 le fonti; posizioni dei 20 trader di Hyperliquid lette. Controlli in
avanti delle 20:19: niente di nuovo. Stato delle 20:03 (0692): conto demo +2,20%, G1 +1,75%, G1N +4,44%, F5 −2,20% dall'inizio; nel
demo nessuna moneta oltre il 2% di scarto, margine unico. Nessuna prova nuova.

### 3 novembre 2026 (00:30 UTC)

**Giro delle 00:18.** Notizie: 94 articoli nuovi, tutte e 21 le fonti; posizioni dei 20 trader di Hyperliquid lette (8 giri). Controlli
in avanti delle 00:22: niente di nuovo. Ribilanci della notte (log 0693), puliti: G1 alle 00:09 (27 long e 25 short, conto 10.160,09:
+1,60%), G11 alle 00:13 (30 e 23, 10.308,05: +3,08%), G1N alle 00:17 (27 e 25, 10.432,74: +4,33%), il demo alle 00:18 (33 ordini limite, 1
rifiutato, la solita moneta). Il conto della copia dei trader non ha ancora i prezzi: l'archivio di Binance non ha pubblicato le candele
del 2 novembre; si rifà nel prossimo giro.
**Giro delle 04:17.** Notizie: 37 articoli nuovi, tutte e 21 le fonti; posizioni dei 20 trader di Hyperliquid lette (9 giri). Controlli in
avanti delle 04:23: niente di nuovo. Il conto della copia dei trader aspetta ancora le candele del 2 novembre: l'archivio pubblico di
Binance alle 04:22 non le aveva (risposta 404); di solito escono con un giorno e mezzo di ritardo.
**La scheda «Giorno per giorno» della dashboard** (il proprietario, 3 novembre: «un grafico che ti fa vedere paper e demo come stanno
andando giornalmente, sia profitto che win rate che percentuali, posizioni aperte e chiuse»): `dashboard/app/components/DiarioPaper.tsx`,
nella scheda del paper sotto il grafico dell'andamento. Una tabella con tutte le strategie (valore, dall'inizio, profitto, giorni in
guadagno sul totale, giorno migliore e peggiore, posizioni aperte, entrate e uscite; per gli eventi le operazioni chiuse e quante in
guadagno); toccando una riga, le barre del profitto di ogni giorno e la tabella dei giorni. Nel bot (`f5.py`, `eventi.py`,
`demo_binance.py`): le entrate e le uscite di ogni ribilancio, il diario del giorno, e il valore di ogni giorno anche per gli eventi. Il
grafico dell'andamento ha anche gli eventi. Tutti i 2.486 test passano, la dashboard si costruisce; chiesto il riavvio del bot.
**Mattino del 3 novembre.** Prova in avanti del programma 5: M-001c 228 su 400, M-002 e M-003 non passano, la seconda tornata N-001 43,
N-002 30, N-003 6. Conto a tavolino: dati fino al 1° novembre; entrate nell'universo nuove (AGT, AVA, CHIP, ERA, JCT, MAGMA, OGN): tutte
monete (CHIP è il gettone di USD.AI su CoinGecko), niente da togliere. Corrette le istruzioni della routine del mattino: niente attese
fisse, il lunedì il riepilogo settimanale al proprietario (la regola del 1° novembre).
**Giro delle 08:17.** Notizie: 28 articoli nuovi, tutte e 21 le fonti; posizioni dei 20 trader di Hyperliquid lette (11 giri); il conto
della copia aspetta ancora le candele del 2 novembre. Controlli in avanti delle 08:20: CT compare fra le monete su Coinbase, ma scambia lì
dal 19 ottobre e il perpetuo di Binance ha solo un mese: non è un evento nuovo per la misura dell'effetto Coinbase. Nessuna prova nuova.
**Giro delle 12:19.** Notizie: 98 articoli nuovi, tutte e 21 le fonti; posizioni dei 20 trader di Hyperliquid lette (12 giri).
Controlli in avanti delle 12:23: niente di nuovo. **Il primo conto della copia dei trader di Hyperliquid** (le candele del 2 novembre sono
uscite; `trader_copiati/HYPERLIQUID_CONTO.md`): dal 2 novembre all'01:00 UTC, 20 ore, **+3,22%** (prezzo +3,38%, spese −0,16%; il funding
del 2 novembre non è ancora nel pannello), esposizione 2, la leva dei 20 conti prima di scalare 7,5 volte. Un giorno solo: non dice niente.
**Giro delle 16:18.** Notizie: 127 articoli nuovi da 19 fonti su 21 (la pagina di Crypto Briefing era tutta nuova); posizioni dei 20
trader di Hyperliquid lette. Controlli in avanti delle 16:22: niente di nuovo. Nessuna prova nuova.
**Giro delle 20:18.** Notizie: 102 articoli nuovi, tutte e 21 le fonti (la pagina di Crypto Briefing di nuovo tutta nuova); posizioni dei
20 trader di Hyperliquid lette. Controlli in avanti delle 20:22: niente di nuovo. Nessuna prova nuova.

### 4 novembre 2026 (00:30 UTC)

**Giro delle 00:18.** Notizie: 95 articoli nuovi da 22 fonti su 22; da oggi si legge anche la seconda pagina di Crypto Briefing (la
prima era tutta nuova tre volte: qualche articolo sfuggiva). Controlli in avanti delle 00:23: niente di nuovo. Ribilanci della notte (log
0696), puliti: G1 alle 00:09 (27 long e 26 short, conto 10.100,02: +1,00%), G11 alle 00:13 (27 e 22, 10.280,00: +2,80%), G1N alle 00:17
(27 e 26, 10.382,33: +3,82%), il demo alle 00:18 (32 ordini limite, 1 rifiutato, la solita moneta).
**Giro delle 04:18.** Notizie: 31 articoli nuovi da 22 fonti su 22 (nessuna pagina piena); posizioni dei 20 trader di Hyperliquid lette
(16 giri); il conto della copia aspetta le candele del 3 novembre. Controlli in avanti delle 04:23: niente di nuovo. Nessuna prova nuova.
**Mattino del 4 novembre.** Prova in avanti del programma 5: M-001c 230 su 400, M-002 e M-003 non passano, la seconda tornata N-001 48,
N-002 31, N-003 23. Conto a tavolino: dati fino al 2 novembre, le monete entrate nell'universo sono le stesse di ieri (tutte monete); HLI e
DXI compaiono da domani (serve l'apertura del giorno dopo per il primo giorno). Copia dei trader di Hyperliquid: +3,24% nelle prime 20 ore
(le candele del 3 novembre non sono ancora uscite).
**Giro delle 08:18.** Notizie: 40 articoli nuovi da 22 fonti su 22; posizioni dei 20 trader di Hyperliquid lette. Controlli in avanti
delle 08:19: niente di nuovo. Nessuna prova nuova.
**Giro delle 12:20.** Notizie: 100 articoli nuovi da 22 fonti su 22; posizioni dei 20 trader di Hyperliquid lette. Copia dei trader:
dopo 44 ore **−0,18%** (prezzo +0,09%, spese −0,20%, funding +0,02%): il +3% del primo giorno è tornato indietro il secondo. Controlli
in avanti delle 12:27: niente di nuovo. Nessuna prova nuova.
**Giro delle 16:18.** Notizie: 141 articoli nuovi da 22 fonti su 22 (la prima pagina di Crypto Briefing era tutta nuova, la seconda
ha coperto il resto); posizioni dei 20 trader di Hyperliquid lette. Controlli in avanti delle 16:23: niente di nuovo. Nessuna prova
nuova.
**Giro delle 20:18.** Notizie: 111 articoli nuovi da 21 fonti su 22; posizioni dei 20 trader di Hyperliquid lette. Controlli in avanti
delle 20:21: niente di nuovo. Nessuna prova nuova.

### 5 novembre 2026 (00:30 UTC)

**Giro delle 00:18.** Notizie: 85 articoli nuovi da 22 fonti su 22 (la prima pagina di Crypto Briefing di nuovo piena); posizioni dei
20 trader di Hyperliquid lette (22 giri raccolti). Copia dei trader ancora a −0,18% dopo 44 ore: le candele orarie del 4 novembre non
sono ancora pubblicate. Controlli in avanti delle 00:27: nessuna quotazione nuova su Coinbase oltre STABLE e CT, nessun annuncio di
chiusura dei perpetui dopo il 21 ottobre. Richiesta del log del bot per i ribilanci della notte (ops 0697). Nessuna prova nuova.
Ribilanci della notte (log del bot, ops 0697): paper G1 a 10.311,91 (ieri 10.100,02, +2,1% in un giorno), G11 a 10.526,26 (+2,4%), G1N
a 10.550,64 (+1,6%); sul demo G1 ha mandato 41 ordini limite, 1 rifiutato (come nei giorni scorsi). Nessun errore del bot oltre le
solite letture rifiutate di MITO e PTB (perpetui chiusi da Binance).
**Giro delle 04:18.** Notizie: 38 articoli nuovi da 21 fonti su 22; posizioni dei 20 trader di Hyperliquid lette (23 giri); copia dei
trader ancora a −0,18% (le candele del 4 novembre non sono uscite). Controlli in avanti delle 04:25: niente di nuovo. Guardata l'ultima
voce «da guardare solo in avanti» del registro (vendere il perpetuo quando Binance annuncia la moneta a pronti): contati solo gli
annunci, uno solo dall'11 ottobre (PREDICT), circa uno al mese, quindi una misura in avanti non deciderebbe in tempi utili: scritta come
idea 134 con il perché, non avviata. Nessuna prova nuova. **Capito oggi**: le quotazioni a pronti di monete già nate come perpetuo sono
diventate rare (5 dal 17 luglio), quindi quella famiglia di eventi non può più dare una strategia.
**Aggiornamento della mattina (06:14).** Notizie: 28 articoli nuovi da 21 fonti su 22. Prova in avanti del programma 5 (dati fino al 3
novembre): M-001c 233 trade chiusi su 400 (in corso), M-002 e M-003 non passano; seconda tornata N-001 49, N-002 31, N-003 27. Il primo
lancio si è fermato su un comando del repo troppo lento (il salvataggio delle notizie nello stesso momento), il secondo sul limite di
50 minuti che avevo messo io: l'ultima procedura rifatta da sola. Conto a tavolino del programma 6 con i dati fino al 4 novembre; le
monete entrate nell'universo sono tutte crypto (USUSDT è Talus, perpetuo nato il 12 dicembre 2025 insieme a CYSUSDT).
**Errore trovato e corretto**: HLI e DXI (dal 2 novembre) non comparivano nel conto a tavolino. Il calcolo giornaliero prendeva
l'universo delle 100 monete dal pannello delle settimane, che contiene solo le settimane chiuse, quindi i giorni della settimana in corso
restavano fuori fino al lunedì dopo (avevo scritto che sarebbero comparse col primo giorno dopo il 2 novembre: non era vero). Ora
l'universo della settimana in corso si calcola il lunedì con i dati di prima, come fa il bot (`terza.universo_lunedi`, la stessa regola
spostata in una funzione: universi e pesi identici a prima su tutte le settimane chiuse, prime 100 e 101-200; due test nuovi; 2.488 test
passano). Primi due giorni (2-3 novembre): **HLI −1,75%** contro G1 sulle stesse monete −0,22%; **DXI −0,79%** contro −0,37%. Due
giorni non dicono niente. Il proprietario ha chiesto se si possono copiare le balene sulla blockchain: risposto (la copia di Hyperliquid
lo fa già; sulle altre catene lo storico gratuito non è pulito) e proposto un secondo gruppo di Hyperliquid con i 20 conti più grandi.
**Copia dei trader di Hyperliquid, con i prezzi del 4 novembre: −7,90% dopo 68 ore** (prezzo −7,55%, spese −0,32%, funding +0,06%;
`trader_copiati/HYPERLIQUID_CONTO.md`). Quasi tutto in un tratto: dalle 13:00 alle 17:00 UTC del 4 novembre −7,37%, quando l'Ether è
salito del 5,22% in 4 ore (Bitcoin +2,85%, XRP +2,93%; prezzi orari di Binance controllati). **Capito**: il portafoglio copiato è in
pratica uno short sull'Ether: venduto per circa 1,75 su un'esposizione di 2 in tutti i giri (Ether −1,0/−1,2, Bitcoin −0,3). All'ultimo
giro 13 dei 14 conti con posizioni aperte erano corti sull'Ether, con leve da 7 a 16 volte il conto; 6 dei 20 conti scelti il 2
novembre hanno ora il conto da perpetui quasi vuoto. La media dei pesi la decidono i conti con più leva: copiare «i migliori del mese»
oggi vuol dire copiare una sola scommessa molto spinta. Da guardare: una variante con ogni conto portato a esposizione 1 prima della
media (regola da scrivere prima, solo in avanti) e il gruppo dei 20 conti più grandi.
**Giro delle 08:17.** Notizie: 30 articoli nuovi da 21 fonti su 22; posizioni dei 20 trader lette. Controlli in avanti delle 08:30:
niente di nuovo. Ricerca: **due gruppi nuovi nella copia di Hyperliquid**, regole scritte prima (`trader_copiati/HYPERLIQUID.md`,
aggiunta del 5 novembre, 08:40 UTC) e solo in avanti: (1) gli stessi 20 conti, ognuno portato a esposizione 2 prima della media (si copia
la direzione di ognuno, non la sua leva); (2) le «balene», i 20 conti più grandi della classifica con guadagno del mese sopra zero, scelti
la prima volta al prossimo giro (12:17) e poi ogni lunedì. Il gruppo di prima resta identico (−7,90% rifatto con il codice nuovo: stesso
numero). Tre test nuovi; 2.491 test passano.
**Giro delle 12:18.** Notizie: 89 articoli nuovi da 21 fonti su 22. Scelte le prime 20 «balene» di Hyperliquid (conti da 31 a 211
milioni di dollari, `trader_copiati/hyperliquid/scelti_balene_2026-11-05.json`); letti 39 conti (uno sta in tutti e due i gruppi). Al
primo giro, prima di qualunque prezzo: le balene sono anche loro più vendute che comprate (−1,91 su 2: Bitcoin −0,56, Hyperliquid −0,42,
Ether −0,33), con leva media 4,2 contro 8,6 dei migliori del mese; i migliori del mese a esposizione uguale −0,98 su 1,33 (Ether −0,74).
Controlli in avanti delle 12:24: niente di nuovo. Nessuna prova nuova.
**Giro delle 16:17.** Notizie: 153 articoli nuovi da 22 fonti su 22 (la prima pagina di Crypto Briefing piena, la seconda ha coperto il
resto); 39 conti di Hyperliquid letti. Controlli in avanti delle 16:22: niente di nuovo. Idea 135 scritta (il contrario dei trader con
più leva): non serve una misura nuova, si legge dal conto della copia con il segno opposto. Nessuna prova nuova.
**Decisione del proprietario (5 novembre, sera)**: alla domanda «serve continuare a trovare idee nuove ogni 4 ore?» ho risposto di no
(le idee con dati gratuiti e un perché forte sono quasi finite, e ogni prova in più alza l'asticella per tutte), proponendo di tenere la
raccolta e di migliorare quello che funziona. Lui: «si cambia, e sono d'accordo miglioriamo quello che già funziona». Fatto: la routine
delle 4 ore ora si chiama «Raccolta dati e miglioramento di G1» (raccolta e controlli sempre, poi una voce del piano, un'idea nuova solo
con un perché forte); il piano è `research/programma7/MIGLIORARE_G1.md` (6 voci: demo contro paper, prezzo vero degli ordini, funding
incassato, monete che il demo non ha, meno scambi solo se le spese vere sono più alte, l'ora della decisione). Voce 1 avviata: il rapporto
di stato ha una sezione nuova che confronta giorno per giorno il rendimento di G1 sul demo e nel paper (`scripts/state_snapshot.py`, due
test); richiesta «stato» al canale ops (0698) per la prima lettura.
**Migliorare G1, voce 1, prima lettura (21:15)**: dal 25 ottobre al 5 novembre (12 giorni) **G1 sul demo +6,80%, nel paper +6,92%**;
differenza media −0,011% al giorno con un'oscillazione di 0,62% al giorno, cioè nessun costo nascosto misurabile: gli ordini veri
eseguono come il paper ipotizza (`ops/results/0698-5nov-stato-demo-contro-paper.md`). Due giorni che si compensano (29 ottobre +1,21%,
30 ottobre −1,54%) vengono probabilmente dall'ora dell'ultimo valore del giorno. Demo a 5.277,11 USDT (+5,69% dal 24 ottobre), ordini
limite eseguiti 435 su 453. **Capito oggi**: l'ipotesi più fragile di G1 (gli ordini limite) regge sul demo; la voce «meno scambi» non
ha motivo per ora. Prossimo passo: scomporre il guadagno del demo in prezzo, spese e funding veri (voci 2-3).
**Migliorare G1, voci 2-3** (sì del proprietario, sera del 5 novembre: «ok procedi pure con le due letture e il riavvio»): il demo ora
legge dal conto il funding incassato e le commissioni pagate davvero, giorno per giorno dal 24 ottobre, e il paper scrive i suoi totali
di spese e funding nel diario del giorno; il rapporto di stato li mette a confronto. Solo letture, gli ordini non cambiano. Quattro test
nuovi, 2.496 test passano. Riavvio del bot chiesto alla macchina (ops 0699), poi il log e lo stato per controllare.
**Migliorare G1, voci 2-3, prima lettura (22:56)**: dal 24 ottobre al 5 novembre il demo ha incassato **72,54 USDT di funding** e pagato
**8,42 USDT di commissioni**, su un guadagno di 239,92 USDT: funding +1,45% del capitale, commissioni −0,17%, prezzo circa +3,5%
(`ops/results/0703-6nov-stato-entrate-dal-24-ottobre.md`). Il funding del giorno è salito da 0,02-0,07% a fine ottobre a 0,16-0,23% dal
30 ottobre. Corretto il rapporto (i giorni prima del diario prendono l'equity dai valori del giorno; totali in USDT; un test). **Capito
oggi**: sul conto vero G1 esegue come il paper (12 giorni, differenza −0,02% al giorno, dentro il rumore), il funding c'è davvero (un
terzo del guadagno) e le commissioni sono piccole (circa un trentesimo del funding negli ultimi giorni).

### 6 novembre 2026 (00:30 UTC)

**Giro delle 00:17.** Notizie: 83 articoli nuovi da 22 fonti su 22; 39 conti di Hyperliquid letti. Controlli in avanti delle 00:21: niente
di nuovo. Idee nuove: niente di nuovo. **Migliorare G1, voce 4**: la moneta che il demo rifiuta ogni giorno (龙虾USDT) non è mai stata
nella ricerca sul passato (l'archivio non ha simboli con caratteri cinesi), mentre il bot la mette in G1 dal listino vivo; il rapporto di
stato ora scrive il peso che il paper le dà (un test; 2.498 test passano). Richiesta «stato» (ops 0704) per la lettura.
**Migliorare G1, voce 4, lettura (00:27)**: 龙虾USDT pesa −1,41% nel paper G1 (venduta), il demo ne è privo: poco, si lascia così. Nella
decisione del 6 novembre il demo segnala anche ICPUSDT come moneta che sul demo non c'è; il rapporto ora scrive anche il suo peso.
**Giro delle 04:17.** Notizie: 36 articoli nuovi da 22 fonti su 22; 39 conti di Hyperliquid letti; controlli in avanti delle 04:21: niente
di nuovo; idee nuove: niente di nuovo. **Migliorare G1, voce 3**: il paper G1 dal 23 ottobre ha incassato 155,21 USDT di funding su
10.000 (1,55%) e pagato 16,34 di spese (0,16%); il demo dal 24 ottobre 72,54 su 4.992,87 (1,45%) e 8,42 di commissioni (0,17%):
**combaciano**. **Capito oggi**: con il rendimento (voce 1), il funding e le spese (voci 2-3) e le monete mancanti (voce 4), G1 sul conto
vero fa quello che il paper calcola; l'esecuzione non ha niente da correggere. Voce 6: nel paper dal 23 ottobre G1 +4,14%, G11 +6,81%,
G1N +7,08% (dal 25): troppo pochi giorni per dire quale decide meglio.
**G1 con 250 euro (06:10).** Il proprietario: «voglio partire con 250 euro». Prova 148 (`research/programma7/OTTANTASEIESIMA.md`, regole
spinte prima del calcolo; risultati in `RISULTATI_OTTANTASEIESIMA.md`): 250 euro sono 280 USDT (cambio 1,1209 di Binance); i minimi veri
del listino di oggi (5 USDT quasi per tutti, 20 per ETH, BCH, LTC, ETC, LINK, 50 per il Bitcoin con il passo di 0,001). Sul passato
2021-2026, G1 come lo esegue il bot oggi con 280 USDT: **Sharpe 1,90 contro 1,98 senza minimi**, +57,8% l'anno, discesa −26,8%, ogni anno
positivo, 6,6 ordini al giorno invece di 55,7. Passa l'esame scritto prima. Permettere le chiusure sotto il minimo peggiora (1,83); 10
monete per lato peggiora (1,72, discesa −39,5%). **Capito oggi**: con poco capitale il minimo di Binance fa da banda e costa poco; il bot
non va toccato; il bordo è intorno ai 220 USDT (200 USDT 1,66, 150 USDT 1,49). `DRY_RUN` resta vero: i soldi veri solo con la richiesta
esplicita, ripetuta e consapevole del proprietario.
**Il demo da 280 USDT (07:00).** Il proprietario: «le chiavi di binance future reali le hai già, si posso usare future binance da
svizzera, spegni eventi», e chiede se il bot si adatta al valore del conto (sì: a ogni ribilancio le posizioni si calcolano sul valore
letto in quel momento). Il demo ora lavora come un conto di 280 USDT (`ops/demo_binance_capitale`), con i filtri degli ordini del
conto vero; la fase a 5.000 passa in `/demo_binance/fasi/`; eventi spenti sul demo (il paper degli eventi resta acceso). Tre test nuovi;
riavvio del bot chiesto alla macchina. Le chiavi del conto vero restano sulla macchina, non lette e non usate: `DRY_RUN` vero.
**Giro delle 08:17.** Notizie: 27 articoli nuovi da 22 fonti su 22; 39 conti di Hyperliquid letti; controlli in avanti delle 08:25:
niente di nuovo (nessuna chiusura dopo il 21 ottobre; su Coinbase CT e STABLE come prima). Idee nuove: niente di nuovo. **Migliorare
G1, voce 7**: sul passato il guadagno di prezzo di G1 (+32,9% l'anno) viene per il 43% dalle comprate che fanno meglio della media e per
il 57% dalle vendute che fanno peggio; le tre fasce di grandezza contribuiscono tutte (1-10 +7,3%, 11-50 +14,5%, 51-100 +11,1% l'anno);
nel 2026 il lato venduto perde (−20,2%). **Trovato e corretto**: il 28 ottobre 2026 manca nell'archivio pubblico di Binance per tutte le
monete; riempito dall'interfaccia pubblica per la ricerca (programma 6, 878 monete; programma 5, 100 monete, minuti); il conto a
tavolino del programma 6 della settimana dal 26 ottobre è cambiato, la prova in avanti del programma 5 è stata rifatta. Il bot non ne
risentiva. **Capito oggi**: i due lati di G1 si danno il cambio negli anni; e un archivio pubblico può perdere un giorno intero senza
dirlo: da qui `buchi_archivio.py` lo controlla.
**Giro delle 12:17.** Notizie: 93 articoli nuovi da 22 fonti su 22; 39 conti di Hyperliquid letti; controlli in avanti delle 12:22: niente
di nuovo. Idee nuove: niente di nuovo. **Il demo da 280 dopo cinque ore**: posizioni come voluto a meno del 14,3% del conto (la prova 148
si aspettava circa il 14%); il Bitcoin non si compra (il passo vero vale 78 USDT, G1 ne vuole 20). Il valore è sceso da 278,17 a 267,08
nell'ora del passaggio da 5.000 a 280 (le posizioni vecchie ancora aperte); dopo, fino a mezzogiorno, +0,34% contro +0,19% del paper.
**Capito oggi**: la fase da 280 si misura dalle 08:00 (267,08); con i soldi veri il passaggio non c'è.
**Voce 7, il lato venduto nel 2026**: la perdita (−13,8% rispetto alla media, dal 1° gennaio al 4 ottobre) sta tutta in giugno-agosto e
in 12 monete (−50,6% insieme: H, DEXE, VVV, LIT, BAS, HYPE, XMR...), con il funding alto e il prezzo che ha continuato a salire; le
altre vendute guadagnano +36,8%. Nessuna prova nuova (il tetto per moneta peggiorava già, prova 61).
**Giro delle 16:17.** Notizie: 140 articoli nuovi da 22 fonti su 22, ma BeInCrypto e Crypto Briefing avevano la pagina piena (qualche
articolo fra un giro e l'altro può essere perso); 39 conti di Hyperliquid letti; controlli in avanti delle 16:22: niente di nuovo. Idee
nuove: niente di nuovo. **Voce 8**: il demo ora conta a ogni ribilancio le variazioni che restano sotto il minimo di Binance (solo
lettura); riavvio chiesto alla macchina (ops 0709), detto prima al proprietario.
**Giro delle 20:17.** Notizie: 95 articoli nuovi da 22 fonti su 22 (Crypto Briefing piena solo nella prima pagina: la seconda la
copre); 39 conti di Hyperliquid letti; controlli in avanti delle 20:22: niente di nuovo. Idee nuove: niente di nuovo. BeInCrypto era
stata piena due volte oggi (12 articoli, circa 5 ore): da oggi si legge anche la sua seconda pagina (23 fonti). G1: niente di nuovo da
misurare prima del ribilancio della mezzanotte, il primo vero del demo da 280 (demo a 267,99 alle 15:59, come alle 08:00).

### 7 novembre 2026 (00:30 UTC)

**Giro delle 00:17.** Notizie: 49 articoli nuovi da 23 fonti su 23 (con la seconda pagina di BeInCrypto), nessuna piena; 39 conti di
Hyperliquid letti; controlli in avanti delle 00:22: niente di nuovo. Idee nuove: niente di nuovo. **Il primo ribilancio vero del demo da
280**: 5 ordini, 50 variazioni sotto il minimo di Binance (19,2% del conto): il 91% saltate, come la prova 148 diceva (90%). **Capito
oggi**: con 280 USDT G1 sul conto vero si comporta come previsto sul passato.
**Giro delle 04:17.** Notizie: 13 articoli nuovi da 23 fonti su 23, nessuna piena; 39 conti di Hyperliquid letti; controlli in avanti
delle 04:22: niente di nuovo. Idee nuove: niente di nuovo. G1: niente di nuovo da misurare (demo a 268,34 alle 01:01, con i 5 ordini
del giorno ancora in corso); la prossima lettura è il riepilogo di lunedì.
**Il demo a 1.000 dalla mezzanotte (06:00).** Il proprietario: «cancella i 280 in demo e riparti a mezzanotte con il demo a 1000». Il
demo ora tiene un capitale nuovo in attesa fino alla decisione di G1 dopo, e lì chiude tutto, archivia la fase e riapre da zero (come
farà il conto vero). Prima il riavvio con il codice nuovo, poi il file a 1.000 (con il codice vecchio sarebbe partito subito).
**Giro delle 08:17.** Notizie: 16 articoli nuovi da 22 fonti su 23; 35 conti di Hyperliquid letti su 39; controlli in avanti delle 08:20:
niente di nuovo. Idee nuove: niente di nuovo. G1: il rapporto di stato delle 07:03 mostra il capitale nuovo da 1.000 USDT in attesa della
mezzanotte (demo a 268,52 sui 280); niente di nuovo da misurare prima del ribilancio.
**Giro delle 12:17.** Notizie: 38 articoli nuovi da 22 fonti su 23; 39 conti di Hyperliquid letti; controlli in avanti delle 12:20:
niente di nuovo. Idee nuove: niente di nuovo. G1: niente di nuovo da misurare prima della mezzanotte. **I subagent** (richiesta del
proprietario): quattro agenti in `.claude/agents/`, blocco dei segreti, regole dei token in `CLAUDE.md`; collaudo in
`docs/collaudo_agenti.md` (auditor FAIL con i tre errori voluti, segreti bloccati, revisore REQUEST CHANGES); il revisore ha trovato
un problema vero (la parità col backtest spegne i fermi: backlog P26). **Capito oggi**: un revisore indipendente con una checklist
fissa trova anche ciò che non gli si chiede.
**Giro delle 16:17.** Notizie: 51 articoli nuovi da 22 fonti su 23; 39 conti di Hyperliquid letti; controlli in avanti delle 16:20:
niente di nuovo. Idee nuove: niente di nuovo. **Percorso degli ordini**: corretti i 9 problemi Alti della revisione e i problemi nuovi
25-33, approvati dal revisore (commit 013f9426); gli allarmi del demo ora si vedono in dashboard e nel rapporto. Il riavvio aspetta
l'ok del proprietario. **Capito oggi**: una correzione può aprire un problema nuovo (il 25, posizione doppia dopo un annullo
rifiutato): la seconda revisione l'ha trovato prima che girasse.
**Riavvio con le correzioni (18:54 UTC)**, ok del proprietario («ok riavvia adesso»): il bot gira il commit 78bb70e3, che contiene le
correzioni approvate (013f9426); la riga nuova d'avvio dice `DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True` (la parità
col backtest è quella del vecchio paper, permessa solo con `DRY_RUN` vero: con `DRY_RUN` falso l'avvio ora si rifiuta). Nessun errore
nel log dopo l'avvio (`ops/results/0718-7nov-log-dopo-riavvio-correzioni.md`).
**Giro delle 20:17.** Notizie: 36 articoli nuovi da 23 fonti su 23; 39 conti di Hyperliquid letti; controlli in avanti delle 20:20:
niente di nuovo. Idee nuove: niente di nuovo. G1: niente di nuovo da misurare prima della mezzanotte (demo a 268,12 sui 280, il
capitale da 1.000 in attesa della decisione di G1).

### 8 novembre 2026 (00:20 UTC)
**Giro delle 00:17.** Notizie: 21 articoli nuovi da 22 fonti su 23; controlli in avanti delle 00:20: niente di nuovo. Idee nuove:
niente di nuovo. **Il demo a 1.000 è partito da zero alla mezzanotte, come chiesto dal proprietario.** Alle 00:18:20 il demo ha chiuso
le 52 posizioni della fase da 280 con 0 errori (valore vero del conto demo 5.347,91), alle 00:19:09 la decisione di G1 ha messo 48
ordini limite, 1 rifiutato (龙虾USDT, «Invalid symbol», come ogni giorno; ICPUSDT sul demo non c'è). Primo stato: equity 999,59 su
1.000 (−0,04%, le spese d'ingresso), 19 posizioni lunghe e 9 corte già eseguite, sotto il minimo di Binance solo **2 variazioni (0,8%
del conto) contro le 50 (19,2%) della prima notte a 280**; stop sul conto a 650 (`ops/results/0719-8nov-log-passaggio-1000.md`,
`0720-8nov-stato-passaggio-1000.md`). **Capito oggi**: la partenza da zero alla mezzanotte funziona senza errori ed è quella che farà il
conto vero; il primo giorno però apre tutto da zero (ordini grandi), quindi la misura vera dei minimi a 1.000 è il ribilancio di domani
notte (la prova 148 se ne aspetta eseguibile il 23% delle variazioni, il 77% del giro).
**Giro delle 04:17.** Notizie: 18 articoli nuovi da 22 fonti su 23; 39 conti di Hyperliquid letti su 39; controlli in avanti delle
04:22: niente di nuovo. Idee nuove: niente di nuovo. **Il demo a 1.000 dopo quattro ore** (`ops/results/0721-8nov-stato-demo-1000-dopo-4-ore.md`):
dei 48 ordini di G1, 45 eseguiti a limite e 3 a mercato, nessuno in attesa; 24 posizioni lunghe e 24 corte; equity 1.001,80 (+0,18%),
stop sotto 652,35. Scarto fra posizioni vere e volute 7,5% del conto, quasi tutto dalle due monete che il demo non ha (ICPUSDT 4,3%,
龙虾USDT 1,9%); nessun errore nuovo (l'ultimo è del 24 ottobre).
**Mattino delle 06:13 (domenica).** Notizie: 7 articoli nuovi da 22 fonti su 23; 39 conti di Hyperliquid letti; la copia dei trader
aggiornata (`research/trader_copiati/HYPERLIQUID_CONTO.md`). **La prova in avanti del programma 5 e il paper delle candidate del
programma 6 oggi non sono stati aggiornati**: il disco del contenitore di questa sessione ha settori illeggibili (428 errori di lettura
nel registro del sistema). Prima erano illeggibili tutti i file di pandas (sostituiti con una copia nuova), poi alcuni archivi dei prezzi
scaricati da Binance: i due calcoli si fermano con «Bus error» mentre li leggono. Gli scarichi dei dati nuovi sono andati a buon fine e
sono committati. È un guasto della macchina della sessione, non del bot (che gira sulla VPS). Per rimediare bisogna trovare gli archivi
rovinati nella cartella dei dati e riscaricarli; la lettura di quella cartella è vietata dalle regole dei token, quindi si chiede al
proprietario.
**Giro delle 08:17.** Notizie: 11 articoli nuovi da 23 fonti su 23; 39 conti di Hyperliquid letti. **Contenitore nuovo**: la sessione
gira su una macchina nuova, con il disco sano (0 errori di lettura), ma senza la cartella dei dati di mercato e senza i file di lavoro.
Lo script dei controlli in avanti, che stava fra i file di lavoro, ora è nel repo (`research/programma7/controlli_avanti.py`) con
l'elenco delle monete già viste (`controlli_avanti_coinbase.json`, 246 monete su Coinbase con il perpetuo di Binance): le prime candele
di Coinbase dal 5 ottobre mostrano solo due monete quotate dopo il 6 ottobre, PONS (7 ottobre, prima della misura in avanti) e STABLE
(27 ottobre, già in tabella). Controlli delle 08:30: niente di nuovo. Idee nuove: niente di nuovo. Gli aggiornamenti del mattino dei
programmi 5 e 6 ripartono adesso, con i dati riscaricati da zero.
**Giro delle 12:17.** Notizie: 30 articoli nuovi da 23 fonti su 23; 39 conti di Hyperliquid letti; controlli in avanti delle 12:20:
niente di nuovo (246 monete su Coinbase con il perpetuo, nessuna nuova). Idee nuove: niente di nuovo. G1: niente di nuovo da misurare
prima del ribilancio di mezzanotte (la misura vera dei minimi a 1.000 USDT). Nella mattina: due agenti nuovi (chi migliora le
strategie in corso, chi sceglie quale usare in produzione), la regola del proprietario che nessuna strategia del paper o del demo si
spegne (con il suo test), e la fase 1 del conto vero (i problemi rimasti del demo) approvata dal revisore al quarto giro
(`docs/conto_vero.md`); il riavvio del demo aspetta l'ok del proprietario. **Capito oggi**: ogni giro di correzioni sul percorso
degli ordini ha aperto un problema nuovo (40, 47, 50), sempre trovato dal revisore prima del commit: la revisione a giri serve.
**Giro delle 16:17.** Notizie: 40 articoli nuovi da 23 fonti su 23; 39 conti di Hyperliquid letti; controlli in avanti delle 16:20:
niente di nuovo. Idee nuove: niente di nuovo. G1: niente di nuovo da misurare prima del ribilancio di mezzanotte. La prova in avanti
del programma 5 è aggiornata con i dati scaricati da zero (le operazioni di ieri identiche); il paper delle candidate del programma 6
è ancora in corso (lo scarico da zero dei dati di tutte le monete richiede più di due ore).
**Riavvio con la fase 1 del conto vero (19:02 UTC)**, ok del proprietario («ok riavvia il demo, G1 neutra la decide l'allocatore
lunedì»): il bot gira il commit 83ddb809, che contiene la fase 1 approvata (1a8522f; nessuna modifica al bot dopo); riga d'avvio
`DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True`, nessun errore (`ops/results/0722-*`, `0723-*`). Stato delle 19:04
(`0724-*`): demo a 994,82 su 1.000, 24 posizioni per lato, nessun allarme; lo stop dice il livello nuovo (652,35, il più alto fra −35%
dal massimo e il 65% del capitale). La scelta fra G1 e G1 neutra per i soldi veri la fa portfolio-allocator lunedì.
**Giro delle 20:17.** Notizie: 38 articoli nuovi da 23 fonti su 23; 39 conti di Hyperliquid letti; controlli in avanti delle 20:20:
niente di nuovo. Idee nuove: niente di nuovo. G1: niente di nuovo da misurare prima del ribilancio di mezzanotte; il demo ha fatto il
primo giro con la fase 1 alle 19:05 senza errori né allarmi (`ops/results/0725-*`). Conto vero, fase 2 (il codice spento): la prima
revisione dice REQUEST CHANGES (due Alti: le protezioni con il conto spento e la versione approvata; nessun Bloccante; con `DRY_RUN`
falso il vecchio sistema non manda ordini né chiude posizioni, verificato), correzioni in corso; le decisioni del proprietario sono in
`reviews/reports/2026-11-08-fase2-conto-vero.md`.
**Conto vero, fase 2 (sera)**: il codice del conto vero di Binance per G1 è committato **spento** (ff89531), approvato da
live-path-reviewer al terzo giro più il controllo del problema 71. Il canale della macchina, che ora porta anche il tag della versione
approvata, risponde (`ops/results/0726-*`: la fotografia dice «conto vero spento»). Il bot lo caricherà al prossimo riavvio, con l'ok
del proprietario; prima dell'accensione restano la protezione del tag, i problemi 66, 70, 72, 73, la dashboard e le decisioni del
proprietario (`docs/conto_vero.md`). **Capito oggi**: con i soldi veri il punto debole non è il codice degli ordini ma chi può dire
«questa versione è approvata»: oggi lo può fare anche una sessione.

### 9 novembre 2026 (00:25 UTC)
**Giro delle 00:17.** Notizie: 41 articoli nuovi da 22 fonti su 23; 39 conti di Hyperliquid letti; controlli in avanti delle 00:20:
niente di nuovo. Idee nuove: niente di nuovo. **G1 sul demo a 1.000, il primo ribilancio normale** (`ops/results/0727-*`, `0728-*`):
19 ordini, 38 variazioni sotto il minimo di Binance (6,7% del conto), quindi eseguibile il 33% delle variazioni contro il 23% atteso
dalla prova 148 e il 9% a 280; equity 995,20 (−0,48% dalla partenza dell'8 novembre, spese d'ingresso comprese). **Capito oggi**: a
1.000 USDT il demo esegue un terzo delle variazioni di ogni giorno, più di quanto la prova sul passato prevedeva (un giorno solo).
**Giro delle 04:17.** Raccolta e controlli in avanti delle 04:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare dopo il ribilancio di mezzanotte (la misura dei minimi è sopra).
**Riepilogo della settimana al proprietario (lunedì 9 novembre, mattina).** Paper dal 2 al 9 novembre (`ops/results/0690-*` e
`0729-*`): G1 +3,39%, G1 neutra +3,75%, G11 +4,03%, F5 +3,47%, eventi fermi (nessuna operazione). Demo a 1.000 dall'8 novembre: +0,27%.
Primo confronto di gate2-reconciler (`gate2/reports/2026-11-09-G1.md`): paper e demo seguono la ricerca (correlazione dei giorni 0,94 e
0,99), costi del demo a limite +26% sugli assunti, un giorno non spiegato (30 ottobre), soglie proposte da approvare. Primo giro di
portfolio-allocator (`allocazione/reports/2026-11-09.md`): regole proposte da approvare; applicandole uscirebbe «tieni G1»; nessuna
proposta di soldi veri possibile oggi (parità non ancora dimostrata).
**Giro delle 08:17.** Raccolta e controlli in avanti delle 08:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare fino al ribilancio di stanotte. In attesa del proprietario: le regole dell'allocatore (miscela sopra i 500 USDT), le soglie
del confronto settimanale e le decisioni del conto vero.
**Giro delle 12:17.** Raccolta e controlli in avanti delle 12:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare fino al ribilancio di stanotte.
**Giro delle 16:17.** Raccolta e controlli in avanti delle 16:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare fino al ribilancio di stanotte.
**Giro delle 20:17.** Raccolta e controlli in avanti delle 20:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare fino al ribilancio di stanotte. Nota sul giro delle 12:17: «piena» si riferiva alla sola prima pagina di Crypto Briefing; la
seconda pagina si legge dal 4 novembre e non era piena, quindi nessun articolo perso.
Le monete su Coinbase con il perpetuo di Binance passano da 246 a 245: TNSR è stata tolta da Coinbase (`TNSR-USD` «delisted»), mentre il
perpetuo di Binance è ancora attivo. Non tocca la misura in avanti delle quotazioni nuove (conta solo le entrate).

### 10 novembre 2026 (00:25 UTC)
**Giro delle 00:17.** Notizie: 77 articoli nuovi da 23 fonti su 23; controlli in avanti delle 00:20: niente di nuovo; idee nuove:
niente di nuovo. **G1 sul demo a 1.000, secondo ribilancio**: 8 ordini e 46 variazioni sotto il minimo (15% eseguibile); sui due giorni
il 24%, come la prova 148 prevedeva (23%); lo scarto dalle posizioni volute sale al 13,9% del conto. Demo +0,40% dall'8 novembre,
paper di G1 −0,97% negli stessi giorni (`ops/results/0730-*`, `0731-*`). **Capito oggi**: la prova sul passato con i minimi veri
prevede bene quanta parte del giro il conto piccolo riesce a eseguire.
**Giro delle 04:17.** Raccolta e controlli in avanti delle 04:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare dopo il ribilancio di mezzanotte.
**Mattino delle 06:13 (martedì).** Notizie: 30 articoli nuovi da 22 fonti su 23; copia dei trader di Hyperliquid aggiornata. Prova in
avanti del programma 5 (dati fino all'8 novembre): M-001c 326 su 400, M-002 e M-003 non passano. **Il conto a tavolino del programma 6
era fatto su un giorno a metà**: l'archivio di Binance aveva l'8 novembre per 232 monete su circa 715, e le decisioni settimanali del
lunedì 9 uscivano con 70 monete «nuove nell'universo» invece di 22. Corretto il pannello (`research/programma6/seconda.py`,
`giorni_parziali_in_coda`: un ultimo giorno con meno del 90% delle monete del giorno prima non si usa; test nuovo) e rifatto il conto
quando l'8 novembre era completo: 20 monete nuove. Il bot non è toccato (prende i prezzi da Binance, non dall'archivio). **Capito
oggi**: l'archivio pubblico pubblica un giorno nuovo moneta per moneta, nel corso di ore; ogni calcolo sul giorno più recente deve
controllare che sia completo.
**Giro delle 08:17.** Raccolta e controlli in avanti delle 08:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare fino al ribilancio di stanotte.
**Giro delle 12:17.** Raccolta e controlli in avanti delle 12:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare fino al ribilancio di stanotte. In corso: la dashboard nuova chiesta dal proprietario («pulita semplice e veloce da leggere»).
**Dashboard nuova (10 novembre)**, richiesta del proprietario («pulita semplice e veloce da leggere [...] in tempo reale»): prima
schermata «Strategie» (stato del bot e allarmi del demo in cima; ordini veri, cioè G1 sul demo con i pulsanti e il conto vero spento;
paper: G1, G1 neutra, G11, F5, eventi; le curve a 100 dalla stessa data; G1 demo contro G1 paper giorno per giorno), schede
«Dettagli» e «Archivio» (il vecchio sistema, niente cancellato). Verificata in locale con dati finti (modulo `dashboard/prova/`, attivo
solo con `DASHBOARD_PROVA=1`, mai su Vercel): tsc e build riusciti. Mancano nel bot la data e il capitale di partenza di ogni ramo.
**Giro delle 16:17.** Raccolta e controlli in avanti delle 16:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare fino al ribilancio di stanotte.
**Dashboard, seconda versione (10 novembre)**, dalle osservazioni del proprietario: in «Strategie» il confronto demo-paper diventa una
scheda corta (due numeri, la differenza, due piccole curve); «Dettagli» rifatta come «Strategie» (si sceglie la strategia; riquadri,
barre del giorno per giorno, pesi a barre, ultimo ribilancio, conto demo, il confronto giorno per giorno chiuso); «Archivio» com'era.
Scheda «Azioni» vuota per la sessione delle azioni, con i mattoni comuni (`dashboard/app/components/comuni/`) e la guida
`dashboard/GUIDA_SCHEDA_AZIONI.md` (scelta del proprietario: «la prima, prepara la scheda e la guida»). tsc e build riusciti, provata
con dati finti.
**Dashboard, terza versione (10 novembre)**: si chiama «Plancia»; in alto solo le aree (Crypto, Azioni), a sinistra il menu delle
pagine dell'area (sul telefono un pulsante che apre il menu); colonne giorno per giorno verdi in guadagno e arancioni in perdita; la
guida delle azioni dice come dichiarare le loro pagine. tsc e build riusciti, provata con dati finti.
**Giro delle 20:17.** Raccolta e controlli in avanti delle 20:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare fino al ribilancio di stanotte. Dashboard: menu di sinistra richiudibile anche sul computer; la sessione delle azioni ha
riempito la sua area (pubblicazione su Firebase sotto `/azioni`, pagina «Operazioni»).

### 11 novembre 2026 (00:25 UTC)
**Giro delle 00:17.** Notizie: 57 articoli nuovi da 24 fonti su 24; controlli in avanti: niente di nuovo; idee nuove: niente di
nuovo. **G1 sul demo a 1.000, terzo ribilancio**: 7 ordini e 47 variazioni sotto il minimo; sui tre giorni eseguibile il 20% (atteso
23%); scarto dalle posizioni volute 15,8% del conto e in crescita; demo +0,27% dall'8 novembre, paper di G1 −0,87% (`ops/results/0732-*`,
`0733-*`). **Capito oggi**: con il conto piccolo le posizioni vere si allontanano piano dalle volute; finora il demo fa meglio del paper
(un punto in tre giorni), ma tre giorni non dicono niente.
**Giro delle 04:17.** Raccolta e controlli in avanti delle 04:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare dopo il ribilancio di mezzanotte.
**Mattino delle 06:13 (mercoledì).** Notizie: 22 articoli nuovi da 23 fonti su 24; copia dei trader aggiornata. Prova in avanti (dati
fino al 9 novembre): M-001c 332 su 400 (−0,39% a trade). Conto a tavolino (dati fino al 9 novembre, 20 monete nuove nell'universo, il
giorno a metà non c'era): DXI per la prima volta sopra G1 sulle stesse monete (+4,45% contro +3,87% in 7 giorni); HLI −2,03% contro
+2,89%. Sette giorni: informazione, non verdetto.
**Le aree del repository (11 novembre)**, richiesta del proprietario («una cartella con crypto dove ci scrivi solo tu, una cartella
con stock dove ci scrive l'altra sessione e altre cartelle che magari creo dopo tipo Forex»): la mappa `AREE.md` e il blocco nel
codice `.claude/hooks/aree.py` (mappa `AREE.json`, test `tests/test_hook_aree.py`, 37 casi): ogni sessione scrive solo nella sua area e
nei file in comune; le due sessioni sono registrate (crypto e «trading stock»). Il trasloco delle crypto in `crypto/` è rimandato per
non fermare il bot sulla macchina. 2.730 test passano (la firma a parte).
**Giro delle 08:17.** Raccolta e controlli in avanti delle 08:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare fino al ribilancio di stanotte.
**Giro delle 12:17.** Raccolta e controlli in avanti delle 12:20: niente di nuovo; idee nuove: niente di nuovo; G1: niente di nuovo da
misurare fino al ribilancio di stanotte.
**Gli eventi fermi (11 novembre, domanda del proprietario).** Il paper degli eventi non apre da giorni perché mancano gli eventi, non
per un guasto: Binance quota pochissimi perpetui nuovi (dai contratti esistenti oggi, `exchangeInfo`: 31 a settembre 2025, 29 a ottobre
2025, poi 2-3 al mese da luglio 2026; negli ultimi 30 giorni uno solo, PREDICTUSDT, che è un contratto «pre-market» e non una moneta,
quindi escluso). Le monete appena quotate (N3) non hanno materia prima; il funding al tetto (E4) è raro per natura. **Capito oggi**: una
strategia a eventi dipende dal ritmo delle quotazioni, che nel 2026 è sceso di circa dieci volte. **Ricerca nuova ripartita**: la
prova 149, la 1:1:1 (regole in `research/programma7/OTTANTASETTESIMA.md`), affidata a strategy-researcher.
**Prova 149, la 1:1:1 (11 novembre)**: 10 monete (le più scambiate nel 2023: BTC, ETH, SOL, XRP, DOGE, APT, BNB, LTC, MATIC, BCH) × 4
ore e un giorno × tendenza, rottura e ritorno alla media, con i parametri fissi: **0 combinazioni su 60 passano l'esame** (t più alto
2,42, Sharpe corretto più alto 0,10 con 306 prove; `research/programma7/RISULTATI_OTTANTASETTESIMA.md`). Le migliori rendono molto ma
non tutti gli anni (MATIC 1d rottura +123% l'anno, 3 anni su 4). **Capito oggi**: anche a 4 ore e a un giorno le regole classiche sul
prezzo di una moneta sola non reggono l'esame; conferma la lezione di ottobre (i vantaggi che reggono vengono da ragioni economiche,
non dagli indicatori). Agente nuovo strategy-scout per le idee; il giro delle 4 ore fa avanzare la ricerca nuova a ogni giro.
**Prova 150, l'asimmetria dei minuti (11 novembre, proposta da strategy-scout)**: **no**. Finestra di 7 giorni −1,4% l'anno (Sharpe
−0,04, 3 anni su 6: +35,9% nel 2021, −50,1% nel 2026), finestra di 30 giorni −10,8% l'anno; correlazione con G1 circa zero, la miscela
50/50 con G1 peggiora G1 (`research/programma7/RISULTATI_OTTANTOTTESIMA.md`; 450 monete, minuti dal 2021 scaricati dall'archivio). Il
conto delle prove è 308. **Da sistemare**: sul disco nuovo le candele a 1 ora della ricerca (`research/data/p6h`) ci sono solo per
pochi giorni e 10 monete, quindi i ricalcoli di G1 nella ricerca trattano quasi tutti gli ordini limite come ordini a mercato;
vanno riscaricate (`python3 -m research.programma6.scarico_ore`) prima del prossimo confronto settimanale. **Capito oggi**: due idee
nuove provate e scartate in un giorno, con le regole scritte prima; il fattore «lotteria» pubblicato sulle azioni sulle crypto
funzionava nel 2021-2023 e poi si è rovesciato.
Le candele a 1 ora della ricerca sono di nuovo complete: riscaricate dall'archivio di Binance per le 360 monete passate nell'universo di
G1 dal 2021, senza errori; impronte unite in `research/programma6/scarico_ore.json`.
**Prova 151, il weekend dei perpetui su azioni (11 novembre, strategy-scout)**: «dati troppo corti» (23 lunedì da giugno, 123 contratti
su azioni americane), e i numeri sono negativi: −9,6% l'anno, le spese 3,6 volte il guadagno lordo (`research/programma7/RISULTATI_OTTANTANOVESIMA.md`).
Si ricalcola a tavolino una volta al mese. **Riesame** (idea 137): l'elenco delle prove bocciate di poco è in `research/riesame/ELENCO.md`;
la prima, la miscela F5 + M7 + K2 della prova 28, con l'esame corretto del 22-23 ottobre avrebbe lo Sharpe corretto 0,94 e 5 anni su
5: è da backtest-auditor. Conto delle prove 309.
**Riesame, prova 28 (F5 + M7 + K2), backtest-auditor**: **PASS tecnico** (numeri rifatti con i dati di oggi: miscela Sharpe 2,15,
t 4,73, 5 anni su 5, discesa −28,4%; nessuno sguardo nel futuro; con costi doppi 2,01; `audits/reports/2026-11-11-PROVA28_K2_F5M7K2.md`).
Due Alti sull'esame: lo Sharpe corretto è 0,75 contando le prove del registro (309) e 0,89 contando i gruppi di prove simili (80), con
la soglia a 0,80; e le regole scritte prima la dichiarano una «costruzione» che non diventa candidata (scelte fatte dopo aver visto i
risultati). Decisioni chieste al proprietario. A 280 USDT la miscela scende a 1,53; K2 e M7 non esistono nel bot.
**Decisioni del proprietario (11 novembre, sera)**: «famiglie e misurala a tavolino». Lo Sharpe corretto conta le famiglie di prove
simili (per la miscela 0,89, sopra la soglia di 0,80); la miscela F5 + M7 + K2 è già nel conto a tavolino del programma 6 (+2,70% nelle
prime 2 settimane, `research/programma6/paper/PAPER.md`) e andrà nel riepilogo di ogni lunedì. Le prove 149-151 non cambiano verdetto
con il conto per famiglie (t sotto 3 e rendimenti negativi o quasi nulli).
**Riesame, prova 113 (le monete nuove distribuite gratis)**: resta bocciata anche con i dati corretti (p 0,0268 contro 0,01). Il
riesame ha trovato un errore vecchio: il file degli eventi delle monete nuove (prova 32) era di prima di una correzione e aveva perso 19
eventi; il verdetto della 32 non cambia (p 0,0020), ma il file va rifatto e con lui le prove che lo leggono (backlog P32). **Capito
oggi**: il riesame serve anche quando non promuove niente: trova file vecchi che altre prove usano ancora.

### 12 novembre 2026 (00:25 UTC)
**Giro delle 00:17.** Notizie: 88 articoli nuovi da 24 fonti su 24; controlli in avanti: niente di nuovo. **G1 sul demo a 1.000, quarto
ribilancio**: 10 ordini, 43 variazioni sotto il minimo; sui quattro giorni eseguibile il 20% (atteso 23%); scarto dalle volute 12,2%;
demo −0,99% dall'8 novembre contro −2,08% del paper di G1 (`ops/results/0734-*`, `0735-*`). Ricerca: in corso il rifacimento del file
degli eventi delle monete nuove (backlog P32).
**Il file degli eventi delle monete nuove rifatto (backlog P32)**: 632 eventi (19 recuperati); nessun verdetto cambia (prova 32 +4,26%
per evento, p 0,0020; 113 resta bocciata; N3 a portafoglio Sharpe 0,64; G1 più eventi 2,83). Restano l'elenco ufficiale dei contratti
che non sono monete (24 eventi del 2026 su 87 sospetti) e due script vecchi da rifare.
**Giro delle 04:17.** Raccolta (27 articoli da 23 fonti su 24) e controlli in avanti: niente di nuovo. Con l'elenco ufficiale di Binance:
38 degli 87 eventi delle monete nuove del 2026 nella ricerca sono contratti su azioni o fondi (il bot li esclude già); nessuno di questi
contratti è mai entrato fra le 100 monete di G1, quindi G1 non è toccato. Le monete nuove vere del 2026 rendono −0,80% a evento (backlog
P32). **Capito oggi**: nel 2026 Binance quota più contratti su azioni che monete nuove; la ricerca deve riconoscerli dal tipo, non dal
nome.
**Controllo degli agenti e dei punti in sospeso (12 novembre, richiesta del proprietario).** Trovato: la revisione di G1 con
backtest-auditor promessa l'8 novembre non era stata fatta (lanciata ora); la modalità verifica del ricercatore non era mai stata usata
(le prove 149-151 hanno avuto 5-7 letture delle regole scelte da chi calcolava: da oggi si fa prima del calcolo); il piano di G1 non
aveva passi aperti per strategy-improver (aggiunte le voci 9-13); indice della ricerca e stato della sessione fermi al 7-8 novembre
(aggiornati). Sui punti per il proprietario: **la regola di GitHub consigliata l'8 e l'11 novembre non basta**, perché la sessione
agisce su GitHub come l'utente del proprietario (`get_me`); nella lista delle sue decisioni ne mancavano quattro chieste dal revisore;
le soglie proposte del confronto settimanale sono già superate per le monete che il demo non ha (ICPUSDT oltre il 2% per quattro
giorni; monete mancanti circa 7% contro 3%). Lista corretta in `docs/conto_vero.md`. **Capito oggi**: rileggere i rapporti invece di
andare a memoria ha trovato un consiglio sbagliato sui soldi veri prima che servisse.
**Le regole di Firebase pubblicate (12 novembre, foto del proprietario)**: chiuse e con il suo identificativo, ma senza i due blocchi dei
comandi del demo: i pulsanti «Chiudi tutto» e «Riparti» del demo in dashboard sono rifiutati da Firebase dal giorno in cui sono nati
(7 novembre); funzionano lo stop automatico e i comandi da file. Dati al proprietario i due blocchi da aggiungere. Per la versione dei
soldi veri ha scelto l'approvazione dalla dashboard: lavoro avviato. **Capito oggi**: un pulsante d'emergenza va provato fino in fondo,
regole pubblicate comprese; averlo nel codice e nei test non basta.
**La revisione di G1 con backtest-auditor (12 novembre)**: PASS tecnico, i conti rifatti da capo tornano (Sharpe 1,98; a 280 USDT 1,90;
ogni anno positivo; nessun dato del futuro). Ma quattro problemi Alti: l'esame passa solo se gli ordini limite pagano davvero la
commissione bassa (a 280 USDT 0,81 contro la soglia 0,80; tutto a mercato 0,77); la soglia scritta prima era 0,95; una moneta venduta
è arrivata al 43,7% del capitale; il funding del demo è circa il 40% sotto il paper negli ultimi due giorni
(`audits/reports/2026-11-12-G1_CONTO_VERO.md`). Avviati il confronto su funding e commissioni e le regole della prova 152 sulla
concentrazione. **Capito oggi**: G1 guadagna davvero sul passato, ma il suo margine sopra l'esame sta tutto nell'ipotesi che gli ordini
limite si eseguano a basso costo, e quella ipotesi sul conto non l'abbiamo mai misurata.
**Prova 152, la concentrazione di G1 (12 novembre)**: il tetto del 20% per moneta dimezza il peso peggiore di una moneta venduta (dal
43,7% al 20,0%) per 0,03 di Sharpe (1,95 contro 1,98) e 2,5 punti di discesa in più; secondo l'esame scritto non passa (ordini saltati a
280 USDT: 8 in più su circa 123.000). Le regole erano state verificate e corrette due volte prima del calcolo (10 ambiguità, poi una
definizione). **Confronto del demo**: funding al 70% del paper in 4 giorni, commissione dell'8 novembre circa 0,038% (stima): servono
le esecuzioni dalla macchina (backlog P33). Conto delle prove 312. **Capito oggi**: limitare il peso di una moneta costa poco sul
passato; quello che non sappiamo è quanto costano davvero gli ordini sul conto.

**Voce 12 di G1, il lato venduto nel 2026 (12 novembre, misura di strategy-improver, `research/programma7/misure_g1/voce12_rapporto.md`)**:
la perdita del lato venduto nel 2026 (−13,4 punti al 4 ottobre: prezzo −20,4, funding +9,4, spese −2,5) è concentrata, non è il
mercato intero: monete piccole −14,5 contro medie +1,8 e grandi −0,7; monete con meno di un anno sul perpetuo −10,0; 176 giornate di
rialzo oltre il 20% su monete vendute (altri anni 22-85) valgono −119,3 sul prezzo; le 10 giornate peggiori valgono −19,7 da sole.
Non è un caso unico (2021 −150,1, 2023 −17,0). Il funding resta normale. **Capito oggi**: G1 perde quando vende monete piccole e
nuove che fanno fiammate; la prova 152 (tetto al peso) tocca proprio questo. Un'uscita dopo un rialzo forte sarebbe una prova nuova,
con le regole scritte prima.
**12 novembre, pomeriggio (cosa abbiamo capito)**: (1) **le commissioni vere del demo** (prima lettura da Binance,
`ops/results/0736-*`): a regime 0,025% del valore scambiato, come il paper; il ribilancio da vuoto costa 0,032% perché metà degli
ordini limite al prezzo mark si eseguono subito a commissione da mercato; commissione del conto demo 0,02% e 0,04%. (2) **Il funding
del paper si perdeva** quando Binance pubblicava un regolamento in ritardo (due difetti in `f5.py`, uno in `eventi.py`, corretti e
approvati, `reviews/reports/2026-11-12-funding-dei-paper.md`; valgono dal prossimo riavvio): il paper incassava un po' meno, quindi lo
scarto del demo (70% del paper) resta da spiegare. (3) **Lo Sharpe corretto contava solo le prove fino alla 102**: con il mazzo
completo e corretto (`research/programma6/MAZZO_ASTICELLA.md`, revisione `audits/reports/2026-11-12-MAZZO_ASTICELLA.md`) G1 scende da
0,867 a 0,755 (0,945 contando le prove fino alla 57, quando è stata trovata), la miscela F5 + M7 + K2 da 0,890 a 0,812: decisione di
metodo al proprietario. (4) Riesami chiusi (28, 113, 96, 55): nessuna prova bocciata di poco cambia verdetto. (5) Il lato venduto di
G1 perde nel 2026 sulle monete piccole e nuove con le fiammate (voce 12).
**Prova 153, il libro degli ordini fra le monete (12 novembre, sera)**: idea di strategy-scout, regole verificate e corrette prima del
calcolo, 137.200 file di Binance scaricati: **non passa, va al contrario dell'ipotesi** (A −40,9% l'anno, t −3,09; B −26,4%, t −2,45;
nessun anno positivo). Il verso opposto non regge negli anni (solo il 2025 positivo). Conto delle prove 314. **Capito oggi**: gli ordini
fermi vicino al prezzo, misurati giorno per giorno, non dicono dove andrà la moneta il giorno dopo nel verso atteso.
**Prova 154, la dimensione media dello scambio (13 novembre, notte)**: idea di strategy-scout con un dato mai usato (il numero di scambi
delle candele), regole verificate e corrette prima del calcolo: **non passa** (A +0,08% l'anno, t 0,01; B −4,7%, t −0,38; 2 anni
positivi su 5; il contrario non rende). Conto delle prove 316. **Capito oggi**: chi scambia (piccoli o grandi, misurato dalla
dimensione media) non dice nulla sulla direzione delle monete il giorno dopo; la ricerca fra monete ogni giorno, fuori dal funding, ha
dato 0 su 6 varianti nelle ultime tre prove (152 a parte).

**Giro delle 08:17 del 13 novembre**: raccolta (24 fonti su 24) e controlli in avanti (nessun annuncio di chiusura, nessuna moneta
nuova su Coinbase). **Ricerca nuova**: strategy-scout non ha trovato idee con un perché forte; le cinque valutate sono nella coda del
registro (idee 138-140) con il perché no. **G1, voce 9** (`research/programma7/misure_g1/voce9_rapporto.md`, fonti `ops/results/0721-0738`):
lo scarto fra posizioni vere e volute del demo a 1.000 USDT (8,9-15,8% del conto) si spiega quasi tutto con le variazioni sotto il
minimo di Binance (6-10% a regime, 22% degli ordini, come il 23% atteso dalla prova 148) più le monete che il demo non ha (ICP fino al
10 novembre, 龙虾USDT, IRYSUSDT); il demo resta sopra il paper (−0,99% contro −2,08% all'11 novembre) e nei giorni 9-13 il demo ha
perso 0,23 punti sul paper, tutti di funding. **Capito oggi**: (1) il conto piccolo non costa in prezzo quanto si temeva, la differenza
col paper è nel funding incassato; (2) **una trappola della ricerca**: dopo l'ultimo file mensile del funding (31 ottobre) il pannello
mette la media dei 90 giorni prima, lo stesso numero ogni giorno, e il ricalcolo di G1 sui giorni di novembre usciva sbagliato di 3
punti; con la stima dall'indice del premio torna sui giorni di controllo (6-7 novembre) ma resta 2,2 punti sotto il paper l'8-11
novembre, da chiarire quando esce il funding vero di novembre (nota in `research/INDEX.md`).
**Giro delle 12:17 del 13 novembre**: raccolta (24 fonti su 24) e controlli in avanti (niente di nuovo). **G1, voce 11**
(`research/programma7/misure_g1/voce11_rapporto.md`, fonti `ops/results/0720-0738`): il demo fa meglio del paper dall'8 novembre
(+0,62 punti all'ultima lettura) **solo per il primo giorno** (+0,84): il paper vendeva JCTUSDT (peso 0,39%), salita del 303% l'8
novembre, e il demo non l'aveva aperta perché 3,9 USDT sono sotto il minimo di Binance. A regime (9-13 novembre) il paper
**sopravvaluta** il conto vero di circa 0,045 punti al giorno, tutti di funding (il demo incassa il 20% in meno). **Ricerca nuova**:
strategy-scout propone la prova 155, G1 frenata nei giorni in cui l'indice di paura delle opzioni sul Bitcoin è alto (regole committate
prima di ogni calcolo; verifica in corso). **Capito oggi**: per i soldi veri si conta circa −0,05 punti al giorno rispetto al paper;
la vendita delle monete piccole e appena nate con le fiammate (voce 12) torna anche nel demo: un caso solo ha fatto 1,17 punti.
**Prova 155, G1 frenata dall'indice di paura delle opzioni (13 novembre, pomeriggio)**: idea di strategy-scout, regole verificate e
corrette prima del calcolo; dati del DVOL di Deribit dal 24 marzo 2021, giudizio dal 21 settembre 2021 al 4 ottobre 2026. **Non passa**:
mezza esposizione nei giorni di paura alta (A) porta lo Sharpe da 1,70 a 1,77 e la discesa massima da −30,1% a −21,6%, ma costa 2 punti
l'anno e la differenza con G1 non è distinguibile dal caso (t −0,79); lo Sharpe corretto è 0,51 (B 0,47). Conto delle prove 318.
**Capito oggi**: (1) G1 guadagna poco nei giorni di paura alta (+14% l'anno contro +46% negli altri), ma toglierla in quei giorni non
paga abbastanza; il freno resta un numero utile per il capitale piccolo, non una regola. (2) Le spese di G1 sul passato erano un po'
sovrastimate: nel calcolo di ottobre 6.105 ordini su 117.045 non avevano le candele a 1 ora e si contavano a mercato, oggi 137
(spese totali 0,3665 contro 0,3774, circa 0,19 punti l'anno in meno; il 2024 e il 2025 identici).
**Giro delle 16:17 del 13 novembre**: raccolta (24 fonti su 24) e controlli in avanti (niente di nuovo); lo scout non trova idee negli
annunci di Binance (tutte le categorie già nel registro). **G1, voce 10** (`research/programma7/misure_g1/voce10_rapporto.md`): il
«30 ottobre» del confronto settimanale è in realtà la finestra dal ribilancio del 29 a quello del 30 (paper +4,40, ricerca +2,75); nella
ricerca TRXUSDT pesava il 34,7% e da sola ha fatto +2,5 punti; l'orario d'ingresso del paper (mark delle 00:05 contro apertura delle
00:00) spiega circa 0,65 punti, il resto aspetta i pesi per moneta del paper. **Capito oggi**: un giorno con una moneta a un terzo del
lato pesa più di tutto il resto (la concentrazione della voce 13 torna anche qui).
**Giro delle 20:17 del 13 novembre**: raccolta (24 fonti su 24) e controlli in avanti (niente di nuovo). **G1, voce 6**: nel paper dal
23 ottobre G1 +4,54%, G11 +5,84% (dal 6 novembre G1 +0,38%, G11 −0,90%): il vantaggio di G11 scende da 2,7 a 1,3 punti, non si
distingue dal caso. **Ricerca**: nessuno scout nuovo (tre oggi, l'ultimo senza idee); il test del mazzo dello Sharpe corretto falliva
dal commit della prova 154 perché le prove 153-155 non c'erano: aggiunte, G1 0,757 e la miscela 0,813 (quasi uguali). Test: 2.797
passati; uno (`test_firma_dei_tre_tipi_di_chiave`) fallisce in questo contenitore per una libreria di crittografia mancante, anche
senza la modifica. **Capito oggi**: ogni prova nuova deve entrare nel mazzo nello stesso commit dei risultati, se no l'esame delle
prove dopo conta meno prove di quelle fatte.
**14 novembre, 04:40 UTC, il sesto ribilancio del demo** (`ops/results/0740-14nov-stato-ribilancio-1000.md`): demo 1.007,27 (+0,73%
dall'8 novembre), G1 nel paper +1,07%: il demo ora è 0,34 punti sotto. Il 13 novembre il demo ha fatto 1,15 punti meno del paper in un
giorno; la moneta che il demo non ha (龙虾USDT, −7,3%) ne spiega circa 0,23, il resto aspetta i pesi per moneta del paper. **Capito
oggi**: la stima di stamattina del costo del conto vero (−0,045 punti al giorno, voce 11) è troppo ottimista se un giorno come il 13
si ripete; con 6 giorni non si sa ancora, il confronto di lunedì lo misura.
**Giro delle 08:17 del 14 novembre**: raccolta (24 fonti su 24) e controlli in avanti (niente di nuovo); lo scout non trova idee forti
(la deriva del Bitcoin prima delle riunioni della Banca centrale americana ha troppi pochi casi: idea 142, non si fa). **Prova 156, G1
che esce dal lato venduto dopo una fiammata** (voce 12; regole di strategy-improver, verificate e corrette prima del calcolo, eseguite
da strategy-researcher): **non passa**. La variante a 7 giorni ha Sharpe 2,07 contro 1,99 e discesa −25,8% contro −30,1%, ma la
differenza con G1 sta dentro il caso (t 0,60), viene quasi tutta dal 2021 ed è positiva solo in 2 anni su 5 fra il 2021 e il 2025;
Sharpe corretto 0,79. Conto delle prove 320; la prova entra nel mazzo dello Sharpe corretto nello stesso commit. **Capito oggi**: le
monete vendute da G1 che salgono di colpo, nella mediana, nei giorni dopo non continuano a salire: il danno è tutto nel giorno della
fiammata, e una regola che esce dopo non lo evita. Per difendersi servirebbe agire prima (un tetto o uno stop dentro la giornata), e il
tetto è già stato provato (prova 152).
**Giro delle 16:17 del 14 novembre**: raccolta (24 fonti su 24) e controlli in avanti (niente di nuovo). **Lo stato della macchina ora
scrive i pesi di oggi di G1 moneta per moneta, nel paper e sul demo** (sola lettura; revisione con due giri, APPROVE dopo le correzioni,
senza riavvio; commit 96c6094). Prima lettura alle 16:41: il demo tiene il 179% di esposizione lorda contro il 200% del paper, con 3,8
punti di monete che il demo non ha e il resto più piccolo quasi su ogni moneta. **Capito oggi**: una parte del ritardo del demo sul paper
può venire da un'esposizione più bassa di circa un decimo; le letture dei prossimi giorni diranno quanto è movimento dei prezzi e quanto
resti sotto il minimo.
**Giro delle 20:17 del 14 novembre**: raccolta e controlli in avanti (niente di nuovo). **Correzione della lettura delle 16:41**: portando
il paper ai prezzi della lettura (prezzi pubblici di Binance) la sua esposizione è il 186,8%, non il 200%; il demo (179,3%) ne tiene circa
il 4% in meno, metà per le monete che non ha. **Capito oggi**: la differenza di esposizione non spiega il ritardo del demo; restano da
spiegare il funding incassato in meno e il giorno del 13 novembre, con le letture moneta per moneta dei prossimi giorni.
**14 novembre, sera, la domanda del proprietario su G1 e il mercato** (`research/programma7/misure_g1/g1_e_il_mercato.py`): sul passato
(2021-2026) G1 guadagna quasi tutto nei giorni in cui il mercato scende (+0,41% al giorno in media, somma +402 punti) e perde un poco in
quelli in cui sale (−0,08%, somma −90), ogni anno; il funding entra uguale in tutti e due. **Capito oggi**: G1 è una protezione nei giorni
di ribasso più che una scommessa al ribasso; il suo rischio è un mercato che sale a lungo con le monete affollate che salgono di più
(il lato venduto della voce 12).
**14 novembre, sera, G1 nei rialzi e G1 neutra** (domanda del proprietario; `research/programma7/misure_g1/g1_nei_rialzi.py`): per mese G1
non segue il mercato e nei mesi di forte rialzo guadagna come in quelli di forte ribasso (+6,2% e +5,7% al mese in media); il suo periodo
peggiore è stato quello prima dell'halving del 2024, quando salivano le monete piccole e affollate (novembre 2023 - aprile 2024: G1 −21,3%,
G1 neutra −15,3%). **Capito oggi**: il nemico di G1 non è il rialzo, è il rialzo delle monete affollate; G1 neutra ne attenua solo una
parte e dal 2025 rende meno (Sharpe corretto 0,70 contro 0,75).
**15 novembre, 04:40 UTC, il demo contro il paper** (`ops/results/0744-15nov-stato-ribilancio-1000.md`, `research/programma7/misure_g1/voce11_attribuzione_14nov.py`):
il 14 novembre demo +2,26% contro paper +3,51%; con i pesi moneta per moneta si spiegano 0,96 dei 1,25 punti: 0,59 da una sola moneta
che il paper vende e il demo non ha (龙虾USDT, −18,5% quel giorno; sul conto vero esiste), il resto da posizioni vendute un po' più piccole
sul demo. **Capito oggi**: il ritardo del demo nei giorni forti viene soprattutto da monete che il demo non ha; il conto vero le avrebbe.
**15 novembre, le prove chieste dal proprietario** (prova 157 funding coperto, prova 158 G1 con più leva, prova 159 base dei trimestrali):
la **157 passa l'esame scritto** (Bitcoin ed Ether comprati a pronti e venduti sul perpetuo: +10,5% l'anno sul capitale, discesa −0,4%,
62 mesi positivi su 70, Sharpe corretto 1,00; ma dopo il 2021 rende 1-14% l'anno) ed è da backtest-auditor, che attacca il margine del
perpetuo nei rialzi lunghi. La **158 non passa**: con la leva al 300-400% lo Sharpe resta quello di G1 (corretto 0,74-0,76), la discesa
arriva a −42/−47% e lo stop scatta 1-2 volte. **Capito oggi**: la fonte di guadagno più regolare che abbiamo trovato è il funding
coperto; rende poco ma quasi senza discese, e si muove quasi indipendente da G1 (correlazione 0,15).
**15 novembre, la prova 159, la base dei future trimestrali** (`research/programma7/RISULTATI_NOVANTASETTESIMA.md`): **non passa**. Comprare
a pronti e vendere il trimestrale fino alla scadenza rende il 5,5% l'anno con i contratti in moneta (discesa −4%, 2020 negativo, Sharpe
corretto 0,41) e il 3% con quello in USDT, che si fa liquidare 6 volte su 19 trimestri. **Capito oggi**: la base dei trimestrali paga meno
del funding dei perpetui negli stessi trimestri (7,3% contro 11,1% l'anno); fra i guadagni «quasi fissi» il funding coperto (157) resta il
migliore. Conto delle prove 326.
**15 novembre, il verdetto della revisione sulla prova 157** (`audits/reports/2026-11-15-PROVA157.md`): **FAIL sul calcolo**. I conti si
rifanno identici e dati, costi e sguardo nel futuro sono puliti, ma il margine del perpetuo era sbagliato: nei rialzi lunghi il conto dei
future sarebbe andato sotto zero e liquidato 9 volte in una variante e 5 nell'altra. Con le liquidazioni il guadagno è circa +7-8% l'anno, e
**dal 2022 circa +4% l'anno** (40 USDT su 1.000); il 2021 da solo fa più di metà del guadagno. **Capito oggi**: il funding coperto è
regolare ma rende poco fuori dagli anni di euforia, e su Binance richiede di spostare il margine fra pronti e future in tempo, cosa che il
bot oggi non sa fare.
**15 novembre, sera, la prova 160 (G1 con una parte di funding coperto) e un effetto sul conto delle prove**: la miscela 60/40 ha la discesa
−17,5% contro −30,1% di G1 e uno Sharpe un poco più alto, ma rende 41% l'anno contro 66% e non passa l'esame (Sharpe corretto 0,72); il
coperto non protegge nelle giornate peggiori di G1, la discesa scende solo perché G1 pesa meno. **Capito oggi**: le prove a incasso quasi
fisso, con le settimane legate fra loro, gonfiano lo Sharpe settimanale e abbassano lo Sharpe corretto di tutte le altre (G1 da 0,756 a
0,596 senza che G1 cambi); c'è una correzione nota (Lo 2002) da decidere con il proprietario (backlog P34). Conto delle prove 330.
**Riepilogo settimanale del 16 novembre** (dal 9 al 16 novembre, Bitcoin −12,7%): demo di G1 +2,8% (1.002,74 → 1.031,22 USDT); paper del
bot: G1 +5,3%, G11 +3,3%, G1 neutra +4,8%, F5 +5,0%, eventi fermi; conto a tavolino: HLI −6,8% e DXI −1,1% dal 2 novembre, G1 sulle stesse
monete +5,1% e +4,4%; copia dei trader di Hyperliquid dal 2 al 5 novembre: migliori del mese +22,3%, a esposizione uguale +22,1%, balene
+60,9% (tutti molto venduti in una settimana di forte ribasso; G1 nel paper negli stessi giorni circa +8,8% e +5,8%). Confronto
settimanale (`gate2/reports/2026-11-16-G1.md`): il demo fa −0,30 punti al giorno sul paper, quasi tutto il 13 e 14 novembre; la ricerca
non riproduce il paper dal 9 novembre (funding di novembre stimato); commissioni 1,38 volte l'assunto. Allocatore
(`allocazione/reports/2026-11-16.md`): tieni G1, una strategia sola. **Capito questa settimana**: G1 guadagna nelle settimane di ribasso
come quella appena passata; il demo ne prende circa la metà del guadagno nei giorni forti per le monete che non ha.
**16 novembre, 07:36 UTC, il riavvio con la fase 2** (ok del proprietario «ok riavvio»; `ops/results/0747`, `0748`, `0753`, `0754`): il bot
gira la versione 884b9b1a (conto vero spento senza interruttore, pulsante di approvazione della versione, funding dei paper per
regolamento); `DRY_RUN` vero; dopo un'ora paper G1, G11, G1 neutra, F5, eventi e demo hanno fatto il loro giro (08:07-08:25), nessun errore
nuovo nel registro (restano i soliti rifiuti dell'interesse aperto di due monete tolte dal listino, del vecchio sistema). 2.810 test passati
prima del riavvio.
**17 novembre, la prova in avanti del programma 5 arriva al verdetto** (`research/programma5/avanti/A.md`, dati fino al 15 novembre): M-001c
chiude 422 operazioni con −0,41% a operazione (p 0,72): **non passa**; con M-002 e M-003 già bocciate, nessuna delle procedure di scelta
mensile del programma 5 regge sui dati nuovi. Resta in corso la seconda tornata (N-001, N-002, N-003). **Capito oggi**: le regole scelte
ogni mese per moneta sul passato recente non hanno funzionato in avanti in nessuna delle tre versioni.
**17 novembre, perché il demo incassa meno funding del paper** (`ops/results/0757-17nov-stato-funding-demo-paper.md`): il conto demo di
Binance ha un funding suo, con molte meno monete pagate ogni 4 ore; sul mercato vero 49 delle 67 monete di G1 di oggi pagano più spesso che
ogni 8 ore, e il paper conta quei pagamenti veri. Il 16 novembre paper +0,22% del conto, demo +0,13%. **Capito oggi**: la parte più grande
dello scarto fra demo e paper «a regime» viene dal conto demo, non da un costo che il conto vero avrebbe; il conto vero incasserebbe il
funding del mercato vero, come il paper. Resta da confermare leggendo dalla macchina gli intervalli del funding del demo.
**17 novembre, 12:30 UTC, giro delle 4 ore**: raccolta 24 fonti su 24, nessuna chiusura nuova dopo il 21 ottobre. G1, voce 3: gli
incassi del demo stesso confermano che il conto demo ha meno monete a 4 ore (agli orari diversi da 00, 08 e 16 il demo riceve il funding
su 15-20 monete per regolamento, il paper su 52-54; `MIGLIORARE_G1.md`), quindi niente lettura in più dalla macchina. Voce 2: dal 12 al
17 novembre la commissione del demo è lo 0,0273% del valore scambiato, con il 34% del valore a commissione piena (era il 27% dal 9 al
12). Ricerca nuova: strategy-scout non trova idee con un perché forte (scartate con il perché in `research/idee/LOG.md`); nella coda
l'idea 146, gli eventi di CoinMarketCap, in attesa del proprietario. **Capito oggi**: un terzo del valore scambiato da G1 paga la
commissione piena; sul conto vero la quota può essere diversa (il libro degli ordini del demo non è quello vero), ma è la misura
migliore che abbiamo, ed è sopra quella del modello.
**17 novembre, 16:30 UTC, giro delle 4 ore**: raccolta 24 fonti su 24, nessuna chiusura nuova. G1, voce 2: l'ordine «solo nel libro»
(mai a commissione piena) farebbe risparmiare al massimo circa 0,9 punti l'anno (stima dai numeri del demo dal 12 al 17 novembre,
`MIGLIORARE_G1.md`), meno gli ordini che non si eseguirebbero: non si fa ora. Ricerca: nessuna prova pronta e lo scout già passato
alle 12:30 senza idee forti; la coda è stata riallineata (idee 136 e 137 chiuse: erano già fatte, prova 149 e riesami dell'11-12
novembre; 37 idee aperte). **Capito oggi**: il costo in più delle commissioni del demo vale poco meno di un punto l'anno; non è lì
che G1 può migliorare di molto.
**17 novembre, 20:20 UTC, giro delle 4 ore**: raccolta 24 fonti su 24, ma le tre pagine di Crypto Briefing erano tutte piene (98 articoli
pubblicati fra le 16 e le 20, `research/notizie/archivio/giri.csv`): fra le 16:16 e le 16:33 qualche articolo di quella fonte può
mancare. Aggiunta la quarta pagina (`research/notizie/raccolta.py`; alle 20:30 copriva dalle 13:55 alle 16:38). Nessuna chiusura nuova.
G1: nessun passo nuovo possibile in questo giro (la voce 2 aspetta i 13 giorni a regime del 21 novembre, la voce 8 la lettura del
mattino). Ricerca: nessuna prova pronta, scout già passato oggi. **Capito oggi** (sera): niente di nuovo sulle strategie.
**18 novembre, 04:50 UTC, l'undicesimo ribilancio del demo a 1.000 USDT** (`ops/results/0758`, `0759`): nessun errore nuovo, gli stessi
3 rifiuti (EVAA, UAI, LIT), 8 ordini, 45 variazioni sotto il minimo. Demo +3,33% dall'8 novembre, paper G1 +4,92%. Il 17 novembre il demo
ha fatto 0,62 punti meno del paper nella tabella del giorno: le posizioni diverse ne spiegano 0,13 (`misure_g1/voce11_attribuzione_17nov.py`),
funding e spese sono uguali, il resto non si spiega con i prezzi del mercato vero (prezzi propri del conto demo o ore diverse delle
letture; il 18 restituisce già 0,23). Raccolta delle 04:20: 25 fonti su 25. **Capito oggi**: con il conto piccolo i resti sotto il
minimo pesano soprattutto sulle monete piccole che si muovono molto (il demo vendeva meno di due monete scese del 30% e del 16%).
**18 novembre, 08:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25, nessuna chiusura nuova. Ricerca nuova: strategy-scout propone
l'idea 147, **il funding fra il perpetuo in USDT e quello in USDC della stessa moneta** (comprato uno, venduto l'altro: niente rischio sul
prezzo, guadagno regolare se la differenza dura; dato mai usato). Regole in `research/programma7/CENTESIMA.md`, corrette prima del
commit (la differenza si misura per giorno, perché i due contratti possono pagare a intervalli diversi); prova 162 nel registro, prima la
verifica di strategy-researcher. Probabilità medio-bassa (lordo piccolo, quattro gambe di spese).
**18 novembre, 09:40 UTC, la prova 162 non passa** (`research/programma7/RISULTATI_CENTESIMA.md`): il funding fra il perpetuo in USDT e
quello in USDC della stessa moneta, su 40 monete dal febbraio 2024. A (decisione mensile) +0,10% l'anno netto, B (settimanale) −5,55%;
t 0,15 e −10,15; il funding lordo raccolto è 2,2% e 4,6% l'anno, le spese 1,9% e 10,4%. Con il margine in comune nessun giorno a rischio.
Conto delle prove 332 (serie aggiunte al mazzo). Le letture del ricercatore non previste dalle regole (orari al minuto, storia non
consecutiva, chiusure, margine ora per ora) non cambiano l'esito e si accettano. **Capito oggi**: su Binance i due contratti della stessa
moneta pagano funding molto simili; la differenza è di pochi punti l'anno e non copre le spese di cambiare lato.
**18 novembre, sera**: raccolte delle 12:20, 16:20 e 20:20 regolari (25, 24 e 25 fonti su 25; alle 16:20 non ha risposto ZyCrypto),
nessuna chiusura nuova. Lo scout delle 12:30 non trova idee forti (`research/idee/LOG.md`); non è stato richiamato alle 16:17 e alle
20:17. G1: nessun passo nuovo fino alla lettura del mattino. **Capito oggi**: la prova 162 (funding fra USDT e USDC) chiude un'altra
strada del guadagno «senza prezzo» su Binance: il funding coperto (161) rende poco, circa +3% l'anno dal 2022, e questa rende quasi
zero dopo le spese.
**19 novembre, 04:40 UTC, il dodicesimo ribilancio del demo a 1.000 USDT** (`ops/results/0760`, `0761`): 13 ordini tutti a limite, nessun
errore nuovo, gli stessi 3 rifiuti più IRYSUSDT che sul demo non c'è. Demo +2,39% dall'8 novembre, paper G1 +3,60%. Il 18 novembre il demo
recupera 0,51 punti sul paper, quasi tutto lo scarto del 17. Raccolta delle 04:20: 24 fonti su 25. **Capito oggi**: gli scarti di un giorno
solo fra demo e paper si compensano spesso il giorno dopo; conta la somma su più giorni, che a regime viene dalle monete mancanti e dai
resti sotto il minimo.
**19 novembre, 08:30 UTC, giro delle 4 ore**: raccolta 24 fonti su 25, nessuna chiusura nuova. Lo scout delle 08:17 non trova idee forti
(terza volta su quattro dal 17 novembre; scartate in `research/idee/LOG.md`): le idee con un dato nuovo sono quasi finite; le prossime
verranno soprattutto dai dati che raccogliamo noi in avanti (posizioni di Hyperliquid oltre i tre mesi, verso febbraio 2027; storia più
lunga dei perpetui su azioni). Prova in avanti del programma 5 e conto a tavolino aggiornati (`research/programma5/STATO.md`).
**19 novembre, sera**: raccolte delle 12:20, 16:20 e 20:20 regolari, nessuna chiusura nuova. La seconda tornata della prova in avanti del
programma 5 da domani si lancia a parte (`SALTA_AVANTI2=1`, `research/programma5/avanti/aggiorna.sh`). G1 e ricerca: nessun passo nuovo
nel pomeriggio (scout già passato alle 08:17). **Capito oggi**: vedi la voce delle 04:40 (gli scarti di un giorno fra demo e paper si
compensano il giorno dopo).
**20 novembre, 04:40 UTC, il tredicesimo ribilancio del demo a 1.000 USDT** (`ops/results/0762`, `0763`): 7 ordini, nessun errore nuovo,
gli stessi rifiuti. Demo +1,39% dall'8 novembre, paper G1 +2,53% (il demo 1,14 punti sotto). Il 19 novembre demo e paper quasi uguali
(−1,11% e −1,13%). L'esposizione del demo scende al 189,6% (paper 200%) perché le variazioni sotto il minimo arrivano a 47 (8,7% del
conto). Raccolta delle 04:20: 23 fonti su 25. **Capito oggi**: con 1.000 USDT i resti sotto il minimo non solo spostano le monete, ma
abbassano anche l'esposizione totale di qualche punto; sul conto vero con la stessa cifra succederebbe lo stesso.
**20 novembre, 08:30 UTC, giro delle 4 ore**: raccolta 22 fonti su 25, nessuna chiusura nuova. Lo scout guarda il rischio di G1 (freni,
stop, esposizione variabile) e trova ogni freno ragionevole già provato (prove 42, 61, 88, 89, 92-94, 120, 124, 152, 155, 156, 158, 160,
161): nessuna idea nuova (`research/idee/LOG.md`). Prova in avanti del programma 5: da oggi le due tornate finiscono nel tempo. **Capito
oggi**: per avere guadagni più regolari non resta un freno di G1 da provare con i nostri dati; restano le misure in avanti (G1 contro G1
neutra, la miscela con il funding coperto a tavolino) e i dati che raccogliamo noi. Da dire al proprietario nel riepilogo di lunedì.
**20 novembre, 16:40 UTC, perché G1 non guadagna nel ribasso del 18-19 novembre** (domanda del proprietario;
`research/programma7/misure_g1/voce12_ribasso_18_19nov.py`): il 18 le monete comprate scendono più di quelle vendute (−2,41% contro
−1,10%), il 19 le vendute salgono (+1,20%) mentre il Bitcoin scende; una sola moneta piccola venduta, ICNTUSDT, sale del 21% e poi del
28% e costa da sola circa 1,2 punti in due giorni. Raccolta delle 16:20: 24 fonti su 25. **Capito oggi**: G1 non guadagna nei ribassi in
quanto tale, ma solo quando le monete vendute scendono più di quelle comprate; le fiammate delle monete piccole vendute sono il suo punto
debole del 2026.
**21 novembre, 04:40 UTC, il quattordicesimo ribilancio del demo a 1.000 USDT** (`ops/results/0764`, `0765`): 18 ordini tutti a limite,
nessun errore nuovo. Il 20 novembre, con il Bitcoin −5,1%, G1 guadagna: demo +1,88%, paper +1,16%; dall'8 novembre demo +3,09%, paper
+3,27% (scarto sceso a 0,18 punti). Fra le 00:05 e le 04:20 il Bitcoin scende di un altro 5%. Costo degli ordini sui 13 giorni a regime:
68,5% del valore a commissione bassa, 0,0272% medio, 1,36 volte l'assunto. Raccolta delle 04:20: 25 fonti su 25. **Capito oggi**: in 13
giorni il demo ha recuperato quasi tutto lo scarto con il paper; resta il costo delle commissioni, un terzo sopra il modello.
**21 novembre, 08:30 UTC, giro delle 4 ore**: raccolta e controlli regolari. Strategy-scout **non** è stato chiamato: il proprietario
ha chiesto che le strade nuove partano solo con il suo via libera (21 novembre: le regole della prova 163 scritte senza via libera sono
state tolte). In attesa della sua risposta sulla strada proposta (l'arbitraggio vero del funding fra Binance e Hyperliquid, con dati
gratuiti). Approvata invece la prova gratuita «leggo io le notizie delle monete vendute da G1 ogni mattina, prima dei prezzi», da domani.
**21 novembre, 12:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (38 articoli nuovi, 40 conti di Hyperliquid), nessuna chiusura
di perpetui dopo il 21 ottobre e nessuna moneta nuova su Coinbase. Ricerca nuova: la prova 163 (l'arbitraggio vero del funding fra
Binance e Hyperliquid, via libera del proprietario «procedi») ha le regole verificate e chiuse (commit 8fe0339) ed è in calcolo: il
ricercatore sta scaricando lo storico di Hyperliquid. G1: nessun passo nuovo in questo giro (le misure di oggi aspettano la lettura
delle 04:17 di domani). Strategy-scout non chiamato: strade nuove solo con il via libera del proprietario. **Capito oggi**: niente di
nuovo in questo giro; si aspetta il risultato della 163.
**21 novembre, 16:00 UTC, prova 163: l'arbitraggio vero del funding fra Binance e Hyperliquid non passa** (`research/programma7/
RISULTATI_CENTOUNESIMA.md`): dal 5 giugno 2023 al 31 ottobre 2026, 156 monete, 1.000 USDT. Netto A −9,27% l'anno, B +1,77%; tutte e due
con 2 liquidazioni su Binance nel 2025 (il crollo del 10 ottobre 2025 entra in tutte e due), Sharpe corretto 0,00. Lo scarto di funding
c'è (lordo 11,0% e 21,5% l'anno sul valore delle gambe), ma le spese ne mangiano una parte (4,0% e 11,8%) e i crolli una gamba sola alla
volta, perché i margini delle due borse sono separati. Il guadagno di B viene quasi tutto da una moneta (MAVIA: senza, −14,9%). Solo
Bitcoin ed Ether (controllo descrittivo, non una variante): +2,55% e +1,85% l'anno senza liquidazioni, ma nel 2026 nessun segnale.
Conto delle prove 334. **Capito oggi**: fra due borse lo scarto di funding è grande sulle monete piccole, ma lì i crolli liquidano la
gamba comprata prima che si possano spostare i soldi; sulle monete grandi il rischio sparisce ma il guadagno è sotto il 3% l'anno.
**21 novembre, 16:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (57 articoli nuovi, 40 conti di Hyperliquid), nessuna chiusura
di perpetui dopo il 21 ottobre, nessuna moneta nuova su Coinbase. G1: nessun passo nuovo (si aspetta la lettura delle 04:17). Ricerca
nuova: nessuna prova in corso dopo il «no» della 163; strategy-scout non chiamato, perché le strade nuove (Polymarket contro le opzioni,
le occasioni del conto piccolo) aspettano il via libera del proprietario. **Capito oggi**: niente di nuovo in questo giro.
**21 novembre, 20:45 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (36 articoli nuovi, 40 conti di Hyperliquid), nessuna chiusura
di perpetui dopo il 21 ottobre, nessuna moneta nuova su Coinbase. **G1, voce 14 nuova**: scritte le regole della lettura delle notizie
delle monete vendute, prima della prima lettura di domani (`research/programma7/misure_g1/VOCE14_REGOLE.md`, foglio preparato da
`voce14_lettura.py`); è una misura, non cambia G1. Provato lo script sulla lettura «stato» di stamattina (fuori dal repo, non conta):
delle 30 monete vendute solo 5 hanno articoli nel nostro archivio delle 24 ore (491 articoli), le piccole nessuno. Per questo le regole
ammettono al più una ricerca sul web per moneta con peso di almeno il 2%. **Capito oggi**: il nostro archivio di 25 siti copre le monete
grandi, quasi mai quelle piccole dove arrivano le fiammate; per leggerle servono altre fonti (il web, gli annunci delle borse).
**22 novembre, 00:25 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (27 articoli nuovi, 40 conti di Hyperliquid), nessuna chiusura
di perpetui dopo il 21 ottobre, nessuna moneta nuova su Coinbase. G1: la prima lettura delle notizie delle monete vendute (voce 14) è
nel giro delle 04:17. Ricerca nuova: nessuna prova in corso; le strade nuove aspettano il via libera del proprietario. **Capito oggi**:
niente di nuovo in questo giro.
**22 novembre, 04:30 UTC, il quindicesimo ribilancio del demo a 1.000 USDT e la prima lettura delle notizie** (`ops/results/0766`,
`0767`; `research/programma7/misure_g1/voce14_letture/2026-11-22.md`): solo 4 ordini, tutti a limite, gli stessi rifiuti, nessun errore
nuovo. Il 21 novembre G1 perde il 3,1% (demo −3,13%, paper −3,07%): dall'8 novembre demo +0,81%, paper +1,22%. Prima lettura delle
notizie delle 31 monete vendute, salvata alle 04:22:56 prima di qualunque prezzo di oggi: nessuna a rischio di salire (nell'archivio
nulla di specifico, 21 ricerche sul web senza notizie datate nelle 48 ore). Raccolta delle 04:20: 25 fonti su 25. **Capito oggi**: per
le monete piccole vendute da G1 le notizie del giorno quasi non esistono nelle fonti pubbliche che leggiamo; se le fiammate hanno una
causa, sta altrove (annunci delle borse, canali dei progetti) o non si legge prima.
**22 novembre, 08:45 UTC, decisione del proprietario: le idee nuove si provano da sole** («perché aspetti il mio via libera, le idee le
devi provare in automatico»; `docs/decisioni_del_proprietario.md`). Partite insieme: (1) le monete che arrivano nei portafogli delle borse
prima della quotazione (prova 164): **non eseguibile gratis**, lo storico dei trasferimenti chiede una chiave (Etherscan, solo Ethereum)
o un servizio a pagamento; (2) la mappa delle liquidazioni di Hyperliquid: **raccolta partita** a ogni giro, 600 conti, prima lettura
2.337 posizioni sopra i 10.000 dollari per 2,82 miliardi (`research/trader_copiati/LIQUIDAZIONI.md`). Idee nuove in coda e regole
scritte: prevedere le chiusure dei perpetui di Binance (prova 165), le società con le monete in cassa che valgono meno di loro (prova
166), entrambe in verifica; le proposte di governo dei gettoni (idea 157) dallo scout. **Capito oggi**: nella prima lettura, sul
Bitcoin ci sono 48,7 milioni di posizioni corte con il prezzo di liquidazione entro il +10% e nessuna lunga entro il −10%: dopo il
crollo i grandi conti sono quasi tutti venduti (lo stesso che si vede nella copia delle balene).
**22 novembre, 08:45 UTC, giro delle 4 ore**: raccolta 24 fonti su 25, 40 conti copiati, **seconda lettura della mappa delle
liquidazioni** (600 conti, 2.338 posizioni sopra i 10.000 dollari, 109 secondi); nessuna chiusura nuova, nessuna moneta nuova su Coinbase.
Ricerca nuova: la prova 166 (le società con le monete in cassa) **non si fa sul passato**: la verifica trova meno di 23 eventi
indipendenti, il verdetto sarebbe quasi certamente «non conclusivo» (decisione prima di ogni calcolo, riga 166). In verifica le prove
165 (le chiusure dei perpetui prima dell'annuncio) e 167 (le votazioni dei possessori). G1: nessun passo nuovo in questo giro. **Capito
oggi**: un fenomeno nuovo (le società di tesoreria, nate nel 2025) ha il perché più forte ma la storia più corta: le idee davvero nuove
spesso non si possono giudicare sul passato, solo in avanti.
**22 novembre, 10:30 UTC, prova 167 (le votazioni dei possessori che spostano soldi a chi tiene il gettone): campione troppo piccolo**
(`research/programma7/RISULTATI_CENTOCINQUESIMA.md`): dalle 1.599 proposte di Snapshot con le parole fissate, dopo i filtri scritti prima
(spazi ufficiali verificati, approvate, perpetuo esistente, 30 giorni fra due eventi) restano 26 eventi in sei anni; sotto i 40 la prova si
ferma prima di caricare i prezzi e non entra nel conto. **Capito oggi**: i voti che spostano soldi ai possessori sono rari sulle monete con
il perpetuo di Binance (una manciata l'anno): l'idea è giusta ma il mercato è troppo piccolo per una regola sul passato.
**22 novembre, 11:30 UTC, prova 165: prevedere le chiusure dei perpetui di Binance prima dell'annuncio non passa**
(`research/programma7/RISULTATI_CENTOTREESIMA.md`): A +5,67% l'anno, B +20,66%, ma il 2026 perde il 43% e il 47%, t 0,30 e 0,75,
Sharpe corretto 0,005 e 0,015, sotto le scelte a caso. Il guadagno non viene dalle chiusure (A: nessuna posizione poi annunciata; B: 22%
dopo l'annuncio, 0% prima): la regola vende semplicemente le monete poco scambiate, che nel 2024-2025 scendono e nel 2026 salgono. Conto
delle prove 336. **Capito oggi**: con il solo volume non si riconosce in anticipo quale contratto Binance chiuderà; le chiusure sono poche
(87 in cinque anni) e i contratti poco scambiati che restano vivi sono molti di più.
**22 novembre, 14:30 UTC, la reazione dopo la notizia** (domanda del proprietario: «non si tratta di predire prima [...] ma sai benissimo
la reazione ci sarà dopo»): scritte le regole della lettura dei fatti gravi del giorno prima (`research/notizie/FATTI_GRAVI.md`, idea
158), prima lettura domattina. Il perché viene dai numeri: le regole fisse dopo la notizia guadagnano poco (attacchi +3,94% su 28 casi,
chiusure +7,89% su 77, Coinbase +4,03% su 104, vinte il 57-67%); nelle azioni la sessione «trading stock» trova oggi che dopo le
dimissioni del capo il calo arriva prima di poter entrare (−1,17%, t −3,02) e dopo, in media, niente su 243 casi. **Capito oggi**: la
notizia ovvia è già nel prezzo quando la si può usare; se c'è un guadagno, sta nel riconoscere i casi che continuano per giorni.
**22 novembre, 12:30 UTC, giro delle 4 ore**: raccolta 24 fonti su 25 (45 articoli nuovi), 40 conti copiati, mappa delle liquidazioni
(600 conti, 2.352 posizioni); nessuna chiusura nuova, nessuna moneta nuova su Coinbase. Ricerca nuova: la prova 168 (G1, G11, G1 neutra
e F5 insieme sullo stesso conto, idea del proprietario) è in calcolo dopo la verifica. G1: nessun passo nuovo in questo giro. **Capito
oggi**: niente di nuovo in questo giro.
**22 novembre, 13:30 UTC, prova 168: G1, G11, G1 neutra e F5 insieme sullo stesso conto** (idea del proprietario,
`research/programma7/RISULTATI_CENTOSESTA.md`): su 300 settimane dal 2021 un portafoglio solo con la media dei pesi fa +55,2% l'anno,
Sharpe 2,14, discesa −24,9%; G1 da sola sulle stesse settimane +54,1%, Sharpe 1,97, discesa −28,8%. Ogni anno positivo, t 5,13, ma lo
Sharpe corretto è 0,75 (G1 0,76): per l'esame scritto no. Correlazione con G1 0,98. In avanti dal 31 ottobre (22 giorni) un quarto a
testa +3,17%, G1 +2,62%. Conto delle prove 338. **Capito oggi**: le quattro sono quasi la stessa strategia; insieme tolgono 3-4 punti
di discesa senza perdere rendimento, ma non aggiungono un guadagno nuovo.
**22 novembre, 16:30 UTC, giro delle 4 ore**: raccolta 24 fonti su 25 (40 articoli nuovi), 40 conti copiati, mappa delle liquidazioni
(600 conti, 2.349 posizioni); nessuna chiusura nuova, nessuna moneta nuova su Coinbase. Coda della ricerca senza prove pronte (164-168
chiuse oggi): strategy-scout cerca una o due idee «fatto → chi è costretto a comprare o vendere dopo», con dati gratuiti e almeno 60
eventi. G1: nessun passo nuovo. **Capito oggi**: niente di nuovo in questo giro.
**22 novembre, 17:30 UTC, idea nuova dello scout scartata prima del calcolo**: la scadenza delle opzioni di Deribit il venerdì alle 08:00
(idea 159; regole in `research/programma7/CENTOSETTIMA.md`) non si fa: viene da uno studio pubblicato (da manuale per la decisione del
21 novembre) e quattro scambi costano circa lo 0,24% per un movimento di poche ore. Scartate dallo scout anche gli ETF a leva (storia dal
2023, effetto piccolo), i cambi di contratto dei gettoni (meno di 20 eventi) e i dimezzamenti delle altre monete (meno di 10). **Capito
oggi**: le conseguenze meccaniche con una data fissa e tanti casi sono quasi tutte già note e piccole; i fatti con conseguenze grandi
sono rari, e per quelli la strada è la lettura caso per caso in avanti.
**22 novembre, 20:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (40 articoli nuovi), 40 conti copiati, mappa delle liquidazioni
(600 conti, 2.341 posizioni); nessuna chiusura nuova, nessuna moneta nuova su Coinbase. G1: nessun passo nuovo (le due letture delle
notizie partono alle 04:17). Ricerca: nessuna prova pronta; lo scout del pomeriggio non ha trovato un'idea da provare (idea 159 scartata).
**Capito oggi**: niente di nuovo in questo giro.
**23 novembre, 00:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (36 articoli nuovi); il lunedì rinnova i conti scelti di
Hyperliquid (migliori del mese, balene e i 600 della mappa delle liquidazioni); mappa: 600 conti, 2.341 posizioni. Nessuna chiusura nuova,
nessuna moneta nuova su Coinbase. G1: nessun passo nuovo in questo giro (alle 04:17 il ribilancio, le due letture delle notizie e poi il
confronto settimanale). **Capito oggi**: niente di nuovo in questo giro.
**23 novembre, 04:30 UTC, il sedicesimo ribilancio del demo e le due letture del mattino** (`ops/results/0768`, `0769`): 27 ordini tutti a
limite, una moneta in più rifiutata perché manca sul demo (PIEVERSE). Dall'8 novembre demo −2,47%; dal 9 novembre demo −2,00%, paper
−0,22% (il demo 1,8 punti sotto in 15 giorni, −0,12 al giorno). Prima lettura dei fatti gravi (`research/notizie/fatti_gravi/2026-11-23.md`,
commit 55e0176 alle 04:20, prima dei prezzi): **ACE giù forza 2** (ponte svuotato, squadra che chiede di fermare gli scambi), **CYBER giù
forza 1** (monete coniate senza permesso, Upbit e Bithumb fermano i trasferimenti), **APT su forza 1** (scelta da PayPal per la sua moneta
stabile); due collegamenti completati a mano, corretti sotto con l'ora. Monete vendute da G1: nessuna a rischio di salire. Raccolta delle
04:20: vedi sopra. **Capito oggi**: in una sola notte le notizie danno tre casi di fatti propri con una direzione chiara; il nostro archivio
li prende tutti (le ricerche sul web, due mattine su due, non aggiungono niente).
**23 novembre, 07:30 UTC, riepilogo settimanale al proprietario** (fonti: `ops/results/0746` e `0769`, `gate2/reports/2026-11-23-G1.md`,
`allocazione/reports/2026-11-23.md`, `research/programma6/paper/PAPER.md`, `research/trader_copiati/HYPERLIQUID_CONTO.md`): settimana dal 16
al 23 novembre (letture delle 04:18) G1 nel paper −5,99%, G11 −6,55%, G1 neutra −5,33%, F5 −1,24%, eventi fermi; demo −5,42%. Il crollo di
sabato a 55.000 e il rimbalzo di domenica: le monete piccole vendute salgono (VVV, XMR, PIEVERSE negli articoli; attribuzione non ancora
misurata). Allocatore: tieni. Le monete rifiutate dal demo (LIT, EVAA, UAI, IRYS, PIEVERSE, JCT) sul mercato vero di Binance sono tutte
aperte e scambiabili (`exchangeInfo`, «TRADING»): lo scarto del demo per le monete mancanti sul conto vero non ci sarebbe. **Capito oggi**:
la settimana peggiore di G1 da quando è nel paper viene dal rimbalzo dopo un crollo, il caso che la misura sul passato indicava come il suo
punto debole (mercato su, monete piccole vendute che salgono).
**23 novembre, 08:00 UTC, il trading AI riparte** (decisione del proprietario: conto demo suo da 1.000 USDT, Opus 5.5, 5 euro al giorno):
sessione «trading AI» riaperta e compito mandato con un messaggio programmato; la chiave del modello sulla macchina funziona
(`ops/results/0770-23nov-chiave-del-modello.md`; il vecchio livello AI spende oggi circa 0,01 dollari a settimana). Il conto demo nuovo e le
sue chiavi li crea il proprietario. **Capito oggi**: la macchina ha già tutto per chiamare il modello; manca solo il conto demo separato.
**23 novembre, 08:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (36 articoli nuovi), mappa delle liquidazioni (600 conti, 2.342
posizioni); nessuna chiusura nuova, nessuna moneta nuova su Coinbase. G1: strategy-improver misura sul passato cosa fanno i due lati di G1
nei giorni dopo un crollo del Bitcoin (la lezione della settimana, voce 12; solo misura). Ricerca: nessuna prova pronta; lo scout del
pomeriggio di ieri non ha dato idee da provare, oggi il passo è sulla debolezza vista in avanti. Trading AI: in attesa del lavoro della
sua sessione e del conto demo del proprietario.
**23 novembre, 09:30 UTC, G1 nei giorni dopo un crollo del Bitcoin** (voce 12, solo misura, `research/programma7/misure_g1/voce12_rimbalzi.md`):
26 crolli dal 2021 (Bitcoin giù almeno del 10% in 3 giorni, regola scritta prima). Nei 7 giorni dopo il lato venduto di G1 guadagna +2,6
punti (normale +0,05), il comprato perde −2,8 (normale +0,95), G1 intero −0,16 contro +1,01 normale; l'errore è grande quanto la media e le
monete piccole vendute non perdono di più. **Capito oggi**: la perdita della settimana (le piccole vendute che salgono nel rimbalzo) non è il
comportamento tipico di G1 dopo un crollo; resta un caso in avanti, e nessuna regola sul lato venduto ha un perché.
**23 novembre, 12:40 UTC, giro delle 4 ore**: raccolta 24 fonti su 25 (104 articoli nuovi, CryptoBriefing piena: qualche articolo della
fonte può mancare), mappa delle liquidazioni (600 conti, 2.340 posizioni); nessuna chiusura nuova, nessuna moneta nuova su Coinbase.
Trading AI: la sua sessione ha scritto il codice con i test e una richiesta (`trader_ai/RICHIESTE_CRYPTO.md`); il proprietario le ha
detto che il modello sceglie da solo quando essere richiamato (non ogni 4 ore). Risposta in `docs/risposte_trading_ai.md`: un servizio
suo installato una volta dal proprietario come quello delle azioni, senza toccare il bot. **Capito oggi**: il trading AI può stare sulla
macchina accanto al bot senza codice nell'area delle crypto, come le azioni.
**23 novembre, 16:30 UTC, giro delle 4 ore**: raccolta 23 fonti su 25 (188 articoli nuovi in 4 ore; CryptoBriefing piena su due pagine:
qualche articolo di quella fonte può mancare), mappa delle liquidazioni (600 conti, 2.321 posizioni); nessuna chiusura nuova, nessuna
moneta nuova su Coinbase. Trading AI: la sua sessione ha preso la risposta (voci 1 e 2 chiuse) e lavora allo script di installazione.
G1: nessun passo nuovo. **Capito oggi**: niente di nuovo in questo giro.
**23 novembre, 20:30 UTC, giro delle 4 ore e F5 contro G1** (domanda del proprietario): sulle letture dello stato dal 16 al 23 novembre F5
−1,24% (giorno peggiore −1,26%), G1 nel paper −5,99% (−2,86%), demo −5,42%; sul passato (300 settimane, prova 168) quasi pari: F5 +55,4%
l'anno, Sharpe 1,88, settimane positive 61%, settimana peggiore −14,7%, spese 4,9%; G1 +54,1%, 1,97, 59%, −9,4%, 6,5%; correlazione
0,80. Raccolta delle 20:19: 24 fonti su 25 (133 articoli). Trading AI: la sua sessione è alla versione 3 delle regole, con le scelte del
proprietario (moneta e intervalli suoi, obiettivo 50 USDT al giorno, leva fino a 10), sempre sul demo suo. **Capito oggi**: in una
settimana di crollo e rimbalzo decidere solo il lunedì ha perso molto meno che decidere ogni giorno; sul passato le due cose si equivalgono.
**24 novembre, 00:30 UTC, giro delle 4 ore**: raccolta 23 fonti su 25 (70 articoli nuovi; CryptoBriefing piena), mappa delle liquidazioni
(600 conti, 2.383 posizioni); nessuna chiusura nuova, nessuna moneta nuova su Coinbase. Trading AI: il codice degli ordini del trader è
passato da live-path-reviewer sette volte il 23 novembre; l'ultima dice **approvato con condizioni** (ok del proprietario, prova sul demo
con «TUTTO BENE», conto pulito). Collegate le revisioni nei registri del revisore (voce 3 delle richieste). **Capito oggi**: niente di
nuovo sul mercato in questo giro.
**24 novembre, 04:30 UTC, il diciassettesimo ribilancio e le letture del mattino** (`ops/results/0771`, `0772`): 9 ordini, gli stessi
rifiuti. Il 23 novembre, con il ritorno di Huang in Nvidia e il Bitcoin +17% dai 55.000, G1 risale: demo +1,71%, paper +0,96%, F5 +2,1%
fra le due letture. Dal 9 novembre demo −0,22%, paper +1,91%. Fatti gravi (commit 1377db3, prima dei prezzi): **SKY giù forza 2** (Upbit e
Bithumb la mettono «con cautela», il cofondatore deve 77 milioni e pensa di vendere), **MON giù forza 1** (sblocco da 190 milioni più grande
del suo valore); ACE e CYBER non contate di nuovo (già segnate ieri). Monete vendute da G1: nessuna a rischio. Su 552 articoli in 24 ore,
nessun fatto nuovo di mercato oltre il ritorno di Huang. **Capito oggi**: nelle notizie di una giornata grande i fatti propri di una
moneta sono pochi (due su 41 monete citate); il resto è mercato in generale.
**24 novembre, 08:30 UTC, giro delle 4 ore**: raccolta 23 fonti su 25 (32 articoli nuovi), mappa delle liquidazioni; nessuna chiusura
nuova, nessuna moneta nuova su Coinbase. Ricerca: strategy-scout scrive le regole del «giudice delle balene» (idea 152), una misura in
avanti in cui la sessione giudica ogni lunedì quali conti grandi di Hyperliquid guadagnano con la scelta delle monete e quali solo con la
direzione del mercato. G1: nessun passo nuovo. **Capito oggi**: niente di nuovo in questo giro.
**24 novembre, 12:40 UTC, giro delle 4 ore**: raccolta 23 fonti su 25 (106 articoli nuovi; CryptoBriefing piena), nessuna chiusura nuova,
nessuna moneta nuova su Coinbase. Scritto `research/trader_copiati/giudice_balene.py` (il foglio del lunedì del giudice delle balene);
provato sui dati fino al 23 novembre fuori dal repository: 407 conti letti, 18 giudicabili (la mappa delle liquidazioni ha solo due
giorni), proposte 0 costanti, 14 «mercato», 4 «caso»; esposizione netta venduta fino a 9 volte il valore del conto. **Capito oggi**: nel
mese del crollo i grandi conti di Hyperliquid hanno guadagnato quasi solo con la direzione del mercato (parte propria fra +4% e +41% del
conto contro parte del mercato fino a +306%): copiarli oggi vuol dire scommettere sul ribasso.
**24 novembre, 16:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (206 articoli nuovi in 4 ore; piene le prime tre pagine di
CryptoBriefing e Bitcoinist: la quarta pagina di CryptoBriefing non è piena, quindi quella fonte è coperta; per Bitcoinist qualche articolo
può mancare), mappa delle liquidazioni; nessuna chiusura nuova, nessuna moneta nuova su Coinbase. G1: nessun passo nuovo. **Capito oggi**:
niente di nuovo in questo giro.
**24 novembre, 20:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (129 articoli nuovi), mappa delle liquidazioni; nessuna chiusura
nuova, nessuna moneta nuova su Coinbase. G1: nessun passo nuovo (alle 04:17 il ribilancio e le due letture del mattino). **Capito oggi**:
niente di nuovo in questo giro.
**24 novembre, 18:00 UTC, F5 contro G1 nel paper** (domanda del proprietario, `docs/state.md` delle 17:45 e `ops/results/0746`, `0772`):
oggi F5 +0,51%, G1 −0,48%; dal 16 novembre F5 +1,38%, G1 −4,45%; dalla partenza F5 +8,07%, G1 +6,13%; spese F5 12,65 dollari contro
34,42 (circa 0,2 punti: lo scarto viene dalle posizioni). Proposte al proprietario, senza avviare niente: F5 candidata per il conto
piccolo, oppure una prova «ogni giorno con il mercato in tendenza, una volta a settimana senza tendenza».
**25 novembre, 00:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (52 articoli nuovi), mappa delle liquidazioni; nessuna chiusura
nuova, nessuna moneta nuova su Coinbase. G1: nessun passo nuovo. **Capito oggi**: nel paper, in un mercato che va su e giù, decidere una
volta a settimana ha battuto decidere ogni giorno di quasi 6 punti in 8 giorni; sul passato le due cose si equivalgono.
**25 novembre, 04:30 UTC, il diciottesimo ribilancio e le letture del mattino**: 4 ordini a limite, gli stessi rifiuti. Fra le letture
delle 04:18 del 24 e del 25 novembre F5 +1,16%, G1 nel paper +0,07%, demo −0,16%; dal 9 novembre demo −0,37%, paper +1,98%. Fatti gravi
(commit be1600b, prima dei prezzi): **AAVE, LINK e UNI su, forza 1** (Fidelity le apre ai suoi clienti al dettaglio; un fatto solo, tre
casi). Monete vendute da G1: nessuna a rischio (Arthur Hayes nomina NEAR e VVV fra le sue preferite: opinione, non fatto). **Capito oggi**:
lo scarto fra demo e paper di G1 continua ad allargarsi (−0,14 punti al giorno in 17 giorni): le monete che mancano sul demo (EVAA, LIT,
UAI, IRYS, PIEVERSE) pesano ogni giorno, in un verso o nell'altro.
**25 novembre, 08:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (35 articoli nuovi), mappa delle liquidazioni; nessuna chiusura
nuova, nessuna moneta nuova su Coinbase. Il conto vero esegue F5 (commit 03ee29e, spento, APPROVE di live-path-reviewer per il commit).
Due passi su F5 con strategy-improver: la misura del peso massimo per moneta con la deriva della settimana (problema 180, voce P36) e le
regole della prova 169 «G1 o F5 secondo il mercato» (ogni giorno con una direzione, il lunedì senza), scritte prima del calcolo.
**Capito oggi**: niente di nuovo sul mercato in questo giro.
**25 novembre, 10:00 UTC, quanto può pesare una moneta in F5** (`research/programma7/misure_g1/f5_peso_massimo.md`, 300 settimane dal 2021,
solo misura): al lunedì il peso più alto è 43,7% (BLZ, 5 febbraio 2024), in settimana con i prezzi che si muovono 44,9%: il tetto del 60%
per moneta non si è mai avvicinato. La somma dei pesi invece si allarga in settimana: mediana dei massimi 209,9%, 99° percentile 268%, una
volta 397% (8 febbraio 2021, gli short salivano). La perdita peggiore di una moneta venduta in una settimana è −14,5% del conto (XRP, gennaio
2021, +81%). **Capito oggi**: con le posizioni ferme una settimana il rischio non è una moneta sola troppo grande ma l'esposizione totale che
cresce quando le monete vendute salgono; lo stop del conto a −35% resta l'unica protezione (voce P36).
**25 novembre, 12:00 UTC, prova 169: «G1 o F5 secondo il mercato» non passa** (`research/programma7/RISULTATI_CENTOSETTIMA_BIS.md`): con la
direzione del Bitcoin sui 30 giorni a decidere fra i pesi di G1 (ogni giorno) e quelli di F5 (il lunedì), A fa Sharpe 1,99 e B 2,10 contro
1,97 di G1 e 1,88 di F5, ma lo Sharpe corretto è 0,61 e 0,72 e le spese dei cambi di stato mangiano più della metà del guadagno. L'ipotesi non
regge: nel 2023 la misura dice «con direzione», eppure lì F5 ha battuto G1 di 23 punti; e dal 16 al 23 novembre avrebbe seguito G1, quella
che perdeva. Conto delle prove 340. **Capito oggi**: quando decidere una volta a settimana batte decidere ogni giorno non dipende dalla
direzione del Bitcoin; il vantaggio di F5 di queste settimane non si sa prevedere con una regola semplice.
**25 novembre, 12:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (105 articoli nuovi), mappa delle liquidazioni; nessuna chiusura
nuova, nessuna moneta nuova su Coinbase. G1 e F5: le due misure di stamattina sono chiuse (peso massimo di F5, prova 169 no). Ricerca: nessuna
prova in corso. **Capito oggi**: niente di nuovo in questo giro.
**25 novembre, 16:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (186 articoli nuovi; tre pagine di CryptoBriefing piene, la quarta no:
la fonte è coperta), mappa delle liquidazioni; nessuna chiusura nuova, nessuna moneta nuova su Coinbase. G1: nessun passo nuovo. **Capito
oggi**: niente di nuovo in questo giro.
**25 novembre, 20:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (148 articoli nuovi), mappa delle liquidazioni; nessuna chiusura
nuova, nessuna moneta nuova su Coinbase. G1: nessun passo nuovo (alle 04:17 il ribilancio e le due letture del mattino). **Capito oggi**:
niente di nuovo in questo giro.
**26 novembre, 00:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (53 articoli nuovi), mappa delle liquidazioni; nessuna chiusura
nuova, nessuna moneta nuova su Coinbase. G1: nessun passo nuovo. **Capito oggi**: niente di nuovo in questo giro.
**26 novembre, 04:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (24 articoli nuovi), mappa delle liquidazioni (600 conti); nessuna
chiusura nuova, nessuna moneta nuova su Coinbase. Fatti gravi: nessun caso nella lettura; con una correzione scritta dopo, prima dei
prezzi, HYPE su (Franklin Templeton la mette nel suo fondo quotato dal 1° dicembre). Voce 14, quinta lettura: le prime due «sì», HYPE e
VVV. Voce 8, diciannovesimo ribilancio: 6 ordini, gli stessi 4 rifiuti; dal 9 novembre demo −0,80%, paper +0,87% (`ops/results/0776`).
**Capito oggi**: il foglio dei fatti gravi mostrava solo 6 titoli per moneta, e il fatto di HYPE era nascosto fra gli altri 11. Da oggi i
due fogli mostrano tutti i titoli.
**26 novembre, 08:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (36 articoli nuovi), mappa delle liquidazioni; nessuna chiusura
nuova, nessuna moneta nuova su Coinbase. Righe della quattordicesima revisione del trader AI applicate in `reviews/`. Ricerca: lo scout ha
guardato otto strade (ricerca automatica di regole, annunci letti da un modello, aggiornamenti di rete, ricavi dei protocolli, tassi di
prestito, Wikipedia, residui statistici, Polymarket) e non ha scritto nessuna idea: già provate, dati a pagamento o troppo corti
(`research/idee/LOG.md`). **Capito oggi**: con i dati gratuiti che abbiamo, le strade nuove con storia abbastanza lunga sono quasi finite;
quello che resta sono le misure in avanti già accese.
**26 novembre, 12:30 UTC, giro delle 4 ore**: raccolta 25 fonti su 25 (94 articoli nuovi), mappa delle liquidazioni; nessuna chiusura
nuova, nessuna moneta nuova su Coinbase. G1: nessun passo nuovo (ribilancio e letture alle 04:17). Ricerca: nessuna prova in coda (lo
scout delle 08:17 non ha trovato idee con un perché forte). **Capito oggi**: niente di nuovo in questo giro.
**26 novembre, 16:30 UTC, giro delle 4 ore**: raccolta 24 fonti su 25 (127 articoli nuovi; una pagina di CryptoBriefing piena: qualche
articolo di quella fonte può mancare), mappa delle liquidazioni; nessuna chiusura nuova, nessuna moneta nuova su Coinbase. G1: nessun
passo nuovo. Ricerca: nessuna prova in coda. **Capito oggi**: niente di nuovo in questo giro.
**26 novembre, 20:30 UTC, giro delle 4 ore**: raccolta 24 fonti su 25 (97 articoli nuovi; di nuovo una pagina di CryptoBriefing piena),
mappa delle liquidazioni; nessuna chiusura nuova, nessuna moneta nuova su Coinbase. G1: nessun passo nuovo. Ricerca: al posto dello scout,
su richiesta del proprietario («fai un audit per capire se c'è qualcosa che ci stiamo perdendo nel trovare strategie [...] altri bug da
correggere») parte un audit del sistema in sei aree, ognuna con un verificatore. **Capito oggi**: niente di nuovo in questo giro (l'esito
dell'audit va nel suo rapporto).
**27 novembre, 02:40 UTC, giro delle 00:17 (partito alle 02:12 per il limite d'uso)**: raccolta 24 fonti su 25 (69 articoli nuovi;
CryptoBriefing «piena» è un falso allarme, vedi sotto), mappa delle liquidazioni (600 conti, 2.425 posizioni); nessuna chiusura nuova,
nessuna moneta nuova su Coinbase. **Audit del sistema finito**: 52 problemi, tutti confermati dal verificatore (4 Alti, 26 Medi, 22
Bassi; rapporto `audits/reports/2026-11-26-AUDIT_SISTEMA.md`, backlog P37). Corretti subito: (1) dal 23 al 26 novembre i fogli del
mattino (fatti gravi e voce 14) sono stati preparati prima della raccolta dello stesso giro, e le notizie delle 00:18-04:18 UTC non sono
entrate in nessun foglio (dal 4,5 al 20% degli articoli di ogni mattina, i più freschi): ora i due fogli si fermano se la raccolta ha più
di 15 minuti; (2) VVV era stata tolta dai fatti gravi del 26 per un motivo falso (è nell'elenco del mese): terza correzione sotto il
foglio, la misura si riporta con e senza VVV; (3) lo scout seguiva ancora «al massimo due idee»: ora segue la decisione del 22 novembre.
Le altre correzioni sono al lavoro (un agente per gruppo di file; quelle del percorso degli ordini passano da live-path-reviewer).
Note per le misure: il giro delle 08:17 del 12 novembre manca (5,6 ore senza raccolta fra le 06:13 e le 11:47) e non era scritto; la
«pagina piena» di CryptoBriefing del 26 novembre era un falso allarme (la seconda pagina aveva 16 e 6 articoli nuovi su 30).
**Capito oggi**: la differenza fra demo e paper dal 9 novembre (−1,67 punti) non viene dalle monete che mancano al demo (lo hanno
aiutato di circa +1 punto): sta nelle monete che hanno tutti e due, circa −0,15 punti al giorno, e per più di metà non ha ancora una
spiegazione (fonte: audit, area ordini, sulle risposte 0720-0776). E l'esame delle prove nuove chiede oggi più di quanto chiedono le
regole, per due difetti di conto che vanno in direzioni opposte.
**27 novembre, 04:30 UTC, giro delle 04:17**: raccolta alle 04:18 da una copia pulita del repository (i file della raccolta sono in
correzione), 24 fonti su 25, 21 articoli nuovi; mappa delle liquidazioni 598 conti su 600. Nessuna chiusura nuova, nessuna moneta nuova
su Coinbase. Fatti gravi (preparati alle 04:21, dopo la raccolta): due casi, Monero giù (KuCoin la toglie dal 30 novembre) e Fluid giù
(la sua borsa decentralizzata ferma dopo un controllo di sicurezza). Voce 14, sesta lettura: due «sì», HYPE (il fondo di Franklin dal 1°
dicembre) e NEAR (taglio dell'emissione). Voce 8, ventesimo ribilancio a 1.000 USDT: 10 ordini tutti a limite, 43 variazioni sotto il
minimo, i soliti 4 rifiuti; dal 9 novembre demo +0,49%, paper +2,25%. **L'audit ha chiuso il secondo giro**: il controllo di completezza
ha trovato l'unica area che nessuno aveva guardato, i test automatici di GitHub, e lì 9 problemi reali (in tutto 61). Il più grave:
dal 19 ottobre ogni corsa dei test su GitHub si fermava prima di cominciare (mancava numba nei requisiti), 1.533 corse fallite su 1.537,
e nessuno se n'era accorto. Corretto: `requirements-ricerca.txt` con le versioni fisse, due lavori in parallelo, un limite di tempo
largo, il documento di ottobre segnato come storico; qui i test della ricerca passano tutti (3.142, 9 saltati con il motivo). Il giro
delle 4 ore ora guarda l'esito dei test e lancia a mano il monitor e lo stato. **La revisione di F5 per il conto vero è FAIL a 280-300
USDT** (con i minimi veri il conto rifiuterebbe il 61% delle variazioni: Sharpe 1,40-1,57, 2026 fra −5% e +1%, e il bot non chiude le
posizioni rimaste sotto il minimo), PASS tecnico a 1.000 USDT; il conto vero è spento, la scelta della taglia è del proprietario.
**Capito oggi**: un controllo che nessuno guarda è come non averlo: i test di GitHub erano l'unico controllo automatico su ogni commit
e sono stati fermi per 39 giorni. E una strategia scelta per un conto piccolo va provata con i minimi di quel conto: F5 tiene l'81-84%
del suo Sharpe a 280 USDT, G1 nella prova 148 il 96% (simulatori diversi, rumore di circa 0,1: fonte il rapporto di F5), il contrario di
quello che si pensava il 25 novembre.
**27 novembre, 05:00 UTC, correzioni dell'audit, prima parte (scarico e notizie)**: lo scarico del paper delle candidate non si ferma
più a un errore di una moneta (il 20 e il 26 novembre una lettura interrotta lo aveva fermato a metà, nascosto da «|| true», e il paper
era rimasto ai dati del 23); PAPER.md scrive in fondo «Scarico incompleto» quando mancano monete. La raccolta delle notizie: «piena» si
calcola per sito (il falso allarme di CryptoBriefing del 26), un articolo già visto non si salva di nuovo dopo 10 giorni (17 righe doppie
su 12.866), le ore si leggono sempre in UTC, e cinque sigle contano solo con il «$». La prova in avanti delle notizie è pronta per il 30
novembre (`research/notizie/prova_avanti.py`). **Capito**: il conto automatico sbagliava moneta su cinque sigle (ARK Invest, la società
HIVE, la legge GENIUS, le azioni SATS di Strive, «APR» il tasso annuo: 50 articoli di novembre in tutto, numeri dell'audit); la prova
in avanti dirà ogni settimana quanto pesavano.
**27 novembre, 05:20 UTC, ricerca nuova e registro**: tre cercatori di idee insieme, con lenti diverse (i dati di Binance gratuiti e mai
usati; chi guadagna e come si vede; come lo farebbe un'intelligenza artificiale), poi per ogni idea un controllo che prova a smentirla:
**8 idee con le regole scritte, 8 bocciate prima di ogni calcolo** (idee 160-167: varianti di prove già fallite o fattori pubblicati;
copiare sul passato i conti di Hyperliquid non si può perché l'interfaccia gratuita dà solo le ultime 10.000 operazioni di ogni conto,
quindi si sceglierebbe con il futuro). Il registro: il riepilogo diceva «48 idee aperte» ma contava anche le regole in testa al file e
le voci chiuse a parole; ora legge solo la coda e lo stato di ogni voce (163 voci: nessuna aperta, 9 in avanti, 12 in attesa del
proprietario, dei dati o di una data), e `--cerca` legge anche le idee. Misure: la regola dell'idea 45 (F5 a metà quando il funding
medio dei 7 giorni è sotto −11% l'anno) si conta ogni settimana dal 30 novembre (`paper/funding_medio.py`, primo numero verso l'8-9
dicembre); la misura delle monete gratis della prova 113 è chiusa senza numeri. **Capito oggi**: dal 22 ottobre Binance non apre
perpetui su monete (dei 38 contratti nuovi dal 1° ottobre, 36 sono azioni): le strategie sulle quotazioni nuove di Binance sono senza
materia prima; e le idee nuove con un perché forte si sono esaurite sui dati che abbiamo: tre lenti diverse, nessuna idea sopravvissuta.
**27 novembre, 05:30 UTC, correzioni dell'audit sulla raccolta di Hyperliquid**: metà dei 600 conti della mappa delle liquidazioni non
aveva posizioni a leva, perché il valore in classifica comprende anche il saldo a pronti. Dal 30 novembre si scelgono i 600 con più
posizioni aperte fra i primi della classifica (prova dal vivo delle 04:33, fuori dal repository: 1.228 candidati letti in 239 secondi): i
conti con posizioni passano da 329 a 600, la parte dell'interesse aperto vista dalla mappa dal 19% al 27% per le lunghe e dal 26% al 30%
per le corte. Le balene saltano i conti con il conto a leva a zero (4 delle 20 di questa settimana). Da oggi si salva a ogni giro anche il
mercato intero di Hyperliquid (interesse aperto, funding, premio), che dopo non si recupera. **Capito**: Hyperliquid ci accetta circa
300-360 letture al minuto, non 600 (a 7 al secondo ne ha rifiutate 199 su 1.500); il primo giudizio delle balene, il 30 novembre, sarà
fatto dei soli 24 conti scelti.
**27 novembre, 11:40 UTC, giro delle 08:17 (fatto alle 11:20, in ritardo per il limite d'uso della sessione)**: raccolta delle 11:20
(86 articoli nuovi, 24 fonti su 25; 40 conti dei trader e 600 della mappa letti); controlli in avanti: nessun annuncio di chiusura dei
perpetui dopo il 21 ottobre, nessuna moneta nuova su Coinbase con il perpetuo (245). G1: nessun dato nuovo dopo le letture delle 04:17
(lo stato e il registro del bot si leggono una volta al giorno); il passo di oggi su G1 è l'esame delle varianti (sotto). Ricerca nuova:
la coda non ha idee aperte e i tre cercatori di stamattina hanno già cercato (8 su 8 bocciate), quindi niente cercatore in questo giro.
GitHub: test in corso sugli ultimi commit (l'ultimo finito, delle 07:29, verde); monitor e stato lanciati a mano. Il mattino delle 06:13: il
programma 5 è a posto (M-002 4.048 trade, p 0,24; M-003 1.643, p 0,99; N-002 170, +0,14%); il conto del paper del programma 6 è stato
fermato dal limite di tempo dei comandi in fondo, dopo uno scarico completo (884 monete, nessuna senza il 25 novembre: la correzione dello
scarico ha funzionato al primo giro vero) ed è stato rilanciato alle 11:18. L'esame: la funzione unica (`asticella.esame`) è pronta e
verificata; ogni candidata perde circa 0,03 (168 B da 0,749 a 0,722), nessun verdetto cambia. **Capito oggi**: le settimane di G1 sono
legate fra loro: il suo t robusto è 3,7, non 4,7, e lo 0,945 di quando è stata scelta vale 0,90 con le settimane efficaci (0,87 con 13
ritardi). A una variante di G1 oggi serve uno Sharpe di 2,27 su 300 settimane (G1 ha 1,97). Fonte:
`research/programma6/ESAME_NUMERI_2026-11-27.md`.
**27 novembre, 12:20 UTC, correzioni dell'audit sul percorso degli ordini, salvate (senza riavvio)**: lo stato della macchina e
l'oscuramento delle chiavi dell'agente (commit `e824f22`; la risposta «stato» 0779 delle 11:32 ha tutto quello che il revisore chiedeva:
niente testo tagliato, il bot in cima con «DRY_RUN: True», 19.304 caratteri) e il bot, il demo e il monitor (commit `16c5712`, secondo
giro del revisore del percorso degli ordini: APPROVE con condizioni, nessun problema grave). Del bot vale subito solo il monitor di GitHub
(non manda più i 429 né gli allarmi già mandati dal bot nell'ultima ora: alle 11:32 nessun allarme acceso, quindi nessun messaggio atteso);
il resto entra con il riavvio, che decide il proprietario. Al riavvio: il demo non apre più le monete che non ha (le chiude sì), il vecchio
sistema smette di girare (resta il suo pulsante), il paper conta gli ordini limite in modo più severo (circa −0,01 punti al giorno per
G1, stima dell'audit), `DRY_RUN` scritto a ogni avvio. Prima del riavvio vanno lette quattro cose che lo stato non legge (backlog P36).
Test: tests/ 3.066 passati, research/src/tests 3.142 passati e 9 saltati, su una copia pulita. **Capito**: il campo del DRY_RUN in cima
allo stato e in dashboard lo scriveva solo il giro del vecchio sistema; fermato quello, il campo sarebbe rimasto fermo al valore di prima.
**27 novembre, 12:30 UTC, giro delle 12:17**: raccolta delle 12:18 (33 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo (nessuna chiusura, nessuna moneta nuova su Coinbase con il perpetuo). G1: nessun dato nuovo dopo le letture delle 04:17. Ricerca
nuova: coda senza idee aperte, cercatori già passati stamattina. GitHub: le ultime corse dei test verdi; monitor e stato lanciati a mano
(il monitor gira per la prima volta con la correzione dei 429). La sessione del trading AI ha chiesto due cose: le righe delle sue
revisioni in `reviews/` (in applicazione) e un test della ricerca che le fallisce: fallisce solo con pandas 3, qui e su GitHub passa con la
2.2.2 fissata (risposta in `docs/risposte_trading_ai.md`).
**27 novembre, 13:30 UTC, audit del 26 novembre chiuso**: salvate le ultime correzioni, il motore della ricerca (funding vero dopo
l'ultimo file mensile, contratti che non sono monete fuori, simboli rilanciati divisi; due verifiche indipendenti, la seconda «sì» dopo
due ritocchi). Rapporto rigenerato con gli stati finali (`audits/reports/2026-11-26-AUDIT_SISTEMA.md`): dei 61 problemi, 35 corretti
(di cui una parte entra con il riavvio del bot), gli altri nel backlog o al proprietario. **Capito oggi**: lo scarto fra la ricerca e
il paper di G1 visto il 23 novembre (+4,26 punti in 15 giorni) non era un difetto del paper ma del funding stimato della ricerca: con il
funding vero lo scarto è +0,25 punti e i pesi coincidono dal 17 novembre. E il paper delle candidate cambia molto per piccoli cambi dei
dati (C1 nel periodo P da −25,9% a −8,5% per la sola divisione di 10 simboli rilanciati): le candidate allenate sulla storia (M e C1)
vanno lette con prudenza. Fonte: `research/programma6/paper/REGOLE.md`, sezione 2, nota del 27 novembre.
**27 novembre, 13:15 UTC, riavvio del bot con le correzioni dell'audit** (ok del proprietario: «riavvia»): prima, registro e stato delle
13:08 puliti (bot acceso, DRY_RUN vero, nessun allarme; le quattro letture di Firebase chieste dal revisore, `/commands/bot_state`,
`kill_switch`, `/positions`, `/ordini_limite`, non si possono fare dal canale della macchina: backlog P36). Riavvio alle 13:10:52
(`ops/results/0782`); nel registro (`0783`): «DRY_RUN=True», «versione dell'avvio: commit 2e2b7dc5», «vecchio sistema FERMO
(ops/gate_fermo, nessuna posizione del vecchio paper)», conto vero spento (manca l'interruttore), demo acceso a 1.000 USDT. Lo stato delle
13:13 (`0784`): bot online, DRY_RUN vero, i cinque paper e il demo accesi. Da oggi il paper conta gli ordini limite in modo più severo
(circa −0,01 punti al giorno per G1, stima dell'audit): i giorni prima e dopo il 27 novembre non si confrontano su questo punto. Alla
prima mezzanotte il demo riprova le 4 monete che Binance rifiuta e manda un solo messaggio «ordini rifiutati»; poi non le apre più (le
chiude sì). Da controllare al giro delle 04:17 del 28 novembre: «saltati perché non disponibili sul demo» nel registro.
**27 novembre, 15:10 UTC, l'esame nuovo e la prova 168**: il proprietario ha scelto i due modi di contare proposti dall'audit (V
simmetrica e settimane efficaci): sono l'esame in vigore (commit `5170860`, verifica indipendente «sì»). Passano la 168 A (0,842) e B
(0,852), G11 (0,823, già nel paper) e la miscela F5+M7+K2 (0,829-0,866, resta a tavolino). Il revisore delle prove sulla 168: PASS tecnico
A e B, ma il sì è fragile (con la famiglia della candidata in V 0,810/0,822; tutto a mercato 0,791; con il 27% a mercato come sul demo
0,833/0,837). Decisione della sessione principale: misura in avanti a tavolino ogni lunedì (A dai quattro paper, B con `centosesta.py`),
niente codice nuovo nel bot per ora. **Capito**: con le settimane contate per quello che valgono (legate fra loro) lo Sharpe che serve a
una prova nuova scende da 2,27 a 1,96 su 300 settimane; la miscela delle quattro strategie in corso supera la soglia, ciascuna da sola no.
**27 novembre, 16:30 UTC, giro delle 16:17**: raccolta delle 16:18 (132 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo. G1 e il bot tre ore dopo il riavvio (`ops/results/0785`, `0786`): bot online, DRY_RUN vero, i cinque paper e il demo aggiornati fra
le 15:41 e le 16:18, nessun errore nel registro dalle 13:10; spariti gli errori 400 dell'interesse aperto del vecchio sistema (0 dopo il
riavvio, prima 2 ogni 4 ore); resta l'avviso orario «posizioni diverse da quelle volute: LITUSDT» (3 volte, come prima: Binance rifiuta
gli ordini su LIT). Ricerca nuova: coda senza idee aperte; la prova 168 passa al tavolino del lunedì. GitHub: ultime tre corse verdi;
monitor e stato lanciati a mano. **Capito**: il riavvio ha tolto il rumore del vecchio sistema senza toccare paper e demo.
**27 novembre, 20:25 UTC, giro delle 20:17**: raccolta delle 20:19 (77 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo. G1: nessun dato nuovo dopo le 16:23 (il prossimo passo vero è alla mezzanotte: il primo ribilancio del demo con le correzioni, da
leggere alle 04:17). Ricerca nuova: coda senza idee aperte, niente da lanciare. GitHub: ultime tre corse verdi; monitor e stato lanciati a
mano; battito della macchina alle 20:02. Niente di nuovo capito in questo giro.
**28 novembre, 00:25 UTC, giro delle 00:17**: raccolta delle 00:18 (50 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo. G1: il primo ribilancio della mezzanotte con le correzioni dell'audit si legge alle 04:17 (registro e stato). Ricerca nuova: coda
senza idee aperte. GitHub: ultime tre corse verdi; monitor e stato lanciati a mano; battito della macchina alle 00:04. Niente di nuovo capito.
**28 novembre, 04:35 UTC, giro delle 04:17**: raccolta delle 04:18 (24 articoli nuovi, 24 fonti su 25), poi i fogli: fatti gravi (KGEN su
per Upbit, BABY giù per il −31% del Bitcoin depositato su Babylon; XMR e HYPE già segnati, regola 5) e voce 14 (un «sì», HYPE). Il primo
ribilancio dopo il riavvio (`ops/results/0787`, `0788`): il demo decide 15 secondi dopo il paper (prima 9-14 minuti), 0 ordini rifiutati
e le 4 monete che Binance rifiutava saltate senza errori, scarto fra posizioni vere e volute dal 14,7% all'8,6% del conto. Dal 9 novembre
demo +4,21%, paper +6,57%. **Capito oggi**: con la finestra degli ordini limite più severa, il paper di G1 ha pagato 2,05 contro 1,71
dell'esecuzione tutta a mercato (G11 4,75 contro 3,04): in un giorno l'attesa del limite è costata più del mercato; da misurare su più
giorni prima di concludere (voce 2 del piano di G1). Controlli in avanti: niente di nuovo. GitHub: test in corso (una corsa in attesa annullata
perché ne è arrivata una più nuova, come previsto); monitor e stato lanciati a mano.
**28 novembre, 08:40 UTC, giro delle 08:17 e conto vero su G1**: raccolta delle 08:17 (26 articoli nuovi, 24 fonti su 25); controlli in
avanti: niente di nuovo; GitHub verde, monitor e stato lanciati a mano. Il proprietario ha scelto G1 per il conto vero con il saldo
vero dei future (circa 250 USDT). Il revisore delle prove su G1 a 250 USDT come lo esegue il bot: PASS tecnico (1,91, +55,9% l'anno,
discesa −27,8%; 1,94 con le chiusure «solo riduzione»), ma il demo a 1.000 non prova i 250 (portafoglio vero lontano da quello voluto
del 45% del conto al giorno, settimana peggiore −13,0% contro −7,5%): proposto al proprietario il demo a 250. Il codice del conto vero su
G1 (saldo letto da Binance sotto il tetto di 300, chiusure «solo riduzione», 211, 213, 219, 220) è dal revisore del percorso degli ordini,
non committato. Cercatore di idee del giro delle 08:17 lanciato. **Capito**: con 250 USDT G1 non è più neutra al mercato (esposizione netta
fra −45% e +40%): il rischio del conto piccolo non è il rendimento medio ma la forma del portafoglio.
**28 novembre, 10:50 UTC, conto vero su G1 salvato (spento)**: il codice del conto vero esegue G1 con il capitale letto dal saldo dei
future di Binance (sotto il tetto di 300), le chiusure intere sotto il minimo con «solo riduzione» (le riduzioni no: 1,94 contro 1,92
nella revisione delle prove), e i problemi 211, 213, 219, 220 chiusi; due giri di live-path-reviewer (APPROVE per il commit; per
l'accensione mancano 54 ii, 70 e le cose del proprietario). La dashboard dice G1 sul conto vero. Niente riavvio: lo approva il
proprietario. **Capito**: con 250 USDT conviene chiudere le posizioni piccole rimaste, non ridurle: ridurle sotto il minimo costa più delle
spese che fa risparmiare (+57,1% l'anno contro +51,8%).
**28 novembre, 12:30 UTC, giro delle 12:17**: raccolta delle 12:19 (52 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo. G1: il conto vero su G1 è salvato e spento; aspetta il sì del proprietario al demo a 250 USDT e al riavvio. Ricerca nuova: coda
senza idee aperte (il cercatore di stamattina non ha trovato idee con un perché forte). GitHub: ultime tre corse verdi; monitor e stato
lanciati a mano; battito della macchina alle 12:11. La sessione del trading AI ha chiesto le righe della diciannovesima revisione in
`reviews/` (in applicazione: le due serie di numeri dei problemi si sono sovrapposte di nuovo, 268-275). Niente di nuovo capito.
**28 novembre, 16:25 UTC, giro delle 16:17**: raccolta delle 16:19 (34 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo. G1: il conto vero su G1 è salvato e spento; aspetta il sì del proprietario al demo a 250 USDT e al riavvio. Ricerca nuova: coda
senza idee aperte. GitHub: ultime tre corse verdi; monitor e stato lanciati a mano; battito della macchina alle 16:12. Niente di nuovo capito.
**28 novembre, 20:25 UTC, giro delle 20:17**: raccolta delle 20:18 (26 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo. G1: in attesa del proprietario (demo a 250 USDT, riavvio). Ricerca nuova: coda senza idee aperte. GitHub: ultime tre corse verdi;
monitor e stato lanciati a mano; battito della macchina alle 20:15. Niente di nuovo capito.
**29 novembre, 00:25 UTC, giro delle 00:17**: raccolta delle 00:18 (30 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo. G1: il ribilancio della mezzanotte si legge alle 04:17; il demo e il conto vero aspettano il proprietario (demo a 250, riavvio).
Ricerca nuova: coda senza idee aperte. GitHub: ultime tre corse verdi; monitor e stato lanciati a mano; battito alle 00:18. Niente di
nuovo capito.
**29 novembre, 04:35 UTC, giro delle 04:17**: raccolta delle 04:18 (23 articoli nuovi, 24 fonti su 25), poi i fogli: fatti gravi (WLFI giù,
forza 2: World Liberty vende Ether per ripagare debiti, il suo dollaro USD1 fino a 94 centesimi, accuse di frode di Justin Sun) e voce 14
(nessun «sì»). Ribilancio della mezzanotte (`ops/results/0789`, `0790`): 25 ordini, 0 rifiutati; dal 9 novembre demo +7,84%, paper
+9,29%; il 28 novembre il demo ha fatto meglio del paper (+3,65% contro +2,47%). **Da capire**: il bot è stato riavviato il 28 novembre
alle 06:33 UTC (registro: «Stopping», poi «Started», versione `a107ac29`) senza una richiesta di questa sessione; il codice del bot è lo
stesso approvato il 27 (nessun file del bot cambiato fra `2e2b7dc5` e `a107ac29`), quindi nessun codice nuovo caricato. Alla stessa ora è
partita la versione 8 del trading AI: probabilmente un riavvio fatto con la sua installazione. Controlli in avanti: niente di nuovo.
GitHub: test in corso (una corsa in attesa annullata perché ne è arrivata una più nuova); monitor e stato lanciati a mano.
**29 novembre, 06:00 UTC, le chiavi del conto vero**: alla domanda del proprietario («la chiave di Binance future era già presente nella
macchina o in GitHub secrets?») la risposta «stato» 0791 dice: **presenti** nel file dell'ambiente della macchina (`BINANCE_API_KEY` e
`BINANCE_API_SECRET`, solo la presenza, mai il valore; riga nuova dello stato, commit con APPROVE di live-path-reviewer). Su GitHub nessun
flusso usa chiavi di Binance (i segreti nominati nei flussi sono Firebase, Telegram, Anthropic, Alpaca e altri servizi di dati). Non si sa
se le chiavi valgono, di quale conto sono né quali permessi hanno: va controllato su Binance dal proprietario (niente prelievi, solo
l'indirizzo della macchina).
**29 novembre, 08:30 UTC, giro delle 08:17**: raccolta delle 08:18 (16 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo; GitHub verde, monitor e stato lanciati a mano. Il cercatore di idee ha guardato i fatti degli ultimi giorni (WLFI e il dollaro USD1,
le chiusure dei perpetui, i deflussi dei fondi quotati, la paura al minimo): sono già nelle prove 165, 99, 125, 47, 155, 44, 100 e 130,
oppure sono un caso solo, scelto con il senno di poi. Nessuna idea nuova. G1: aspetta il sì del proprietario ai 1.000 USDT. Niente di
nuovo capito: la ricerca nuova, con i dati che abbiamo, ha toccato il fondo per il terzo giorno di fila.
**29 novembre, 12:25 UTC, giro delle 12:17**: raccolta delle 12:18 (44 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo. G1: aspetta il sì del proprietario ai 1.000 USDT. Ricerca nuova: coda senza idee aperte. GitHub: ultime tre corse verdi; monitor e
stato lanciati a mano; battito della macchina alle 11:26. Niente di nuovo capito.
**29 novembre, 16:25 UTC, giro delle 16:17**: raccolta delle 16:18 (51 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo. G1: aspetta il sì del proprietario ai 1.000 USDT. Ricerca nuova: coda senza idee aperte. GitHub: ultime tre corse verdi; monitor e
stato lanciati a mano; battito della macchina alle 15:29. Niente di nuovo capito. Domani, lunedì 30: confronto settimanale e allocatore
con il modello più potente (prima dei soldi veri), giudice delle balene alle 04:17, prova in avanti delle notizie, riepilogo al proprietario.
**29 novembre, 20:25 UTC, giro delle 20:17**: raccolta delle 20:20 (46 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo. G1: aspetta il sì del proprietario ai 1.000 USDT. Ricerca nuova: coda senza idee aperte. GitHub: ultime tre corse verdi; monitor e
stato lanciati a mano; battito della macchina alle 19:31. Niente di nuovo capito.
**30 novembre, 00:30 UTC, giro delle 00:17 (lunedì)**: raccolta delle 00:19 (36 articoli nuovi, 25 fonti su 25) con la prima scelta nuova
di Hyperliquid: la mappa ha letto 795 candidati su 1.500 nei 4 minuti (18 letture rifiutate o fallite), e dei 600 scelti 442 hanno
posizioni aperte (prima 329; nella prova del 27 novembre 600, con 1.228 candidati letti): meglio di prima, meno del previsto (backlog,
voce di Hyperliquid). Le balene: 4 conti con il conto a leva a zero saltati, 20 scelti. Controlli in avanti: niente di nuovo. Il giudice
delle balene si lancia alle 04:17. **Capito**: Hyperliquid oggi ha risposto più piano (795 letture in 4 minuti contro 1.228 nella prova).
**30 novembre, 04:40 UTC, giro delle 04:17 (lunedì)**: raccolta delle 04:19 (27 articoli nuovi, 25 fonti su 25); fatti gravi: nessun caso
nuovo (WLFI, XMR, HYPE, LINK, AAVE, UNI già segnati nei 7 giorni prima); voce 14: un «sì» (HYPE). **Il giudice delle balene, primo lunedì**:
24 conti giudicabili, nessun «costante» (15 mercato, 9 caso): nessun conto di Hyperliquid guadagna in modo suo e costante, quasi tutto
viene dal movimento del mercato (giudizio committato alle 04:22). Il demo dal 9 novembre +5,01% contro +3,36% del paper: negli ultimi tre
giorni il demo ha fatto 3,89 punti più del paper; da capire nel confronto settimanale di oggi. **Capito**: il gruppo delle balene non ha
nessun conto da copiare con le regole scritte prima.
**30 novembre, 06:00 UTC, riepilogo del lunedì al proprietario**: demo dal 9 novembre +5,01% contro paper +3,36% (fortuna: EVAAUSDT,
che il demo non ha, +102%, +189%, +44% nel 28-30 novembre; confronto settimanale `gate2/reports/2026-11-30-G1.md`); paper dal via F5
+13,23%, G1 neutra +11,08%, G11 +8,30%, G1 +8,16%, eventi +3,14%; candidate a tavolino (4 settimane) K2 +8,01%, F5 +7,70%, F3 +5,60%, K1
+4,90%, C1 −8,55%; HLI −10,20% e DXI +8,78% contro G1 sulle stesse monete +13,26% e +12,17% (dal 2 novembre); copia di Hyperliquid:
migliori del mese +35,59%, a esposizione uguale +26,54%, balene +64,46%, ma nessun conto «costante» al giudice. L'allocatore
(`allocazione/reports/2026-11-30.md`): G1 per il conto vero, non da accendere oggi. Sul Binance vero le 5 monete che mancano al demo ci sono
tutte (EVAA, IRYS, PIEVERSE, UAI, LIT: exchangeInfo pubblico, TRADING). **Capito**: il demo non è un buon termometro del conto vero per
le monete piccole: il conto vero le avrebbe, e con loro anche il rischio dei corti che esplodono (il paper ha perso circa 3 punti su EVAA).
**30 novembre, 08:30 UTC, giro delle 08:17**: raccolta delle 08:18 (35 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo. GitHub: le ultime tre corse dei test verdi (lette con `gh api .../actions/workflows/tests.yml/runs`, perché da oggi i comandi
`gh run` potrebbero essere rifiutati); monitor e stato lanciati a mano. G1: aspetta le risposte del proprietario (250 o 1.000 USDT, un
tetto per moneta). Cercatore di idee lanciato, questa volta a partire da quello che la settimana ha insegnato (la moneta piccola venduta
da G1 che è salita di 8 volte, il giudice delle balene, il paper con il funding vero).
**30 novembre, 08:45 UTC, il cercatore e il tetto per moneta**: nessuna idea nuova. Il tetto per moneta proposto stamattina al
proprietario è già stato provato: prova 61 (G1T, 10% per moneta), che ha peggiorato la discesa da −28,8% a −32,6%; gli interruttori e le
fiammate delle monete piccole sono le prove 93, 75, 76, 81, 82 e 104. Il caso EVAA è uno solo: una soglia scelta guardandolo non sarebbe
onesta. La domanda aperta del confronto settimanale (le monete che mancano al demo esistono sul conto vero?) ha già la risposta: sì, tutte e
cinque, dall'elenco pubblico dei contratti di Binance (EVAA, IRYS, PIEVERSE, UAI e LIT in «TRADING»).
**30 novembre, 12:25 UTC, giro delle 12:17**: raccolta delle 12:18 (117 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo. G1: aspetta la risposta del proprietario (250 o 1.000 USDT). Ricerca nuova: coda senza idee aperte. GitHub: ultime corse verdi
(una annullata perché sostituita da una più nuova); monitor e stato lanciati a mano; battito della macchina alle 11:38. Niente di nuovo capito.
**30 novembre, 16:25 UTC, giro delle 16:17**: raccolta delle 16:19 (176 articoli nuovi in 4 ore, il numero più alto della settimana; 25
fonti su 25); controlli in avanti: niente di nuovo. G1: aspetta la risposta del proprietario (250 o 1.000 USDT). Ricerca nuova: coda senza
idee aperte. GitHub: ultime tre corse verdi; monitor e stato lanciati a mano; battito della macchina alle 15:40. Niente di nuovo capito; le
notizie di oggi si leggono nel foglio dei fatti gravi di domattina alle 04:17.
**30 novembre, 20:25 UTC, giro delle 20:17**: raccolta delle 20:19 (120 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo. G1: aspetta la risposta del proprietario (250 o 1.000 USDT). Ricerca nuova: coda senza idee aperte. GitHub: ultime tre corse verdi;
monitor e stato lanciati a mano; battito della macchina alle 19:42. Niente di nuovo capito.
**1° dicembre, 00:25 UTC, giro delle 00:17**: raccolta delle 00:18 (79 articoli nuovi, 25 fonti su 25), con i file nuovi del mese (l'elenco
dei nomi delle monete di dicembre, le posizioni, le liquidazioni e il mercato di Hyperliquid di dicembre); controlli in avanti: niente di
nuovo. G1: aspetta la risposta del proprietario (250 o 1.000 USDT); il ribilancio della mezzanotte si legge alle 04:17. GitHub: ultime tre
corse verdi; monitor e stato lanciati a mano; battito della macchina alle 23:44. Niente di nuovo capito.
**1° dicembre, 04:40 UTC, giro delle 04:17**: raccolta delle 04:18 (51 articoli nuovi, 24 fonti su 25; 594 articoli nelle 24 ore, il giorno
più pieno da quando raccogliamo); fatti gravi: ZRO su (parte Zero, la rete nuova di LayerZero); voce 14: un «sì» (HYPE). Ribilancio della
mezzanotte: 21 ordini, 0 rifiutati; dal 9 novembre demo +5,45%, paper +4,17%. G1: aspetta la risposta del proprietario (250 o 1.000 USDT).
Niente di nuovo capito oltre ai numeri.
**1° dicembre, 08:35 UTC, giro delle 08:17**: raccolta delle 08:18 (32 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo; GitHub verde, monitor e stato lanciati a mano. Il cercatore di idee ha guardato il calendario di dicembre (sblocchi di monete,
scadenze delle opzioni, riunione della banca centrale americana): è già tutto nelle prove 74, 110, 96, 98 e nelle idee 70, 66, 131 e 146.
Nessuna idea nuova per il quinto giorno di fila. G1: aspetta la risposta del proprietario (250 o 1.000 USDT). **Capito**: con i dati gratuiti
che abbiamo, le idee con un perché forte sono finite; il prossimo passo nuovo può venire solo da dati nuovi raccolti in avanti (Hyperliquid
giro per giro, fatti gravi, calendario) quando avranno abbastanza settimane.
**1° dicembre, 12:25 UTC, giro delle 12:17**: raccolta delle 12:18 (123 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo. G1: aspetta la risposta del proprietario (250 o 1.000 USDT). Ricerca nuova: coda senza idee aperte. GitHub: ultime tre corse verdi;
monitor e stato lanciati a mano; battito della macchina alle 11:50. Niente di nuovo capito.
**1° dicembre, 16:25 UTC, giro delle 16:17**: raccolta delle 16:18 (226 articoli nuovi in 4 ore, il massimo finora; 25 fonti su 25);
controlli in avanti: niente di nuovo. Fra le notizie: Binance ha avuto di nuovo un blocco dei prelievi (risolto in giornata, «arretrato
smaltito»), pochi giorni dopo aver riaperto tutto dopo il furto da 6,3 miliardi di fine ottobre; un giudice di Abu Dhabi tiene il termine
di sei settimane per restituire i fondi rubati. È un dato da tenere presente per il conto vero (il rischio della borsa stessa), non per G1.
G1: aspetta la risposta del proprietario (250 o 1.000 USDT). GitHub: ultime tre corse verdi; monitor e stato lanciati a mano; battito
alle 15:52.
**1° dicembre, 20:25 UTC, giro delle 20:17**: raccolta delle 20:18 (137 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo. G1: aspetta la risposta del proprietario (250 o 1.000 USDT). Ricerca nuova: coda senza idee aperte. GitHub: ultime tre corse verdi;
monitor e stato lanciati a mano; battito della macchina alle 19:54. Niente di nuovo capito.
**2 dicembre, 00:25 UTC, giro delle 00:17**: raccolta delle 00:18 (67 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo. G1: aspetta la risposta del proprietario (250 o 1.000 USDT); il ribilancio della mezzanotte si legge alle 04:17. GitHub: ultime tre
corse verdi; monitor e stato lanciati a mano; battito della macchina alle 23:56. Niente di nuovo capito.
**2 dicembre, 04:40 UTC, giro delle 04:17**: raccolta delle 04:18 (30 articoli nuovi, 23 fonti su 25). Fatti gravi: un «sì» (ZEC su: il
fondo di CoinShares a Parigi); voce 14: un «sì» (HYPE, Fidelity registra un fondo). Ribilancio della mezzanotte regolare: demo 12 ordini, 0
rifiutati, registro senza errori dal 29 novembre; dal 9 novembre demo +5,61%, paper G1 +4,23% (`ops/results/0797`). Controlli in avanti:
niente di nuovo. G1: aspetta la risposta del proprietario (250 o 1.000 USDT). GitHub: una corsa annullata da una più nuova, le altre in
corso; monitor e stato lanciati a mano; battito della macchina alle 03:59. Niente di nuovo capito.
**2 dicembre, 07:10 UTC, mattino**: raccolta delle 06:13 (26 articoli nuovi, 24 fonti su 25); copia dei trader di Hyperliquid e misura del
giudice aggiornate. Programma 5 (dati fino al 30 novembre): nessuna procedura a 400 trade, la seconda tornata va avanti (N-002 +0,30% a
trade, p 0,22). Programma 6: paper e funding medio con i dati fino al 30 novembre; le 23 monete entrate sono tutte monete. Niente da dire al
proprietario oggi (non è lunedì e nessuna candidata passa). Niente di nuovo capito.
**2 dicembre, 09:10 UTC, giro delle 08:17**: raccolta delle 08:18 (27 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo; GitHub verde, monitor e stato lanciati a mano. **Ricerca: dopo cinque giorni vuoti, un'idea nuova** dallo scout: la prova 170 (DX),
il prezzo della moneta sulla catena (GeckoTerminal, gratuito, mai usato) contro il perpetuo di Binance; regole committate prima di ogni
calcolo. La verifica trova che il servizio gratuito dà solo 180 giorni di storia, sotto i 250 giorni validi chiesti dalle regole: deciso di
non eseguirla adesso e di salvare i prezzi dei pool da oggi, ogni lunedì; si esegue fra fine gennaio e metà marzo 2027. Scartata con il
motivo l'etichetta «Alpha» di Binance (dice l'età e la dimensione della moneta, già nelle prove 32 e 113). G1: aspetta la risposta del
proprietario (250 o 1.000 USDT). **Capito**: lo storico gratuito dei mercati sulla catena è corto (180 giorni); per usarlo serve raccoglierlo
da soli, come per Hyperliquid.
**2 dicembre, 10:40 UTC, seguito del giro delle 08:17**: prova 170 in raccolta: script `programma7/dx_raccolta.py` e primo lancio (76 pool,
giorni dal 4 aprile al 1° dicembre 2026, mediana 207 per moneta, 0 chiamate fallite; nessun prezzo del perpetuo letto). I test di GitHub
erano diventati rossi per un'ora: il test del mazzo leggeva «2» varianti nella riga della prova non ancora eseguita; corretta la colonna
(«—»), 3.138 test verdi in locale e GitHub di nuovo verde.
**2 dicembre, 12:30 UTC, giro delle 12:17**: raccolta delle 12:19 (121 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo. G1: aspetta la risposta del proprietario (250 o 1.000 USDT). Ricerca nuova: la prova 170 è in raccolta (si lancia il lunedì),
nessuna altra prova pronta; lo scout è passato alle 08:17. GitHub: ultime corse verdi; monitor e stato lanciati a mano; battito della
macchina alle 12:03. Niente di nuovo capito.
**2 dicembre, 16:25 UTC, giro delle 16:17**: raccolta delle 16:18 (204 articoli nuovi, 25 fonti su 25; bitcoinmagazine piena); controlli
in avanti: niente di nuovo. G1: aspetta la risposta del proprietario (250 o 1.000 USDT). Ricerca nuova: la prova 170 è in raccolta,
nessuna altra prova pronta. GitHub: ultime tre corse verdi; monitor e stato lanciati a mano; battito della macchina alle 16:04. Niente di
nuovo capito.
**2 dicembre, 20:25 UTC, giro delle 20:17**: raccolta delle 20:18 (175 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo. G1: aspetta la risposta del proprietario (250 o 1.000 USDT). Ricerca nuova: la prova 170 è in raccolta, nessuna altra prova pronta.
GitHub: ultime tre corse verdi; monitor e stato lanciati a mano; battito della macchina alle 20:06. Niente di nuovo capito.
**3 dicembre, 00:25 UTC, giro delle 00:17**: raccolta delle 00:18 (82 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo. G1: aspetta la risposta del proprietario (250 o 1.000 USDT); il ribilancio della mezzanotte si legge alle 04:17. Ricerca nuova: la
prova 170 è in raccolta, nessuna altra prova pronta. GitHub: ultime corse verdi; monitor e stato lanciati a mano; battito della macchina
alle 00:08. Niente di nuovo capito.
**3 dicembre, 04:45 UTC, giro delle 04:17**: raccolta delle 04:18 (36 articoli nuovi, 25 fonti su 25). Fatti gravi: un «sì» (APE giù:
l'attacco al ponte di ApeChain libera il 13,8% delle monete); voce 14: nessun «sì». Ribilancio della mezzanotte regolare: demo 6 ordini,
0 rifiutati, registro senza errori; dal 9 novembre demo +5,28%, paper G1 +4,06% (`ops/results/0799`). Controlli in avanti: niente di nuovo; GitHub: corse in
corso; monitor e stato lanciati a mano. G1: aspetta la risposta del proprietario (250 o 1.000 USDT). Niente di nuovo capito.
**3 dicembre, mattino (06:14-09:00 UTC)**: raccolta delle 06:14 (24 articoli nuovi, 25 fonti su 25); Hyperliquid e giudice aggiornati;
programma 5 (dati fino al 1° dicembre): nessuna procedura a 400 trade; programma 6 con i dati fino al 1° dicembre, monete entrate uguali a
ieri. **Il proprietario**: «sono sorpreso che non hai mai riprovato con indicatori, supporti residenze come un vero trader» e «F5 performò
sempre meglio di G1 [...] partiremo con 1k live». Fatto: (1) prova 171, i supporti e le resistenze come li usa un trader (regole scritte
prima, verifica, ambiguità chiuse, calcolo): **no**, le 4 varianti fra −26,5% e +4,4% l'anno, le entrate a caso con gli stessi stop
rendono di più; (2) il conto vero (spento) torna a F5 con un tetto di 1.000 USDT (commit 448f213; live-path-reviewer APPROVE per il
commit, REQUEST CHANGES per l'accensione: C281-C285 nel backlog P36); nessun riavvio. **Capito**: anche disegnati come un trader, i
livelli non aggiungono niente alle entrate a caso sui perpetui di Binance, a 4 ore come a 1 giorno.
**3 dicembre, 08:45 UTC, giro delle 08:17**: raccolta delle 08:19 (30 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo; GitHub verde, monitor e stato lanciati a mano; battito della macchina alle 08:13. Lo scout ha guardato i dati che raccogliamo in
avanti (notizie, monete di tendenza, conti di Hyperliquid, fatti gravi): sono già tutti in coda come idee in misura; le monete di tendenza
si possono provare con almeno 13 settimane di dati (metà febbraio 2027). Nessuna idea nuova eseguibile oggi. G1 e conto vero: fermi in
attesa del proprietario (riavvio per caricare F5 sul conto vero spento). **Capito**: niente di nuovo in questo giro.
**3 dicembre, 08:39 UTC, riavvio del bot** (ok del proprietario: «Si riavvia»; `ops/results/0800`): il bot gira con il commit d4ce6c0
(contiene 448f213, il conto vero su F5 con il tetto di 1.000 USDT); DRY_RUN vero, vecchio sistema fermo, conto vero spento (manca
l'interruttore), stato e titolo «F5 sul conto vero», chiavi presenti; nessun errore né avviso nel registro dopo il riavvio
(`ops/results/0801`, `0802`). Il proprietario: niente servizi a pagamento per ora.
**3 dicembre, 12:25 UTC, giro delle 12:17**: raccolta delle 12:18 (125 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo. G1: niente di nuovo; il conto vero (F5, spento) aspetta la risposta del proprietario sul tetto massimo. Ricerca nuova: la prova 170
è in raccolta, nessuna altra prova pronta. GitHub: ultime corse verdi; monitor e stato lanciati a mano; battito della macchina alle 12:15.
Niente di nuovo capito.
**3 dicembre, pomeriggio**: il proprietario: «non esiste un massimo il conto vero userà sempre il valore presente su Binance future per
USDT». Fatto (commit con il conto vero spento, niente riavvio): il capitale è tutto il saldo USDT dei future (resta solo un limite
tecnico di 10 milioni contro un saldo letto sbagliato); i versamenti entrano alla decisione dopo, senza chiudere niente, e spostano
capitale di partenza e massimo dello stop della stessa somma. live-path-reviewer in due giri: il primo ha trovato due problemi seri nella
prima versione (con il file del capitale un versamento falso ogni settimana; una fase nuova che azzerava lo stop sul massimo vero),
corretti; il secondo APPROVE per il commit. Prima dell'accensione resta da correggere lo stesso azzeramento dello stop per i prelievi (c'è
dal 28 novembre) e il conto dei redditi non ancora letti (backlog P36). **Capito**: ogni fase nuova azzera il massimo dello stop; per
i movimenti di denaro serve sommare o togliere, non ripartire.
**3 dicembre, 16:25 UTC, giro delle 16:17**: raccolta delle 16:18 (208 articoli nuovi, 25 fonti su 25; bitcoinmagazine piena); controlli
in avanti: niente di nuovo; GitHub verde, monitor e stato lanciati a mano; battito della macchina alle 16:16. G1: niente di nuovo. Conto
vero (spento): corrette le due cose rimaste sui prelievi (lo stop portato avanti in proporzione dopo un prelievo; il versato contato
dai movimenti letti), 3.145 test verdi, in revisione da live-path-reviewer; il riavvio aspetta l'ok del proprietario. Niente di nuovo
capito.
**3 dicembre, 20:25 UTC, giro delle 20:17**: raccolta delle 20:18 (143 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di
nuovo; GitHub verde, monitor e stato lanciati a mano; battito della macchina alle 20:19. Conto vero (spento): le correzioni dei prelievi
sono nel commit approvato dal terzo giro di live-path-reviewer; restano per l'accensione C298-C303 (backlog P36); il riavvio aspetta
l'ok del proprietario. Ricerca nuova: la prova 170 in raccolta, nessuna altra prova pronta. Niente di nuovo capito.
**4 dicembre, 00:25 UTC, giro delle 00:17**: raccolta delle 00:18 (82 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di
nuovo; GitHub verde, monitor e stato lanciati a mano. Il battito della macchina era fermo alle 23:20 ed è ripartito alle 00:21 (un'ora di
pausa dell'agente intorno alla mezzanotte; il ribilancio si legge alle 04:17). Conto vero: il riavvio aspetta l'ok del proprietario.
Niente di nuovo capito.
**4 dicembre, 01:16 UTC, riavvio del bot** (ok del proprietario: «Riavvia il bot»; fatto dopo la finestra del ribilancio del demo,
`ops/results/0803`): il processo esegue il commit afa7c94 (con il conto vero senza tetto, i versamenti e i prelievi corretti); DRY_RUN
vero, vecchio sistema fermo, conto vero spento, nessun errore (`ops/results/0804`, `0805`). Il 3 dicembre, con il Bitcoin a −10,3%, il
paper di G1 ha fatto +3,28% e il demo +2,11% (`0805`): conferma quanto misurato sul passato (`misure_g1/G1_F5_MERCATO_SU_GIU.md`).
**4 dicembre, 04:40 UTC, giro delle 04:17**: raccolta delle 04:19 (52 articoli nuovi, 25 fonti su 25). Fatti gravi: un «sì» (BTC giù: la
paura per la cifratura dopo l'avviso delle agenzie americane); voce 14: nessun «sì». Ribilancio della mezzanotte regolare (demo 11
ordini, 0 rifiutati, registro senza errori); dal 9 novembre demo +6,92%, paper G1 +6,07%, F5 nel paper +18,46% dalla partenza (`0807`).
Controlli in avanti: niente di nuovo. Niente di nuovo capito.
**4 dicembre, mattino**: raccolta delle 06:14 (26 articoli nuovi, 24 fonti su 25); Hyperliquid e giudice aggiornati (29 giri); programma
5 con i dati fino al 2 dicembre: nessuna procedura a 400 trade; programma 6 con i dati fino al 2 dicembre, monete entrate uguali.
Niente da dire al proprietario (non è lunedì, nessuna candidata passa). Niente di nuovo capito.
**4 dicembre, 08:17-11:00 UTC, giro e blocco del progetto**: raccolta e controlli come sempre. Progetto 1 (conto vero): corretti e
committati il prelevato misurato alla decisione, il file che vince sul prelievo, versamenti e prelievi in proporzione (quarto giro di
live-path-reviewer, APPROVE); il capitale minimo tolto e da rifare (bloccava la fase nuova del prelievo); due scelte per il proprietario
nella sua lista. Progetto 2 (G1 su Hyperliquid): prova 172, regole scritte, verificate e chiuse prima del calcolo, in calcolo. **Capito**:
un limite «duro» come il capitale minimo deve lasciare sempre libere le chiusure, altrimenti protegge al contrario.
**4 dicembre, pomeriggio, progetto 2**: la prova 172 (G1 su Hyperliquid) dice **no**: da sola −5,0% l'anno (il funding incassato, +25,8%,
lo perde sul prezzo, −21,9%, e sulle spese, 8,9%); metà e metà con Binance +21,7% l'anno contro +58,9% di G1 solo su Binance nelle stesse
144 settimane (`research/programma7/RISULTATI_CENTODECIMA.md`). **Capito**: il vantaggio di G1 sta nel funding di Binance; su Hyperliquid
il funding segue di più il prezzo e non lascia guadagno. Il progetto 2 è chiuso; resta il progetto 1 (il conto vero).
**4 dicembre, 12:25 UTC, giro delle 12:17**: raccolta delle 12:18 (95 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di nuovo; GitHub verde; monitor e stato lanciati; battito della macchina alle 11:28 (ogni ora circa, normale).
**4 dicembre, 16:25 UTC, giro delle 16:17**: raccolta delle 16:18 (161 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di nuovo; GitHub verde; monitor e stato lanciati; battito della macchina alle 15:29.
**4 dicembre, 20:25 UTC, giro delle 20:17**: raccolta delle 20:18 (157 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di nuovo; GitHub verde; monitor e stato lanciati; battito della macchina alle 19:30.
**5 dicembre, 00:25 UTC, giro delle 00:17**: raccolta delle 00:18 (125 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di nuovo; GitHub verde; monitor e stato lanciati; battito della macchina alle 23:32.
**5 dicembre, notte**: idea del proprietario «modelli matematici, adjusting for volatility e for order flow»: il flusso degli ordini era già bocciato cinque volte; la volatilità a bersaglio su tutto G1 (prova 173) dice **no**: meno perdite (−27,8% contro −30,1%) ma meno guadagno (+42,2% contro +52,8% l'anno). **Capito**: G1 guadagna di più proprio quando il mercato è agitato; togliere esposizione in quei giorni toglie il guadagno.
**5 dicembre, 04:40 UTC, giro delle 04:17**: raccolta delle 04:18 (42 articoli nuovi, 25 fonti su 25). Fatti gravi: due «sì» (HYPE e NEAR su: Fidelity deposita le domande per i fondi quotati); voce 14: un «sì» (HYPE). Ribilancio della mezzanotte regolare (demo 35 ordini, 0 rifiutati, registro senza errori); dal 9 novembre demo +8,00%, paper G1 +7,53% (`0811`). Controlli in avanti: niente di nuovo.
**5 dicembre, mattino**: raccolta delle 06:13 (16 articoli nuovi, 25 fonti su 25); Hyperliquid e giudice aggiornati (36 giri); programma 5 con i dati fino al 3 dicembre: nessuna procedura a 400 trade (N-002 a 224); programma 6 con i dati fino al 3 dicembre. Niente da dire al proprietario.
**5 dicembre, 08:17-10:30 UTC, giro e blocco del progetto**: raccolta e controlli come sempre; lo scout non trova idee nuove (il «prezzo giusto del funding» è già la prova 19). Conto vero: il capitale minimo rifatto senza bloccare le chiusure, il file sotto il minimo che non vale, la quota del versamento con gli utili non realizzati, la fase del prelievo che aspetta con i redditi in errore; 3.152 test verdi, in revisione.
**5 dicembre, 12:17 UTC, giro**: raccolta (59 articoli nuovi, 24 fonti su 25; Hyperliquid 40 conti su 40, 600 conti delle liquidazioni); controlli in avanti: nessun annuncio di chiusura, nessuna moneta nuova su Coinbase; test di GitHub verdi (ultimi tre, compreso il commit del conto vero `07b6bff3`: C309, C310 e C314 corretti, APPROVE al settimo giro); battito alle 11:39; monitor e stato lanciati. Niente da dire al proprietario.
**5 dicembre, 16:17 UTC, giro**: raccolta (69 articoli nuovi, 23 fonti su 25; Hyperliquid 40 conti su 40, 600 conti delle liquidazioni); controlli in avanti: nessun annuncio di chiusura, nessuna moneta nuova su Coinbase; test di GitHub verdi (uno annullato perché superato dal commit dopo); battito alle 15:40; monitor e stato lanciati. Niente da dire al proprietario.
**5 dicembre, 20:17 UTC, giro**: raccolta (54 articoli nuovi, 25 fonti su 25; Hyperliquid 40 conti su 40, 600 conti delle liquidazioni); controlli in avanti: nessun annuncio di chiusura, nessuna moneta nuova su Coinbase; test di GitHub verdi; battito alle 19:43; monitor e stato lanciati. Niente da dire al proprietario.
**6 dicembre, 04:40 UTC, giro delle 04:17**: raccolta delle 04:17 (23 articoli nuovi, 24 fonti su 25). Fatti gravi: due «sì» (ARKM giù per l'attacco ad Arkham, BNB su per l'aggiornamento dell'8 dicembre); voce 14: nessun «sì». Ribilancio della mezzanotte regolare (demo 22 ordini, 0 rifiutati, nessun errore nuovo); dal 9 novembre demo +9,89%, paper G1 +8,64%; F5 nel paper 12.143,40 (`0813`). Test di GitHub rossi alle 02:58 per la cartella del capitale finale fuori dal mazzo: corretto. Controlli in avanti: niente di nuovo. Il giro delle 00:17 è stato interrotto dal proprietario a metà raccolta. Capito oggi: per il proprietario il capitale finale dal 2021 a 1.000 $ (G1 20.405,32, F5 27.304,64; al 300% 77.766,31 e 90.897,10, con gli stop).
**6 dicembre, mattino**: raccolta delle 06:16 (10 articoli nuovi, 24 fonti su 25); Hyperliquid e giudice aggiornati; programma 5 con i dati fino al 4 dicembre: nessuna procedura a 400 trade (N-002 a 227; la seconda tornata rifatta a parte dopo il limite di tempo); programma 6 con i dati fino al 4 dicembre (monete entrate: tutte monete). Prove del giorno: 174 (F5 al 300 e 400%: no), capitale finale al centesimo per il proprietario, 175 (la copia dei trader è solo ribasso: bocciata), 176 (le regole dei trader) in corso. Allarme del demo «filtri veri»: copia riletta, identica, si spegne al riavvio.
**6 dicembre, 08:17 UTC, giro**: raccolta (13 articoli nuovi, 23 fonti su 25); controlli in avanti: niente di nuovo; test di GitHub verdi; battito alle 07:48; monitor e stato lanciati. Scout: un'idea nuova, prova 177 (la folla di Polymarket, verso contrario), regole committate e in calcolo; sei scarti motivati nel LOG. Progetto del conto vero: chiusa con la documentazione di Binance la domanda sui redditi (C312: nessun limite all'intervallo, storico di 3 mesi).
**6 dicembre, 12:17 UTC, giro**: raccolta (55 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di nuovo; test di GitHub verdi (due annullati perché superati); battito alle 11:51; monitor e stato lanciati. Giornata: prove 176 (regole dei trader: no al cancello) e 177 (Polymarket: pochi dati) chiuse, 178 (leva che cambia nel tempo) in calcolo; la trading AI ferma dalle 05:42, Vercel di nuovo pubblica (715fc6fa).
**6 dicembre, 16:17 UTC, giro**: raccolta (64 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di nuovo; test di GitHub verdi; battito alle 15:53; monitor e stato lanciati. Prova 178 (leva che cambia nel tempo) chiusa: no.
**6 dicembre, 20:17 UTC, giro**: raccolta (60 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di nuovo; test di GitHub verdi; battito alle 19:55; monitor e stato lanciati.
**7 dicembre, 00:17 UTC, giro**: raccolta (36 articoli nuovi, 23 fonti su 25); controlli in avanti: niente di nuovo; test di GitHub verdi (gli ultimi due in corso); battito alle 23:57; monitor e stato lanciati. Decisione del proprietario: tutte le strategie al 300%; codice pronto (3.156 test passati), in revisione; poi l'ok al riavvio dopo le 01:15.
**7 dicembre, 04:40 UTC, giro delle 04:17**: raccolta delle 04:18 (37 articoli nuovi, 23 fonti su 25). Fatti gravi: tre «sì» (LINK, ZRO, ESP su); voce 14: un «sì» (XMR). Ribilancio della mezzanotte regolare (demo 32 ordini, 0 rifiutati, nessun errore nuovo); dal 9 novembre demo +10,51%, paper G1 +8,33%; F5 nel paper 12.306,71 (`0814`). Controlli in avanti: niente di nuovo; test di GitHub verdi; battito alle 03:59. Il 300% aspetta l'ok del proprietario al riavvio.
**7 dicembre, 05:03 UTC, riavvio** approvato dal proprietario («Ok riavvia»): il bot gira con 4ecc0e06 (300% e copia dei filtri), DRY_RUN vero, conto vero spento, nessun errore nuovo nel registro (`0815`, `0816`, `0817`). G1 al 300% dalla mezzanotte dell'8, F5 dal 14 dicembre.
**7 dicembre, mattino (lunedì)**: raccolta delle 06:14 (33 articoli, 23 fonti su 25); programma 5 (prima tornata: nessuna procedura a 400 trade; la seconda in corso); programma 6 con i dati fino al 5 dicembre (monete entrate: tutte monete); giudice delle balene: 130 conti giudicabili, 4 costanti (due proposti passati a caso per la leva estrema); prova in avanti delle notizie: la prima settimana si conta quando i dati arrivano al 6 dicembre; prova 170: raccolta dei pool senza errori; prova 168 a tavolino non rifatta oggi. Confronto settimanale (`gate2/reports/2026-12-07-G1.md`): demo meno paper +0,66 punti, paper meno ricerca −0,97; da capire il funding del demo più alto del paper dal 1° dicembre. Allocatore (`allocazione/reports/2026-12-07.md`): tieni; F5 al 300% sul conto vero non rispetta le regole scritte, consiglia il 200%.
**7 dicembre, 08:17 UTC, giro**: raccolta (40 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di nuovo; test di GitHub verdi; battito alle 08:01; monitor e stato lanciati. Scout orientato a strategie che guadagnino in giorni diversi da G1: prove 180 (prestito delle monete su OKX) e 181 (monete simili per il testo), regole committate e in calcolo. Progetto del conto vero: C320 corretto (aperture rifiutate per margine riprovate a mercato dopo l'ora), APPROVE; entra con il prossimo riavvio. Il proprietario: conto vero su F5 al 300%.
**7 dicembre, 12:17 UTC, giro**: raccolta (117 articoli nuovi, 25 fonti su 25; Hyperliquid 39 conti su 39, 600 conti delle liquidazioni); controlli in avanti: niente di nuovo; test di GitHub verdi (9bb32ce2); battito alle 12:04; monitor e stato lanciati. Prove 180 e 181 fermate dal limite d'uso fino alle 11:10 e dal riavvio del contenitore: riprese alle 12:07 (la 181 riscarica solo le descrizioni mancanti).
**7 dicembre, pomeriggio**: prova 180 (il prestito delle monete su OKX come segnale): **no**, A Sharpe 0,27 con 2 anni positivi su 5, il contrario −24% l'anno; non copia G1 (correlazione +0,04) ma mescolata a G1 la peggiora (1,62 contro 1,83). Prova 181: sei letture fissate prima del calcolo; lo scarico gratuito delle descrizioni da CoinGecko va avanti (circa 200 su 430, circa 9 ore).
**7 dicembre, 15:20 UTC**: prova 181 (le monete simili per il testo di CoinGecko): **no**, −8,2% l'anno, 2024-2026 negativi; il controllo a vicini casuali va peggio (−14,6%), quindi è il periodo più che il testo; correlazione con G1 −0,13 ma mescolata la peggiora (1,40 contro 1,97). Lo scarico gratuito è finito in meno di due ore (430 descrizioni). Capito oggi: due segnali mai usati (prestito delle monete, testo) non guadagnano da soli; avere una correlazione bassa con G1 non basta se il rendimento è nullo.
**7 dicembre, 16:17 UTC, giro**: raccolta (177 articoli nuovi, 25 fonti su 25; Hyperliquid 39 conti su 39, liquidazioni 598 conti su 600); controlli in avanti: niente di nuovo; test di GitHub verdi (eb3fe21f); battito alle 16:07; monitor e stato lanciati. Nessuna prova in calcolo.
**7 dicembre, 20:17 UTC, giro**: raccolta (163 articoli nuovi, 25 fonti su 25; Hyperliquid 39 conti su 39, liquidazioni 600 su 600); controlli in avanti: niente di nuovo; test di GitHub verdi (bf86cc52); monitor e stato lanciati.
**8 dicembre, 00:17 UTC, giro**: raccolta (107 articoli nuovi, 25 fonti su 25; Hyperliquid 39 conti su 39, liquidazioni 600 su 600); controlli in avanti: niente di nuovo; test di GitHub verdi (f1a00914); monitor e stato lanciati. Il ribilancio di G1 al 300% si controlla nel giro delle 04:17.
**8 dicembre, 00:40 UTC**: il proprietario chiede se si prova davvero di tutto, per esempio combinazioni di indicatori con configurazioni diverse per ogni moneta. Già fatto: 20 campagne per moneta in ottobre (1.048 varianti, un solo candidato, BTC, perso sui dati mai visti: −0,007 R), prove 1, 3, 46, 108, 149, 171 (tutte no). Mai fatto: scegliere di nuovo ogni mese la combinazione migliore di ogni moneta. Regole scritte (prova 182, idea 178) e strategy-researcher lanciato.
**8 dicembre, 01:40 UTC**: il proprietario: le idee di profitto non arrivano dalla sessione, solo dalle sue domande. Vero: le idee della sessione erano scelte per novità (probabilità scritta nelle regole: 3-5%), non per profitto atteso. Cambiato il giro delle 08:17: ogni giorno la leva con il guadagno atteso più alto da `docs/leve_di_profitto.md`, fatta partire e scritta al proprietario. Scoperto: `research/data` perso col cambio di contenitore; ricostruzione in corso. Prova 182: nove letture fissate prima del calcolo (70c00f9), ferma finché i dati non ci sono.
**8 dicembre, 04:17 UTC, giro**: raccolta (47 articoli nuovi, 25 fonti su 25). Primo ribilancio di G1 al 300%: 51 ordini, 0 rifiutati, 48 a limite; esposizione lorda paper 300,0%, demo 283,2% (5 monete che il demo non ha); scarto 1,9% (`0818`, `0819`). Dal 9 novembre demo +9,08%, paper +5,83%. Fatti gravi: cinque «sì» (STRK, HYPE, NEAR su; IOTA, APE giù); voce 14: un «sì» (HYPE). Controlli in avanti: niente di nuovo; test di GitHub verdi; battito alle 04:14. Dati della ricerca: giornalieri, funding e pannello ricostruiti (685 contratti); candele a 1 ora riprese dopo il riavvio del contenitore. Conto vero: corretti C324-C326 con tre test (C327), in revisione. Capito oggi: la parte della sessione per il conto vero è più corta di quanto scritto nella lista delle leve (il problema del prelievo era già chiuso).
**8 dicembre, 05:20 UTC**: prova 182 (idea del proprietario: la combinazione di indicatori migliore di ogni moneta scelta di nuovo ogni mese, 84 combinazioni, 30 monete): **no**, A −10,7% l'anno (Sharpe −0,64), B −9,6%; una combinazione scelta a caso fa lo stesso (−10,1% e −11,2%). Capito oggi: anche adattando gli indicatori a ogni moneta mese per mese, quello che ha funzionato su una moneta non continua il mese dopo (la scelta cambia nel 47-62% dei mesi); è la conferma più forte che gli indicatori sul prezzo, dopo i costi, non danno un vantaggio. Errore mio nelle regole: i totali del catalogo erano sbagliati (84 combinazioni, non 72), corretti in una nota dopo il calcolo; la lista non è cambiata.
**8 dicembre, 08:17 UTC, giro**: raccolta (26 articoli nuovi, 24 fonti su 25); controlli in avanti: niente di nuovo; test di GitHub verdi; battito alle 08:16; monitor e stato lanciati. Proposta di profitto (la prima del giro nuovo): leva 1 avanti (revisione di F5 al 300% a 1.000 USDT lanciata), leva 2 partita (prova 183, stop guardato a fine settimana; regole a07dc9e). Programma 5 e 6 del mattino ancora in scarico (dati ricostruiti da zero).
**8 dicembre, 09:00 UTC**: prova 183 (lo stop di F5 al 300% guardato a fine settimana, leva 2): **no**. A +109,9% l'anno contro +106,3% del riferimento, ma il vantaggio viene quasi tutto da agosto 2026: tolto quell'episodio lo stop di oggi fa meglio (+8673% contro +7841%); l'emergenza a −50% non scatta mai. Capito oggi: lo stop guardato ora per ora costa poco sul passato e protegge di più (garanzia oltre il 100% per 9 ore invece di 53): resta com'è. I dati a 1 ora ricostruiti hanno più buchi di prima (backlog P38).
**8 dicembre, mattino (10:05 UTC)**: raccolta delle 06:13 (29 articoli, 25 fonti su 25); programma 5 rifatto sui minuti riscaricati (seconda tornata N-001 207, N-002 288, N-003 170 su 400; M-001c 637 contro 689 di ieri: meno trade sui dati nuovi, da capire); programma 6 con i dati fino al 6 dicembre (monete entrate: tutte monete); copia dei trader di Hyperliquid: balene +91% in 752 ore, migliori del mese +39% (in gran parte la posizione venduta in un mercato che scende). Revisione di F5 al 300% per il conto vero: PASS tecnico dei numeri, quattro decisioni per il proprietario (`docs/da_fare_proprietario.md`).
**10 dicembre, 20:17 UTC, giro (dopo una pausa)**: la sessione è rimasta ferma dall'8 dicembre alle 12 al 10 dicembre alle 20 (il processo ripartiva di continuo): saltati 13 giri delle 4 ore, i fogli dei fatti gravi e della voce 14 del 9 e del 10 dicembre (non si rifanno: vanno scritti prima dei prezzi), le proposte di profitto del 9 e del 10 e i mattini del 9 e del 10 (rifatti ora). Raccolta: 645 articoli da 25 fonti, 12 fonti piene (articoli persi nella pausa). Il bot ha girato regolare: ribilanci del 9 e del 10 senza rifiuti, nessun errore nuovo; demo 1.080,24 (+8,02%), dal 9 novembre demo +8,55% e paper G1 +4,91%; esposizione lorda paper 300%, demo 264% (23 variazioni sotto il minimo e 5 monete che il demo non ha) (`0820`, `0821`). Controlli in avanti: niente di nuovo; test di GitHub verdi.
**11 dicembre, 00:17 UTC, giro**: raccolta (88 articoli nuovi, 25 fonti su 25); controlli in avanti: niente di nuovo; test di GitHub verdi; battito alle 23:48; monitor e stato lanciati.
**11 dicembre, 04:17 UTC, giro**: raccolta (42 articoli, 25 fonti su 25). Fatti gravi: nessun «sì»; voce 14: un «sì» (VVV). Ribilancio della mezzanotte regolare (9 ordini, 0 rifiutati); 41 variazioni sotto il minimo (10% del conto). Dal 9 novembre demo +7,23%, paper +4,20%. **Scoperto: il bot è ripartito da solo il 10 dicembre alle 06:16 UTC** con il codice del branch (dentro le correzioni approvate C320 e C324-C326), senza richieste nostre: backlog P39.
**11 dicembre, 05:00 UTC**: il proprietario: «io ti ho solo chiesto di pensare anche fuori dagli schemi, non SOLO»; le idee devono venire anche da studi, libri, forum o inventate. Tolto il divieto delle idee da manuale del 21 novembre (lettura sbagliata della sessione), scritte le fonti nuove nelle istruzioni dello scout, in CLAUDE.md e nelle decisioni; le idee in ordine di guadagno atteso. Lanciato subito lo scout con le istruzioni nuove.
**11 dicembre, mattino**: prova 184 (tendenza a più orizzonti, primo giro con le idee da ogni fonte e con il periodo chiuso): **no** sul periodo di sviluppo (A Sharpe 0,41, B 0,18); era già la prova 2A del programma 6, sfuggita al controllo dello scout (il registro la chiama «Tendenza pubblicata»: lo scout deve cercare anche per autore e per studio). Periodo chiuso non toccato.
**11 dicembre, giornata**: prova 186 (F5 per funding diviso il rischio): **no**, sul periodo di sviluppo A Sharpe 1,42 e B 1,59 contro 2,10 di F5. Scritte le **regole comuni a tutte le aree** (`REGOLE_COMUNI.md`): chi decide, confini fra le aree, sicurezza, metodo delle prove con il periodo chiuso, agenti, macchina Hetzner, dashboard, routine, modo di rispondere; le regole comuni le cambia solo la sessione custode (crypto) su richiesta del proprietario, con il blocco nel codice (`.claude/hooks/aree.py`, test).
**11 dicembre, 05:53 UTC**: su richiesta del proprietario aperta la **sessione nuova «trading stock»** (session_01RPSK4keznHE6u8s4iPvDBg) con le istruzioni per partire: leggere le regole comuni, registrarsi come «stock», prendere le tre routine del demo azioni (ricrearle legate a sé e spegnere le vecchie senza lasciarne due accese), allinearsi alle regole comuni (periodo chiuso, esame, agenti, lista delle leve di profitto, proposta quotidiana), poi la ricerca. La vecchia sessione delle azioni la cancella il proprietario dopo il passaggio delle routine.
**11 dicembre, 06:30 UTC**: su richiesta del proprietario («voglio che cancelli tutto [...] quel canale deve ripartire da zero proprio») **tolto dal branch tutto il lavoro delle azioni**: la cartella `stock/` (931 file), i cinque lavori `azioni_*.yml`, la scheda delle azioni in dashboard (resta una pagina vuota «si riparte da zero», così la dashboard si costruisce); spente tutte le routine delle azioni (le tre vecchie e le quattro della sessione nuova), fermata e archiviata la sessione nuova delle azioni. Per scrivere nelle cartelle delle azioni la mappa delle aree è stata sospesa per i soli minuti della pulizia e rimessa com'era. Restano al proprietario: i dati su Firebase sotto `/azioni`, il conto demo Alpaca, la sessione vecchia; la storia di git resta (non si riscrive).
**11 dicembre, 07:00 UTC**: su richiesta del proprietario, la storia vecchia delle azioni non si riapre: blocco nel codice per l'area azioni (`storia_chiusa_prima_del` in `AREE.json`, `.claude/hooks/aree.py` anche su WebFetch, test) e il primo messaggio della sessione nuova pronto in `docs/avvio_sessioni/azioni.md` (niente del lavoro vecchio). La sessione nuova si apre quando il proprietario ha pulito Firebase, Alpaca e la macchina.
**11 dicembre, 07:20 UTC**: su richiesta del proprietario («nella dashboard vedo ancora trader AI, per favore pulisci anche quello da tutto») **tolto del tutto il trading AI**: la cartella `trader_ai/` (79 file), la sua scheda in dashboard e nella lista delle aree, l'area in `AREE.json` (e le sessioni vecchie delle azioni dalla mappa). Nessuna routine sua era accesa. Restano al proprietario: i servizi sulla macchina, il conto demo di Binance del trading AI e le sue chiavi.
**11 dicembre, 07:00 UTC**: il proprietario ha pulito Firebase, il conto demo Alpaca, i segreti e il token di GitHub e la macchina (azioni e trading AI). **Aperta la sessione nuova «trading stock»** (session_01RPSK4moBBmrFiANN18oZ7F) con il primo messaggio completo (`docs/avvio_sessioni/azioni.md`: modo di rispondere, niente lavoro vecchio, regole comuni, la macchina come primo progetto, dashboard, routine). Lanciata la revisione del canale della macchina per aree (la patch in `reviews/in_attesa/`).
- **11 dic 2026, giro delle 08:17**: raccolta (23 fonti su 25, 29 articoli, 39 conti di Hyperliquid), controlli in avanti (nessuna chiusura, nessuna moneta nuova), test di GitHub verdi (9ab8d9a), battito 07:52. Proposta di profitto: leva 3 partita (interesse sulla garanzia con BFUSD, circa 75 USDT l'anno su 1.000 al 7,66% se il tasso regge; serve il conto vero acceso), condizioni lette e scritte in `docs/leve_di_profitto.md`. Canale della macchina per aree acceso (APPROVE al terzo giro).
- **11 dic 2026, giro delle 12:17**: raccolta (25 fonti su 25, 107 articoli), controlli in avanti (nessuna chiusura, nessuna moneta nuova), test di GitHub verdi (62be241), battito 11:55, monitor e stato lanciati.
- **11 dic 2026, giro delle 16:17**: raccolta (25 fonti su 25, 158 articoli), controlli in avanti (nessuna chiusura, nessuna moneta nuova), test di GitHub verdi (6485499), battito 15:57, monitor e stato lanciati.
- **11 dic 2026, giro delle 20:17**: raccolta (25 fonti su 25, 135 articoli), controlli in avanti (nessuna chiusura, nessuna moneta nuova), test di GitHub verdi (996db5f), battito 19:59, monitor e stato lanciati.
- **12 dic 2026, giro delle 00:17**: raccolta (25 fonti su 25, 64 articoli), controlli in avanti (nessuna chiusura, nessuna moneta nuova), test di GitHub verdi (1247959), battito 00:00, monitor e stato lanciati.
- **12 dic 2026, 04:10 UTC**: il proprietario ha creato una chiave nuova di Firebase per il servizio delle azioni; il bot scrive su Firebase senza errori (`ops/results/0825`). Decisioni: conto vero al 300%, ripartenza da sola il lunedì dopo uno stop, prova 187 (tetto per moneta al 40%) lanciata.
- **12 dic 2026, mattino**: prova 187 (tetto per moneta di F5 al 300%): **no**. Sul periodo di sviluppo il tetto agisce in 3 settimane su 208, non toglie stop (2 come senza) né discesa, costa circa 1 punto l'anno; dentro la settimana una moneta sale comunque al 63%. Capito: gli stop di F5 al 300% vengono da tutto il paniere, non da una moneta; con la ripartenza del lunedì dopo, sullo sviluppo lo stop scatta entro un anno nel 33,8% delle partenze.
- **12 dic 2026, giro delle 04:17**: raccolta (25 fonti su 25, 37 articoli); fatti gravi: un sì (ATOM su, taglio delle emissioni); voce 14: nessun sì; ribilancio della mezzanotte regolare (11 ordini a limite, 0 rifiutati, nessun errore; dal 9 novembre demo +9,66%, paper G1 +5,78%; F5 nel paper 12.416); controlli in avanti: niente di nuovo; battito 04:02; monitor e stato lanciati.
- **12 dic 2026, mattino (06:13)**: raccolta (25 fonti su 25); programma 5 (dati fino al 10 dicembre: seconda tornata N-001 237, N-002 298, N-003 188 su 400; le prime tre già bocciate); programma 6 aggiornato (monete entrate: tutte monete); copia dei trader di Hyperliquid: balene +85,8% in 848 ore, migliori del mese +45,9% (misura in avanti, mercato in forte calo).
- **12 dic 2026, giro delle 08:17**: raccolta (24 fonti su 25, 15 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (d4f177e); battito 08:05; monitor e stato lanciati. Proposta di profitto: leva 6 partita (prova 188, F5 in sette parti); scout del mattino al lavoro.
- **12 dic 2026, mattina**: prova 189 (il rischio al ribasso fra le monete, idea dello scout delle 08:17): **no** (A −5,3% l'anno, B +0,1%; esame 0,00). Capito: il premio per il rischio di crollo delle azioni non c'è fra le monete nel 2021-2024.
- **12 dic 2026, mattina**: prova 188 (F5 al 300% in sette parti, leva 6): **no**. Stop pari (2), rischio di stop entro un anno 34% → 28%, ma guadagno +129% → +100% l'anno sullo sviluppo. Capito: le decisioni del lunedì di F5 rendono più di quelle degli altri giorni (da capire perché: domanda aperta).
- **12 dic 2026, giro delle 12:17**: raccolta (24 fonti su 25, 49 articoli), controlli in avanti (niente di nuovo), test di GitHub verdi (886bba3), battito 12:08, monitor e stato lanciati.
- **12 dic 2026, 13:00 UTC**: scritte e lanciate le misure dei fatti gravi e della voce 14 con la regola nuova (si promuovono prima del numero fisso). Fatti gravi: 19 casi con i 7 giorni completi, +1,82% a caso, t 0,51 (soglia di oggi 2,57): in corso. Voce 14: 9 mattine, 11 «sì», −0,45 punti, t −0,63 (soglia 2,46): in corso.
- **12 dic 2026, pomeriggio**: prova 191 (la stagionalità oraria di Bitcoin ed Ether, Padyšák e Vojtko 2022): **no**. Il vantaggio delle 21-22 UTC c'è nel lordo (+0,06-0,08% al giorno) ma le spese di due ordini al giorno lo mangiano; un'ora di ritardo lo toglie tutto. Prova 190 (momento residuo): fermata al cancello 0, è il momento grezzo.
- **12 dic 2026, pomeriggio**: prova 192 (inversione di una settimana condizionata al volume): **no** (A −10,4% l'anno, B −24,8%). Tre prove insieme oggi pomeriggio (190-192): tutte no; la 193 in calcolo, lo scout scrive altre regole.
- **12 dic 2026, pomeriggio**: prove 193-200 chiuse: 193 (basis momentum), 197 (F5 con il funding che dura) fermate al cancello 0; 194 (illiquidità), 195 (ritardo di prezzo), 196 (volatilità propria, +9-11% l'anno ma anni negativi): no; 199 (annunci a pronti) e 200 (chiusure dei perpetui): inconcludenti, troppi pochi casi nello sviluppo. In giornata 17 prove, nessuna passa. Capito: i fattori delle azioni (rischio di crollo, illiquidità, ritardo, volatilità propria) fra le monete non pagano dopo le spese, e gli eventi hanno troppi pochi casi prima del 2025.
- **12 dic 2026, giro delle 16:17**: raccolta (24 fonti su 25, 55 articoli), controlli in avanti (niente di nuovo), test di GitHub verdi (26ea19a, anche il commit della ripartenza da sola), battito 16:12, monitor e stato lanciati.
- **12 dic 2026, sera**: prove 201 (funding nelle 2 ore del regolamento), 202 (ore piene contro fine settimana), 203 (giorno della settimana, fermata dalle spese): tutte no. In giornata 21 prove (183-203), nessuna passa. Capito: anche la struttura oraria dei perpetui (regolamenti, sessioni) non dà un vantaggio che regga alle spese.
- **12 dic 2026, sera**: richiesta del proprietario (F5 rende poco quando il mercato sale): prove 204-207. Tre miscele di F5 con una parte lunga sul mercato sono promettenti sullo sviluppo: 204 A (80% F5 + 20% tendenza in acquisto, Sharpe 2,24, discesa −17,9%), 205 A e B (80% F5 + 20% Bitcoin, sempre o sopra la media dei 100 giorni: Sharpe 2,25 e 2,29, discesa −16,4%), 207 A e B (75% F5 + 25% monete forti: Sharpe 2,24 e 2,29, discesa −13,9%); F5 da sola 2,10 e −26,7%. La 206 (F5 senza lato venduto nei rialzi) no. Capito: F5 è corta sul mercato (correlazione −0,18 con Bitcoin), quindi una piccola parte lunga la bilancia; il guadagno sta nei pesi bassi (al 35-40% si perde). Revisori al lavoro su 204 e 205.
- **12 dic 2026, giro delle 20:17**: raccolta (24 fonti su 25, 49 articoli), controlli in avanti (niente di nuovo), test di GitHub verdi (1dfe446), battito 20:14, monitor e stato lanciati. Periodo chiuso aperto per la prova 205 (decisione del proprietario); scout delle 20:17 sulle strategie per i rialzi con un motivo proprio.
- **12 dic 2026, sera**: prova 205 sul periodo chiuso (aperto per decisione del proprietario): **bocciata**. Nel 2025-2026 F5 da sola fa +66,8% l'anno, Sharpe 2,13, discesa −17,3%; con il 20% di Bitcoin +41-48%, Sharpe 1,67-1,92. Capito: F5 regge anche sul periodo mai visto (2,13 contro 2,10 dello sviluppo); la quota di Bitcoin aiutava solo negli anni di grande rialzo.
- **12 dic 2026, notte**: prove 208-210 (strategie per i rialzi con la condizione «a mercato fermo»): tutte no. Capito: tutte le strategie che guadagnano nei rialzi provate oggi (204-210) guadagnano solo perché il mercato sale; tolto il rendimento di Bitcoin, nessuna ha un guadagno suo (t sotto 1). Nel 2025-2026 F5 da sola ha fatto meglio di ogni miscela (prova 205 sul periodo chiuso).
- **12 dic 2026, notte**: prova 211 (il funding incassato su Bitcoin ed Ether coperto a pronti, idea 40 riaperta): **no per la condizione scritta** (correlazione con Bitcoin 0,29; in miscela non aiuta nei rialzi), ma il carry da solo passa l'esame: +10,1% l'anno sul capitale, 2021 +26%, discesa −0,5%, t 4,68. Capito: è l'unica cosa trovata oggi che guadagna di più negli anni di rialzo senza scommettere sul prezzo; piccola rispetto a F5.
- **13 dic 2026, giro delle 00:17**: raccolta (24 fonti su 25, 30 articoli), controlli in avanti (niente di nuovo), test di GitHub verdi (82b5c58), battito 00:17, monitor e stato lanciati.
- **13 dic 2026, giro delle 04:17**: raccolta (24 fonti su 25, 24 articoli); fatti gravi: due sì (CFX giù per il blocco dei depositi su Upbit e Bithumb, BABY giù per il calo del 92% dei depositi); voce 14: un sì (HYPE); le due misure in corso (fatti gravi 19 casi completi, t 0,51; voce 14 9 mattine); ribilancio della mezzanotte regolare (17 ordini, 0 rifiutati; dal 9 novembre demo +6,37%, paper G1 +2,82%; il 12 dicembre −2,7% tutti e due); controlli in avanti, test e battito ok.

### 13 dicembre 2026, mattina: cosa abbiamo capito
* **Il peso di ogni moneta dentro F5 non si migliora**, né con una regola fissa (prova 212: più peso al segnale forte, Sharpe 1,75 e 1,80
  contro 2,10) né imparato dai dati in avanti a finestra (prova 213, richiesta del proprietario: 501 combinazioni scelte ogni lunedì 1,80,
  modello ad alberi su 15 ingredienti 1,50; la scelta fra centinaia di combinazioni sta al 37° percentile delle scelte a caso). Fonti:
  `research/programma7/RISULTATI_DUECENTODODICESIMA.md`, `RISULTATI_DUECENTOTREDICESIMA.md`. Quello che si è capito: i pesi semplici di
  F5 (inverso della volatilità) sono già vicini al meglio che i dati del 2021-2024 sanno dire; il guadagno di F5 sta nella scelta delle
  monete, non nella misura.
* **Il carry di Bitcoin ed Ether (prova 211 A)**: la revisione ha trovato il margine non simulato (come scritta, liquidata a febbraio
  2021); dal 2022 circa +5% l'anno; il proprietario: «lasciala stare» (`audits/reports/2026-12-13-PROVA_211_CARRY.md`).
* **Le aree**: `git restore` senza sorgente permesso su ogni file; gli agenti scrivono nell'area che li chiama (la sessione delle azioni
  era bloccata da tre file di `audits/` scritti dal suo revisore).
* Dashboard: colonna «Le posizioni, del giorno (stima)». In calcolo: prove 214 (momento dei fattori), 215 (solo acquisto imparato), 216
  (parametri di F5 scelti in avanti).
* **Più tardi, prove 214-216 (scout del mattino)**: tutte no. 214, il momento dei fattori fra monete: in perdita (A −2,5%, B −54%; C
  solo mercato con leva). 215, un modello che impara a scegliere le monete da comprare: come il paniere di tutte (−52% contro −60%, Sharpe
  0,01). 216, le impostazioni di F5 scelte ogni lunedì fra 135 combinazioni: peggio di F5 (Sharpe 1,64 e 1,71 contro 2,10), e F5 è la
  migliore delle 135 anche da sola. Capito oggi: cinque modi di rendere F5 o la scelta delle monete «più intelligente» con i dati di ogni
  moneta (212, 213, 214, 215, 216) non battono F5; i modelli che imparano non trovano niente oltre il funding e il mercato.
* **13 dicembre, giro delle 08:17**: raccolta 24 fonti su 25 (20 articoli); controlli in avanti: nessuna chiusura annunciata, nessuna moneta nuova su Coinbase; test su GitHub rossi da 5ffcddc per due `stock/ricerca/prova_0XX/test_motore.py` con lo stesso nome (pytest esce con 2 come argparse): corretto il nostro test della lista bianca (d742cae); battito della macchina 07:20; monitor e stato lanciati; leva 5: scout partito su informazioni diverse dal prezzo e dal funding.
* **13 dicembre, dopo il giro delle 08:17: prove 217-219 (scout, informazioni diverse dal prezzo)**: tutte no. 217, gli aggiornamenti di
  rete annunciati da Binance (182 eventi): −0,41% a evento contro il Bitcoin, come ore a caso. 218, la crescita dei contratti aperti fra le
  monete: −16% / −50% / −46% contro F5 +241% (155 settimane). 219, Bitcoin ed Ether solo con borsa americana, dollaro o liquidità della Fed
  favorevoli: meglio della tenuta (+177/+228/+207% contro +142%) ma solo per essere stati fuori nel 2022; non batte gli interruttori a
  caso. Capito oggi: dieci prove in un giorno (210-219), nessuna aggiunge qualcosa a F5; neanche i dati nuovi (annunci, contratti aperti,
  mercati tradizionali) scelgono le monete o i momenti meglio del caso. Strumenti nuovi: le skill del day trading sulle azioni americane
  (`.claude/skills/trader-*`, richiesta del proprietario), il caricatore delle serie della Fed (`research/programma7/dati_fred.py`).
* **13 dicembre, giro delle 12:17**: raccolta 24 fonti su 25 (44 articoli); controlli in avanti: nessuna chiusura annunciata, nessuna moneta nuova su Coinbase; test su GitHub verdi; battito della macchina 11:21; monitor e stato lanciati.
* **13 dicembre, giro delle 16:17**: raccolta 24 fonti su 25 (50 articoli); controlli in avanti: nessuna chiusura annunciata, nessuna moneta nuova su Coinbase; test su GitHub verdi; battito della macchina 15:24; monitor e stato lanciati.
* **13 dicembre, giro delle 20:17**: raccolta 25 fonti su 25; controlli in avanti: nessuna chiusura annunciata, nessuna moneta nuova su Coinbase; test su GitHub verdi; battito della macchina 19:26; monitor e stato lanciati; scout della sera partito.
* **13 dicembre, sera: prove 220-222 (scout delle 20:17)**: 221, il rimbalzo di gennaio dopo le vendite per le tasse: no (2 anni su 4);
  222, l'illusione del prezzo basso: no (−36% / −36% / −23% contro F5 +242% sul 2022-2024); 220, la calamita delle liquidazioni di
  Hyperliquid: regole scritte, si misura dal 1° marzo 2027 sui dati raccolti dal 30 novembre. Lo scout scrive che le idee con un perché forte
  sui dati che abbiamo sono quasi finite: la leva vera resta F5 e le misure in avanti che aspettano dati (backlog P42). Capito oggi, in tutto:
  quindici prove (208-222), nessuna aggiunge a F5.
* **14 dicembre, giro delle 00:17**: raccolta 25 fonti su 25 (35 articoli); controlli in avanti: nessuna chiusura annunciata, nessuna moneta nuova su Coinbase; test su GitHub verdi; battito della macchina 23:28; monitor e stato lanciati.
- **14 dic 2026, giro delle 04:17**: raccolta (25 fonti su 25, 34 articoli); fatti gravi: un sì (BTW giù, il fondatore accusato da ZachXBT); voce 14: nessun sì; misure in corso (fatti gravi 21 casi completi, t 0,54; voce 14 21 mattine, t −1,07); ribilancio della mezzanotte regolare (43 ordini, 0 rifiutati; dal 9 novembre demo +10,00%, paper G1 +6,44%; F5 al 300% dal primo lunedì); il bot è ripartito il 13 dicembre alle 06:27 UTC con il codice 27c2dcc (non da questa sessione); controlli in avanti, test e battito ok.
**14 dicembre, mattino (lunedì)**: raccolta delle 06:13 (24 fonti su 25); programma 5 (nessuna procedura passa; seconda tornata 249/298/192
trade su 400); programma 6 con i dati fino al 12 dicembre (monete entrate: tutte monete); notizie in avanti: la seconda settimana si conta con
i dati fino al 13; copia di Hyperliquid dal 2 novembre migliori +45,7%, a esposizione uguale +38,7%, balene +87,4% (dal 5). Settimana 7-14
dicembre (`ops/results/0814`, `0830`): F5 +1,99%, G1 −1,75%, G11 −2,48%, G1N −1,66%, eventi +0,19%, demo −0,46%. Confronto settimanale
(`gate2/reports/2026-12-14-G1.md`): nessun verdetto; Alti nuovi o confermati: funding del demo 2-3 volte quello vero (A21), monete mancanti
sul demo 22% (A24), ordini a limite del paper più cari del tutto a mercato (A19: F5 oggi 29,76 contro 18,18 USD), F5 senza controllo di
parità con la ricerca (A25: il 7 dicembre 29 lunghi contro 28). Allocatore (`allocazione/reports/2026-12-14.md`): tieni; prima di accendere
il conto vero sei passi, fra cui la parità di F5 e le spese a limite.
* **14 dicembre, giro delle 08:17**: raccolta; controlli in avanti: niente di nuovo; test su GitHub verdi; battito 07:32; monitor e stato lanciati; analisi di F5 e G1 del 13 dicembre (`research/programma7/misure_g1/f5_g1_13dic.md`): sui prezzi F5 −0,84 punti, G1 −0,42; la differenza viene da ICNT ed EVAA che solo G1 aveva; scout partito.
* **14 dicembre, giro delle 12:17**: raccolta 25 fonti su 25 (116 articoli); controlli in avanti: niente di nuovo; test su GitHub verdi; battito 11:35; monitor e stato lanciati.
* **14 dicembre, giro delle 16:17**: raccolta 25 fonti su 25 (201 articoli, molti più del solito); controlli in avanti: niente di nuovo; test su GitHub verdi; battito 15:37; monitor e stato lanciati.
* **14 dicembre, giro delle 20:17**: raccolta (139 articoli nuovi da 25 fonti su 25); controlli in avanti: niente di nuovo; test su GitHub verdi; battito 19:40; monitor e stato lanciati; scout della sera: nessuna idea con un perché forte (`research/programma7/bozze/idee_2026-12-14_giro2017.md`).
* **15 dicembre, giro delle 00:17**: raccolta 25 fonti su 25 (132 articoli); controlli in avanti: niente di nuovo; test su GitHub verdi; battito 23:43; monitor e stato lanciati.
- **15 dic 2026, giro delle 04:17**: raccolta (24 fonti su 25, 35 articoli; 682 nelle 24 ore, giornata piena di notizie); fatti gravi: tre sì (BNB su per la quotazione su Upbit, ZEC su per l'aggiornamento del 17, MOG giù per la rimozione da Coinbase); voce 14: nessun sì; misure in corso (fatti gravi 23 casi completi, t 0,52); ribilancio della mezzanotte regolare (21 ordini, 0 rifiutati; dal 9 novembre demo +7,32%, paper G1 +5,06%; in un giorno demo −2,4%, F5 −1,9%); controlli in avanti, test e battito ok.
* **15 dicembre, mattina: F5 neutra al 300% sul periodo chiuso** (prova 223, aperto per decisione del proprietario dopo la revisione):
  sul 2021-2024 sembrava meglio di F5 al 300% (0 stop contro 2), ma la revisione ha mostrato che il guadagno in più veniva solo dagli stop
  evitati, con «0 stop» sul filo; sul 2025-2026 (99 settimane, conto da capo) F5 neutra +162% contro F5 al 300% +209%, discesa −40,3% contro
  −38,9%, uno stop ciascuno. Capito: la neutralità al mercato non protegge F5 al 300% negli anni nuovi; il conto vero resta su F5.
**15 dicembre, mattino**: raccolta delle 06:13 (24 fonti su 25); programma 5 (nessuna procedura passa; seconda tornata 254/299/197 trade su 400); programma 6 con i dati nuovi (monete entrate: tutte monete); copia di Hyperliquid aggiornata.
* **15 dicembre, mattina: 207 A accanto a G1 sul periodo chiuso** (aperto per decisione del proprietario dopo la revisione): sul 2025-2026
  G1 da sola +144%, G1 + 20% di monete forti +105% (discesa −14% contro −18%), 207 A da sola −18%. Capito: nel 2025-2026 nessuna compagna
  provata migliora G1 o F5 sul rendimento; tolgono qualche punto di discesa e molti punti di guadagno.
* **15 dicembre, giro delle 08:17**: raccolta (26 articoli nuovi da 25 fonti su 25); controlli in avanti: niente di nuovo; test su GitHub verdi; battito 07:49; monitor e stato lanciati; scout sulle prove per i dati di Coinalyze ed Etherscan; leva 1 (il codice del conto vero per gennaio) ripartita.
* **15 dicembre, giro delle 12:17**: raccolta (106 articoli nuovi da 25 fonti su 25); controlli in avanti: niente di nuovo; test su GitHub controllati; ultimo giro: 2026-12-15 10:51 UTC; monitor e stato lanciati.
* Annuncio di Binance del 15 dicembre alle 11:14: chiusura e liquidazione d'ufficio di PNUTUSDT (16 dicembre 11:30) e di LYNUSDT e GUAUSDT (17 dicembre 09:00); nessuna delle tre è nelle posizioni di G1 (stato del 15 dicembre) né in F5 della ricerca del 14 dicembre.
* **15 dicembre, giro delle 16:17**: raccolta (167 articoli nuovi da 25 fonti su 25); controlli in avanti: già scritto l'annuncio delle 11:14 (PNUT, LYN, GUA, non in portafoglio); test su GitHub controllati; ultimo giro: 2026-12-15 15:55 UTC; monitor e stato lanciati.
* **15 dicembre, giro delle 20:17**: raccolta (131 articoli nuovi da 24 fonti su 25); controlli in avanti: niente di nuovo dopo l'annuncio delle 11:14; test su GitHub controllati; ultimo giro: 2026-12-15 19:58 UTC; monitor e stato lanciati; scout sulla vendita di opzioni (dati veri, piattaforme dalla Svizzera, regole).
* **16 dicembre, giro delle 00:17**: raccolta (86 articoli nuovi da 25 fonti su 25); controlli in avanti: niente di nuovo; test su GitHub controllati; ultimo giro: 2026-12-15 23:59 UTC; monitor e stato lanciati.
* **16 dicembre, giro delle 04:17**: stato e registro della macchina chiesti (`ops/results/0835`, `0836`); raccolta (53 articoli da 25 fonti su 25); fatti gravi: LINK «sì su» (la Borsa di New York usa Chainlink per i dati delle azioni), BNB e ZEC non ricontati; voce 14: HYPE «sì» (Bitwise chiede un prodotto quotato in Italia), ZRO no; misure: fatti gravi media a 7 giorni −0,39% (t −0,13, in corso), voce 14 differenza −0,52 punti (t −0,75, in corso); nota della voce 8 in `MIGLIORARE_G1.md` (demo +8,22% contro paper +5,16% dal 9 novembre; un errore di collegamento col demo il 15 alle 16:46-16:52, passato da solo); controlli in avanti: niente di nuovo dopo l'annuncio delle 11:14; test su GitHub: l'ultimo finito verde (00:23); ultimo giro della macchina: 04:01 UTC; monitor e stato lanciati. Capito oggi: niente di nuovo.
* **16 dicembre, mattina (richieste del proprietario)**: il revisore dice con lo stesso peso cosa regge e cosa no; tre prove sul «mettere insieme» le strategie, tutte no: 228 (ogni lunedì la migliore delle settimane prima), 229 (il selettore ogni giorno fra G1, G11, G1 neutra e F5, anche sul periodo chiuso aperto per sua richiesta: al meglio +133,6% contro F5 +160,9%), 230 (il gestore di 267 strategie: al meglio Sharpe 0,99 contro F5 1,77). Capito oggi: il mercato del giorno o della settimana non dice quale strategia guadagnerà dopo, e i cambi costano; le quattro in corso tenute insieme a quote fisse sono invece più regolari di F5 sola in tutti e due i periodi (Sharpe 2,11 contro 2,03 nel 2021-2024, 2,20 contro 1,93 nel 2025-2026; discesa −20,0% contro −21,0%) con un guadagno di poco più basso (+157% contro +161%). Trovato anche un file vecchio di F5 usato come confronto in 224, 228 e 230 (voce P44 del backlog; gli esiti non cambiano).
* **16 dicembre, giro delle 08:17**: raccolta (30 articoli nuovi da 25 fonti su 25); controlli in avanti: niente di nuovo dopo l'annuncio delle 11:14 del 15; test su GitHub verdi (07:52); ultimo giro della macchina 08:03 UTC; monitor e stato lanciati. Leve: la 2 e la 6 già provate (183 e 188, no), tabella aggiornata. Proposta del giorno: prova 231 (funding di Gate contro Binance, al contrario; atteso circa 20 USDT l'anno su 1.000), scarico dei 24 mesi di Gate in corso, poi il ricercatore. Conto vero: un agente corregge C360 e i Medi (non C365). Capito oggi: lo scout trova il pozzo delle idee sui soli dati di prezzo e funding quasi vuoto; servono dati nuovi (Gate, Bybit, le chiavi del proprietario).
* **16 dicembre, giro delle 12:17**: raccolta (109 articoli nuovi da 25 fonti su 25); controlli in avanti: niente di nuovo dopo l'annuncio delle 11:14 del 15; test su GitHub verdi (11:14); ultimo giro della macchina 12:06 UTC; monitor e stato lanciati.
* **16 dicembre, giro delle 16:17**: raccolta (157 articoli nuovi da 25 fonti su 25); controlli in avanti: niente di nuovo dopo l'annuncio delle 11:14 del 15; test su GitHub verdi (14:19); ultimo giro della macchina 16:08 UTC; monitor e stato lanciati.
* **16 dicembre, giro delle 20:17**: raccolta (149 articoli nuovi da 25 fonti su 25); controlli in avanti: niente di nuovo dopo l'annuncio delle 11:14 del 15; test su GitHub: l'ultimo finito verde (20:06); ultimo giro della macchina 20:10 UTC; monitor e stato lanciati; scout sui ritocchi di F5 e idee nuove. Capito oggi (pomeriggio): i dati di Bitfinex (corti a margine, prestito in dollari) non danno segnale (234-236 no); la 185 B batte F5 sugli stessi lunedì ma la differenza non è sicura, e metà del vantaggio viene dal pesare di più le monete meno volatili (revisione); in prova sul periodo chiuso dopo lo scarico.
* **16 dicembre, sera**: prove 237 (F5 con i pesi che tolgono il rischio in comune) e 238 (F5 decisa ogni 2 o 4 lunedì) no; capito: il guadagno di prezzo di F5 si spegne dopo la prima settimana, decidere ogni lunedì conta. Prova 185 B sul periodo chiuso (una volta, decisione del proprietario): +152,3% contro F5 +150,0%, discesa −16,4% contro −17,3%: regge secondo la domanda scritta prima, ma è quasi uguale a F5 (senza la settimana migliore non la batte).
* **17 dicembre, giro delle 00:17**: raccolta (100 articoli nuovi da 24 fonti su 25); controlli in avanti: niente di nuovo dopo l'annuncio delle 11:14 del 15; test su GitHub verdi (23:17); ultimo giro della macchina 00:12 UTC; monitor e stato lanciati.
* **17 dicembre, giro delle 04:17**: stato e registro della macchina (`ops/results/0837`, `0838`); raccolta (40 articoli da 24 fonti su 25); fatti gravi: INIT «sì giù 2» (rete ferma dopo un attacco, il terzo in due mesi); voce 14: ZRO «sì» (aggiornamento della rete Zero il 18 dicembre); misure: fatti gravi a 1 giorno −0,41% (t −0,25), voce 14 differenza −0,52 punti (t −0,75), in corso; nota della voce 8 (demo +6,46% contro paper +2,92% dal 9 novembre; F5 −3,4% nel giorno); controlli in avanti: niente di nuovo; test su GitHub: l'ultimo finito verde (23:17), quelli di adesso cancellati dai commit nuovi; ultimo giro della macchina 04:16 UTC; monitor e stato lanciati. Capito oggi: niente di nuovo.
* **17 dicembre, giro delle 08:17**: raccolta (34 articoli nuovi da 25 fonti su 25); controlli in avanti: niente di nuovo; test su GitHub verdi (08:11); ultimo giro della macchina 08:19 UTC; monitor e stato lanciati; prova in avanti del programma 5 aggiornata (paper del programma 6 ancora in corso). Prove della mattina: 239 (F5 e G11 metà e metà) passa l'esame in vigore, revisione PASS tecnico; 240 e 243 (4,4 milioni di combinazioni) e 241 no. Capito oggi: frugare fra le combinazioni trova solo fortuna (correzione 0,51 e 0,78); il guadagno in più delle combinazioni per rendimento viene dalla leva al 400%.
* **17 dicembre, mattina e primo pomeriggio**: prove 242 (anticipare le grandi mosse, idea del proprietario), 244 (monete nuove di Hyperliquid: 13 eventi, inconcludente) e 245 (F5 lontana dalle monete a rischio) no. Capito oggi: prima di una grande mossa di una moneta si vede che si muoverà molto (volatilità alta, pochi contratti aperti rispetto al volume, perpetuo giovane, pochi acquisti aggressivi: da 1,5 a 1,8 volte più frequenti), ma non in che verso; e quelle stesse monete sono dove F5 incassa il funding, quindi toglierle costa più di quanto protegge.
* **17 dicembre, giro delle 12:17**: raccolta (88 articoli nuovi da 24 fonti su 25); controlli in avanti: niente di nuovo; test su GitHub verdi (11:17); ultimo giro della macchina 12:22 UTC; monitor e stato lanciati.
* **17 dicembre, giro delle 16:17**: raccolta (208 articoli nuovi da 25 fonti su 25); controlli in avanti: niente di nuovo; test su GitHub verdi (14:30); ultimo giro della macchina 15:24 UTC (battito ogni ora, regolare); monitor e stato lanciati.
* **17 dicembre, sera: la libreria del proprietario** (1.499 fonti): tre scout hanno letto le parti crypto (209), generale (310) e fattori (202): delle righe utili quasi tutte già provate (crypto 92 utili, generale 124 su 144 già provate, fattori 47 su 73); nove prove nuove (246-254): variabilità del volume, inversione del residuo, stagionalità per moneta, coppie cointegrate, teoria del prospetto, persistenza per moneta, le 101 formule di Kakushadze, la correlazione fra le monete, 14 indicatori su Bitcoin ed Ether: **tutte no** (quattro ferme al cancello 0 perché erano il momento o l'inversione con un altro nome). Capito: la letteratura sulle azioni trasportata alle monete dà le stesse famiglie già provate; togliere leva nei momenti di rischio toglie metà del guadagno (come le prove 42, 92, 155, 173, 253).
* **17 dicembre, giro delle 20:17**: raccolta (173 articoli nuovi da 25 fonti su 25); controlli in avanti: niente di nuovo; test su GitHub: l'ultimo finito verde (19:47); ultimo giro della macchina 19:28 UTC; monitor e stato lanciati; scout sui dati che raccogliamo in avanti (notizie, posizioni di Hyperliquid, tendenze, annunci).
* **18 dicembre, giro delle 00:17**: raccolta (86 articoli nuovi da 25 fonti su 25); controlli in avanti: niente di nuovo; test su GitHub verdi (22:18); ultimo giro della macchina 23:30 UTC; monitor e stato lanciati. Sera del 17: prova 256 (parità di rischio fra le strategie in corso, dall'immagine delle 20 strategie del proprietario) no: con strategie così simili dà quasi le quote uguali; prova 255 (monete di tendenza) in misura in avanti da oggi.
* **18 dicembre, giro delle 04:17**: stato e registro della macchina (`ops/results/0839`, `0840`); raccolta (22 articoli da 24 fonti su 25); fatti gravi: EIGEN, TAO e 2Z «sì su 1» (fine dell'emissione proposta, staking su Coinbase, accordo con Binance); voce 14: nessun «sì»; misure: fatti gravi a 1 giorno −0,24% (t −0,16), in corso; voce 14 in corso; F5 e G11 metà e metà nel paper: dal 15 dicembre F5 −0,10%, G11 +4,26%, metà e metà +2,07%; monete di tendenza: 3 eventi dal 18 dicembre (2 abbinati), giudizio da 30 casi; nota della voce 8 (demo +8,51% contro paper +5,60% dal 9 novembre); controlli in avanti: niente di nuovo; test su GitHub: in corso dopo i commit del giro; ultimo giro della macchina 03:32 UTC; monitor e stato lanciati. Capito oggi: niente di nuovo.

**18 dicembre 2026, mattina: chiudere al guadagno del giorno (prova 257, domanda del proprietario).** G1, G11 e F5 al 300% seguite ora
per ora sul 2021-2024: chiudere tutto a +3%, +5%, +7% o «al picco» (2 punti sotto il massimo del giorno) **rende meno** in tutte e 12 le
varianti (F5 +5%: Sharpe 2,10 contro 2,15, ×25,1 contro ×29,2). **Capito**: i giorni che toccano +5% a un'ora chiusa sono circa 50 in
quattro anni per strategia e due su tre finiscono **sopra** il 5% (G1: 36 su 51, in media +6,35% a fine giornata): il giorno come il 17
dicembre (quasi +7% al mattino, +2% a sera) è la minoranza, e chiudere taglia più spesso i giorni buoni. Il «picco» si vede solo dopo.
Trovato anche un errore nella ripartenza dopo lo stop del motore orario della prova 158 (backlog P46). Bybit: scaricatore per la macchina
pronto e approvato dal revisore (backlog P47); Bookmap gratis è solo un visore (una moneta, un'ora di storico, niente esportazione).

**18 dicembre 2026: le soglie dentro la giornata cercate sui dati (prova 258, richiesta del proprietario: «il numero esatto lo devi
trovare tu»).** 7.028 regole (stop del giorno 0,5-8%, presa di guadagno 1-12%, uscita dal picco) su G1, G11, F5 e G1 neutra al 300%,
scelte sugli anni prima e provate sull'anno dopo (2022, 2023, 2024). **Nessuna migliora davvero**: la sola sopra è F5 con stop circa 6-7%
e presa circa 8,75% (×5,88 contro ×5,67, discesa −36,5% contro −41,9%), ma peggio nel 2023 e meglio nel 2024; G1, G11 e G1 neutra
peggiorano. **Capito**: le soglie scelte stanno ai bordi larghi (regole che scattano di rado), cioè i dati dicono «non chiudere»; un giorno
che tocca −2% finisce più in basso una volta su due, quindi lo stop non sa distinguere i giorni che continuano a scendere da quelli che
risalgono.
* 18 dicembre, giro delle 08:17: raccolta 24 fonti su 25; controlli in avanti: nessuna moneta nuova, un annuncio di chiusure del 15 dicembre già visto; test di GitHub verdi; battito 07:35; scout al lavoro.
* 18 dicembre, mattina: prova 259 (G1 e G11 che si avvicinano ai pesi nuovi solo in parte, idea dello scout delle 08:17): no in tutte e 4 le varianti; **capito**: le spese scendono di 2-6 punti l'anno ma il guadagno prima delle spese scende di 7-18, perché il segnale di G1 e G11 vale per un giorno solo.
* 18 dicembre, giro delle 12:17: raccolta 25 fonti su 25 (89 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi; battito 11:37; Bybit: le voci della lista bianca non risultano ancora usate.
* 18 dicembre, pomeriggio: prova 258 sul periodo chiuso (aperto per decisione del proprietario): F5 con stop 7,25% e presa 8,75% quasi uguale a F5 (×3,52 contro ×3,46) ma con la discesa più grande più piccola (−38,5% contro −44,7%), scattata 4 volte in due anni; G1 uguale; G11 e G1 neutra peggio. **Capito**: le soglie larghe servono solo nei giorni estremi e rari; numeri al proprietario prima di ogni decisione.
* 18 dicembre, giro delle 16:17: raccolta 25 fonti su 25 (146 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (il rosso di f20f02a era il conto delle prove del periodo chiuso della 258, sistemato in 5375a3b); battito 15:41; Bybit non ancora partito.
* 18 dicembre, sera: confronto per il conto vero (sei conti al 300%), proposta dell'allocatore (tenere F5), decisione del proprietario «F5 e prepara la miscela»; codice della miscela F5 e G11 pronto e spento (15e8b18), approvato alla seconda revisione dopo la correzione della ripartenza dopo lo stop (C387). **Capito**: la miscela come la esegue il bot (pesi riportati ogni giorno) rende circa 5 punti l'anno meno delle parti separate, perché riportare ogni giorno F5 ai pesi del lunedì vende un po' di quello che sale (backlog P48).
* 18 dicembre, giro delle 20:17: raccolta 25 fonti su 25 (118 articoli); controlli in avanti: niente di nuovo; test di GitHub in corso (gli ultimi finiti verdi); battito 19:44; scout: due idee con i rapporti dei conti di Binance (prove 260 e 261), ricercatori al lavoro.
* 18 dicembre, sera: prove 260 (la folla dei conti di Binance fra le monete: A +61,7% contro F5 +182,8% sugli stessi lunedì) e 261 (grandi conti contro la folla su BTC ed ETH: sotto i due tenuti sempre) no. **Capito**: il numero dei conti in acquisto non aggiunge niente al funding che F5 usa già; i rapporti dei conti di Binance mancano quasi del tutto nel 2022.
* 18 dicembre, 21:30 UTC: il proprietario ha aggiunto le tre righe di Bybit sulla macchina; prova riuscita (0842), scaricamento intero partito (0843; 51 monete su 1.185 dopo 4 minuti, 0844).
* 19 dicembre, giro delle 00:17: raccolta 25 fonti su 25 (95 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi; battito 23:46 (avanzato dopo l'invio dei file di Bybit); **Bybit scaricato tutto** (finito il 18 alle 23:58 UTC: 1.182 monete con funding, 1.180 con candele e open interest, 1.145 con il rapporto dei conti, 45,5 MB in ops/results/bybit/).
* **19 dicembre, giro delle 04:17**: stato e registro della macchina (`ops/results/0845`, `0846`); raccolta (13 articoli da 21 fonti su 25); fatti gravi: GALA «sì giù 2» (attacco al ponte, monete coniate dall'attaccante), Canton e Injective «sì su 1» (Circle e DWS su Canton; Securitize e BNY su Injective); voce 14: nessun «sì»; misure: fatti gravi a 7 giorni −1,36% (27 casi, t −0,47), voce 14 differenza −0,53 punti (t −0,83), in corso; F5 e G11 metà e metà nel paper: dal 15 dicembre F5 +0,73%, G11 +2,84%, metà e metà +1,80%; monete di tendenza: 13 eventi dal 18 dicembre (8 abbinati); nota della voce 8 (demo +10,29% contro paper +6,77% dal 9 novembre); **il bot è stato riavviato il 18 alle 06:10 UTC senza una richiesta nel canale** (chiesto al proprietario); controlli in avanti: niente di nuovo; test di GitHub: l'ultimo finito verde, quelli dopo in corso; battito 03:47.
* 19 dicembre, mattina: prove 262 (G11 e F5 con la folla dei conti di Bybit: F5 B ×6,78 contro ×5,66 sul 2022-2024 ma con la discesa più profonda, probabilità 0,57) e 263 (BTC ed ETH quando i conti di Bybit vendono: sotto i due tenuti sempre) no. **Capito**: il numero dei conti, di Binance (260, 261) o di Bybit (262, 263), non aggiunge niente di robusto al funding; per il 2021 Bybit ha i rapporti solo per un quarto delle monete.
* 19 dicembre, mattina: altre quattro prove con i dati di Bybit (richiesta del proprietario). 265 (F5 con il funding delle due borse), 266 (N3 sulle monete nuove di Bybit: **la regola delle monete appena quotate non si conferma**, +1,5% a evento contro +7,6% su Gate) e 267 (le monete su Binance dopo la corsa su Bybit) no; **264 quasi**: il funding fra le due borse preso senza rischio di prezzo fa +12% l'anno con Sharpe 3,7 e discesa −7,8%, esame sopra le soglie, ma il 2023 è −3,2%; come compagna di F5 (268) non passa: +0,08 di Sharpe a 20%, sotto F5 + 20% Bitcoin.
* 19 dicembre, mattina: prova 264 sul periodo chiuso (aperto per decisione del proprietario): il funding fra Binance e Bybit senza rischio di prezzo **non regge** (A +3,9% l'anno, Sharpe 0,28, discesa −22,8%; la differenza dei prezzi fra le borse costa 2,7% l'anno). **Capito**: il vantaggio del 2021-2024 veniva da differenze di funding che nel 2025-2026 sono più piccole, mentre le spese restano.
* 19 dicembre: F5 (269) e G1, G11, G1 neutra (270) rifatte su Bybit: **nessuna regge** (dal 2022, Sharpe 0,50-0,66 contro 1,5-1,7 su Binance; 2022 negativo). **Capito**: fino al 2022 Bybit ha poche monete con abbastanza storia (44 in media), e le monete che Binance non ha pesano solo il 5%; nel 2024, con l'universo pieno, G1 su Bybit fa +129% contro +147% su Binance.
* 19 dicembre, giro delle 08:17: raccolta 21 fonti su 25; controlli in avanti: niente di nuovo; test di GitHub verdi; battito 07:51; scout: nessuna idea nuova; leve sui costi misurate sul demo (al massimo 6 e 3 USDT l'anno su 1.000): non si fanno.
* 19 dicembre, mattina: G1 su Bybit sul periodo chiuso (aperto per decisione del proprietario): +22% l'anno contro +102% di G1 su Binance alla pari; il 2026 su Bybit −28% contro +57%. **Capito**: le strategie del funding funzionano su Binance e non su Bybit, anche quando Bybit ha 100 monete.
* 19 dicembre: prova 271 (prevedere il resto della giornata di G1 con due modelli e 11 informazioni note a ogni ora, allenati sugli anni prima): **no**. **Capito**: la parte della giornata che resta dopo un'ora qualunque è indipendente da quello che si sa a quell'ora (correlazione circa zero); gli 1,15 punti al giorno fra il massimo e la chiusura sono la normale oscillazione del prezzo, non un guadagno che si possa prendere.
* 19 dicembre: prove 272 (presa e stop fissi su ogni moneta di G1, con le candele di ogni posizione) e 273 (l'agente che decide da solo l'uscita da ogni moneta) no in avanti. **Capito**: gli stop su ogni moneta costano più di quanto salvano; l'agente non riesce a prevedere quale moneta perderà; sul 2021-2024 le prese di guadagno larghe senza stop (15%, o 3 volte la volatilità della moneta) aumentano il guadagno, ma sono punti isolati ai bordi delle griglie, non scelti dalla prova in avanti.
* 19 dicembre: la presa di guadagno a 3 volte la volatilità della moneta senza stop (prova 273, la sola che sul 2021-2024 sembrava ottima, ×52 contro ×17) sul periodo chiuso aperto per decisione del proprietario: **non regge** (×3,16 contro G1 ×4,47; 2026 +10,8% contro +67,7%). **Capito**: era fortuna di pochi giorni, come diceva il punto isolato della griglia; vendere le monete che salgono molto toglie a G1 proprio i giorni che fanno l'anno.
* 19 dicembre, giro delle 12:17: raccolta 21 fonti su 25 (19 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi; battito 11:54.
* 19 dicembre, giro delle 16:17: raccolta fatta; controlli in avanti: niente di nuovo; test e battito controllati.
* 19 dicembre, giro delle 16:17, nota: i controlli in avanti si fermano sulla lettura delle monete di Coinbase (HTTP 503, servizio di Coinbase non disponibile, tre tentativi); si riprova al giro dopo.
* 19 dicembre, sera: prove 274-276 sui giorni in perdita di G1 (richiesta del proprietario). **274** (regola di mezzanotte sul lato venduto, scelta sul 2021): no, vince nel 2021 e perde nel 2022 come la 206. **276** (G1 alle altre 23 ore, il conto in 3 o 6 parti): no, le ore stanno nel rumore (la migliore, le 14 UTC, t +0,50). **275** (la tendenza dei 20 giorni di ogni moneta come conferma, modo «sempre»): sul 2022-2024 +953% contro +292% di G1, discesa −36% contro −46%, esame promettente; no come scritta per il punto dei giorni in perdita (−809 contro −647); revisione PASS tecnico con due problemi Alti: tutto a mercato il vantaggio si dimezza (probabilità 0,707) ed entrando un'ora dopo cala del 41%. **Capito**: le monete che G1 compra mentre scendono sono la parte che perde; il filtro le toglie, ma fa girare il capitale 2,5 volte e dipende dall'esecuzione. Al proprietario la scelta sul periodo chiuso.
* 19 dicembre, 17:50 UTC: prova 275 sul periodo chiuso (aperto per decisione del proprietario): il filtro della tendenza dei 20 giorni su G1 (T1_s) dal 30 dicembre 2024 al 13 dicembre 2026 fa +859% contro +323% di G1 (tutto a mercato +717% contro +295%; entrando alle 01:00 +544% contro +284%), meglio in tutti e due gli anni; ma rischia di più: discesa −40,7% contro −32,4%, 2 stop del conto vero contro 0, Sharpe 2,13 contro 2,19, t della differenza settimanale +1,44. La versione a metà peso (T1_m, solo da mostrare) +436%, Sharpe 2,38, discesa −30,3%, nessuno stop. **Capito**: il filtro regge sui dati mai visti per il guadagno; il prezzo è più rischio, e a metà peso il rischio scende sotto quello di G1.
* 19 dicembre, sera: prove 277-279 (richieste del proprietario dopo la 275). **277** il filtro della tendenza su G1 deciso alle altre 23 ore: no, le ore stanno nel rumore (la migliore, le 14, t 0,9); ma **entrare in ritardo costa molto al filtro**: con la decisione delle 00:00 eseguita alle 01:00 T1_s passa da ×36,2 a ×21,7 (G1 da ×14,8 a ×13,9). **278** il filtro su G11 e F5: G11 come G1 (2022-2024 +767% contro +294%, esame promettente, manca il punto dei giorni in perdita); su F5 la variante scelta sul 2021 peggiora, mentre T1_s (non scelta) farebbe +2.441% contro +467% sul 2022-2024. **279** G11 e F5 alle altre ore: no, le 00:00 sono fra le migliori. **Capito**: il filtro della tendenza funziona su tutte e tre le strategie del funding giornaliero, e va eseguito subito dopo la decisione; l'ora della decisione non conta.
* 19 dicembre, 19:40 UTC: prova 278 sul periodo chiuso (aperto per decisione del proprietario, 30 dicembre 2024 - 13 dicembre 2026). **F5 con la tendenza dei 20 giorni (T1_s)**: +3.414% contro +243% di F5 com'è, Sharpe 3,14 contro 1,76, discesa −32% contro −45%, nessuno stop, differenza settimanale con t 3,57; tutto a mercato quasi uguale (+3.339%, F5 cambia solo il lunedì). Non era la scelta del 2021 (la regola sceglieva i 7 giorni): la sessione l'ha proposta dopo aver visto il 2022-2024 (+2.441% contro +467%), quindi va dal revisore prima di ogni passo. G11 con il filtro +709% contro +311%, con più rischio (2 stop). **Capito**: su F5, che tiene le posizioni una settimana, il filtro della tendenza conta molto di più che su G1 e G11.
* 19 dicembre, giro delle 20:17: raccolta 21 fonti su 25 (12 articoli, 15 monete di tendenza, 39 conti di Hyperliquid); controlli in avanti: niente di nuovo (l'annuncio di chiusura del 15 dicembre già visto, nessuna moneta nuova su Coinbase); test di GitHub verdi (06ea4c7); battito 19:58; monitor e stato lanciati; scout al lavoro.
* 19 dicembre, 20:48 UTC: riavvio del bot (ok del proprietario: «Riavvia il bot»), versione 7f90de5 con F5T nel paper; DRY_RUN vero. Al riavvio delle 18:40 G1T e G1TM avevano fatto la prova a secco (universo 100, 20 e 20). Primo ribilancio di G1T e G1TM alla mezzanotte del 20, di F5T lunedì 21: da guardare nel giro delle 04:17.
* 19 dicembre, sera: prove 280 e 281 (idee dello scout delle 20:17). **280** il filtro con cinque finestre (10, 15, 20, 30, 50 giorni): no come scritta (manca il punto dei giorni in perdita, come T1_s); su G1 il voto graduato tiene il 98% del vantaggio dei 20 giorni, su F5 la maggioranza il 69%; i 20 giorni restano la finestra migliore. **281** F5 con il filtro controllato ogni giorno: no, il peso tolto a metà settimana resta in contanti, sbilancia i due lati e raddoppia la discesa (−79%, 14-15 stop). **Capito**: su F5 il filtro va bene così com'è, il lunedì; il vantaggio non dipende solo dalla finestra dei 20 giorni su G1, di più su F5.
* 20 dicembre, giro delle 00:17: raccolta 21 fonti su 25 (13 articoli, 15 monete di tendenza); controlli in avanti: niente di nuovo; test di GitHub verdi (6405606); battito 00:00; monitor e stato lanciati. Primo ribilancio di G1T e G1TM da controllare nel giro delle 04:17.
* **20 dicembre, giro delle 04:17**: stato e registro della macchina (`ops/results/0852`, `0853`); raccolta (10 articoli da 20 fonti su 25); fatti gravi: EVAA «sì giù 1» (attacco al protocollo, prestiti fermi), XTZ «sì giù 1» (Tether smette di emettere USDT su Tezos); voce 14: nessun «sì»; misure: fatti gravi a 1 giorno −0,89% (36 casi, t −0,55), voce 14 differenza −0,81 punti (t −1,25), in corso; F5 e G11 metà e metà nel paper: dal 15 dicembre F5 −0,94%, G11 +1,64%, metà e metà +0,36%; monete di tendenza: 24 eventi dal 18 dicembre (17 abbinati); nota della voce 8 (demo +7,54% contro paper +4,69% dal 9 novembre); **G1T e G1TM hanno comprato per la prima volta alle 00:09:32**, subito dopo G1; controlli in avanti: niente di nuovo; battito 04:02; monitor e stato lanciati.
* 20 dicembre, giro delle 08:17: raccolta 21 fonti su 25 (19 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi; battito 08:06; monitor e stato lanciati; programma 5 aggiornato (nessuna procedura passa, seconda tornata 283/310/202 su 400); programma 6 aggiornato (monete entrate: tutte monete; archivio del 19 dicembre non ancora pubblicato per 295 monete); proposta del giorno: F5 con la tendenza è la leva più forte (`docs/leve_di_profitto.md`); scout al lavoro. In corso: F5 con la tendenza e il tetto nel paper e sul secondo demo (codice, poi revisione degli ordini), il suo periodo chiuso dopo le correzioni della revisione.
* 20 dicembre, mattina: prova 282 sul periodo chiuso (aperto per richiesta del proprietario), F5 con la tendenza con lo stop controllato ogni minuto come il conto vero: senza tetto +2.397% (1 stop, 2 settembre 2026), **tetto 50% +2.431% (1 stop, discesa −37%)**, tetto 30% +1.801% (4 stop, discesa −56%), F5 +241% (1 stop). Dal 2021 da 1.000 USDT con lo stop al minuto: F5 con la tendenza 2,24 milioni, tetto 50% 2,23, tetto 30% 1,63, F5 0,10 (simulazione senza i minimi e senza il limite di capacità). **Capito**: il tetto del 30%, scelto dalla regola sul 2021-2024, sul 2025-2026 fa scattare più stop; il 50% tiene il guadagno e la discesa di F5 con la tendenza.
* 20 dicembre, giro delle 12:17: raccolta 21 fonti su 25 (30 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi; battito 12:07; monitor e stato lanciati. Il secondo demo dopo i riavvi delle 10:45 e delle 12:20 UTC scrive «manca la chiave del secondo conto demo» (ops/results/0859, 0861): chiesto al proprietario di controllare i nomi delle due righe nel file delle chiavi; G1T +5,09% e G1TM +1,59% dopo il primo giorno.
* 20 dicembre, 13:15 UTC: **il secondo demo legge le chiavi** (stato «acceso» dalle 12:32 UTC, avvio con `paper_f5tb.json` su demo-fapi; ops/results/0863): il conto demo ha 5.000 USDT, il bot lavora come un conto da 1.000 (ops/demo_binance_2_capitale) dal primo acquisto di lunedì 21 alle 00:05 UTC; allarmi accesi `decisione_g1` e `pesi` perché la prima decisione di F5 con la tendenza e il tetto al 50% arriva lunedì (testo dell'allarme che parla di G1: C417). Il «manca la chiave» delle 12:20 era lo stato di prima del primo giro del secondo demo (12:32); il riavvio delle 12:49 non serviva.
* 20 dicembre, giro delle 16:17: raccolta 21 fonti su 25 (23 articoli); controlli in avanti: niente di nuovo (la chiusura dei perpetui del 15 dicembre era già vista); test di GitHub verdi (b374445), quello di 3280a1a in coda; battito 16:10; monitor e stato lanciati. Il secondo demo «acceso» con 5.000 USDT e nessuna posizione, allarmi decisione e pesi attesi fino al primo acquisto di lunedì 21 alle 00:05 UTC (docs/state.md delle 14:33).
* 20 dicembre, 17:17 UTC: **il secondo conto demo è in dashboard** (richiesta del proprietario: «mettila nella dashboard immediatamente»): scheda fra gli ordini veri, pagina Dettagli con i pesi di F5 con la tendenza e il tetto al 50%, allarmi e fermo nella riga in cima; senza i pulsanti finché le regole di Firebase non hanno i suoi comandi (backlog P52). Pubblicata da Vercel (73ca0e0). Anche «F5 tetto» ora si chiama «F5 tetto 30%».
* 20 dicembre, giro delle 20:17: raccolta 20 fonti su 25 (11 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (e3f946f); battito 20:11; monitor e stato lanciati. Scout: una sola idea nuova, F5 con la tendenza fuori dalle prime 100 monete (idea 289 → prova 285, regole committate prima del calcolo, verifica in corso); il resto già nel registro (`research/scout/idee_2026-12-20_giro2017.md`). In serata: il secondo demo in dashboard con i suoi pulsanti (revisione APPROVE, regole di Firebase da pubblicare dal proprietario) e, fino al primo acquisto, il conto da 1.000 USDT al posto dei 5.000 del conto intero.
* 20 dicembre, 21:05 UTC: **prova 285 no** (F5 con la tendenza fuori dalle prime 100 monete): sulle 101-150 e 101-200 dall'aprile 2022 perde (−9%, −20%) e fa peggio di F5 senza filtro anche con lo scarto triplo; sulle prime 150 +2.087% ma sotto F5T delle prime 100 con il tetto (+8.401%) e correlata 0,85; nessuna miscela migliora. Capito oggi: il vantaggio del filtro della tendenza sta nelle monete grandi, non nelle piccole (`research/programma7/RISULTATI_DUECENTOTTANTACINQUESIMA.md`).
* 21 dicembre, giro delle 00:17: raccolta 21 fonti su 25 (16 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (14d6803); battito 00:14; monitor e stato lanciati. **Primo acquisto del secondo demo** alle 00:05 UTC: equity 998,90 USDT su 1.000, 10 comprate e 4 vendute (il paper di F5 con la tendenza e il tetto al 50% ne ha 13 e 12: da guardare nel giro delle 04:17 se mancano ordini o monete sotto il minimo), nessun allarme (docs/state.md delle 00:26). I tre paper di F5 con la tendenza hanno comprato le stesse 25 monete (il tetto non tocca questa settimana).
* **21 dicembre, giro delle 04:17**: stato e registro della macchina (`ops/results/0864`, `0865`); raccolta (17 articoli da 20 fonti su 25); fatti gravi: METIS «sì giù 1» (conio non autorizzato sul ponte, ponte sospeso), TAC «sì giù 1» (furto sospetto sul ponte, 4,97 milioni), ONDO «sì giù 1» (sentenza del Delaware sul controllo della società); voce 14: nessun «sì»; misure: fatti gravi a 1 giorno −0,83% (39 casi, t −0,55), voce 14 differenza −0,81 punti (t −1,25), in corso; F5 e G11 metà e metà nel paper: dal 15 dicembre F5 −2,36%, G11 +4,76%, metà e metà +1,18%; monete di tendenza: 26 eventi dal 18 dicembre (18 abbinati), nessun caso con le 72 ore complete; nota della voce 8; **il secondo demo ha comprato per la prima volta alle 00:15:55** (21 ordini limite, 0 rifiutati, 4 monete non disponibili sul demo; alle 04:16 equity 1.013,32, nessun allarme); controlli in avanti: niente di nuovo; test di GitHub in corso (i due prima annullati dal push dopo); battito 04:16; monitor e stato lanciati.
* 21 dicembre, mattina: **i pulsanti d'emergenza funzionano**: il proprietario ha pubblicato le regole di Firebase (20 dicembre sera) e la «Prova i pulsanti» dà ✓ per G1 demo («Chiudi tutto» e «Riparti»), il secondo demo (gli stessi) e il «chiudi tutto» del conto vero. Dal 7 novembre i pulsanti del primo demo erano rifiutati da Firebase. Capito oggi: la prova di un pulsante va fatta dalla dashboard, con le regole pubblicate; ora c'è un pulsante apposta, da rifare dopo ogni pubblicazione.
* 21 dicembre, giro delle 08:17: raccolta 21 fonti su 25 (16 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (c1f36f2); battito 08:19; monitor e stato lanciati. Proposta del giorno: prova 286 (funding e tendenza in un solo punteggio), regole committate e verifica in corso; scout lanciato. Al proprietario: l'andamento ora per ora di F5 del 19-20 dicembre (`research/miglioramenti/misure_f5/f5_20dic.md`, grafico `f5_19_20dic_ore.png`).
* 21 dicembre, mattina: **prove 286 e 287 no**. 286 (funding e tendenza in un solo punteggio): F5 +675% contro +9.056% di F5 con il filtro sul 2021-2024, esame 0,30. 287 (i pesi di F5 con la tendenza riportati a metà settimana): i giorni sotto −4,5% restano 44-46 contro 47, guadagno ×73-78 contro ×84. Capito oggi: i giorni brutti di F5 con la tendenza non vengono dalle monete che crescono di peso in settimana; il ribilancio ricompra dopo il rialzo e costa quanto risparmia.
* 21 dicembre, giro delle 12:17: raccolta 21 fonti su 25 (66 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (ee73a94), e027f4c in corso; battito 12:22; monitor e stato lanciati. L'archivio pubblico di Binance ha ora le candele del 20 dicembre: il conto esatto moneta per moneta di F5 di domenica si può fare (offerto al proprietario, aspetta la sua risposta).
* 21 dicembre, giro delle 16:17: raccolta 21 fonti su 25 (85 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (29881b0); battito 15:25 (il canale scrive ogni ora); monitor e stato lanciati. Il secondo demo alle 15:19 a 965,74 USDT (−3,43% dal primo acquisto), nessun allarme; lo stop è a 660.
* 21 dicembre, sera: il proprietario chiede il conto esatto moneta per moneta di oggi (tutte le strategie giù del 3-5%: Bitcoin sotto i 46.000, le parole del capo di Coinbase sulle monete piccole): promemoria per domani 22 dicembre alle 12:45 UTC, quando Binance pubblica le candele del 21.
* 21 dicembre, giro delle 20:17: raccolta 21 fonti su 25 (71 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (280b74a); battito 19:28; monitor e stato lanciati. Scout: una idea, la copertura con il contratto sulla dominanza del Bitcoin (prova 288): **no** (nei giorni peggiori di F5 con la tendenza la dominanza scende anche lei, correlazione +0,20; con il 25% il composto sale a ×102 contro ×84 per il funding della gamba, ma i giorni sotto −4,5% salgono da 47 a 55). Le candele orarie di BTCDOMUSDT scaricate con lo scaricatore solito (la verifica le aveva messe nella cartella dei giorni). Capito oggi: i giorni brutti di F5 vengono dal crollo delle monete piccole, e anche la dominanza del Bitcoin in quei giorni scende: non c'è una copertura semplice nei contratti di Binance.
* 22 dicembre, giro delle 00:17: raccolta 21 fonti su 25 (42 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (6bc7c93); battito 23:30; monitor e stato lanciati. Chiusura di lunedì 21 (stato delle 23:01): secondo demo 952,22 USDT (−4,78% dal primo acquisto), G1 sul demo 1.067,16; nessun allarme.
* **22 dicembre, giro delle 04:17**: stato e registro della macchina (`ops/results/0866`, `0867`); raccolta (15 articoli da 20 fonti su 25; 317 articoli nelle 24 ore); fatti gravi: XVS «sì giù 1» (Venus chiude i prestiti su tre reti), BTW «sì giù 1» (accusa del 99% dei gettoni in una mano, −42% in un giorno); voce 14: nessun «sì»; misure: fatti gravi a 1 giorno −0,84% (42 casi, t −0,61), voce 14 differenza −0,81 punti (t −1,25), in corso; F5 e G11 metà e metà nel paper: dal 15 dicembre F5 −4,81%, G11 +3,21%, metà e metà −0,83%; monete di tendenza: nessun caso con le 72 ore complete; nota della voce 8; il secondo demo 951,77 USDT, nessun allarme; controlli in avanti: niente di nuovo; test di GitHub in corso (i due prima annullati dal push dopo); battito 03:31; monitor e stato lanciati.
* 22 dicembre, mattina: il proprietario: «sei sicuro che non hai cambiato niente nel codice di G1, F5 o delle altre». Controllato: calcolo identico (impronta delle classi uguale prima e dopo), il bot conta giusto (settimana di F5 −2,89% nel bot, −2,38% rifatta senza il bot). **Capito oggi**: quello che è cambiato è la leva (300% dal 14 dicembre per F5: −2,4% contro −1,6% al 200%); lunedì gli ordini limite di F5 sono costati 72 dollari contro 16 a mercato (`research/miglioramenti/misure_f5/controllo_codice_22dic.md`, backlog P53).
* 22 dicembre: il proprietario chiede le spese di F5 dal 2021 a oggi aspettando il prezzo contro comprando subito: **5,0% del conto l'anno contro 7,4%** (311 lunedì, al 300%), aspettare conviene in 269 lunedì su 311 e in ogni anno; comprando subito il saldo finale sarebbe il 13% più basso. Capito oggi: più di metà della spesa viene dal 2% degli ordini mancati, quando il prezzo scappa: idea 296 in coda.
* 22 dicembre, giro delle 08:17: raccolta 21 fonti su 25 (33 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (b101bbd); battito 07:33; monitor e stato lanciati. **Leva del giorno: i minuti fra la mezzanotte e l'acquisto** (prova 292), con le prove 289 (tendenza relativa) e 290 (ordini del lunedì); scout lanciato. **Capito oggi**: il bot sta sotto la ricerca (1,7 punti dall'8 al 20 dicembre su G1) quasi solo nei giorni in cui cambia tante monete.
* 22 dicembre: **prova 289 no** (la tendenza della moneta contro Bitcoin e contro il mercato): la migliore, G1 contro Bitcoin, si ferma a 0,77 di esame. **Capito oggi, serve per il 4 gennaio**: il vantaggio della tendenza su F5 sparisce quando si toglie il movimento del mercato (ne resta il 9%): F5 con la tendenza guadagna perché si gira con il mercato, non perché sceglie meglio le monete.
* 22 dicembre: **prove 290 e 292 no**. Smettere prima di aspettare il prezzo costa di più (soglie 17-27% del conto in tre anni contro 14,6%); i 10-15 minuti di ritardo del bot non costano a F5 e 0,6 punti l'anno a F5 con la tendenza. **Capito oggi**: i numeri del passato di F5 con la tendenza e il tetto non sono gonfiati dal prezzo di mezzanotte (saldo −3% in quattro anni comprando al minuto 15).
* 22 dicembre, giro delle 12:17: raccolta 20 fonti su 25 (67 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (79e1ef1); battito 11:36; monitor e stato lanciati. **Lunedì 21 moneta per moneta** (`research/miglioramenti/misure_f5/f5_21dic.md`): F5 −1,7%, F5 con la tendenza −5,2%, il conto rifatto torna con il bot a meno di 0,1 punti. Capito oggi: la tendenza ha metà delle monete con il doppio del peso, e INIT da sola (−42%, rete ferma dopo un furto) le ha tolto 2,2 punti.
* 22 dicembre, giro delle 16:17: raccolta 21 fonti su 25 (77 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (955da5e); battito 15:39; monitor e stato lanciati. Secondo demo 948,03 USDT (−5,20%) contro −2,96% del suo paper: quattro monete non ci sono sul conto demo (backlog P54); nessun allarme.
* 22 dicembre, giro delle 20:17: raccolta 21 fonti su 25 (60 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (28e36e7); monitor e stato lanciati; secondo demo 956,26 USDT (−4,37%), nessun allarme. Scout: idea 302 → prova 293 (inclinare i due lati di F5 con il clima), regole committate, verifica in corso. **Correzione**: stamattina ho scritto che F5 con la tendenza guadagna perché «si gira con il mercato»: è sbagliato. Correlazione settimanale con Bitcoin −0,14 (2021-2024); fa meglio nelle settimane in cui Bitcoin scende più del 5% (+5,5% in media) e peggio in quelle in cui sale più del 5% (+0,65%).
* 22 dicembre, 20:45 UTC: **prova 293 no** (spostare i soldi fra comprate e vendute con il clima del mercato): su F5 toglie guadagno e porta la discesa a −75/−80%; su F5 con la tendenza +3.900% contro +2.441% ma Sharpe più basso, 110 giorni sotto −4,5% contro 48, esame 0,72. Capito oggi: i due lati uguali in dollari sono una parte importante di F5, non un dettaglio.
* 23 dicembre, giro delle 00:17: raccolta 20 fonti su 25 (40 articoli); controlli in avanti: niente di nuovo; test di GitHub verdi (5c12e67); battito 23:44; monitor e stato lanciati. Martedì 22 di recupero (stato delle 00:22): F5 12.041,02, F5 con la tendenza 9.908 (−0,9% dalla partenza), G1 con la tendenza 10.313, primo demo 1.079,43, secondo demo 985,47 (−1,45%); nessun allarme.
* **23 dicembre, giro delle 04:17**: stato e registro della macchina (`ops/results/0868`, `0869`); raccolta (articoli letti dalle 25 fonti; le posizioni di Hyperliquid lente, giro fermato a 400 secondi e rilanciato); fatti gravi: nessuno; voce 14: nessun «sì»; misure: fatti gravi a 1 giorno −0,77% (44 casi, t −0,58), voce 14 −0,81 punti (t −1,25), in corso; F5 e G11 metà e metà: dal 15 dicembre F5 −3,78%, G11 +4,40%, metà e metà +0,27%; monete di tendenza: 4 casi con le 72 ore complete (giù −1,64%); nota della voce 8; controlli in avanti: niente di nuovo; test di GitHub verdi (870257d); battito 03:47; monitor e stato lanciati.
* 23 dicembre, giro del mattino (06:13 UTC): raccolta 21 fonti su 25; programma 5 e 6 aggiornati (nessuna procedura passa; N-001 299, N-002 317, N-003 213 trade su 400). **Preparazione del 4 gennaio**: F5 con la tendenza e il tetto al 50% pronta e spenta nel conto vero (revisione APPROVE, due giri), parità fra bot e ricerca su 208 lunedì (scarto 1e-16), i minimi di Binance con 1.000 USDT non costano (saldo ×1,01), il secondo demo nel monitor, la strategia mostrata in dashboard prima di approvare. **Capito oggi**: le sette monete che mancano sul demo esistono sul Binance vero; il 4 gennaio è un lunedì, quindi per comprare quel giorno si accende entro domenica 3. Serve il riavvio (ok del proprietario).
* 23 dicembre, giro delle 08:17: raccolta e controlli in avanti fatti, niente di nuovo; test di GitHub verdi (6bd3b94); monitor e stato lanciati. Proposta di oggi: prova 294 (la pressione degli affollati, idea 285), regole committate (6761540), verifica in corso; prova 291 (azioni, oro, petrolio) in verifica con il programma del lunedì; scout al lavoro.
* 23 dicembre, 08:50 UTC: **prova 295 no** (comprare nelle giornate di forte rialzo): il prezzo continua davvero fino a sera (Bitcoin ed Ether +0,46% netto a evento, le 20 monete +0,62%, meglio del 99% dei giorni a caso, ogni anno positivo, correlazione con F5 zero), ma t 2,1-2,3 e Sharpe con F5 da 2,04 a 2,12: troppo poco. **Trovato un errore nei dati** (backlog P56): l interesse aperto di fine giornata era spesso di inizio giornata dal 2024; corretto, dati in rifacimento, bot non toccato. Prova 291 pronta per il 28.
* **23 dicembre, 09:36 UTC: riavvio del bot** con l ok del proprietario («Riavvia il bot»; `ops/results/0870`, `0871`, `0872`): commit 11ade9b58, DRY_RUN vero, conto vero spento, i due demo e gli undici paper accesi, nessun allarme, nessun errore. Nel registro il secondo demo parte già prima del primo (il nuovo ordine).
* 23 dicembre: **prova 294 no** (la pressione degli affollati, sul dato corretto): due varianti su tre sono F5 con un altro nome (71-72% di monete uguali) e la terza fa peggio della sua base in tutti e tre gli anni (+793% contro +2.319%), al livello del caso. Capito oggi: quanto è affollata una moneta non aggiunge niente a quanto paga; il funding contiene già la folla.
* 23 dicembre: ricontrollate le prove vecchie con l interesse aperto corretto (backlog P56): nessun verdetto cambia; la miscela F5 + M7 + K2 passa da 1,72 a 1,83 di Sharpe sul 2022-2024, contro 1,67 di F5 rifatta oggi.
* 23 dicembre (richiesta del proprietario): F5 con la tendenza e il tetto al 50% mese per mese dal 2021 a oggi (`research/miglioramenti/misure_f5/f5tb_mese_per_mese.py/.json/.png`): 54 mesi in guadagno su 72, mese tipico +11%, peggiore −24,1% (maggio 2024), mai più di 2 mesi in perdita di fila; la settimana 14-20 dicembre, mai girata nel paper, rifatta: +15,0% (7,3 punti dal funding, quasi tutto BARD, controllato alla fonte).
* 23 dicembre (richiesta del proprietario): in dashboard, nei Dettagli di ogni strategia del paper e dei due demo, la tabella «Mese per mese» dal 2021 (`components/dettagli/MesePerMese.tsx`, dati in `app/data/storico_mesi.json`): calcolo sul passato al 300% fino alla partenza nel bot, poi i giorni veri, con la cornice.
* 23 dicembre, giro delle 12:17: raccolta e controlli in avanti fatti; monitor e stato lanciati. **Il percorso delle strategie** (domanda del proprietario): solo le cinque con la tendenza hanno seguito 2021-2024 → 2025-2026 → paper; G1, G1 neutra, G11, F5 ed eventi scelte guardando tutto. Stesso metro per tutte (`research/miglioramenti/misure_f5/passaggi_strategie.py`): nel 2025-2026 reggono otto su dieci (no F5 tetto 30%, discesa −53%; no eventi). Prova 296 in corso: la scelta di F5 e G1 rifatta con il solo 2021-2024.
* 23 dicembre: **prova 296** (la scelta di F5 e G1 con il solo 2021-2024): F5 prima su 32 regole vicine (regge), G1 sesta (incerta), 62 su 64 guadagnano. **Capito oggi**: F5 è un picco fra le vicine (2,15 contro 1,18-1,75), quindi in avanti è giusto aspettarsi 1,5-1,75, come nel 2025-2026 (1,74). Parte la 297: la tendenza e il tetto aiutano anche sulle vicine?
* 23 dicembre: **prova 297 incerta** (la tendenza sulle regole vicine a F5): il guadagno sale in 29 su 32, lo Sharpe in 20. **Capito oggi**: la tendenza non aiuta tutti gli anni: quasi sempre nel 2022 e 2023, quasi mai nel 2021; dopo le medie a 10 e 40 giorni il vantaggio sparisce.
* 23 dicembre, giro delle 16:17: raccolta e controlli in avanti fatti, niente di nuovo; test, monitor e stato guardati. Risposta al proprietario: nessuna strategia promossa per sbaglio sui demo; nel paper quattro non avevano superato tutto (G1 tendenza, a metà, G11, eventi).
* 23 dicembre, giro delle 20:17: raccolta e controlli in avanti fatti; test di GitHub verdi (7fa7daa); monitor e stato lanciati. Scout: idea 308 → prova 298 (comprare la moneta che sale forte contro chi è venduto e sta pagando), regole committate (c5ee243), verifica in corso; idea 309 in coda.
* 23 dicembre sera: **prova 298 no** (la moneta che sale forte contro chi è venduto): +0,42% netto a evento da sola, ma solo +0,07% togliendo il Bitcoin. **Capito oggi**: dentro la giornata continua il rialzo del mercato, non la chiusura forzata di chi è venduto sulla singola moneta.
* 24 dicembre, giro delle 00:17: raccolta e controlli in avanti fatti, test, monitor e stato guardati.
* **24 dicembre, giro delle 04:17**: stato e registro della macchina (`ops/results/0873`, `0874`): primo ribilancio dopo il riavvio senza errori; raccolta 20 fonti su 25; fatti gravi: DIA su (quotazione su Upbit); voce 14: due «sì», ASTER e VVV; misure in corso: fatti gravi a 1 giorno −0,19% (47 casi, t −0,15), monete di tendenza 8 casi con le 72 ore; F5 e G11 metà e metà dal 15 dicembre: F5 −4,44%, G11 +2,63%, metà e metà −0,92%; nota della voce 8; controlli in avanti: niente di nuovo; test di GitHub verdi (f9a86d6); battito 03:58; monitor e stato lanciati.
* 24 dicembre (domanda del proprietario: «ci sono state modifiche a G1, G11, F5? [...] è mai accaduto in passato?»): codice confrontato con quello di prima del 17 dicembre (6e17c85c): 38 pezzi su 39 di `f5.py` identici, in `PaperF5` solo due aggiunte (una nota nello stato, la decisione tenuta in memoria per le versioni con la tendenza), 0 righe tolte. Ultimi 7 giorni (dalla chiusura del 17): F5 −2,9%, G1 −0,9%, G11 −0,7%. Nel 2021-2026 al 300% tutte e tre negative in 7 giorni nel 26% dei casi (71 episodi), peggio di adesso nel 15%.
* 24 dicembre (richiesta del proprietario): in dashboard, nella tabella «Mese per mese», sotto ogni percentuale il valore del portafoglio a fine mese partendo da 10.000 a gennaio 2021.
* 24 dicembre (richiesta del proprietario: «fai in modo che crypto e azioni abbiano lo stesso design style e look and feel»): mattoni comuni pubblicati (`components/comuni/Pannello.tsx`, classi `cr-`, guida); le tre pagine delle azioni rifatte in una copia e pronte in `docs/proposte/azioni_stesso_aspetto_2026-12-24.patch`. Per applicarle serve l ok a scrivere nella cartella della sessione delle azioni (blocco delle aree).
* 24 dicembre, 05:50 UTC: il proprietario ha detto si: la cartella della dashboard delle azioni aperta solo per questa modifica (in locale, `AREE.json` mai cambiato sul ramo) e richiusa subito. Le tre pagine delle azioni hanno lo stesso aspetto delle crypto; dati e conti non toccati. Da ora le segue di nuovo solo la sessione delle azioni, con lo stile scritto in `dashboard/GUIDA_SCHEDA_AZIONI.md` (2 bis).
* 24 dicembre (il proprietario: «crypto ha dettagli e strategie mentre stock no [...] stock deve essere speculare a crypto»): le azioni hanno ora le stesse tre pagine delle crypto, Strategie, Dettagli e Archivio, con gli stessi pannelli (numeri, profitto, mese per mese dal 2021, giorno per giorno, posizioni, conto). I giorni del paper arrivano da `dashboard/strumenti/azioni_dati.py`, che GitHub rilancia da solo a ogni cambio del paper. Capito: la serie della prova 20 usata per i numeri 2016-2024 delle azioni è tagliata al 31 dicembre 2024 e salta la finestra di Natale 2024 (circa −3%): il 2024 vero è +3,3%, non +6,2% (scritto per la sessione delle azioni in `dashboard/GUIDA_SCHEDA_AZIONI.md`: il messaggio diretto non è arrivato).
* 24 dicembre, mattina: nessuna candidata passa; prova 299 (dopo i riacquisti forzati di chi era venduto) **no**: 374 casi, vendere −0,20% e comprare +0,11% a operazione, e il guadagno di chi compra viene da una sola moneta. Capito: le posizioni che si chiudono distinguono i crolli (prova 112), non le salite.
* 24 dicembre, 08:17: giro a posto (20 fonti su 25, nessun allarme). Scout: 3 idee; la migliore, **prova 300** (comprare le monete più comprate a pronti), è **no**: −43,6% e +45,3% in 4 anni, come monete prese a caso. Capito: il flusso a pronti di Binance non anticipa niente; lo stesso conto con il flusso dei contratti rende di più, ed è già dentro altre strategie. Preparati i controlli sul codice del conto vero per il 4 gennaio (in revisione).
* 24 dicembre, 09:20 UTC: i controlli sul codice del conto vero approvati dal revisore e salvati (limite per moneta 51% per la strategia col tetto, una decisione vecchia non passa alla settimana dopo, conferma più severa in dashboard). Conto vero spento, nessun riavvio.
* 24 dicembre, 08:15 UTC: Vercel ha fermato le pubblicazioni della dashboard per 24 ore (troppe spinte sul ramo in un giorno, backlog P51). I numeri dal vivo si vedono; restano fermi al 22 dicembre i giorni del paper delle azioni. Proposta al proprietario.
* 24 dicembre, 12:17: giro a posto (52 articoli da 19 fonti su 25), nessun allarme sui conti demo, test verdi; nessun annuncio nuovo di chiusura.
* 24 dicembre, 16:17: giro a posto (62 articoli da 21 fonti su 25), nessun allarme sui conti demo, test verdi; nessun annuncio nuovo di chiusura.
* 24 dicembre, 20:17: giro a posto (40 articoli da 21 fonti su 25), nessun allarme sui conti demo, test verdi; scout: 4 idee (313-316), stime basse, nessuna prova oggi.
* 25 dicembre, 00:17: giro a posto (13 articoli nuovi da 21 fonti su 25), nessun allarme sui conti demo; nessun annuncio nuovo di chiusura.
* **25 dicembre, giro delle 04:17**: ribilancio della mezzanotte senza errori (`ops/results/0875`, `0876`); raccolta 21 fonti su 25; fatti gravi: INIT giù (Bithumb e Coinone la chiudono), MANTRA e RVN giù (sotto osservazione di Binance); voce 14: un «sì», VVV; misure in corso: fatti gravi a 7 giorni +0,60% (35 casi, t 0,22), voce 14 −0,81 punti (t −1,25), monete di tendenza 13 casi con le 72 ore (dopo, il prezzo scende: −5,9%, t −1,78, si giudica da 30 casi); F5 e G11 metà e metà dal 15 dicembre: F5 −5,29%, G11 +2,61%, metà e metà −1,37%; nessun annuncio nuovo; test verdi.
* 25 dicembre, mattina: prova 301 (togliere dalle vendite di F5 le monete di moda in Corea) **inconcludente** prima di ogni rendimento: 63 casi in 4 anni, nel 2024 solo 7 settimane. L'idea 313 dello scout era già la prova 26 (E4, negli Eventi): tolta dalla coda.
* 25 dicembre, giro delle 08:17: raccolta 18 articoli da 20 fonti su 25, nessun allarme sui demo, nessun annuncio nuovo. Scout: idee 317 e 318 in coda, nessuna prova. Leva del giorno: il conto vero per il 4 gennaio: chiusi nel codice (spento) i punti C371, C372, C373, C312 e i testi C281 e C353, dal revisore; i lavori di GitHub non scrivono più su Firebase (memoria del monitor nella cache di GitHub, paper del programma 6 in `dashboard/app/data/paper6.json`, apprendimento notturno del vecchio sistema solo a mano): manca solo la chiave di sola lettura, passo del proprietario.
* 25 dicembre, mattina: **conto vero (spento), tre gruppi di correzioni approvati dal revisore**. Cosa abbiamo capito: un blocco dentro l'ora del lunedì lasciava il conto con una gamba sola per una settimana; a mezzanotte lo stop restava fermo fino a 14 minuti (il lunedì 24), adesso 4-5; e il controllo «ogni 15 minuti» di GitHub gira in realtà ogni 7 ore (mediana degli ultimi 100 giri): se la macchina si spegne lo si saprebbe tardi. Ora la macchina avvisa da sola dopo dieci minuti (dal prossimo riavvio); per la macchina spenta serve un servizio esterno gratuito, passo del proprietario. Lista del proprietario riscritta corta (`docs/da_fare_proprietario.md`).
* 25 dicembre, 12:17: giro a posto (50 articoli nuovi da 21 fonti su 25), nessun allarme sui conti demo.
* 25 dicembre, 16:17: giro a posto (39 articoli nuovi da 21 fonti su 25), nessun allarme sui conti demo.
* 25 dicembre, 18:30 UTC, domanda del proprietario («F5 tetto 50 su 5 giorni 4 in perdita [...] quando il mercato sale questa strategia perde»): conto rifatto con prezzi di un'altra borsa (`research/miglioramenti/misure_f5/f5tb_natale.py`): −6,3% contro −6,5% del bot, quindi il bot conta giusto. Bitcoin +6,5%, media di 98 monete +2,1%; le comprate −2,3% e le vendute +1,9%: sbagliate le scelte da tutte e due le parti (INIT −32%, EIGEN −12%, LAB +15%). Sul passato (310 settimane): con Bitcoin oltre +5% la strategia fa in media +1,2% e guadagna nel 55% delle settimane, sotto −5% fa +5,5% e guadagna nel 73%; partenze come questa 34 su 310, un mese dopo in guadagno nel 79%. F5 semplice negli stessi giorni −2,3%, dal 26 ottobre +16,5%. Trovato: il bot si riavvia da solo verso le 06:10 UTC (18 e 25 dicembre), backlog P62.
* 25 dicembre, 18:36 UTC: bot riavviato con l'ok del proprietario («Riavvia»), nessun errore (`ops/results/0880`-`0882`), conto vero spento. Decisione: per i soldi veri niente data, prima più dati da confrontare.
* 25 dicembre, 20:17: giro a posto (21 articoli nuovi da 19 fonti su 25), nessun allarme sui conti demo. Scout: nessuna prova nuova; parte dal 28 dicembre una misura a tavolino, F5 senza le monete segnate contro nei fatti gravi (regole scritte prima, `research/programma7/MIGLIORARE_F5.md`).
* 26 dicembre, 00:17: giro a posto (16 articoli nuovi da 21 fonti su 25), nessun allarme sui conti demo.
* **26 dicembre, giro delle 04:17**: ribilancio della mezzanotte senza errori con il codice nuovo (`ops/results/0883`, `0884`); raccolta 20 fonti su 25; fatti gravi: nessuno; voce 14: un «sì», VVV; misure in corso: fatti gravi a 7 giorni +1,12% (36 casi, t 0,41), voce 14 −0,81 punti (t −1,25), monete di tendenza 15 casi con le 72 ore (dopo, il prezzo scende: −5,5%, t −1,89, si giudica da 30 casi); F5 e G11 metà e metà dal 15 dicembre: F5 −5,13%, G11 −0,65%, metà e metà −2,87%; nessun annuncio nuovo; test verdi.
* 26 dicembre, mattina: **prova 302, cosa abbiamo capito della tendenza di F5**: il suo guadagno viene tutto dalle monete **comprate** (non comprare quelle che scendono); sul lato venduto il filtro vale quanto togliere monete a caso, e nella settimana del 21 dicembre è proprio lì che ha perso (comprate −1,7%, vendute +0,8% senza il filtro e −1,3% con il filtro, primi 4 giorni). La versione «solo comprate» passa esame e revisione: meglio di F5, pari ai due lati. Con il Bitcoin oltre +5% nella settimana tutte rendono meno (F5 +1,3% in media, tendenza +0,7%, solo comprate +0,9%).
* 26 dicembre, 08:17: giro a posto (11 articoli nuovi da 20 fonti su 25), nessun allarme sui conti demo. Scout: idee 321-323; parte la prova 303 (vendute solo monete grandi, o metà Bitcoin). Pronto il confronto di tutte le strategie dal 21 dicembre (`research/miglioramenti/confronto/CONFRONTO.md`): nei primi 5 giorni le perdite sono venute soprattutto dai due giorni di **ribasso** (F5 −3,8%, F5 con la tendenza −6,5%), non da quelli di rialzo (+1,7% e +1,3%).
* 26 dicembre, 09:00 UTC: **prova 303 no**. Cosa abbiamo capito del lato venduto di F5: preso da solo in 4 anni **perde** (−40% in somma), ma è l'assicurazione: nelle settimane con il Bitcoin sotto −5% rende in media +22,9%, in quelle sopra +5% costa −18,0%. Renderlo più tranquillo (metà Bitcoin) migliora i rialzi di 0,6 punti a settimana e peggiora i ribassi di 3,1; con sole monete grandi il conto si concentra e la discesa passa da −43% a −63%.
* 26 dicembre, 12:17: giro a posto (23 articoli nuovi da 20 fonti su 25), nessun allarme sui conti demo.
* 26 dicembre, 16:17: giro a posto (21 articoli nuovi da 19 fonti su 25), nessun allarme sui conti demo.
* 26 dicembre, 20:17: giro a posto (17 articoli nuovi da 20 fonti su 25), nessun allarme sui conti demo. Scout: idea 324, parte la prova 304 (comprare i crolli dentro un rialzo, accanto a F5).
* 26 dicembre, sera: **prova 304 no**. Cosa abbiamo capito: comprare le 20 monete più scambiate dopo un crollo del Bitcoin dentro un rialzo rende davvero (+1,5% netto in 12 ore, 69% delle volte, meglio di 1.000 ore a caso), ma capita circa 20 volte l'anno e metà del guadagno viene da 5 giorni. Accanto a F5, per i rialzi, un 20% di Bitcoin tenuto fermo resta meglio di tutte le compagne provate finora.
* 27 dicembre, 00:17: giro a posto (6 articoli nuovi da 20 fonti su 25), nessun allarme sui conti demo.
* **27 dicembre, giro delle 04:17**: ribilancio della mezzanotte senza errori (`ops/results/0885`, `0886`); raccolta 19 fonti su 25; fatti gravi: MANTA giù (rete ferma, Bithumb sospende i trasferimenti); voce 14: nessun «sì»; misure in corso: fatti gravi a 7 giorni +0,28% (39 casi, t 0,11), voce 14 −0,62 punti (t −0,97), monete di tendenza 19 casi con le 72 ore (dopo, il prezzo scende: −5,5%, t −2,51, si giudica da 30 casi); F5 e G11 metà e metà dal 15 dicembre: F5 −6,59%, G11 +0,01%, metà e metà −3,29%; nessun annuncio nuovo; test verdi.
* 27 dicembre, mattina, **quanto capitale regge F5** (idea 283, chiesta il 20 dicembre): con gli scambi di oggi (mediana 38 milioni di USDT al giorno per moneta, metà del 2024) i nostri ordini costerebbero 0,5 punti l'anno a 1.000 USDT, 4,6 a 100.000, 7,3 a 250.000, 14,6 a un milione; oltre 250.000 l'ora di mezzanotte comincia a non bastare. È una stima con la legge della radice quadrata, non una misura con ordini veri. I prelievi da 5.000 al mese (circa 125-150.000 di conto) ci stanno.
* 27 dicembre, mattina, **domanda del proprietario: e se altri fanno la stessa cosa?** (idea 325, `research/miglioramenti/misure_f5/affollamento.md`). Cosa abbiamo capito: dal 2022 nessuna folla si vede il lunedì a mezzanotte sulle nostre monete (16.000 ± 21.000 USDT di capitale altrui; la misura ritrova una folla finta da un milione con un errore di 20.000); nel 2021 una traccia piccola, circa 240.000 USDT, nell'anno migliore di F5; il funding incassato, che una folla farebbe calare, nel 2026 è il più alto dei sei anni. 100 persone con 10.000 USDT costerebbero a ognuna circa 15 punti l'anno (radice quadrata, stima), 1.000 persone circa 46, contro un guadagno medio di circa 97 punti l'anno prima delle spese. La misura gira ogni lunedì con un allarme.
* 27 dicembre, mattina (06:13): aggiornamento completo; programma 5 in corso (314, 319 e 218 trade chiusi su 400, nessuna vicina a passare); nessun contratto che non sia una moneta da togliere fra le entrate nuove.
* 27 dicembre, 08:17: giro a posto (13 articoli nuovi da 19 fonti su 25), nessun allarme sui conti demo. Scout: idee 326-328; parte la prova 305 (ordini d'acquisto in attesa molto sotto il prezzo). Lo scout non aveva trovato le parenti nel programma 5 (I-016, J-009, J-010): aggiunte nelle regole prima del calcolo.
* 27 dicembre, 09:50 UTC: **prova 305, PASS tecnico del revisore**. Cosa abbiamo capito: nei crolli chi vende a forza paga davvero chi ha già un ordine sotto (+2,3% netto a operazione, 72% in guadagno, 2021-2024), a patto di stare **molto** sotto (8 scarti; con 5 scarti e 4 ore non passa) e di sopportare la caduta: al minuto il conto è arrivato a −50% (19 maggio 2021). Quasi tutto viene da circa 16 ore di crollo l'anno. L'idea parente I-016 di ottobre era giusta e bocciata da una soglia pensata per molte operazioni in un anno solo. Parte l'ombra in avanti (`research/programma7/OMBRA_305.md`), nessun ordine vero.
* 27 dicembre, tarda mattina, **niente più conti demo nuovi** (decisione del proprietario): ogni strategia ha un conto paper da 1.000 USDT con lo stesso codice dei demo contro una borsa finta (prezzi, minimi, spese e funding di `demo-fapi`). Cosa abbiamo capito: il codice del demo passa da un punto solo, quindi la copia è il codice stesso, non un'imitazione; i dati pubblici del demo si leggono dalla macchina senza chiave in circa un secondo (`ops/results/0887`). Revisione in due passate: 2 Alti e 9 fra Medi e Bassi corretti, APPROVE (`reviews/reports/2026-12-27-paper-come-demo.md`). Parte con la decisione di lunedì 28, dopo il riavvio (serve l'ok del proprietario).
* 27 dicembre, 12:17: giro a posto (26 articoli nuovi da 19 fonti su 25), nessun allarme sui conti demo.
* 27 dicembre, 16:17: giro a posto (31 articoli nuovi da 20 fonti su 25), nessun allarme sui conti demo.
* 27 dicembre, 17:25 UTC: bot riavviato con l'ok del proprietario («Sì riavvia»), commit 6d9b2baf1 (`ops/results/0888`-`0890`): nove conti paper come il demo accesi, vuoti, in attesa della decisione di stanotte; due demo e paper di prima a posto; conto vero spento.
* 27 dicembre, 20:17: giro a posto, nessun allarme sui conti demo; i nove conti paper nuovi accesi e vuoti. Scout: idee 329-331, parte la prova 306 (ordini d'acquisto a scatto nelle impennate). In revisione il codice per dare un conto paper a F5 con la tendenza solo sulle comprate e agli ordini sotto il prezzo.
* 27 dicembre, sera: **prova 306 no**. Cosa abbiamo capito, mettendola accanto alla 305: chi compra **nel crollo** è pagato (+2,3% a operazione), chi compra **nell'impennata** paga (−0,6% con lo stesso livello e la stessa durata), e anche venderci sopra perdeva (programma 5). Il guadagno sta nel dare liquidità a chi è costretto a vendere, non nel seguire il movimento. Trovato un buco nelle candele orarie del 2022 (backlog P65).
* 28 dicembre, 00:17: giro a posto (26 articoli nuovi da 20 fonti su 25), nessun allarme sui conti demo. **Partiti i conti paper come il demo** (`ops/results/0891`): nove prime decisioni fra le 00:10 e le 00:21, 0 ordini rifiutati, le stesse monete mancanti dei demo veri. Le tre strategie nuove (F5 con la tendenza solo sulle comprate, ordini sotto il prezzo) aspettano il riavvio.
* **28 dicembre, giro delle 04:17**: ribilancio del lunedì senza errori (`ops/results/0893`, `0894`); i nove conti paper come il demo hanno comprato, ordini eseguiti a limite dal 85% al 98% (F5 44 su 47, G1 45 su 50; sul demo vero di G1 1.418 su 1.495); raccolta 20 fonti su 25; fatti gravi: nessuno segnato. **Fatti gravi, 42 casi a 7 giorni: «non serve»** (+0,75% a caso, t 0,31, ne servivano 1% e 2); come scritto prima, la lettura continua fino a 80 casi. Da guardare allora, visto dopo e quindi solo come ipotesi: le notizie **brutte** sono giuste 14 volte su 18 (+7,9%, t 1,8), le buone sbagliano (−4,6%, t −2,2). Voce 14 −0,85 punti (t −1,33); monete di tendenza 23 casi (−4,1%, t −1,85, si giudica da 30); F5 e G11 metà e metà dal 15 dicembre: F5 −8,04%, G11 −2,31%, metà e metà −5,17%.
* **28 dicembre, mattina (primo lunedì di confronto)**: settimana 21-27, Bitcoin +6,1% e media di 100 monete −0,5%: F5 −5,0%, F5 con la tendenza e il tetto al 50% −5,0%, G1 −3,6%, G11 −5,5%; demo 1 −2,3%, demo 2 −3,5%. Una settimana da −5% per F5 è successa 21 volte su 208 nel 2021-2024. **Cosa abbiamo capito**: il demo paga a G1 un funding circa 2,3 volte quello vero sulle stesse monete (`gate2/reports/2026-12-28.md`), quindi abbellisce i risultati; proposta di passare i conti paper ai dati del mercato vero (backlog P69). Allocatore: F5 resta in testa, le due versioni non si distinguono. Programma 5: N-001 319, N-002 319, N-003 218 su 400.
* **28 dicembre, 08:07 UTC**: riavvio con l'ok del proprietario. I dieci conti paper lavorano ora con i dati del mercato vero e hanno comprato fra le 08:08 e le 08:12 la decisione di oggi (17-60 ordini, 0 rifiutati, nessuna moneta mancante; sul demo ne mancano 4-9); accesi F5 con la tendenza solo sulle comprate e gli ordini sotto il prezzo (primi 23 e 46 ordini su 100 monete, le altre nei giri dopo); i due gemelli sul demo hanno continuato senza ricomprare (`ops/results/0896`, `0897`). Nessun allarme, conto vero spento, DRY_RUN vero.
* 28 dicembre, 08:17: giro a posto (33 articoli da 21 fonti su 25), nessun allarme. Scout: idee 332-334, parte la prova 307 (l'ultima ora della borsa americana). **Correzione su «14 volte su 18» dei fatti gravi**: anche le monete con una notizia buona sono scese contro il Bitcoin (−4,6% su 24 casi), quindi una buona parte è la debolezza di tutte le monete piccole: va confrontato con le stesse monete in giorni qualunque, non con il 50%.
* 28 dicembre, 09:00 circa: **prova 307 no**. Cosa abbiamo capito: nell'ultima ora della borsa americana il Bitcoin prosegue nel verso della giornata (+0,09% a operazione da quando ci sono i fondi a leva, quasi zero prima) e nell'ora dopo torna indietro (−0,15%): la pressione c'è, ma è più piccola delle spese (0,12%). Con le nostre commissioni un'operazione di un'ora sul Bitcoin non paga.
* 28 dicembre, 12:17: giro a posto (63 articoli da 19 fonti su 25), nessun allarme. I conti paper sui dati del mercato vero hanno finito il primo acquisto: ordini eseguiti a limite 16 su 18 (G1 con la tendenza) fino a 57 su 57 (G11), nessuna moneta mancante; gli ordini sotto il prezzo entrano 10 secondi dopo l'ora, 94 su 100 monete (6 sotto il minimo), nessun acquisto ancora.
* 28 dicembre, 13:46: **parte la prova 291** a tavolino (la regola di F5 sui contratti di Binance su azioni, fondi e materie prime): 79 contratti ammessi, 16 comprati e 15 venduti, entrata alle 15:00 UTC. Nessun annuncio di frazionamenti. **Capito prima di partire**: su questi contratti Binance paga i dividendi come un funding in più; QQQ e Broadcom finivano fra i comprati (39% del conto) solo per il dividendo del 21 dicembre. Tolti dal segnale prima di vedere qualsiasi risultato.
* 28 dicembre, 16:17: giro a posto (76 articoli da 21 fonti su 25), nessun allarme, test verdi. Conti paper sul mercato vero alle 16:10: da −0,1% (F5) a +1,9% (G1 con la tendenza); demo 1 1.038,94, demo 2 970,07.
* 28 dicembre, 20:17: giro a posto (47 articoli nuovi da 20 fonti su 25), nessun allarme. Scout: idee 335 e 336, parte la prova 308 (vendere sulle fiammate delle monete appena quotate).
* 28 dicembre, sera: **prova 308 no**. Cosa abbiamo capito: sulle monete appena quotate vendere durante la fiammata è meglio che a un'ora qualunque (quasi due punti a operazione), ma una fiammata su quattro o cinque continua per un altro 30% e pareggia i conti. Insieme alla 305 e alla 306: comprare nel crollo paga, nella fiammata non pagano né chi compra né chi vende.
* 29 dicembre, 00:17: giro a posto (33 articoli da 21 fonti su 25; raccolta più lenta del solito, circa sei minuti), nessun allarme.
* **29 dicembre, giro delle 04:17**: ribilancio senza rifiuti (`ops/results/0898`, `0899`); dalle 02:58 alle 03:02 UTC il server del demo di Binance non ha risposto, allarme chiuso da solo; i conti paper sul mercato vero non se ne sono accorti. Raccolta 22 fonti su 25; fatti gravi: segnata 1000XEC giù (portafoglio ufficiale violato). **La migliore notte da quando si confronta**: conti paper sul mercato vero da +2,3% (F5) a +5,9% (G1 con la tendenza) dalla partenza; demo 1 1.059,21, demo 2 997,85 (+2,9% da ieri mattina). Misure: fatti gravi +1,12% a caso (t 0,48, «non serve», si continua fino a 80), voce 14 −0,69 punti, F5 e G11 metà e metà dal 15 dicembre −3,23% (F5 −6,08%). **Monete di tendenza, 29 casi: chi le vende guadagna +4,75% in tre giorni (t 2,18, ne serve 2,79)**; il giudizio comincia da 30 casi.
* **29 dicembre, mattina: errore mio, corretto.** In dashboard i conti paper nuovi (due giorni) avevano preso il posto di quelli di sempre: il proprietario vedeva F5, G1, G11 e G1 neutra «azzerati». Niente era perso (F5 11.542 dollari, +15,4%). Ora un conto solo per strategia: storico e importi originali, che dal 28 dicembre proseguono con i conti sui prezzi veri. Nella tabella dei mesi dei conti nuovi mancavano i giorni dal 14 al 27 dicembre (G1 +3,7% invece di −1,1%). Aggiunti i mesi 2021-2024 di F5 con la tendenza solo sulle comprate e dei due conti con gli ordini sotto il prezzo.
* **29 dicembre, 06:13: secondo errore mio, di processo.** F5 con la tendenza solo sulle comprate (prova 302) e i due conti con gli ordini sotto il prezzo (prova 305) sono entrati nel paper il 28 dicembre senza aprire prima il 2025-2026. Il revisore e le regole dicevano di non aprirlo perché parenti l'avevano già visto; andava detto al proprietario e la strategia doveva aspettare. Le altre versioni con la tendenza sono in regola (aperture del 19 e 20 dicembre, prima del paper). Ora il calcolo è in corso e decide: chi non passa si propone di toglierlo. Da oggi un test ferma ogni strategia nuova senza l'apertura scritta.
* **29 dicembre, la regola di pietra**: ogni strategia nuova è indipendente e non vede né gli anni né i risultati delle altre. Verificato: nei calcoli era già così (prove 184-308 ferme al 2024), nella scrittura delle idee no: chi cercava idee leggeva il registro con i risultati, e gli incarichi della sessione gli passavano le lezioni delle prove precedenti. Da oggi parte pulito, con i soli nomi per evitare doppioni; un blocco nel codice ferma le altre letture e un test controlla le regole dalla prova 309.
* **29 dicembre, il voto minimo resta lo stesso**: l'esame delle crypto non conta più le altre prove (decisione del proprietario, `ASTICELLA.md` sezione 8). Riconteggio delle 765 varianti già in archivio: ora passano 188 invece di 53, ma quasi tutte sono F5, G1 e le loro parenti; le prove che non somigliano a F5 o G1 e passano sono sette (70, 157, 159, 161, 211: funding coperto o eventi, rendono dal 6 al 14% l'anno; 293; 305, già nel paper). **Cosa abbiamo capito**: il conto delle altre prove non nascondeva nessuna strategia nuova. La regola di pietra vale ora anche per le azioni.
* **29 dicembre, periodo chiuso della prova 302: passa.** F5 con la tendenza solo sulle comprate, 30 dicembre 2024 - 27 dicembre 2026: +1.474% (2025 +255%, 2026 +338%), Sharpe 2,58 (minimo 1,25), discesa −31,0% (limite −56,3%), stop solo sulle chiusure orarie. Resta nel paper. **Cosa abbiamo capito**: nel 2021-2024 era pari o meglio della tendenza sui due lati, nel 2025-2026 è molto peggio (+3.803% i due lati): il filtro sulle vendute in quegli anni serviva. F5 da sola +220%. Mesi in dashboard.
* **29 dicembre, periodo chiuso della prova 305: male.** Ordini sotto il prezzo, 4 ore: −3,1% in due anni (2025 −24,9%, 2026 +29,0%), **bocciata**. Ordini sotto il prezzo, 24 ore: +73,8%, passa il criterio scritto, ma il 10 ottobre 2025 alle 21 UTC tutti e 100 gli ordini erano eseguiti e ai minimi dell'ora il conto era sotto zero (−132%): su un conto vero sarebbe stato quasi di sicuro liquidato (prezzo di riferimento e minuti non controllati). **Cosa abbiamo capito**: comprare chi vende per forza paga nei crolli normali; nel crollo vero compra tutto insieme e perde tutto. È quello che il 2025-2026 aperto prima del paper avrebbe detto subito: l'ordine del proprietario era giusto. Si propone di toglierle dal paper tutte e due.
* 29 dicembre, 07:25: la folla che paga, prima settimana che conta (21-27 dicembre, al 200%): −3,18% contro −2,66% di F5, differenza −0,52 punti. Nessun segno che altri seguano F5 (ultime 26 settimane −47.711 ± 49.141 USDT). Programma 5: N-001 323, N-002 319, N-003 219 su 400. Primo giorno dei conti paper sul mercato vero in `CONFRONTO.md`.
* 29 dicembre, 08:17: giro a posto (68 articoli da 20 fonti su 25), nessun allarme. Primo giro dello scout con la regola di pietra: idee 337-339, parte la prova 309 (i compagni di notizia). Il blocco nel codice ha retto; fermava anche due cose lecite (la riga nel diario delle idee e una ricerca in un file di codice), corretto. Alle 06:41 il conto «ordini sotto il prezzo, 24 ore» ha fatto il suo primo acquisto.
* 29 dicembre, mattina: **prova 309 no**. Cosa abbiamo capito: dopo l'impennata di una moneta le compagne di notizia non tornano giù in modo utile (vendute −16% l'anno, di cui il 2021 da solo −83%); i crolli isolati sono troppo rari (circa 70 l'anno) per comprare le compagne.
* 29 dicembre, 12:17: giro a posto (68 articoli da 21 fonti su 25), nessun allarme, test verdi. Conti paper sul mercato vero da +0,6% (G11) a +5,9% (G1 con la tendenza); demo 1 1.061,70, demo 2 997,78. «Ordini sotto il prezzo, 24 ore» ha due monete in mano (+0,5%).
* 29 dicembre, 16:17: giro a posto (92 articoli da 20 fonti su 25), nessun allarme, test verdi. Conti paper sul mercato vero da +0,1% (G11) a +6,6% (G1 con la tendenza); demo 1 1.056,50, demo 2 986,91.
* 29 dicembre, 20:17: giro a posto (89 articoli nuovi da 20 fonti su 25), nessun allarme, test verdi. Conti paper sul mercato vero da +0,8% (G11) a +10,4% (G1 con la tendenza); «ordini sotto il prezzo, 24 ore» −0,5% con quattro monete in mano. Scout: idee 340-342, parte la prova 310 (la rottura dell'escursione di ieri).
* 29 dicembre, sera: **prova 310 no**. Cosa abbiamo capito: comprare la rottura in giornata rende davvero di più nei mesi in cui il Bitcoin sale (+1,5/+3,7% al mese) ma lo restituisce in quelli in cui scende (−0,7/−4,0%): è il mercato con molte spese in più, non un motivo proprio di guadagno. In A un solo acquisto (Dogecoin, 28 gennaio 2021) vale 18 dei 24,6 punti.
* 29 dicembre, 21:10: **il disco pieno della sessione delle azioni** (sua nota in `stock/backlog.md`, girata dal proprietario): con Python 3.13 l'avvio costruiva numpy, pandas e aiohttp dai sorgenti, si interrompeva e lasciava 300 MB ogni volta (1.627 cartelle, 22 GB). Corretto l'avvio comune: solo pacchetti già pronti, cartella temporanea propria tolta alla fine e all'avvio dopo. Provato davvero con le due versioni di Python: 14 e 9 secondi, zero avanzi. Qui 34 GB liberi; la macchina del bot non c'entra.
* 29 dicembre, 21:18: **tolti dal paper «Ordini sotto 4 ore» (1.000,00 USDT, mai comprato) e «Ordini sotto 24 ore» (994,37 USDT, −0,56%)** con il sì del proprietario; niente riavvio. In dashboard sezione «Tolte dal paper», storico intatto. Nuova ricerca su sua richiesta: altre idee con ordini in attesa.
* 29 dicembre, 21:50: **un buco nella regola di pietra, trovato e chiuso.** Lo scout ha aperto il file delle regole della prova 305, che riporta i numeri di prove parenti (anche del 2025-2026), e l'ha dichiarato. Il blocco ora ferma anche i documenti vecchi dei programmi 5, 6 e 7 (restano leggibili solo le regole dalla prova 309). Le sue due bozze (311 e 312) non si usano: le idee restano, i numeri delle regole li riscrive chi non ha visto niente.
* 29 dicembre, 21:54: spegnimento confermato dalla macchina: i due conti con gli ordini sotto il prezzo fermi dalle 20:26 e dalle 20:50, tutti gli altri aggiornati alle 21:26, bot acceso, nessun allarme. In verifica le prove 311 e 312.
* 29 dicembre, 23:30: **prova 312 no** (ordine in attesa dove scatta la liquidazione dei compratori a leva appena entrati, 2022-2024). +7,4% e +9,3% l'anno, t robusto 1,16 e 1,47 contro 3. Cosa abbiamo capito: la massa di contratti appena aperti **non** dice dove il prezzo rimbalza; un ordine lontano qualunque, senza leva nuova, rende di più a entrata (1,07% contro 0,71%; 0,55% contro 0,46%), e le liquidazioni si vedono davvero solo in un'entrata su tre. Più di due terzi del guadagno di A vengono da un solo acquisto (PNUT, 13 novembre 2024). La 311 è in calcolo.
* 29 dicembre, 23:50: **prova 311 no** (ordine in attesa agganciato al prezzo a pronti, 2021-2024): in perdita in tutti e quattro gli anni, t robusto da −1,57 a −6,87. Cosa abbiamo capito: quando il future si stacca del 2% o del 4% dal prezzo a pronti **ha ragione il future**: nell'ora dopo è il prezzo a pronti a scendere (−2,1% e −3,8% in media), quindi lo stacco si chiude dalla parte sbagliata. Le ore in cui si riempiono più di 20 monete insieme fanno quasi tutta la perdita (A −0,59% a entrata contro +0,12% nelle altre). Una mia scelta sul prezzo d'uscita era troppo severa e toccava fino a metà delle uscite: rimisurata, il no resta.
* 30 dicembre, giro delle 00:17: raccolta e controlli fatti, test di GitHub verdi, bot acceso, nessun allarme acceso. Dopo la mezzanotte: primo demo (G1) 1.070,82 USDT (+7,1%), secondo demo (F5 con la tendenza e il tetto) 1.007,50 (+0,8%); conti paper dal 28 dicembre: G1 con la tendenza +9,9%, F5 con la tendenza +8,7%, solo comprate +7,5%. Nessun agente pesante fino alle 01:45.
* 30 dicembre, 02:35: **prova 313 no** (ordini d'acquisto molto sotto il prezzo sulle monete quotate da 3 a 30 giorni, 2021-2024): +13,8% e +26,0% in quattro anni, t robusto 1,25 e 1,73; la seconda versione nel 2022 ha 29 acquisti contro i 30 chiesti e non si giudica. Cosa abbiamo capito: chi vende gettoni ricevuti gratis **non** lascia un guadagno in più a chi compra in basso; lo stesso ordine su monete con più di sei mesi rende uguale o di più a entrata, e quando in quell'ora scende anche il Bitcoin si perde. Trovata per strada la moneta T che manca dai dati della ricerca (backlog P71). La 314 è in verifica.
* 30 dicembre, 03:20: **prova 314, la variante B passa l'esame sul 2021-2024** (ordine in attesa 10% sotto dove la moneta dovrebbe stare seguendo le altre, uscita a metà strada o dopo 4 ore): +13,7 / +3,7 / +10,8 / +17,2%, +53,1% in quattro anni, Sharpe 2,06, t robusto 3,96, discesa ai minimi 6,7%. A (7%) e C (con il Bitcoin) non arrivano al t da 3. Cosa abbiamo capito: agganciare l'ordine alle altre monete quasi triplica il guadagno a entrata (1,70% contro 0,60%): paga chi vende di fretta **una sola** moneta, non chi vende tutto il mercato. Ora la revisione separata; il 2025-2026 resta chiuso.
* 30 dicembre, 03:55: **revisione della prova 314 B: PASS tecnico**. Rifatta identica con un secondo programma; 538 acquisti rifatti sugli scambi veri (+47/+65% contro +53,1%); 36 versioni vicine su 36 passano. Due limiti veri: funziona solo se l'ordine si sposta ogni minuto (con un minuto di ritardo non passa più) e il paper di oggi non saprebbe misurarla. Criterio per il 2025-2026 scritto e committato prima di aprire.
* **30 dicembre, giro delle 04:17**: ribilancio senza rifiuti (`ops/results/0901`, `0902`); nessun allarme, disco 58 GB liberi. Raccolta 19 fonti su 25; fatti gravi: segnata SKYAI giù (il più grande possessore ha mandato alle borse il 12,6% dei gettoni). Conti paper sul mercato vero dalla partenza del 28 dicembre: F5 con la tendenza +11,0%, G1 con la tendenza +10,5%, solo comprate +8,8%, G1 a metà +6,2%, F5 +4,9%, G1 +4,7%, G1 neutra +4,7%, G11 +2,1%; demo 1 1.064,52, demo 2 1.017,18. Misure: **fatti gravi, 47 casi: +2,08% a caso** (62% giusti, ma t 0,92: «non serve», si continua fino a 80); voce 14 −0,69 punti (t −1,13); F5 e G11 metà e metà dal 15 dicembre −2,55% (F5 −3,86%). **Monete di tendenza, 30 casi: chi le vende guadagna +5,14% in tre giorni, 22 volte su 30** (t 2,52 con i giorni insieme, ne serve 2,76): in corso, vicino. Una svista: la misura dei fatti gravi (solo medie) è partita prima del commit della voce 14; nessun prezzo di oggi è stato guardato.
* 30 dicembre, 06:35: **prova 314 B, 2025-2026 aperto una volta sola: NON PASSA** (4 punti su 5 mancati). Netto −0,6% in due anni (2025 −5,8%, 2026 +5,5%), Sharpe 0,02 contro 1,03 chiesto, discesa ai minimi 12,4% contro 10,1%, con l'uscita prudente −5,4%. Non va nel paper. Cosa abbiamo capito: (1) il guadagno a entrata è passato da 1,70% a 0,01% con quasi il triplo delle occasioni l'anno: il segnale scatta più spesso e vale meno; (2) il 10 ottobre 2025 si sono riempiti 80 ordini, 46 posizioni insieme, −11,2% in un giorno: quando crolla tutto, la moneta che «cade da sola» non è sola; (3) le ore con più di 20 riempimenti perdono 2,8% a entrata, le altre guadagnano 0,3%. Togliere quelle ore sarebbe una prova nuova, e questo periodo per l'idea è consumato. Fonte `research/programma7/RISULTATI_TRECENTOQUATTORDICESIMA_CHIUSO.md`. In scrittura le regole della 315 e della 316.
* 30 dicembre, 06:42, domanda del proprietario («perché F5 tetto demo e paper ieri hanno avuto profitti diversi?»): il 29 dicembre, da mezzanotte a mezzanotte (`docs/state.md`), F5 con la tendenza e il tetto al 50% fa +3,8% sul conto paper con i dati del mercato vero, +2,0% sul secondo demo, **+1,9% sul gemello paper che usa i dati del demo**: stesso codice, stesso risultato, quindi la differenza viene dal demo. Sul demo mancano 4 monete su 17 (ELSA, EVAA, FF, MMT; `ops/results/0896`), il 24% dell'esposizione. Rifatto moneta per moneta (pesi della ricerca del 28 dicembre, prezzi di Gate.io, PORTAL dal pronti di Binance): le quattro valgono circa +2,7 punti (FF venduta +3,5, MMT comprata +1,1, EVAA +0,2, ELSA −2,1), le altre 13 circa +1,7; in tutto 4,4 contro il 3,8 vero, quindi è una stima. Cosa abbiamo capito: il demo misura gli ordini, non il guadagno (backlog P54); lo scarto va nei due versi (il 26 dicembre il demo +0,7% e il paper −0,4%).
* 30 dicembre, 06:57: **prova 315 no** (ordini in attesa nell'ora prima o dopo il pagamento del funding, solo se vale almeno 0,10%; 2021-2024): −13,5%, −45,0% e −16,4% in quattro anni, nessun t positivo. Cosa abbiamo capito: (1) dopo il pagamento il prezzo **continua** invece di tornare indietro (825 stop contro 714 obiettivi); (2) chi aspetta prima e resta oltre il pagamento guadagna qualcosa al lordo ogni anno, ma poi è lui a pagare il funding e le spese; (3) lo stesso ordine due ore dopo, senza nessun pagamento, perde anche lui: un ordine lontano di «un'ora normale» non basta. La verifica prima del calcolo ha trovato un errore che guardava avanti (i dati della giornata non ancora chiusa per i pagamenti di mezzanotte), corretto prima dei numeri. Degli ordini in attesa resta in coda l'idea 349 (sblocchi di gettoni).
* 30 dicembre, 07:32: **trovato un buco nei dati della ricerca** (verifica della prova 316): cinque giorni del 2022 senza candele per una cinquantina di monete, che così restavano fuori dalla scelta per due mesi. Riempito in memoria e rifatto il passato: F5 nel 2022 da +57,9% a +55,1%, G1 da +50,3% a +47,1%, G11 da +85,6% a +82,3%; sui quattro anni lo Sharpe si muove di 0,01. Nessun verdetto cambia; si corregge una volta sola con le altre due correzioni ai dati (backlog P60, P71, P72). Fonte `research/miglioramenti/misure_f5/buco_2022.json`.
* 30 dicembre, 07:38: **prova 316 no da sola** (comprare le monete salite e vendere quelle scese, peso secondo il volume; 2021-2024): a un giorno −60%, con il tetto −65%, a **sette giorni +175%** (+72,9 / +49,7 / +17,8 / −9,8%, t robusto 2,39, discesa −37%). Cosa abbiamo capito: il movimento di un giorno non continua e le spese (fino al 25% l'anno) lo affondano; quello di una settimana sì, ma ogni anno meno. Per la regola delle compagne la versione a sette giorni si prova accanto a F5 e G1 (prova 318, regole scritte prima della miscela).
* 30 dicembre, 07:42: **prova 318 no** (la 316 a sette giorni al 20% accanto a F5, a F5 con la tendenza e a G1): lo Sharpe sale (F5 da 2,04 a 2,17), ma meno che con un 20% di Bitcoin (2,20) e non più che con le stesse settimane mescolate a caso (percentile 55, serve 95). Cosa abbiamo capito: non assomigliare a F5 non basta per aiutarla, serve guadagnare quando F5 perde. Il 2025-2026 resta chiuso.
* 30 dicembre, 07:49: **prova 317 no** (la «salienza»: comprare le monete con i giorni vistosi in giù, vendere quelle con i giorni vistosi in su; 2021-2024): −28,8%, −12,2% e +4,2% in quattro anni, nessun t sopra 0,4. Cosa abbiamo capito: chi guarda solo i giorni vistosi non sbaglia abbastanza, nelle 100 monete più scambiate, da pagare le spese; pesare i giorni vistosi perde meno che guardare il rendimento semplice (da −41% a −58%), ma non basta; l'unico anno buono è il 2022. Corretto anche un formato di file della 316 che faceva fallire un test (la prima colonna ora è il giorno).
* 30 dicembre, 08:05: **prova 319 no** (ordine d'acquisto a scatto sul massimo di sempre, da sola e accanto a F5, F5 con la tendenza e G1; 2021-2024): −7,0%, +68,7% e −4,7% in quattro anni, quasi tutto nel 2021; senza le 5 operazioni migliori anche la versione buona perde. Cosa abbiamo capito: (1) il motivo dichiarato c'è (sul massimo di sempre rende più che su un massimo di 90 giorni: −7/+69/−5% contro −18/−12/−19%), ma i casi sono troppo pochi e il funding ai massimi costa il 17-22% del conto nel 2021; (2) accanto a F5 non serve, perché sta ferma proprio quando servirebbe; (3) dopo uno stop il prezzo, un'ora dopo, sta in media l'1,4-2,9% più su: uno stop stretto su una rottura vende spesso nel punto peggiore.
* **30 dicembre, giro delle 08:17**: raccolta 20 fonti su 25, nessuna chiusura nuova di perpetui (l'ultima, FLEX, è un contratto azionario), nessuna moneta nuova; test di GitHub verdi (669cc6b), monitor verde, battito delle 08:17, nessun allarme. Conti sul mercato vero dal 28 dicembre: F5 con la tendenza +12,9%, G1 con la tendenza +10,7%, solo comprate +10,3%; demo 1 1.073,87, demo 2 1.033,72. Proposta del giorno: prove 320 (compratori turchi) e 321 (rottura in giornata su Bitcoin ed Ether), regole in scrittura.
* 30 dicembre, 08:44: **prova 320 no** (vendere le monete con il volume in lire turche esploso, comprare le opposte; 2021-2024): −31,2%, +10,6% e −31,8% in quattro anni, t robusto al massimo 0,56. Cosa abbiamo capito: il volume in lire dice qualcosa in più di quello in dollari (lo stesso conto con i dollari perde di più), ma non abbastanza da pagare le spese, e il poco guadagno viene dalle monete comprate, non da quelle vendute: la folla turca non è una folla da vendere. Con un giorno di ritardo anche la versione migliore perde.
* 30 dicembre, 08:46: **prova 321 no da sola** (rottura dell'area di rumore in giornata su Bitcoin ed Ether, 2021-2024): netto l'anno −42,9% e −47,8% con la giornata dalle 00:00, **+6,0% con l'orario di New York** (−9,4 / +5,7 / +26,9 / +0,9%, t 0,98). Cosa abbiamo capito: il movimento fuori dal normale continua davvero (lordo +25-30% l'anno in tutte e tre), ma entrare e uscire a mercato mille volte l'anno costa fino al 75%; nelle ore di borsa americana il lordo è lo stesso con un quarto degli scambi. Con 30 minuti di ritardo sparisce anche quello. Per la regola delle compagne la versione di New York si prova accanto a F5 e G1 (prova 322).
* 30 dicembre, 08:46: **prova 322 no** (la 321 con l'orario di New York al 20% accanto a F5, F5 con la tendenza e G1): Sharpe di F5 da 2,04 a 2,07, contro 2,20 con il 20% di Bitcoin. Cosa abbiamo capito, con la 318 e la 319: una compagna che non somiglia a F5 ma rende poco non serve; per battere il 20% di Bitcoin deve guadagnare **nelle settimane in cui F5 perde**, e nessuna delle tre lo fa.
* 30 dicembre, 11:17, tre richieste del proprietario: (1) **cercare idee non si chiede più**, in ogni area: regola in `REGOLE_COMUNI.md` e un controllo che ferma la risposta se finisce chiedendolo (20 test); la sessione delle azioni era ferma su «strategie che guadagnano quando la borsa scende», in attesa di lui; (2) nasce il **regista** (strategy-combiner), che usa insieme le strategie già nel paper: prima prova delle crypto la 323; (3) i due conti con gli ordini sotto il prezzo **tolti anche dalla dashboard** (restavano in fondo e fra i pulsanti; dati e storico salvati). Prova nel browser riuscita, tutti i test verdi (3.633).
* 30 dicembre, 11:24: **prime misure del regista** (`research/insieme/misure_323.json`, solo 2021-2024, al 300%): la migliore da sola è F5 con la tendenza solo sulle comprate (226% l'anno, discesa −34%); F5 e G1 perdono insieme in 67 settimane su 208 e in quelle settimane guadagnano in media **solo gli eventi** (+0,5%, 63% delle volte); unendo i conti si annulla solo l'1,2% delle posizioni e il 9% delle spese. Regole della prova 323 scritte prima di ogni conto insieme: tre versioni. Il messaggio alla sessione delle azioni è arrivato (11:21 UTC).
* 30 dicembre, 12:08: **prova 323 no** (il regista: tutte le strategie del paper in un conto solo, 2021-2024, 300%): 163% l'anno con discesa −24,3% (A), 137% / −35,7% (B, solo dove sono d'accordo), 148% / −23,0% (C, meno leva quando il conto è agitato), contro 226% / −34,3% della migliore da sola. Cosa abbiamo capito: (1) insieme il conto è più tranquillo ma guadagna meno, perché le versioni senza la tendenza tirano giù quelle con; (2) le regole furbe non battono le semplici parti uguali (Sharpe 2,57); (3) gli eventi rifatti giorno per giorno valgono 23% l'anno e Sharpe 1,14, non 3,52, e occupano posto. Da dire: il regista ha rimesso 110 file orari del 2021-2024 senza chiederlo prima e ha cancellato due volte righe di sola parità dal registro delle varianti, poi riscritte (nessuna variante persa). Prossima: solo le versioni con la tendenza, una per famiglia (324).
* **30 dicembre, giro delle 12:17**: raccolta 21 fonti su 25, nessuna chiusura nuova di perpetui, nessuna moneta nuova; test di GitHub verdi (acd0bf0), monitor verde, battito delle 12:19, nessun allarme. Conti sul mercato vero dal 28 dicembre: F5 con la tendenza +13,1%, solo comprate +12,2%, G1 con la tendenza +10,8%; demo 1 1.089,38, demo 2 1.035,05. Prova 324 del regista in calcolo.
* 30 dicembre, 12:25: **prova 324 no** (il regista: F5 e G1 con la tendenza, metà e metà in un conto da 1.000 USDT, 2021-2024): B 201% l'anno e discesa −27,4%, A 209% e −35,0%, contro 226% e −34,3% della migliore da sola. Cosa abbiamo capito, con la 323: mettere insieme le strategie di oggi compra tranquillità (5-10 punti di discesa in meno) e la paga in guadagno (25-60 punti l'anno), perché perdono nelle stesse settimane; a parità di discesa la miscela rende un po' di più della migliore con meno leva (201% contro 167-177%). Per guadagnare **di più** insieme serve una strategia nuova che vinca quando F5 e G1 perdono. Dopo 17 versioni sugli stessi anni il regista si ferma finché non ne entra una.
* 30 dicembre, 12:45, richiesta del proprietario («cerca subito strategie che guadagnano quando F5 perde»): **misurato quando perde F5** (`research/insieme/quando_perde_f5.json`, 208 settimane 2021-2024, al 300%, senza spese). Le settimane peggiori di −5% sono 20 (media −9,1%). In 15 su 20 la perdita viene dalle **vendute**: Bitcoin in media +7,4%, moneta mediana +10,1%, 79% delle monete in salita, dopo quattro settimane già in salita (+12%); tre sole monete vendute che esplodono fanno metà del danno (−13,8% del conto su −26,5%). Nelle altre 5 scende tutto (Bitcoin −4,6%, mediana −6,6%) e perdono le comprate. Quindi la compagna giusta guadagna quando **le monete piccole salgono tutte insieme e alcune esplodono**. Due scout al lavoro.
* 30 dicembre, 12:56: **prova 329 no come quota fissa** (la marea: a metà settimana, se il 75% delle monete sale e batte il Bitcoin di 2 punti, si comprano le piccole contro il Bitcoin fino al lunedì; 2021-2024): +29,7%, +76,9% e +74,9% in quattro anni, la terza con discesa −13,8% e t 2,38. Cosa abbiamo capito: **è la prima idea che guadagna davvero quando F5 perde** (+3,3/+4,5% in media nelle settimane peggiori), e riconoscere la settimana serve (tre volte la media di chi compra ogni giovedì); non passa come compagna perché tenere fermo il 20% del conto per una settimana su quattro rende poco. Da guardare dopo le altre quattro: usarla **solo** quando scatta. Nota: una mia ricerca di testo partita da `research/` ha attraversato per un attimo la cartella dei dati vietata; fermata, nessun dato letto.
* 30 dicembre, 13:04: **prova 328 no** (la rete: ordini d'acquisto a scatto sopra le monete che F5 vende; 2021-2024, 1.000 USDT fissi): −712, −1.262 e −1.717 USDT in quattro anni, negativa in ogni anno e anche nelle settimane in cui F5 perde oltre il 5%. Cosa abbiamo capito: proteggere le vendute una per una costa più di quello che salva, perché quasi tutti gli sfondamenti tornano indietro e prendono lo stop (gli stessi ordini sulle monete comprate perdono meno). La corsa si riconosce guardando **tutto il mercato** (prova 329), non la singola moneta.
* 30 dicembre, 13:05: **prova 330, la più promettente di oggi** (quando una moneta fa 20 punti sul Bitcoin con il triplo del volume, si comprano le 5 che si muovono con lei e sono ferme, contro il Bitcoin; 2021-2024, 1.000 USDT fissi): +1.952, +1.446 e +2.477 USDT, **ogni anno positivo in tutte e tre le versioni**, t robusto 2,15-2,66 (serve 3), discesa −22/−26%. Nelle 21 settimane in cui F5 perde oltre il 5% guadagna in media dall'1,6% al 5,0%. Cosa abbiamo capito: chi resta indietro in un gruppo di monete rincorre quella esplosa nei giorni dopo; nelle settimane più calde però vanno bene anche monete scelte a caso (+3,8%), quindi lì conta soprattutto esserci. Il 60-75% viene dal 2021. Prossimo passo: usarla con la marea **solo quando scattano** e alla stessa leva delle altre.
* 30 dicembre, 13:09: **prova 325 no** (comprare la rottura dei massimi solo nelle 20 monete con il funding più alto; 2021-2024): −78,6%, −32,6% e conto azzerato. Cosa abbiamo capito: è l'assicurazione perfetta e carissima, +7,5% in media nelle settimane in cui F5 perde oltre il 5% e −1,8% a settimana nelle altre, perché chi compra le monete affollate paga un funding più grande di quello che guadagna. La stessa regola sulle monete con il funding **basso** fa +144% (riferimento, idea 377 in coda).
* 30 dicembre, 13:13: **prova 327 no** (comprare la rottura dei massimi solo nelle monete insolitamente ferme; 2021-2024): −32,4%, −18,5% e conto azzerato. Cosa abbiamo capito, con la 325 e la 328: le rotture di **singole** monete guadagnano tutte quando F5 perde (+2,6/+7,5% a settimana) ma perdono sempre un po' nelle altre settimane; quelle che reggono sono le due che guardano **più monete insieme** (la marea e le sorelle).
* **30 dicembre, 13:15: prova 331, la prima miscela che guadagna di più e scende di meno** (le sorelle e la marea accanto a F5, un quinto del conto ciascuna **solo nei giorni in cui scattano**, alla stessa leva; 2021-2024): con F5 152% l'anno e discesa −32% contro 133% e −41% (Sharpe 2,42 contro 2,04); con F5 con la tendenza 235% e −25% contro 209% e −34%; con G1 119% e −37% contro 103% e −44%. Nelle settimane in cui F5 perde oltre il 5% aggiunge 2,7 punti. Non passa tutti i criteri scritti prima: ne mancano due su sette (discesa più profonda di F5 + 20% Bitcoin; contro il caso 90° percentile invece del 95°). Punti deboli: con un giorno di ritardo il vantaggio sparisce (120%), con 1.000 USDT l'8% non si compra, sul 2021-2024 è generoso perché le idee sono nate guardando quelle settimane. Revisione in corso; il 2025-2026 si apre solo se il proprietario vuole.
* 30 dicembre, 13:50: **revisione della 331: numeri veri, ma il vantaggio è meno solido di come sembrava** (`audits/reports/2026-12-30-PROVA_331.md`). Regge: conto rifatto identico, nessuno sguardo nel futuro, 50 versioni vicine su 50 sopra F5, le sorelle battono 300 scelte a caso su 300, con 1.000 USDT e i minimi veri 143% l'anno contro 121% di F5. Non regge: il guadagno in più (t 1,14) viene per il 60% dalla settimana dell'8 febbraio 2021; dal 2022 sono +6,8 punti l'anno con F5 e −1,8 con F5 con la tendenza. Cosa abbiamo capito: le due idee rendono il conto più regolare, non molto più ricco. Il 2025-2026 si apre una volta sola: prima si provano le stesse regole sul 2018-2020, che nessuna delle due ha mai visto (prova 332).
* 30 dicembre, 14:04: **prova 332: le sorelle e la marea non sono confermate** (stesse regole senza ritocchi sul 2018-2020, che nessuna delle due aveva mai visto; coppie in Bitcoin a pronti, costi di allora): sorelle −17,8% in tre anni (+25,7 / −29,9 / −13,7), marea +63,2% (+77,0 / −26,5 / +12,7) ma 50,6 punti vengono da una settimana sola. Cosa abbiamo capito: (1) il segnale della marea riconosce davvero le settimane buone (+1,71% contro −0,34% di chi entra ogni giovedì), ma i guadagni sono pochi colpi grossi e non un reddito; (2) le sorelle scelgono meglio del caso anche lì, ma in anni normali non basta a pagare le spese; (3) **un controllo su anni mai visti costa un'ora e ha evitato di consumare il 2025-2026**: da oggi è scritto nel metodo per ogni idea che usa solo prezzo e volume. Le due idee si chiudono come scritto prima.
* 30 dicembre, 14:17: **prova 333 no** (comprare il più forte fra Ether e Bitcoin e vendere l'altro): 2021-2024 −2,1%, −23,8%, −1,6%, dopo un 2018-2020 molto buono (+53/+143%). Cosa abbiamo capito: la rotazione lenta fra i due c'è stata fino al 2022 e poi è finita; e quando F5 perde l'Ether non corre più del Bitcoin, sono le monete **piccole** a farlo (la strategia perde l'1,5-2,1% proprio in quelle settimane).
* 30 dicembre, 14:22: **prova 334 no** (la marea del volume: comprare le 20 monete più scambiate contro il Bitcoin quando la quota di volume passa a loro, e il contrario): 2021-2024 +11%, +19%, −1% con discese del 40-54%, dopo un 2018-2020 da +70/+108%. Cosa abbiamo capito, con la 333: le rotazioni lente fra Bitcoin e altre monete pagavano fino al 2020-2022 e poi si sono spente; il volume non dice niente in più del prezzo (il segnale sul prezzo fa uguale o meglio).
* 30 dicembre, 14:24: **prova 335 no** (comprare o vendere Bitcoin ed Ether secondo gli acquisti a mercato di tutte le monete): composto 2021-2024 +11%, −37%, +43%, discesa fino al 68%, e nelle settimane brutte di F5 non aiuta. **Il bilancio delle compagne di oggi**: dieci prove (325, 327-335: otto idee, una miscela e un controllo sugli anni vecchi), nessuna passa. Cosa abbiamo capito: (1) chi guadagna quando F5 perde esiste (rotture nelle affollate +7,5%, sorelle, marea), ma lo paga nelle altre settimane o vive di pochi colpi; (2) misurato chi tiene meglio nelle 21 settimane in cui F5 perde oltre il 5%: F5 −9,2% in media, **F5 con la tendenza −6,3%**, G1 con la tendenza −5,0%, e la tendenza rende uguale o di più anche nelle settimane buone (+5,6% contro +5,3%). La cura migliore trovata finora è già nel paper e sul secondo demo.
* **30 dicembre, giro delle 16:17**: raccolta 21 fonti su 25, nessuna chiusura nuova di perpetui, nessuna moneta nuova; test di GitHub verdi (5fe3a4e), monitor verde, battito delle 16:20, nessun allarme. Conti sul mercato vero dal 28 dicembre: F5 con la tendenza +13,6%, solo comprate +12,3%, G1 con la tendenza +12,2%; demo 1 1.093,88, demo 2 1.024,78.
* 30 dicembre, 17:18: **la dashboard nuova** (richiesta del proprietario, «tipo Jarvis»): si apre scura, in cima il riassunto a parole che si può ascoltare, la ruota del giorno e la classifica di tutte le strategie; le schede, i grafici e i pulsanti di prima ci sono tutti. Pagina «Agenti» per crypto e azioni: chi lavora, come si passano il lavoro, il ripasso delle ultime 24 ore, la strada di ogni prova. Cosa abbiamo capito: i titoli dei salvataggi bastano a ricostruire il lavoro di otto agenti (1.015 in dieci giorni), senza pubblicare niente di nuovo. 3.642 test verdi.
* **30 dicembre, giro delle 20:17**: raccolta 21 fonti su 25, nessuna chiusura nuova di perpetui, nessuna moneta nuova; test di GitHub verdi (a6fed73), monitor verde, battito delle 20:20, nessun allarme. La dashboard nuova è online dalle 17:30 (commit bf7376e). Conti sul mercato vero dal 28 dicembre: F5 con la tendenza +13,0%, solo comprate +11,2%, G1 con la tendenza +8,7%; demo 1 1.063,02, demo 2 1.015,30. Scout della sera partito.
* 30 dicembre, 20:37: **prova 337 no** (vendere le monete quotate da sei mesi a due anni, comprare le più vecchie): composto 2021-2024 −17%, −11%, −47%. Cosa abbiamo capito: le monete giovani rendono meno solo dopo il 2021; negli anni di festa sono proprio loro a salire di più, quindi chi le vende perde nelle stesse settimane di F5 (−1,2/−2,5% in media). Resta la tabella con la data di nascita a pronti di 360 monete, utile ad altre idee.
* 30 dicembre, 20:38: **prova 336 no** (nei giorni in cui la moneta di mezzo perde il 7%, comprare le 10 cadute di più e vendere il Bitcoin): composto 2021-2024 +18%, +37% (con l'ordine in attesa), −17%; 2022 e 2024 in perdita. Cosa abbiamo capito: (1) dopo un giorno nero rimbalza tutto il mercato, e scegliere le più cadute non aggiunge niente (+0,30% a paniere contro +0,46% di chi le compra tutte); (2) l'ordine in attesa 3% sotto rende più dell'acquisto a mercato in tutti gli anni tranne il 2021 e il 2023, ma non basta; (3) è fra le poche che non perdono quando perde F5 (+0,2/+0,35% a settimana), troppo poco per aiutarla.
* 30 dicembre, 21:05: **la dashboard, secondo giro** (richiesta del proprietario): i Dettagli rifatti con l'elenco a sinistra e una strategia alla volta, il confronto fra tutte spostato lì, niente doppioni nella prima pagina, uguale per le azioni; la pagina «Domande» con quello che aspetta lui (`domande/`). Il miglioratore era fermo dal 25 novembre: da oggi un passo al giorno, il primo è la prova 338. Decisione: chi passa il 2021-2024 si apre in automatico; si apre anche F5 con le sorelle e la marea (331).
* 30 dicembre, 21:07, domanda del proprietario («7% contro 1%: ha senso tenere il demo?»): dalla notte del 28 dicembre F5 con la tendenza e il tetto al 50% fa **+13,0%** nel paper con i dati del mercato vero, **+4,2%** nel gemello che usa i dati del demo, circa **+5,1%** sul secondo demo (da 966 a 1.015 USDT). Demo e gemello vanno insieme: il codice è fedele, a cambiare è il mercato del demo (4 monete su 17 che non ci sono, prezzi e funding suoi). Il 7% della dashboard comprende anche la prima settimana, con il paper vecchio. Proposta: demo accesi solo come prova degli ordini, fuori dalla classifica; aspetta la sua risposta (`domande/crypto.json`).
* 30 dicembre, 21:15: **le risposte si danno con un tocco** (richiesta del proprietario): la pagina «Domande» le salva su Firebase, il lavoro di GitHub le porta in `domande/risposte.json`, la sessione le legge a ogni giro. Manca un passo suo: pubblicare la regola. Finché non c'è, la frase si copia come prima.
* 30 dicembre, 21:28: **prova 338 (miglioratore) no**: F5 con la tendenza vendendo Bitcoin ed Ether al posto delle monete che salgono. Cosa abbiamo capito: (1) la cura funziona dove deve (settimane brutte da −8,6% a −4,4%), ma nelle settimane buone costa di più di quello che salva, e dal 2022 l'originale resta meglio; (2) scegliere le monete da togliere con la tendenza non è meglio che
  toglierle a caso; (3) **un giorno di ritardo nei dati fa crollare le due candidate al conto vero da 82-100 volte a 25 in quattro anni**: la freschezza dei dati del lunedì conta più di tante finezze (backlog P74).
* 30 dicembre, 21:59: **aperto il 2025-2026 di F5 con le sorelle e la marea (331): no**, 2 punti su 6. F5 da sola +80,6% l'anno, con le compagne +43,9%, stessa discesa. Cosa abbiamo capito: il conto sul 2018-2020 (prova 332) aveva avvisato giusto; una compagna che vive di poche settimane del 2021 non regge. **Prime due risposte del proprietario arrivate dalla dashboard** (regola di Firebase pubblicata da lui): demo fuori dalla classifica, pubblicazione separata sì.
* **31 dicembre, giro delle 00:17**: raccolta 21 fonti su 25, nessuna chiusura nuova di perpetui, nessuna moneta nuova; test di GitHub verdi (cbe7dfc), monitor verde, battito delle 00:22, nessun allarme. La classifica senza i demo e le risposte con un tocco sono online (9fc3625). Conti sul mercato vero dal 28 dicembre: F5 con la tendenza +14,3%, solo comprate +12,8%, G1 con la tendenza +9,3%; demo 1 1.080,68, demo 2 1.026,62. Nessuna risposta nuova per le crypto; per le azioni una (il conto insieme, sì).
* **31 dicembre, giro delle 04:17**: ribilancio senza rifiuti (`ops/results/0903`, `0904`); nessun allarme, disco 58 GB liberi, test verdi (89c4632), battito delle 04:24. Raccolta 20 fonti su 25; fatti gravi: segnata TAO giù (furto di 230.000 monete, rete ferma); voce 14: VVV e ZEC a rischio di salire. Conti paper sul mercato vero dal 28 dicembre: solo comprate +16,5%, F5 con la tendenza +15,8%, G1 con la tendenza +10,5%, G1 neutra +9,4%, G1 +9,2%, G1 a metà +9,1%, F5 +9,0%, G11 +5,5%; demo 1 1.113,63, demo 2 1.040,61. Misure: fatti gravi 49 casi +3,46% (t 1,34, «non serve», si continua fino a 80); voce 14 −0,69 punti; F5 e G11 metà e metà dal 15 dicembre +1,09% (F5 −0,22%). **Monete di tendenza: passata la soglia.** 34 casi, chi le vende guadagna +5,00% in tre giorni, 25 volte su 34, t 2,75 (serve 2,68). Cosa abbiamo capito: chi compra una moneta perché è in tendenza arriva tardi, soprattutto se è piccola o è già salita. Prudenza: i giorni diversi sono solo 9, il funding è stimato, il giudizio scritto prima è di lunedì. Revisore chiamato.
* **31 dicembre, 04:50: il «serve» delle monete di tendenza è ritirato.** Il revisore (INCONCLUSIVE) ha rifatto i conti: giusti, ma MAGMA, già finita e senza ancora il file dei prezzi, è passata da 0,38 a 3,57 dollari in 64 ore (controllato sui file di Binance del 27 e del 29 dicembre): con i 38 casi finiti chi vende perde circa il 24,6% a caso. Cosa abbiamo capito: (1) vendere allo scoperto monete piccole senza stop può perdere dieci volte la posizione: la media di 34 casi buoni non lo fa vedere; (2) il paragone col solo Bitcoin premia chi vende qualunque moneta (+3,2% in questi giorni); (3) l'avevo scritto al proprietario troppo presto: da oggi la misura dice «serve» solo di lunedì e con tutti i casi finiti contati. MAGMA non è in nessuno dei nostri conti.
* **31 dicembre, 07:21: controllo della sessione delle azioni** (richiesta del proprietario: «stessi processi, protocollo, agenti e modi di lavorare»), sui fatti e non sulle parole (`scripts/parita_aree.py`, `docs/parita_aree.md`). Regge: 183 prove su 185 degli ultimi 14 giorni hanno le regole salvate prima del risultato (le due mancanti, 208 e 211, sono misure del 28 dicembre,
  il giorno prima della regola di pietra; la 208 è già stata tolta dal paper); dalla 212 sono 64 su 64; il codice ferma il paper prima del periodo chiuso; tutti gli otto agenti hanno lavorato; gli ordini sono passati dal revisore; le strategie nel paper da prima della regola le ha tenute il proprietario il 29. Non reggeva: gli agenti erano scritti per le crypto e per le azioni
  dicevano periodo, esame e cartelle sbagliati, corretti ogni volta a mano nell'incarico; lo scout poteva aprire quattro documenti con risultati; le regole scritte avevano decisioni vecchie. Corretto tutto. E una cosa che facevano meglio loro: gli incarichi fissi, ora anche per le crypto. Cosa abbiamo capito: due sessioni con le stesse regole derivano lo stesso, se gli strumenti
  parlano di un mercato solo.
* 31 dicembre, 07:37, due risposte del proprietario («Sì correggi, per quanto riguarda gli anni metti per ora nessuno in perdita»): **il controllo delle aree riscritto** (segue le cartelle, capisce virgolette e variabili): provato su 10.996 comandi veri di questa sessione letti come se fossero delle azioni: 514 falsi allarmi in meno, 46 scritture o letture vietate in più riconosciute, nessuna scrittura vera persa. **Esame uguale**: nessun anno in perdita in tutte e due le aree, dalle prove nuove.
* **31 dicembre, giro delle 08:17**: raccolta e controlli fatti, test di GitHub rossi dalle 07:58 per un percorso scritto a mano in un mio test (corretto), monitor verde, nessun allarme. La sessione delle azioni ha già messo «nessun anno in perdita» e ripreso le due prove ferme. **Il miglioratore**: 302 decisioni del bot dal 24 ottobre, 300 entro 25 minuti e nessuna con dati vecchi: il rischio della prova 338 non si è mai visto. Cercandolo ha trovato un buco vero: una moneta con lo scarico del funding fallito valeva «funding zero», cioè conveniente da comprare. Corretto, in revisione. Scout del mattino partito.
* **31 dicembre, 09:10: la prova 339 passa.** Vendere per tre giorni le monete che entrano nella lista di tendenza, contro il paniere delle altre e con uno stop a +25%: 148 casi mai guardati (7 novembre - 17 dicembre), +1,70% a caso, meglio del 99,1% delle monete a caso, tutti e cinque i punti scritti prima. Cosa abbiamo capito: con lo stop e il paragone giusto il vantaggio c'è ancora, più piccolo di quello che sembrava (+5%) ma vero su dati nuovi; viene soprattutto dalle monete piccole e da quelle già salite molto. Limiti: sei settimane, un solo clima di mercato. In revisione; poi decide il proprietario.
* **31 dicembre, 09:22 UTC: bot riavviato** con l'ok del proprietario («Ok, riavvia il bot quando il revisore approva»), dopo APPROVE in due passate e tutti i test verdi (3.732 e 3.146): commit f02ca47eb, nessun errore, stesse posizioni di prima, nessun allarme, conto vero spento, DRY_RUN vero (`ops/results/0905`-`0907`). Entra una cosa sola: i dati di una moneta non letti non valgono mai zero e non chiudono mai tutto; la decisione si rinvia al massimo un'ora. Cosa abbiamo capito: cercando un guadagno (dati più freschi) il miglioratore ha trovato una perdita possibile, e il revisore altre due nello stesso punto.
* **31 dicembre, 09:49: la prova 339 confermata dal revisore (PASS).** 148 casi rifatti da zero, identici. Cosa abbiamo capito: (1) il vantaggio è vero ma forse la metà di quello misurato (+1,1% con i casi già visti); (2) conta la copertura: con solo Bitcoin comprato sparisce, serve un gruppo di monete; (3) conta la fretta: un'ora di ritardo costa un terzo; (4) con Bitcoin fermo rende +4,0% a caso, con Bitcoin sotto −5% in tre giorni perde il 2,9%: non è una scommessa sulla discesa, ma un mercato in salita non l'ha ancora visto. Regole del giudizio in avanti scritte prima di gennaio. Domanda al proprietario: paper sì o no.
* **31 dicembre, 11:18: prove 341 e 342, no.** Un ordine d'acquisto o di vendita lontano sul contratto poco scambiato, coperto subito su quello grande: sei versioni su sei perdono sul 2021-2024, prima ancora delle spese. Cosa abbiamo capito: l'ordine lontano viene preso quasi sempre quando si muove tutto il mercato, non solo il contratto piccolo; quando ci copriamo il prezzo grande è già andato dall'altra parte. Il guadagno c'è solo negli scatti del contratto piccolo da solo, che però si riconoscono a minuto finito.
* **31 dicembre, 11:18 UTC: bot riavviato con le monete di tendenza nel paper** (prova 339), con l'ok del proprietario («via il bot, sì, sì, quando il revisore approva»), dopo APPROVE alla seconda passata: la prima aveva trovato tre difetti che avrebbero falsato la misura. Conto da 1.000 USDT finti, casi dal 1° gennaio 2027 (`ops/results/0908`).
* 31 dicembre, 12:20 UTC: giro a posto. 47 articoli nuovi da 20 fonti su 25, 15 monete di tendenza, 40 e 600 conti di Hyperliquid letti; nessun annuncio nuovo di chiusura, nessuna moneta nuova su Coinbase, nessuna risposta nuova dalla dashboard, test di GitHub verdi.
* **31 dicembre, 13:40 UTC: nasce l'installatore** (il proprietario: «un agente dedicato [...] che esegue quello che tu o la sessione master propone ma che non può da solo decidere»). Porta sul secondo demo delle azioni la versione approvata dal guardiano, la prova senza ordini e, se non va, rimette quella di prima. APPROVE alla seconda passata: la prima aveva trovato che alla terza prova a vuoto il demo restava senza programma, e che passava anche una versione mai rivista. Cosa abbiamo capito: un «approvato» vale solo se è legato ai file precisi. Serve un comando suo sul server, una volta sola.
* **31 dicembre, 14:31 UTC: prima installazione dell'installatore, riuscita** (`ops/results/0914`): secondo demo delle azioni alla versione 0536da50 in 59 secondi, prova senza ordini a posto; spente paura a breve, borsa agitata e titoli di Stato, accese le feste. La regola sul VIX sul primo demo è come prima (`0912`): stasera non vende. Da guardare dopo le 21:00 UTC: le vendite del secondo demo (circa 27,45 SPY e 220,2 IEF).
* 31 dicembre, 16:20 UTC: giro a posto. 66 articoli nuovi da 21 fonti su 25, 40 e 599 conti di Hyperliquid, nessun annuncio nuovo, test di GitHub verdi, bot vivo senza allarmi; il conto delle monete di tendenza legge la lista ogni quattro ore. Risposta del proprietario dalla dashboard: «No, Eventi resta accesa», messa in pratica.
* 31 dicembre, 20:20 UTC: giro a posto. 47 articoli nuovi da 21 fonti su 25, 40 e 600 conti di Hyperliquid, nessun annuncio nuovo, test di GitHub verdi, bot vivo senza allarmi, nessuna risposta nuova. Scout chiamato (idee dalla 397, prove 343 e 344).
* **31 dicembre, 20:52: prova 343, no.** Un ordine d'acquisto fermo l'1% sotto il minimo di 20 giorni, venduto dopo 24 ore: +14% l'anno sul 2021-2024, ma il 2022 perde il 20% e tutto il guadagno sta in dieci giorni, quasi tutti del 2021. Cosa abbiamo capito: comprare dove scattano le chiusure automatiche paga solo nei crolli grandi e comuni, gli altri giorni è alla pari; uscire subito al ritorno sul livello (B) taglia le vincite e lascia intere le perdite; vendere sopra i massimi (C) perde.
* **31 dicembre, 20:52: prova 344, no.** Vendere le monete più «invitanti» secondo la teoria del prospetto e comprare le meno invitanti: −29% in quattro anni, perde il 2021. Cosa abbiamo capito: lo studio sulle crypto piccole non vale sui perpetui grandi; vendere le monete che hanno corso di più costa troppo negli anni di rialzo (una sola vendita di DOGE a gennaio 2021 vale metà della perdita).
* **1° gennaio 2027**, 00:20 UTC: giro a posto. 22 articoli nuovi da 21 fonti su 25, 40 e 596 conti di Hyperliquid, elenco dei nomi di gennaio creato, nessun annuncio nuovo, test di GitHub verdi, bot vivo senza allarmi; ribilancio della mezzanotte fatto, il conto delle monete di tendenza è partito (lista delle 00:21 letta, nessun caso ancora). Nessuna risposta nuova. Azioni: le vendite di ieri sera sul secondo demo sono andate a buon fine (`stock/STATO.md`).
* **1° gennaio, 04:20 UTC: giro a posto.** 11 articoli nuovi da 21 fonti su 25, 40 e 600 conti di Hyperliquid, test verdi, nessun allarme, nessuna risposta nuova. Ribilancio della mezzanotte regolare su tutti i conti (G1 sul demo 12 ordini, 0 rifiutati). Fatti gravi: nessuno segnato oggi; la misura dice «non serve» con 49 casi (+3,5% a caso ma t 1,34, si chiude a 80). Notizie delle monete vendute: in corso (16 mattine, t −1,13). F5 e G11 insieme: −1,1% ieri. **Cosa abbiamo capito**: la misura delle monete di tendenza senza stop è passata in un giorno da +5,0% a −26% a caso per un caso solo, MAGMA, salita di undici volte in tre giorni (`research/notizie/tendenze_coingecko/MISURA.md`). Chi vende queste monete senza uno stop prima o poi perde tutto: lo stop a +25% della prova 339 (quella nel paper) non è un ritocco, è la strategia. MAGMA era già nei conti della revisione della 339. Primo caso vero del conto nel paper: LUNC, in lista dalle 04:21, vendita alle 05:00.
* 1° gennaio, 07:12 UTC: conti del mattino fatti. Programma 5 in avanti: M-001c, M-002 e M-003 non passano, N-001 333, N-002 320, N-003 220 trade su 400. Nessuna moneta nuova nell'universo del paper a tavolino. Dal 28 al 31 dicembre, conti con i dati del mercato vero: F5 con la tendenza +12,8%, F5 +6,7%, G1 +7,9%, G11 +3,9%, Bitcoin +0,2% (`research/miglioramenti/confronto/CONFRONTO.md`; quattro giorni soltanto). Primo caso delle monete di tendenza: LUNC venduta alle 05:00. Ricerca dei doppioni: la lista tagliata ora lo dice (segnalato dalla sessione delle azioni). Prove 345 e 346 in verifica.
* **1° gennaio, 07:27: prova 345, no.** Un ordine d'acquisto lontano sul pronti delle monete piccole, coperto sul contratto: −5,6% l'anno nella versione migliore per scelta, tre su tre in perdita. Cosa abbiamo capito: gli scarti del pronti si chiudono in pochi minuti come pensato, ma rendono meno di metà delle spese di quattro passaggi, e dal 2023 perdono anche prima delle spese (il motivo non è misurato; la copertura conta molto: venderla al prezzo peggiore del minuto dopo porta la A a −40% l'anno).
* **1° gennaio, 07:53: prova 346, no.** Un ordine d'acquisto lontano sulle coppie a pronti in Bitcoin o Ether, rivenduto subito in USDT: −5,8% l'anno, tutti gli anni in perdita. Cosa abbiamo capito: gli scarti fra le coppie esistono e prima delle spese si guadagnano (+31,6 punti in quattro anni al 2%), ma tre passaggi a 0,10% costano 51,7 punti: è un guadagno per chi non paga commissioni, non per noi.
* 1° gennaio, 08:22 UTC, il miglioratore: voce 6 di G1 chiusa con una misura in avanti (`research/miglioramenti/misure_g1/g1_g11_g1n_avanti.csv`, 31 ottobre - 1° gennaio): G1 +8,63%, G11 +7,82%, G1 neutra +5,62%. Cosa abbiamo capito: il vantaggio di G11 visto a novembre (2,7 punti) è sparito, mentre paga il 55% di costi in più; il paper da solo non potrà mai scegliere fra le due (per vedere 5 punti l'anno servirebbero decine di anni: stima). Restano tutte accese. Preparata la terza area, il forex (richiesta del proprietario): agenti, cartella protetta, regole; la sessione si apre dopo il suo sì al testo.
* 1° gennaio, 08:20 UTC: giro a posto. 27 articoli nuovi da 21 fonti su 25, 40 e 600 conti di Hyperliquid, nessun annuncio nuovo, bot vivo senza allarmi, nessuna risposta nuova. Monete di tendenza: 2 casi aperti e 2 in attesa. Scout al lavoro (idee dalla 402, prove 347 e 348).
* **1° gennaio, 09:00: la prova 348 passa l'esame**, tutte e tre le versioni (un ordine d'acquisto lontano che segue il Bitcoin, si riempie solo se la moneta crolla da sola; coperto vendendo Bitcoin): C +71,4% l'anno sul 2021-2024, ogni anno in guadagno, discesa −9,9%, t 4,31. Non è ancora niente: tutto dipende da se gli ordini si sarebbero riempiti davvero. Prima il 2018-2020, poi il revisore, poi il 2025-2026 una volta sola.
* **1° gennaio, 09:02: prova 347, no.** Comprare le monete acquistate in contanti e vendere quelle acquistate a leva: −4,7% l'anno, il 2023 perde il 41%. Cosa abbiamo capito: sapere chi compra (contanti o leva) non dice quale moneta salirà la settimana dopo.
* **1° gennaio, 09:50: prova 348, revisione PASS.** Il revisore ha rifatto il conto con un motore suo (stesse operazioni), ha letto gli scambi veri di Binance per 150 entrate (149 piene anche da ultimi in coda) e 82 uscite (80 piene), e ha spostato la copertura di un minuto: il risultato regge. Cosa abbiamo capito: (1) la discesa vera non è −10% ma −35% dentro la giornata del 19 maggio 2021; (2) nei crolli si riempiono insieme fino a 46 ordini: se gli altri non spariscono entro pochi secondi il conto si azzera, quindi serve un bot che ascolta gli avvisi della borsa. Ora il programma per il 2025-2026, la sua revisione e l'apertura, una volta sola.
* **1° gennaio, 10:17: aperta la sessione «trading forex»** con il testo letto e approvato dal proprietario.
* **1° gennaio, 11:22: la prova 348 passa anche il periodo chiuso** (ordine lontano che segue il Bitcoin, versione C): 2025 +30,9%, 2026 +58,1%, composto +106,9%, Sharpe 1,43, 637 entrate (`research/programma7/vault_trecentoquarantottesima/`). Cosa abbiamo capito: (1) pagano davvero i crolli di una moneta sola, anche negli anni mai visti, ma circa la metà del 2021-2024; (2) il rischio è una giornata come il 10 ottobre 2025: il conto scende del 54% in poche ore prima di risalire a −12%, e se gli altri ordini restano un minuto di più il conto si azzera; (3) con un riempimento più severo (mezzo punto oltre il livello) il 2026 va a −1,2%: il margine non è largo.
* 1° gennaio, 12:20 UTC: giro a posto, test di GitHub verdi sugli ultimi finiti, bot vivo senza allarmi, nessuna risposta nuova. Conto paper della prova 348 scritto e approvato alla seconda passata: la prima aveva trovato che nei crolli più violenti (10 ottobre 2025, 19 gennaio e 22 agosto 2026) il conto avrebbe scelto le monete sbagliate perché gli scambi da leggere sono decine di migliaia. Parità con la ricerca: 637 operazioni su 637.
* **1° gennaio, 12:27 UTC: bot riavviato** con l'ok del proprietario (`ops/results/0917`-`0919`): DRY_RUN vero, conto vero spento, nessun allarme, tutti i conti accesi; nuovo il conto «comprare i crolli» (prova 348). **Revisione degli agenti** chiesta dal proprietario (nove controllori, `audits/reports/2027-01-01-REVISIONE_AGENTI.md`). Cosa abbiamo capito: il limite non sono gli agenti né la macchina (una prova era in lavorazione nel 7% delle ore) ma le idee con un motivo di guadagno diverso (dalla 184, 92 idee nuove e 2 in fondo); quello che impariamo sui dati resta dove chi calcola non lo legge; F5 e la 348 insieme, metà e metà, chiudono in guadagno l'81% dei mesi del 2021-2024 contro il 69% di F5 da sola (ricontrollato dalla sessione).
* **1° gennaio, 12:33-14:00 UTC: le cinque aggiunte della revisione degli agenti** (il proprietario: «Fai tutte e 5 [...] ogni mese sì o almeno ogni anno questo sempre»). Cosa abbiamo capito: (a) `CLAUDE.md` arriva davvero ai cercatori (provato) e diceva in 25 frasi quale strategia aveva vinto; 87 titoli del registro su 1.862 dicevano un esito: puliti tutti. (b) La coda aveva 62 idee aperte, non 230: un programma non riconosceva il grassetto. (c) Tre lettori di dati arrivavano al 2026 senza avvisare: ora uno solo, tagliato al 2024. (d) I saldi dei portafogli di Binance si leggono senza chiave da Ethereum: 2.741 giorni su 2.741. (e) Al 300% più leva non ha mai dato più mesi né più anni in guadagno: F5 50 mesi su 72 al 200% e al 300%, caduta −29% contro −45%; F5 con la tendenza e il tetto −27% contro −53% (`audits/repro/soglie_2027-01-01.txt`). (f) Sui conti paper a prezzi veri non manca nessuna moneta: il 30-43% che manca al demo è un difetto del demo.
* **1° gennaio, 13:45-14:45 UTC: i dati delle crypto verificati fino in fondo.** La verifica della scheda ha trovato difetti veri nel pannello comune: il funding di ICP, TLM e BNX era zero in 995 giorni (più gennaio 2023 di BNX, non segnato), BNX finiva il 31 gennaio 2023 a 85,59 invece dell'11 febbraio a 119,93, e a 1.424 giorni-moneta mancavano le ore. Ora `research/src/lettori.py` li ha tutti, con dieci test. Effetto sulle strategie in corso, misurato due volte da zero: **nessuna decisione cambia** (F5 +3,6% di capitale finale, F5 con la tendenza e il tetto −1,1%, G1 −4,0%, G11 +6,2%; nessun anno in perdita, stesse cadute e stessi stop). Cosa abbiamo capito: con i tassi a zero F5 comprava ICP in 19 lunedì in cui il dato vero la faceva vendere; il voto di G1 sul 2021-2024 era già sotto 3 (2,78) prima delle correzioni.
* **1° gennaio, 16:00 UTC: il forex è in dashboard.** Chiesto dal proprietario se azioni e forex avessero appreso i cinque cambi: sì (scheda dei fatti e mesi in guadagno alle 12:46 e 12:47 UTC, blocco dei risultati comune, strumenti del forex approvati alle 13:26). Nel controllo è uscito che la dashboard non aveva la sezione del forex e che una sua domanda al proprietario non si vedeva: ora ci sono Strategie, Agenti, Domande e Archivio (37 prove lette dal registro, nessuna passa l'esame). Le risposte del forex passano dal ramo delle crypto con `forex-` davanti: le regole di Firebase già pubblicate bastano.
* 1° gennaio, 16:20 UTC: giro a posto (21 fonti su 25, test di GitHub verdi, bot vivo, nessun allarme). Risposta del proprietario dalla dashboard (15:48 UTC) alla domanda sulle soglie: «Spiegami cosa sono e cosa servono ?»: spiegate in chat, domanda riscritta come cinque semafori. Il controllo del lunedì fra le aree guarda ora anche il forex: 37 prove su 37 con le regole salvate prima; resta da guardare solo la 208 e la 211 delle azioni.
* **1° gennaio, 20:20-21:00 UTC: otto prove chiuse in un giro, grazie ai dati entrati in casa nel pomeriggio.** Giro a posto (bot vivo, nessun allarme, test verdi). **349**, i gettoni che entrano nei portafogli di Binance: batte il 96% delle classifiche a caso e fa +79% in quattro anni, ma perde il 2024 (−3,9%) e ha voto 1,34; il lato comprato rende, il venduto perde. Accanto a F5 (**356**) alza lo Sharpe di 0,07 e servivano 0,10: meno di quanto fa il 20% di Bitcoin. **350** possessori in guadagno: −42,5%. **352** ordine fermo sul contratto a tre mesi: in guadagno tutti gli anni ma 1,8% l'anno, tutto dal funding. **354** falsa rottura di 20 giorni: −48,5%, peggio del caso. **355** prima giornata in calo dopo la salita: −39,6%, peggio del caso. Cosa abbiamo capito: (a) i segnali di «troppa leva» su Bitcoin ed Ether (**351** differenza dei contratti a tre mesi −69,2%, **353** tasso dei prestiti −59,1%) fanno vendere mentre il mercato sale ancora: la leva alta dura mesi; (b) il flusso verso la borsa dice qualcosa di vero su chi salirà, non su chi scenderà; (c) vendere dopo una salita verticale perde anche aspettando il primo giorno rosso. Strumenti: il confronto giorno per giorno fra paper e ricerca per F5, F5 con la tendenza e il tetto e G1 (`gate2/confronto_giorni.py`; nei primi due giorni interi il paper è sopra la ricerca di circa 1 punto); ogni ricercatore lavora in una cartella sua, perché uno aveva lanciato per sbaglio il programma di un'altra prova (solo conteggi, nessun danno).
* **1° gennaio, 21:00-21:35 UTC, secondo passaggio**: altre cinque prove calcolate dalla coda. **358** monete sorelle dopo l'annuncio di una quotazione −14,7% (si muovono come monete qualunque); **359** moneta resa vendibile allo scoperto −10,8%, 60 casi; **363** ordine sotto il numero tondo +286% ma 2022 −70% e il numero tondo non conta; **364** dollari digitali che entrano in Binance +104% ma 2022 −48% e Bitcoin ed Ether fermi fanno di più. **La 357 del regista, versione A, passa l'esame**: F5 con la tendenza solo sulle comprate al 300% e «Comprare i crolli» sopra, sullo stesso conto da 1.000 USDT: 328% l'anno con discesa 29,4%, contro 232% e 33,6%; è dal revisore. Da sapere: il lordo supera il 300% per metà delle ore (massimo 381%), e a 1.000 USDT i crolli non si possono coprire con il Bitcoin. Cosa abbiamo capito: le strategie che tengono monete comprate (363, 364) guadagnano tanto e perdono il 2022, come il mercato; quella che entra solo nei crolli improvvisi aggiunge guadagno senza allargare la discesa. Le verifiche prima del calcolo hanno evitato due errori veri: metà degli annunci della 359 parlava d'altro, e 59 testi della 358 mancavano (scaricati).
* **1° gennaio, 21:35-22:25 UTC.** **362, la quota di volume di Coinbase**: la migliore idea nuova del giorno, +172% in quattro anni senza leva, in guadagno ogni anno, voto 2,75 su 3; revisione PASS tecnico (il segnale ordina davvero le monete, t 4,27), ma il 7 giugno 2022 una sola moneta venduta (UNFI, dodici volte in tre ore) porta il conto a −79%. Accanto a F5 (**366**) non basta. La **367**, stessa idea con una protezione, è scritta ma ferma: il ricercatore ha fatto notare che nasce dopo aver visto un risultato, decide il proprietario. **365** coppie in Bitcoin: no. **Revisione della 357**: numeri veri, ma il programma aggiustava F5 ogni giorno invece di tenerla ferma fino al lunedì; con F5 com'è nel paper A fa circa 329% l'anno e la discesa è 35%, non 29%: si corregge prima di aprire il 2025-2026. Cosa abbiamo capito: (a) una moneta venduta senza limite può rovinare un conto anche senza leva; (b) al 300% le posizioni di F5 nell'ora peggiore valevano 7,2 volte il conto, al 200% 4,2: il rischio vero della leva è dentro la settimana, non nella discesa a fine giornata.
* **1° gennaio, 22:25-23:30 UTC: la 357 corretta non passa per un criterio su otto.** Con F5 ferma fino al lunedì A fa 313% l'anno e discesa 36,4% (F5 da sola 226% e 37,5%); senza i dieci giorni migliori dei crolli scende 0,29 punti di troppo. Il revisore l'ha riletta: numeri giusti, il criterio manca davvero con le regole, e tutto dipende da un solo stop, il 13 febbraio 2021. Il 2025-2026 resta chiuso; domanda in dashboard. Cosa abbiamo capito: un «sì» può nascere da una riga di programma che aggiusta le posizioni ogni notte; per questo ogni conto insieme va confrontato con la serie salvata della strategia prima di leggere i rendimenti.
* 2 gennaio, 00:20 UTC: giro a posto (21 fonti su 25, test di GitHub verdi, nessuna risposta nuova, battito delle 23:45 UTC). Nessun annuncio nuovo di chiusura dei perpetui.
* **2 gennaio, 04:20 UTC: giro a posto.** 11 articoli nuovi da 20 fonti su 25, 40 e 592 conti di Hyperliquid, test verdi, nessun allarme, nessuna risposta nuova. Ribilancio della mezzanotte regolare su tutti i conti (G1 sul demo 6 ordini, 0 rifiutati). Fatti gravi: nessuno segnato (la guerra con l'Iran riparte e il Bitcoin scende a 47.000, ma è una notizia di mercato già nel prezzo); la misura dice «non serve» con 50 casi (+2,7% a caso, t 1,00). Notizie delle monete vendute: in corso (16 mattine, t −1,13). Monete di tendenza: in corso, 40 casi (chi le vende senza stop −23,8% a caso, sempre per MAGMA). F5 e G11 insieme nel paper: −3,5% in un giorno (F5 −3,0%, G11 −4,0%), −3,3% dal 15 dicembre. **Cosa abbiamo capito**: nel giorno in cui il Bitcoin passa da circa 50.000 a 47.000 i conti del paper perdono fra l'1% e il 4% con il 300% di posizioni, e il più lontano dal suo massimo fra i demo (G1, −4,8%) è distante dallo stop (−35%).
* **2 gennaio, 06:15-07:00 UTC: sette prove dalla coda, sette no** (368-374). Cosa abbiamo capito: (a) una mattina in cui sale tutto non continua nel pomeriggio, torna indietro (lordo −76 punti in 438 giorni); (b) dopo una giornata larga chi è rimasto indietro continua a restare indietro, peggio di tutte le 200 scelte a caso: la forza dentro un giorno largo dice qualcosa (idea 417, ferma finché il proprietario non dice se si può scrivere una prova nata da un risultato); (c) le strategie che cambiano posizioni ogni giorno a mercato pagano 140 punti di spese in quattro anni: con le nostre spese un segnale debole va tenuto almeno una settimana.
* 2 gennaio, 07:25 UTC: aggiornamento del mattino a posto (paper a tavolino fino al 31 dicembre, prova in avanti del programma 5 senza verdetti nuovi: N-001 339, N-002 324, N-003 220 operazioni su 400). Conto paper contro ricerca nei primi tre giorni interi: F5 +0,8 punti, F5 con la tendenza e il tetto +1,3, G1 +1,0, quasi tutto il 29 dicembre.
* **2 gennaio, 08:20-08:45 UTC.** Giro a posto (fonti, test verdi, nessun allarme). **Vercel bloccato per la quarta volta**: ieri 401 salvataggi fra tre sessioni e la macchina, e ogni salvataggio contava come una pubblicazione anche se annullata. Il proprietario chiede una regola: pubblicazioni spente di norma, un lavoro di GitHub le accende ogni due ore per il solo commit da pubblicare, tetto 20 al giorno; provato, online alle 08:29 (`REGOLE_COMUNI.md` sezione 7). **Quattro risposte dalla dashboard**: i cinque semafori approvati; nessuna regola sul valore di partenza del conto vero; quattro idee da parte; la 357 si misura a tavolino ogni lunedì. **Domanda sua sul capitale**: fino alla 327 i conti erano in percentuale, quindi 1.000 USDT non hanno scartato niente; dalla 328 il conto da 1.000 è dentro il calcolo e si sta rifacendo con 10.000 e 100.000; da oggi ogni prova riporta anche il conto da 10.000. **Proposta del giorno**: il freno alla leva di F5 dentro la settimana (prova 381). Al calcolo anche 375, 376 e 377.
* **2 gennaio, 10:00 UTC: nessuna strategia è stata scartata perché 1.000 USDT erano pochi** (domanda del proprietario; `audits/reports/2027-01-02-CAPITALE.md`). Le 41 prove finite in «no» con il conto da 1.000 (dalla 315, non dalla 328 come scritto stamattina; prima i conti sono in percentuale) rifatte con 10.000 e 100.000: nessun esito cambia, il voto si sposta di 0,05. Capitale minimo delle strategie in corso: F5 e G1 con le loro varianti 500, «Comprare i crolli» 1.000 (meglio 2.000, sotto non riesce a coprirsi con il Bitcoin), monete di tendenza 1.000 con dieci monete a sorte e 5.000 con tutte, eventi circa 2.000. Scritto nelle schede della dashboard. **381, il freno alla leva di F5**: numeri confermati dal revisore, ferma sul percorso, domanda in dashboard.
* **2 gennaio, 10:30 UTC: prova 382, l'ordine sotto il numero tondo accanto a F5: no.** La discesa si dimezza quasi (da 40,5% a 22,6%) ma può essere caso: 107 rimescolamenti su 2.000 fanno uguale o meglio, e senza il 2021 non passa nessuna base. Trovata guardando 378 combinazioni: il criterio più severo, scritto prima, serviva a questo. **Dashboard**: prima pubblicazione partita da sola alle 10:27, due ore dopo l'ultima.
* **2 gennaio, 12:10 UTC: via il freno dalla ricerca.** Il proprietario: le altre due sessioni sembrano «con il freno a mano», l'obiettivo è «trovare, non andare a indovinare ma a trovare». Guardando si vede che ha ragione e che il freno era nelle regole comuni: chi cerca scriveva l'idea senza poter guardare i dati, tre versioni al massimo, modello medio. Nel forex 129 idee con un guadagno sperato di 3 punti l'anno (mediana), 8 sopra 10; di 74 prove 12 in guadagno dopo le spese, nessuna sopra il 5% l'anno nella versione principale. L'esame non c'entra: le idee perdono prima. **Cambiato**: la ricerca nei dati (anni per cercare, anni per giudicare), nessun tetto alle versioni negli anni di ricerca, prima le idee grandi, nessun esame in più, modello più potente per chi cerca. Partite le prime due sulle crypto (prove 383 e 384). Da sapere: due ricerche automatiche già fatte con anni separati (forex 44, 23.826 regole; azioni 369, circa 42.800) non hanno battuto il caso.
* **2 gennaio, giro delle 12:20 UTC**: raccolta a posto (21 fonti su 25, 598 conti di Hyperliquid su 600), nessun annuncio di chiusura né moneta nuova, nessun allarme, nessuna risposta nuova. **Azioni e forex hanno già fatto partire le loro ricerche nei dati** (azioni 372 e 373, incarichi senza freni; forex due) pochi minuti dopo il messaggio.

**2 gennaio 2027, 15:35 UTC, la ricerca libera nei dati sulle ore (prova 383)**: trovate e congelate tre ricette guardando solo il 2021-2022 (circa 1.430 versioni provate più 608 di controllo, tutte contate). Cosa abbiamo capito: nelle 8-24 ore dopo, le monete con il perpetuo caro o appena mosse molto vanno peggio delle altre; la direzione di tutto il mercato invece non si indovina. Tutte e tre in guadagno in 23-24 mesi su 24, con segnali mescolati non si trova niente di simile. Non vuol dire ancora niente: il 2023-2024, mai letto, lo calcola adesso un altro ricercatore, una volta sola. Prima del giudizio ho cambiato una regola: va avanti ogni ricetta che passa, non solo quella con il voto più alto.

**2 gennaio 2027, 15:45 UTC, la ricerca libera nei dati del giorno (prova 384)**: trovate e congelate altre tre ricette guardando solo il 2021-2022 (circa 23.000 versioni, quasi tutte combinazioni provate dal programma; contate). Cosa abbiamo capito: il segnale più forte è quanto il perpetuo costa più del prezzo a pronti nelle ultime ore del giorno; chi è pagato troppo da chi compra a leva rende meno il giorno dopo. Il vantaggio però cala: prima delle spese, da circa 290% l'anno per dollaro investito a inizio 2021 a 54-95% nel 2022. Le due ricerche, separate, sono arrivate alla stessa spiegazione. Adesso il 2023-2024, una volta sola, con altri ricercatori.

**2 gennaio 2027, 16:20 UTC, il giudizio della ricerca sulle ore (prova 383)**: due ricette su tre passano il voto sul 2021-2024 e, da sole, sul 2023-2024 che nessuno aveva letto. La più calma (decisione ogni 4 ore) fa, in somma dei giorni, 855%, 333%, 145%, 96% nei quattro anni; comprando solo lo 0,5% di quanto si scambia in un giorno 60% nel 2023 e 25% nel 2024. La terza, una formula fissa senza modelli, perde nel 2024. Cosa abbiamo capito: il guadagno c'è anche su anni mai visti ma si dimezza ogni anno; chi si riallena tiene, chi resta fermo no; le spese e la discesa (37% e 55%) sono i punti deboli. Adesso la revisione. Il blocco delle prove indipendenti ha fermato due comandi di chi calcolava (citavano il file dell'esame): falso allarme, non ha letto altre prove.

**2 gennaio 2027, 16:30 UTC, il giudizio della ricerca sui dati del giorno (prova 384)**: nessuna delle tre ricette passa, il 2024 è in perdita per tutte (-14%, -25%, -4%). Cosa abbiamo capito: decidere una volta al giorno non basta più; il guadagno prima delle spese per dollaro investito scende da 206% l'anno nel 2021 a 15% nel 2024, mentre le spese restano intorno al 20%. Partita la terza ricerca libera: dai minuti alle dodici ore e le monete appena nate (prova 385), con un minuto intero di ritardo sugli ordini già scritto nel terreno. Regola comune precisata: di una ricerca va avanti ogni ricetta che passa.

**2 gennaio 2027, 16:35 UTC, un errore nei dati trovato dopo il giudizio (prova 383)**: il costo in più del perpetuo e il volume a pronti in casa c'erano solo per le monete diventate almeno una volta fra le 100 più scambiate, anche dopo. Dove il dato manca, un modello può imparare «questa non diventerà mai grande», che al momento della scelta non si sapeva. Nell'universo da 150 monete riguarda 88 monete su 343. Scaricati i dati mancanti; scritto prima di conoscere l'effetto che il voto che conta è quello rifatto con i dati completi. Avviso messo nel metodo. Giro delle 16:17: 21 fonti su 25, 600 conti su 600, nessuna quotazione o rimozione nuova, nessuna risposta nuova.

**2 gennaio 2027, 18:35 UTC, la revisione severa della ricerca sulle ore (prova 383)**: le ricette A e B reggono. Rifatte con i dati completi fanno, in somma dei giorni, A 1.481%, 506%, 293%, 234% e B 907%, 356%, 143%, 97% nei quattro anni; B riscritta da zero dal revisore dà gli stessi numeri, 87 versioni vicine su 87 sono in guadagno ogni anno, le stesse previsioni date a monete a caso perdono sempre (`audits/reports/2027-01-02-PROVA_383.md`). Cosa abbiamo capito: (1) il primo minuto vale molto, entrando due minuti dopo si perde un terzo (A) o un quarto (B) del guadagno, quindi il conto deve ordinare in fretta; (2) la discesa passa il 35% a leva piena, a tre quarti di leva sta a 30-32%; (3) il guadagno cala ogni anno; (4) i dati scaricati tempo fa con un elenco scelto guardando la storia dicono il futuro: trovato lo stesso difetto nelle posizioni aperte (fuori dalle prime 100, chi ha il dato entra nelle prime 100 entro un mese nel 51% dei casi, chi non ce l'ha nel 5%). Ora il premio e i pronti ci sono per tutti i contratti e il lettore si ferma se ne manca uno. Regole per il 2025-2026 scritte prima di aprirlo.
