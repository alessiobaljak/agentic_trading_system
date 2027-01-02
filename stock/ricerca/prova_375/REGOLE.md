# Prova 375 (misura): quanto costa davvero comprare e vendere i fondi che usiamo
Scritta il 2 gennaio 2027, prima di guardare qualunque quotazione di questi fondi. Idea del proprietario, 2 gennaio 2027: «Hai mai pensato che magari per rendere alcune strategie profittevoli dobbiamo capire come ridurre i costi dei trade possa essere anche questa una strategia per fare funzionare le nostre strategie?» (refusi corretti).

## Perché
Le prove contano 0,02% per lato su SPY e QQQ e 0,05% sugli altri fondi (`stock/README.md`): è una stima prudente, mai misurata sui fondi (la prova 30 ha misurato 500 azioni, non i fondi, e non alle 9:35 e alle 15:50). Se il costo vero è più basso, paghiamo nei conti spese che non esistono; se è più alto, i conti sono ottimisti.

## Che cosa si misura
* **Fondi**: SPY, QQQ, IEF (quelli del conto insieme), SSO e QLD (gli stessi con la leva dentro, al posto del debito), BOXX e BIL (soldi fermi).
* **Giorni**: un giorno di borsa ogni 20 dal 4 gennaio 2016 al 31 dicembre 2024, calendario di `dati/SPY.csv`, mezze sedute comprese (la finestra della sera lì resta vuota e si conta).
* **Finestre**: 10 secondi dalle 9:35:00 e 10 secondi dalle 15:50:00 di New York.
* **Dati**: quotazioni storiche denaro-lettera di tutte le borse (Alpaca, flusso SIP, `data.alpaca.markets`, sola lettura). Si scartano denaro o lettera a zero, lettera sotto il denaro, scarto oltre il 5% (si contano).
* **Numero**: mezzo scarto = (lettera − denaro) / (lettera + denaro), mediana nella finestra; poi media, mediana e 90° percentile per fondo, finestra e anno. È il costo di un ordine a mercato che sta dentro la quantità mostrata; si conta anche quante volte 10.000 $ stanno dentro la quantità mostrata al miglior prezzo.

## A che cosa serve, deciso prima
* Il costo da usare nelle prove nuove diventa, per ogni fondo e orario, **il più alto fra il 90° percentile degli anni 2016-2024 e 0,005% per lato**: prudente, ma misurato. Entra in `stock/README.md` con la data.
* Il conto insieme (prova 374) si rifà con quel costo **accanto** alla versione con 0,02% e 0,05%, che resta quella che decide: la 374 non cambia e non si rigiudica.
* Non è una strategia: nessun esame di rendimento, 2025-2026 non letto.
