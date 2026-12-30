# Prova 319: ordine d'acquisto a scatto sul massimo di sempre

Calcolo di strategy-researcher, 30 dicembre 2026. Solo sviluppo 2021-2024; nessun dato dal 2025.

### Riepilogo

**Nessuna variante è promettente**, né da sola né come compagna (le 9 combinazioni non passano). Il riferimento a 90 giorni rende meno nelle tre uscite.

| variante | 2021 | 2022 | 2023 | 2024 | totale | Sharpe 52 sett. | t robusto | probabilità | discesa |
|---|---|---|---|---|---|---|---|---|---|
| A | +11.9% | -2.2% | -2.2% | -13.0% | -7.0% | -0.10 | -0.22 | 0.41 | -41.9% |
| B | +64.3% | -1.0% | +1.7% | +2.1% | +68.7% | 0.55 | 1.10 | 0.91 | -21.4% |
| C | -3.0% | -0.4% | +0.2% | -1.6% | -4.7% | 0.01 | 0.03 | 0.51 | -48.1% |

Rendimenti per anno solare sul conto giornaliero. Discesa sul conto giornaliero.

### La prova come è scritta (citata, non riformulata) e scala di tempo

File `research/programma7/TRECENTODICIANNOVESIMA.md`. Scala: ordini e uscite su candele di un'ora, livello e universo su candele di un giorno.

