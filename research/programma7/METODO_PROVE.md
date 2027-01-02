# Metodo e scheda dei fatti delle crypto (per chi cerca le idee e per chi calcola una prova)

Solo fatti: il mercato, i dati, le spese, il metodo. Nessun esito di nessuna strategia. **Una riga entra solo se sarebbe vera anche se non avessimo mai provato niente.**
Le regole di una prova nuova scrivono solo quello che cambia rispetto alla parte 2. Tutta la pagina è stata controllata il 1° gennaio 2027; una riga cambiata dopo porta la sua data, e dopo sei mesi si ricontrolla o si toglie.
Chi calcola legge anche `research/programma7/CHI_CALCOLA.md` (errori di programma da non rifare, la macchina).

## 1. Le regole del metodo
1. **Ogni strategia è indipendente** (`research/VAULT.md`). Vede prima il 2021-2024; solo se passa esame e revisione il 2025-2026, una volta sola, con lo stesso codice.
2. **Regole scritte e salvate prima del calcolo**, un file per prova (modello: `research/programma7/MODELLO_REGOLE.md`), al massimo tre versioni fisse, una indicata come principale, tutte riportate.
   Ogni versione fa l'esame da sola. Se ne passa più d'una si apre il periodo chiuso con quella che ha il t più alto, e con una soltanto.
3. Nella strada dell'idea i numeri delle regole si scelgono con un perché, mai guardando i rendimenti; contare i casi si può. Nella **ricerca nei dati** (`REGOLE_COMUNI.md` sezione 4, dal 2 gennaio 2027) si cercano guardando i rendimenti del 2018-2022, con `research/src/anni_di_ricerca.py` che taglia i dati al 31 dicembre 2022, e si giudicano sul 2023-2024, che chi cerca non legge. Nessun tetto alle versioni negli anni di ricerca.
4. **Esame**: `asticella.esame(nuove, list(nuove), base=({}, []))["candidate"][nome]["in_vigore"]` di `research/programma6/asticella.py`, sulla sola serie della strategia (con `base` vuota non legge le altre prove e finisce in un istante).
5. Passa se: netto positivo, ogni anno solare positivo, t robusto da 3 (Newey e West, 4 settimane di ritardo), probabilità che non sia fortuna da 0,80. Per l'esame una settimana a cavallo conta nell'anno del suo lunedì; le tabelle per anno usano i giorni veri.
6. Le altre prove non contano. I numeri «non ufficiali» che leggono serie di altre prove non si guardano e non si riportano.
7. **Nel risultato**, per versione e per anno: netto, lordo, spese, funding, entrate, durata media, quota vinte, vincita e perdita medie, uscite per tipo, perdite peggiori,
   conto ai prezzi peggiori, i controlli scritti prima.
8. **Somma e composto**: l'esame usa la somma delle settimane. Nei controlli scritti a parte «positivo» vuol dire **conto composto**, perché la somma può salire mentre il conto scende.
   Si riportano tutti e due.
9. **Gli anni 2018-2020**: si fanno per ogni versione a cui bastano apertura, chiusura e volume del giorno (niente ordini limite, stop o ore: quelle versioni si dichiarano senza). Conto in dollari da 1.000 USDT, dal primo lunedì con almeno 20 monete ammesse al 27 dicembre 2020, senza funding, spese della parte 5 punto 2.
   Il lato venduto si calcola lo stesso e si scrive che a pronti non si poteva fare. Informa, non blocca.
10. **Verifica prima del calcolo**: chi calcola controlla che le regole si eseguano senza interpretare. I dubbi si chiudono in fondo al file («Chiuso prima del calcolo») e si risalva.
11. Una prova promettente passa da un **revisore separato** prima di aprire il periodo chiuso.
12. Se le regole non dicono che cosa deve succedere nel periodo chiuso: conto composto positivo, Sharpe settimanale almeno la metà di quello del 2021-2024, discesa del conto composto non oltre 1,5 volte, misurata nello stesso modo. Conto nuovo da 1.000 USDT dal 1° gennaio 2025 (dal 6 gennaio se si decide il lunedì), segnali preparati con i dati di prima, settimane dal 6 gennaio 2025.

