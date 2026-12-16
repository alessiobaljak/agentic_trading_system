# Prova 77: gli accordi per contanti con i simboli trovati per NOME (seguito della 70; regole scritte prima del calcolo, 16 dicembre 2026)

## Perché
La 66 ha misurato +2,4% per accordo in circa 79 giorni (2 falliti su 70), ma con 10 accordi l'anno il conto restava fermo al 98%. La 70 doveva fare lo stesso su tutti gli accordi, ma il simbolo era valido solo per il 41,2% (931 su 2.260, soglia 60%): il prefisso del documento dà il simbolo solo a chi deposita da sé. Chi perde dall'altra parte: chi vende il bersaglio sotto il prezzo dell'offerta (fondi che non vogliono aspettare mesi, regole interne che vietano titoli in cancellazione). Fonti dello studio, da ricontrollare: Mitchell e Pulvino 2001 (*Journal of Finance* 56), Baker e Savasoglu 2002 (*Journal of Financial Economics* 64), Jetley e Ji 2010 (*Financial Analysts Journal* 66). **Cercato nel registro** (66, 70, 72, accordi, contanti, nome, simbolo): solo 66 e 70. **Famiglia: accordi per contanti, contata con 66 e 70.**
Stima nostra: se i simboli bastano, 3-6 punti l'anno oltre i contanti senza leva (premio 2,4% per 79 giorni, 100-150 accordi l'anno ma solo una parte inchiodata); probabilità 0,15 (la 66 sta a Sharpe 0,01 oltre i contanti con il capitale fermo; il vantaggio vero è solo la quantità); guadagno atteso circa 0,6.

