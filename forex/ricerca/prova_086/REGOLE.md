# Prova 86: i motori delle valute, e ogni mese si tengono accesi solo quelli che stanno funzionando

Scritta il 2 gennaio 2027 da strategy-scout-forex, **prima di ogni calcolo di rendimento**. Chi scrive non ha visto risultati di altre prove. Gli unici conti fatti sui prezzi sono conteggi (quanti canali esistono, quanta leva, quanti scambi): sezione 9.

## 1. L'idea in parole semplici
Una valuta si muove insieme ad altri mercati: il dollaro canadese con il petrolio, l'australiano con il rame, lo yen con i tassi americani e con la paura in borsa. Ma il motore che conta **cambia nel tempo**: un anno tutti guardano il petrolio, l'anno dopo i tassi. Costruiamo 72 piccole regole semplici, una per ogni modo di leggere un motore, le facciamo girare tutte sulla carta, e una volta al mese mettiamo i soldi solo su quelle che negli ultimi due anni hanno guadagnato dopo le spese.

## 2. Il perché forte
* **Un fondo vero che lo fa, con risultati pubblici.** AE Capital (Melbourne, sistematico, solo valute). The Hedge Fund Journal, «AE Capital: Utterly Uncorrelated», ottobre 2015, thehedgefundjournal.com/ae-capital-utterly-uncorrelated: sette valute e i loro 21 incroci; gli uomini scelgono temi e legami fra mercati, i programmi controllano quali legami reggono; modelli con pochissimi numeri da fissare; **i soldi si spostano verso i temi che stanno andando meglio** (luglio 2015: 103 programmi accesi su 413); posizioni da poche ore a circa un mese; oscillazione 9,6% l'anno; guadagno per unità di rischio **vicino a 2** dal 2012. Bloomberg, 19 settembre 2017: più 20% nel 2016 e più 21% a metà settembre 2017 per la versione con più leva. Sono numeri del fondo, riportati dai giornali, non controllati da noi; dopo il 2017 non abbiamo trovato niente.
* **La teoria del capro espiatorio** (Bacchetta e van Wincoop 2004 e 2013; prova sui dati: Fratzscher, Rime, Sarno e Zinna, «The scapegoat theory of exchange rates: the first tests», Journal of Monetary Economics, 2015, 12 cambi): chi scambia valute dà in ogni periodo un peso eccessivo a un motore diverso. Il peso cambia, ma dura mesi.
* **Il legame col passato si vede solo se si lascia cambiare nel tempo**: Ferraro, Rogoff e Rossi, «Can oil prices forecast exchange rates?», Journal of International Money and Finance, 2015.
* **Scegliere ogni volta le regole che hanno funzionato batte il tenerle fisse**: Neely e Weller, «Lessons from the evolution of foreign exchange trading strategies», Journal of Banking & Finance, 2013.
* **Chi paga**: imprese e fondi che coprono il cambio a date fisse e con modelli lenti; quando il motore del momento si è già mosso, loro convertono nelle settimane dopo.
* **Contro l'idea, detto subito**: gli studi trovano che i motori spiegano bene il movimento dello stesso giorno e molto meno quello dopo; nello studio del 2015 sul capro espiatorio le previsioni fuori campione sono miste.

**Parenti per nome**: 7 (rendimenti a due anni), 31 e 45 (borse dei paesi), 33 (il pezzo che le altre valute non spiegano), 38 e 79 (petrolio, oro, materie prime), 44 (tutti gli indicatori tecnici fra loro), 51 (scossa della borsa americana), 81 (ricerca nei dati giornalieri). **Domanda diversa**: nessun motore qui si prova da solo; si prova se **spostare i soldi ogni mese fra molti motori, guardando solo il passato**, guadagna più del restare fermi su tutti.

**Contro il senno di poi**: i motori sono i temi che il fondo elencava già nell'ottobre 2015 (rischio nel mondo, crisi dell'euro, economia americana e tassi, crescita della Cina, materie prime, interessi fra valute, Giappone), più i flussi dei fondi. Non c'è il gas europeo, perché entrerebbe solo per quello che sappiamo del 2022. L'indice della paura in borsa non c'è, perché racconta quasi la stessa cosa della borsa americana.