## 2. Scelte fisse: se le regole della prova non dicono altro, vale questo
### Universo e monete
1. **Universo**: a ogni decisione le 100 monete con la mediana del volume in USDT più alta nei 30 giorni chiusi prima. Se il segnale è un fatto del giorno d (un salto, un crollo, un volume), l'universo e le medie con cui lo si confronta arrivano a d−1. Se la decisione è settimanale e il segnale è una somma su più giorni, arrivano alla domenica compresa.
2. **Giorni richiesti**: tutti e 30, ognuno con la candela e con volume sopra zero. Chi non li ha resta fuori.
3. Prima si tolgono gli esclusi, poi si prendono le 100. Se sono meno di 100 si usano quelle che ci sono (76 il 1° gennaio 2021, 131 un anno dopo).
4. Bitcoin ed Ether occupano il loro posto fra le 100. Se le regole non li vogliono operare, si saltano senza sostituti.
5. **Non è una moneta**: azioni, fondi, indici (BTCDOM, DEFI), metalli, materie prime, valute, oro in gettoni.
   Li toglie già il pannello, dal giorno in cui il contratto lo diventa.
6. Non si toglie la colonna intera per il nome: ANTUSDT, MDTUSDT e NUUSDT oggi sono azioni, ma fino al 2024 erano monete vere.
7. Fuori anche le **stabili** (USDC, BUSD, TUSD, FDUSD, USDP, DAI, USDE, UST, EUR, GBP e simili) e le copie di un'altra moneta (WBTC, WBETH).
   USTCUSDT resta: non è più stabile. Il pannello di `lettori` non ha già più stabili, copie, oro e indici: nelle regole l'elenco non serve.
8. **Parità** in classifica: valori arrotondati a 12 decimali, poi ordine alfabetico del nome. Una classifica sola, crescente: le prime sono il gruppo basso, le ultime il gruppo alto.
9. **Moneta saltata**: nessuna sostituta; la sua quota resta in contanti.

### La vita di un contratto
10. **Volume zero** = giorno (o candela) senza scambi: nessun segnale, nessuna entrata, nessun riempimento, funding zero. Le candele a 1 ora non hanno il volume: lì è ferma un'ora con i quattro prezzi uguali in un giorno a volume zero.
11. **Contratto fermo** per un po': la posizione si tiene, valutata all'ultima chiusura con scambi, senza funding. Se in quel tempo doveva uscire, esce alla prima apertura con scambi; altrimenti resta com'è fino alla decisione dopo.
12. **Moneta sparita**: chiusa all'ultima chiusura con volume sopra zero, con le spese a mercato. Mai rendimento zero al suo posto.
13. **Moneta rilanciata**: due colonne, due monete; la nuova riparte da zero con i 30 giorni. Prima del 2025 solo BNX (22 febbraio 2023) e TLM (29 marzo 2023).
14. Una moneta rilanciata dopo il 2024 fino ad allora è una moneta normale, con il suo nome.
15. **Moneta rinominata** (MATIC e POL, RNDR e RENDER, LUNA e LUNA2): contratti separati, prezzi non cuciti.
    Se conta l'età del progetto, le regole dicono da quale data.

### I tempi
16. Tutto in UTC. Il giorno va da mezzanotte a mezzanotte, la **settimana** dal lunedì 00:00 al lunedì 00:00. Gli orari americani seguono l'ora legale di New York.
17. Il segnale usa solo candele già chiuse; si esegue all'apertura della candela dopo.
    **Quando si conosce un dato**: il funding del giorno d è quello delle 08:00, delle 16:00 e delle 00:00 del giorno dopo, quindi si conosce alle 00:00 di d+1; interesse aperto e rapporti del giorno d, lo stesso. Saldi e tassi di Ethereum del giorno d sono letti alle 00:00 di d: si usano dall'ora dopo.
    Dati di altre fonti con un valore al giorno (Coin Metrics, DefiLlama e simili): il valore del giorno d si conosce solo a giornata finita; se l'ora di pubblicazione non è certa si usa dalle 00:00 di d+2.
18. Un rendimento si calcola solo fra due candele di fila: un buco non deve sembrare un salto. **Togliere il mercato o il Bitcoin** = sottrazione semplice dei rendimenti dello stesso giorno, senza stimare sensibilità; il mercato è la media a pesi uguali delle monete dell'universo di quella decisione che hanno il dato quel giorno.
19. **Volatilità**: 30 rendimenti giornalieri chiusi, scarto tipo campionario. Se ne manca uno, la moneta si salta e si conta. Vale per ogni indicatore su N giorni o N ore (media, massimo, escursione): li vuole tutti, altrimenti la moneta si salta e si conta. Correlazioni: almeno due terzi dei giorni in comune.
20. **Primo giorno**: posizioni dal 1° gennaio 2021; il 2020 serve solo a preparare i segnali.
21. **Ultimo giorno**: quello che è aperto si chiude all'ultima chiusura del 31 dicembre 2024, con le spese a mercato. Strategie del lunedì: 208 decisioni, dal 4 gennaio 2021 al 23 dicembre 2024, e il 30 dicembre si chiude senza aprire.
    Con decisioni solo il lunedì, l'ultima uscita è all'apertura del 30 dicembre 2024.

