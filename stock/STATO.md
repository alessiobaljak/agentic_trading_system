# Lo stato delle azioni

Da leggere per primo, dopo `README.md`. Nato il 24 ottobre 2026; ultimo aggiornamento l'11 dicembre 2026 (sessione nuova, sezione qui sotto).

## Il progetto in corso (11 dicembre 2026, sessione «trading stock» nuova)

* **Allineamento alle regole comuni**: fatto. Periodo chiuso con regole e controllo nel codice (`VAULT.md`, `vault.py`, test); esame:
  decide la regola delle azioni dell'11 dicembre, le letture comuni accanto (`METODO.md`, sezione 1); leve di profitto in
  `leve_di_profitto.md`; cosa serve dal proprietario in `da_fare_proprietario.md`.
* **Routine** legate alla sessione nuova (le vecchie sono spente, non cancellate): la sera della miscela (19:10 New York), l'avvio della
  chiusura e della prova 45 (13:30 New York), la ricerca continua (02:23 e 10:23 UTC), la proposta di profitto di ogni giorno.
* **Adesso**: la leva 1 (prova 14 sul QQQ) è chiusa con un no del revisore: le sue regole scritte prima la bocciano. Si passa alla leva 2, i dati chiusi della prova 61.
* **Il demo dal 7 dicembre** (`avanti/valori.csv`, 10 dicembre): prima candela 9'853,82, miscela 9'846,95, prova 45 10'000 (nessun trade);
  conto 29'700,76.

## Cosa ha deciso il proprietario

* Mercato: **America** (24 ottobre).
* Obiettivo: il profitto; prima le prove sul passato, poi il paper su un conto demo, poi (solo su sua richiesta esplicita) i soldi
  veri. Nessuna strategia imposta: in giornata o su più giorni, ingressi, uscite e indicatori li sceglie la sessione (24 ottobre).
* Titoli: per ora le **10 azioni più grandi**, poi si vedrà se allargare (24 ottobre).
* Le richieste delle crypto (per esempio il trading in giornata) non valgono qui: le azioni partono da zero (24 ottobre).
* Prezzi storici: conto demo gratuito di **Alpaca** (Trading API), chiavi messe dal proprietario nell'ambiente con i nomi
  `ALPACA_API_KEY_ID` e `ALPACA_API_SECRET_KEY` (24 ottobre). Mai scriverle, stamparle o committarle.

* **Sì alle proposte di `METODO.md`** (24 ottobre): nelle prove sul passato le 10 azioni più scambiate *di allora* più SPY e QQQ;
  l'indice come asticella; il periodo chiuso da gennaio 2025 a settembre 2026; le condizioni per il demo e per i soldi veri.
* **Piattaforma del demo: Interactive Brokers** (24 ottobre).
* **Il periodo chiuso si riusa per idee di famiglie diverse** (24 ottobre: «sì, riusa il periodo chiuso per idee diverse»): non per
  altre regole in giornata che seguono il movimento dell'indice (la famiglia della prova 2); ogni apertura conta come una prova in più
  nel registro e nell'asticella.
* **Universo allargato a tutte le azioni dell'S&P 500** (24 ottobre: «sì, allarga a tutte le azioni dell'S&P 500»): le prove nuove
  usano i titoli che erano nell'indice in quel momento (circa 500, 717 in tutto dal 2016 al 2024), non più solo le 10 più scambiate.
* **Ricerca più ampia, anche sulle 10 grandi** (24 ottobre: «ti consiglio di ampliare notevolmente la ricerca ma soprattutto di non
  seguire le regole standard su internet [...] è la tua capacità di leggere informazioni diverse e metterle insieme [...] non è che se le
  10 più scambiate sono fallite che non riprovi più strategie su queste»): idee proprie e combinazioni di informazioni diverse, su tutti
  gli universi (10 grandi compresi), sempre con regole scritte prima e il conto delle prove. Provare la leva nei giorni prima della banca
  centrale, senza chiedere.
* **Autonomia** (24 ottobre: «procedi in autonomia su diverse idee non chiedermi il permesso ma fammi sapere quando vogliamo fare la demo
  su Interactive Brokers»): la sessione prova le idee da sola, con il metodo, e scrive al proprietario quando una strategia è pronta
  per il demo.
* **Le correzioni dell'audit e la soglia** (27 novembre: «sì, fai le 19 correzioni e abbassa a 0,80»): le correzioni del percorso
  degli ordini della sezione 3 di `AUDIT_2026-11-27.md`, **fatte il 27 novembre** con tre giri di revisione separata (approvate; gli
  otto problemi medi del secondo giro corretti al terzo: `avanti/REVISIONE_AUDIT.md`); lo Sharpe corretto dell'esame delle azioni passa
  da 0,95 a 0,80 dalla prova 54 (`METODO.md`, sezione 1).
* **La ripartenza pulita del demo** (6 dicembre: «puliamo del tutto i dati del paper per le 3 strategie e ricominciamo puliti da lunedì,
  voglio vedere i trade ogni gg»; «fatto ma ho messo 30k per essere più reali»; poi «anzi fai in modo che ogni strategia usi 1000»; e,
  visti i numeri della sessione — con 1'000 la prima candela e la miscela non comprerebbero nemmeno un'azione intera — ha scelto
  «10'000 a strategia (Consigliato)»): conto demo
  di Alpaca nuovo da 30'000 dollari, 10'000 virtuali per ciascuna delle tre strategie, dati vecchi in `avanti/archivio/2026-12-04/`, e
  ogni sera alle 19:10 di New York un messaggio al proprietario con i trade del giorno (routine della sera). Revisione separata:
  `avanti/REVISIONE_RIPARTENZA.md`.
* **La miscela con la leva 1,5 sul demo** (5 dicembre: «Sì procedi miscela 1.5»), dopo la misura 85 (`prove/M085_risultati.md`: sul
  2016-2024 +208% con perdita massima −21,7%, contro +217% e −33,7% dello SPY; Sharpe 0,82 contro 0,87 senza leva). Ogni parte compra
  1,5 volte; le regole non cambiano; un tetto di sicurezza ferma il programma se l'esposizione supera il massimo delle regole. In
  vigore dalla sera del 7 dicembre 2026 (`avanti/MISCELA.md`, deviazioni). Da lì la misura in avanti della miscela è una misura nuova.
* **Decidono i dati, non una stima (7 dicembre 2026)**: «non è lo scettico che non so cosa sia e chi lo abbia creato ma i dati che devono dirci se una strategia è valida oppure no, se queste non sono passate dai dati abbiamo un problema serio anche su quelle idee passate, sistema immediatamente». Nessuna idea si scarta più prima del calcolo; le 72 idee scartate o chiuse senza dati si riaprono (`METODO.md` sezione 6, `REGISTRO.md` «La coda della prova sui dati»). Lo «scettico» era un agente creato da questa sessione dentro la ricerca negli studi, non uno dei ruoli approvati: tolto.

## Come rispondere al proprietario (25 novembre 2026)

«Devi ridurre il testo nelle risposte, è troppo; non mostrarmi a schermo i tuoi pensieri ma solo l'output finale»: risposte corte,
nessun messaggio di passaggio fra un'azione e l'altra, solo il risultato finale.

## L'audit del 27 novembre 2026 (in breve; tutto in `AUDIT_2026-11-27.md`)

Chiesto dal proprietario il 26 novembre: «fai un audit per capire se c'è qualcosa che ci stiamo perdendo nel trovare strategie, il
sistema ha tutti i dati per operare al meglio, altri bug da correggere». 135 segnalazioni da otto controlli; le verifiche
indipendenti si sono fermate per il limite d'uso, quindi le correzioni fatte sono state rifatte e controllate a mano dalla sessione.

* **Corretto (non tocca gli ordini):** l'asticella lasciava le prove che perdono di sicuro nella varianza (soglia di Sharpe annuo 2,4-3:
  ora 1,2-1,3; nessun esito cambia); i dividendi staccati a fine periodo e pagati dopo non arrivavano (circa 111 nel 2024; archivi
  da rinnovare con il lavoro della ricerca «rinnova_azioni»); nel simulatore un'uscita senza la barra del giorno si perdeva; uno scarico
  fallito per la rete salvava un file vuoto; la pausa degli scarichi non copriva banca centrale, sera della miscela e prova 45; il
  riepilogo del lunedì senza costo vero, SPY e t sui giorni (nuovo `avanti/resoconto.py`, `avanti/resoconto.md`); gli avvii delle
  routine nei giorni a chiusura anticipata (la prova 45 ora parte anche alle 9:10) e la riserva della sera della miscela (ora anche
  alle 8:15).
* **Da approvare (tocca gli ordini del demo):** l'elenco in `AUDIT_2026-11-27.md`, sezione 3; la più grave è una posizione della prima
  candela rimasta di notte, che sbaglierebbe il capitale del giorno dopo di due strategie.
* **Cosa abbiamo capito:** il demo non può dire in pochi mesi se la miscela batte lo SPY (servirebbero 13-20 anni di giorni, con le
  sue misure: correlazione 0,89 e Sharpe 1,08 contro 0,87); può dire se il programma fa quello che il passato prevede. La miscela
  guadagna meno dello SPY (+139% contro +219% nel 2016-2024): vince sul rischio, non sul guadagno. Il costo vero dell'ingresso della
  prima candela è circa 4-5 punti base, 2-4 volte quello supposto sul passato. Gli anni prima del 2016 (Yahoo, CBOE, FRED) non li
  ha mai usati nessuna prova: sono un secondo campione gratuito per le idee giornaliere su indici e fondi (I73).
* **Coda delle idee:** I62-I75 (opzioni sull'indice con perdita limitata, aziende legate dalle notizie, straddle prima dei conti, chi
  sposta la data dei conti, il ciclo della banca centrale, il rimbalzo senza notizie, il mese del dividendo, le misure della paura
  della CBOE; tre regole di metodo: due campioni, contanti al tasso dei buoni del Tesoro, misura a tavolino sui giorni dal 1° ottobre).
* **Da sapere per chi lavora qui:** non lanciare lavori pesanti (flussi con molti agenti) nelle ore di borsa: il 26 novembre il limite
  d'uso ha bloccato la sessione per ore e le routine delle 15:20 e delle 19:10 sono arrivate alle 2:34 della notte dopo (era il
  Ringraziamento, borsa chiusa: nessun danno).

## Cosa aspetta il proprietario

0. **Il segreto `SEC_CONTATTO`** su GitHub per la prova 42 (gli attivisti). (La prova 45 sul demo: decisa dal proprietario il
   23 novembre, vedi sotto.)
0b. *(Fatto il 6 dicembre 2026.)* **Gli avvii di riserva dal server** delle crypto sono installati dal proprietario
   (`stock/avanti/vps/installa.sh`, scaricato a parte senza toccare la cartella delle crypto; token di GitHub con il solo permesso
   «Actions: read and write», nel file del server leggibile solo da root). Controllato da GitHub: il primo avvio a mano delle 06:02 UTC
   ha fatto partire i tre lavori del demo (prima candela, miscela, prova 45), tutti finiti bene. **Il token scade** (durata scelta dal
   proprietario, circa un anno): quando scade gli avvii dal server falliscono e restano quelli di GitHub e delle routine.