## 3. Dati (tutti gratuiti, provati il 2 gennaio 2027)
Ogni file si taglia al 31 dicembre 2024 **appena letto**; niente del 2025-2026 si salva. I motori sono **dodici**.
| Motore | Da dove | Giorni all'anno, 2013-2024 |
|---|---|---|
| 1 borsa americana `^GSPC`, 2 petrolio `BZ=F`, 3 oro `GC=F`, 4 rame `HG=F`, 5 minerale di ferro `TIO=F`, 6 tasso americano a dieci anni `^TNX`, 7 paesi emergenti `EEM`, 8 borsa giapponese `^N225` | Yahoo, `query1.finance.yahoo.com/v8/finance/chart/SIMBOLO?period1=1356998400&period2=1735689599&interval=1d`, chiusura | 241-253 |
| 9 crisi dell'euro: fondo Italia (EWI) meno fondo Germania (EWG), valore della quota | iShares, indirizzo sotto | 250-254 |
| 10 borse di casa: borsa della prima valuta meno borsa della seconda (dollaro `^GSPC`, euro `^STOXX50E`, sterlina `^FTSE`, yen `^N225`, franco `^SSMI`, australiano `^AXJO`, neozelandese `^NZ50`, canadese `^GSPTSE`) | Yahoo | 241-255 (Nuova Zelanda 210 nel 2013) |
| 11 rendimenti di Stato a due anni: prima valuta meno seconda | Stati Uniti: FRED `DGS2`; Giappone: `mof.go.jp`, `jgbcme_all.csv`; euro: Bundesbank, serie `BBSIS/D.I.ZST.ZI.EUR.S1311.B.A604.R02XX.R.A.A._Z._Z.A`; Svizzera: `data.snb.ch`, cubo `rendoblid`, 2 anni; Canada: `bankofcanada.ca/valet`, `BD.CDN.2YR.DQ.YLD`; Australia: `rba.gov.au`, `f2-data.csv`; Regno Unito: Banca d'Inghilterra, `glcnominalddata.zip`. **Manca la Nuova Zelanda**: le sue sette coppie non hanno questo motore | 241-257; Australia da maggio 2013, con i primi giorni vuoti; Regno Unito: il file risponde, giorni non contati |
| 12 soldi dei fondi: quote create o distrutte ogni giorno nei fondi americani per paese | iShares, indirizzo sotto: euro = EZU, EWG, EWQ, EWI, EWP, EWN; sterlina EWU; yen EWJ; franco EWL; australiano EWA; neozelandese ENZL; canadese EWC; dollaro = zero | 250-254, 2 giorni senza quote (29 e 31 marzo 2024) |

Indirizzo di iShares (gratis, senza registrazione): `https://www.blackrock.com/varnish-api/blk-one01-product-data/product-data/api/v2/get-product-data?appType=PRODUCT_PAGE&appSubType=ISHARES&targetSite=us-ishares&locale=en_US&userType=individual&component=fundDownload&portfolioId=NUMERO`; dentro `componentsByNameMap.fundDownload.containersByNameMap.historical.dataPointsByNameMap` ci sono `asof`, `nav`, `sharesOutstanding`. Numeri: EWA 239607, EWC 239615, EWG 239650, EWI 239664, EWJ 239665, EWL 239685, EWN 239671, EWP 239683, EWQ 239648, EWU 239690, EZU 239644, ENZL 239672. Una richiesta ogni 2 secondi. Quote e valori sono già corretti per i frazionamenti (controllato: nessun salto delle quote con un salto contrario del valore).

Prezzi delle valute: `dati.minuti(coppia, range(2013, 2025))`. Il 2013-2015 serve solo da storia.

