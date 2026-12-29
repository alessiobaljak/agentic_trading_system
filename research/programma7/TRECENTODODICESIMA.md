# Prova 312 — ordine in attesa dove scatta la liquidazione dei compratori a leva appena entrati (idea 344)

Regole scritte il 29 dicembre 2026 da strategy-scout, rilette e adottate dalla sessione principale **prima di ogni calcolo di rendimento**. Riscritte da zero da chi non ha visto risultati di altre prove (la prima bozza è stata scartata). La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor.
Strategia indipendente: chi la calcola non guarda i risultati di altre.

## Fonte e perché
Brunnermeier e Pedersen, «Market Liquidity and Funding Liquidity», Review of Financial Studies 22, 2009: chi perde margine è costretto a vendere, il prezzo va oltre il giusto e poi recupera.
Chi paga: i compratori a leva liquidati. Contro: il livello è una stima e la cascata può proseguire.

## Parenti (solo nomi) e domanda diversa
Prova 80, prova 112, prova 220, prova 225, idea 78, idea 151, idea 309, schede I-001 e I-016. Domanda: un ordine messo **in anticipo** al livello di liquidazione stimato delle posizioni appena aperte guadagna?

## Dati, periodo, universo
* Candele a 1 ora dei perpetui, funding vero, interesse aperto in monete (`daily/metrics`, `sum_open_interest`; valore di un'ora = ultimo dato pubblicato prima della sua fine).
* Periodo **1° gennaio 2022 - 31 dicembre 2024: tre anni, non quattro** (l'interesse aperto parte da dicembre 2021). Va dichiarato nel risultato.
* Universo di ogni giorno: le 100 monete con il volume medio in USDT più alto nei 30 giorni fino al giorno prima, rimosse comprese; fuori stablecoin, `non_monete`, `BTCDOMUSDT`, `DEFIUSDT`. Chi non ha i dati di interesse aperto è fuori, contato.

## Segnale (ogni giorno alle 00:00 UTC, sulle 24 ore appena chiuse)
* Interesse aperto in monete salito almeno del **20%** e prezzo salito almeno del **5%** (fine su fine delle 24 ore; l'ultimo dato è quello delle 23:55).
* Prezzo d'ingresso stimato `E` = media del prezzo tipico orario `(massimo + minimo + chiusura)/3`, pesata con i soli aumenti orari di interesse aperto.

## L'ordine
* Acquisto limite a `P = E × (1 − k)`, con `k` della variante. Se all'apertura il prezzo è già a `P` o sotto, non si mette.
* Dura **72 ore**. Si toglie prima (dall'ora dopo quella in cui si vede) se l'interesse aperto torna al livello di partenza delle 24 ore o sotto: quei compratori sono usciti. Un segnale nuovo sulla stessa moneta sostituisce l'ordine; nessun ordine nuovo se la moneta è già in posizione.
* Riempito se il minimo dell'ora va **sotto** `P`, al prezzo `P`.

## Uscita
* A mercato all'apertura della 24ª ora dopo quella d'entrata.
* Stop a mercato al 10% sotto l'entrata, attivo dall'ora d'entrata stessa (se il minimo di quell'ora lo tocca, si assume colpito); eseguito al livello di stop o all'apertura dell'ora se già peggio.
* Moneta senza più dati: ultimo prezzo. Il 31 dicembre 2024 si chiude tutto alla chiusura.

## Numeri scelti e perché
* **+20% di interesse aperto**: un contratto aperto su sei è nuovo, abbastanza perché attorno a quel prezzo ci sia una massa da liquidare. **+5% di prezzo**: i nuovi sono in prevalenza compratori aggressivi, oltre il rumore di un giorno.
* **k = 10% e 5%**: un decimo e un ventesimo del prezzo, cioè leva 10 e 20; la liquidazione scatta circa mezzo punto prima (margine di mantenimento), quindi l'ordine sta appena dentro la zona delle vendite forzate.
* **72 ore**: le posizioni a leva nuove cambiano in pochi giorni. **24 ore di tenuta**: il tempo perché torni chi compra, con un solo giorno di rischio. **Stop 10%**: una cascata che continua di altrettanto smentisce l'idea.
* **5% del capitale per ordine, al massimo 20 ordini e posizioni insieme**: l'esposizione non supera mai il 100% anche se si riempiono tutti insieme.
* Niente leva 5 (19%): nel campione contato i casi sono troppo pochi per giudicare.

## Varianti (due, fisse, tutte riportate)
* **A**: k = 10%. **B**: k = 5%.

## Chi entra quando sono insieme, e perdita peggiore
* Ordini in libro più posizioni aperte: al massimo 20. Se i segnali sono di più dei posti liberi, si scelgono alle 00:00 quelli con la salita di interesse aperto più alta (nota prima del riempimento). Entrano tutti gli ordini riempiti.
* Perdita peggiore prevista con 20 posizioni allo stop: circa **10% del capitale** (100% × 10%, più spese); un salto oltre lo stop può superarla, il limite teorico è il 100%.
* Da misurare: valore del conto a ogni ora con tutte le posizioni al loro minimo; minimo del conto, peggiore ora, peggiore giorno, discesa massima, massimo di posizioni insieme.

## Costi
Entrata limite 0,02%; uscita a mercato 0,05% più scarto 0,01% (BTC, ETH, SOL) o 0,02% (altre); funding vero a ogni scadenza attraversata.

## Controlli (scritti prima, non sono varianti)
1. **Ordine qualunque lontano**: stesse regole nei giorni-moneta con prezzo salito almeno del 5% ma interesse aperto salito al massimo del 5% (`E` pesato sul volume orario; l'ordine non si toglie per l'interesse aperto; scelta dei 20 per salita di prezzo). Per togliere la differenza data dal ritiro, si riporta il confronto anche con la variante senza ritiro. Se la variante non fa meglio del controllo nel netto medio per entrata, si scrive che **il ruolo della leva nuova non è dimostrato**.
2. **Coda del libro**: riempito solo se il minimo passa `P` di almeno 0,10%. Se la variante che passa l'esame qui ha netto non positivo, si dice subito e non va avanti senza il parere del revisore.
3. Descrittivo: in quante entrate l'interesse aperto scende almeno del 5% fra l'ora prima e le due ore dopo (le liquidazioni c'erano davvero?).

## Cancello prima dei rendimenti (solo conteggi)
Segnali ed entrate per anno. Sotto 30 entrate in un anno la variante è «non giudicabile»: si calcola e si riporta senza verdetto.

## Esame
2022-2024, serie giornaliera netta composta (guadagni e perdite al giorno in cui maturano), settimane dal 3 gennaio 2022 al 29 dicembre 2024, `controlla_serie`. Verdetto
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie.

## Il periodo chiuso (scritto ora)
Solo dopo esame e PASS del revisore, stesso codice, una volta sola. Variante: quella che ha passato (se due, il t più alto nello sviluppo, scritto prima di aprire).
Passa con netto positivo, Sharpe almeno la metà dello sviluppo, discesa non oltre 1,5 volte, conto mai sotto zero anche ai minimi dell'ora. Solo allora il paper.

## Cosa si consegna
`trecentododicesima.py`, `RISULTATI_TRECENTODODICESIMA.md` (per variante e anno: netto, lordo, spese, funding, t, probabilità, entrate, stop, perdite peggiori, controlli), due varianti in `research/trials/`.

## Chiuso prima del calcolo (29 dicembre 2026, dopo `verifica_trecentododicesima.md`; solo conteggi visti, nessun rendimento)
1. **Candele**: caricatore della prova (stesse fonti di quello ufficiale, più `p312ore` e il volume, tagliato al rilancio), dichiarato nel rapporto; quello ufficiale non si tocca.
2. **Buco del 26 febbraio e 1 aprile 2022**: non si colma. In quelle ore niente riempimenti né stop, all'ora dopo vale l'apertura (stop compreso, se è già peggio); senza la chiusura dell'ora 23 niente segnale il giorno dopo. Si conta.
3. **Monete quotate da meno di 30 giorni**: restano, con la media del volume sui giorni che hanno. Il loro netto si riporta a parte (l'interesse aperto di una moneta appena nata sale per forza), senza cambiare il verdetto.
4. **Segnale**: interesse aperto di un'ora = ultima riga con orario prima della sua fine, righe riordinate; inizio e fine = ora 23 di due giorni prima e ora 23 di ieri, tutte e due obbligatorie; ore mancanti in mezzo = valore precedente; pesi = le sole variazioni positive delle 24, sul prezzo tipico della loro ora; nessuna pulizia dei salti (il netto dei segnali con un'ora oltre +50% si riporta a parte); chi manca non si sostituisce; stablecoin fuori: USDC, BUSD, TUSD, FDUSD, USDP, DAI, EUR, GBP.
5. **Sostituzione**: l'ordine nuovo tiene il posto del vecchio e riparte da 72 ore; se il prezzo è già al nuovo `P` o sotto, il vecchio si toglie e non se ne mette un altro.
6. **Ritiro**: controllo a ogni ora di vita con il valore di quell'ora, effetto dall'ora dopo; un riempimento nella stessa ora vale; dato mancante = nessun ritiro.
7. **Posti, uscita, stop**: alle 00:00 prima uscite e scadenze, poi segnali. Uscita all'apertura dell'ora d'entrata + 24 (se manca, la prima successiva; altrimenti l'ultima chiusura). Stop se il minimo è al livello o sotto. Funding dei regolamenti dalla fine dell'ora d'entrata all'uscita compresa; dove mancano, zero, contati.
8. **Quota**: 5% del valore del conto alle 00:00 del giorno in cui l'ordine nasce o si sostituisce, posizioni all'ultima chiusura. Conto ai minimi = cassa più posizioni al minimo dell'ora (chi esce, al suo prezzo d'uscita). Serie giornaliera alla chiusura dell'ora 23. Un conto per ogni variante e per ogni controllo.
9. **Controllo 1**: `E` pesato sul volume in monete; 20 posti scelti per salita di prezzo, conto suo; serve comunque l'interesse aperto (cali compresi); confronto del netto medio per entrata in percentuale della posizione, tre anni insieme e per anno, contro la variante con e senza ritiro. Solo il controllo perde segnali per il tetto: si riporta anche il controllo **senza tetto** (tutte le entrate, solo netto medio per entrata), così il confronto è alla pari.
10. **Controllo 3**: interesse aperto a fine dell'ora d'entrata + 2 contro la fine dell'ora d'entrata − 1, calo di almeno 5%.
11. **Settimane**: 156, dal 3 gennaio 2022 al 29 dicembre 2024; 1-2 gennaio 2022 e 30-31 dicembre 2024 fuori dalla serie dell'esame, riportati a parte.
12. **Esame**: si salva e si stampa solo la parte `in_vigore` della candidata; i numeri che leggono serie di altre prove non si guardano.
13. **Ora del dato**: vale l'ultimo dato delle 23:55. Si riporta anche il netto con l'ultimo dato alle 23:50, come misura della fragilità, senza cambiare il verdetto.