### Il conto e le quantità
22. **Conto** da 1.000 USDT, **composto**. A ogni decisione prevista dalle regole (ogni giorno, ogni 4 ore, ogni lunedì) la quota si calcola sul valore del conto in quel momento, posizioni aperte comprese e prima delle spese. Per gli ordini in attesa fra una decisione e l'altra: sul valore delle 00:00 di quel giorno.
23. Prima uscite e riduzioni, poi aperture. Un posto liberato dentro una candela si riusa dalla candela dopo.
24. **Arrotondamenti**: quantità sempre in giù al passo del contratto. I passi sono quelli di oggi anche sui prezzi di allora: si conta quanti ordini saltano per questo.
25. **Minimi veri**: Bitcoin 50 USDT; Ether, BCH, LTC, ETC e LINK 20; le altre 5. Gli stessi nel 2018-2020. File con minimi e passi: `research/src/minimi_binance.json`, voce `filtri`.
26. Il nome `_prima_del_…` di una colonna si toglie prima di cercare i minimi. Moneta che non è nel file (124 su 392, tolte dal listino): minimo 5 USDT e nessun passo.
27. **Sotto il minimo** aperture e ritocchi si saltano e si contano; le chiusure intere si eseguono sempre.
    Cambiare lato = chiusura intera più un'apertura soggetta al minimo.
28. **Copertura in Bitcoin, quanto** (ordini a mercato; per quelli limite il punto 56): si decide insieme alla posizione, prima di mandare l'ordine, sulla somma di tutte le posizioni da coprire, e si arrotonda in giù al passo di 0,001 Bitcoin (circa 100 USDT quando vale 100.000: conta più del minimo di 50 USDT). Se anche la somma resta sotto un passo, la posizione nuova si salta, o si apre scoperta se le regole lo dicono, e si conta. Quello che resta scoperto si scrive. Se il Bitcoin è anche fra le monete scelte si tiene una posizione sola, netta, con spese e minimi sull'ordine netto.
29. **Tetto per moneta**: si taglia senza ridistribuire.
30. **Conto a zero o meno**: ci si ferma e si scrive il giorno. Se la liquidazione non è simulata, si dice.

### Gli ordini
31. Le regole dicono sempre il tipo di ogni ordine; l'ordine limite è ammesso per entrate e obiettivi. Se tacciono: **a mercato**, all'apertura, con commissione e scarto.
32. **Ordine limite**: riempito solo se il prezzo passa oltre il livello, non se lo tocca; al prezzo del livello, anche se la candela apre più favorevole.
    Se il prezzo è già oltre il livello quando l'ordine parte: eseguito al livello, con le spese a mercato.
33. **Stop**: basta che il prezzo lo tocchi. Nella candela d'entrata si esce al livello dello stop (l'apertura è prima dell'entrata); dalla candela dopo, al peggiore fra livello e apertura. Sempre con spese a mercato. Con candele giornaliere l'ora dello stop si cerca in quelle a 1 ora (ci sono tutte), e il funding si conta fino a quell'ora.
34. Stop e obiettivo nella stessa candela: vale lo stop, a meno che le candele a 1 minuto dicano quale è venuto prima. Nella candela d'entrata l'obiettivo non vale.
35. **Uscita a tempo**: all'apertura della candela prevista; se manca, la prima dopo con scambi; se non ce n'è più, l'ultima chiusura. N ore o N giorni si contano dall'apertura della candela d'entrata: entrata nella candela delle 07:00 e 24 ore, si esce all'apertura delle 07:00 del giorno dopo. L'attesa dopo un'uscita si conta uguale, dalla candela d'uscita.
36. **Prove a eventi**: se la moneta è già in posizione nessun ordine nuovo; si può rientrare dalla candela dopo l'uscita. Chi esce alle 00:00 e ha un segnale nuovo alle 00:00 vale come ancora in posizione: esce, e rientra solo con il segnale dopo. Dove si rifanno i pesi non c'è uscita: si scambia la differenza.

### Il funding
37. Uno per uno: dai regolamenti dopo l'**istante** d'entrata fino a quello dell'uscita compreso. Tasso positivo: paga chi è comprato, incassa chi è venduto.
38. **A che prezzo**: quantità per apertura della candela del regolamento; se manca, ultima chiusura. Gli orari si arrotondano al minuto (scarto massimo visto 47 millesimi di secondo).
39. Il regolamento di mezzanotte tocca alla posizione vecchia, non a quella aperta in quell'istante.
40. **Funding che manca** (parte 3, punto 5): si chiede il dato vero. Finché non c'è, 0,05% a sfavore per ogni regolamento, contato, e accanto il netto senza quelle operazioni.

