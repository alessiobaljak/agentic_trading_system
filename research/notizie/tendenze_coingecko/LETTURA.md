# Prova 255, la lettura: prime entrate nella lista di tendenza di CoinGecko

Generato il 2027-01-02 04:30 UTC da `research/notizie/tendenza_coingecko_lettura.py`. Regole: `research/programma7/DUECENTOCINQUANTACINQUESIMA.md`. Dato: `research/notizie/archivio/tendenze.csv`.

* Giri letti: 423, dal 2026-10-31 16:23 al 2027-01-02 04:21 UTC.
* Prime entrate in tutto il dato (solo conteggio, nessun prezzo): 462. Con l'ora vera prima del 18 dicembre 2026: 354 (periodo non guardato: non si usano per nessun rendimento).
* **Eventi validi dal 2026-12-18: 108** (abbinati a un perpetuo: 71, scartati: 37, di cui ambigui: 0).
* Prime entrate non ancora nel commit (senza ora vera, non contate): 0.
* Fonte dell'ora del commit: storia vera del repository (gh api).

## Eventi dal 18 dicembre, per giorno (ora vera)

| giorno | eventi | abbinati | scartati |
|---|---|---|---|
| 2026-12-18 | 11 | 6 | 5 |
| 2026-12-19 | 9 | 7 | 2 |
| 2026-12-20 | 6 | 5 | 1 |
| 2026-12-21 | 4 | 3 | 1 |
| 2026-12-22 | 9 | 6 | 3 |
| 2026-12-23 | 7 | 4 | 3 |
| 2026-12-24 | 7 | 7 | 0 |
| 2026-12-25 | 7 | 2 | 5 |
| 2026-12-26 | 8 | 6 | 2 |
| 2026-12-27 | 5 | 4 | 1 |
| 2026-12-28 | 6 | 4 | 2 |
| 2026-12-29 | 8 | 5 | 3 |
| 2026-12-30 | 3 | 2 | 1 |
| 2026-12-31 | 8 | 5 | 3 |
| 2027-01-01 | 9 | 5 | 4 |
| 2027-01-02 | 1 | 0 | 1 |

## Righe scritte in questo giro

* 2027-01-01: 6 nuove
* 2027-01-02: 1 nuove

## Come ho letto le regole (scelte da controllare)

* Le ore scritte in tendenze.csv sono UTC (il commit di un giro arriva 2-3 minuti dopo l'ora scritta, ed è in UTC).
* Ora vera = il più tardi fra l'ora scritta e il primo commit di `tendenze.csv` con ora uguale o dopo quella scritta (le righe si aggiungono in coda, quindi quello è il primo commit che può portare la riga). Si prende la storia vera con `gh api` perché la copia locale di git è troncata.
* Il «giorno» di un evento e il confine del 18 dicembre sono quelli dell'ora vera (UTC). Giri scritti più di 12 ore prima del 18 dicembre non si guardano nemmeno per l'ora del commit.
* Una moneta è la stessa se ha lo stesso id di CoinGecko (non la sigla). «Non comparsa nei 7 giorni prima»: nessun giro con quell'id negli ultimi 7 giorni (168 ore) prima dell'ora scritta del giro; vale anche per i giri del periodo non guardato (servono come memoria).
* Elenco dei nomi: quello del mese dell'ora vera; se manca, l'ultimo mese precedente. Sigla unica nell'elenco (più perpetui con la stessa sigla = ambigua), poi prima parola del nome uguale senza maiuscole (nome diverso = ambigua, scartata, scritta nel foglio).
* Esclusioni (punto 3): elenco fisso di sigle (Bitcoin, Ether, stablecoin, monete avvolte) più gli id che contengono «wrapped», «bridged», «stablecoin».
* Il filtro sul volume (5 milioni nelle 24 ore prima) e «perpetuo attivo» NON sono nel foglio: servono le candele del giorno, che Binance pubblica il giorno dopo, quindi il foglio (che va scritto prima di ogni prezzo) dice «abbinata» e il volume lo applica la misura con la stessa regola. Il foglio, per ogni giorno, sta in `research/notizie/tendenze_coingecko/AAAA-MM-GG.md` (le regole dicevano `research/notizie/tendenza/`: ho usato la cartella del compito).
