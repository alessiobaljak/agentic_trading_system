# Prova 284: letture scelte, scritte prima di ogni rendimento

## Blocco 1, 2026-12-31 06:12 UTC (nessun rendimento e nessun valore di S ancora calcolato)

Comunicati e universo
1. Depositi: `dati/p184/depositi.parquet` (8-K con voci e `acceptanceDateTime`, letto come ora UTC; il fuso si controlla su 10 casi). Solo moduli `8-K` (non `8-K/A`) con la voce 2.02.
2. «Il primo 8-K 2.02 da almeno 60 giorni»: il precedente 8-K 2.02 della stessa società, di qualunque tipo, è di almeno 60 giorni prima (o non c'è).
3. «Giorno del comunicato» = data di New York dell'accettazione. Universo, chiusura usata per il valore di borsa e filtro dei 5 $: ultima seduta prima di quel giorno.
4. R0: accettato prima delle 09:30 di una seduta: quella seduta; altrimenti la seduta dopo.
5. Mediana dei dollari sulle 63 sedute: servono almeno 40 sedute con scambi; nel primo trimestre del 2016 (barre dal 4/1/2016, quel trimestre serve solo alla soglia) ne bastano 5.
6. L'universo: prima i filtri (società legata, non fondo, 5 $, una serie per società: la più scambiata), poi le 1.000 più scambiate.
7. Elenco proprio dei fondi (`fondi_esclusi.csv`): società che in `dati/conti/` non compaiono mai (non depositano 10-K, 10-Q, 20-F), codice di settore 6221, 6722, 6726, e serie il cui nome Alpaca contiene ETF, ETN, iShares, ProShares, Direxion, SPDR.

Segnale
8. Spesa in azioni: `ShareBasedCompensation` in USD da `dati/conti_voci/`. La voce di riserva `AllocatedShareBasedCompensationExpense` non è in casa: come da nota, quei titoli restano fuori e si contano. Per lo stesso periodo vale il valore del deposito più recente prima del giorno del comunicato.
9. Ultimi quattro trimestri: ultimo anno intero (4 trimestri) + progressivo più lungo dell'anno in corso (la sua fine dista dalla fine dell'anno intero 3 mesi per trimestre, con 45 giorni di tolleranza) - stesso progressivo di un anno prima (fine entro 45 giorni). Se manca un pezzo: l'ultimo anno intero. In ogni caso l'anno intero non finisce più di 15 mesi prima del comunicato. S negativa: resta (è in fondo alla classifica).
10. Azioni note: frontespizio con `depositato` prima del giorno del comunicato (se `depositato` è vuoto: data + 75 giorni prima del giorno), il dato con la `data` più recente, non più vecchia di 15 mesi. Se manca: `CommonStockSharesOutstanding` di `dati/conti/`, stessa regola sul deposito e sull'età.
11. Controllo della nota: media pesata (`WeightedAverageNumberOfSharesOutstandingBasic`) dell'ultimo bilancio depositato prima del giorno che la contiene, col periodo più recente e più corto. Si applica al numero usato (frontespizio o riserva). Se la media pesata manca il controllo non si può fare e il titolo resta (si contano).
12. Soglia: percentile 80 delle S valide dei comunicati dell'universo del trimestre solare precedente (per giorno del comunicato); nel quinto alto se S è sopra.

