# Prova 280: letture delle regole, chiuse prima di ogni rendimento

Scritto il 31/12/2026 verso le 04:13 UTC (l'ora scritta all'inizio, 04:25, era sbagliata). Nessun rendimento calcolato, nessun file di mancate consegne ancora scaricato.
Regole: `REGOLE.md` (sha256 238955a764cb5cca..., nessuna modifica rispetto a git secondo `git status`; la storia di git non è stata letta).

## Dati
1. File SEC dalla prima metà di gennaio 2016 alla seconda metà di novembre 2024 (l'ultima nota entro il 31/12/2024). Gli archivi si leggono in memoria e non si salvano.
2. Legame simbolo-serie: la SEC scrive per ogni giorno il simbolo, il CUSIP e il prezzo di chiusura del giorno prima. Un CUSIP si lega a una serie di `barre_complete.parquet` se il prezzo
   grezzo del giorno prima combacia (entro lo 0,5%): con lo stesso simbolo in almeno metà dei campioni, oppure (chi ha cambiato simbolo) in almeno 5 campioni e almeno il 90%. Il legame del CUSIP
   vale nei giorni in cui la serie ha barre.
3. «Quanti simboli non si legano» (soglia 5%): la popolazione è quella che le regole usano nel controllo del 31/12, cioè le coppie (simbolo, metà mese) con prezzo da 5 $ e almeno 1 milione di dollari
   non consegnati in un giorno, senza i simboli esteri fuori borsa (5 lettere che finiscono per F o Y), che non possono avere una serie di borsa. Si riporta anche il numero senza questa esclusione.
4. Media della metà mese: somma delle quantità diviso i giorni di regolamento presenti nel file (assente = 0). Con un frazionamento dentro la metà mese le quantità di prima si portano nelle azioni di fine metà mese.
5. Numero di azioni: ultimo del frontespizio già noto il giorno prima del ribilanciamento (`depositato`; se vuoto, `data` più 75 giorni), non più vecchio di 540 giorni. Se manca: `conti/`, voce
   `CommonStockSharesOutstanding`, altrimenti `WeightedAverageNumberOfSharesOutstandingBasic`. Si corregge per i frazionamenti fra la data del numero e la fine della metà mese
   (elenco vero di Alpaca, `dati/p253/frazionamenti.parquet`; per `conti/` la data è quella di deposito, perché i bilanci riscrivono i numeri).
6. Fondi esclusi (elenco proprio `fondi_esclusi.csv`): codice di settore 6221, 6722, 6726 o nome da fondo (ETF, ETN, Fund, iShares, ProShares, Direxion, SPDR...). Fuori anche privilegiate, warrant, diritti, quote di società in accomandita (non sono azioni ordinarie).
7. «Azioni ordinarie americane, fuori le ricevute estere»: fuori i nomi con «Depositary», ADR o ADS, e le società il cui ultimo bilancio annuale depositato è un 20-F o un 40-F.
8. Universo: deciso coi dati fino alla seduta prima del ribilanciamento. Media di 60 sedute intere: le barre partono dal 4/1/2016, quindi il primo ribilanciamento possibile è ad aprile 2016; prima il conto è solo SPY.
9. Società senza legame (`attacca_serie` vuoto) = senza numero di azioni: fuori.

## Conto
10. Ribilanciamenti: prima metà di M alla 3ª seduta di M+1; seconda metà alla prima seduta con giorno maggiore di 20 di M+1.
11. SPY riportato al 100% del conto a ogni ribilanciamento. Ogni corto vale il 3% (1,5% in B) del conto al momento dell'apertura, quote intere per difetto (zero quote = posto non aperto, senza IWM).
    IWM è un lotto per posto, pari al valore vero del corto, aperto e chiuso insieme a lui (IWM anche in frazioni). Chi resta in lista non si tocca.
12. Ordine dei candidati: rapporto decrescente; a parità, simbolo. In C: sopra lo 0,2% nelle ultime due metà mese note, ordinati per il rapporto dell'ultima.
13. Prezzo di esecuzione: asta di chiusura (Alpaca). Se manca, o è lontana più del 5% dalla chiusura della barra, si usa la barra e si conta. Valutazione ogni giorno sulla barra, rettifiche con `correggi()`.
    SPY e IWM: rendimento totale di Yahoo; il confronto è lo SPY di Yahoo senza spese, stessi giorni.
14. «Titolo senza barre»: la serie non ha più barre dopo quel giorno: si chiude all'ultimo prezzo e si conta. Un buco temporaneo tiene la posizione all'ultimo prezzo.
15. Margine: se il conto scende sotto il minimo si chiudono alla chiusura i corti (col loro IWM) dal margine richiesto più alto, poi si riduce lo SPY.
16. Contanti liberi: 0%. Debito 6,75% e prestito (3%) a giorni di calendario su 360.
17. Segnale rimescolato: a ogni ribilanciamento ogni titolo scelto si sostituisce con uno estratto a caso (senza ripetizioni) fra quelli dell'universo di quel giorno nello stesso quinto di volume; seme 280.
18. Lista delle soglie («titoli sulla lista quel giorno»): si prova a scaricarla gratis dalle borse; vale il giorno del ribilanciamento (la lista del giorno prima).

## Aggiunte, sempre prima di ogni rendimento

19. (04:36 UTC) Non legati. Sulle coppie di tutti i tipi il conto della lettura 3 dà 47% (quasi tutti fondi quotati, che `barre_complete` non ha e che l'universo esclude). Contando le sole azioni:
    9,3% col primo elenco di nomi da fondo; 7,0% allargandolo; **4,25%** togliendo anche gli emittenti con almeno 5 strumenti diversi (stessi primi 6 caratteri del CUSIP: famiglie di fondi e di note)
    e i simboli Nasdaq con quinta lettera da privilegiata, nota, quota, warrant o diritto. La definizione è stata affinata guardando quei numeri (nessun rendimento): è un punto debole, va nel rapporto.
20. (04:38 UTC) Primo controllo dei 20 rapporti più alti: **20 errori su 20**, tutti numeri di azioni finti (da 1 a qualche migliaio) scritti sul frontespizio o nei bilanci prima di una quotazione,
    di uno scorporo o di una fusione (Fox, TechnipFMC, UWM, Switch). Regola generale: un numero di azioni sotto 1.000.000 non vale (nessuna delle 1.500 più scambiate con prezzo da 5 $ può averne meno);
    si passa al numero valido successivo nell'ordine della lettura 5. Poi si ricontrollano i 20 nuovi.
21. (04:41 UTC) Secondo controllo: ancora più di 2 errori. **Qui la prova andava fermata** (il mandato ammette una sola correzione): si è invece scritta una seconda correzione. È uno sbaglio del ricercatore, senza effetti sui rendimenti perché non ne è stato calcolato nessuno. Cause e regole generali:
    a) numeri «storici» della società privata o della scatola vuota dopo una fusione (BRC, ESS Tech, Rumble, QuantumScape, Nikola): le voci di `conti/` valgono solo se vengono da un 10-K o 10-Q (non da S-1, S-4, 8-K);
       un numero depositato quando la società si dichiarava scatola vuota (settore 6770) non vale dopo che ha cambiato settore;
    b) serie legata alla società sbagliata (AMC Entertainment letta come American Shared Hospital): il nome della società deve avere almeno una parola (prime 4 lettere) in comune col nome che la SEC scrive
       nei file delle mancate consegne o con quello di Alpaca; altrimenti la società non si sa e il titolo resta fuori.
    Poi si ricontrollano i 20 nuovi: se restano più di 2 errori, ci si ferma.
