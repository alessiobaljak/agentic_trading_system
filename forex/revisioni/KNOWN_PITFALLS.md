# Errori ricorrenti nelle prove del forex (la lista cresce, non si accorcia)
1. **Tabella che finisce e porta avanti l'ultimo valore senza avvisare**: `spese.notte` dopo il 27 dicembre 2024, `spese.differenza` dopo il 2024. Cercare `reindex(..., method="ffill")` e `np.clip(anno)`; provare con una data oltre la fine.
2. **Un mese a campione vale per tutto l'anno**: marzo 2020 (spese doppie, contro), lira 2020-2023 (troppo basse, a favore), agosto 2018 sulla lira (troppo alte). Guardare se il risultato dipende dal 2020 o dalla lira; controllo con `strumenti_mesi`.
3. **Prezzo d'acquisto ricostruito da quello di vendita**: quando la differenza si allarga (16:55-18:00 di New York, lira sempre) il prezzo di vendita scende da solo. Acquisti a limite finti (21-50 su 100), ritorni finti dopo una discesa. Controllare le operazioni in quelle ore sugli scambi veri.
4. **Chiusura delle 16:59**: la differenza vera è più alta della media dell'ora (1-5 punti base). Cercare chi opera su `giorni()["c"]`.
5. **Buchi del 2023** (20 febbraio - 28 luglio, metà dei minuti fra le 6 e le 20 di New York, ore diverse per ogni coppia): contare segnali saltati e protezioni non viste.
6. **Giorni tolti dalla serie dell'esame**: `esame` non se ne accorge. Confrontare sempre l'indice con `dati.calendario()`.
7. **Controllo solo nella riga di comando**: `scarica.main` ferma il 2025, `scarica.minuti` no. E un testo «non PASS» letto come sì. Provare sempre la chiamata diretta e la frase al contrario.
8. **Tabella delle spese usata come segnale** (prova 12): contiene anni futuri. Cercare `differenza(` nelle condizioni di entrata.
9. **Leva senza perdita nel giorno**: la discesa di `esame` guarda solo le 17:00. Con leva alta contare il movimento peggiore dentro il giorno.
10. **Interessi ufficiali lontani da quelli veri**: lira sempre, fiorino 2022-2023 e Singapore 2023-2024 (a memoria), yen fra febbraio e settembre 2016.
11. **Controllo con una soglia che lascia passare proprio l'errore atteso**: `controlla_ora` chiede il 90% delle domeniche giuste, il cambio di regola dell'ora ne sbaglia 3-4 su 52. Provare ogni controllo con l'errore che deve trovare.
12. **Scarico che finisce senza dire cosa manca**: `chiuso` scrive in `mancanti.txt` e dice «finito». Contare i file attesi.
13. **Programmi di controllo che leggono una tabella con la forma vecchia**: le prove 1-17 leggono `differenze.csv` per anno; dal 1° gennaio 2027 c'è anche il mese (2020 con due campioni, lira con dodici).