### Serie, controlli e file
41. **Serie per l'esame**: 208 settimane dal 4 gennaio 2021 al 29 dicembre 2024, ognuna prodotto dei suoi giorni, zero se non ci sono posizioni. Se i dati cominciano dopo, si parte dal primo lunedì con i dati e si scrive quante settimane sono; «ogni anno positivo» vale per gli anni che ci sono, e accanto al verdetto si dice quali mancano.
    **Il giorno del conto** si chiude a mezzanotte: posizioni all'ultima chiusura, con dentro il regolamento di quella mezzanotte. Ordini e spese delle 00:00 stanno nel giorno che comincia.
42. L'1-3 gennaio 2021 e il 30-31 dicembre 2024 restano nel conto e nella serie giornaliera, fuori dall'esame; si riportano a parte.
43. **Discesa**: non solo alle mezzanotti. Per le versioni che passano l'esame si rileggono al minuto, con tutte le posizioni aperte, i dieci giorni peggiori, scelti con i minimi dentro il giorno. I minuti in casa si leggono con `lettori.minuti`; quelli che mancano si scaricano (circa 60 MB con 100 monete).
44. **Prezzi peggiori**: posizioni comprate valutate al minimo e vendute al massimo della stessa candela. È solo una valutazione, non muove ordini.
45. **Operazione**: una moneta su un lato, dall'apertura alla chiusura o al cambio di lato, netta di spese e funding. Se c'è una copertura, l'operazione è la moneta con la sua parte di Bitcoin, in proporzione al valore. Anche nei panieri l'operazione resta la singola moneta.
46. **Ritardo**: stesse monete, stessi lati, stesso capitale. Entrate e uscite a orario partono un'ora dopo (una candela dopo se la prova usa candele più corte), con la quantità calcolata al prezzo di quell'ora; stop e obiettivi restano dove sono. Ora senza candela: l'entrata si salta, l'uscita va alla prima con scambi.
47. **Controllo a caso**: almeno 200 estrazioni, seme uguale al numero della prova, stessi giorni, stesso numero di posizioni, stesse spese. Le monete si estraggono fra quelle con il segnale calcolabile quel giorno, tolte quelle che la strategia non può operare; in chi vende e si copre si estraggono solo le monete, la copertura segue. Se le monete sono sempre le stesse, o l'ora è fissa, si sposta il segnale nel tempo: scorrimenti circolari diversi fra loro della serie degli stati. Si riporta la posizione del vero per conto composto e per Sharpe.
48. **Pochi casi**: se un anno ha meno di 30 operazioni si scrive «pochi casi» accanto al verdetto. Informa, non blocca, a meno che le regole della prova mettano un minimo.
49. **File dei risultati**: prima colonna = giorno d'uscita (il lunedì per le settimane), in giorni interi dal 1° gennaio 1970: 18631 = 4 gennaio 2021, 20088 = 31 dicembre 2024.
50. Una data scritta come testo fa fallire `tests/test_vault.py`, che guarda i file che cominciano con settimane, eventi, operazioni, giorni, picchi, mesi.