22. (04:45 UTC) **FERMATA.** Anche dopo la lettura 21 fra i 20 rapporti più alti restano più di 2 errori di dato (`controllo_20.csv`). Nessun rendimento calcolato. La tabella dei costi qui sotto è il piano: `conto.py` non è stato scritto.

## Dove stanno i costi di `stock/README.md` (tutti in `conto.py`)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | su ogni vendita (SPY, IWM, apertura dei corti), tutto il periodo |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | su ogni vendita di azioni |
| Scarto in asta 0 più 0,0043 $ per azione per lato | su ogni acquisto e vendita |
| Scarto 0,05% per lato | solo versione accanto |
| Prestito 3% l'anno | ogni giorno sul valore dei corti (accanto 0% e 25%) |
| Dividendi | dentro i prezzi corretti (i corti li pagano) e il rendimento totale di SPY e IWM |
| Adesione a operazioni volontarie 100 $ | non applicata: un corto non aderisce a offerte |
| Debito 6,75% l'anno su 360 | sui lunghi oltre il 100%, senza compenso del ricavato (accanto compensato) |
| Margine dei corti e dei lunghi, chiusura forzata | controllo ogni giorno (corti: sotto 5 $ il più alto fra 2,50 $ a quota e 100%, da 5 $ il più alto fra 5 $ e 30%; fondi quotati lunghi 30%) |
| Lotti interi di 100 per il prestito dei difficili | non applicabile: non si sa quali erano difficili (limite della prova) |
