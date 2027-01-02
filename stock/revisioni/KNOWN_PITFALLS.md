# Errori ricorrenti nelle prove delle azioni (la lista cresce, non si accorcia)
1. **Costo d'asta quasi zero** (prova 13): un costo «misurato» come scostamento dell'asta dalle barre vicine non è un costo di scambio.
   Cercare: costi per lato sotto 0,01% o ricavati dai dati della prova stessa; rifare con 0,5 / 1 / 2 punti base.
2. **Asta sostituita dalla barra al minuto** (prova 13): la barra 16:00 o 09:30 di Alpaca non è il prezzo d'asta.
3. **«Batte lo SPY» con il solo Sharpe più alto** (prova 17; corretto in `ricerca/prova_001/esame.py:79-88` il 12 dicembre): controllare
   che la prova chieda anche la probabilità ≥ 0,80.
4. **Prezzi aggiustati per frazionamenti futuri** usati per la capitalizzazione (prova 22, trovato dalla 23): sguardo nel futuro.
5. **Giorni efficaci oltre i giorni veri** (prova 34): `esame.rapporto_robusto` sopra 1 alza il t (4,33 contro 3,66); rifare con il tetto. Tornato nella 224 e nella 235 (t 3,54 → 2,95, 2a 0,807 → 0,765): riportare sempre i due numeri con il tetto, più il t su settimane e mesi.
6. **Ora del VIX** (prova 34): il VIX chiude alle 16:15, lo SPY alle 16:00; un ordine alla chiusura dello stesso giorno con il VIX di quel
   giorno sarebbe sguardo nel futuro. Controllare il ritardo (`shift`) e la correlazione delle variazioni nello stesso giorno (circa −0,7).
7. **Picco della griglia** (prova 34): la variante migliore a R=10 con i vicini 0,66-0,87; giudicare la famiglia, non il punto.
8. **Storia di git bloccata per l'area** (prove 13, 17, 34): l'ordine regole → calcolo non si verifica con `git log`; usare gli orari dei
   file e chiedere la verifica a una sessione fuori dall'area.
9. **Costi diversi da `stock/README.md`** (prova 34: 0,01% invece di 0,02% per lato, prestito 0,3% invece di 3%; prova 40: fondi IEF, TLT, GLD a 0,02% invece dello 0,05% «sulle altre»): segnalare e rifare con i
   valori del README.
10. **Interruttore in cartella illeggibile** (servizio v2): file di controllo sotto `/etc/trading-stock` (700 root) con `DynamicUser`:
    `Path.exists()` solleva o risponde «no». Cercare: percorsi in `/etc/trading-stock` letti dal codice; test che spostano il percorso.
11. **Quote col prezzo di ieri e ribilancio ogni giorno** (servizio v2): ordine all'asta di oggi, posizione oltre il conto nei rialzi;
    la prova non ribilancia. Cercare: `valore / prezzo` con la chiusura di ieri, ordini per ogni differenza diversa da zero.
12. **Conto N sbagliato fra prove sorelle** (prova 40: N=32 con «12 varianti delle 40, 41, 42», ma la 41 ne ha 5 → 33). Cercare: N scritto nelle
    regole contro il numero di varianti nelle regole delle prove citate.
13. **Fondo nel resto che guadagna in poche crisi** (prova 40): il contributo di TLT viene per il 64% da 2008, 2011, 2020. Cercare: scomporre
    il contributo del secondo fondo per anno e in tempismo e livello; sotto-periodi prima e dopo il 2022 (titoli e azioni insieme).
14. **Rilancio che spegne il registro in silenzio** (prova 40, `prova.py:57-58`): anche le FALLITE non si registrano. Cercare: `registra = lambda`.
15. **Riga del registro senza regole e commit** (`stock/REGISTRO.md` righe 40-42): colonna «regole» mancante, colonne spostate.
16. **Fonte che risponde 200 con dati vecchi** (servizio, 15 dicembre): il primo 200 vince e la riserva non si prova; il giorno si ferma.
    Cercare: `if v: return` nei lettori di dati senza controllo del giorno richiesto.
17. **Simbolo di una società riusato da un fondo** (prova 64): Alpaca non tiene la storia dei simboli; SDC, HLTH, STRN, CAPA sono società con il
    simbolo poi preso da un fondo nato dopo il 2024. La regola «attivo e uscito» non le vede. Cercare: stato attivo con ultimo prezzo prima della
    fine dei dati, volume del primo giorno sopra 1 milione, prezzo che va quasi a zero; primo prezzo Alpaca dopo il lancio vero (HACK).
18. **Esposizione che cresce senza ribilancio oltre il margine** (prova 64): quote fisse sul 5% del capitale, corti che salgono, capitale che
    scende: lorda fino a 5 volte, contanti negativi senza interessi. Cercare: `max(0.0, eq_prec - lunghe)`; misurare lungo + corto / capitale.
    Tornato nella 109 come Bloccante (vedi 37).