1. *(Per dopo, non urgente: dal 9 novembre il demo è su Alpaca.)* **Aprire il conto Interactive Brokers** (tipo «Pro», non «Lite»: l'interfaccia per i programmi vale solo per i conti Pro [IB1]),
   farlo approvare e depositare (è la condizione per avere il demo, `piattaforme.md`). Poi, nel portale clienti, Impostazioni →
   conto di paper trading: lì c'è il **nome utente del demo**, diverso da quello del conto vero, e conviene dargli una password sua
   («Reset Paper Trading Password») [IB2]. Le credenziali non vanno mai scritte in chat né nel repository.
2. **Dove gira il collegamento**, da decidere più avanti. Interactive Brokers non dà una chiave come Alpaca: per un conto privato il
   programma parla con un piccolo programma di Interactive Brokers (il «Gateway»), che deve restare acceso su una macchina e fare il
   login col nome utente del demo [IB3]. Questa sessione vive in un contenitore che si spegne: non può ospitarlo. Serve una macchina
   sempre accesa (la VPS delle crypto, toccando la loro cartella `ops/` d'accordo con la loro sessione, o una macchina a parte).
   Esiste anche un accesso senza Gateway (OAuth 1.0a); se valga per i conti privati è **da verificare** con Interactive Brokers.
   Non serve adesso: il demo si usa solo quando una strategia avrà passato le prove sul passato (`METODO.md`, sezione 7).

Fonti: [IB1] https://ibkrcampus.com/campus/ibkr-api-page/cpapi-v1/ ; [IB2] https://www.interactivebrokers.com/docs/web-api/authentication/paper ;
[IB3] https://www.interactivebrokers.com/docs/web-api/web-api-v-1-0-documentation/authentication (lette tramite i risultati della ricerca, 24 ottobre).

## Cosa è fatto (24 ottobre, sessione nuova con le chiavi)

* **Le chiavi di Alpaca funzionano**: risposta 200 per barre al giorno e al minuto dal 2016, quotazioni, frazionamenti e dividendi,
  calendario della borsa e conto demo. Gli ultimi 15 minuti non si possono chiedere col piano gratuito (403): il programma lo evita.
* **Il programma dei prezzi** (`stock/dati/`): `alpaca.py` scarica, `archivio.py` salva in `~/stock_dati` (o `STOCK_DATI_DIR`) e
  rifiuta una cartella dentro il repository, `controlli.py` controlla, `scarto.py` misura lo scarto, `scarica.py` fa tutto e scrive
  l'esito (solo conteggi e date, mai prezzi). Si lancia con `python -m stock.dati.scarica SPY QQQ ... --scarto --esito <file>`.
* **I controlli**: barre incoerenti o doppie; giorni di borsa senza barra e barre in giorni chiusi (col calendario vero, chiusure
  anticipate comprese); salti di prezzo senza frazionamento; frazionamenti dichiarati e non visti nei prezzi; la rettifica di Alpaca
  confrontata con una calcolata da noi dai frazionamenti e dai dividendi; i dividendi che mancano nella cadenza; per le barre al
  minuto, i minuti mancanti nella seduta e quelli fuori seduta.
* **L'esito sui 12 titoli di prova** (SPY, QQQ e 10 grandi di oggi, 2016-2024; `stock/dati/ESITO_CONTROLLI.md`): 2264 giorni per
  tutti, nessun buco, nessuna barra incoerente, tutti gli 8 frazionamenti visti nei prezzi e rettificati bene. Tre cose trovate:
  1. **Allo SPY mancano 3 dividendi su 36** (18 marzo 2016, 15 giugno 2018, 20 dicembre 2024): i primi due mancano anche nei prezzi
     rettificati di Alpaca. Il comprare e tenere lo SPY, cioè l'asticella, risulterebbe più basso del vero. Va corretto con una
     seconda fonte prima di qualsiasi confronto (`METODO.md`, sezione 3). Il controllo della cadenza trova quello del 2018; quelli in
     testa e in coda al periodo li trova solo il confronto delle due rettifiche (il 2024) o nessuno (il 2016): limite noto.
  2. **NVDA, 25 maggio 2023**: apertura il 26% sopra la chiusura del giorno prima senza frazionamento. **Verificato il 27 novembre
     2026 su Yahoo** (audit): l'apertura è 1,2615 volte la chiusura del giorno prima, come in Alpaca (1,261): è il salto dopo il
     bilancio, un evento vero (solo il rapporto: i prezzi restano fuori dal repository).
  3. **QQQ ha 5 dividendi nel 2023** (uno in più il 27 dicembre): **verificato il 27 novembre 2026 su Yahoo** (audit): 20 marzo, 20
     giugno, 18 settembre, 18 dicembre e 27 dicembre (0,216); vero anche lì.
* **Le barre al minuto di SPY e QQQ** (2016-2024; `stock/dati/ESITO_MINUTI.md`): circa 880'000 minuti di seduta ciascuno, più
  800-900'000 fuori seduta (4:00-9:30 e 16:00-20:00). Mancano minuti in un solo giorno per titolo: **SPY il 12 agosto 2019, l'ultima
  mezz'ora intera** (15:29-15:59, 30 minuti), QQQ il 22 febbraio 2016 (10:26-11:17, 50 minuti). L'ultima mezz'ora è proprio quella
  dell'idea I1: quel giorno va tolto dalla prova, non riempito.
* **Lo scarto misurato** (primo giorno di ogni trimestre 2016-2024, tre finestre di 5 minuti al giorno, circa 530 fotografie al
  minuto per titolo): mediana da 0,37 punti base (SPY) a 5,75 (AVGO); un punto base è lo 0,01%. Il costo di un ingresso a mercato è
  circa metà dello scarto. Sono numeri di seduta normale: l'apertura e la chiusura non sono misurate a parte.
* **Il simulatore** (`stock/simulatore/`): la strategia decide alla chiusura di una barra e si esegue nella barra dopo; ordini a
  mercato, limite (solo se il prezzo passa oltre il livello) e stop (al tocco, e un'apertura oltre lo stop si paga tutta); stop
  prima dell'obiettivo se si toccano tutti e due; commissioni con minimo e massimo, metà dello scarto, slittamento, costo del prestito
  per lo scoperto, dividendi e frazionamenti; ogni prova anche con i costi raddoppiati; le finestre che avanzano (12 mesi di scelta, 3
  di prova) che rifiutano il periodo chiuso. Nessuna commissione predefinita: il broker non è scelto.
* **I test**: 41 (al 24 ottobre sera), tutti su casi costruiti a mano (`python -m pytest stock/tests -q`), verdi. Ho controllato che un errore voluto (il
  limite eseguito al semplice tocco) faccia fallire il test giusto.

* **I dividendi dello SPY sistemati** (24 ottobre): confronto con Yahoo su 12 titoli (`stock/dati/ESITO_DIVIDENDI.md`). Yahoo
  conferma 33 dei 33 dividendi dello SPY che ha Alpaca e ha i 3 che mancano, ora aggiunti a mano con la fonte
  (`stock/dati/integrazioni.py`). Yahoo non è perfetto (gli manca un dividendo di QQQ del 2020, due importi di AVGO del 2018 sono
  il doppio del vero): per questo si aggiunge solo ciò che manca ad Alpaca, non si sostituisce una fonte con l'altra.
* **L'universo «di allora»** (`stock/universo/`, esito in `ESITO_UNIVERSO.md`, elenco in `dieci_di_allora.csv`): 104 mesi, da maggio
  2016 (servono 63 giorni di borsa prima, e i dati partono il 4 gennaio 2016) a dicembre 2024; 717 simboli passati per l'indice, 34
  entrati almeno una volta fra i 10. Alpaca ha anche i titoli tolti dal listino e i simboli vecchi (FB fino al giugno 2022, poi META):
  i «titoli sopravvissuti» sono evitati. Ne mancano 5 (CMCSK, HCBK, HSP, SIAL, SNDK), tutti usciti dall'indice entro maggio 2016 e
  troppo piccoli per stare fra i 10.
* **La prova 1** (`stock/prove/P001_ultima_mezzora.md`, regole committate prima; risultati in `P001_risultati.md`): l'ultima mezz'ora
  segue la giornata, SPY e QQQ, 2016-2024. **Bocciata su tutti e due.** Sharpe annuo con i costi −0,60 (SPY) e −0,30 (QQQ), contro 0,87
  del comprare e tenere lo SPY; trimestri in guadagno 28% e 38%.

* **Il simulatore a più titoli** (`stock/simulatore/portafoglio.py`): un solo conto con più azioni, barre al giorno; vendite prima
  degli acquisti, ordini per titoli senza barra non eseguiti e contati, titoli spariti dal listino segnalati; 6 test in più.
* **La prova 2** (`stock/prove/P002_zona_di_rumore.md`, regole committate prima; risultati in `P002_risultati.md`): uscita dalla «zona
  di rumore» dell'apertura. **SPY bocciata** (Sharpe con i costi 0,41, costi doppi sotto zero). **QQQ passa la ricerca**: Sharpe annuo con
  i costi 1,05 contro 0,92 del tenere QQQ e 0,87 del tenere lo SPY; Sharpe corretto 1,00 (soglia 0,95); costi doppi 0,48; 25 trimestri
  su 32 in guadagno; perdita massima −9,6%; opera in circa 6 giorni su 10 (1320 su 2230). **Revisione separata fatta** (`stock/prove/REVISIONE_P002.md`):
  nessun errore bloccante; margini stretti (passa con costi fino a circa 1,2 volte quelli usati); lo scarto vero negli istanti degli ordini
  è uguale a quello usato (0,57 contro 0,56 punti base, `P002_scarto_vero.md`). **Periodo chiuso aperto** (sì del proprietario, 24
  ottobre; `P002_chiuso.md`): **bocciata**. Dal 2 gennaio 2025 al 30 settembre 2026 guadagna il 10,1% con i costi (Sharpe 0,64, 6
  trimestri su 7 in guadagno, costi doppi 0,24), ma tenere QQQ fa Sharpe 1,09 e tenere lo SPY 1,04. Il periodo chiuso del metodo è
  ora consumato: non si può più usare per nessuna prova.

* **Le prove 3-8** (24 ottobre, in autonomia; regole committate prima di ogni calcolo; registro in `stock/REGISTRO.md`): **tutte
  bocciate.**

  | Prova | Idea | Sharpe con i costi | Da battere |
  |---|---|---|---|
  | 3 | Il rimbalzo: i 3 peggiori della settimana fra le 10 di allora | 0,91 | 0,94 (tenere le 10) |
  | 4 | Tenere solo di notte, SPY / QQQ | 0,54 / 0,60 | 0,87 / 0,92 |
  | 5 | Seguire la tendenza a 12 mesi, SPY / QQQ | 0,70 / 0,92 | 0,85 / 0,94 |
  | 6 | Il cambio del mese, SPY / QQQ | 0,57 / 0,54 | 0,91 / 0,96 |
  | 7 | Le 24 ore prima della banca centrale, SPY / QQQ | 0,84 / 0,89 | 0,87 / 0,92 |
  | 8 | I titoli appena tolti dall'S&P 500 | −0,27 | 0,87 |

* **Le prove 9 e 10** (24 ottobre, richieste dal proprietario): **bocciate.** I giorni speciali insieme (cambio del mese + prima della
  banca centrale), giudicati solo sul periodo chiuso, nel 2025-2026 fanno +1,5% (SPY) e +1,2% (QQQ) in 21 mesi, Sharpe 0,15 e 0,12 contro
  1,04-1,09 del tenere (`stock/prove/P009_risultati.md`). La deriva dopo i bilanci sulle 10 di allora: −0,50% a evento rispetto allo SPY,
  Sharpe 0,82 contro 0,94 (`P010_risultati.md`). Le date dei bilanci vengono dalla SEC (`stock/dati/bilanci.py`): si usa solo la data del
  deposito, perché l'ora del modulo può arrivare ore dopo il comunicato.
* **Le prove 11-13 su tutte le azioni dell'S&P 500** (24 ottobre, dopo il sì del proprietario ad allargare): **bocciate.** Il rimbalzo
  della settimana (i 20 peggiori) fa Sharpe 0,51 con i costi e 0,80 anche senza costi, contro 0,91 dello SPY; le 50 meno nervose 0,64 e
  le 50 salite di più in un anno 0,59, contro 0,84 dello SPY e 0,73 dell'indice a pesi uguali. Strumenti nuovi: 18 cambi di simbolo
  trovati in automatico (`stock/universo/cambi_di_nome.csv`), azioni societarie dei 717 titoli. Restano piccoli difetti noti dei dati
  (fusioni con un simbolo nuovo e una storia diversa, per esempio Discovery → Warner Bros. Discovery: il titolo resta valutato all'ultima
  chiusura) che non cambiano gli esiti, bocciati con margini larghi.
* **Le prove 14 e 15** (24 ottobre): la leva prima della banca centrale, giudicata solo sul periodo chiuso, è **bocciata** (nel 2025-2026
  le 14 finestre con la leva hanno perso: +30,1% contro +32,7% del tenere lo SPY). **La prova 15 (più investiti quando il mercato è calmo)
  è la prima che batte il tenere sullo Sharpe** (QQQ 1,08 contro 0,99; SPY 0,95 contro 0,93; perdite massime −23/24% contro circa −33%),
  ma **non passa l'asticella corretta per i tentativi** (0,79 e 0,67 contro 0,95, con 27 prove nel conto): bocciata, come vuole il metodo.
  **Periodo chiuso aperto per decisione del proprietario, dopo la revisione separata (`stock/prove/REVISIONE_P015.md`): bocciata anche
  lì** (`P015_chiuso.md`): nel 2025-2026 SPY Sharpe 0,76 contro 1,04 del tenere, QQQ 1,05 contro 1,09; su QQQ perdita massima più
  piccola (−17% contro −23%) ma guadagno più basso (+32,9% contro +45,9%). Perché (controllato sugli ordini dello SPY): è entrata nel
  calo di febbraio-marzo 2025 con la leva quasi al massimo (1,44 volte il conto il 18 febbraio), ha ridotto solo dopo la caduta (0,30 il
  14 aprile) ed è tornata al 100% solo il 27 maggio, dopo il rimbalzo: il difetto previsto nel sospetto delle regole (i crolli che
  arrivano quando la calma recente spinge a investire di più).
* **Le prove 16-18** (24-25 ottobre): **bocciate.** L'ampiezza del mercato (16) batte di poco il tenere sullo Sharpe ma con 7 uscite in
  8 anni non passa l'asticella. La prima candela dopo l'apertura (17, idea del proprietario, 5 e 15 minuti su SPY e QQQ): Sharpe con i
  costi da −0,48 a 0,38; il caso migliore (QQQ, 5 minuti) fa +106% senza costi e +33% con i costi; l'80% dei giorni esce allo stop. Gli
  acquisti dei dirigenti (18, dati della SEC sbloccati con l'indirizzo del proprietario): nelle aziende dell'S&P 500 il titolo, nel mese
  dopo, **non fa meglio** dello SPY. *Correzione del 25 ottobre:* il «−0,59% a evento, t −3,0» scritto prima era sbagliato (prezzi
  senza dividendi e con i costi); corretto è −0,24% (t −1,2). Il mercato reagisce già nella notte dopo il deposito (+0,42%, t 15,7); da
  lì in poi non resta niente (−0,04%). La prova 19 (vendere allo scoperto quei titoli, idea nata dal numero sbagliato) è bocciata nel
  periodo chiuso (+19,0% contro +32,7% del tenere lo SPY).
* **La prova 20, le azioni con una notizia** (25 ottobre, idea del proprietario: la prima candela da 5 minuti nel giorno del bilancio,
  quando all'apertura il titolo salta di almeno il 2%): **bocciata**, ma con la lezione più chiara di tutte. Il vantaggio prima dei costi
  c'è ed è il più forte trovato finora (Sharpe 1,29, +0,128% a operazione su 6562), ma in quei momenti lo scarto vero è di 23 punti base
  (mediana, misurata alle 9:35 su 379 casi): ogni operazione costa più di quanto rende. Chi descrive queste regole come profittevoli
  probabilmente non conta lo scarto dell'apertura.
* **La prova 21** (le stesse azioni con notizie, entrando con un ordine limite): **bocciata.** L'ordine limite risparmia lo scarto
  all'ingresso, ma l'uscita (allo stop o alla chiusura) lo paga comunque, e i pochi casi in cui il limite non si esegue sono i migliori
  (+1,71% a operazione contro +0,10%). Con i costi veri: −0,088% a operazione, Sharpe −0,89.
* **La prova 22** (l'inversione dopo l'apertura a 5 passi di Riley Coleman, scritta a regole fisse su SPY e QQQ): **bocciata.**
  Perde **anche senza costi** (−4,6% e −2,6% in nove anni); solo il 31-34% delle operazioni guadagna e l'obiettivo più largo dello stop
  non basta a compensare. Togliere il livello o allargare l'orario non cambia niente: la testa e spalle dopo l'apertura, così scritta,
  non porta informazione. Che dopo l'apertura il prezzo cambi spesso direzione (prova 17) non vuol dire che il punto del cambio si veda
  in tempo.
* **La prova 23** (le regole in giornata rifatte sulle 10 azioni di allora, richiesta del proprietario): **bocciate tutte e cinque.**
  Le regole che seguono il movimento hanno un vantaggio **prima dei costi** anche sulle azioni (zona di rumore Sharpe 1,31, prima candela
  0,95-0,96, più del tenere le 10 a 0,94), soprattutto sui titoli più nervosi (AMD, TSLA, NVDA); ma operano ogni giorno su 10 titoli
  (circa 40'000 ordini in 9 anni) e i costi, anche con lo scarto di metà giornata che è più stretto di quello vero dell'apertura, le
  portano sotto zero. Stima (non calcolata): anche dimezzando i costi lo Sharpe resterebbe sotto quello del tenere. L'inversione perde
  anche senza costi, come sugli indici. Da qui: il vantaggio in giornata esiste ma è più piccolo di quanto costa prenderlo.
* **La prova 24** (le azioni più vendute allo scoperto, idea delle crypto): **bocciata.** Nell'S&P 500 2018-2024 le azioni con più
  giorni per ricomprarle sono salite **più** dell'indice: vendute allo scoperto hanno perso il 3,35% l'anno. L'effetto degli studi vive
  nelle aziende piccole e care da prendere a prestito, non nelle 500 grandi.
* **La prova 25** (la miscela delle prove 7, 15 e 16): Sharpe 1,08 contro 0,89 dello SPY, perdita massima −14,6% contro −33,8%, ma lo
  Sharpe corretto per le prove è 0,05: non si distingue dal caso. Proposta al proprietario per il demo come misura in avanti.
* **La prova 26** (la tendenza su obbligazioni, oro, materie prime e azioni estere come parte nuova della miscela): **bocciata**, non
  entra. Da sola fa Sharpe 0,34; è legata alla miscela più del previsto (correlazione 0,41) e la miscela con lei fa 1,05 contro 1,08.
* **La prova 27** (gli acquisti dei dirigenti nelle aziende fuori dall'S&P 500, 1'795 operazioni in 9 anni): **bocciata**. Per evento
  fa −0,16% rispetto al fondo delle aziende piccole (t −0,58): il vantaggio degli studi non c'è più neanche qui. Da sola Sharpe 0,42
  contro 0,56 del fondo; nella miscela peggiora (0,84 contro 1,08). Capito: Alpaca ha i prezzi del 92% delle aziende piccole, anche
  di quelle sparite, quindi le prossime prove sulle piccole si possono fare (lavoro `azioni-ricerca` su GitHub). Nel conto: 69.
* **Difetto dei prezzi trovato il 12 novembre 2026 (aperto).** Alpaca, senza l'opzione `asof`, dà a ogni simbolo la storia
  dell'azienda che lo porta oggi: nell'archivio locale il simbolo PARA del 2022-2024 non è Paramount, e 16 membri dell'S&P 500 di
  allora mancano in tutto o in parte (SunTrust, Twitter, Citrix, Andeavor...). Tocca le prove sull'intero S&P 500 (11, 12, 13, 16,
  18, 24: tutte bocciate, e 17 simboli su 708 non bastano a cambiarne l'esito, ma non è stato ricalcolato) e la prova 27 (lì ogni
  acquisto è controllato contro la chiusura del giorno, entro il 50%: i prezzi di un'altra azienda quasi sempre si scartano; non
  ricalcolata). Dalla prova 28 i prezzi si scaricano con il simbolo di allora (`asof` «-») e i titoli spariti dal listino si chiudono
  all'ultimo prezzo (`simula_conto`, `liquida_dopo`). **Prova 27 rifatta il 12 novembre con i prezzi giusti**
  (`prove/P027b_risultati.md`): l'esito non cambia. Con i prezzi giusti entrano 2'089 operazioni invece di 1'795; per evento +0,00%
  rispetto al fondo delle piccole (prima −0,16%), Sharpe 0,45 (prima 0,42) contro 0,56 del fondo; nella miscela 0,82 contro 1,08.
  **Restano da ricalcolare** le prove sull'intero S&P 500 (11, 12, 13, 16, 18, 24), tutte bocciate: non urgente.
* **La prova 28** (il tono delle notizie, idea del proprietario del 30 ottobre): **bocciate tutte e due le varianti**. Nelle 500
  grandi il tono non dice niente (quinto alto meno basso −0,16% al mese, t −0,67). Nelle aziende piccole **sì**: +0,94% al mese fra il
  quinto con le notizie migliori e quello con le peggiori (t 3,04), ma tutto dal lato delle notizie cattive: comprare le buone e vendere
  l'IWM fa Sharpe 0,00 prima dei costi, −0,97 dopo. Capito: le notizie cattive delle aziende piccole entrano nel prezzo lentamente, le
  buone no. Da qui l'idea I31 (vendere allo scoperto le piccole con le notizie peggiori), vista dopo il calcolo: si giudica solo sul
  periodo chiuso, con il costo del prestito. Nel conto: 73.
* **La prova 29** (vendere allo scoperto le piccole con le notizie peggiori, coperte comprando l'IWM; idea I31): **bocciata nel
  periodo chiuso** (2025-01 → 2026-09), aperto una volta sola: −20,1% con i costi contro +32,7% dello SPY, Sharpe −0,13 (senza costi
  −0,00) contro 1,04, perdita massima −37,2% (`prove/P029_risultati.md`). Capito: il vantaggio visto nel 2016-2024 (Sharpe 0,84 senza
  costi) già lì spariva con scarto e prestito (0,01), e nel 2025-2026 non c'è nemmeno prima dei costi (probabile, non
  misurato: i salti al rialzo dei titoli venduti allo scoperto, perdita massima −37%). Il periodo chiuso della famiglia «notizie» ora è usato:
  un'altra prova sulle notizie si potrà giudicare solo in avanti. Nel conto: 75.
* **La prova 30** (il premio del comunicato: le azioni dell'S&P 500 nella settimana in cui pubblicano i risultati, coperte con lo
  SPY; idea I32): **bocciata.** Nelle 500 grandi, dal 2017 al 2024, il premio degli studi non c'è: tutti i titoli con la data
  prevista meno lo SPY −0,13% a settimana (t −1,19). Senza costi +7,0% in 8 anni, con i costi −26,2%: cambiare quasi tutto ogni
  settimana con 100'000 dollari costa circa 3'600 dollari l'anno fra commissioni e scarto (`prove/P030_risultati.md`). Capito: un
  effetto di calendario sulle singole azioni con un ricambio settimanale deve valere più di circa lo 0,24% a settimana sulla parte
  investita solo per pagare i costi (28'541 dollari in 242 settimane dentro, su 50'000 investiti); la data prevista dall'anno prima è
  giusta nel 68% dei casi. Nel conto: 77.
* **La prova 31** (la redditività lorda, dai conti della SEC: comprate le aziende dell'S&P 500 più redditizie sui beni, vendute le
  meno, una volta l'anno; idea I33): **bocciata.** Da sola +3,0% con i costi in 8 anni e mezzo (Sharpe 0,09 contro 0,87 dello SPY);
  il passaggio al pelo per la miscela (1,09 contro 1,08) **non ha retto al revisore separato** (`prove/REVISIONE_P031.md`, FAIL).
  Capito, sui dati: (1) le «cornici» della SEC danno i bilanci **rifatti dopo**, non quelli di allora: per i conti serve la versione
  depositata prima della decisione (i `companyfacts` con la data di deposito); (2) `stock/universo/codici_sec.csv` dà un solo codice
  per simbolo su tutti gli anni: un simbolo passato a un'altra azienda prende i conti sbagliati; (3) le voci di ripiego accoppiate
  alla lettera danno valori assurdi (C.H. Robinson 3,2-4,0); (4) il programma prendeva l'ultimo esercizio con un valore anche se
  vecchio di anni (AT&T con il 2014 fino al 2024). Capito, sul metodo: il criterio per entrare nella miscela lasciava passare il caso;
  dalla prova 32 chiede anche il t della parte da 1,3 e la miscela nuova più alta nell'80% dei campionamenti (idea I30). Periodo
  chiuso della famiglia «conti delle aziende» non aperto. Nel conto: 79.
* **La prova 32** (comprare le aziende piccole meno vendute allo scoperto, coperte con l'IWM; idea I34): **bocciata, e male**:
  −66,7% con i costi dal 2018 al 2024 (senza costi −58,5%), in perdita ogni anno, correlazione con lo SPY −0,49
  (`prove/P032_risultati.md`). Il quinto con meno vendite allo scoperto fa peggio dell'IWM (−0,42% al mese, t −1,71): il contrario
  di Boehmer, Huszar e Jordan. Spiegazione probabile, non verificata: fra le piccole i titoli che nessuno vende allo scoperto sono
  soprattutto società vuote in attesa di una fusione (SPAC), ferme intorno ai 10 dollari. Capito: il lato comprato delle piccole,
  coperto con l'IWM, ha perso in tutte e tre le prove (27, 28, 32); prima di un'altra prova sulle piccole serve un filtro scritto
  prima che tolga le società vuote. Nel conto: 81.
* **La prova 33** (il momento dei settori: comprati i 3 fondi di settore saliti di più in un anno, venduti i 3 saliti di meno; idea
  I35): **bocciata.** Dal 2016 al 2024 i comprati fanno meglio dei venduti di +0,03% al mese (t 0,07): l'effetto degli studi sui
  settori qui non c'è; con i costi −7,2% in 9 anni (`prove/P033_risultati.md`). Capito: in tre giorni (12-14 novembre) sono cadute sei idee pubblicate
  (prove 28-33) su notizie, comunicati, conti, vendite allo scoperto e settori; nelle azioni americane dal 2016 gli effetti noti, dopo
  i costi, non ci sono più o sono troppo piccoli per vedersi. Nel conto: 83.
* **La prova 34** (la deriva dopo i risultati nelle aziende piccole, comprate dopo la reazione più alta e coperte con l'IWM; idea
  I36, l'ultima parte della I29): **bocciata.** Il quinto con la reazione più alta fa peggio dell'IWM nel mese dopo (−0,27% al mese,
  t −1,20); con i costi −39,3% dal 2016 al 2024 (`prove/P034_risultati.md`). L'idea I29 (le aziende piccole) è provata in tutte e tre
  le parti. Capito: il lato comprato delle piccole coperto con l'IWM ha perso in **quattro prove su quattro** (27, 28, 32, 34), con
  regole diverse; sospetto (da misurare, non misurato): un paniere a pesi uguali di piccole scambiate fa peggio dell'IWM di per sé
  negli anni 2016-2024, e la copertura non è neutra. Prima di un'altra prova sulle piccole: misurare quel paniere di base contro
  l'IWM. Nel conto: 85.
* **Il controllo del 15 novembre** (`prove/P034b_risultati.md`, non è una prova): il paniere di **tutte** le piccole ammesse, a pesi
  uguali, fa quasi come l'IWM (−0,13% al mese, t −1,24, dal 2018; −0,02% dal 2016 per chi ha un comunicato): **la copertura è quasi
  neutra**, il sospetto non regge. Ma il titolo **mediano** fa −0,44/−0,53% al mese peggio dell'IWM (t −3,1/−3,9): il paniere medio
  tiene grazie a pochi titoli che salgono moltissimo; un gruppo di 50 ne prende pochi, e il suo risultato tipico scivola verso la
  mediana. Le società vuote nella prova 32 non si vedono (0-2% dei nomi, un minimo): la spiegazione di allora non è confermata.
* **La prova 35** (le azioni «in gioco»: ogni mattina, fra tutte le azioni liquide, le 20 con il volume dei primi 5 minuti più alto
  del solito, la rottura della prima candela da 5 minuti; idea I37, nata dalla domanda del proprietario «perché solo le 10 più
  scambiate»): **bocciata.** Il vantaggio dello studio c'è: 36'520 operazioni dal 2016 al 2024, +0,140% a operazione prima dei costi
  (t 11,0); con le sole commissioni Sharpe 2,55, vicino al 2,81 dichiarato. Ma lo scarto su quei titoli in quei minuti è di 16,2
  punti base all'ingresso e 13,0 all'uscita (mediane, 500 operazioni a caso) contro uno stop a 34,5: ogni operazione costa 0,242%,
  e con la leva il conto va a zero (`prove/P035_risultati.md`). Capito: (1) la risposta alla domanda del proprietario, con un numero:
  le 10 più scambiate si usano perché il loro scarto è di 0,8-5,8 punti base (mediane, `dati/ESITO_CONTROLLI.md`), le azioni «in gioco» lo hanno da 3 a 20 volte
  più largo; (2) è la quinta volta che la rottura della prima candela muore sui costi (prove 17, 20, 21, 23, 35); (3) regola per le
  idee in giornata su titoli singoli: prima dei costi servono più di circa 0,25% a operazione, oppure titoli con lo scarto di pochi
  punti base. Nel conto: 87.
* **La prova 36** (gli acquisti dei dirigenti nell'S&P 500 comprati due minuti dopo la pubblicazione alla SEC, anche negli orari
  estesi, venduti all'apertura dopo; idea I22): **bocciata.** Il vantaggio c'è anche arrivando dopo: 2'615 operazioni dal 2016 al 2024,
  +0,223% a operazione prima dei costi (t 5,4), +0,18% anche con un'ora di ritardo. Ma due depositi su tre arrivano dopo la chiusura, e
  lì lo scarto misurato ha mediana 103,6 punti base contro 7,6 in seduta: con i costi −44,3% in 9 anni (`prove/P036_risultati.md`). In
  seduta (802 operazioni) resta +0,05% a operazione prima delle commissioni: troppo poco. Capito: (1) il modulo 4 è l'annuncio stesso,
  e l'ora d'accettazione della SEC è utilizzabile (copertura 99,5%: `dati/depositi_dirigenti.py`); (2) il vantaggio vive proprio
  dove comprare costa di più, fra la pubblicazione e l'apertura dopo (dall'apertura in poi non resta niente: prova 18); (3) dubbio
  aperto sul costo fuori seduta (forse contato due volte, idea I38): si può solo misurare, non usare per promuovere. Nel conto: 89.
* **Il controllo del 16 novembre sul costo fuori seduta** (`prove/P036b_risultati.md`, non è una prova; chiesto dal proprietario):
  600 ingressi della prova 36 con le quotazioni e le operazioni di mercato del minuto. (1) **Nessun doppio conteggio**: fuori seduta la
  barra apre in mediana al prezzo di mezzo (−0,03), solo il 30% al prezzo di chi vende. (2) **Le quotazioni esagerano**: fuori seduta
  metà dello scarto quotato vale 41,6 punti base, ma chi ha scambiato ha pagato 21,4 (dopo la chiusura 19,1); la prova 36 ne contava
  51,8. (3) Con il costo effettivo, dopo la chiusura resta circa +0,07% a operazione (stima: +0,317% prima dei costi della prova 36,
  meno 19 + 4 punti base e le commissioni), non distinguibile da zero; prima dell'apertura si perde comunque (−0,45%, t −5,3). (4) Un
  ingresso fuori seduta su tre non ha nemmeno una quotazione valida nei 5 minuti prima. Capito: la porta degli acquisti dei dirigenti
  fuori seduta è chiusa; per le idee future su eventi fuori seduta il costo da usare è lo scarto effettivo (circa 20 punti base per
  lato dopo la chiusura, sull'S&P 500), non quello quotato.
* **La prova 37** (anticipare il ribilanciamento dei fondi 60/40: SPY contro IEF, regole dell'articolo NBER w33554, idea I39 dalla
  ricerca su GitHub): **bocciata da sola** (Sharpe con i costi 0,56 contro 0,87 dello SPY), **passa il criterio per la miscela**
  (correlazione −0,00, miscela 1,18 contro 1,08, t 1,67, 85% dei campionamenti; `prove/P037_risultati.md`). Due allarmi scritti nel
  risultato: senza marzo 2020 lo Sharpe è 0,02 (il 2020 fa +32,3%, gli altri anni fra −4% e +5%), e con un giorno di ritardo è
  −0,54. **FAIL del revisore separato** (`prove/REVISIONE_P037.md`): il calcolo è giusto e fedele all'articolo, ma il passaggio
  dipende da un solo mese (marzo 2020 fa il 101% del guadagno in logaritmi, controllato dalla sessione); senza, t della parte 0,07 e
  42% dei campionamenti; dopo la fine del campione dell'articolo t 0,70; il margine sui costi è sottile (cade con costi più alti del
  30%). Periodo chiuso **non aperto**. Capito: il criterio per la miscela con t 1,3 si supera per caso circa una volta su dieci senza
  vantaggio vero (prove 31 e 37, tutte e due cadute alla revisione): il revisore separato è indispensabile. Nel conto: 91.
* **La prova 38** (la stagionalità dello stesso mese nell'S&P 500, comprate le 50 salite di più nello stesso mese dell'anno prima e
  vendute le 50 scese di più; idea I45): **bocciata.** Già prima dei costi comprati meno venduti fanno −0,11% al mese (t −0,28) dal
  2017 al 2024: l'effetto di Heston e Sadka (t 7,6 nello studio) nelle grandi americane dopo la pubblicazione non c'è; con i costi
  −33,9% (`prove/P038_risultati.md`). Capito: con un conto da 100'000 dollari diviso in 100 posizioni che cambiano quasi tutte ogni
  mese, le sole commissioni minime pesano circa il 2% l'anno: una strategia mensile a molti titoli deve rendere più di questo prima di
  tutto il resto. Nel conto: 93.
* **La prova 39** (l'emissione netta di azioni nell'S&P 500: comprate le 50 aziende che hanno ridotto di più le azioni in un anno,
  vendute le 50 che le hanno aumentate; idea I42): **bocciata.** Fatta con i dati della SEC giusti questa volta (la data di deposito
  di ogni numero e il codice SEC del simbolo di allora: i due difetti della prova 31; `dati/P039_*.csv.gz`, 95% dei membri coperti).
  Prima dei costi comprati meno venduti +0,14% al mese (t 0,53): la direzione dello studio, ma non distinguibile dal caso; con i costi
  −4,9% in 8 anni (`prove/P039_risultati.md`). Capito: anche l'effetto che Fama e French trovavano fra le grandi, dopo il 2017 nell'S&P
  500 è al massimo di 1-2% l'anno prima dei costi. Strumento nuovo: le azioni in circolazione con la data di deposito servono anche
  per la misura vera dei giorni dei dividendi (idea I46). Nel conto: 95.
* **La prova 40** (i giorni con molti dividendi pagati: lo SPY solo quando i dollari pagati dall'S&P 500 sono sopra la mediana
  dell'anno prima, regola dello studio di Hartzmark e Solomon; idea I46): **bocciata** (Sharpe 0,58 contro 0,85;
  `prove/P040_risultati.md`). Un difetto dei dati visto nel risultato (2017-2019 a zero) e controllato con un metodo scritto prima di
  guardare (`prove/P040b_risultati.md`): **Alpaca non ha le date di pagamento dei dividendi prima del 2020**. Sugli anni completi
  (2021-2024) l'effetto non c'è: +5,7 contro +5,6 punti base al giorno (t 0,01). Capito: (1) la pressione dei dividendi reinvestiti,
  forte nello studio fino al 2018, sull'S&P 500 del 2021-2024 non si vede; (2) **le date di pagamento di Alpaca partono dal 2020**:
  ogni idea che le usa ha solo 4-5 anni. Nel conto: 97.
* **La prova 41** («lazy prices»: comprate le aziende dell'S&P 500 che non cambiano il testo dei bilanci, vendute quelle che lo
  cambiano di più; idea I40, studio di Cohen, Malloy e Nguyen): **bocciata** (Sharpe con i costi −0,19 contro 0,84 dello SPY; nella
  miscela 17% dei campionamenti; `prove/P041_risultati.md`). Comprati meno venduti +0,17% al mese (t 0,79); prima del 2020 +0,44%
  (t 1,24), dal 2020 +0,02% (t 0,06). Capito: (1) **sull'S&P 500 dopo la pubblicazione dello studio l'effetto non si vede**; (2) i
  bilanci annuali somigliano all'anno prima più dei trimestrali (0,997 contro 0,991): una classifica unica avrebbe comprato chi ha
  appena depositato il bilancio annuale, non chi non cambia il testo. Trovato nel controllo dei dati e corretto nelle regole prima del
  calcolo (classifica dentro il tipo). Strumento nuovo: `dati/testi_bilanci.py` (le somiglianze di 22'490 bilanci 2015-2024 di
  733 aziende, `prove/dati/P041_somiglianze.csv.gz`; i testi non si salvano). Nel conto: 99.
* **La prova 42, in corso dal 19 novembre** (gli attivisti: comprare in seduta, o all'asta d'apertura, dopo la pubblicazione di un
  modulo 13D alla SEC, coperti con l'IWM, per 20 sedute; idea I43): regole committate prima di scaricare i depositi
  (`prove/P042_attivisti.md`), caricatore `dati/attivisti.py`, primo passo `prove/p042a.py` (l'elenco dei 13D con l'ora, su GitHub);
  dal 20 novembre pronto anche il calcolo sui prezzi (`prove/p042.py`, con i test), che parte solo dopo il controllo dell'ora. **Ferma
  in attesa del proprietario**: il blocco della privacy non lascia più mettere l'indirizzo di contatto nei comandi della sessione, e la
  SEC lo chiede in ogni richiesta; serve il segreto `SEC_CONTATTO` nel repository (il lavoro di GitHub lo legge già). Chiuse senza prova
  le idee I13 (la deriva dopo i risultati nell'S&P 500: mancata sulle 10 grandi e sulle piccole), I29 (completata), I41 (= prova 40).
* **La prova 43** (il carry delle valute: comprate le 2 valute con il tasso più alto fra sei fondi delle valute, vendute le 2 con
  il più basso; idea I47): **bocciata** (Sharpe con i costi −0,07; `prove/P043_risultati.md`). Comprati meno venduti +0,02% al mese
  (t 0,13). Capito: (1) nel 2016-2024 il carry fra le valute dei paesi ricchi è stato **comprare le valute del rischio (dollaro
  canadese, australiano, sterlina) e vendere i rifugi (franco, euro)**: si muove con le azioni (correlazione 0,42 con lo SPY) e non
  rende; (2) il grande guadagno sullo yen del 2021-2024 qui non c'è, perché il franco e l'euro avevano tassi più bassi dello yen fino
  al 2022. Chiusa senza prova l'idea delle aste del Tesoro (I48): lo studio della Fed di New York del 2026 dice che dopo il 2014
  l'effetto si è indebolito molto. Nel conto: 101.
* **La prova 44** (la volatilità rovesciata: VIXY tenuto solo quando il VIX chiude sopra il VIX a tre mesi; idea I50): **bocciata**
  (Sharpe con i costi 0,14, perdita massima −66,8%; `prove/P044_risultati.md`). Capito: (1) la parte si muove davvero al contrario
  della miscela (correlazione −0,37), ma **guadagna solo nelle crisi lunghe**: marzo 2020 +129,5%, senza il 2020 −51,7%; nei crolli
  di un giorno (agosto 2024, febbraio 2018) si compra in cima; (2) con un solo episodio buono in 9 anni non si può dire che ci sia un
  vantaggio. Chiusa senza prova l'idea della fine del divieto di vendita dopo le quotazioni (I49): su Alpaca non si potrebbero vendere
  allo scoperto quei titoli, e il prestito costa più del guadagno. Nel conto: 103.
* **La prova 45** (l'ultima mezz'ora segue la giornata solo nei giorni con la copertura delle opzioni sotto zero, uscita all'asta;
  idea I52): passava l'esame per entrare nella miscela (1,12 contro 1,08, t 1,53, 94% dei campionamenti), ma **FAIL del revisore**
  (`prove/REVISIONE_P045.md`): i numeri si rifanno uguali con codice e calendario indipendenti, ma metà del guadagno lordo viene dalle
  18 operazioni di marzo 2020; senza quel mese il t della parte è 0,86. Il periodo chiuso non si apre. Capito: (1) **il dato della
  copertura separa davvero i giorni** (+7,58 punti base a operazione sotto zero, +0,05 negli altri 2'004; la direzione giusta nel 57%
  anche senza marzo 2020), e non è solo «giornata agitata» (i giorni agitati con la copertura positiva non rendono); (2) ma il guadagno
  sta nelle crisi, come nelle prove 37 e 44: idea nuova I53, un esame scritto prima per le parti «da crisi»; (3) il dato di
  SqueezeMetrics si può controllare solo dal novembre 2021 (11 copie pubbliche identiche), prima può essere stato rifatto; (4) le
  chiusure giornaliere di Alpaca non sono quelle ufficiali in 13 giorni (10 in marzo 2020), errore ancora nella miscela della prova 25.
  Chiuse senza prova le idee dei fondi a leva su una sola azione (I51) e dell'uscita all'asta (I8, con il numero della 45). Nel conto: 105.
* **La prova 46** (le dimissioni del capo, idea del proprietario del 22 novembre: vendere allo scoperto il giorno dopo l'annuncio,
  coperti con lo SPY, per 20 sedute): **bocciata** (`prove/P046_risultati.md`). Capito, su 243 casi dell'S&P 500 dal 2016: **il calo
  arriva prima che si possa entrare** (−1,17% rispetto allo SPY dalla chiusura prima dell'annuncio alla chiusura del giorno dopo, t
  −3,02), **dopo in media non succede niente** (−0,15% a 20 sedute, t −0,19): il 60% continua a scendere un po', gli altri rimbalzano.
  Nvidia (novembre 2026, −24% in sei sedute dopo l'annuncio, con il QQQ a −11,6%) è stata l'eccezione. Nel conto: 107.
* **La prova 45b** (l'esame da crisi della prova 45 sul periodo chiuso, lanciato il 22 novembre): **non si può dire**
  (`prove/P045b_risultati.md`): 18 operazioni (il minimo scritto prima era 20); +14,44 punti base a operazione nei giorni sotto zero
  contro −1,61 negli altri; con i costi +2,31% in 21 mesi, Sharpe 0,80; aprile 2025 fa quasi tutto (+230,9 punti base su +259,9).
  Capito: nel 2025-2026 la copertura è sotto zero solo nel 4% dei giorni (11% nel 2016-2024); la direzione del segnale tiene anche
  fuori dal campione, ma i casi sono troppo pochi per una prova. Nel conto: 108.
* **La prova 47** (la prima candela da 15 minuti sullo SPY solo nei giorni con la copertura delle opzioni sotto zero): **bocciata**
  (`prove/P047_risultati.md`): −4,30 punti base al giorno prima dei costi, 183 stop su 251 ingressi. Capito: **la copertura negativa
  aiuta la fine della giornata (prova 45), non l'inizio**: nei giorni agitati la candela d'apertura viene smentita e lo stop all'altro
  estremo scatta tre volte su quattro. È la stessa regola del demo sulle azioni: nei giorni agitati di novembre (19 novembre, 8 stop su
  10) succede lo stesso. Nel conto: 110.
* **La prova 48** (tenere lo SPY solo nella settimana della scadenza mensile delle opzioni; Stivers e Sun 2013): **bocciata**
  (`prove/P048_risultati.md`). Capito: l'effetto dello studio c'era fino al 2019 (+0,40% a settimana contro +0,28% delle altre) e
  **dal 2020 si è rovesciato** (−0,43% contro +0,47%): con le scadenze settimanali e giornaliere la scadenza mensile non pesa più
  come prima. Nel conto: 112.
* **La prova 53** (i giudizi degli analisti dall'archivio delle notizie, idea I61): **bocciata** (`prove/P053_risultati.md`). Capito,
  la stessa lezione della prova 46 su 24'082 casi: **il movimento è tutto prima che si possa entrare** (+1,39% dopo una
  promozione, −2,12% dopo una bocciatura, rispetto allo SPY), dopo non succede niente (20 sedute: −0,13% e −0,04%). Nel conto: 123.
* **La prova 52** (vendere la volatilità con la curva normale, SVXY, idea I60): **bocciata** (`prove/P052_risultati.md`). Capito:
  **il premio c'è ma il rischio lo mangia**: +322% in 9 anni contro +235% dello SPY, ma Sharpe 0,61 contro 0,84 e perdita massima
  −60%. Il filtro della curva salva il marzo 2020 (0,0%) ma non il 5 febbraio 2018 (−31,4% in un giorno, la curva si è rovesciata
  lo stesso giorno) né l'agosto 2024 (2024 −34%). Dopo il cambio del fondo (da −1 a −0,5 volte) Sharpe 0,31. Nel conto: 121.
* **La prova 51** (le acquisizioni pagate in contanti, idea I59): **bocciata** (`prove/P051_risultati.md`). Capito: **il premio
  c'è ma è piccolo e non protegge**: gli affari chiusi rendono +2,56% in media (t 5,68), quelli che saltano o si trascinano −3,80%;
  con lo scarto mediano dell'1,59% il conto fa +11,4% in 9 anni (Sharpe 0,28), e nei mesi in cui lo SPY perde la correlazione è
  +0,58 (marzo 2020 −8,85%). Gli scarti si sono ristretti, come diceva lo studio del 2010. Nel conto: 119.
* **La prova 50** (l'incertezza sulla politica economica, idea I58, Brogaard e Detzel 2015: lo SPY al 98% nei mesi con l'incertezza
  sopra la media di un anno, al 49% negli altri): **bocciata** (`prove/P050_risultati.md`). Capito: **dopo il 2016 l'effetto dello
  studio non c'è**: nel mese dopo lo SPY fa +1,48% con l'incertezza alta e +1,15% con quella bassa (differenza piccola), nei 3 mesi
  dopo il contrario (+3,52% contro +4,03%); la regola al contrario fa meglio (Sharpe 0,91 contro 0,71). Come per la prova 49: un
  segnale mensile o settimanale sull'esposizione allo SPY, fuori dalle crisi, non batte lo SPY tenuto a quota fissa. Nel conto: 117.
* **La prova 37b** (l'esame da crisi del ribilanciamento dei fondi 60/40 sul periodo chiuso, idee I44 e I53): **non passa**, la prova
  37 è bocciata definitivamente (`prove/P037b_risultati.md`). Capito: **come assicurazione costa più di quanto paga**. Nella crisi
  nuova (aprile 2025, il mese più agitato del periodo chiuso) ha reso +2,16%, contro il +32% del 2020; nei 21 mesi −4,5% con i
  costi e −1,1% anche senza. Il marzo 2020 era un caso solo (giorni da ±10% che si alternavano), l'aprile 2025 no. Nel conto: 115.
* **La prova 49** (le vendite allo scoperto fuori borsa, il DIX di SqueezeMetrics, idea I57: lo SPY al 98% nelle settimane con il
  DIX sopra la media di un anno, al 49% nelle altre): **bocciata** (`prove/P049_risultati.md`). Capito: **il DIX non separa le
  settimane** (lo SPY nelle 4 settimane dopo +1,37% con il DIX alto, +1,20% con quello basso); lo SPY tenuto sempre alla quota
  media della regola rende di più (Sharpe 0,84 contro 0,79), e la regola al contrario quasi uguale (0,81). Non è nemmeno il «comprare
  dopo le cadute» (correlazione con le 4 settimane prima −0,05). La tesi del venditore del dato non trova conferma qui. Nel conto: 114.
* **Sul demo dal 24 novembre 2026: la prova 45** (decisione del proprietario del 23 novembre: «metti la prova 45 sul demo»),
  regole scritte prima in `stock/avanti/GAMMA.md`, programma `stock/avanti/gamma.py`, lavoro di GitHub
  `.github/workflows/azioni_gamma.yml`, acceso da `stock/avanti/gamma_accesa`. Nei giorni con la copertura delle opzioni del giorno
  prima sotto zero, alle 15:30 si compra o si vende **VOO** nella direzione della giornata dello SPY e si esce all'asta di chiusura.
  VOO e non lo SPY perché lo SPY è della miscela nello stesso conto; capitale virtuale suo di 100'000 dollari; il conto ora si
  divide in tre (`conto.py`: la prima candela non chiude né cancella più VOO, il guadagno di VOO non va alla miscela). Controllo in
  sola lettura del 23 novembre su GitHub: VOO vendibile allo scoperto e facile da prendere in prestito, conto attivo (moltiplicatore
  4), il dato di SqueezeMetrics si scarica. **Da sapere:** nel 2025-2026 la copertura è stata sotto zero solo nel 4% dei giorni; un
  giudizio può richiedere anni. Revisione separata del codice degli ordini: approvata dopo le correzioni (`stock/avanti/REVISIONE_GAMMA.md`).
  Da fare prima di installare il server (`stock/avanti/vps/`): aggiungere il timer della prova 45; una copia vecchia del codice sul
  server chiuderebbe VOO alle 15:55. Da sapere dalla prima operazione: se il demo esegue gli ordini all'asta di chiusura.
* **Sul demo dal 12 novembre 2026:** la **miscela** nello stesso conto della prima candela (capitale virtuale di 100'000 dollari
  ciascuna, titoli separati: `stock/avanti/conto.py`, `MISCELA.md`), accesa da `stock/avanti/miscela_accesa`. Ogni avvio lancia il
  comando `auto`, che decide dall'orologio (chi avvia non deve essere puntuale). Pronta l'installazione sulla VPS
  (`stock/avanti/vps/installa.sh`, da lanciare una volta dal proprietario). Routine della sessione: quattro avvii al giorno, la sera
  della miscela, e la ricerca continua due volte al giorno.
* **La misura in avanti sul conto demo di Alpaca** (richiesta del proprietario del 7 nov 2026: «non in back testing [...] real time,
  forward testing»): la prima candela da 15 minuti sulle 10 azioni più scambiate del mese, regole in `stock/avanti/REGOLE.md`, due
  routine nei giorni di borsa (9:46 e 15:55 di New York) dentro la sessione «trading stock», diario in `stock/avanti/diario.csv`,
  riepilogo ogni lunedì. Dall'11 novembre 2026 gira su **GitHub** con le chiavi nei segreti del repository (`.github/workflows/azioni_avanti.yml`, acceso da `stock/avanti/acceso_su_github`); le routine della sessione sono spente; pubblica sulla Plancia sotto `/azioni`.
* **Strumenti nuovi della giornata:** le scissioni (GE, DHR, PFE: valutate come incasso al prezzo d'apertura del titolo nuovo; per PFE
  è Alpaca a non contare quella di Viatris), la frazione di azione pagata in contanti nei raggruppamenti, i cambi di nome (FB → META),
  le date dei comunicati della banca centrale con la fonte (`stock/dati/fomc.py`), le misure dello scarto e i controlli dei 34 titoli
  dell'universo (`stock/dati/ESITO_CONTROLLI_UNIVERSO.md`).

## Cosa abbiamo capito il 24 ottobre

* **La regola dei costi:** nei momenti in cui c'è movimento (l'apertura, le notizie) lo scarto è largo; il vantaggio di quei momenti
  si paga tutto in scarto (prova 20: 23 punti base alle 9:35 nei giorni con notizie).
* **Sul 2016-2024 solo un'idea su 15 batte il comprare e tenere sullo Sharpe** (la prova 15, più investiti quando il mercato è calmo), e non abbastanza per l'asticella (27 nel conto, comprese 3 aperture del periodo chiuso). La direzione del mercato non si indovina; la sua agitazione sì. Gli effetti
  studiati spesso ci sono ancora (prima della banca centrale +0,23% a evento, t 2,9; il cambio del mese; la notte) ma sono troppo
  rari o troppo costosi per battere un mercato salito molto. Le grandi aziende americane del 2016-2024 sono state un avversario
  durissimo: tenere le 10 più scambiate a pesi uguali ha fatto Sharpe 0,94, più dello SPY (0,87).
* **I titoli tolti dall'indice non recuperano più**: in media −1,56% nel mese dopo (il lavoro del 2004 diceva il contrario).

* **Nel periodo chiuso la zona di rumore su QQQ guadagna ma non batte il tenere QQQ** (Sharpe 0,64 contro 1,09): sul 2016-2024, che gli
  autori della regola conoscevano, lo batteva (1,05 contro 0,92). È la stessa lezione delle crypto: un risultato pubblicato sul periodo
  che lo ha prodotto vale meno di quanto sembra. La strategia è bocciata come l'ha voluta il metodo, senza ritocchi.
* **Su QQQ la regola della zona di rumore regge dopo i costi, sullo SPY no** (sul 2016-2024). Prima dei costi lo Sharpe è 1,62 su QQQ e 1,01 sullo SPY:
  il movimento di QQQ in giornata è più ampio, mentre il costo di un'operazione è quasi lo stesso. Sospetto da tenere: QQQ, nel
  2016-2024, è stato un periodo eccezionale per i titoli tecnologici (anche se la regola compra e vende allo scoperto in giornata).

* **L'effetto dell'ultima mezz'ora c'è, ma è più piccolo dei costi.** Senza costi la prova guadagna (Sharpe annuo 0,31 sullo SPY, 0,67
  su QQQ): circa 0,5 punti base al giorno sullo SPY (12,4% in 2259 giorni). Ogni giornata costa circa 1,7 punti base fra commissioni
  (0,3), scarto (0,37) e lo slittamento messo per prudenza (1,0). Anche senza lo slittamento i costi (circa 0,7) superano il guadagno.
  Lezione per tutte le idee in giornata: un'operazione al giorno deve rendere **più di circa 0,7 punti base** solo per pareggiare sullo
  SPY, e di più sulle azioni singole (scarto da 0,8 a 5,8 punti base).
* **I dati di Alpaca vanno sempre confrontati con una seconda fonte**: senza, l'asticella sarebbe stata più bassa del vero.

## Cosa abbiamo capito dal 3 al 5 dicembre 2026 (prove 62-66, tutte bocciate; 159 nel conto)

* **Fuori dalle 500 grandi gli effetti degli studi ci sono, ma piccoli o finiti.** La fine del silenzio degli analisti dopo la
  quotazione rendeva +1,29% fino al 2019 e niente dal 2020 (prova 62); le piccole con gli utili contro tutte le piccole guadagnano poco
  (prova 63); i fondi dei paesi esteri reagiscono davvero troppo allo SPY, ma +5,5 punti base a operazione contro costi tre volte più
  grandi (prova 65).
* **Comprare call invece delle azioni costa**: Sharpe 0,70 contro 0,73 dello SPY e nel 2022 −26% contro −18% (prova 64): la perdita
  «limitata» si ripete ogni mese in una discesa lenta.
* **Le obbligazioni del Tesoro negli ultimi giorni del mese** (prova 66) sono la prima idea da settimane che passa l'esame della miscela
  e una revisione separata (tre revisori, codice indipendente): +0,22% al mese nel 2016-2024 (t 3,6), anche dopo lo studio. Ma nel
  periodo chiuso l'effetto scende a +0,09% al mese e da giugno a settembre 2026 le 4 finestre sono in perdita: **bocciata** (prova 66b).
  Già dal 2021 la parte, al netto dei costi, era debole: un effetto di calendario pubblicato si consuma, come le crypto insegnano.
* **La ricerca di idee del 5 dicembre** (quattro angoli, un revisore per idea): 11 idee, una sola tenuta (la 66). Le idee con un perché
  forte e dati gratuiti per le azioni e i fondi americani stanno finendo; le leve di profitto che restano sono la miscela con la leva
  (decisione del proprietario) e dati nuovi.

## Cosa abbiamo capito il 6 dicembre 2026 (i modelli di prezzo chiesti dal proprietario; 163 nel conto)

* **Lo sconto dei fondi chiusi** (prove 67 e 67b, il modello di prezzo «prezzo contro valore netto», aggiustato per la volatilità del
  fondo): il segnale ordina davvero i fondi (i più a sconto battono i più a premio di circa l'1% al mese, t 4,95), ma **la parte che si
  può comprare** (i 20 più a sconto) contro PCEF guadagnava soprattutto perché teneva più azioni di PCEF: tolto il mercato con lo SPY e
  PCEF nelle quote del passato, lo Sharpe con i costi scende da 0,84 a −0,07. Lezione: un «vantaggio» con un'oscillazione piccola e la
  correlazione 0,5 con lo SPY va sempre provato anche con il mercato tolto, prima di crederci. Il guadagno vero starebbe nel vendere i
  fondi a premio, che non si sa se si possono prendere in prestito e a che prezzo.
* **Il costo del prestito delle azioni** (verifica chiesta dal proprietario, tre cercatori e un revisore): lo storico **non è gratis**
  (gratis solo gli ultimi 12 mesi; dal 2015 a circa 30 dollari al mese da iBorrowDesk o ChartExchange; Interactive Brokers pubblica solo il
  file del giorno). Gli studi dicono che il guadagno dei titoli cari da prestare se ne va quasi tutto nella commissione del prestito; l'unica
  idea costruita sopra (I110) è stata scartata. **Non conviene pagarlo.** Trovato a margine: i volumi venduti allo scoperto di FINRA di ogni
  giorno esistono anche prima dell'agosto 2018, divisi per sistema (FNSQ, FNYX, FORF, verificati dal 2010): la prova 60 aveva scritto il
  contrario (il suo esito non cambia, ma una prova futura può usare anni in più).
* **La ricerca sui modelli matematici** (9 idee, 2 tenute dal revisore): le idee sul flusso degli ordini sono cadute tutte (gli studi non
  sostengono la versione che si può fare con dati gratuiti, o i costi la mangiano).

## La strategia del video (6 dicembre 2026, prova 68)

* **L'incrocio della media a 9 con il VWAP su candele da 3 minuti** (la strategia del video «86% prop firm» mandato dal proprietario),
  provato sulla direzione (il fondo al posto delle opzioni) su quattro indici e sulle 10 azioni più scambiate, 2016-2024: **prima dei
  costi guadagna zero** (−0,12 / +0,16 punti base a operazione, un terzo delle operazioni in guadagno) e fa da 9 a 28 operazioni al giorno:
  i costi lo affondano (Sharpe da −0,56 a −6,72). È la sesta regola in giornata che muore così (prove 1, 2, 17, 23, 35). Per le crypto
  (area della loro sessione) le commissioni di Binance sono più alte (0,05% a ordine), quindi ci si aspetta di peggio.

* **Su Morgan Stanley, il titolo del video (prova 68b; 180 nel conto).** Le impostazioni sono quelle di TradingView (media a 9 sulla chiusura, VWAP della seduta; anche il VWAP di serie su (H+L+C)/3). 2016-2024: Sharpe −3,36 e −4,02, bocciata. **Il periodo del video**, aperto solo per MS su decisione del proprietario: −41,4% e −31,2% con 10'000 dollari, contro il +200,1% del video; 819 operazioni contro 174, 26,5% vincenti contro 55,8%, vincita media 28 dollari contro 382. Senza costi quasi zero (−4,6% e −0,3%). **Capito:** i numeri del video non vengono dalle regole che mostra; con 174 operazioni e 382 dollari di vincita media su 10'000 (3,8% a operazione) servono un'altra cadenza, filtri non detti o la leva. Non si cerca la regola che rifà i suoi numeri: sarebbe cercare nel periodo chiuso.
  **Correzione del 7 dicembre** (altre immagini del proprietario): il controllo del video è sui future dell'S&P 500 (prezzi intorno a 7'700, «My Funded Futures», «4 minis / 40 micros»; «MS» era probabilmente «MES») e arriva al 2026 («10 Feb 2026», «29 May 2026»). Avevo letto male le date: il periodo provato su MS non è quello del video. Lo SPY, che segue quel future, nella prova 68 non guadagna niente prima dei costi (2016-2024). Al proprietario: il codice dello script del video, oppure il suo sì per lo SPY nel 2026 (apre il periodo chiuso per lo SPY; da leggere, non decide).
* **Sullo S&P 500 nel periodo vero del video, con un contratto future (prova 68c; 183 nel conto; 7 dic 2026).** Le immagini nuove confermano le impostazioni della prova 68 (seduta regolare, VWAP che riparte all'apertura su ohlc4, «first pullback after cross» = variante B). Dal 10 novembre 2025 all'11 settembre 2026, 500 quote SPY (1 contratto ES) su 10'000 dollari: 615 e 488 operazioni contro 174, il 31-34% di vincenti contro il 55,8%, +0,10 e +0,12 punti base a operazione prima dei costi (t 0,2) contro circa +3; senza costi +19% e +20%, con i costi veri di un future il conto si azzera. **Capito:** strumento, quantità e impostazioni ora sono quelli del video (vincita e perdita media in punti dell'indice della stessa grandezza), ma la regola mostrata non ha vantaggio né nel 2016-2024 né nel 2026; il video opera in un terzo delle sedute con un terzo delle operazioni: il suo script ha filtri che non mostra. Famiglia chiusa.
* **Lo studio della rete SSRN sul VWAP (prova 71; 187 nel conto; 7 dic 2026).** Zarattini e Aziz (2023): su candele da 1 minuto, sempre dentro, comprati sopra il VWAP e venduti sotto. **Rifatto quasi uguale prima dei costi** (QQQ 2018-2023: +669% contro +671%, Sharpe 2,13 contro 2,1): i nostri dati e il nostro programma tornano. Ma il vantaggio è +0,65 punti base a operazione su QQQ (+0,20 sullo SPY) con 15-17 giri al giorno, e i costi veri sono 1,1-1,3 punti base per lato: **con i costi il conto si azzera**; bocciata. **Capito:** il vantaggio sul minuto dopo il VWAP è vero (t 4,7 su QQQ) ma vive solo con le commissioni dello studio (un decimo di quelle vere) e senza slittamento; per noi serve una versione con molti meno giri (idea I115, candele da 5 minuti, proposta dallo studio stesso).
* **Il VWAP su candele da 5 minuti (prova 72; 191 nel conto; 7 dic 2026).** La scala proposta dallo studio stesso, per girare meno. **Bocciata, come scritto prima.** Prima dei costi QQQ guadagna +0,88 punti base a giro (Sharpe 1,00 senza costi, +345% nel 2016-2024), ma i giri scendono solo da 15,6 a 6,6 al giorno e ogni giro costa circa 2,4 punti base: con i costi −95%. **Capito:** il vantaggio sul VWAP cresce troppo poco con la scala per pagare i costi di un conto normale; la famiglia si chiude (altre scale sarebbero cercare il numero giusto sui dati).
* **La ricerca negli studi sul trading (SSRN e dintorni; 7 dic 2026; `IDEE_DA_SSRN.md`).** SSRN rifiuta gli accessi automatici e il blocco non è stato aggirato; coperti lo stesso circa 240 studi (copie degli autori, riviste, NBER, arXiv, Quantpedia, autori pratici), circa 2'200 titoli e **326 segnali pubblicati ricalcolati** sui rendimenti della raccolta Open Source Asset Pricing (senza i mesi dal 2025). **Nessuna idea nuova regge**: il filtro ne ha scelte 8, gli 8 scettici le hanno smontate tutte (I116-I123, scartate prima del calcolo); restano tre piste da capire (I124-I126). **Capito:** dopo la pubblicazione resta circa metà dell'effetto (47% in media, calcolo nostro); dei 207 segnali, 28 hanno t ≥ 2 nel 2015-2024 ma metà può essere fortuna (i placebo ne danno il 7%); solo 5 reggono anche sulle aziende grandi e a pesi per valore. Un'anomalia con Sharpe lordo 0,4-0,7 non può passare il nostro esame su 9 anni nemmeno intera (t atteso 1-2): servono molte scommesse indipendenti e costi bassi, o uno Sharpe lordo sopra 1, e un campione degli autori che finisca prima del 2016. Da capire: la redditività lorda rende 1,16% al mese (t 3,3) nella raccolta sulle aziende grandi a pesi per valore, contro t 1,06 nella nostra prova 31 (I124).
* **Il giro su tutto il catalogo di SSRN (7 dic 2026; `IDEE_DA_SSRN_CATALOGO.md`). Aggiornamento dello stesso giorno: le 29 idee non sono bocciate, si provano sui dati (decisione del proprietario, riga sopra).** Il proprietario: «sei sicuro di non perderti nulla?». Scaricato da Crossref il catalogo pubblico intero (1.521.644 studi, SSRN mai aperto); gli agenti hanno letto oltre 113 mila titoli e riassunti, tenuti 11.146, raggruppati in 152 famiglie (52 nuove, 48 già provate, 28 già scartate, 7 in coda, 17 non fattibili). **Lette a fondo 29 famiglie** (22 nuove, 4 controlli su studi con voto 3, 3 segnalate dal controllo delle nuove non lette): **tutte smontate dagli scettici**, t atteso per noi con i costi fra −1 e +1; scritte nel registro come I127-I155 con la condizione per riaprirle. Dei 131 studi migliori, 84 erano già in famiglie provate. Ancora da fare stasera, dopo la borsa: 6.826 riassunti sotto la soglia del primo filtro e due campioni a caso di 2.000 fra i riassunti e i titoli che nessun agente ha letto, per misurare quanto sfugge. Da capire: il momento tiene fra le grandi nella raccolta pubblica, le nostre prove 13 e 33 no.
* **Il banco di prova, primi 9 risultati (7 dic 2026; `prove/BANCO.md`, `prove/banco/`).** Dopo la decisione «decidono i dati», un programma comune (rivisto da due revisori separati, un problema bloccante corretto prima dei calcoli) prova le idee della coda con le stesse regole. Lotto 1, provate sui dati del 2016-2024: I136, I138, I118, I155, I96, I146, I131, I128, I71: **tutte bocciate**, da sole e per la miscela. La migliore è la coasimmetria (I118, dal 2021): Sharpe con i costi 0,37 contro 0,67 dello SPY, t 0,72; la peggiore i numeri tondi (I128): 0,84 senza costi ma −11,9 con i costi (si gira ogni giorno). Conto delle prove: 209. Aspettano: I148 (caricatore dei conti della SEC) e I103 (controllo dell'elenco delle coppie); poi i lotti 2-6.
* **11 dicembre: la regola stabile e la prima idea che la passa (decisioni del proprietario).** Con la regola nuova (`METODO.md` sezione 1: battere lo SPY con probabilità almeno 0,80 sui soli dati dell'idea, poi sui suoi dati chiusi) il riconto delle 234 serie (`prove/RICONTO_SPY.md`) fa passare il punto 1 alla prova 14 (SPY e QQQ) e alla prova 61; la prova 14 sul QQQ passa anche i dati chiusi (0,89 contro 0,81 dello SPY), ma il suo vantaggio è il QQQ tenuto, non la regola (sui dati chiusi 1,07 contro 1,09 del QQQ tenuto). **Il proprietario: «Se è una scommessa no!!»**: la prova 14 sul QQQ non va sul demo. Da qui: un'idea che batte lo SPY solo perché tiene un altro indice è una scommessa su quell'indice, non una strategia. Da fare: i dati chiusi della prova 61. Lo schema dell'architettura per il proprietario: https://claude.ai/artifact/HjEhCy4dDBcX5mJC4UVutu
* **8-10 dicembre: fermo per il limite d'uso settimanale, poi conto delle crypto e altre 17 prove (10 dic 2026).** La sessione è rimasta ferma dall'8 dicembre mattina al 10 dicembre sera (limite d'uso settimanale): il demo ha girato da solo, avviato anche dal server delle crypto (valori di fine giornata: 7 dic 29.924,88; 8 dic 30.005,64; 9 dic 30.117,29). Fatto: (1) **taratura del banco** con la prova 15 (`prove/banco/T15_risultati.md`): il programma di allora ridà 0,95 e senza leva il banco dà 0,99 contro 1,00, quindi il banco fa i conti giusti; (2) un difetto trovato dalla taratura: lo SPY pagava 5 + 2 punti base a ordine, ora lo scarto misurato (`BANCO.md`, «I costi»); (3) **lo Sharpe corretto contato come le crypto decide** la condizione (2) (decisione del proprietario dell'8 dicembre, `METODO.md` sezione 1; `simulatore/conto_crypto.py`, `p059.esame_da_sola`); il riconto di tutte le 184 prove già fatte con quel conto: nessuna sopra 0,80, la più alta la prova 61 con 0,37 (`prove/RICONTO_CRYPTO.md`); (4) provate sui dati I119, I105, I48, I93, I106, I126, I9, I123, I94, I152, I149, I97, I107, I95 e la **prova 73**: tutte bocciate (conto 257). La più vicina è la I119 (vendere la paura con SVXY): batte lo SPY (0,89 contro 0,81), costi doppi e trimestri passano, ma la probabilità che non sia fortuna è 0,23. Restano: il lotto 6 (I92, I90, I122, I51, I145, I108, lasciato a metà dal limite d'uso), le schede dei lotti 7 e 8, le idee che aspettano la SEC (il segreto `SEC_CONTATTO` è ancora vuoto) e le forme nuove per I98, I130, I137.
* **Il banco di prova, la notte fra il 7 e l'8 dicembre (lotti 3-5).** Segnali di 15 idee nuove con dati gratuiti senza la SEC (commit b6dfcac9, revisione separata con due revisori). Provate sui dati del 2016-2024 le 7 che le correzioni non toccano: I104, I120, I99, I109, I127, I139, I141: **tutte bocciate**, da sole e per la miscela. Le migliori arrivano a 0,41 di Sharpe con i costi (I109, I139, I141) contro 0,73-0,78 dello SPY; nessuna supera lo SPY da sola e nessuna entra nella miscela (campionamenti dal 3% al 37%, soglia 80%). Conto delle prove: 227. I152 è da rilanciare (il sito della Fed di St. Louis non ha risposto). Le altre 7 (I9, I119, I105, I48, I123, I94, I95) aspettano le correzioni della revisione (un problema Alto: per la I95 l'indice COR3M della CBOE prima del luglio 2021 è ricostruito dopo, non pubblicato allora). I149, I126 e I97 aspettano tre forme nuove del banco. Il segreto `SEC_CONTATTO` su GitHub è ancora vuoto (lancio delle 23:33).
* **Misura 75 del 7 dicembre** (46 sedute dal 1° ottobre): miscela −4,56%, SPY −4,53%; nessuna serie da guardare, nessuna differenza del demo oltre la tolleranza (`prove/M075_risultati.md`).
* **Da tenere a mente (letture della prova 68):** il «t sulla media di ogni giorno» pesa di più i giorni con poche operazioni e può sembrare un vantaggio (8,23 contro 1,46 per operazione): non entra negli esami. Il conto che arriva a zero con i costi doppi in `p068.conto` andava avanti con i rendimenti senza costi; nella 68b si chiude, la prova 68 resta com'è (esito invariato).

## I giorni nuovi dal 1° ottobre e il demo contro le sue regole (6 dicembre 2026, misura 75)

* **Il demo fa quello che dicono le regole** (`prove/M075_risultati.md`): 18 sere della miscela dall'11 novembre al 4 dicembre, **zero
  differenze** oltre la tolleranza; le quote della calma quando il demo le cambia sono identiche a quelle della ricerca (0,5065 e 0,3342
  il 27 novembre), l'ampiezza uguale (60,6% contro 60,6% il 30 novembre), nessuna sera mancante. Il valore del demo dalla prima sera
  −2,57% contro −2,47% della miscela a tavolino. La misura in avanti del demo è quindi la misura delle regole.
* **Le sei parti si comportano come il passato**: dal 1° ottobre al 4 dicembre (46 sedute) **nessuna serie segnalata**. Ma la miscela
  ha perso quanto lo SPY (−4,56% contro −4,53%): il calo è arrivato con il mercato calmo, quando la calma e l'ampiezza tenevano molto
  investito (il sospetto scritto della prova 15). Il QQQ ha avuto una delle finestre peggiori del 2016-2024 (−11,5%, percentile 4,6); la
  calma sul QQQ −9,4% (differenza con lo SPY al percentile 7, vicino alla soglia del 5).
* **Si rifà ogni lunedì** prima dell'apertura (routine della ricerca, punto 0b), sulla finestra che cresce; dal 7 dicembre il confronto
  legge anche il diario nuovo (leva 1,5).

## La volatilità per decidere la direzione (6 dicembre 2026, prove 69 e 70, domanda del proprietario; 175 nel conto)

* **La paura pagata troppo (prova 69)**: SPY dentro quando la volatilità attesa dal VIX supera di molto quella vera dell'ultimo mese.
  **Bocciata**: Sharpe oltre i contanti 0,43 contro 0,73 dello SPY. Nel 2016-2024 il segnale va al contrario dello studio di Bollerslev,
  Tauchen e Zhou: lo SPY ha reso di più nei mesi in cui la regola stava fuori (+1,31% al mese contro +1,18%). Nel 2008-2015 lo studio
  reggeva (t 2,94): **l'effetto c'era e dopo il 2015 non c'è più**. Ad aprile 2020 era fuori (+12,7% perso), come temuto. Si muove come la
  calma della miscela (correlazione 0,68): non aggiunge niente.
* **Le azioni lotteria (prova 70)**: comprate le azioni dell'S&P 500 senza salti nel mese, vendute quelle con i salti più grandi.
  **Bocciata**: Sharpe −0,52. **Nelle grandi aziende americane del 2016-2024 il salto del mese non dice niente sul mese dopo**: i cinque
  gruppi rendono quasi uguale (differenza −0,07% al mese, t −0,17). Il lato venduto si muove 1,4 volte il mercato e in salita costa.
* **Cosa abbiamo capito**: con i dati gratuiti, la volatilità (dell'indice o della singola azione) non ha detto la direzione nel
  2016-2024. Serve a decidere **quanto** investire (la prova 15 nella miscela), non **dove**. Resta non provata la volatilità delle opzioni
  di ogni azione (gli studi più forti), perché i prezzi storici delle opzioni partono dal 2024.

## Cosa non è fatto, e perché

* ~~I prezzi del periodo chiuso (dal 2025) non sono stati scaricati~~ (superato: il periodo chiuso è stato aperto 8 volte, per
  famiglie diverse, dal 25 ottobre al 26 novembre; vedi `REGISTRO.md`).
* Il simulatore gira su un titolo alla volta: la prova 1 (2 titoli × 3 varianti di costo, 880'000 minuti ciascuno) ha impiegato 4
  minuti. Il simulatore a più titoli adesso c'è.
* Le commissioni di Interactive Brokers (0,005 dollari per azione, minimo 1) sono **da verificare** sul listino ufficiale.
* **Le chiusure giornaliere di SPY di Alpaca** (trovato dal revisore della prova 37, controllato dalla sessione il 16 nov 2026):
  contro Yahoo, in marzo 2020 14 giorni su 22 differiscono di più di 5 punti base (fino a 287), nel 2019 15 su 252. Le usano lo SPY di
  riferimento di tutte le prove e le parti delle prove 15 e 16, quindi la miscela della prova 25 sul demo. Da rifare: le prove 15, 16 e
  25 con le chiusure ufficiali (Yahoo) e vedere se cambia qualcosa; non urgente per gli esiti già bocciati, importante per la miscela.
  **Fatto il 17 nov 2026** (`prove/P025c_risultati.md`, controllo, non è una prova): SPY differisce oltre 5 punti base in 81 chiusure
  su 2'264 (fino a 287) e 26 aperture, QQQ in 1 chiusura; con le chiusure ufficiali le parti delle prove 15 e 16 cambiano di 0-0,02
  di Sharpe e **la miscela resta 1,08** (correlazione 0,9996 con la serie di prima) contro 0,87 del tenere lo SPY (0,89 con Alpaca):
  resta sul demo come è. Lo SPY di riferimento delle prove passate era un poco più alto del vero (0,89 contro 0,87): le bocciature
  contro lo SPY restano tali.
* **Il margine del conto demo con la leva della miscela** (revisione del 5 dicembre 2026, `avanti/REVISIONE_LEVA.md`, punti AZ1 e AZ2):
  il codice legge il potere d'acquisto ma non lo usa; con il mercato calmo, nei giorni della banca centrale, la prova 45 può essere
  rifiutata per margine. Da fare dopo le prime giornate con la leva (8 e 9 dicembre, `controlla`): un controllo del margine prima degli
  ordini, o un limite della miscela rispetto all'equity del conto; il tetto di sicurezza anche per ogni fondo, e calcolato prima di
  cancellare gli ordini vecchi. Prima dei soldi veri: uno stop sulle perdite della miscela con la leva (la peggiore del passato −21,7%).
* **Dalla revisione della ripartenza del demo** (6 dicembre 2026, `avanti/REVISIONE_RIPARTENZA.md`, approvata al secondo giro; Medi e
  Bassi aperti): AZ20, quando il controllo del valore ferma una strategia il lavoro diventa rosso ma la Plancia non lo dice (e la prova 45
  scrive poi «avvio in ritardo»): serve un allarme come per le righe aperte; AZ11, con 10'000 e azioni intere la prima candela investe
  circa 8'200 su 9'800 e la commissione minima pesa circa 0,24% al giorno: i risultati non si confrontano del tutto con le prove; AZ13,
  sotto 25'000 dollari di conto Alpaca blocca le compravendite nello stesso giorno (decisione del proprietario: fermarle nel codice o
  rimettere soldi finti; un versamento obbliga ad aggiornare `conto_condiviso.json`); AZ12, i capitali stanno nel codice e non nello
  stato della partenza; AZ21, manca un test che il controllo venga chiamato prima degli ordini; gli altri Bassi nel rapporto.
* **Il conto dello Sharpe corretto** (`carica_serie`) comprende anche le 9 serie `*_chiuso` (trovato dal revisore della prova 37):
  conta di più le prove (più prudente), ma usa serie con date del periodo chiuso; da decidere se escluderle.

## Il prossimo passo (27 novembre 2026)

* **Le regole di metodo I73-I75** (`REGISTRO.md`, sezione 2) si scrivono in `METODO.md` prima della prossima prova a cui servono: due
  campioni per le idee giornaliere su indici e fondi, contanti al tasso dei buoni del Tesoro, misura a tavolino sui giorni dal 1°
  ottobre 2026.
* **La coda delle idee**: le I62-I72 dell'audit, a partire da quelle con dati già nostri (I63, I65, I67, I68) e dalla famiglia mai
  provata delle opzioni (I62).
* **Gli archivi delle azioni societarie** rinnovati sul lavoro della ricerca (`rinnova_azioni`, lanciato il 27 novembre); il risultato
  in `prove/RINNOVO_AZIONI_risultati.md`.
* **Le correzioni dell'audit che toccano gli ordini**: fatte e approvate il 27 e 28 novembre (quattro giri di revisione,
  `avanti/REVISIONE_AUDIT.md`). La chiusura delle 15:55 dopo un guasto lungo di Alpaca resta com'è (la copre la routine delle 15:20 di
  New York); restano solo alcuni test in più sulle esclusioni per nome della prova 45.
* ~~Verificare il salto di NVDA e il dividendo in più di QQQ~~ (fatto il 27 novembre: veri). Lo scarto nei primi e negli ultimi
  minuti ora si misura sul demo (`avanti/resoconto.md`).