### Posti, pesi e confronti
51. **Conteggi scritti nelle regole**: rifatti con gli stessi dati del calcolo; tornano se la differenza non supera il maggiore fra un caso e l'1%. Se non tornano si scrive il numero giusto e si va avanti: non ferma il calcolo.
52. **Più ordini che posti**. Ordini a mercato: prima il segnale più forte, poi il volume più alto, poi il nome. Ordini limite in attesa: entra chi il prezzo supera per primo; nella stessa candela, se non si legge il minuto, prima quelli che a fine candela stanno peggio. Finiti i posti gli ordini in attesa si tolgono; tornano dalla candela dopo che un posto si è liberato. Un ordine tolto torna solo se l'apertura di quella candela è sopra il limite (per una vendita, sotto): altrimenti è perso, perché a quel prezzo non si compra più.
53. **Esposizione**: se le regole tacciono, la somma delle posizioni (comprate più vendute, copertura compresa) è al massimo il 100% del conto quando si apre o si ritocca; dopo può salire con i prezzi. La prova si scrive e si giudica così; la leva si decide dopo.
54. **Lati**: un quinto, un decimo e simili si arrotondano per difetto; servono almeno 5 monete per lato, altrimenti si chiude tutto e si resta in contanti fino alla decisione dopo.
55. **Pesi**: fra due decisioni le quantità non cambiano; alla decisione si torna al peso voluto e le spese si pagano sulla sola differenza.
56. **Copertura in Bitcoin, quando**: insieme alle posizioni se sono a mercato, un ordine solo per tutte. **Con ordini limite** l'ordine si mette lo stesso; dopo ogni riempimento, all'apertura della candela dopo, il Bitcoin si porta alla somma delle posizioni riempite, in giù al passo di 0,001. Quello che manca resta scoperto e si scrive quanto.
57. **Un dato che manca**: un'ora senza candela non dà segnali né entrate, e le posizioni restano, valutate all'ultima chiusura. Se alla decisione il segnale di una moneta fissa non si può calcolare si tiene la posizione di prima; all'inizio si resta in contanti. Si conta.
58. **«Fa meglio» del riferimento**: conto composto più alto **e** Sharpe settimanale più alto, sugli stessi giorni; il pari non basta.
59. **«Senza i giorni migliori»**: cinque, se le regole non dicono quanti. Nella serie giornaliera quei giorni valgono zero e il conto si rifà.
60. **Conto severo**: scarto 0,10% per lato su ogni ordine a mercato, in entrata e in uscita; gli ordini limite si riempiono solo se il prezzo passa il livello di almeno 0,10%. Il funding resta quello vero.
61. **Il regolamento del 1° gennaio 2025 alle 00:00** è già periodo chiuso: non si conta.
62. **I valori vicini** (10% e 20% sopra e sotto il numero scelto) li prova il revisore. La «sensibilità alle versioni vicine» nel rapporto di chi calcola è il confronto fra le versioni della prova, non altri calcoli.
63. **Anche con 10.000 USDT** (il proprietario, 2 gennaio 2027: «se ci sono strategie che richiedono più di 1000 per funzionare dovremmo saperlo»): l'esame si fa sul conto da 1.000; accanto si riporta ogni versione con 10.000 (netto, anni, voto, ordini saltati). Se con 10.000 passa e con 1.000 no, si scrive in cima al rapporto.
64. **Gruppi sovrapposti** (tenuta di più settimane): peso voluto = somma dei gruppi aperti sul conto del momento, si scambia la differenza netta; all'avvio i gruppi che mancano restano in contanti; un gruppo tiene le sue monete fino alla scadenza. **Lati separati** = contributo di ogni lato dentro lo stesso conto, non due conti.

## 3. I dati
### Già in casa: si leggono con `research/src/lettori.py`, che si ferma da solo al 31 dicembre 2024 (mai aprire `research/data` a mano)
Se una moneta o un file non c'è la funzione lo dice (`DatoMancante`): si conta e si nomina, non vale zero. Ogni colonna ha solo i suoi giorni, anche le due monete rilanciate (`BNXUSDT_prima_del_2023-02-22` e `TLMUSDT_prima_del_2023-03-29`).
1. **Giornaliere con funding** (`giornaliere()`): dal 1° gennaio 2020, meno di un secondo dopo la prima volta. Apertura, massimo, minimo, chiusura, volume e acquisti a mercato in USDT, funding del giorno, `funding_stimato`. Il volume in monete non c'è.
2. 392 monete, comprese quelle tolte dal listino. Con scambi: 79 a inizio 2021, 134 a inizio 2022, 142 a inizio 2023, 237 a inizio 2024, 336 a fine 2024.
3. **I buchi sono riempiti con i dati veri** (`research/dati_nuovi/riempimenti.py`): i cinque giorni del 2022 (26-28 febbraio, 1-2 aprile), cinque giorni e la fine vera di BNX (11 febbraio 2023), i tassi che l'archivio mensile non ha (ICP, TLM, BNX, QTUM), più di 1.400 giorni-moneta a 1 ora. Nessuna moneta ha più giorni vuoti, tranne il fermo vero di ICP.
   `vault.pannello_sviluppo()` e `vault.ore_sviluppo()` hanno ancora i buchi: le prove nuove usano `lettori`.
4. **Contratti morti**: 56 finiscono prima della fine del 2024; 47 colonne hanno candele piatte a volume zero, in mediana per 189 giorni. ICPUSDT fu ferma dall'11 giugno al 26 settembre 2022.
5. **Funding uno per uno** (`funding(colonna)`): completo e fermo alla fine del contratto. 4 soli giorni-moneta in cui Binance stessa non ha il dato (ANC, KEEP, NU e il primo giorno di JUP), segnati in `funding_stimato`.
6. BNBUSDT ha quasi metà dei regolamenti a zero: è il dato vero, non un buco.
7. **Candele a 1 ora** (`ore(colonna)`): solo prezzi, 392 monete, tutti i giorni con scambi. Sono incomplete solo il primo e l'ultimo giorno di una moneta.
8. **Candele a 1 minuto** (`minuti(colonna, "2021-06")`): circa 5.700 mesi-moneta del 2021-2024, di cui 4.100 interi: si guardano sempre i giorni che tornano. A 42 monete (SOL, XRP, LTC e altre) mancano 57 giorni fra il 1° marzo e il 1° maggio 2022.
   **A 5 minuti** (`cinque_minuti(colonna)`): pochi mesi, non scelti a caso. Servono a rileggere un giorno, **non** a fare un campione: sarebbe di parte.
