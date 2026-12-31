# Prova 341 — ordine in attesa sul contratto gemello sottile (in BUSD, poi in USDC), coperto sul contratto in USDT (idea 390)

Regole scritte il 31 dicembre 2026 da strategy-scout, **prima di ogni calcolo di rendimento**. Da rileggere e adottare dalla sessione principale. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non guarda i risultati di altre.

## Perché e fonte
La stessa moneta ha due perpetui su Binance: quello in USDT, con il libro profondo, e un gemello in BUSD (fino al 2023) o in USDC (dal 2024), con il libro molto più sottile. Chi viene chiuso a forza o vende a mercato sul gemello buca il libro e paga molto meno del prezzo del fratello grande. Un ordine già in attesa lì lo compra; la posizione si copre subito sul contratto in USDT e si chiude quando i due prezzi tornano insieme.
Chi paga: il venditore di fretta sul libro sbagliato e il liquidato, che non scelgono il prezzo. Chi forniva quel libro si tira indietro nei momenti bruschi (Brunnermeier e Pedersen 2009). Idea nostra; sfondo: He, Manela, Ross e von Wachter, «Fundamentals of Perpetual Futures» (arXiv 2212.06888). Richiesta del proprietario del 29 dicembre 2026: «questa idea degli ordini sotto XX ore mi piaceva, cercane altre così».

## Parenti (solo nomi) e domanda diversa
Idee 147, 330, 331, 343; prove 162, 305, 311. Domanda: un ordine agganciato al prezzo di un **altro contratto della stessa moneta**, con le due gambe opposte, guadagna senza scommettere sulla direzione?

## Dati (gratuiti, raggiunti il 31 dicembre 2026)
* `data.binance.vision`, `futures/um`: `klines` a 1 minuto (mensili), `aggTrades` (giornalieri, solo per i giorni con un possibile riempimento), `fundingRate` (mensili) dei due contratti. Niente dopo il 31 dicembre 2024.
* Gemelli: tutti i perpetui in BUSD dal 1° gennaio 2021 alla loro chiusura; tutti i perpetui in USDC dal 1° gennaio 2024. Fratello: lo stesso nome in USDT. Senza fratello, fuori.