> ## Dati, periodo, universo
> * Sviluppo **1° gennaio 2021 - 31 dicembre 2024**. Nessun dato dal 2025 si scarica né si legge.
> * `research/src/vault.py`: `pannello_sviluppo()`, `ore_sviluppo(simbolo)` (candele a un'ora). Regolamenti: `research.programma6.seconda._regolamenti(base, api=False)`.
> * Universo del giorno `t`: le **100 monete** con il volume mediano in USDT più alto nei 30 giorni fino a `t-1` (tutti e 30 con volume sopra zero). Escluse `BTCDOMUSDT`, `DEFIUSDT`,
>   le monete stabili (USDC, BUSD, TUSD, FDUSD, USDP) e ciò che il pannello toglie già. Rilanci con `seconda.simbolo_base`. Le monete tolte dal listino restano.
> 
> ## Il massimo di sempre
> * È il massimo **su Binance**: candele giornaliere a pronti della coppia in USDT (`data-api.binance.vision/api/v3/klines`, `interval=1d`, `endTime` 31 dicembre 2024; i dati
>   cominciano nell'agosto 2017) per i giorni **prima** del primo giorno del perpetuo; dal primo giorno del perpetuo solo i massimi del perpetuo. Per `1000...` e `1000000...` il
>   prezzo a pronti si moltiplica per 1000 o 1000000. I file li scarica il codice della prova in `research/data/p319`.
> * Colonne `_prima_del_` e simboli rilanciati: la sigla a pronti può essere un'altra moneta, quindi solo la storia della colonna.
> * Senza coppia a pronti (o quotata dopo il perpetuo): solo la storia del perpetuo. Serve in tutto **almeno 180 giorni di storia** prima del giorno `t`, altrimenti niente ordine.
> * Limiti dichiarati: non ci sono i prezzi di altre borse né quelli delle coppie in Bitcoin, quindi per alcune monete vecchie il vero massimo può essere più alto.
> 
> ## L'ordine
> * Alle 00:00 UTC del giorno `t`, con soli giorni chiusi: `P` = il massimo di sempre fino a `t-1`. L'ordine è attivo se quel massimo è **vecchio di almeno 30 giorni** (altrimenti ogni
>   giorno di una salita sarebbe una rottura nuova), la moneta è nell'universo, non è già in posizione e non ha avuto uno scatto nei 30 giorni prima.
> * Ordine a scatto a mercato: scatta nella prima ora di `t` in cui il massimo dell'ora è **sopra** `P`. Prezzo d'entrata = il più alto fra `P` e l'apertura dell'ora, più lo scarto.
> * L'ordine vale un giorno; il giorno dopo si ricalcola (se non è scattato, `P` è lo stesso).
> * Scatto saltato perché i posti sono pieni: vale comunque come scatto (30 giorni di attesa), contato.
> 
> ## Tre varianti
> `s` = deviazione standard dei rendimenti logaritmici giornalieri di chiusura dei 30 giorni prima dell'entrata, fissa per tutta la posizione.
> 
> | | Uscita | Tempo massimo | Perché |
> |---|---|---|---|
> | A | discesa dal massimo raggiunto: stop = il più alto fra `entrata×(1-3s)` e `massimo raggiunto×(1-3s)`; il massimo si aggiorna alle 00:00 con le ore chiuse | 30 giorni | si lascia correre la salita; tre giorni normali di margine |
> | B | stop fisso a `entrata×(1-3s)` | 7 giorni | dice se la spinta (gli stop di chi è venduto) dura poco |
> | C | stop fisso a `P×(1-s)`, di nuovo sotto il livello rotto | 30 giorni | se sopra non vende nessuno, il prezzo non deve tornare sotto: se torna la rottura è fallita |
> 
> * **Stop a mercato**: se il minimo dell'ora raggiunge lo stop, uscita al più basso fra stop e apertura dell'ora, meno lo scarto. Nell'ora d'entrata vale lo stop (prudente: nell'ora
>   non si conosce l'ordine dei prezzi), al livello dello stop.
> * **A tempo**: all'apertura delle 00:00 UTC del 7° (B) o 30° (A, C) giorno dopo quello d'entrata.
> * Il 31 dicembre 2024 si chiude tutto alla chiusura. Serie finita: ultima chiusura, con spese. Ora mancante: nessuno scatto, l'uscita va alla prima ora presente.
> 
> ## Quota, posti, costi (conto da 1.000 USDT)
> * **10% del capitale del momento** per moneta, **al massimo 10 posizioni**: esposizione mai sopra 1 volta. Se il 10% è sotto il minimo di Binance (BTC 100, ETH 20, altre 5 USDT) si
>   ordina il minimo, purché non superi il 20% del capitale; altrimenti si salta, contato.
> * A mercato 0,05% più scarto 0,01% su BTC, ETH e SOL, 0,02% sulle altre, in entrata e in uscita. **Funding vero** per ogni regolamento attraversato (ai massimi è spesso alto).
> * **Tutti gli ordini scattano lo stesso giorno**: si riempiono in ordine di ora; nella stessa ora prima il volume mediano più alto; finiti i 10 posti gli altri ordini si
>   cancellano. Il massimo contato di scatti in un giorno è 6, ma le posizioni si sommano in 30 giorni.
> * **Il mercato crolla**: gli ordini sono sopra il prezzo e non scattano. Le posizioni aperte escono allo stop: nel caso peggiore 10 posizioni al 10% che perdono `3s` insieme (con
>   `s` del 8% circa il 24% del conto), di più se il prezzo salta lo stop. Si riportano i 10 giorni peggiori e il conto ai prezzi peggiori.
> 
> ## Controlli scritti prima
> 1. **Una barra di ritardo**: entrata all'apertura dell'ora dopo quella dello scatto; stop e uscite a tempo un'ora dopo. Per le tre.
> 2. **Scarto severo**: 0,20% in entrata e sullo stop (una rottura si riempie peggio). Per le tre.
> 3. **Riferimento a 90 giorni** (non è una variante, non entra nell'esame): stesse regole e uscite, con `P` = massimo degli ultimi 90 giorni, vecchio di almeno 30 giorni e **non oltre
>    il 90% del massimo di sempre**. Se rende quanto o più, il guadagno non viene dal motivo dichiarato.
> 4. Divisione per monete con e senza storia a pronti prima del perpetuo (descrittiva).
> 5. Cancello: conteggi uguali a quelli sotto (scarto ammesso 1% o 1 caso, spiegato).
> 
> ## Casi contati con le regole finali (scatti, prima del limite dei posti; nessun rendimento)
> | anno | 2021 | 2022 | 2023 | 2024 |
> |---|---|---|---|---|
> | scatti | 124 | 1 | 6 | 29 |
> | di cui con storia a pronti prima del perpetuo | 124 | 0 | 4 | 15 |
> | settimane con almeno uno scatto | 33 | 1 | 5 | 18 |
> | riferimento a 90 giorni | 114 | 50 | 155 | 123 |
> 
> 88 monete diverse, 116 giorni con scatti, al massimo 6 nello stesso giorno.
> 
> ## Esame da sola
> Serie giornaliera netta del conto, `controlla_serie`; settimane dal 4 gennaio 2021 al 29 dicembre 2024, **le settimane senza operazioni valgono zero**. Verdetto
> `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`. Si riporta per le tre. **Detto prima**: con un solo scatto nel 2022 non può avere ogni anno positivo, quindi da
> sola non passa (salvo che quell'unico caso sia in guadagno e bastino il resto dei criteri: si applica l'esame com'è).
> 
> ## Esame come compagna (la domanda vera)
> Regola del proprietario del 15 dicembre 2026, ammessa da `research/VAULT.md`. Per ogni variante e per le basi **F5, F5 con la tendenza e G1** (le serie salvate, lette come in
> `trecentodiciottesima.py`: `risultati_duecentocinquantasettesima/base_F5.csv.gz` e `base_G1.csv.gz`, `risultati_duecentottantanovesima/confronto_T1s_F5.csv.gz`; stesse 208 settimane): `research.programma7.trecentocinquesima.compagna(c, b, q)` senza modifiche, con `q` il Bitcoin. La miscela è **80% base e 20% strategia ogni
> lunedì**; passa se: (a) lo Sharpe sale di almeno 0,10; (b) la discesa più grande non peggiora; (c) non aumentano gli anni negativi; (d) batte la base + 20% Bitcoin in Sharpe e
> discesa; (e) il guadagno di Sharpe supera il 95° percentile delle serie rimescolate. Si riportano tutte le 9 combinazioni. Una variante vale per una base solo se passa tutti e
> cinque; il riferimento a 90 giorni si riporta con la stessa funzione, a fianco.
> 
> ## Il periodo chiuso (scritto ora)
> Si apre solo se una variante passa (da sola o come compagna) e il revisore dà PASS, con lo stesso codice. Variante e base: se più di una passa, quella con il guadagno di Sharpe più
> alto nello sviluppo, scritta prima di aprire. Sul 2025-2026:
> * passata da sola: netto positivo nel 2025 e nel 2026 e Sharpe annuo dei due insieme almeno 0,5;
> * passata come compagna: netto della miscela positivo, e la miscela batte in Sharpe sia la base da sola sia la base + 20% Bitcoin, con discesa non peggiore della base.
> Solo allora il paper.
> 
> ## Cosa si consegna
> `trecentodiciannovesima.py`, `RISULTATI_TRECENTODICIANNOVESIMA.md` (per variante e per anno: netto, lordo, spese, funding, entrate, scatti saltati, durata media, quota vinte,
> vincita e perdita medie, uscite per tipo, perdite peggiori, discesa più grande, i controlli, le 9 combinazioni), le tre varianti in `research/trials/`.
> 
> ## Cosa non si guarda
> Risultati di altre prove, registro (tranne i nomi), diario, leve, misure in avanti; niente dal 2025. Le soglie (180, 30, 3s, 10%) non si ritoccano dopo aver visto i numeri.
> 
> ## Chiuso prima del calcolo
> Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste.
> 
> 1. **Scarico delle candele a pronti**: lo fa la sessione principale con `trecentodiciannovesima_scarico.py` (il ricercatore non scarica dati); dati pubblici in `research/data/p319`, fine fissata al 31 dicembre 2024 23:59:59. Coppia inesistente: solo perpetuo. Impronta dei file nei risultati.
> 2. **Sigle a pronti**: prima la stessa sigla (fattore 1), poi senza prefisso per 1000 o 1000000 (`1M` = 1000000). Nessun altro cambio di nome.
> 3. **Moneta o scala diversa**: i pronti valgono solo se nei primi 7 giorni in comune il rapporto mediano delle chiusure sta fra 0,9 e 1,1 (senza giorni in comune: scartati); storia tagliata prima di un buco con un salto oltre 3 volte. **Il cancello si fa senza questo filtro** (lettura letterale, per riprodurre i conteggi); **il calcolo
>    si fa con il filtro**; si riportano i due conteggi.
> 4. **Primo giorno del perpetuo**: la prima candela della colonna nel pannello; da quel giorno i pronti si ignorano. Rilanci fino al 2024: solo la storia della colonna. Rilanci **dal 2025** (CTK, CVC, CVX, SLP, LIT, MAVIA, PUMP, AIA): nel 2021-2024 non erano ancora avvenuti, quindi nel calcolo si trattano come monete normali (pronti ammessi se
>    passano il punto 3), così un fatto futuro non cambia il massimo; nel cancello restano alla lettera. Si elencano a parte.
> 5. **180 giorni** = almeno 180 candele fino a `t-1` (pronti più perpetuo). **Vecchio di 30** = l'ultimo giorno con massimo pari o sopra `P` non è dopo `t-30`. **Attesa** = nessuno scatto in `t-30..t-1`. «Sopra `P`» è stretto. Riferimento: `P` = massimo di `t-90..t-1`, stessa età, `P` non oltre 0,9 volte il massimo di sempre, attese e posti suoi, stesse tre uscite.
> 6. `s`: 30 rendimenti fino a `t-1`, deviazione campionaria; se mancano chiusure, quelli che ci sono (almeno 20). Universo alla lettera dal pannello.
> 7. **Ordine nell'ora**: alle 00:00 si aggiorna lo stop di A; uscite a tempo e uscite sotto lo stop all'apertura (liberano il posto); poi gli scatti. Uno stop dentro l'ora libera il posto dall'ora dopo. Con 10 posti pieni gli ordini del giorno si cancellano; uno scatto dopo conta solo per l'attesa. Vale anche per chi è saltato per il minimo.
> 8. **A**: il massimo raggiunto parte dal prezzo d'entrata con lo scarto e include l'ora d'entrata. Stop toccato = minimo pari o sotto lo stop, anche nell'ora d'entrata, al livello.
> 9. **Capitale del momento**: conto valutato alla chiusura dell'ora prima, posizioni aperte comprese. Quota = il maggiore fra il 10% e il minimo di Binance, se il minimo non supera il 20%. L'esposizione massima si riporta.
> 10. **Funding**: solo archivio, regolamenti dopo l'ora d'entrata e fino all'uscita, sul valore a quell'ora; i mancanti si contano.
> 11. **Un'ora di ritardo**: entrata all'apertura dell'ora dopo, più scarto; stop eseguito all'apertura dell'ora dopo il tocco; uscita a tempo alle 01:00. **Scarto severo**: 0,20% al posto di quello normale, in entrata e sugli stop.
> 12. **Serie finita**: ultimo giorno con volume sopra zero, uscita all'ultima chiusura oraria. Le ore mancanti si contano.
> 13. **Settimane**: conto continuo dal 1° gennaio 2021 valutato a fine giorno; 208 settimane dal 4 gennaio 2021 al 29 dicembre 2024; le operazioni fuori restano nel conto e non nella serie.
> 14. **Esame** con `base=({}, [])`. **Riferimento**: media per operazione e composto, senza verdetto.
> 15. **Cancello** prima di ogni rendimento: ogni casella entro il maggiore fra 1 caso e l'1%; fuori, ci si ferma.
> 16. **Buco del 2022** (backlog P72): si calcola con il pannello com'è e si dichiara; se una variante passa o sfiora (t robusto fra 2,5 e 3 da sola, o quattro criteri su cinque come compagna), si rifà a giorni pieni prima della revisione.

### Implementazione (file, commit)

* Codice: `research/programma7/trecentodiciannovesima.py` (non committato; regole chiuse in 78bb196, candele a pronti scaricate con `trecentodiciannovesima_scarico.py`, impronta di ogni file controllata alla lettura contro `trecentodiciannovesima_scarico.json`).
* Uscite in `research/programma7/risultati_trecentodiciannovesima/`: `cancello.json`, `misure.json`, `settimane_<v>`, `operazioni_<v>`, `giorni_<v>`, `riferimento90_<v>`.
* Riproduzione: `python3 -W ignore -m research.programma7.trecentodiciannovesima` (circa un minuto). Seme 305 (solo il rimescolamento della compagna). `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 50 passati.

### Varianti provate (numero totale, elenco, percorso del registro)

Tre: A (stop trascinato, 30 giorni), B (stop fisso a entrata meno 3s, 7 giorni), C (stop a P meno s, 30 giorni). Registro `research/trials/trecentodiciannovesima.csv`. Controlli e riferimento non sono varianti.

### Risultati (per variante)

#### Cancello (prima di ogni rendimento)

| casella | attesi | alla lettera | con il filtro (usato nel calcolo) |
|---|---|---|---|
| scatti 2021-2024 | 124, 1, 6, 29 | 124, 1, 6, 30 | 126, 1, 6, 30 |
| con storia a pronti | 124, 0, 4, 15 | 124, 0, 4, 16 | 126, 0, 4, 16 |
| settimane con scatto | 33, 1, 5, 18 | 33, 1, 5, 19 | 33, 1, 5, 19 |
| riferimento a 90 giorni | 114, 50, 155, 123 | 114, 50, 154, 122 | 114, 50, 154, 122 |
| monete | 88 | 89 | 90 |
| giorni | 116 | 117 | 118 |
| massimo in un giorno | 6 | 6 | 6 |

Tutto entro lo scarto ammesso (1 caso o 1%). Le differenze di un caso (2024: 30 contro 29; riferimento 154 contro 155 e 122 contro 123) non sono identificate: non ho l'elenco di chi ha scritto le regole. 
Il filtro aggiunge solo [['CVCUSDT_prima_del_2025-05-16', '2021-01-07'], ['CVCUSDT_prima_del_2025-05-16', '2021-04-02']]: CVC, rilancio del 2025 trattato come moneta normale. Rilanci dal 2025 in universo: CTKUSDT_prima_del_2025-04-30, CVCUSDT_prima_del_2025-05-16, LITUSDT_prima_del_2025-12-23, MAVIAUSDT_prima_del_2025-03-26. Storia a pronti tagliata al buco: COCOSUSDT, SUNUSDT, VIDTUSDT. Nessuna coppia scartata per il rapporto dei prezzi.

#### Per anno (anno dello scatto per le operazioni; netto, lordo, spese e funding in quota del conto di inizio anno)


**Variante A**

| anno | netto | lordo | spese | funding pagato | scatti | entrate | saltati | durata (giorni) | vinte | vincita media | perdita media | uscite | discesa |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +11.9% | +34.8% | 1.8% | 21.0% | 126 | 103 | 23 | 5.7 | 38% | +28.7% | -14.8% | stop 101, tempo 2 | -30.3% |
| 2022 | -2.2% | -2.2% | 0.0% | 0.0% | 1 | 1 | 0 | 1.2 | 0% | - | -10.3% | stop 1 | -2.4% |
| 2023 | -2.2% | -1.8% | 0.1% | 0.3% | 6 | 6 | 0 | 5.7 | 17% | +40.6% | -12.2% | stop 6 | -3.6% |
| 2024 | -13.0% | -11.6% | 0.4% | 1.1% | 30 | 30 | 0 | 5.5 | 30% | +11.7% | -11.5% | stop 29, tempo 1 | -16.9% |

Tutte: 140 entrate, durata 5.6 giorni, vinte 35%, vincita media +25.8%, perdita media -13.8%, media netta sul nozionale +0.04%, uscite {'stop': 137, 'tempo': 3}, di cui nell'ora d'entrata 4.
Saltati per posti pieni 23, per il minimo 0; ordinati al minimo 1; regolamenti di funding mancanti 4; ore mancanti in posizione 0. Al massimo 10 posizioni, esposizione massima 1.11. Conto ai prezzi peggiori: discesa -41.9%.
Perdite peggiori (sul nozionale): FTMUSDT 2021-05-12 -28.2% (-2.8% del capitale); ONEUSDT 2021-09-16 -28.0% (-2.8% del capitale); TRBUSDT 2021-04-22 -28.0% (-2.8% del capitale); LRCUSDT 2021-05-12 -28.0% (-2.8% del capitale); XTZUSDT 2021-10-27 -28.0% (-2.8% del capitale).
Dieci giorni peggiori: 2021-01-21 -9.1%, 2021-02-14 -8.2%, 2021-02-06 -7.7%, 2021-09-20 -7.2%, 2021-05-12 -7.0%, 2021-04-07 -6.3%, 2021-01-11 -5.8%, 2021-02-15 -5.7%, 2021-04-18 -4.5%, 2024-03-05 -4.5%.

**Variante B**

| anno | netto | lordo | spese | funding pagato | scatti | entrate | saltati | durata (giorni) | vinte | vincita media | perdita media | uscite | discesa |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +64.3% | +88.8% | 2.2% | 22.2% | 126 | 109 | 17 | 5.5 | 47% | +31.0% | -16.4% | tempo 75, stop 34 | -21.4% |
| 2022 | -1.0% | -1.0% | 0.0% | 0.0% | 1 | 1 | 0 | 1.2 | 0% | - | -10.4% | stop 1 | -1.0% |
| 2023 | +1.7% | +2.0% | 0.1% | 0.3% | 6 | 6 | 0 | 5.1 | 50% | +18.0% | -12.0% | tempo 4, stop 2 | -2.3% |
| 2024 | +2.1% | +3.9% | 0.4% | 1.4% | 30 | 30 | 0 | 4.6 | 33% | +27.3% | -12.2% | tempo 16, stop 14 | -6.3% |

Tutte: 146 entrate, durata 5.3 giorni, vinte 44%, vincita media +29.8%, perdita media -15.2%, media netta sul nozionale +4.54%, uscite {'tempo': 95, 'stop': 51}, di cui nell'ora d'entrata 4.
Saltati per posti pieni 17, per il minimo 0; ordinati al minimo 0; regolamenti di funding mancanti 4; ore mancanti in posizione 0. Al massimo 10 posizioni, esposizione massima 1.13. Conto ai prezzi peggiori: discesa -22.3%.
Perdite peggiori (sul nozionale): FTMUSDT 2021-05-13 -34.9% (-3.5% del capitale); XLMUSDT 2021-01-11 -30.1% (-3.0% del capitale); ONEUSDT 2021-09-16 -29.7% (-3.0% del capitale); TRBUSDT 2021-04-22 -29.4% (-2.9% del capitale); ICXUSDT 2021-02-22 -29.3% (-2.9% del capitale).
Dieci giorni peggiori: 2021-05-12 -10.5%, 2021-01-21 -9.8%, 2021-04-07 -9.5%, 2021-04-17 -8.8%, 2021-01-11 -6.6%, 2021-10-31 -5.9%, 2021-01-07 -5.9%, 2021-02-14 -5.6%, 2021-02-06 -5.4%, 2021-09-13 -4.7%.

**Variante C**

| anno | netto | lordo | spese | funding pagato | scatti | entrate | saltati | durata (giorni) | vinte | vincita media | perdita media | uscite | discesa |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -3.0% | +16.2% | 1.8% | 17.4% | 126 | 118 | 8 | 3.5 | 5% | +161.9% | -8.2% | stop 112, tempo 6 | -48.1% |
| 2022 | -0.4% | -0.3% | 0.0% | 0.0% | 1 | 1 | 0 | 0.6 | 0% | - | -3.6% | stop 1 | -0.4% |
| 2023 | +0.2% | +0.7% | 0.1% | 0.4% | 6 | 6 | 0 | 7.1 | 17% | +57.8% | -7.0% | stop 5, tempo 1 | -3.9% |
| 2024 | -1.6% | +0.3% | 0.4% | 1.5% | 30 | 30 | 0 | 3.8 | 10% | +40.7% | -5.8% | stop 27, tempo 3 | -9.0% |

Tutte: 155 entrate, durata 3.7 giorni, vinte 6%, vincita media +115.2%, perdita media -7.7%, media netta sul nozionale +0.23%, uscite {'stop': 145, 'tempo': 10}, di cui nell'ora d'entrata 39.
Saltati per posti pieni 8, per il minimo 0; ordinati al minimo 4; regolamenti di funding mancanti 2; ore mancanti in posizione 0. Al massimo 10 posizioni, esposizione massima 1.23. Conto ai prezzi peggiori: discesa -49.2%.
Perdite peggiori (sul nozionale): LRCUSDT 2021-02-22 -24.9% (-2.5% del capitale); BLZUSDT 2021-02-22 -20.0% (-2.0% del capitale); WAVESUSDT 2021-02-23 -15.6% (-1.6% del capitale); ZECUSDT 2021-02-23 -14.6% (-1.5% del capitale); COTIUSDT 2021-09-26 -12.9% (-1.3% del capitale).
Dieci giorni peggiori: 2021-01-30 -17.9%, 2021-02-22 -12.5%, 2021-02-23 -9.8%, 2021-02-15 -8.3%, 2021-02-14 -8.0%, 2021-02-20 -7.1%, 2021-09-07 -5.7%, 2021-11-26 -5.4%, 2021-02-06 -5.3%, 2021-01-21 -4.6%.

#### Controlli scritti prima (totale, per anno)

| variante | controllo | totale | 2021 | 2022 | 2023 | 2024 | media per operazione | discesa |
|---|---|---|---|---|---|---|---|---|
| A | base | -7.0% | +11.9% | -2.2% | -2.2% | -13.0% | +0.04% | -41.9% |
| A | un'ora di ritardo | +37.1% | +36.6% | -2.2% | +7.0% | -4.1% | +2.85% | -22.7% |
| A | scarto 0,20% | -11.3% | +7.9% | -2.2% | -2.4% | -13.8% | -0.31% | -44.1% |
| A | riferimento a 90 giorni | -18.2% | +50.4% | -21.4% | -28.7% | -2.9% | -0.12% | -55.2% |
| B | base | +68.7% | +64.3% | -1.0% | +1.7% | +2.1% | +4.54% | -21.4% |
| B | un'ora di ritardo | +110.4% | +75.3% | -1.0% | +7.9% | +12.4% | +5.97% | -21.6% |
| B | scarto 0,20% | +60.4% | +57.2% | -1.1% | +1.6% | +1.5% | +4.20% | -21.5% |
| B | riferimento a 90 giorni | -11.6% | +23.8% | -35.1% | -17.5% | +33.5% | +0.09% | -65.3% |
| C | base | -4.7% | -3.0% | -0.4% | +0.2% | -1.6% | +0.23% | -48.1% |
| C | un'ora di ritardo | +84.6% | +76.7% | -0.1% | +0.5% | +4.1% | +5.08% | -33.6% |
| C | scarto 0,20% | -9.4% | -6.7% | -0.4% | +0.0% | -2.5% | -0.10% | -49.6% |
| C | riferimento a 90 giorni | -18.5% | -15.4% | -25.6% | -21.1% | +64.0% | +0.05% | -66.2% |

**Divisione per storia a pronti prima del perpetuo** (descrittiva, media netta per operazione): A: con 123 entrate +0.72%, senza 17 entrate -4.91%; B: con 129 entrate +4.59%, senza 17 entrate +4.19%; C: con 138 entrate +0.38%, senza 17 entrate -0.95%.

#### Come compagna (80% base, 20% strategia): le 9 combinazioni

| base | variante | Sharpe base | base + 20% Bitcoin | miscela | discesa base | base + Bitcoin | miscela | guadagno | 95° del caso | correlazione | a b c d e | passa |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F5 | A | 2.040 | 2.200 | 2.059 | -40.5% | -26.1% | -33.8% | +0.019 | +0.002 | -0.19 | no sì sì no sì | no |
| F5 | B | 2.040 | 2.200 | 2.078 | -40.5% | -26.1% | -32.0% | +0.038 | +0.087 | +0.06 | no sì sì no no | no |
| F5 | C | 2.040 | 2.200 | 2.083 | -40.5% | -26.1% | -32.5% | +0.043 | +0.016 | -0.21 | no sì sì no sì | no |
| F5T | A | 2.186 | 2.321 | 2.198 | -33.7% | -21.8% | -27.5% | +0.011 | +0.004 | -0.15 | no sì sì no sì | no |
| F5T | B | 2.186 | 2.321 | 2.217 | -33.7% | -21.8% | -26.4% | +0.031 | +0.071 | +0.06 | no sì sì no no | no |
| F5T | C | 2.186 | 2.321 | 2.205 | -33.7% | -21.8% | -25.3% | +0.019 | +0.016 | -0.13 | no sì sì no sì | no |
| G1 | A | 1.794 | 1.927 | 1.783 | -43.8% | -28.3% | -37.3% | -0.011 | +0.004 | -0.06 | no sì sì no no | no |
| G1 | B | 1.794 | 1.927 | 1.825 | -43.8% | -28.3% | -35.4% | +0.031 | +0.090 | +0.11 | no sì sì no no | no |
| G1 | C | 1.794 | 1.927 | 1.810 | -43.8% | -28.3% | -35.9% | +0.016 | +0.009 | -0.13 | no sì sì no sì | no |

F5T è F5 con la tendenza. Il riferimento a 90 giorni con la stessa funzione (guadagno di Sharpe, passa):

* A: F5 -0.017 no; F5T -0.027 no; G1 -0.051 no
* B: F5 +0.038 no; F5T +0.008 no; G1 -0.005 no
* C: F5 -0.001 no; F5T -0.054 no; G1 -0.054 no

### Variante migliore e sua sensibilità alle varianti vicine

B (+68,7%, t 1,10, probabilità 0,91, discesa -21,4%). Il guadagno è quasi tutto nel 2021 (+64,3%) e le cinque operazioni migliori valgono 1.037 USDT su 687 di netto totale: senza di loro è in perdita. A e C, stesse entrate con altre uscite, chiudono in perdita (-7,0% e -4,7%): il risultato dipende molto dall'uscita.

### Anomalie e possibili errori di motore o dati

* **Con un'ora di ritardo le tre varianti rendono di più** (A da -7% a +37%, B da +69% a +110%, C da -5% a +85%). Controllo fatto: nelle uscite allo stop della versione base l'apertura dell'ora dopo sta in media sopra il prezzo di stop dell'1,4% (A, 64% dei casi), 2,9% (B, 73%) e 2,3% (C, 70%): il ritardo vende dopo il rimbalzo. Il risultato dipende da come si esegue lo stop sulle candele di un'ora, non solo dal segnale.
* **Stop nell'ora d'entrata**: C ha 39 uscite nell'ora d'entrata, in 26 l'apertura era già sotto lo stop, cioè il minimo toccato può essere precedente allo scatto. È la regola prudente scritta (punto 8), applicata alla lettera; A e B ne hanno 4 ciascuna.
* L'esame conta ogni anno come somma delle settimane, la tabella sopra come conto composto: per C il 2021 è +2,6% per l'esame e -3,0% sul conto. Il verdetto non cambia.
* Funding: nel 2021 pesa per il 17-22% del conto.
* 19 colonne dell'universo senza candele orarie (579 giorni-moneta): in verifica nessuno di quei giorni superava il massimo del perpetuo, quindi per le varianti non pesa; sul riferimento non controllato.
* Buco del 2022 (P72): pannello com'è. Circa 48 monete fuori dall'universo dal 27 febbraio al 30 marzo e dal 2 aprile al 2 maggio 2022. Nessuna variante è vicina alle soglie del punto 16 (t robusto fra 2,5 e 3, o quattro criteri su cinque), quindi non si rifà.
* La discesa della compagna e lo Sharpe sono calcolati dalla funzione della 305 sulle settimane, non sui giorni.

### Varianti non previste che proporrei (non eseguite)

Nessuna.

### Domande aperte

1. Lo stop eseguito al livello dentro l'ora è la lettura giusta per una rottura, dato che con un'ora di ritardo il risultato cambia tanto? Per deciderlo servirebbero candele al minuto, in una prova nuova.

### Letture delle regole scelte nel calcolo (oltre ai 16 punti chiusi)

* Coppia a pronti: la prima che esiste (stessa sigla, poi senza prefisso).
* Filtro del punto 3: il salto oltre 3 volte è fra la chiusura prima del buco e l'apertura dopo, cercato fino al primo giorno in comune.
* Posti: quando le posizioni arrivano a 10 in qualunque momento del giorno (anche dopo le uscite delle 00:00) gli ordini del giorno si cancellano.
* Capitale: cassa più posizioni aperte all'ultima chiusura oraria; quelle aperte nella stessa ora contano al prezzo d'entrata.
* Ritardo di un'ora: ora successiva presente; giorno di riferimento per l'uscita a tempo quello dello scatto; nessuna uscita immediata se l'apertura è sotto lo stop.
* Funding: regolamento arrotondato all'ora, valore all'apertura di quell'ora; mancante = ore 00, 08, 16 in posizione senza regolamento.
* Lordo per anno a valore di mercato (netto più spese più funding), così i conti tornano per le posizioni a cavallo d'anno.
* Conto ai prezzi peggiori: posizioni aperte valutate al minimo del giorno (dall'ora d'entrata).
* Fine serie: ultimo giorno con volume sopra zero, chiusura dell'ultima ora (nessun caso nelle operazioni).
