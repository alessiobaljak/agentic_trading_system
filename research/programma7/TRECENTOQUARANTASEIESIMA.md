# Prova 346 — un ordine lontano sulle coppie a pronti in Bitcoin o Ether, contro il prezzo ricavato dalle due coppie in USDT (idea 393)

Regole scritte il 1° gennaio 2027 da strategy-scout, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non apre risultati di altre.

**Nota di scrittura**: il file dell'idea (`research/scout/idee_2026-12-31_mattina.md`) è fermato dal blocco sulle prove indipendenti e non è stato letto. Queste regole partono dal titolo dell'idea e dal meccanismo; chi adotta il file confronta, se può, con la stima e la fonte di allora.

## Perché dovrebbe funzionare
La stessa moneta si scambia contro USDT (dove c'è quasi tutto il volume) e contro Bitcoin o Ether (libro sottile). Il prezzo giusto della coppia sottile si ricava dividendo i due prezzi in USDT. Chi vende a mercato sulla coppia sottile la spinge per qualche minuto sotto quel valore: un ordine d'acquisto fermo lontano compra lì e rivende subito in USDT. Chi paga: chi ha fretta e usa il libro sbagliato. Il rischio di direzione dura pochi secondi, fino a un minuto.
Riferimenti a memoria, non riletti oggi: Makarov e Schoar, «Trading and arbitrage in cryptocurrency markets», 2020 (gli scarti fra coppie restano anche per minuti); Grossman e Miller, 1988; Nagel, 2012.

## Parenti (solo nomi) e domanda diversa
Prova 40 (coppie di monete che si allontanano): lì due monete diverse per giorni, qui la stessa moneta su due libri per un minuto. Prove 311, 341, 342 e 345 (ordini lontani agganciati a un altro mercato della stessa moneta): qui l'altro mercato è la coppia in USDT e non serve il contratto della moneta. Prova 332 (monete nelle coppie in Bitcoin, a settimana): stessi mercati, domanda senza legame.

## Dati
Archivio pubblico `data.binance.vision`, gratuito, controllato il 1° gennaio 2027 con richieste di sola testata: `data/spot/monthly/klines/<COPPIA>/1m/` per `<A>BTC`, `<A>ETH`, `<A>USDT`, `BTCUSDT`, `ETHUSDT` (esempi: WAVESBTC maggio 2021 1,4 MB, WAVESUSDT 1,9 MB, LINKETH maggio 2024 0,7 MB, BTCUSDT 2,4 MB). Classifica: candele di un giorno dei soli dicembre 2020-2023 (circa 2.300 file piccoli). Funding dei contratti BTCUSDT ed ETHUSDT.

**Peso**: 30 coppie × 48 mesi × circa 2,9 MB, più Bitcoin ed Ether, circa **4,4 GB** di scarico (misura sul campione, sotto: circa 4 GB), circa un'ora. **Un file alla volta**: si tengono solo minuto, apertura, massimo, minimo, chiusura, volume in valuta di quotazione, in formato compresso, e si cancella il file compresso. Sopra i 5 GB ci si ferma e si scrive perché.
Non è stato controllato se un altro programma ha già questi dati (il blocco ferma la ricerca fra i programmi): lo guarda il ricercatore solo fra i nomi dei programmi.
Tempi a pronti dal 2025 in milionesimi di secondo: si convertono. Niente dati oltre il 31 dicembre 2024.

## Universo
Una volta l'anno, con il **dicembre dell'anno prima** (le classifiche di ogni mese chiederebbero decine di migliaia di file, oltre le due ore): tutte le coppie `<A>BTC` e `<A>ETH` che hanno anche `<A>USDT` (le monete tolte dal listino restano nell'archivio e contano), tolte monete stabili, monete incartate o legate a oro e valute, e i gettoni a leva (UP, DOWN, BULL, BEAR). Servono almeno 25 giorni di candele e chiusura mediana almeno 0,000005 (sotto, un passo di prezzo vale più dello 0,2%). Si ordinano per **volume giornaliero mediano in USDT** e si prendono le posizioni **dalla 11 alla 40**: le prime dieci sono le più affollate, 30 tiene lo scarico sotto 5 GB.

## Segnale, ed ora in cui è noto
Per ogni coppia e minuto m, noto alla chiusura di m−1:
* `giusto = chiusura <A>USDT[m−1] / chiusura <Q>USDT[m−1]` (Q = BTC o ETH);
* `limite = giusto × (1 − d)`.
Ordine solo in attesa, messo o spostato all'inizio del minuto m: se `apertura della coppia[m] ≤ limite` viene rifiutato e non conta. Se manca la candela di m−1 di uno dei tre mercati, niente ordine.

## Entrata e uscita
Riempito se `minimo della coppia[m] < limite` e il volume del minuto vale almeno 300 USDT. Si paga in Q al limite e si riceve A. **Uscita subito**, all'apertura del minuto m+1, a mercato: si vende `<A>USDT` e con quegli USDT si ricompra la Q spesa (`<Q>USDT`). Il risultato è la differenza in USDT, meno le spese. Moneta senza candela dopo: si chiude alla prima disponibile. Dopo un riempimento, niente ordine su quella coppia per 60 minuti. La versione C è l'unica che aspetta (sotto).

## Quote, la scorta di Bitcoin ed Ether e la sua copertura
Conto da 1.000 USDT: 75% in scorta di Bitcoin ed Ether a pronti (per pagare gli ordini), 25% come garanzia sui contratti. La scorta è coperta vendendo i contratti BTCUSDT ed ETHUSDT per lo stesso valore. Ogni ordine vale il 2,5% del conto (30 coppie × 2,5% = 75%); la parte in Bitcoin e quella in Ether seguono il numero di coppie di quell'anno. Spostare la scorta fra le due a inizio anno paga le spese (pronti e contratto sul solo cambiamento); la copertura si apre una volta e si ritocca ogni inizio anno.
**Funding della copertura**: nella serie ufficiale si conta **solo quando si paga**; quello incassato si scrive accanto (altrimenti l'esame giudicherebbe un incasso di funding e non gli ordini). Lo scarto di ogni giorno fra pronti e contratto sulla scorta non si conta.

## Spese
Pronti **0,10% per lato** (listino di Binance per il livello base, sia limite sia mercato), scarto sugli ordini a mercato 0,01% su Bitcoin ed Ether e 0,02% sulle altre. Tre passaggi per operazione: circa 0,33%. Contratti della copertura: 0,05% a mercato, scarto 0,01%.

## Le versioni (tre, fisse, tutte riportate)
* **A** (la principale): d = 2%, uscita subito.
* **B**: d = 1% (circa tre volte le spese), uscita subito.
* **C**: d = 2%, uscita in attesa: si tiene A e si mette un ordine limite di vendita di A contro Q al valore `giusto` aggiornato ogni minuto (riempito se `massimo > livello`); dopo 60 minuti si esce a mercato come sopra. Finché A è in mano, si vende il contratto di A se esiste (0,05% più scarto, funding vero) e se sopra il minimo; se non esiste la posizione resta scoperta e si conta. Non si arrotonda in su. Per lo stesso tempo la vendita sul contratto di Q si riduce di quanto speso (ricomprata a mercato all'apertura del minuto m+1 e rivenduta all'uscita, 0,05% più scarto ogni volta), altrimenti il conto resterebbe venduto di Q.

## Casi contati (solo conteggi, nessun rendimento)
Campione di quattro mesi (aprile 2021-2024), 30 coppie (posizioni 11-40 con la classifica del **mese** prima: le regole usano il dicembre dell'anno prima, quindi le coppie vere saranno un poco diverse), al massimo un caso ogni ora per coppia.

| mese | casi d = 1% | casi d = 2% | casi d = 4% | giorni con almeno un caso (d = 2%) | massimo in un giorno (d = 2%) | coppie in Ether |
|---|---|---|---|---|---|---|
| 2021-04 | 2.383 | 310 | 47 | 30 | 53 | 2 |
| 2022-04 | 444 | 44 | 4 | 17 | 9 | 6 |
| 2023-04 | 543 | 109 | 8 | 23 | 26 | 5 |
| 2024-04 | 542 | 154 | 63 | 18 | 58 | 1 |

Moltiplicando per dodici, nei quattro anni: circa 47.000 casi con d = 1%, 7.400 con d = 2%, 1.500 con d = 4% (aprile 2021 pesa molto). La versione C usa d = 2%. Scarico misurato: 0,33 GB per 4 mesi.

## L'esame
Sviluppo dal 1° gennaio 2021 al 31 dicembre 2024, serie giornaliera netta in percentuale del conto, `controlla_serie` di `research/src/vault.py`. Verdetto `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` di `research/programma6/asticella.py`: netto positivo, ogni anno solare positivo, t robusto da 3, probabilità che non sia fortuna da 0,80, sulla sola serie di questa prova. La regola di prima accanto, non ufficiale.

## Cosa si riporta, e colonne severe (scritte ora, non ufficiali)
Per versione e per anno: netto, lordo, spese, funding (pagato e incassato separati), operazioni, quota vinte, vincita e perdita medie, peggiori perdite, le 10 giornate migliori e quanto del netto fanno, quota del netto per le coppie in Ether. Due conti severi:
1. riempimento solo se il minimo passa sotto il limite di almeno un altro 0,10%;
2. vendita in USDT al **minimo** del minuto m+1 e ricompra di Q al massimo dello stesso minuto.
Se una versione passa l'esame ma è negativa in uno dei due, si dice subito. Le candele di un minuto non dicono in che secondo è avvenuto il riempimento né quanta quantità c'era a quel prezzo: se passa, il revisore controlla un campione di riempimenti sulle operazioni singole dell'archivio (`aggTrades`, solo per quei giorni).

## Cosa la farebbe fallire
Gli scarti lontani non esistono quasi mai sulle coppie scambiate; il minimo è un solo scambio minuscolo; il prezzo ricavato è già sceso quando l'ordine scatta (si muove tutta la moneta, non solo la coppia); le spese in tre passaggi.

## Il periodo chiuso (criterio scritto ora)
Si apre solo dopo esame passato e PASS del revisore, con lo stesso codice, una volta sola sul 2025-2026. Se più versioni passano, vale quella con il t più alto nello sviluppo. Passa con conto composto positivo nel 2025, positivo nel 2026 e Sharpe annuo dei due insieme almeno 0,5. Solo allora il paper (dove serve un conto a pronti finto che oggi non esiste: da costruire).

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole come scritte, con questi punti fissati:
1. Commissioni a pronti **0,10% per lato**, a limite e a mercato: è il listino base di Binance e vale per il conto del proprietario, che non ha sconti noti. Sui contratti valgono quelle confermate da lui (0,05% a mercato, 0,02% a limite) con lo stesso scarto.
2. Confronto con la stima dell'idea (31 dicembre, letta dalla sessione): 3-15 punti l'anno se riesce, 15%; conversioni a mercato in libri sottili, spese alte. Il meccanismo è lo stesso.
3. Il giudizio è sul 2021-2024; un anno in perdita basta per il no. Il paper chiederebbe un conto a pronti finto, da costruire solo dopo il periodo chiuso.
4. Spazio sul disco: 17 GB liberi in tutto, in due prove; lo scarico di questa resta sotto 5 GB e ogni file compresso si cancella appena ridotto.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
Conteggi 2021 / 2022 / 2023 / 2024: 1% 18.579 / 8.748 / 5.316 / 4.854; 2% 2.921 / 1.445 / 965 / 930; coppie in Ether 4 / 4 / 8 / 8 su 30. Mancano 46 mesi-coppia a pronti (GXS, RNDR, XMR): lì niente ordini.
1. Classifica: volume mediano della coppia portato in USDT, 25 giorni per la coppia e per quella in USDT; esclusioni da un elenco fisso (gettoni a leva = moneta nota più UP, DOWN, BULL, BEAR).
2. Quantità: sempre 25 USDT, senza composto; cambio e soglia dei 300 USDT con la chiusura del minuto prima; il limite non si arrotonda al passo di prezzo.
3. Tempi: ordine nuovo dal 61° minuto dopo il riempimento; nessun ordine negli ultimi 61 minuti di ogni anno, così nessuna uscita tocca il 2025.
4. Uscita: il primo minuto con scambi su ciascuna coppia in USDT; se la moneta non scambia più, l'ultima chiusura.
5. Versione C, vendita in attesa dal minuto m+1 al m+60: rifiutata se apre sopra il livello, riempita se il massimo lo supera, poi a mercato al minuto m+61; i Bitcoin o Ether incassati si valutano all'apertura dopo, senza spese.
6. Versione C, contratto di Bitcoin: 25 USDT sono sotto il minimo di 50, quindi non si riduce mai (5.570 casi su 5.570): si resta come si è e si conta. Ether sì.
7. Versione C, contratto della moneta: dallo stesso archivio, anche quelli a 1000 pezzi; funding vero nei due segni; coperti 4.830 casi, sotto il minimo 120, senza contratto 1.311.
8. Scorta: l'acquisto iniziale paga le spese; quantità fissa nell'anno, riportata a 750 USDT a gennaio; nessuna chiusura finale; funding dall'archivio pubblico.
9. Garanzia: 250 USDT contro 750 venduti finiscono con un rialzo di circa il 33%. Non si simulano chiusure forzate né spostamenti; si riporta il rialzo massimo di ogni anno. Se una versione passasse, questo è il primo punto per il revisore.
10. Esame sulle settimane intere dal 4 gennaio 2021 al 29 dicembre 2024, risultato nel giorno d'uscita; i giorni ai bordi solo nel rapporto.
11. Conti severi: il primo tocca solo l'entrata (il prezzo resta il limite), il secondo solo le uscite a mercato.
12. «La regola di prima accanto» non si riporta: userebbe le serie di altre prove.
13. Il file delle operazioni mette il giorno d'uscita nella prima colonna (`tests/test_vault.py` controlla le date).
