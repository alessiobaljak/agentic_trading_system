# Prova 305: ambiguità e letture scelte

Scritte il 31 dicembre 2026 alle 16:25 UTC, **prima di ogni rendimento** (nessuno calcolato, nessuna barra al minuto scaricata).

## A0, chiusa dalla seconda nota della sessione (31 dicembre, 17:15 UTC): pausa = `LUDP+M`; il testo sotto è come era

**A0. La causa `LUDP` sull'archivio di Nasdaq vale solo per i titoli quotati al Nasdaq.** Visto il 12/3/2020, contando solo le cause (nessun prezzo):
`LUDP` 769 righe, tutte con mercato `Q` (Nasdaq); le pause di volatilità degli altri titoli (New York, Arca, BATS, American) hanno causa `M` (606 righe). La borsa di New York chiama «LULD pause» tutte e due.
Scritta così («Pausa = causa `LUDP`») la prova guarda solo i titoli del Nasdaq; le regole dicono «azioni ordinarie» e «pausa obbligatoria di borsa».
* **Scelta per ora**: vale la regola scritta (`LUDP`). Le righe `M` sono tenute a parte in `dati/p305/pause_M/` (pochi MB, per non rifare ore di scarico) e non entrano nel segnale.
* **Proposta**: pausa = `LUDP` oppure `M` con mercato diverso da `Q`. È la pausa che le regole descrivono. Va deciso e scritto prima del primo rendimento; qualunque sia la scelta, i controlli e il resto non cambiano.

## Chiuse con la lettura più ovvia

1. **Rifiuti del sito.** «Al massimo tre volte per giorno»: per ogni giorno di borsa chiesto, il primo tentativo più tre riprove, a 10 minuti l'una dall'altra; il conto resta fra un lancio e l'altro (`tentativi.json`). Tre giorni di fila senza elenco: il programma si ferma.
2. **Controllo dei dati.** 98%: sedute del 2016-2024 = le 2.264 di `dati/SPY.csv`. 95%: coppie distinte (simbolo, giorno) `LUDP` del 2019-2024 presenti nell'elenco di New York con causa «LULD pause», simbolo uguale lettera per lettera (maiuscole). Accanto, solo come informazione: qualunque causa, e simboli senza segni (punti, spazi, barre).
3. **Ultima barra prima della pausa**: l'ultima barra al minuto dello stesso giorno, in seduta, che comincia non dopo il minuto dell'ora di pausa. **Massimo dei 5 minuti**: il massimo delle barre che cominciano in quel minuto e nei 4 precedenti. Al ribasso se chiusura <= 0,92 x massimo, numeri non arrotondati.
4. **Prima pausa del giorno**: la prima, in ordine d'ora, fra le pause al ribasso con ultima barra fra 09:45 e 15:30 (estremi compresi). Righe ripetute con la stessa ora contano una volta.
5. **Pause senza ripresa lo stesso giorno** (o ripresa dalle 16:00 in poi): l'evento si salta e si conta.
6. **Entrata.** Barre «dopo la ripresa»: quelle che cominciano dal minuto dell'ora ufficiale di ripresa degli scambi (`ResumptionTradeTime`) in poi; la prima è quella con l'asta di riapertura, si entra alla chiusura della seconda. «In 15 minuti»: la seconda barra comincia meno di 15 minuti dopo la ripresa.
7. **V2**: chiusura della barra al minuto che comincia 30 minuti dopo quella di entrata; se manca, la prima successiva in seduta; se non ce n'è, la chiusura del giorno.
8. **V1 e V3**: prezzo dell'asta ufficiale (`/v2/stocks/auctions`), come dice `stock/README.md`. Se l'asta manca: ultima (o prima) barra al minuto del giorno con lo scarto dello 0,30%, e si conta. V3, titolo che il giorno dopo non scambia: prima asta d'apertura disponibile entro 20 sedute, altrimenti l'ultimo prezzo noto; si contano.
9. **Dividendi e frazionamenti nella notte (V3)**: fattore fra chiusura corretta e grezza delle barre giornaliere dei due giorni (con `correggi()`).
10. **Valore del conto** per la quota del 10% = valore alla chiusura del giorno prima. Se i contanti non bastano la quota si riduce. Le posizioni V3 si chiudono all'apertura, prima delle entrate del giorno.
11. **Interessi**: solo sulla parte del conto che quel giorno non è stata impegnata (valore del conto meno le entrate del giorno; per la V3 anche meno le posizioni della notte). Prudente: di notte le V1 e V2 sono tutte in contanti.
12. **SPY degli stessi giorni**: tutte le sedute 2016-2024, rendimento totale di Yahoo (`Adj Close`). Discesa calcolata sulle chiusure giornaliere del conto.
13. **Le due probabilità**: `confronto_spy.probabilita_di_battere_lo_spy` di `esame()` e la probabilità con sconto della serie differenza (strategia meno SPY), con gli Sharpe delle tre differenze e `n_versioni=3`. Si riportano anche con i giorni efficaci mai sopra i giorni veri.
14. **Azioni ordinarie**: fuori i nomi con ETF, ETN, Fund, fondi di ProShares, Direxion, iShares, SPDR e simili, Warrant, Right, Unit, Preferred, Notes, Debentures; per i simboli del Nasdaq di 5 lettere fuori le finali W, R, U, P, O, N, M, Z. Le ricevute di società estere (ADS) restano. Nome dagli elenchi delle pause o da `titoli_alpaca.csv`; chi non ha nessun nome resta solo se `attacca_serie()` lo lega a una società.
15. **Segnale rimescolato**: 20 titoli per ogni seduta con eventi (seme 305), senza pause quel giorno (né `LUDP` né `M`); a ogni giro, per ogni evento, un titolo a caso fra quelli che hanno una barra dal minuto di entrata entro 15 minuti; stesse uscite e spese.