9. **Premio del perpetuo sul pronti**, orario (`premio_completo(pan)`), e **volume a pronti** del giorno (`pronti_completi(pan)`): dal 2 gennaio 2027 di **tutti** i contratti; le due funzioni si fermano se in casa manca un file che nell'archivio esiste. Il premio manca a quasi tutte le monete il 1° e il 24-27 luglio 2021, il 2 ottobre 2022 e il 9 aprile 2023.
   **Chi manca non manca a caso**: le funzioni vecchie (`premio_orario`, `volume_a_pronti`) hanno solo le monete passate almeno una volta fra le 100 più scambiate di tutta la storia, e «dato mancante» vuol dire «non diventerà mai grande», che allora non si sapeva. Restano solo per rifare le prove vecchie. Prima di usare un dato scaricato da altri ci si chiede sempre con quale elenco fu scaricato.
10. **Interesse aperto e rapporti comprati/venduti** (`posizioni(pan)`) dal 4 dicembre 2021: interesse aperto = ultimo valore del giorno in USDT, rapporti = media del giorno. 264 monete in tutto, fra 99 e 124 ogni giorno: delle 100 più scambiate circa 88 fino al 2023 e 80 nel 2024.
    **Solo fra le prime 100 di quella decisione**: fuori, il dato c'è soprattutto per chi sta per entrarci (nel 2022, 51% contro 5% entro 30 giorni), e che manchi non è mai un segnale.
    Il rapporto dei conti grandi manca quasi del tutto dal 31 dicembre 2021 al 13 dicembre 2022, anche nell'archivio di Binance; quello di tutti i conti dal 31 dicembre 2021 al 18 gennaio 2022.
11. **Annunci di Binance**: ora, titolo e sigla (`annunci("quotazione")`, `"rimozione"`, `"monitoraggio"`) e **testo intero** di 2.935 annunci fino al 2024 (`testi_annunci()`; dalla sera del 1° gennaio 2027 ci sono anche i Launchpool, i Launchpad, i Megadrop e gli HODLer), scelti per parole del titolo: non sono tutti. Gli spazi speciali (`&nbsp;`) vanno convertiti in spazi normali. Nei Launchpool l'ora d'apertura è scritta «Binance will then list … at», e il testo standard contiene parole di finanza («yield») che non descrivono il progetto. È il testo di oggi: le correzioni fatte dopo non si vedono. Prima del 2022 le rimozioni stanno fra le notizie. Negli annunci sul margine le monete prendibili in prestito stanno di solito prima di «as new borrowable assets»; una coppia nuova non vuol dire prestito nuovo; dal 2024 molti arrivi sono annunciati insieme («on Earn, Convert, Margin & Futures»).
12. **Pronti dal 1° agosto 2017 al 2020** (`pronti_2018_2020()`): candele giornaliere di 274 coppie in Bitcoin, in dollari; apertura, chiusura e volume, non massimo e minimo.
13. **Saldi dei portafogli di Binance su Ethereum** (`saldi_ethereum()`), ogni giorno dal 1° luglio 2019, 200 gettoni (85 con il 2021-2024 intero). L'elenco dei portafogli è quello di oggi: nel 2021 nessuno lo aveva. Per Tether alcuni salti di miliardi sono cambi di rete, non depositi.
    L'indice è la data scritta in testo. I gettoni che rappresentano monete di altre reti (BTC, BCH, BNB, DOT, FIL, TRX, XRP) non misurano la moneta vera; ARB, SLP, REEF, AXS e LOOM saltano di continuo.
