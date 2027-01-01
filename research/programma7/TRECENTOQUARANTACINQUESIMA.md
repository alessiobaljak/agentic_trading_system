# Prova 345 — un ordine lontano sul pronti delle monete piccole, agganciato al contratto e coperto lì (idea 392)

Regole scritte il 1° gennaio 2027 da strategy-scout, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non apre risultati di altre.

**Nota di scrittura**: il file dell'idea (`research/scout/idee_2026-12-31_mattina.md`) è fermato dal blocco sulle prove indipendenti e non è stato letto. Queste regole partono dal titolo dell'idea e dal meccanismo; chi adotta il file confronta, se può, con la stima e la fonte di allora.

## Perché dovrebbe funzionare
Il prezzo di una moneta piccola si forma sul contratto, dove c'è più scambio. Il pronti è più sottile: chi vende in fretta a mercato (ritiro, liquidazione di un prestito, panico) lo spinge per qualche minuto sotto il contratto. Chi tiene un ordine d'acquisto fermo lontano compra quella fretta, vende subito il contratto per togliersi il rischio della moneta e aspetta che i due prezzi tornino insieme. Chi paga: chi è costretto a vendere subito sul libro sottile.
Riferimenti a memoria, non riletti oggi: Grossman e Miller, «Liquidity and market structure», 1988; Nagel, «Evaporating liquidity», 2012 (chi fornisce liquidità guadagna di più quando manca); He, Manela, Ross e von Wachter, «Fundamentals of perpetual futures», 2022 (legame fra pronti e contratto).

## Parenti (solo nomi) e domanda diversa
Prova 311 (ordine sul contratto agganciato al pronti): qui è il verso opposto, l'ordine sta sul pronti, il mercato più sottile, ed è coperto. Prove 341 e 342 (contratto gemello e contratto garantito in moneta, coperti): altro libro sottile. Prove 305 e 343 (ordini sotto il prezzo senza copertura): qui il rischio della moneta è coperto.