## Segnale e ordine
* `R` = chiusura del contratto in USDT del minuto prima (nota all'inizio del minuto).
* Ammessa la coppia in quel minuto se: la mediana di `|gemello / fratello − 1|` sui 1.440 minuti precedenti è sotto lo 0,3% (almeno 720 minuti comuni) e il fratello ha avuto scambi nel minuto prima.
* In libro insieme un acquisto a `R × (1 − d)` e una vendita a `R × (1 + d)` sul gemello, spostati all'inizio di ogni minuto. Se il minuto apre già a quel prezzo o oltre, l'ordine (solo in libro) viene rifiutato: nessun riempimento in quel minuto.
* **Riempito** solo se nel minuto gli scambi del gemello a prezzi strettamente oltre il livello valgono almeno **5 volte** il nostro ordine (da `aggTrades`). Prezzo: il livello.

## Copertura e uscita
* Copertura: ordine a mercato sul fratello alla **chiusura del minuto del riempimento** (ritardo prudente, fino a 60 secondi).
* Dal minuto dopo: ordine limite di chiusura sul gemello alla chiusura del fratello del minuto prima, spostato ogni minuto; riempito se gli scambi oltre il livello valgono almeno quanto l'ordine. Il fratello si chiude a mercato alla chiusura dello stesso minuto.
* Se il minuto apre già oltre il livello d'uscita: si chiudono le due gambe a mercato alle aperture di quel minuto.
* Dopo 60 minuti: apertura del 61° minuto, gemello a mercato con scarto **0,2%**, fratello a mercato.
* Nessuno stop (le gambe si compensano). Gemello senza più dati: ultimo prezzo, fratello allo stesso istante.

## Quote
Conto 1.000 USDT. **100 USDT per gamba** a riempimento, una sola posizione per moneta, nessun ordine nuovo con 10 coppie aperte; i riempimenti nello stesso minuto valgono **tutti** (si riporta il massimo di coppie insieme, il lordo massimo e il margine usato a leva 20 sugli ordini e sulle posizioni). Se il margine non basta, va scritto e il conto si rifà con la quota che basta. Minimi di Binance di `METODO_PROVE.md` sulle due gambe.

## Spese
Ordine limite 0,02%; a mercato 0,05% più scarto 0,01% (BTC, ETH, SOL) o 0,02% (altre); funding vero delle due gambe se aperte al regolamento.

## Varianti (tre, fisse, tutte riportate)
* **A** (fissata): `d = 1,5%`. **B**: `d = 0,7%`. **C**: `d = 3%`.
Perché: un giro costa circa 0,18%; 0,7% è circa quattro volte le spese, 1,5% circa otto, 3% è la coda.

## Controlli scritti prima (non sono varianti)
1. Coda del libro: riempimento solo con almeno **20 volte** l'ordine oltre il livello.
2. Copertura in ritardo di un minuto in più (chiusura del minuto dopo).
3. Netto diviso fra i casi in cui anche il fratello nello stesso minuto è andato oltre il livello (movimento di tutta la moneta) e quelli in cui si è staccato solo il gemello. Se il netto positivo viene solo dai primi, si scrive che **il gemello sottile non è dimostrato**.
4. Netto senza i dieci giorni migliori; netto per anno; BUSD e USDC separati.

## Cancello prima dei rendimenti (solo conteggi)
Entrate per anno e variante con il vero criterio di riempimento. Sotto 50 entrate in un anno la variante è «non giudicabile». Contati il 31 dicembre 2026 sulle sole candele a 1 minuto, con un caso per moneta ogni 60 minuti e almeno 2.000 USDT scambiati nel minuto (limite alto dei casi veri): a 1,5% 312 nel 2021, 2.756 nel 2022, 1.796 nel 2023, 1.985 nel 2024; a 0,7% da 1.984 a 17.478 l'anno; a 3% da 71 a 621. Il 2021 ha solo 7 gemelli.

## Esame
2021-2024, serie giornaliera (utile netto diviso 1.000 USDT, maturato nel giorno), settimane dal 4 gennaio 2021 al 29 dicembre 2024, `controlla_serie`. Verdetto `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie.

## Il periodo chiuso (scritto ora)
Solo dopo esame e PASS del revisore, stesso codice, una volta sola, sui gemelli in USDC dal 2025. Variante: quella che ha passato (se più di una, il t più alto). Passa con netto positivo nel conto composto, ogni anno in guadagno, Sharpe almeno la metà dello sviluppo, discesa non oltre 1,5 volte. Solo allora il paper.

## Cosa la farebbe fallire
Il guadagno sparisce con la copertura in ritardo o con 20 volte il volume; i riempimenti arrivano solo quando il gemello ha ragione (si muove prima del fratello) e i 60 minuti chiudono in perdita; i riempimenti veri sono pochi e piccoli.

## Limiti da dichiarare
La nostra posizione in coda non si conosce; i libri in USDC di oggi possono essere più profondi di quelli in BUSD; serve sul conto il margine in USDC o la modalità a più valute, e va controllato che la borsa finta e il demo la sappiano fare.

## Adottata dalla sessione principale (31 dicembre 2026, prima di ogni calcolo)
1. Lo scout dichiara di aver visto, senza volerlo, l'esito di una prova parente **dopo** aver scelto struttura, distanze e tempi. L'unica regola scritta dopo è l'uscita quando il minuto apre già oltre il livello (due gambe a mercato alle aperture): resta, perché è quello che succede davvero a un ordine già superato, e **si riporta accanto** il conto con l'uscita al livello. Il verdetto è sulla regola scritta.
2. Lo stesso programma serve anche alla prova 342: si scrive una volta sola, con il contratto gemello come parametro.
3. I dati li scarica il programma, nella sua cartella, solo dai file pubblici scritti sopra e solo fino al 31 dicembre 2024.

## Chiuso prima del calcolo (sessione principale, 31 dicembre 2026, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
Cancello superato: entrate per anno, 2021 / 2022 / 2023 / 2024: A 1.100 / 9.298 / 4.435 / 6.284; B 9.635 / 67.609 / 33.051 / 68.792; C 212 / 1.775 / 773 / 1.030 (83 coppie, 65 con minuti ammessi).
1. **Quantità**: uguale sulle due gambe, per difetto al passo più largo dei due; sotto il minimo di Binance si salta. Senza i filtri del gemello valgono quelli del fratello; se mancano anche quelli, minimo 5 USDT.
2. **Mediana dello scarto**: minuti con scambi su tutti e due, 1.440 minuti di calendario; si parte con il mese prima. BUSD e USDC valgono 1 USDT, come nelle regole.
3. **Acquisto e vendita nello stesso minuto**: vale l'acquisto; si conta quante volte succede e si riporta il risultato senza quei casi.
4. **Tetto di 10 insieme**: contato all'inizio del minuto; la moneta rientra dal minuto dopo l'uscita.
5. **Uscita**: se il minuto apre già oltre il livello si esce a mercato all'apertura; con il limite servono scambi oltre il livello per almeno una volta l'ordine; scadenza al 61° minuto dal riempimento. Accanto, l'uscita al livello.
6. **Copertura**: in ritardo di un minuto nella prova accanto, con la scadenza invariata.
7. **Funding**: si paga il regolamento dopo il minuto d'entrata e non oltre quello d'uscita. Dove manca vale 0,05% a sfavore.
8. **Conto**: tutta l'operazione nel giorno d'uscita, quota fissa, settimane intere fino al 29 dicembre 2024.
9. **Un anno sotto 50 entrate** rende la versione non giudicabile. I giorni che Binance non ha pubblicato non si riempiono.
10. **Giorni affollati**: si riporta il risultato senza i 20 giorni con più entrate, perché nella versione A valgono quasi un terzo dei casi.