## Dato (verificato il 16 dicembre 2026, nessun rendimento)
* Moduli e nomi: `dati/p70_sec/moduli/*.json.gz` (campo `nome`) e `dati/p70_sec/eventi_simboli.csv` (2.260 eventi, colonna `nome`); nessuna richiesta nuova.
* Elenco Alpaca degli attivi e degli usciti: `dati/titoli_alpaca.csv` (10.877 righe: NASDAQ, NYSE, AMEX; 2.125 usciti) e `dati/p64_elenco.csv` (33.592 righe, anche OTC). Verificato: contengono il nome per simbolo (`CELG, Celgene Corporation Common Stock`), **ma non tutti gli usciti** (CTXS e TWTR hanno i prezzi in `dati/` e non hanno riga nell'elenco). Misura di copertura già fatta (conteggio, non rendimento): con il nome identico dopo la pulizia sotto, 644 eventi su 2.260 (28%); con la somiglianza sotto, 648 unici (29%) più 8 ambigui. **Per questo l'elenco da solo non basta e la prova unisce due strade (sotto)**; se non arriva al 60% dice «non misurabile» come la 70.
* Prezzi: come la 70 (`raw` per frazionamenti, `all` per i rendimenti; file in `dati/`, il resto con `_barre_molti`).

## Fonte dei simboli (regola meccanica, scritta ora)
Pulizia del nome (SEC e Alpaca, stessa funzione): maiuscole, ogni carattere non alfanumerico diventa spazio, tolte le parole `INC CORP CORPORATION CO COMPANY LTD LIMITED COM COMMON STOCK CLASS A B ORDINARY SHARES SHARE HOLDINGS HOLDING THE PLC DE NEW LLC LP TRUST ADS ADR DEL NV SA GROUP CAPITAL INTERNATIONAL TECHNOLOGIES` (lista fissa). Si scartano dall'elenco Alpaca le righe con `WARRANT, RIGHT, UNIT, NOTE, PREFERRED, DEPOSITARY, %` nel nome e la borsa OTC. **Somiglianza** = parole in comune diviso parole totali (insieme); si accetta il candidato con somiglianza ≥ 0,80 che è **unico** (pari merito = scartato); se il nome ha una sola parola, deve avere almeno 6 lettere.
* **Strada A** (come la 70): prefisso del documento dell'ultimo 10-K o 10-Q prima dell'evento.
* **Strada B**: simbolo dell'elenco Alpaca per nome (regola sopra). Per un simbolo «uscito» l'ultima barra con volume deve cadere fra 5 giorni di borsa prima e 60 dopo il `25-NSE` o il `15-12B/15-12G` della società (se manca il modulo, fra D e D+400); per un simbolo «attivo» ci deve essere volume dopo D+180.
* Il simbolo vale se: A e B coincidono; oppure c'è solo A (come la 70); oppure c'è solo B. **Se A e B danno simboli diversi l'evento è scartato** (contato). Poi gli stessi controlli (a)-(e) dei simboli riusati della 70 (vuoti di prezzo, 60 giorni di storia, volume del primo giorno, nessun volume oltre 30 giorni dopo il `25-NSE`, chiusura ≥ 3 $).
* **Controllo della strada B, scritto prima**: sugli eventi dove A e B esistono tutti e due, la quota in cui coincidono deve essere ≥ 90%; altrimenti la strada B è respinta e la prova dice «non misurabile» senza calcolare.
* **Copertura prima di ogni calcolo**: eventi trovati, con simbolo valido per A, per B, per tutti e due, per anno e per modulo (`SC14D9C, SC 14D9, PREM14A, DEFM14A`), e gli scartati per motivo. Sotto il **60%** degli eventi trovati: «non misurabile», nessun rendimento. Sopra, accanto ai rendimenti: per ogni anno la quota di eventi con simbolo (un anno sotto il 40% si dice).

## Evento, segnale, uscita
Uguali alla 70 (evento = primo deposito del bersaglio di `SC14D9C`, `SC 14D9`, `PREM14A` o `DEFM14A` nel 2016-2023, nessun altro evento della società negli ultimi 180 giorni di borsa; giorno `D`; prezzo inchiodato nei 5 giorni `D+1…D+5` con le stesse soglie, rapporto `raw/aggiustato` costante; decisione alla chiusura di `D+5`, ordine all'apertura di `D+6`; uscita all'ultimo giorno con prezzo e volume > 0 se il titolo esce dalla borsa (incasso senza costo di vendita, accanto con costo), altrimenti chiusura di `D+6+180`; posizioni aperte al 31/12/2024 valutate a quella chiusura).
**Il capitale è diviso davvero** (il problema della 70: il peso non deve essere sempre uguale al tetto): a ogni apertura in cui un accordo entra o esce, ogni accordo aperto pesa `min(tetto, L/n)` con `n` = accordi aperti compresi i nuovi; si trasferiscono solo le differenze; fra due eventi i pesi scorrono con i prezzi; il resto in contanti a `DTB3`; oltre `L/…` non c'è limite di numero, ma la somma dei pesi non supera `L`. **Misura prima di giudicare, per ogni variante**: quota dei giorni investiti in cui il peso è sotto il tetto, peso medio per accordo, esposizione media, `n` medio e massimo; se il peso è al tetto in più dell'80% dei giorni investiti la variante lo dice in prima riga (vuol dire che il conto è fermo come nella 66).

## Varianti (6, tutte e sole queste)
1. `L = 1`, tetto 25%, tenuta massima 180 giorni, nessuno stop.
2. `L = 1`, tetto 50% (pochi accordi pesano molto, molto rischio per accordo).
3. `L = 1`, tetto 15% (il capitale si divide già con 7 accordi).
4. `L = 2`, tetto 25% (la parte oltre 1 costa `DFF` + 1% l'anno).
5. Come la 1 con stop: chiusura sotto 0,85 volte l'ingresso → vendita all'apertura dopo.
6. **Controllo «stesso titolo»**: come la 1 senza il filtro del prezzo inchiodato (tutti gli eventi con simbolo valido comprati all'apertura di `D+6`).
Perché 6: base (1), concentrazione (2, 3), leva (4), protezione dal fallimento (5), controllo senza filtro (6). Nessuna soglia decisa dopo il calcolo.

## Costi
Commissione 0,05% per lato; scarto 0,02% per lato; accanto, senza giudicare, 0,10%. Nessun corto. Prestito della leva come sopra.

## L'esame (2016-2024, oltre i contanti)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**: Sharpe oltre i contanti, t robusto da 3, probabilità almeno 0,80 con sconto **N = 21** (6 varianti + le 6 della 66 + le 6 della 70, stessa famiglia + le famiglie vicine 20, 27 e 44, una ciascuna); accanto, senza giudicare, N = 6 e N = tutte le varianti registrate fino alla 76. Ogni anno solare positivo (conto oltre i contanti). **Due confronti, tutti e due con probabilità almeno 0,80**: la variante 6 (stessi pesi) e lo SPY tenuto, oltre i contanti. Accanto, senza giudicare: accordi per anno (meno di 3 lo dice), tenuta media, guadagno medio per accordo uscito dalla borsa, quota con perdita oltre −15%, 2018, 2020, 2021, 2022, correlazione con lo SPY, accordi nuovi rispetto alla 66, tender contro fusioni.
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`simboli.py` (le due strade, la copertura; riprende i file di `p70_sec`), `prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/copertura.md`, `risultati/eventi.csv`, test (pulizia del nome e somiglianza sui casi CTXS, TWTR, MDVN; pari merito scartato; A e B diversi scartato; peso `min(tetto, L/n)` con somma ≤ `L`; ordine all'apertura di `D+6`; nessuna informazione dopo `D+5`; simbolo riusato scartato; incasso senza costo).