14. **Tassi dei prestiti in dollari digitali** su Compound e Aave (`tassi_ethereum()`), ogni giorno dal 1° luglio 2019 e dal dicembre 2020 (Compound in USDT dal 16 aprile 2020, Aave versione 3 dal 2023), senza giorni mancanti, **in frazione** (0,048 = 4,8% l'anno). Prima di settembre 2022 il tasso vero di Compound era circa il 10% più basso (stima).
15. **Valore di mercato diviso valore al costo** (`coinmetrics("valore_al_costo", "btc")`, nomi con `contratti_coinmetrics(...)`), dal 2018, 124 serie, 48 monete con un perpetuo e il 2021-2024 intero. Nei primi mesi di vita di una moneta i valori sono impossibili. Alcune serie finiscono prima: BNB nel 2019, XTZ e DOT nel 2022, BSV nel 2023, ANT a novembre 2024. **Bitcoin ed Ether nelle borse** (`coinmetrics("borse", "btc")`): ricalcolati dopo i fatti.
16. **Contratti a tre mesi di Binance** (`contratti_trimestrali()`, `trimestrali(nome)`; quelli in moneta con `mercato="cm"`): Bitcoin ed Ether in USDT da febbraio 2021; in moneta anche ADA, BCH, BNB, DOT, LINK, LTC e XRP dal 2020-2021, EOS, ETC, FIL e TRX fino a inizio 2021, SOL dal 14 agosto 2024.
    Mancano il 28-31 agosto 2023 in quelli in moneta. Il volume è in monete per quelli in USDT, in contratti per gli altri. **Deribit** (`trimestrali_deribit("BTC-25DEC20")`): Bitcoin dal 2018 ed Ether dal 2019, fino al 2021. Tutti scadono alle 08:00 UTC; alle 07:59 contratto e perpetuo possono distare ancora oltre l'1%. Il 18 aprile 2021 alle 03:25 il contratto di Ether di giugno chiuse un minuto il 25% sotto il perpetuo.
17. T (Threshold) è una moneta vera ma non ha il perpetuo nel pannello.

### Nell'archivio pubblico `data.binance.vision` (gratis, senza chiave)
18. Contratti in USDT, da gennaio 2020: candele da 1 minuto a 1 giorno, prezzo di riferimento, indice, premio, funding, scambi. I pronti da agosto 2017.
19. Interesse aperto ogni 5 minuti dal 1° dicembre 2021 (Bitcoin dal settembre 2020). Dal 2024 molti file non sono in ordine di orario; l'ultima riga è delle 23:55.
20. Profondità del libro ogni 30 secondi circa, da 1% a 5% dal prezzo, dal 1° gennaio 2023. Migliori prezzi del libro solo dal 16 maggio 2023 al 30 marzo 2024.
21. Indice di volatilità delle opzioni dal 20 giugno 2023; riassunto delle opzioni solo dal 18 maggio al 23 ottobre 2023.
22. Liquidazioni: niente per i contratti in USDT; per quello in Bitcoin solo dal 25 giugno 2023 al 14 ottobre 2024.
23. Contratti in moneta: candele da agosto 2020, interesse aperto da luglio 2021, funding solo da luglio 2022. Contratto di Bitcoin in USDC da gennaio 2024.
24. **Quanto pesa** un mese di una moneta: 1 minuto 1,7 MB; 5 minuti 0,4 MB; 1 ora 0,03 MB; scambi singoli da 45 MB (moneta piccola, raggruppati) a oltre 1 GB (Bitcoin, uno per uno). Un giorno di interesse aperto 12 KB, di libro 0,5 MB.
25. Con 8-16 richieste insieme: circa 2.000 file piccoli in 4 minuti. Un mese esce nei primi giorni del mese dopo, un giorno il giorno dopo, una moneta alla volta.
26. Il prezzo di riferimento a 1 minuto manca in alcuni file giornalieri del 2021 (febbraio; per Bitcoin anche a giugno); i mensili li hanno.
27. **Abbinare pronti e contratto**, o due borse: prima la stessa sigla, poi senza `1000`, `1000000` o `1M` davanti (prezzo diviso il multiplo).
    Si accetta se nei primi 7 giorni con scambi su tutti e due la mediana del rapporto dei prezzi sta fra 0,9 e 1,1.
28. **Coinbase**, candele giornaliere in dollari (`https://api.exchange.coinbase.com/products/<SIGLA>-USD/candles?granularity=86400`): senza chiave, al massimo 300 giorni a richiesta; 207 delle 390 sigle hanno la coppia, 183 con dati fra luglio 2020 e dicembre 2024. XRP manca per 904 giorni (2021-2023). IOTX dal 2021 può distare molto dal prezzo di Binance. Controllato il 1° gennaio 2027.
29. **Coppie a pronti in Bitcoin** (`https://data-api.binance.vision/api/v3/klines?symbol=<SIGLA>BTC&interval=1d`): 1.000 giorni a richiesta, 245 coppie con dati nel 2020-2024. Controllato il 1° gennaio 2027.

## 4. Le fonti gratuite, provate da questa macchina
**Rispondono**
1. Binance: `data.binance.vision`, `data-api.binance.vision` (pronti), `www.binance.com/fapi/v1/...` (contratti) e l'elenco degli annunci.
2. OKX: candele dal 2021 e tassi dei prestiti dal 2022; il funding del 2021 torna vuoto. KuCoin e HTX: funding dal 2021.
   Gate: l'interfaccia dà solo gli ultimi 180 giorni, l'archivio a file parte dal 2023.
3. Bitfinex: posizioni a margine ogni ora dal 22 febbraio 2021, prestito in dollari dal 2019. Kraken futures: un anno di funding. Bitget: solo i mesi recenti.
4. Coinbase e le coreane Upbit e Bithumb: candele dal 2021. Bybit: solo l'archivio degli scambi `public.bybit.com`.
5. Hyperliquid: funding da maggio 2023. dYdX: funding dal 2023. Polymarket: elenco dei mercati.
6. Deribit: indice di volatilità dal 24 marzo 2021 e funding dei perpetui dal 2021. Gli scambi di opzioni ci sono solo dal 21 novembre 2024.
7. Coin Metrics gratuito: valore di mercato su valore al costo per 125 monete (106 dal 2021 o prima); i flussi verso le borse solo per Bitcoin ed Ether.
8. DefiLlama: stabili dal 2017, commissioni, scambi decentralizzati, prezzi storici, rendimenti (da febbraio 2023).
   Anche la fotografia di oggi degli sblocchi: `defillama-datasets.llama.fi/emissionsIndex`.
9. FRED (con `curl --http1.1`, senza fingersi un browser), CFTC, Yahoo, mempool.space, indice di paura (`api.alternative.me`).
   CoinGecko dà solo gli ultimi 365 giorni. Per gli studi: arXiv, NBER, OpenAlex.

**Non rispondono, o chiedono altro**
10. Binance: `fapi.binance.com` e `api.binance.com` rispondono 451. Si usano gli indirizzi del punto 1.
11. Chiusi (403): interfaccia di Bybit, BitMEX, avvisi di Upbit, Farside, SSRN, Reddit. I testi dei documenti della SEC chiedono un indirizzo di contatto: non si danno dati personali.
12. A pagamento (402): sblocchi e raccolte di fondi di DefiLlama. Spento (503): i ponti di DefiLlama.
13. Serve una chiave: Coinalyze, Etherscan, CryptoCompare, Glassnode, storia di CoinGecko oltre un anno.
14. Troppe richieste o nessuna risposta, da riprovare: Google Trends, Wikipedia, Semantic Scholar, GDELT, Stooq. Rispondono invece `api.blockchain.info/charts/…` e la descrizione dei dati di Tardis.

## 5. Spese, minimi e limiti di Binance
1. **Contratti, per lato**: 0,05% a mercato, 0,02% con ordine limite. Scarto sugli ordini a mercato 0,01% su Bitcoin, Ether e SOL, 0,02% sulle altre. Funding vero sempre.
2. **Pronti, per lato**: 0,10% sia a mercato sia a limite, più lo stesso scarto a mercato. Per il 2018-2020: 0,15% in tutto per lato, senza funding.
3. **Funding**: ogni 8 ore (00, 08, 16 UTC). Ogni 4 ore: quasi mai nel 2022, il 9% dei regolamenti nel 2023, il 53% nel 2024. Qualche moneta ogni 2. Mai dare per scontato «tre al giorno».
4. Il tasso è spesso identico fra monete: il valore di base è 0,01% ogni 8 ore, 0,005% ogni 4. Vale per il 49% dei regolamenti nel 2021, il 50% nel 2022, il 62% nel 2023, il 63% nel 2024. Le parità sono la norma.
   Regolamenti negativi: 10% nel 2021, 32% nel 2022, 12% nel 2023, 9% nel 2024.
5. **Listino di oggi**: 515 contratti su monete in scambio, minimi e passi uguali a quelli del file (parte 2, punto 25).
6. **Filtro di prezzo** degli ordini, rispetto al prezzo di riferimento: 3% per Bitcoin, Ether e SOL, 5% per 16 monete fra le più scambiate, 10% per 82, 15% per 392, di più per le altre.
   Secondo la documentazione vale per gli acquisti sopra e le vendite sotto; non provato con un ordine.
7. Al massimo 200 ordini aperti per contratto; 300 ordini in 10 secondi e 1.200 al minuto per conto.
8. Richieste: 2.400 punti al minuto sui contratti, 6.000 sui pronti, per indirizzo di rete. Oltre, si viene bloccati.
9. Liquidazione: la decide il prezzo di riferimento, non l'ultimo scambio; costa di solito l'1,5% del valore (da 1,25% a 2,5%).