**Quando un dato è noto.** Si decide alle **8:05 di Londra** (con l'ora legale di Londra) del giorno di scambio t. Si usano: chiusure di borse, materie prime e tasso a dieci anni con data fino a **ieri** (giorno lavorativo prima di t); rendimenti a due anni, valore e quote dei fondi fino all'**altro ieri**, perché escono il giorno dopo. Un giorno di festa ripete l'ultimo valore.

## 4. I canali
Per ogni coppia p delle 28 (`PRINCIPALI + INCROCI`) e ogni motore k:
* prezzi e motori in logaritmo; i tassi (motori 6 e 11) in punti; il motore 12 è la somma progressiva di (quote di oggi meno quote di ieri) × valore ÷ patrimonio di ieri, sommata sui fondi della valuta, prima valuta meno seconda. Le variazioni di un giorno di ogni motore si tagliano a 5 volte la loro oscillazione dei 250 giorni prima. Il prezzo della coppia è l'ultimo prima delle 17:00 di New York (`giorni`), fino a ieri.
* **Legame**: correlazione fra le variazioni a 5 giorni della coppia e del motore, sugli ultimi 250 giorni fino a ieri. Il canale è **vivo** se il legame è almeno 0,20 in più o in meno. b = legame × oscillazione della coppia ÷ oscillazione del motore (stesse variazioni a 5 giorni, stessa finestra).
* **Orizzonti**: h = 5, 20, 60 giorni. X = variazione del motore negli ultimi h giorni, R = variazione della coppia negli ultimi h giorni.
* **Due letture**: «**segui**» z = segno del legame × X, diviso per l'oscillazione di X negli ultimi 250 giorni; «**recupera**» z = (b × X − R), diviso per l'oscillazione della stessa quantità negli ultimi 250 giorni, calcolata con il b di oggi. z si taglia fra −2 e +2 e si divide per 2. z positivo = comprare la coppia.

## 5. I temi e il conto di carta di ognuno
* **Tema** = motore × lettura × orizzonte: 12 × 2 × 3 = **72**.
* Posizione del tema: per ogni canale vivo z ÷ oscillazione giornaliera della coppia (60 giorni), diviso il numero di canali vivi. Si somma tutto **per valuta** e resta una posizione in sette valute contro il dollaro. Se i canali vivi sono meno di 3 il tema quel giorno vale zero. La posizione si porta a un'oscillazione attesa del 10% l'anno (covarianza degli ultimi 60 giorni delle sette coppie col dollaro).
* Ogni tema ha un conto di carta dal primo giorno possibile (primavera 2014: servono 310 giorni di storia): ogni mattina alle 8:05 va verso la posizione voluta di **un quarto** della distanza; guadagno da una mattina all'altra, meno mezza differenza e lo scarto su ciò che scambia. Gli interessi qui non si contano, in nessun anno, perché prima del 2016 mancano.
* **Voto del tema** = media ÷ oscillazione dei guadagni degli ultimi 500 giorni fino a ieri (almeno 400 giorni; i giorni spenti valgono zero).

## 6. Il conto vero
* **Il primo giorno di scambio di ogni mese** si accendono i **18 temi** (un quarto) con il voto più alto, solo se il voto è sopra zero. n = quanti sono.
* Posizione voluta = media delle posizioni dei temi accesi, portata a un'oscillazione attesa di **14% l'anno × n ÷ 18**: se pochi motori funzionano si rischia meno, se nessuno funziona si sta fermi.
* **Leva**: somma dei valori delle sette posizioni al massimo 5 volte il conto quando si ordina; se supera, si riducono tutte insieme.
* **Ordini**: ogni giorno alle 8:05 di Londra, a mercato, sul primo prezzo entro 5 minuti; si fa un quarto della strada verso la posizione voluta; un ordine parte solo se vale almeno **0,10 volte il conto** (1.000 $). Si scambiano solo le sette coppie col dollaro (EURUSD, GBPUSD, AUDUSD, NZDUSD, USDJPY, USDCHF, USDCAD).
* **Prezzo mancante** alle 8:05 (oltre 5 minuti): su quella coppia quel giorno niente ordini, la posizione resta; i casi si contano.
* **Spese**: `spese.differenza` all'ora dell'ordine e `spese.scarto` per ogni ordine, `spese.notte` per ogni notte nei due versi, tutte accese. Nessuna protezione sul prezzo: il freno è la dimensione. Valutazione alle 17:00 di New York, serie su tutto `dati.calendario()`.
* Guadagno in dollari con il cambio del momento in cui si conta.

## 7. Versioni (tre, una fissata)
* **A, fissata**: come sopra.
* **B**: tutti i 72 temi sempre accesi, senza scelta (n ÷ 18 vale 1). Dice se la scelta serve.
* **C**: si scelgono i singoli canali (coppia × motore × lettura × orizzonte, al massimo 2.016) invece dei temi: accesi ogni mese un quarto, solo con voto sopra zero, resto uguale.

Accanto, senza decidere: ognuna delle 48 coppie da sola con i temi accesi della A (posizione = media degli z di quella coppia nei temi accesi × 3, tagliata fra −1 e +1 volte il conto; per le 20 fuori dal gruppo si usano i motori che esistono); una coppia da sola passa solo contando tutte quelle provate. Poi: quali motori sono stati accesi in ogni anno, quanta parte del guadagno viene da ciascuno, esposizione media su ogni valuta, conto con la differenza doppia.

## 8. L'esame
Sul 2016-2024, versione A, `esame.esame` con gli Sharpe delle tre versioni: guadagno dopo tutte le spese, **nessun anno in perdita**, t robusto da 3, probabilità che non sia fortuna da 0,80. Accanto: mesi in guadagno su 100, perdita peggiore dentro il giorno, 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (e, sul conto di carta dei temi, 15 gennaio 2015).

**Nel 2025-2026 per passare**, stesso codice: guadagno netto sopra zero nel 2025 e sopra zero nei mesi del 2026, guadagno per unità di rischio almeno la metà di quello del 2016-2024, discesa al massimo una volta e mezza.

## 9. Il conto a mente
Conteggi fatti con tutti i temi accesi, 2017-2024, senza guardare rendimenti (`forex/ricerca/dati/p086/tmp/conta_canali.py`): canali vivi per motore da 3 a 20 su 28 (borsa americana ed emergenti i più legati, flussi dei fondi, ferro e Italia-Germania i meno; i rendimenti a due anni non erano nel conteggio); leva media 3,6 volte, massima 5,4 prima del taglio a 5; valore scambiato 0,47 volte il conto al giorno, circa 700 ordini l'anno; differenza media alle 8:05 di Londra da 1,1 (euro) a 2,4 punti base (neozelandese).
* Scambi: 0,47 × 260 = 122 volte il conto l'anno × circa 1 punto base (mezza differenza più scarto) = **1,2 punti l'anno**.
* Interessi: 0,75% × 3,6 = **2,7 punti l'anno**. Totale spese circa **3,9 punti**. Se i temi accesi sono solo 18 gli scambi possono essere di più: da contare.
* L'oscillazione vera sarà circa 12% perché ci si avvicina piano. Con un guadagno per unità di rischio, prima delle spese, di 2 (quello dichiarato dal fondo): 24 − 3,9 = **circa 20 punti l'anno**; di 1,5: **circa 14**; di 1: **circa 8**; di 0,5: 2.
* **Come può chiudere in guadagno ogni anno**: i motori sono dodici e cambiano da un anno all'altro; quando pochi funzionano il conto rischia meno. Con un guadagno netto per unità di rischio di 1,5 un anno ha circa 93 probabilità su 100 di chiudere sopra zero, e nove anni di fila circa 54 su 100; con 1, circa 84 e 21.
* **Stima onesta**: probabilità di passare l'esame circa 7 su 100; se passa, 12-18 punti l'anno.

## 10. Cosa la farebbe fallire
I motori si muovono nello stesso minuto delle valute e alle 8:05 del giorno dopo non resta niente; il voto di due anni è quasi tutto caso e accende i temi che hanno appena finito di funzionare (si vede se la B va meglio della A); gli interessi del margine, 2,7 punti l'anno, mangiano un guadagno piccolo; il conto diventa una scommessa sola sul dollaro (si guarda l'esposizione media).

## 11. Controlli prima del calcolo
Tre ordini rifatti a mano; il programma con i dati tagliati a una data qualsiasi deve dare le stesse posizioni fino a quella data; un motore spostato avanti di un giorno deve cambiare i voti (prova che l'orologio conta); le scadenze dei contratti di petrolio, rame e ferro fanno piccoli salti nel prezzo di Yahoo: si dichiarano, non si correggono.