## Dati
Archivio pubblico `data.binance.vision`, gratuito, controllato il 1° gennaio 2027 con richieste di sola testata:
* pronti: `data/spot/monthly/klines/<MONETA>USDT/1m/` (esempio WAVESUSDT maggio 2021: 1,9 MB);
* contratti: `data/futures/um/monthly/klines/<MONETA>USDT/1m/` (stesso esempio: 1,7 MB);
* classifica del volume e funding vero: `research.src.vault.pannello_sviluppo` (nessuno scarico per la classifica: con le candele di un giorno dall'archivio lo scarico supererebbe le due ore).

**Peso**: 25 monete × 48 mesi × circa 3,6 MB = meno di **4,3 GB** di scarico (misura sul campione: circa 3,5 GB), circa 2.400 file, meno di un'ora. **Un file alla volta**: si scarica, si tengono solo le colonne che servono (pronti: minuto, apertura, massimo, minimo, chiusura, volume in USDT; contratto: minuto, apertura, massimo, minimo, chiusura) in un formato compresso, si cancella il file compresso. Se il totale scaricato supera 5 GB ci si ferma e si scrive perché.
Non è stato controllato se un altro programma ha già questi dati (il blocco ferma la ricerca fra i programmi): lo guarda il ricercatore solo fra i nomi dei programmi.
I tempi delle candele a pronti dal 2025 sono in milionesimi di secondo: si convertono. Niente dati oltre il 31 dicembre 2024.

## Universo
Ogni mese, con il mese prima: fra i contratti in USDT che hanno la stessa moneta a pronti in USDT (i contratti «1000X» si abbinano a X dividendo il prezzo per il moltiplicatore), tolte monete stabili, `BTCDOMUSDT` e `DEFIUSDT`, e con almeno 25 giorni di candele, si ordina per **volume giornaliero mediano in USDT del contratto** (pannello) e si prendono le posizioni **dalla 61 alla 85**. Sono le monete piccole ma già presenti nel 2021; 25 è il numero che tiene lo scarico sotto 5 GB e l'ordine sopra i minimi di Binance.

## Segnale, ed ora in cui è noto
Per ogni moneta e ogni minuto m, tutto noto alla chiusura del minuto m−1:
* `b` = mediana, sui 60 minuti fino a m−1 (almeno 30 presenti), di `chiusura a pronti / chiusura del contratto − 1` (lo scarto normale fra i due);
* `limite = chiusura del contratto[m−1] × (1 + b) × (1 − d)`.
L'ordine si mette o si sposta all'inizio del minuto m, come ordine che può solo aspettare: se `apertura a pronti[m] ≤ limite` in quel minuto l'ordine viene rifiutato e non conta. Se manca la candela di m−1 di uno dei due mercati, niente ordine.

## Entrata
Riempito se `minimo a pronti[m] < limite` (il prezzo deve passare oltre) e il volume a pronti del minuto è almeno 300 USDT. Prezzo: il limite. La copertura è una vendita a mercato del contratto, per la stessa quantità, all'**apertura del minuto m+1**. Se il valore della copertura è sotto il minimo di Binance non si arrotonda in su: l'operazione si salta e si conta.

## Uscita
Dal minuto m+1: ordine limite di vendita a pronti a `chiusura del contratto[k−1] × (1 + b)`, spostato ogni minuto (`b` fermo al valore dell'entrata). Riempito se `massimo a pronti[k] > livello`; il contratto si ricompra a mercato all'apertura del minuto k+1. Se dopo 60 minuti non è riempito: si chiudono i due a mercato all'apertura del minuto successivo. Moneta che sparisce dai dati: si chiude all'ultimo prezzo disponibile. Nessuno stop. Dopo la chiusura, niente nuovo ordine su quella moneta per 60 minuti.

## Quote
Conto da 1.000 USDT: 75% in USDT a pronti per gli ordini, 25% come garanzia sui contratti. Ogni ordine vale il 3% del conto (25 monete × 3% = 75%: nessun ordine senza soldi dietro). Una posizione per moneta.

## Spese
* Pronti: **0,10% per lato**, sia limite sia mercato (listino di Binance a pronti per il livello base; i costi confermati dal proprietario sono dei contratti e qui non valgono per il pronti). Scarto 0,02% sugli ordini a mercato.
* Contratto: 0,05% a mercato per lato, scarto 0,02% (0,01% su BTC, ETH, SOL), funding vero se un pagamento cade mentre la posizione è aperta.
Giro completo: circa 0,35%.

## Le versioni (tre, fisse, tutte riportate)
* **A** (la principale): d = 3% (quasi nove volte il giro completo).
* **B**: d = 2%.
* **C**: d = 5%.

## Casi contati (solo conteggi, nessun rendimento)
Campione di otto mesi (aprile e ottobre 2021-2024), stesse regole di segnale e riempimento, al massimo un caso ogni 2 ore per moneta (l'uscita non è simulata: il numero vero può essere un poco diverso). La classifica del campione usa le candele di un giorno dell'archivio.

| mese | casi d = 2% | casi d = 3% | casi d = 5% | giorni con almeno un caso (d = 3%) | massimo in un giorno (d = 3%) |
|---|---|---|---|---|---|
| 2021-04 | 325 | 115 | 32 | 23 | 29 |
| 2021-10 | 169 | 60 | 13 | 20 | 20 |
| 2022-04 | 73 | 16 | 1 | 11 | 3 |
| 2022-10 | 81 | 35 | 9 | 15 | 9 |
| 2023-04 | 71 | 29 | 8 | 7 | 19 |
| 2023-10 | 148 | 51 | 5 | 18 | 13 |
| 2024-04 | 141 | 73 | 46 | 11 | 25 |
| 2024-10 | 80 | 43 | 7 | 21 | 15 |

Moltiplicando per sei, nei quattro anni: circa 6.500 casi con d = 2%, 2.500 con d = 3%, 700 con d = 5%. I casi si ammassano in pochi giorni. Scarico misurato sul campione: 0,58 GB per 8 mesi, quindi circa 3,5 GB in tutto.

## L'esame
Sviluppo dal 1° gennaio 2021 al 31 dicembre 2024, serie giornaliera netta in percentuale del conto (ogni operazione nel giorno in cui si chiude), `controlla_serie` di `research/src/vault.py`. Verdetto `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` di `research/programma6/asticella.py`: netto positivo, ogni anno solare positivo, t robusto da 3, probabilità che non sia fortuna da 0,80, sulla sola serie di questa prova. La regola di prima accanto, non ufficiale.

## Cosa si riporta, e colonne severe (scritte ora, non ufficiali)
Per versione e per anno: netto, lordo, spese, funding, entrate, durata media, quota vinte, vincita e perdita medie, uscite a limite e a tempo, peggiori perdite, le 10 giornate migliori e quanto del netto fanno. Due conti severi:
1. riempimento solo se il minimo passa sotto il limite di almeno un altro 0,10%, e vale lo stesso per l'uscita;
2. copertura venduta al **minimo** del minuto m+1 invece che all'apertura.
Se una versione passa l'esame ma è negativa in uno dei due, si dice subito.

## Cosa la farebbe fallire
Il pronti scende insieme al contratto (si compra un crollo vero e la copertura arriva tardi); le poche discese lontane stanno tutte in pochi giorni di panico; le spese a pronti mangiano il ritorno.

## Il periodo chiuso (criterio scritto ora)
Si apre solo dopo esame passato e PASS del revisore, con lo stesso codice (stessa regola di universo, mese per mese), una volta sola sul 2025-2026. Se più versioni passano, vale quella con il t più alto nello sviluppo. Passa con conto composto positivo nel 2025, positivo nel 2026 e Sharpe annuo dei due insieme almeno 0,5. Solo allora il paper (dove serve un conto a pronti finto che oggi non esiste: da costruire).

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole come scritte, con questi punti fissati:
1. Commissioni a pronti **0,10% per lato**, a limite e a mercato: è il listino base di Binance e vale per il conto del proprietario, che non ha sconti noti. Sui contratti valgono quelle confermate da lui (0,05% a mercato, 0,02% a limite) con lo stesso scarto.
2. Confronto con la stima dell'idea (31 dicembre, letta dalla sessione): 3-15 punti l'anno se riesce, 20%; chi vende in fretta le monete ricevute gratis o appena prelevate. Il meccanismo è lo stesso.
3. Il giudizio è sul 2021-2024; un anno in perdita basta per il no. Il paper chiederebbe un conto a pronti finto, da costruire solo dopo il periodo chiuso.
4. Spazio sul disco: 17 GB liberi in tutto, in due prove; lo scarico di questa resta sotto 5 GB e ogni file compresso si cancella appena ridotto.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
Conteggio su tutti i 48 mesi, al massimo un caso ogni 2 ore per moneta: A 3.379 (2021-2024: 1.485, 538, 629, 727), B 9.246, C 897; nei dieci giorni più pieni 388, 777 e 245. Prima del punto 1.
1. **Contratto fermo**: niente ordine se nei 60 minuti fino a m−1 il prezzo del contratto non si è mai mosso. L'archivio ha candele piatte di contratti già morti (AGIX giugno e luglio 2024, SRM novembre 2022): lì la copertura non esiste. Si contano gli ordini saltati.
2. Universo: 25 giorni e volume mediano del mese prima; il file a pronti esiste nel mese prima; fuori le monete stabili (USDC, BUSD, TUSD, USDP, FDUSD, DAI, EUR, GBP, UST e la lista `trentesima.STABILI`) e i contratti che non sono monete; stesso nome tolto 1000 o 1M. Le posizioni 61-85 si contano dopo questi filtri.
3. Quote: conto fisso a 1.000 USDT, ordine da 30 USDT, quantità arrotondata in giù al passo del contratto; contratto sparito: minimo 5 USDT. Sotto il minimo l'operazione si salta e si conta, senza pausa.
4. Uscita: ordine limite semplice, riempito al livello se il massimo lo supera; a tempo, a mercato all'apertura di m+61; candela mancante: la prima dopo, altrimenti l'ultima chiusura. Ordine nuovo dal 60° minuto dopo la chiusura.
5. Funding: quello che cade dopo l'apertura di m+1 e fino alla ricompra compresa, sul valore alla chiusura precedente.
6. Esame sulle settimane dal 4 gennaio 2021 al 29 dicembre 2024; i giorni fuori vanno nella prima o nell'ultima.
7. Conti severi rifatti da capo: il primo chiede lo 0,10% in più in entrata e in uscita; il secondo vende la copertura al minimo di m+1, più lo scarto.
8. «La regola di prima accanto» non si riporta: userebbe le serie di altre prove.
9. Il file delle operazioni mette il giorno di chiusura nella prima colonna (`tests/test_vault.py` controlla le date).
