# Prova 25 bis: «prezzi pigri», senza chi ha cambiato di più il bilancio annuale, al posto dello SPY (4 versioni)
Regole scritte il 25/12/2026 dallo scout, prima di ogni calcolo. La prova 25 (`REGOLE.md`, 40 varianti) non è mai stata calcolata: qui restano 4 versioni e le altre sono abbandonate. Nessun rendimento né segnale guardato.

## Idea, fonti e cosa si sa dopo il 2015
Chi riscrive il bilancio annuale (10-K) rispetto all'anno prima tende a nascondere cattive notizie che il mercato assorbe tardi. Perde chi non legge le differenze.
* Cohen, Malloy, Nguyen, «Lazy Prices», *Journal of Finance* 2020, dati 1995-2014 (https://www.nber.org/papers/w25084): comprate le invariate e vendute le cambiate, 30-60 punti base al mese; fino a 188 nella voce dei rischi.
* Dopo il 2015: una replica **non rivista da nessuno** su 495 società di oggi dell'S&P 500 (https://github.com/Shardul-Pandit/Lazy-Prices): testo intero nullo (-10 punti base al mese, t -1,19); rischi +31 al mese nel 2015-2026 (t 2,11) contro +7 prima; discussione della direzione di segno opposto. Ha l'errore dei sopravvissuti.
* In generale le anomalie pubblicate rendono circa il 58% in meno dopo la pubblicazione (McLean e Pontiff 2016). Non ho trovato studi rivisti che ripetano il risultato dopo il 2015.
**Dichiarazione**: la scelta della voce dei rischi come versione fissata usa la replica qui sopra, che copre il nostro periodo. Il nostro 2016-2024 non è quindi del tutto cieco per la V0.

## La forma, e perché
La coppia comprata e venduta sopra uno SPY intero chiede debito al 6,75% e non può ripagarlo (serve il 10% l'anno). La forma che non usa debito è **sostituire lo SPY con una cesta di grandi titoli che lascia fuori chi ha cambiato di più**. L'effetto atteso è piccolo: la prova è in buona parte una **misura**.

## Dati e universo
* Testi: `ricerca/dati/bilanci/pezzo_*.parquet` (`scarica_bilanci.py`): parole contate per testo intero (T) e voce dei rischi (R), con ora di accettazione. 10-K depositati 2015-2024; i 10-K/A non ci sono.
* Universo di ogni mese: i titoli dei 500 (tavola `p176_500_sviluppo`) e dei 501-1.500 (`p176_sviluppo`) di quel giorno, uscite comprese. Società: l'ultimo modulo 3/4/5 con quel simbolo depositato prima di g, non oltre 540 giorni (`prova_184/scarica.py`, `moduli()`; 80-90% delle righe). Mai l'elenco di oggi.
* Prezzi: barre giornaliere Alpaca con dividendi e frazionamenti, ordini all'asta di chiusura ufficiale (`ricerca/scarica_aste.py`). Titolo uscito: ultimo prezzo noto (difetto dichiarato: si conta il peso delle uscite).

## Segnale
Coppia: il 10-K e quello precedente della stessa società, accettato 365 ± 90 giorni prima. Somiglianza:
* coseno con peso tf-idf, idf calcolato **solo** sui 10-K accettati nei 365 giorni prima del documento nuovo;
* Jaccard fra gli insiemi di parole, tolte quelle presenti in oltre il 90% dei documenti degli stessi 365 giorni.
**Cambiatore**: la società il cui ultimo 10-K ha somiglianza sotto il 20° percentile di tutte le coppie accettate nei 365 giorni prima. Vale fino al 10-K dopo, al massimo 455 giorni. Senza coppia o senza la voce: **non** è un cambiatore (resta nella cesta).
Quando si sa: all'ultima seduta di ogni mese si usano i soli documenti accettati entro le 15:30 di New York; si scambia all'asta di chiusura di quel giorno.

## La cesta (comune alle versioni)
Peso proporzionale alla mediana del controvalore scambiato nelle 252 sedute fino al giorno prima, tetto 5% per titolo; il peso dei cambiatori si ridistribuisce. 100% del conto al posto dello SPY, nessun debito né vendite allo scoperto. Ribilancio mensile.
**Versione base** di ciascuna: la stessa cesta, stessi giorni e stesse spese, **senza escludere nessuno**.

## Versioni: 4
| Versione | Parte | Somiglianza | Universo |
|---|---|---|---|
| **V0 fissata** | rischi | coseno | 500 |
| V1 | testo intero | coseno | 500 |
| V2 | testo intero | Jaccard | 500 |
| V3 | rischi | coseno | 501-1.500 (altri titoli, conferma) |

## Misura, non si sceglie
Nei due universi, a pesi uguali: media dei non cambiatori meno media dei cambiatori, per mese e per anno, prima e dopo spese e prestito 3%, con t robusto. Si riporta anche il quinto più cambiato da solo.

## Spese
Commissione 0; tassa SEC 0,00206% sulle vendite; 0,02% per lato sulle 100 più scambiate e 0,05% sulle altre (prudente, anche se all'asta lo scarto è zero); 0,01% sullo SPY. Accanto: scarto zero.

## Controlli prima di ogni rendimento (se uno fallisce, ci si ferma e si scrive)
1. Copertura, per ogni anno 2016-2024: almeno il **70%** del peso dell'universo ha una coppia di 10-K; la voce dei rischi si trova in almeno il 70% dei documenti. Sotto il 70% sul testo dei rischi, V0 e V3 non si calcolano e **non** si sostituisce la versione fissata.
2. Estrazione a campione: 50 documenti a caso (seme 25) riscaricati, lette a mano le prime e ultime 200 lettere della voce dei rischi: almeno 45 giuste.
3. 20 ore di accettazione confrontate con la pagina della SEC; errori di scarico (`errori_*.csv`) contati.
4. Quota dei cambiatori per mese e settore, senza prezzi: se un settore fa oltre la metà dei cambiatori lo si scrive.

## Esame e lettura, scritti prima
Sviluppo dalla prima seduta utile del 2016 (dipende dai 10-K del 2015; il 2016 parziale si riporta) al **31/12/2024** (`ricerca/vault.py`).
`esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)` (`prova_001/esame.py`), e lo stesso con confronto la versione base.
La **V0** passa solo se valgono tutte:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. rende più della sua base, con la differenza positiva in almeno 6 anni su 9 e t robusto della differenza almeno 2;
3. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (`stock/README.md`): lo Sharpe sopra quello dello SPY e la serie differenza; lo stesso contro la base.
V1-V3 si riportano; non sostituiscono la V0. Esame intero (anni, t da 3) riportato accanto.
**Rimescolati**: 20 volte le somiglianze di V0 si rimescolano fra le società che hanno depositato nello stesso mese. La prova vale solo se le condizioni 1-3 passano al massimo 1 volta su 20 e la differenza vera contro la base supera il 95° percentile.

## Periodo chiuso
Una volta sola, dopo il PASS scritto di backtest-auditor, per la V0 con lo stesso codice: si scaricano allora i 10-K 2025-2026. Si legge: sopra lo SPY con discesa non peggiore e sopra la base.

## Stima e tempo (stime, non misure)
Guadagno sopra la base: +0,7 punti l'anno. Probabilità di passare tutta la lettura: **0,07**. La cesta pesata per scambi può staccarsi dallo SPY di diversi punti in un anno per ragioni che col testo non c'entrano.
Tempo: scarico già in corso; controlli 20 minuti, somiglianze 20, conto 20, rimescolati 20 (circa un'ora e mezza).

## Completamento dei dati e risposte (25/12/2026, dopo i controlli e prima di ogni rendimento)
Scritto dalla sessione principale. Il controllo 1 si è fermato: nel 2016 la coppia dei rischi copre il 68,8% del peso (chiesto 70%). Nessun rendimento è stato calcolato né visto. **Le soglie, il segnale, la cesta, le 4 versioni e l'esame non cambiano.** Cambiano solo i dati di partenza, che erano incompleti:
* si aggiungono i 10-K depositati nel **2014** (2.110 documenti, stessa estrazione, in `dati/bilanci2_2014` e `dati/bilanci_testi_2014`): senza di loro chi aveva depositato nel 2014 non aveva il documento precedente fino al 2016 inoltrato (10,4% del peso nel 2016);
* un deposito comune a più società vale per **tutte** le società che lo hanno firmato (elenco in `dati/depositi_sec/depositi.parquet`), non per una sola.
Risposte alle domande dell'esecutore:
1. Vale la lettura severa: almeno il 70% del peso con una coppia **di voci dei rischi**, in ogni anno.
2. Il 2016 conta come un anno intero nella soglia. Con i 10-K del 2014 la prima decisione utile si sposta indietro: è l'ultima seduta di gennaio 2016, o il primo mese dopo in cui le regole scritte permettono il segnale; si riporta quale.
3. Se la V0 supera il controllo si calcola tutto come scritto. Se non lo supera, la V0 è chiusa come non misurabile e si calcolano solo V1 e V2, come misura: non possono sostituirla né andare dal revisore.
I controlli 1 e 4 si rifanno sui dati completi. Il controllo 2 si completa con 10 documenti del 2014 a caso (seme 2014), almeno 9 giusti.
