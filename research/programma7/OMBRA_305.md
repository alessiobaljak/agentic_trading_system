# L'ombra della prova 305: ordini d'acquisto in attesa, in avanti dal 28 dicembre 2026

**Chiusa il 29 dicembre 2026**: sul 2025-2026 OA-B non passa e OA-C ha il conto sotto zero il 10 ottobre 2025; il proprietario le ha tolte dal paper («se ordini sotto non hanno passato toglile»). L'ombra non si aggiorna più: nessun acquisto misurato.

Scritte dalla sessione principale il 27 dicembre 2026, **prima del primo giorno misurato**. OA-B (8 scarti, 4 ore) e OA-C (5 scarti, 24 ore) hanno passato l'esame e la revisione (`RISULTATI_TRECENTOCINQUESIMA.md`, `audits/reports/2026-12-27-PROVA_305.md`). Il periodo
chiuso (2025-2026) è già stato visto dalle idee parenti e **non si apre**: l'unica conferma è in avanti.

## Che cosa è
Un conto a tavolino per variante, 10.000 USDT di carta dal lunedì 28 dicembre 2026 alle 00:00 UTC. Nessun ordine, nessun soldo, il bot non cambia. Candele a 1 minuto pubbliche dell'archivio di Binance per le 100 monete di F5 della settimana.

## Regole (quelle della prova, con l'esecuzione più severa chiesta dal revisore)
* Livello dell'ora t: `chiusura(t-1) * exp(-k * sigma)`, sigma = scarto tipo dei rendimenti orari delle 720 ore fino a t-1 (almeno 500). Ordine del 2% del conto, valido per l'ora t.
* **Ritardo di 1 minuto**: l'ordine è nel libro dal minuto 1 dell'ora. Se in quel momento il prezzo è già sotto il livello, si compra a mercato all'apertura del minuto 1 (0,05% più scarto).
* **Eseguito** se il minimo di un minuto è sotto il livello di almeno lo 0,1%; prezzo = il livello; 0,02%. **Uscita** a mercato alla chiusura del minuto che cade H ore dopo l'esecuzione (0,05% più scarto: 0,01% BTC, ETH e SOL, 0,02% le altre). Ordine nuovo sulla stessa moneta dall'ora t+H+1.
* Funding: a ogni regolamento (00, 08 e 16 UTC) attraversato, un terzo del funding di quel giorno (approssimazione dichiarata; il funding a 4 ore è contato come a 8).
* Il conto si aggiorna a ogni uscita; la discesa si misura **minuto per minuto** con le posizioni aperte.
* Un giorno D si misura quando ci sono i file di D e di D+1 (circa tre giorni di ritardo). I giorni misurati non si ricalcolano; un ritocco alle regole vuol dire un'ombra nuova.

## Che cosa si guarda
1. Eseguiti, netto a operazione, conto, discesa al minuto, contro F5 del paper negli stessi giorni.
2. Quanti eseguiti resterebbero con un passaggio di 0,5% e di 1%.
3. Le ore con più di 20 eseguiti insieme: sul passato sono circa 16 l'anno e fanno quasi tutto il guadagno. **Senza un crollo l'ombra non dice quasi niente**: non è una conferma e non è una smentita.

Nessuna attesa fissa e nessun verdetto automatico: i numeri vanno nel riepilogo del lunedì. L'ombra non misura ciò che solo ordini veri possono dire (ordini accettati a −10% e −20%, secondi per rinnovarne 100, rifiuti nelle ore di crollo, margine tenuto dagli ordini): il passo dopo è il conto
paper che si comporta come il demo (borsa finta, 27 dicembre 2026: il proprietario non vuole altri conti demo).

## Da sapere
* Il limite in basso del filtro dei prezzi di Binance vale solo per le vendite (documentazione ufficiale dei future, «Common Definition»: acquisti fino a prezzo mark × limite in alto, vendite da prezzo mark × limite in basso): il punto 3 della revisione è chiuso sulla carta, da vedere sul demo.
* Con un conto da 1.000 USDT l'ordine del 2% (20 USDT) resta sotto il minimo di Binance per sei monete: Bitcoin, Ethereum, Bitcoin Cash, Litecoin, Ethereum Classic e Chainlink (minimo 50 o 20 USDT; revisione del 27 dicembre): nel 2021-2024 facevano circa il 5% del guadagno.
* Oltre a quest'ombra a tavolino (minuti dell'archivio, 10.000 USDT) la strategia ha due conti paper nel bot (`bot/portafoglio/paper_rete.py`, 1.000 USDT, borsa finta con i prezzi del mercato vero).
* Accanto a F5 all'80/20 servono almeno 1.250 USDT (ordini da 5 USDT). Lo stop del conto a −35% taglia questa strategia nei crolli che poi recupera (B da +677% a +258% sul 2021-2024): se si usa, lo stop va deciso a parte.
