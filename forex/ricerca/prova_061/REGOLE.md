# Forex, prova 61. La somma delle sorprese dei dati economici: comprare le valute i cui dati battono le attese, vendere quelle che deludono

Regole scritte il 2 gennaio 2027, prima di ogni calcolo. Nessun rendimento di questa idea è stato guardato: sono stati contati solo i dati del calendario fino al 31/12/2024.

## Perché dovrebbe funzionare
* Ogni dato economico esce con una **previsione** già nota. La differenza fra il dato e la previsione è la sola notizia nuova. Il prezzo reagisce subito al singolo dato, ma una serie di sorprese nella stessa direzione dice che l'economia di un paese è più forte di quanto si crede: la banca centrale dovrà cambiare strada e i grandi fondi si spostano a rate, in settimane.
* Chi paga: chi aggiorna le previsioni lentamente e chi converte valuta per obbligo senza guardare i dati.
* Dato mai usato nella ricerca: il **previsto** di ogni uscita.
* Fonti: Macrosynergy, «Economic surprises and global asset class returns» (https://macrosynergy.com/research/economic-surprises-and-global-asset-class-returns/; letto solo il riassunto del motore di ricerca, legame giornaliero positivo fra sorprese sulla crescita e cambi, studio di chi vende dati); J. Brooks, «A Half Century of Macro Momentum», AQR, 2017; l'indice delle sorprese di Citi (finestra di circa tre mesi), molto usato dagli operatori. Contro: tesi di Rotterdam (thesis.eur.nl/pub/12870) con legame negativo per gli indici mondiali; uno studio 2003-2012 su tre valute non trova guadagno oltre quello dei tassi.
* Parente: «la tendenza di inflazione e disoccupazione fra dieci valute» usa il **livello e il cambiamento** dei dati, al mese. Qui si usa la **differenza dalle attese**, ogni settimana, e l'inflazione non c'è.

## Dati
* Calendario di Forex Factory, copia pubblica gratuita: `https://huggingface.co/datasets/Ehsanrs2/Forex_Factory_Calendar/resolve/main/forex_factory_cache.csv` (68 MB, 2007-01-01 / 2025-04-07; campi `DateTime, Currency, Impact, Event, Actual, Forecast, Previous`). Scaricato il 2 gennaio 2027 (alla prima richiesta ha detto «troppe richieste», dopo qualche minuto ha risposto). Una copia già tagliata al 31/12/2024 è in `forex/ricerca/dati/p061/tmp/scarico/cal_fino2024.csv.gz` (colonna `utc` al posto di `DateTime`).
* **Chi calcola taglia al 31/12/2024 appena letto il file** e non guarda le righe dopo.
* **Difetto dell'ora, misurato**: il 34% delle righe è segnato a mezzanotte di Teheran (l'ora si è persa) e in alcune estati 2023-2024 alle 23:00 del giorno prima. Quindi **si usa solo il giorno**: `giorno = data di (ora in Teheran + 1 ora)`. Con questa regola l'occupazione americana cade di venerdì, o di giovedì nelle settimane di festa. L'ora non si usa mai.
* Valori: si toglie `% K M B T , < >` e si confronta `Actual` con `Forecast`. Righe senza uno dei due: saltate. La colonna `Impact` non si usa.
* Controllo prima di ogni rendimento: per 10 uscite a caso di occupazione americana e canadese, il dato coincide con il primo pubblicato (non con quello rivisto); e il giorno è quello giusto (il movimento assoluto del cambio nei 15 minuti dopo l'ora ufficiale è grande rispetto alla stessa ora dei giorni vicini; si guarda solo l'ampiezza, mai il verso). Se fallisce su più di 1 su 10, ci si ferma.
* Prezzi e tassi: quelli dell'area (`ricerca/dati.py`, `spese.py`).

## Universo, deciso prima
Le 8 valute del calendario: USD, EUR, GBP, JPY, AUD, NZD, CAD, CHF. Gruppo: posizioni nelle sette coppie col dollaro (EURUSD, GBPUSD, AUDUSD, NZDUSD, USDJPY, USDCAD, USDCHF). Per le altre valute delle 48 coppie il calendario non ha dati: non si provano.
In più, come vuole il proprietario, ognuna delle **28 coppie** fra le 8 valute da sola (compra se il punteggio della prima supera quello della seconda, vende nel caso contrario, 1 volta il conto); una coppia sola passa solo contando tutte le coppie provate.