19. **Corto confrontato con il suo specchio** (prova 64): per un corto coperto «battere il paniere comprato» è quasi automatico; misurare anche
    contro la gamba lunga tenuta (QQQ o SPY).
20. **Richiesta di dati che arriva a oggi** (servizio, 16 dicembre): il piano gratuito di Alpaca risponde 403 ai dati SIP recenti; con fine = ieri + 1
    giorno il giro della finestra non ha mai deciso. Cercare: `timedelta(days=1)` nella fine delle richieste di barre.
21. **Allarme cancellato dal giro dopo** (servizio, 16 dicembre): un giro senza decisione che scrive `allarmi/...: None` nasconde in 5 minuti il
    problema della finestra. Cercare: azzeramenti di allarmi nei rami che non hanno fatto il lavoro.
22. **Ordine «cls» sul demo di Alpaca** (servizio, 16 dicembre): scade o si esegue in parte; con un ordine a mercato l'esecuzione parziale lascia mezza
    posizione senza allarme se la regola compra solo con posizione zero. Cercare: `attuali == 0` come condizione d'acquisto senza rilettura dell'ordine.
23. **Elenco di Alpaca senza i titoli usciti dopo il 2022** (prove 13 e 021->039, 17 dicembre): `dati/titoli_alpaca.csv` ha 2.125 inattivi, quasi tutti
    con ultimo prezzo nel 2018-2022; 14, 10, 17, 25 nel 2023-2026; WBA, ANSS, HES, JNPR, SPLK, PXD, ATVI mancano. Dal 2023 l'universo è fatto di
    sopravvissuti. Cercare: anno dell'ultimo prezzo dei simboli inattivi; quota degli ammessi oggi inattivi per anno; rifare togliendo gli usciti nel 2018-2022.
24. **Corti che guadagnano solo sui titoli non prestabili** (021->039): quota non prestabile a caso (md5) e prestito fisso al 10% lasciano vendere
    SMX, MLGO, RGC, HOLO; nel 2025-2026 +25,0% l'anno dai non prestabili, −1,9% dai prestabili; solo prestabili −0,19. Cercare: `NON_PRESTABILE`,
    `PREST_ALTRI`; dividere il guadagno dei corti con `facile_prestito`. Tornato nella 109 (Alto): su Alpaca 7 prestabili su 68 candidati recenti;
    il segno di oggi è distorto per gli eventi vecchi (arriva dopo il crollo): usare i candidati più recenti.
25. **Periodo chiuso giudicato senza le regole della prova** (13): `CHIUSO_2025_2026.md` non riporta il beta che le regole chiedono (±0,3); nel 2025-2026
    beta 1,00 sulla notte contro 0,00 prima. Cercare: condizioni del «periodo chiuso» in REGOLE.md contro le colonne di `chiuso_gruppo1.scrivi`.
26. **Giorni saltati contati su tutto il calendario** (13): «227 giorni saltati» sono il 2016 (riempimento della finestra), letti come «227 su 488».
    Cercare: contatori di `serie_notte`/`serie_variante` riportati nelle note del periodo chiuso.
27. **Stesso titolo sotto due simboli** (021->039): PHH e BYAH (Park Ha Biological) entrambi nel pannello, stesso salto −92,7% lo stesso giorno.
    Cercare: coppie di simboli con lo stesso nome nell'elenco o rendimenti identici negli stessi giorni.
28. **Placebo dentro la dispersione dello sconto** (prova 88; stesso schema nella 80): il placebo e i controlli negativi allargano V e alzano la
    soglia (0,83 contro 0,12 senza): la prob. con sconto della V3 passa da 0,998 a 0,71. Non è un errore se scritto prima, ma decide l'esito:
    misurare con e senza e chiedere una regola sola per l'area. Cercare: `tutti = [...] for v in fin` con il placebo, `v_simmetrica(tutti)`.
29. **Orario controllato prima di scaricare i dati** (secondo demo, 17 dicembre): `/v2/clock` letto all'inizio, poi minuti di scarichi, poi l'ordine;
    un ordine «day» a borsa chiusa Alpaca lo mette in coda per l'apertura. Cercare: `minuti`/`is_open` calcolati una volta e usati dopo scarichi lenti.
30. **Partenza del paper dentro una finestra già cominciata** (20, paper e secondo demo, 18 dicembre): la regola «finestre con l'entrata prima del primo
    giorno saltate» serve all'inizio dei dati; usata alla partenza salta la finestra in corso (Natale, 17/12 → 4/1) e apre quella dopo (Capodanno,
    23/12 → 8/1), che la regola non tiene mai perché sovrapposta (7 anni su 7 nel 2016-2024). Cercare: motore che riceve solo i giorni dalla partenza
    (`inizio` come riga 0); confrontare le finestre con una partenza di un mese prima (solo date, `repro_regole_20.py`).
