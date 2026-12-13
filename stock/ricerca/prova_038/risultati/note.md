## Anomalie e possibili errori di motore o dati
* **Nessun errore di motore o dati trovato** nel codice della skill né nelle regole. Cose da sapere:
* Mezze giornate: il riconoscimento copiato dalla prova 37 (volume dalle 13:00) non scattava sul mio insieme di titoli (rapporto 0,53 il 25/11/2016, per i minuti dell'asta di chiusura alle 13:00-13:04); l'ho corretto nel mio codice (si contano i minuti dal 13:05) e ora trova 18 giorni, gli stessi 18 della prova 37 (controllato solo la lista delle date). Non ho toccato i file della 37.
* Stop molto vicini: lo stop = metà dell'intervallo dei primi 15 minuti dà un rischio mediano di 0,34-0,36% del prezzo per `breakout_20d` e `reclaim_ma20` (0,52% bandiera, 0,75-0,80% ipervenduto): il costo (0,04% di scarto più tasse) vale 13-19% del rischio per i livelli e 6% per l'ipervenduto. È la conseguenza delle regole, non un errore. Il rischio da 50 $ non è mai il limite: la quantità la limitano la posizione massima (3.750 $) e i contanti (la seconda e la terza operazione aperte insieme ricevono i contanti rimasti, mediana 800 $ circa per i livelli).
* Il filtro del volume (1.000.000 azioni) toglie 9-14% dei titoli-giorno; calcolato su volumi e prezzi aggiustati di Alpaca (VERIFICA, riga 3).
* Un solo schema (`oversold`, `oversold_bounce`) usa l'entrata ORB; gli altri tre entrano anche dalla barra 09:40-09:45 (mediana: la barra 09:40). Molte entrate dei livelli sono quindi subito dopo l'apertura, con l'intervallo d'apertura appena chiuso.
* Nessun titolo-giorno senza minuti (`senza minuti` = 0): tutti i minuti dei titoli segnalati sono stati trovati o scaricati.
* Periodo: la prima scansione valida è a metà marzo 2016 (servono 30 barre nei 3 mesi); la serie parte dal 1° febbraio 2016 con giorni a zero fino ad allora.

## Varianti non previste che proporrei (non eseguite)
* Livello di `breakout_20d` = le 20 chiusure prima di t (lettura dello scanner, già rotte ieri) invece della chiusura di ieri.
* Stop più largo (per esempio il fondo dell'intervallo d'apertura, `--stop or-low`, o una percentuale) per ridurre il peso dei costi sul rischio.
* Un'operazione sola al giorno con il titolo più scambiato, per non spezzare i contanti fra tre posizioni aperte insieme.
* Lo scanner sull'universo intero (circa 6.000 titoli) invece dei 500 più scambiati.

## Domande aperte
* Il livello di `breakout_20d` letto alla lettera («fino a t», t compreso) diventa la chiusura di ieri: è questa la lettura voluta dal proprietario?
* Lo stop di serie per i livelli non esiste nella skill (VERIFICA, riga 1): è accettato quello delle regole (metà dell'intervallo)?
* Prezzi e volumi aggiustati per i frazionamenti nei filtri dello scanner (5 $, 1.000.000 azioni): vanno bene o servono i dati non aggiustati?

## Letture delle regole che ho dovuto scegliere (elenco)
Le righe 1-12 di `VERIFICA.md`: (1) stop `or-mid` per i livelli; (2) livello = chiusura di t; (3) filtro volume 1.000.000 dal codice; (4) finestra di 3 mesi per l'RSI; (5) t = giorno prima, universo del mese di g, titolo senza barra in t non scansionato; (6) tutti i segnalati, primi 3 per ora; (7) barra 09:40-09:45 valida per i livelli; (8) resto come la prova 37; (9) un'operazione al massimo per titolo nella variante «tutti insieme»; (10) sconto N = 58 con i 4 Sharpe della prova 37 (letti dal suo risultati.json, che esisteva al momento del lancio) e i 48 della prova 19; (11) «promettente» = esame con SPY a 0,80 e probabilità con sconto N = 6 almeno 0,80; (12) minuti riusati dalle prove 19 e 37, il resto scaricato.
