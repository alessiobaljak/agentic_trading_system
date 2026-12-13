# Risultati della prova 217: gli aggiornamenti di rete annunciati da Binance (13 dicembre 2026)

## Riepilogo
Non promettente. 185 eventi con il perpetuo nello sviluppo (cancello 0 superato, minimo 50); 182 eseguiti. Media a evento dopo i costi **-0,41%** (intervallo -1,45% / +0,67%, p 0,77), mediana -0,51%. Nessuna delle 9 condizioni e' soddisfatta. Media negativa ma p di 0,23: non e' il caso «negativo con p <= 0,02». Una variante provata.

## La prova come è scritta e scala di tempo
Regole: `research/programma7/DUECENTODICIASSETTESIMA.md` (commit c799051). Variante A: long il perpetuo della moneta e short il Bitcoin, 10% del conto per gamba, entrata all'apertura della prima ora piena dopo l'annuncio, uscita all'apertura 72 ore dopo; mercato 0,05% piu' scarto; funding vero; massimo 5 eventi aperti. Sviluppo dal 15 febbraio 2022 al 31 dicembre 2024. Scala: eventi di 72 ore.

## Implementazione
`research/programma7/duecentodiciassettesima.py` (non committato), seme 217, un processore. Annunci da `research/data/annunci/manutenzione.json`; candele a 1 ora con `vault.ore_sviluppo`; funding dai file mensili fino a dicembre 2024 (`centonovantottesima.funding_sviluppo`). Letture scelte: `risultati_duecentodiciassettesima/VERIFICA.md`.

## Varianti provate
1 (A). Registro: `research/trials/duecentodiciassettesima.csv`. Riepilogo completo: `risultati_duecentodiciassettesima/riepilogo.json`; eventi: `eventi_A.csv`, `eventi_controllo_A.csv`.

## Risultati
Sigle nei titoli 265; senza perpetuo USDT o BTC 56; perpetuo non ancora attivo 23; stessa moneta entro 7 giorni 1; senza candela di entrata/uscita 3; tetto dei 5 aperti 0. Eventi con perpetuo per anno: 2022 40, 2023 79, 2024 66. Annunci distinti 163.
- Tutti (182): media -0,409%, mediana -0,512%, vinti 45,1%, senza i 3 migliori -0,737%, prima meta' -0,906%, seconda +0,088%.
- Per anno (media): 2022 -2,09% (40), 2023 +0,14% (76), 2024 -0,02% (66).
- Parti: prezzo medio -0,171%, funding netto +0,021%, costo medio 0,260%.
- Solo la moneta (non giudicata): media -0,079% (-1,40% / +1,30%, p 0,54), mediana +0,13%; 2022 -3,85%, 2023 +1,70%, 2024 +0,16%.
- Controllo (5 ore a caso a +-30 giorni): media -0,210%; differenza evento meno controllo -0,199% (-1,32% / +0,93%, p 0,64). Solo moneta: differenza -0,039%.
- Hard Fork (107): -0,576%; solo Upgrade (75): -0,171% (non giudicate).
- Sharpe, discesa: non calcolati (prova a eventi sulla media; regole non li chiedono).
Condizioni: almeno 50 SI; media >= +0,8% NO; intervallo sopra zero NO; p <= 0,02 NO; mediana positiva NO; ogni anno positivo NO (2022 e 2024); senza 3 migliori positiva NO; differenza controllo >= +0,6% NO; p controllo <= 0,05 NO. **Verdetto: non promettente.**

## Variante migliore e sensibilita'
Una sola variante. Il risultato di 2022 (-2,1%) pesa molto (anno di crolli); senza di esso la media e' circa 0, mai vicino a +0,8%.

## Anomalie e possibili errori di motore o dati
Nessun errore trovato. 3 eventi senza candele all'entrata o uscita (tolti e contati). Nessun evento chiuso a fine dati. `eventi_A.csv` ha l'indice giorno e anche le colonne `idx` e `giorno` (doppione innocuo). Test periodo chiuso: `tests/test_vault.py` 4 passati. Periodo chiuso non letto.

## Varianti non previste che proporrei (non eseguite)
Controllo con esclusione delle ore che toccano la finestra vera dei 72 ore (vedi domande); nessun'altra, i numeri non lo giustificano.

## Domande aperte
1. Controllo: la regola non dice se le ore a caso possano cadere dentro le 72 ore vere; ho letto «senza esclusioni». Escluderle cambierebbe la differenza ma non l'esito (la media evento e' negativa).
2. Bootstrap per annuncio (163) o per evento (182)? Ho scelto per annuncio; effetto piccolo.
3. Letture 1-10 in VERIFICA.md (7 giorni dall'ultimo evento entrato; sigle con perpetuo «attivo» = candela a 1 ora esistente all'ora dell'annuncio; LUNC e simili senza simbolo corrispondente risultano senza perpetuo).