Aggiunte alle 17:00 UTC, scrivendo i programmi (ancora nessun rendimento vero calcolato):

16. **Sedute corte** (chiusura alle 13:00, elenco `CORTE` in `comune.py`): le barre dopo la chiusura non si usano.
17. **Serie di un titolo-giorno**: stesso giorno e stessa chiusura grezza al centesimo (barra giornaliera di Alpaca con `asof` del giorno); vale il simbolo uguale, oppure, per chi ha cambiato nome (FB e META), scambi in dollari entro il 3%.
18. **Primo giorno utile**: `barre_complete.parquet` comincia il 4/1/2016 e il filtro chiede 20 sedute prima: gli eventi partono da febbraio 2016; il conto parte comunque dal 4/1/2016.
19. **Titoli a caso**: si tengono solo se l'ultima barra al minuto del giorno è entro il 2% dalla chiusura grezza della serie (simboli riusati o cambiati).

## Dove sta ogni costo di `stock/README.md` (in `motore.py`)

| Costo | Come |
|---|---|
| Commissione | 0 |
| Tassa SEC sulle vendite | 20,60 $ per milione venduto, su tutti gli anni |
| Tassa FINRA sulle vendite | 0,000166 $ per azione, al massimo 8,30 $ per ordine |
| Scarto e slittamento | 0,30% per lato sulle barre al minuto (regole della prova, più del README); accanto 0,10% e 1% |
| Aste | 0,05% per lato (regole della prova) più 0,0043 $ per azione per lato (README, misura 193) |
| Dividendi | V3, dentro il fattore di correzione della notte |
| Interessi sui contanti | `contanti.py` |
| Scoperto, prestito, debito, margine dei corti, tetto del 200% | non si applicano: solo acquisti, al massimo 100% del conto |
| Adesioni a operazioni volontarie | non si applica |
| Regola del giornaliero sotto 25.000 $ | non applicata al passato, come dicono le regole |

## Letture sulla seconda nota (scritte alle 19:00 UTC, prima del controllo e di ogni rendimento)

20. **«Stesso simbolo»** fra le due fonti: senza segni e con la privilegiata scritta allo stesso modo («AI PRC» = «AI$C»; unità «=» = «U»). Vista la differenza di scrittura il 12/3/2020 (giorno di prova).
21. **Controllo (b)**: pause distinte (simbolo, giorno, ora), righe ripetute contate una volta; le quote si contano su tutte le pause delle 30 sedute messe insieme, nei due versi. Se anche una sola delle 30 sedute resta senza elenco dopo quattro tentativi, il controllo non è passato e lo decide la sessione. Il programma non calcola le quote prima che lo scarico sia completo.
22. **Tentativi** «in ore diverse»: la stessa seduta si riprova dopo almeno un'ora.
23. **Preparazione prima del controllo** (eventi, barre, titoli a caso, aste): chiesta dalla sessione; non calcola rendimenti. Il motore si rifiuta di partire senza controllo passato.

## Letture sulla terza nota (31 dicembre 2026, 18:57 UTC, scritte prima del controllo e di ogni rendimento)

24. **Primo passo**: conto da 10.000 $ che parte il 23/8/2019; sedute, SPY, interessi, eventi e titoli a caso dal 23/8/2019 al 31/12/2024. Anche l'esame e il rimescolato si calcolano su queste sedute. Decidono solo gli anni interi 2020-2024 della V1; il 2019 si riporta.
25. **Misurabile (primo passo)**: almeno 300 eventi in tutto e almeno 15 in ogni anno intero 2020-2024; il 2019 parziale non conta.
26. **Controllo**: tutte le sedute dal 23/8/2019 che hanno l'elenco di Nasdaq (righe LUDP e M), pause di tutte le sedute messe insieme, nei due versi al 95%.
27. **File nuovi**: `barre_tutte.parquet` e `legame_tutte.parquet`, lette dal 1/6/2018 (basta per le 20 sedute prima; serve a stare sotto i 4 GB). Titoli a caso e aste rifatti da capo con i file nuovi.
28. **TLSA e fattore della notte**: si guarda ogni fattore della V3 lontano da 1 più del 20% sugli eventi, prima del calcolo.

29. **TLSA 30/7/2020** (guardato prima del calcolo): fattore 2,5 = frazionamento vero 2,5 a 1 con giorno di stacco 31/7/2020 (elenco delle operazioni societarie di Alpaca). Non è uno sbaglio: nessuna correzione, nessun effetto. È l'unico fattore lontano da 1 più del 20% fra i 654 eventi.