Operazioni e spese (dove sta ogni costo di `stock/README.md`)
13. Quote intere dei corti: parte intera di 4% del conto alla chiusura prima dell'entrata diviso la chiusura vera di quel giorno. Se è zero il titolo non si apre e il posto passa al successivo per S. Posti: 12 meno le posizioni ancora aperte all'apertura (quelle che escono quel giorno occupano ancora il posto). SPY e QQQ a frazioni.
14. SPY: riportato al 100% del conto a ogni chiusura (scarto 0,02% su quanto si scambia). QQQ: a ogni chiusura, pari al valore dei corti aperti dopo entrate e uscite; il giorno di entrata il corto è scoperto dall'apertura alla chiusura. Prezzi e dividendi di SPY e QQQ: `Adj Close` di `dati/SPY.csv` e `dati/QQQ.csv` (Yahoo).
15. Commissione Alpaca 0. Tassa SEC 20,60 $ per milione su ogni vendita (entrata dei corti, vendite di SPY e QQQ). Tassa FINRA 0,000166 $ per azione venduta, al massimo 8,30 $ per ordine (stesse vendite). Aste: nessuno scarto, 0,0043 $ per azione per lato. Senza asta: prezzo della barra e scarto 0,05% per lato (0,02% per le 100 più scambiate quel giorno), senza la commissione d'asta. SPY e QQQ: 0,02%.
16. Prestito 3% l'anno sul valore dei corti tenuti la notte, per giorni di calendario su 360 (accanto, prestito zero, solo informazione). Debito 6,75% su 360, giorni di calendario, sui lunghi (SPY + QQQ) oltre il 100% del conto; il ricavato dei corti non lo riduce. Contanti fermi: nessun interesse.
17. Dividendi e frazionamenti: rapporto fra chiusura corretta («all») e chiusura vera di `barre_complete` (dopo `correggi()`): chi è venduto paga il dividendo. Prezzo d'asta moltiplicato per quel rapporto del suo giorno.
18. Margine: ogni chiusura, minimo = 30% di SPY e QQQ + per ogni corto max(5 $ a quota, 30%) da 5 $ in su, max(2,50 $, 100%) sotto; se il conto è sotto, chiusura forzata alla chiusura.
19. Adesioni a operazioni volontarie (100 $): non si aderisce a niente (corti, SPY, QQQ), costo zero.
20. Uscita senza barra (sospeso o uscito dalla borsa): all'ultimo prezzo disponibile, con lo scarto di «senza asta». Senza barra nel giorno di entrata: non si apre.
21. Aste: prima quelle in casa, il resto da Alpaca (massimo 15 richieste al minuto). Un'asta si scarta se l'apertura dista più del 10% dal primo prezzo della barra o la chiusura più del 5% dalla chiusura vera (simbolo mal riconosciuto): vale «senza asta».
22. Esclusione acquisizioni: un 8-K della società con voce 1.01, accettato nei 365 giorni prima dell'apertura di entrata, il cui documento principale contiene la parola «merger» (lettura letterale: può escludere anche contratti di prestito che nominano le fusioni). Si legge dalla SEC il file intero del deposito fino alla fine del primo documento.

Lettura
23. Periodo: dal primo giorno di entrata possibile con soglia (aprile 2016) al 31/12/2024; l'esame e il confronto partono dal 4/1/2016 come SPY? No: il periodo comincia il 4 gennaio 2016 e nel primo trimestre il conto è solo SPY, come scritto nelle regole. Confronto: SPY `Adj Close` sugli stessi giorni, senza costi.
24. Criterio 2: `esame(V1, confronto=SPY, contanti=, sharpe_versioni=[tre versioni], n_versioni=3)`, voce `probabilita_di_battere_lo_spy`; e `esame(V1 - SPY, sharpe_versioni=[tre differenze], n_versioni=3)` senza contanti (la differenza fra due serie al netto degli stessi contanti è già V1 - SPY), voce `sconto.probabilita`.
25. Criterio 3: si sostituisce ogni comunicato del quinto alto ammesso (prima del tetto dei 12) con uno a caso dell'universo con S valida non sopra la soglia e lo stesso R0 (o il più vicino con ancora titoli liberi), senza ripetizioni nello stesso giro; stesso motore e stesse aste. Seme = 284 + numero del giro.
26. Informazione «quinto alto meno quinto basso»: media del rendimento grezzo dall'asta di apertura di R0+1 a quella di chiusura di R0+4, basso = S sotto il percentile 20 del trimestre prima.

## Blocco 2, 2026-12-31 06:17 UTC (controlli sui dati, ancora nessun rendimento)
27. Fuso dell'ora di accettazione: 10 casi su 10 uguali alla pagina della SEC in ora di New York (`controllo_fuso.csv`).
28. Controllo del campione (`casi_primo.txt`): nei 20 a caso del quinto alto 0 errori di dato, quindi nessuna correzione. Nei 20 più alti (non fanno scattare la correzione, restano come sono) gli errori sono: C3.ai 3 volte (azioni di una sola classe, 3,5 milioni), Maplebear 2 volte (premio unico alla quotazione), Alphabet e Amazon 2022 (numero di azioni di prima del frazionamento, prezzo di dopo).
29. Informazione: nel quinto alto 35 comunicati su 4.337 hanno un salto oltre 1,4 volte fra prezzo vero e corretto fra la data del numero di azioni e il comunicato (`salti_nel_quinto_alto.csv`). Restano: le regole non prevedono la correzione.
30. Soglia controllata a mano sul 2019 secondo trimestre: usa solo i 627 comunicati dal 2/1 al 29/3/2019.

## Blocco 3, 2026-12-31 08:05 UTC (nessun rendimento ancora calcolato: il motore non è mai stato eseguito)
31. Letta alle 08:04 UTC la regola nuova del proprietario in fondo a `REGOLE.md`: nell'esame intero «nessun anno in perdita» (oltre gli interessi, anche col guadagno composto) al posto di «al massimo un anno». `giudizio.py` ha `ANNI_AMMESSI = 0`. Vale per la condizione 4 della lettura; il resto non cambia.
32. Controllo acquisizioni: non si applica ai titoli presi a caso del segnale rimescolato (servirebbe leggere molti più depositi); si dichiara nel rapporto.
