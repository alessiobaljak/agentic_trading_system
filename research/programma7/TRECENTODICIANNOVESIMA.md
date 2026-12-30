# Prova 319 — l'ordine d'acquisto a scatto sul massimo di sempre (idea 356)

Regole scritte il 30 dicembre 2026 da strategy-scout, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor.
Strategia indipendente: chi la calcola non guarda i risultati di altre (le serie delle basi servono solo alla funzione della compagna).
È una strategia **dei rialzi**, con un ordine **messo in anticipo**.

## Perché
* **Chi paga**: (a) chi ha venduto allo scoperto e mette lo stop subito sopra il massimo, e deve ricomprare quando il prezzo ci arriva; (b) chi ha comprato e vende «perché è al
  massimo», lasciando la moneta a un prezzo che poi sale (effetto dell'ancora: George e Hwang, Journal of Finance 2004, sul massimo di un anno nelle azioni; per le monete Jia e
  altri, Journal of Banking & Finance 182, 2026, letti solo nel riassunto).
* **Perché proprio il massimo di sempre**: sopra, su quella borsa, nessuno è in perdita e aspetta di tornare in pari per vendere. Sopra un massimo qualunque, sotto il massimo di
  sempre, quei venditori ci sono ancora. Lo dice il riferimento a 90 giorni (controllo 3).
* **Chi può avere ragione contro di noi**: il massimo di sempre arriva insieme a funding alto e a compratori a leva; le false rotture sono frequenti.

## Parenti (solo nomi) e domanda diversa
Prove 34, 184, 207, scheda I-011. Domanda nuova: **comprare quando il prezzo tocca il massimo di sempre rende perché sopra non c'è chi vende per tornare in pari?**