## Segnale
Per ogni valuta si contano solo queste voci (nome esatto della colonna `Event`). Segno +1 se il dato è sopra il previsto, −1 se sotto, 0 se uguale. Le voci segnate con (r) sono rovesciate (disoccupati: sopra il previsto vale −1).
* USD: Non-Farm Employment Change; ADP Non-Farm Employment Change; Unemployment Rate (r); Unemployment Claims (r); ISM Manufacturing PMI; ISM Services PMI; Flash Manufacturing PMI; Flash Services PMI; Retail Sales m/m; Core Retail Sales m/m; Industrial Production m/m; Durable Goods Orders m/m; CB Consumer Confidence; Prelim UoM Consumer Sentiment; Advance GDP q/q; Prelim GDP q/q; JOLTS Job Openings; Philly Fed Manufacturing Index; Empire State Manufacturing Index.
* EUR: German Flash Manufacturing PMI; German Flash Services PMI; French Flash Manufacturing PMI; French Flash Services PMI; Flash Manufacturing PMI; Flash Services PMI; German ifo Business Climate; German ZEW Economic Sentiment; German Factory Orders m/m; German Industrial Production m/m; German Retail Sales m/m; Retail Sales m/m; Industrial Production m/m; German Unemployment Change (r); Unemployment Rate (r); Prelim Flash GDP q/q; German Prelim GDP q/q; Sentix Investor Confidence.
* GBP: Flash Manufacturing PMI; Flash Services PMI; Final Manufacturing PMI; Final Services PMI; Construction PMI; Claimant Count Change (r); Unemployment Rate (r); Average Earnings Index 3m/y; Retail Sales m/m; GDP m/m; Prelim GDP q/q; Manufacturing Production m/m; Industrial Production m/m; GfK Consumer Confidence; CBI Realized Sales.
* JPY: Tankan Manufacturing Index; Tankan Non-Manufacturing Index; Flash Manufacturing PMI; Prelim Industrial Production m/m; Retail Sales y/y; Household Spending y/y; Core Machinery Orders m/m; Unemployment Rate (r); Prelim GDP q/q; Economy Watchers Sentiment; Average Cash Earnings y/y.
* AUD: Employment Change; Unemployment Rate (r); Retail Sales m/m; GDP q/q; Building Approvals m/m; Private Capital Expenditure q/q; Wage Price Index q/q; Construction Work Done q/q.
* NZD: Employment Change q/q; Unemployment Rate (r); GDP q/q; Retail Sales q/q; Core Retail Sales q/q; Labor Cost Index q/q.
* CAD: Employment Change; Unemployment Rate (r); GDP m/m; Retail Sales m/m; Core Retail Sales m/m; Manufacturing Sales m/m; Wholesale Sales m/m; Ivey PMI; Building Permits m/m; Housing Starts.
* CHF: KOF Economic Barometer; Manufacturing PMI; Retail Sales y/y; GDP q/q; SECO Consumer Climate; Unemployment Rate (r).

**Punteggio** di una valuta il lunedì: la media dei segni delle sue voci con `giorno` fra il venerdì precedente meno 90 giorni e il venerdì precedente compreso (91 giorni). Con meno di 3 uscite il punteggio è 0. Si conosce il venerdì sera; si entra il lunedì, quindi niente sguardo avanti.

## Regola (A, fissata)
* Ogni lunedì alle **8:05 di Londra** (se manca il prezzo o è festa, il primo giorno dopo, stessa ora): si ordinano le 8 valute per punteggio. Le **3 più alte** si comprano, le **3 più basse** si vendono, ciascuna per **0,5 volte il conto** nella sua coppia col dollaro (il dollaro, se è fra le sei, è l'altro lato: la sua coppia non c'è). A parità al confine: prima resta chi c'era già, poi l'ordine USD, EUR, GBP, JPY, AUD, NZD, CAD, CHF.
* Somma dei valori: 2,5 o 3 volte il conto (massimo 5). Esposizione per valuta: 0,5; il dollaro può arrivare a 0,5.
* Si cambia solo ciò che deve cambiare: una posizione che resta dallo stesso lato non si chiude e non si ritocca (la quota si rimisura solo quando si riapre). La differenza fra i prezzi si paga solo sulla parte mossa.
* Nessuna protezione e nessun obiettivo. Si chiude tutto al 31/12/2024.
* Prezzo mancante: quella coppia si muove al primo prezzo dopo, entro lo stesso giorno; altrimenti il giorno dopo. Da scrivere quante volte.