31. **Una fonte giù ferma tutte le strategie del conto** (secondo demo): errori delle fonti in un'unica lista di blocchi del giro; entrate e uscite a
    calendario di strategie che quella fonte non usano slittano di un giorno. Cercare: `dati["errori"]` aggiunti ai `blocchi` di tutto il giro.
32. **Regola che usa un dato prima che sia pubblicato** (56): «dato del giovedì alla chiusura del venerdì», ma FRED lo pubblica dopo; il paper che segue
    la regola misura una cosa non eseguibile. Cercare: `giorno_dati = d − 1` con fonti in ritardo; misurare l'ordine 1-2 giorni dopo
    (56: Sharpe oltre i contanti 0,737 → 0,695, `repro_ritardi_56_96.py`).
33. **Contanti senza interessi nel demo contro prove «sul conto»** (88, 96): il demo non incassa il DTB3; confrontare oltre i contanti. Cercare: prove
    con contanti dentro eseguite su un conto che non paga interessi.
34. **Quote intere con parti piccole** (secondo demo e regola sul VIX): una parte da 10.000 $ sullo SPY a 719 $ compra 13 quote su 13,9 (93,5%).
    Cercare: `math.floor` sulla somma delle quote volute, margini sopra lo scarto atteso.
35. **Testi che dicono un'uscita diversa dal codice** (18 dicembre): README del demo («la prova vende e ricompra»: il motore paga solo la differenza di
    quote), commento «cls» rimasto, «fuori per 4 settimane» in `ELENCO_PROVE.md`. Cercare: descrizioni dell'uscita in README, docstring e schede.
36. **Scorpori registrati come raggruppamenti** (109): l'elenco `reverse_split` di Alpaca contiene separazioni di società (AA, TGNA, CNX, DLPH,
    DDR, SRC, WRK...): al giorno D il prezzo grezzo cambia di ×0,5-1,5, non del rapporto (20 eventi su 329). Cercare: salto del grezzo a D diviso
    il rapporto fuori da 0,5-2 (`repro_prova109.py:controlli_dati`). Altri casi nella 136 (22/12): LILA 21/6/2016 (−88% contro −2% vero),
    BIP 31/3/2020 (−90% contro −9%), BEP 30/7/2020; e due società sullo stesso simbolo (ARNC 2020) (`ricerca/prova_136/risultati/errori_dati.csv`).
37. **Conto senza margine che attraversa i rialzi improvvisi e va sotto zero** (109): quote fisse all'entrata, nessuna chiusura forzata; un corto
    arriva a 30 volte il conto (SDOT ×22,6), −90,7% e +609% in due giorni; con l'entrata un giorno dopo il conto scende a −28% e «risale». Cercare:
    `Eq +=` senza controllo di `Eq <= 0`; misurare corti/conto e giorni sotto il requisito di mantenimento (corti sotto 5 $: max 2,50 $ a quota,
    100%; da 5 $: max 5 $ a quota, 30%; lungo 25%) e rifare con la chiusura forzata (`repro_prova109.py:conto`, `forzata=True`).
38. **Fondi quotati negli eventi delle società** (109): un quarto degli eventi sono fondi a leva, inversi, sulla volatilità o chiusi; corto su un
    fondo inverso + SPY lungo = lungo due volte sulla borsa. Cercare: simboli di fondi nell'elenco degli eventi; dividere il guadagno fra società e
    fondi (`repro_prova109_fondi.py`).
39. **Eventi «senza barre» descritti come titoli ritirati** (109): sono titoli fuori borsa e fondi comuni (simboli in …F, …Y, …X); Alpaca non ha
    barre nemmeno con `asof` = giorno dell'evento (0 su 40). Cercare: frasi sulla sopravvivenza senza un controllo a campione con `asof`.
40. **Scorpori e distribuzioni durante un corto con prezzi aggiustati solo per i raggruppamenti** (109, SITC 1/10/2024): lo scorporo diventa un
    guadagno del corto (0,24 contro 0,80 su Yahoo). Cercare: `adjustment=split` sulla gamba corta; confrontare con Yahoo o con «all».
41. **Sensibilità calcolata su una variante diversa da quella scelta** (109): prestito al 40% e scarti misurati sulla V1, versione fissata V3 (che
    con la tenuta a 113 giorni fa 0,12 contro 0,89). Cercare: «accanto» calcolato solo per la variante 1; rifare per la versione del periodo chiuso.
42. **Interesse del margine sotto il tasso dei contanti** (116): quota oltre 1 con il debito al 3% fisso (è il prestito delle azioni per i corti),
    mentre i buoni del Tesoro a 3 mesi rendono 3,5-5,4% nel 2023-2026: il debito «rende». Alpaca: 6,75% l'anno (5,25% per i migliori), /360,
    anche sul fine settimana. Cercare: `PRESTITO` applicato a `max(P - E, 0)`; rifare con il tasso di Alpaca (116: 0,791 → 0,763).