## Dati, periodo, universo
* Sviluppo **1° gennaio 2021 - 31 dicembre 2024**. Nessun dato dal 2025 si scarica né si legge.
* `research/src/vault.py`: `pannello_sviluppo()`, `ore_sviluppo(simbolo)` (candele a un'ora). Regolamenti: `research.programma6.seconda._regolamenti(base, api=False)`.
* Universo del giorno `t`: le **100 monete** con il volume mediano in USDT più alto nei 30 giorni fino a `t-1` (tutti e 30 con volume sopra zero). Escluse `BTCDOMUSDT`, `DEFIUSDT`,
  le monete stabili (USDC, BUSD, TUSD, FDUSD, USDP) e ciò che il pannello toglie già. Rilanci con `seconda.simbolo_base`. Le monete tolte dal listino restano.

## Il massimo di sempre
* È il massimo **su Binance**: candele giornaliere a pronti della coppia in USDT (`data-api.binance.vision/api/v3/klines`, `interval=1d`, `endTime` 31 dicembre 2024; i dati
  cominciano nell'agosto 2017) per i giorni **prima** del primo giorno del perpetuo; dal primo giorno del perpetuo solo i massimi del perpetuo. Per `1000...` e `1000000...` il
  prezzo a pronti si moltiplica per 1000 o 1000000. I file li scarica il codice della prova in `research/data/p319`.
* Colonne `_prima_del_` e simboli rilanciati: la sigla a pronti può essere un'altra moneta, quindi solo la storia della colonna.
* Senza coppia a pronti (o quotata dopo il perpetuo): solo la storia del perpetuo. Serve in tutto **almeno 180 giorni di storia** prima del giorno `t`, altrimenti niente ordine.
* Limiti dichiarati: non ci sono i prezzi di altre borse né quelli delle coppie in Bitcoin, quindi per alcune monete vecchie il vero massimo può essere più alto.

## L'ordine
* Alle 00:00 UTC del giorno `t`, con soli giorni chiusi: `P` = il massimo di sempre fino a `t-1`. L'ordine è attivo se quel massimo è **vecchio di almeno 30 giorni** (altrimenti ogni
  giorno di una salita sarebbe una rottura nuova), la moneta è nell'universo, non è già in posizione e non ha avuto uno scatto nei 30 giorni prima.
* Ordine a scatto a mercato: scatta nella prima ora di `t` in cui il massimo dell'ora è **sopra** `P`. Prezzo d'entrata = il più alto fra `P` e l'apertura dell'ora, più lo scarto.
* L'ordine vale un giorno; il giorno dopo si ricalcola (se non è scattato, `P` è lo stesso).
* Scatto saltato perché i posti sono pieni: vale comunque come scatto (30 giorni di attesa), contato.

## Tre varianti
`s` = deviazione standard dei rendimenti logaritmici giornalieri di chiusura dei 30 giorni prima dell'entrata, fissa per tutta la posizione.

| | Uscita | Tempo massimo | Perché |
|---|---|---|---|
| A | discesa dal massimo raggiunto: stop = il più alto fra `entrata×(1-3s)` e `massimo raggiunto×(1-3s)`; il massimo si aggiorna alle 00:00 con le ore chiuse | 30 giorni | si lascia correre la salita; tre giorni normali di margine |
| B | stop fisso a `entrata×(1-3s)` | 7 giorni | dice se la spinta (gli stop di chi è venduto) dura poco |
| C | stop fisso a `P×(1-s)`, di nuovo sotto il livello rotto | 30 giorni | se sopra non vende nessuno, il prezzo non deve tornare sotto: se torna la rottura è fallita |

* **Stop a mercato**: se il minimo dell'ora raggiunge lo stop, uscita al più basso fra stop e apertura dell'ora, meno lo scarto. Nell'ora d'entrata vale lo stop (prudente: nell'ora
  non si conosce l'ordine dei prezzi), al livello dello stop.
* **A tempo**: all'apertura delle 00:00 UTC del 7° (B) o 30° (A, C) giorno dopo quello d'entrata.
* Il 31 dicembre 2024 si chiude tutto alla chiusura. Serie finita: ultima chiusura, con spese. Ora mancante: nessuno scatto, l'uscita va alla prima ora presente.

## Quota, posti, costi (conto da 1.000 USDT)
* **10% del capitale del momento** per moneta, **al massimo 10 posizioni**: esposizione mai sopra 1 volta. Se il 10% è sotto il minimo di Binance (BTC 100, ETH 20, altre 5 USDT) si
  ordina il minimo, purché non superi il 20% del capitale; altrimenti si salta, contato.
* A mercato 0,05% più scarto 0,01% su BTC, ETH e SOL, 0,02% sulle altre, in entrata e in uscita. **Funding vero** per ogni regolamento attraversato (ai massimi è spesso alto).
* **Tutti gli ordini scattano lo stesso giorno**: si riempiono in ordine di ora; nella stessa ora prima il volume mediano più alto; finiti i 10 posti gli altri ordini si
  cancellano. Il massimo contato di scatti in un giorno è 6, ma le posizioni si sommano in 30 giorni.
* **Il mercato crolla**: gli ordini sono sopra il prezzo e non scattano. Le posizioni aperte escono allo stop: nel caso peggiore 10 posizioni al 10% che perdono `3s` insieme (con
  `s` del 8% circa il 24% del conto), di più se il prezzo salta lo stop. Si riportano i 10 giorni peggiori e il conto ai prezzi peggiori.

## Controlli scritti prima
1. **Una barra di ritardo**: entrata all'apertura dell'ora dopo quella dello scatto; stop e uscite a tempo un'ora dopo. Per le tre.
2. **Scarto severo**: 0,20% in entrata e sullo stop (una rottura si riempie peggio). Per le tre.
3. **Riferimento a 90 giorni** (non è una variante, non entra nell'esame): stesse regole e uscite, con `P` = massimo degli ultimi 90 giorni, vecchio di almeno 30 giorni e **non oltre
   il 90% del massimo di sempre**. Se rende quanto o più, il guadagno non viene dal motivo dichiarato.
4. Divisione per monete con e senza storia a pronti prima del perpetuo (descrittiva).
5. Cancello: conteggi uguali a quelli sotto (scarto ammesso 1% o 1 caso, spiegato).

## Casi contati con le regole finali (scatti, prima del limite dei posti; nessun rendimento)
| anno | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| scatti | 124 | 1 | 6 | 29 |
| di cui con storia a pronti prima del perpetuo | 124 | 0 | 4 | 15 |
| settimane con almeno uno scatto | 33 | 1 | 5 | 18 |
| riferimento a 90 giorni | 114 | 50 | 155 | 123 |

88 monete diverse, 116 giorni con scatti, al massimo 6 nello stesso giorno.

## Esame da sola
Serie giornaliera netta del conto, `controlla_serie`; settimane dal 4 gennaio 2021 al 29 dicembre 2024, **le settimane senza operazioni valgono zero**. Verdetto
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`. Si riporta per le tre. **Detto prima**: con un solo scatto nel 2022 non può avere ogni anno positivo, quindi da
sola non passa (salvo che quell'unico caso sia in guadagno e bastino il resto dei criteri: si applica l'esame com'è).

## Esame come compagna (la domanda vera)
Regola del proprietario del 15 dicembre 2026, ammessa da `research/VAULT.md`. Per ogni variante e per le basi **F5, F5 con la tendenza e G1** (le serie salvate, lette come in
`trecentodiciottesima.py`: `risultati_duecentocinquantasettesima/base_F5.csv.gz` e `base_G1.csv.gz`, `risultati_duecentottantanovesima/confronto_T1s_F5.csv.gz`; stesse 208 settimane): `research.programma7.trecentocinquesima.compagna(c, b, q)` senza modifiche, con `q` il Bitcoin. La miscela è **80% base e 20% strategia ogni
lunedì**; passa se: (a) lo Sharpe sale di almeno 0,10; (b) la discesa più grande non peggiora; (c) non aumentano gli anni negativi; (d) batte la base + 20% Bitcoin in Sharpe e
discesa; (e) il guadagno di Sharpe supera il 95° percentile delle serie rimescolate. Si riportano tutte le 9 combinazioni. Una variante vale per una base solo se passa tutti e
cinque; il riferimento a 90 giorni si riporta con la stessa funzione, a fianco.

## Il periodo chiuso (scritto ora)
Si apre solo se una variante passa (da sola o come compagna) e il revisore dà PASS, con lo stesso codice. Variante e base: se più di una passa, quella con il guadagno di Sharpe più
alto nello sviluppo, scritta prima di aprire. Sul 2025-2026:
* passata da sola: netto positivo nel 2025 e nel 2026 e Sharpe annuo dei due insieme almeno 0,5;
* passata come compagna: netto della miscela positivo, e la miscela batte in Sharpe sia la base da sola sia la base + 20% Bitcoin, con discesa non peggiore della base.
Solo allora il paper.

## Cosa si consegna
`trecentodiciannovesima.py`, `RISULTATI_TRECENTODICIANNOVESIMA.md` (per variante e per anno: netto, lordo, spese, funding, entrate, scatti saltati, durata media, quota vinte,
vincita e perdita medie, uscite per tipo, perdite peggiori, discesa più grande, i controlli, le 9 combinazioni), le tre varianti in `research/trials/`.

## Cosa non si guarda
Risultati di altre prove, registro (tranne i nomi), diario, leve, misure in avanti; niente dal 2025. Le soglie (180, 30, 3s, 10%) non si ritoccano dopo aver visto i numeri.

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste.

1. **Scarico delle candele a pronti**: lo fa la sessione principale con `trecentodiciannovesima_scarico.py` (il ricercatore non scarica dati); dati pubblici in `research/data/p319`, fine fissata al 31 dicembre 2024 23:59:59. Coppia inesistente: solo perpetuo. Impronta dei file nei risultati.
2. **Sigle a pronti**: prima la stessa sigla (fattore 1), poi senza prefisso per 1000 o 1000000 (`1M` = 1000000). Nessun altro cambio di nome.
3. **Moneta o scala diversa**: i pronti valgono solo se nei primi 7 giorni in comune il rapporto mediano delle chiusure sta fra 0,9 e 1,1 (senza giorni in comune: scartati); storia tagliata prima di un buco con un salto oltre 3 volte. **Il cancello si fa senza questo filtro** (lettura letterale, per riprodurre i conteggi); **il calcolo
   si fa con il filtro**; si riportano i due conteggi.
4. **Primo giorno del perpetuo**: la prima candela della colonna nel pannello; da quel giorno i pronti si ignorano. Rilanci fino al 2024: solo la storia della colonna. Rilanci **dal 2025** (CTK, CVC, CVX, SLP, LIT, MAVIA, PUMP, AIA): nel 2021-2024 non erano ancora avvenuti, quindi nel calcolo si trattano come monete normali (pronti ammessi se
   passano il punto 3), così un fatto futuro non cambia il massimo; nel cancello restano alla lettera. Si elencano a parte.
5. **180 giorni** = almeno 180 candele fino a `t-1` (pronti più perpetuo). **Vecchio di 30** = l'ultimo giorno con massimo pari o sopra `P` non è dopo `t-30`. **Attesa** = nessuno scatto in `t-30..t-1`. «Sopra `P`» è stretto. Riferimento: `P` = massimo di `t-90..t-1`, stessa età, `P` non oltre 0,9 volte il massimo di sempre, attese e posti suoi, stesse tre uscite.
6. `s`: 30 rendimenti fino a `t-1`, deviazione campionaria; se mancano chiusure, quelli che ci sono (almeno 20). Universo alla lettera dal pannello.
7. **Ordine nell'ora**: alle 00:00 si aggiorna lo stop di A; uscite a tempo e uscite sotto lo stop all'apertura (liberano il posto); poi gli scatti. Uno stop dentro l'ora libera il posto dall'ora dopo. Con 10 posti pieni gli ordini del giorno si cancellano; uno scatto dopo conta solo per l'attesa. Vale anche per chi è saltato per il minimo.
8. **A**: il massimo raggiunto parte dal prezzo d'entrata con lo scarto e include l'ora d'entrata. Stop toccato = minimo pari o sotto lo stop, anche nell'ora d'entrata, al livello.
9. **Capitale del momento**: conto valutato alla chiusura dell'ora prima, posizioni aperte comprese. Quota = il maggiore fra il 10% e il minimo di Binance, se il minimo non supera il 20%. L'esposizione massima si riporta.
10. **Funding**: solo archivio, regolamenti dopo l'ora d'entrata e fino all'uscita, sul valore a quell'ora; i mancanti si contano.
11. **Un'ora di ritardo**: entrata all'apertura dell'ora dopo, più scarto; stop eseguito all'apertura dell'ora dopo il tocco; uscita a tempo alle 01:00. **Scarto severo**: 0,20% al posto di quello normale, in entrata e sugli stop.
12. **Serie finita**: ultimo giorno con volume sopra zero, uscita all'ultima chiusura oraria. Le ore mancanti si contano.
13. **Settimane**: conto continuo dal 1° gennaio 2021 valutato a fine giorno; 208 settimane dal 4 gennaio 2021 al 29 dicembre 2024; le operazioni fuori restano nel conto e non nella serie.
14. **Esame** con `base=({}, [])`. **Riferimento**: media per operazione e composto, senza verdetto.
15. **Cancello** prima di ogni rendimento: ogni casella entro il maggiore fra 1 caso e l'1%; fuori, ci si ferma.
16. **Buco del 2022** (backlog P72): si calcola con il pannello com'è e si dichiara; se una variante passa o sfiora (t robusto fra 2,5 e 3 da sola, o quattro criteri su cinque come compagna), si rifà a giorni pieni prima della revisione.