## Altre versioni (non fissate)
* **B**: finestra di 28 giorni invece di 91.
* **C** (la sorpresa non ancora nel prezzo): si ordina per (posto nel punteggio a 91 giorni) meno (posto nel movimento di prezzo delle ultime 4 settimane della valuta contro la media delle 8, misurato dal lunedì 8:05 di quattro settimane prima a quello di oggi, prezzo di prima dell'entrata, preso alle 8:00). Stesse quote.

## Spese
`spese.differenza` all'ora in cui si compra, `spese.scarto`, `spese.notte` per ogni notte nei due versi (tripla il mercoledì, giovedì per USDCAD), margine 0,75% l'anno, cambio in dollari del momento. Tutto il resto come da `forex/README.md`, «Le scelte fisse».

## Il conto a mente
* Circa 52 decisioni l'anno; con una finestra di 91 giorni si stima (non misurato) che cambino circa 2 posizioni a settimana: circa 100 mosse da 0,5 volte il conto, per circa 0,018% di spesa: **circa 1% l'anno**.
* Interessi: margine 0,75% su circa 3 volte il conto: **circa 2,2% l'anno**. La differenza dei tassi può aiutare o pesare.
* Guadagno lordo: gli studi letti non danno un numero per operazione. **Ipotesi nostra**: rapporto fra guadagno e oscillazione di 0,5 prima delle spese su un'oscillazione di circa 8% l'anno = 4% l'anno. Netto atteso **circa 1% l'anno** se l'ipotesi vale; 0 o meno se il prezzo ha già tutto.
* Come può chiudere in guadagno ogni anno: solo se l'effetto è molto più forte dell'ipotesi; le tre valute contro tre non dipendono dalla direzione del dollaro. Probabilità di passare l'esame: **circa 5 su 100**.

## Esame
Quello dell'area (`ricerca/esame.py`): netto positivo dopo tutte le spese, nessun anno 2016-2024 in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 contando le tre versioni (le coppie da sole contando tutte le coppie provate). Accanto, senza decidere: mesi in guadagno, giorni peggiori (7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; il 15 gennaio 2015 è prima del periodo), quota per valuta, differenza fra i prezzi doppia, guadagno prima degli interessi.

## 2025-2026
Solo se passa l'esame e il revisore. Deve avere: netto positivo, rapporto guadagno/oscillazione almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte. **Dato che manca**: la copia usata finisce il 7 aprile 2025. Per aprire serve il calendario fino al 30 ottobre 2026 con gli stessi campi (aggiornamento della stessa raccolta, o il programma pubblico `github.com/ehsanrs2/forexfactory-scraper`, da valutare prima). Se si coprono meno di 12 mesi, non passa. Per il paper serve anche un modo gratuito di leggere ogni settimana il dato uscito: da trovare.

## Cosa la fa fallire
Un anno in perdita; un guadagno che viene quasi tutto da una valuta o solo dagli interessi; il controllo del calendario fallito (dati rivisti al posto dei primi, o giorni sbagliati).

## Correzione del controllo sul giorno (sessione principale, 2 gennaio 2027, 09:55 UTC, prima di ogni rendimento)
Il controllo scritto sopra usava l'ampiezza del cambio nei 15 minuti dopo l'ora ufficiale come indizio che il giorno fosse giusto, e diceva solo «grande». Con il metro scelto da chi calcola (almeno 2 volte la mediana dei giorni vicini) ne falliscono 2 su 10 per paese: il dato può uscire in linea con le attese e muovere poco anche nel giorno giusto, quindi il metro non misura il giorno. **Nessun rendimento è stato calcolato né guardato.** Il controllo diventa questo, più severo e senza prezzi:
1. per le 20 uscite già estratte il giorno coincide con quello dell'ente ufficiale (almeno 19 su 20): **fatto, 20 su 20**;
2. le uscite che hanno un giorno fisso della settimana ci cadono (almeno 95 su 100): occupazione australiana di giovedì **108 su 108**, indice ZEW tedesco di martedì **108 su 108**, occupazione canadese di venerdì **106 su 108**, sussidi americani di giovedì o mercoledì **469 su 469** (2016-2024, contati il 2 gennaio 2027);
3. nessuna delle voci usate cade di sabato o domenica per più di 1 su 100.
L'ampiezza dei 15 minuti resta scritta nei risultati come informazione. La scelta è fatta dopo aver visto il controllo fallire: va detto anche nel rapporto.