43. **Chiusure non ufficiali nelle barre giornaliere di Alpaca** (116): 12/3/2020 255,24 contro 248,11 ufficiale; 202 giorni su 2.264 con il
    rapporto Alpaca/Yahoo che salta oltre lo 0,05%. Innocuo per chi scambia all'apertura (è solo la valutazione); sbagliato come prezzo di un
    ordine alla chiusura. Cercare: `Close` delle barre `1Day` usato come prezzo d'ordine; usare le barre da 15 minuti o Yahoo.
44. **File di un fornitore che può riscrivere la storia** (116, SqueezeMetrics: «Upstream corrections can revise historical files»): un file
    scaricato oggi non dice cosa si sapeva allora. Controllare i valori contro una cifra pubblicata allora (DIX: «Short is Long», marzo 2018,
    5,3% contro 2,8%: ripetuta), cercare copie vecchie, e chiedere al paper di salvare una copia al giorno con l'intestazione «Last-Modified».
45. **Vantaggio sullo SPY che dipende dall'ora dell'ordine** (116): apertura t+1, 15:45 di t+1, apertura t+2, 15:45 di t+2 danno 0,75 / 0,82 /
    0,76 / 0,66 contro 0,75-0,76 dello SPY. Misurare sempre le ore vicine e quella che userà il demo (15:40-15:48, barre da 15 minuti), con lo
    SPY sulla stessa ora (`repro_prova116.py`, `esecuzione_sviluppo`). Tornato nella 142 (rotazione sui fondi a leva dopo gli eccessi dell'RSI):
    V3 apertura t+1 1,47 (passa), 15:45 t+1 1,15, chiusura t+1 1,10, apertura t+2 1,37, tutte con il 2022 negativo; un solo scambio di un giorno
    (TECL all'apertura del 24/2/2022, +24,5%) decide l'anno. Segnali di eccesso a un giorno: misurare sempre il ritardo di un giorno
    (`repro_prova142.py`, sezione 5).
46. **Parte «ferma» che tiene le quote con la leva** (secondo demo a leva 2, 21 dicembre): a leva 1 tenere le quote non supera mai il valore
    della parte; a leva 2 (contanti −V) una discesa la porta a 2,25 (−10%), 2,67 (−20%), 6 (−40%), e con tutte le parti del simbolo ferme non
    parte nemmeno la vendita che riporta a 2. Cercare: rami `if s in ferme: vol = quote` senza `min(..., LEVA × valore / prezzo)`; blocchi «tutte
    ferme» che fermano anche le vendite; provare con prezzo −20% e la parte ferma.
47. **Elenco dei titoli di Alpaca incompleto** (134 e 140, 22 dicembre): `/v2/assets` (attivi e non attivi) non restituisce molte società uscite
    (TWTR, FRC, SIVB, ATVI, MRO, PXD; anche ROKU, AVB, QRVO, WBD, EA, KVUE, uscite nel 2026 per fusione o acquisto: la prima stesura di questa voce le
    credeva quotate, corretto dalla 140); e il filtro `BORSE` di `dati_comuni` lascia fuori le borse BATS e TXSE (CBOE, ET: 1-2 titoli quotati al mese).
    Delle 500 più scambiate ne mancano dal 13,6% (2016) al 3,9% (2024). Effetto sulla 13: +0,10 punti l'anno nello sviluppo, +0,01 nel 2025-2026
    (prova 140). Cercare: simboli presi da un elenco del broker invece che dalle barre; rimedio della 134: chiedere le barre di tutti i simboli da 1 a
    4 lettere e legare ogni simbolo alla società giusta.
48. **Dividendi e chiusure dei fondi su Alpaca** (141, controllo del 22 dicembre): ad Alpaca mancano distribuzioni (DBMF 27/12/2019: 0,036 $ contro
    2,29 $ di Yahoo; SPY 18/3/2016); BTAL 2024 manca dall'elenco delle operazioni ma è nella rettifica dei prezzi; a marzo 2020 le chiusure
    differiscono da Yahoo fino a 2,7% su SPY, 2,0% su SSO e 13,2% su UPRO; DBMF ha barre senza scambi (46 nel 2019, 55 nel 2020). Cercare: fondi presi
    da Alpaca senza un confronto con Yahoo anno per anno su dividendi e chiusure.
49. **Soglie di una strategia pubblica tarate sugli stessi anni dell'esame** (142, «TQQQ for the long term» dei forum): la pagina citata dalle regole
    scrive «published after 2020 and tuned to the 2020 crash [...] treat everything up to the publication date as in-sample»; le prove dei forum non
    si contano e la probabilità dell'esame sugli anni prima non vale. Cercare: regole con «forum», «Composer», «TradingView», «strategia pubblica»;
    trovare la data di pubblicazione; giudicare sugli anni dopo (142: 2022-2024 Sharpe 1,12 contro 0,34, t 2,13) e sul periodo chiuso.
50. **Anni contati sulla somma dei giorni con fondi a leva** (142; per le crypto è l'«esame-9» del 26 novembre): `esame.py:54-56` conta l'anno come
    media × 252; con volatilità 39-68% la somma resta positiva quando il conto perde (V3 2018: conto +0,8%, composto oltre i contanti −1,1%; V1
    −3,5%). Cercare: anni vicini a zero in prove con volatilità sopra il 30%; riportare accanto il composto oltre i contanti.
51. **Simboli riusati nell'archivio dei prezzi della 134** (trovata nella 48): sotto FI il pannello ha Frank's International fino al 2021 e Fiserv
    solo dal 2023 (prima FISV); Fiserv 2016-2022 manca. `prova_134/pulizia.py` tiene «la serie più lunga» fra simboli e date «asof» diverse:
    con un simbolo riusato può tenere la società sbagliata. Cercare: simboli cambiati negli anni (FISV→FI, FB→META, ecc.) e serie che saltano
    di prezzo il giorno del cambio; controllare le prove che leggono l'archivio della 134 (134, 139, 48).
52. **Simbolo preso dal prefisso del documento SEC che è di un'altra società** (144): `prova_144/copertura.py` accetta il simbolo ricavato dal solo
    nome del file (CWI letto come fondo SPDR, CPA come Copa Holdings, LPI come Laredo Petroleum, +435% falso). Cercare: eventi legati da una sola
    fonte, rendimenti enormi, titoli che continuano a scambiare dopo la fusione. Correggere prima di riusare `copertura_eventi.csv`.
53. **Raggruppamenti non applicati nelle barre di Alpaca quando la società ha cambiato simbolo** (149): chieste col simbolo vecchio non hanno il
    raggruppamento registrato sotto il nuovo (AVRO→TECX 12 a 1, NLNK→LUMO 9 a 1, RPHM→OKUR 10 a 1, ABIO→ORKA 12 a 1); altri mancano del tutto; la rettifica
    completa gonfia i dividendi straordinari (PharmAthene +159% contro +19%). Escono guadagni falsi enormi. Cercare: rendimenti di un giorno oltre ±50% vicini a
    un rapporto intero, cambi di simbolo lo stesso giorno. La 13 è stata controllata il 22/12 (`repro_audit_13_raggruppamenti.py`): nessuna posizione con un
    guadagno falso trovata; senza le notti oltre 50% fa 11,65% lordo contro 11,17% (2016-2024) e 21,07% contro 22,16% (2025-2026).
54. **Interessi del margine contati dalla data dello scambio** (153): Alpaca li conta sul saldo a debito alla data di **regolamento** (T+1), su 360 giorni.
    Per un debito di pochi giorni che si chiude a fine mese pesa: l'ultima seduta è un venerdì il 42% delle volte e il fine settimana dopo la vendita si
    paga (56 giorni l'anno invece di 47; parte aggiunta 1,52 → 1,35). Cercare: `max(-K, 0) * tasso / 360 * giorni` con il saldo della sera prima;
    rifare con il saldo di una seduta prima (`repro_prova153.py`, `regolamento=1`). Stesso schema in `demo2/esegui.py:462-470`.
55. **Controllo spostato giudicato al netto di costi e debito** (153): con 11-12 punti base di spese a finestra non guadagna quasi nessun calendario (98% dei
    3.000 a caso), quindi «il controllo non guadagna» passa da solo. Cercare: placebo con soglia zero sul netto; chiedere il rango fra calendari a
    caso con le stesse spese (`repro_prova153.py`, `calendari_a_caso`).
56. **Scorporo registrato come frazionamento** (154): su yfinance lo scorporo degli immobiliari da XLF (settembre 2016) compare fra i frazionamenti; applicato
    alle quote in circolazione crea un riscatto falso del 19%. Cercare: `splits` di yfinance usati sulle quote dei fondi; confrontare il salto con il NAV.
57. **Discesa pari giudicata peggiore** (155): se nel crollo la strategia era SPY puro, `discesa >= discesa_spy` può dare «no» per 3e-16. Cercare: confronto senza
    tolleranza; usare 1e-9. Controllate il 23/12 le prove con le discese in `varianti.csv`: solo 129 e 136 avevano lo stesso «no», già corretto allora; nelle
    120, 124, 126 e 127 la discesa non è nel registro.
58. **Lettura che passa per caso** (155): criterio, discesa e «sopra il controllo» passano insieme nel 43% di 50.000 rimescolamenti delle quote, perché la quota media è sopra 1,
    la discesa è pari per costruzione e il controllo sceglie male. Cercare: far passare i rimescolamenti dalla lettura intera, non solo dal rendimento
    (`repro_prova155/`).
59. **Soglia su una deviazione stimata con tutta la storia** (155): se la serie si è calmata (0,59 dal 2006 contro 0,24 negli ultimi 60 mesi) la soglia 0,5 vale oggi 1,2.
    Cercare: confrontare la deviazione usata con quella degli ultimi 60 mesi e provare la soglia a ±10 e ±20%.
60. **Data d'annuncio presa dal campo sbagliato** (157): nei riferimenti di Wikipedia `date=` può precedere di 11-15 giorni l'annuncio vero scritto nell'indirizzo (MRCY 2023, AHCO 2022):
    ordini prima della notizia. Cercare: `prova_067/tabella.py` e `prova_078/tabella.py` (prendono `date=` per prima); usare la più tarda fra le due. La 67 e la 78 non
    sono state rifatte: l'errore le aiuterebbe, e non passano lo stesso.
61. **Serie rivista dopo, usata come se fosse nota allora** (56): l'indice dei giornali di FRED cambia nei giorni dopo (l'ultimo valore in media del 25%): 24 decisioni diverse su 469,
    il 6/3/2020 compreso. Cercare: `fredgraph.csv` su indici ricalcolati (EPU, NFCI, PIL); rifare con `alfredgraph.csv` e `vintage_date`.
62. **SPY su giorni diversi dalla strategia** (56): promossa con 0,74 contro 0,73, ma la serie partiva l'8/1/2016 e lo SPY sugli stessi giorni fa 0,767. Cercare «SPY 0,73» accanto a
    serie che non partono il 4/1/2016.
63. **Fortuna del giorno di decisione** (96): decidendo 0-20 giorni prima di fine mese lo Sharpe va da 0,40 a 0,98 (quella scelta 0,91, media 0,64). Cercare: regole mensili o
    settimanali provate in un giorno solo; provare tutti i giorni e le quote scaglionate.
64. **Migliore di una famiglia contro il caso** (20, 50, 56): una regola a caso batte lo SPY il 16-30% delle volte, la migliore di una famiglia il 38-50%. Cercare: confronto con il caso
    fatto sulla sola versione scelta; spostare insieme tutta la griglia e confrontare il massimo.
65. **Dividendi di una società sotto il simbolo di un'altra** (159): nel file comune dei dividendi (`dati/p15_dividendi_alpaca.csv.gz`) B (Barnes e Barrick), COR (CoreSite e Cencora) e AMTD sono simboli riusati; il
    dividendo speciale di Aerojet (5 $, 24/3/2021) sta sotto LMT come regolare; fino a marzo 2020 la data di pagamento è spesso quella dello stacco. Cercare: prove che uniscono dividendi e prezzi per simbolo
    (15, 87, 159); confrontare dividendo su prezzo con lo storico del titolo.
66. **Fattore di aggiustamento di oggi calcolato con la chiusura di oggi** (172, 175; `aste.py` prima del 24/12): il rapporto fra barra e asta di chiusura entra in dati usati alle 15:45. Si vede solo rifacendo i dati con un fattore preso da un'altra fonte (chiusura aggiustata / non aggiustata).
67. **Il prezzo d'apertura delle barre non è l'asta** (6, 12, 13, 117, 122, 140): è il primo scambio di qualunque borsa, a volte di una azione. Chi ordina all'asta prende il prezzo ufficiale (`scarica_aste.py`): la 13 perde un settimo del guadagno; il rimbalzo della 168 spariva.
68. **Versione di riserva letta nel periodo chiuso dopo la bocciatura di quella fissata** (175): va chiamata «scelta dopo» e confermata su dati diversi (come la 176: altri titoli).
69. **Un effetto fatto quasi tutto nel 2020-2021** (172, «oggi»): prima di aprire il periodo chiuso si rifà il conto senza quegli anni.
70. **Modello ad alberi che si ferma da solo** (162, 170): con più di 10.000 righe `HistGradientBoostingRegressor` accende il fermo anticipato e qui si fermava a 10-12 alberi su 200. Scrivere sempre `early_stopping=False` o il numero di alberi usati.
71. **Quota di giorni in guadagno alta e conto in perdita** (160, 161, 164): opzioni vendute e prese di profitto strette danno l'80-92% di giorni buoni e perdono. La quota di giorni si legge solo insieme al guadagno medio.
72. **Un prezzo d'asta sbagliato che regala una notte** (176, PDCE 13/3/2020: asta 18,00 $, barra 9,50 $). Nei conti finali, dove asta e barra distano oltre il 5%, si usa il prezzo peggiore per noi e si dice quante posizioni sono.
73. **Scambi fuori borsa nelle barre fuori orario** (183): le barre `sip` prima delle 9:30 e dopo le 16:00 contengono scambi conclusi fuori dalle borse (codice `D`), quelli della notte tutti alle 8:00 con prezzi vecchi. Un ordine limite si conta eseguito solo su scambi di borsa; si misura quanto cambia l'esito con condizioni di esecuzione più dure prima di fissarne una.
74. **La stessa società con due simboli** (prova 197): l'elenco completo tiene il simbolo vecchio e il nuovo (FI/FISV, BK/BNY): posizione doppia. Cercare: righe con stesso giorno, stesso prezzo e stessa chiusura.
75. **Vendere allo scoperto una società comprata in contanti quella sera** (prova 197, BHVN 3/10/2022): il simbolo passa alla società nuova e la notte sembra un −95%. Cercare: notti sotto −50%, confronto con una seconda fonte.
76. **Barre a volume zero di Alpaca** (206, 207): ripetono l'ultimo prezzo dopo l'uscita dalla borsa e poi attaccano la società nuova con lo stesso simbolo. Cercare: volume 0 in un giorno d'entrata o d'uscita, salti dopo lunghi tratti piatti. Controllo del 28/12 sulla notte fra azioni: al massimo 1 posizione su 35.220 con 10 titoli per lato, 4 su 88.050 con 25.
77. **Vendita il giorno stesso della consegna** (210, 211): azioni ricevute da uno scambio vendute alla chiusura del giorno in cui arrivano al deposito. Cercare: uscita fissa a N sedute; rifare con N+1, N+2 e N+3, soprattutto se cade in un crollo.
78. **Offerte aperte solo sulla carta a chi vive fuori dagli Stati Uniti** (210): leggere nel prospetto i paragrafi sui paesi prima di contare un guadagno da adesione.
79. **Moltiplicatore che ridà il rischio tolto dai freni** (224): portare un conto alla stessa oscillazione dello SPY vuol dire comprare di più proprio quando le strategie hanno ridotto (2008: fino a 1,63, discesa −48% contro −38% senza). Cercare: rapporto fra oscillazioni
    recenti usato come leva; rifare con leva ferma e sugli anni con una crisi lunga (`repro_prova224/prima_del_2016.py`).
80. **Scelta di chi sta dentro fatta dopo averne visto i risultati** (224): battere il 95% delle scelte possibili non la rende innocua. Cercare: confrontare la scelta **mediana** con le parti uguali (se sono pari, il vantaggio è tutto nella scelta), vedere se un criterio senza rendimenti porta agli
    stessi nomi, rifare sugli anni prima (`repro_prova224/scelta.py`).
81. **Frazioni di quota e aste** (224): Alpaca non accetta frazioni con gli ordini d'asta («opg», «cls») né allo scoperto; una prova con quote a frazioni ai prezzi d'asta va rifatta a 15:50 e 9:35 (`repro_prova224/minuti.py`, `esecuzione.py`). Sui fondi sopra 6 $ il margine minimo di Alpaca è il 30%, non il 25%
    del README; secondo Alpaca il limite sui conti sotto 25.000 $ è tolto (pagine lette il 30/12/2026).
82. **Strategia già bocciata che rientra dentro un conto insieme** (224: la 56, bocciata il 23/12): cercare i nomi delle componenti in `INDEX.md`, rifare il conto con i loro dati corretti e senza di loro.
83. **Segnale da un modello stimato con il fondo quasi piatto** (235): stessa formula, altre partenze o finestre, e le probabilità passano da un lato all'altro della soglia (2b 0,29-0,87); una sera con il premio a −0,10 vale 16 punti. Cercare: segno di «prezzo meno
    previsione» senza dire nelle regole come si stima; rifare con 5-10 stime e rovesciare i giorni al limite uno per uno (`repro_prova235/09_stime.py`, `10_stabilita.py`, `17_quattro_giorni.py`).
84. **«Il criterio» del rimescolamento con due letture** (235): in `VAULT.md` è la sola condizione 1 (passano 14 giri su 100), nella prova 1 e 2 insieme (0 su 100). E se la versione vera non passa quel criterio, «0 su 100» dice poco: contare i giri che rendono più della versione vera.
85. **Spese in dollari per azione su prezzi riscalati** (errore del revisore, 235): 0,0043 $ per azione su un VIXY riportato a 1 e sceso a pochi centesimi dava −80%. Cercare: prezzi corretti per frazionamenti futuri o indici che partono da 1 insieme a commissioni per azione.
86. **Prestito dei titoli difficili contato sul valore e non a lotti di 100 azioni** (285): con 10.000 $ molte posizioni sono sotto le 100 azioni e il costo vero è un multiplo; la V1 al 20% passa da 17,27% a 7,62%.
87. **Dove sta il guadagno di una gamba corta** (285): dividere le operazioni con i segni pubblici di prestito difficile (azioni non consegnate della SEC e corti aperti di FINRA attorno all'entrata, `repro_prova285/08_prestito_pubblico.py`, `13_tutti_gli_eventi.py`); se quasi tutto sta nel gruppo difficile, il risultato può non essere eseguibile.
88. **Vendita di tutto eseguita in parte e chiusa** (secondo demo, `ripartisci`): con tutte le quote volute a zero le parti incassano anche il non venduto e il giro dopo è bloccato per sempre. Cercare: proporzioni con divisore zero, e provare sempre «in parte e chiuso» oltre a «in parte e aperto».
89. **Un simbolo di contorno che ferma quello principale** (BOXX e SPY): un motivo del simbolo nuovo messo nei blocchi di tutto il giro (ordine in volo, ordini aperti, quote che non tornano). Cercare ogni elenco che vale per tutti dove entra il simbolo nuovo.
90. **Somma variabile confrontata con la stessa somma media invece che con la stessa oscillazione** (350): dosare la somma con il VIX mette più soldi nelle notti più mosse, quindi contro la somma media uguale (1,18) sembra scegliere il momento (+6,3 punti), contro la somma fissa di pari oscillazione (1,44) è zero e la discesa è peggiore. Cercare: confronti «a somma media uguale»; rifare con la somma fissa che dà la stessa oscillazione, e senza gli anni del VIX alto (`repro_prova350/11_tabelle_rapporto.py`).
91. **Divieto di vendita guardato solo sul prezzo di oggi** (172 e tutte le prove della notte, pesa nella 350): la regola SEC 201 vale anche per la seduta **dopo** il calo del 10% e dal momento del calo anche se il titolo recupera. Cercare: `giu < SSR` senza il minimo di ieri; con il VIX al massimo è l'11% delle vendite, 2,6 punti l'anno. Il minimo del giorno manca in `barre_tutte` e `p167`: limite certo da aperture e chiusure, tarato dove c'è `l_a` (`repro_prova350/07`, `10`).
92. **Regole rilette dopo i risultati** (350, per decisione del proprietario): il numero resta vero, ma il registro e `RISULTATI.md` dicono ancora «non passa» e `vault.lettura_fallita` ferma l'apertura. Cercare: note aggiunte in fondo a REGOLE.md con data dopo `RISULTATI.md`; dirlo nel rapporto e riportare l'esito con le due letture.
93. **Finestra a calendario saltata perché finisce dopo l'ultimo giorno dei dati** (374, `insieme/posizioni.py:77`, vale per ogni conto con la 20: 224, 346, 374): manca Natale 2024 (entrata 17/12/2024, prima di un −3%): 2024 di A da 39,6% a 35,4%. Cercare: `x > len(cal) - 1: continue`; dare alla
    regola il calendario vero dell'anno dopo (sole date) e fermare la posizione all'ultimo giorno.
94. **«Nessun anno in rosso» vero solo nella versione esatta** (374): con l'anno a +0,5%, guardare i vicini (±10 e ±20%), 200 combinazioni a caso dei vicini (`repro_prova374/10_vicini.py`), le ore vere dell'ordine e gli scarti rimescolati (`04_orari.py`). Riportare sempre i tre modi di contare: netto, oltre gli interessi
    composto, media dei giorni (quello dell'esame, che con un conto mosso sta 5 punti sopra).
95. **Chiusura non ufficiale dentro un segnale** (374; vedi 43): con le chiusure delle barre di Alpaca la regola sul VIX è accesa il 16/3/2020 (−10,9%) e il 2020 di un conto a 1,9 scende da 71,7% a 52,9%. Un programma in avanti deve usare le aste di chiusura. Controllare anche le parole delle regole: «altro ieri» rispetto al giorno
    del rendimento o rispetto all'ordine?
96. **«Ogni anno in guadagno» senza dire con quanto margine** (346; vedi 94): il 2022 fa +8,0%, ma va in rosso con 0,017% per lato in più sulla notte, 0,008% se i fondi sono anche in ritardo. Cercare: l'anno più debole; trovare lo scarto per lato che lo porta a zero (`repro_prova346/r07_venduti_e_altro.py`, ultime righe) e scriverlo accanto al voto.
97. **Prove del regista fuori dal controllo dell'ordine** (346): `scripts/parita_aree.py:74` guarda solo `ricerca/prova_*`, non `insieme/`; e le ore scritte a mano nelle note sono dopo quelle dei file (nota 14:20, risultati 14:19; nota 16:30, file 16:08). Cercare: confrontare l'ora scritta con quella dei file; non usarla come prova.
98. **Due note che si contraddicono sull'apertura** (346): una condizione passa a «informa» ma «il resto vale parola per parola» e il resto la chiede ancora. Cercare: dopo ogni nota, rileggere la sezione sul periodo chiuso con la lettura nuova.
