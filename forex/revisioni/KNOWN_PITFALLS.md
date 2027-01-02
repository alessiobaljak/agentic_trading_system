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
14. **Prezzo a un minuto di HistData prima di maggio 2009: è quello di acquisto**, non di vendita (le due colonne degli scambi sono rovesciate; marzo 2004 misto). Cercare protezioni, obiettivi e ordini a limite su quegli anni; controllo con `p028_lato_prezzo`.
15. **«Spese doppie per prudenza» senza misura**: negli anni 2000-2003 il doppio del 2016-2024 è sotto il vero. Gli archivi con i due prezzi ci sono dal 2000: misurare con `p028_differenze_vere`.
16. **Riunione annullata o spostata**: 18 marzo 2020 (annullata il 15) e 18 marzo 2009 (era il 17, spostata il 13 febbraio) valgono −8,5% e +8,7% del conto a 3 volte. Controllare quando si è saputo, non solo se la data è giusta.
17. **Controllo dell'ora solo in inverno ed estate** (`orologio_bce.py`): non vede le settimane fra i due cambi d'ora, dove un orologio sbagliato si nota. Usare `p028_orologio`.
18. **Verifica che copia la regola ma cambia la divisione delle quote**: prova 029, versione B (divide fra le valute con il prezzo, la 028 fra tutte). Confrontare le funzioni dei pesi, non solo quelle delle operazioni.
19. **Coppia o giorno che manca nel periodo nuovo e calcolo che va avanti**: `dati.minuti` con più anni usa quelli che trova; l'uscita scivola al primo prezzo dopo, anche di giorni (apertura 028). Togliere apposta un file e il giorno di una decisione, guardare saltate e durata massima.
20. **Permesso che controlla la presenza e non il senso**: una risposta «no» vale come sì, un PASS su un'altra cosa vale come PASS su questa (`vault.eccezione`, `segna_apertura`). Provare sempre la risposta contraria e il rapporto sbagliato (`apertura_028_blocco`).
21. **Una fonte che si ferma per una sola colonna** (tassi, `ffill`): pesa di più dove quella colonna sceglie le posizioni. Guardare l'ultimo giorno di ogni valuta.
22. **Conto rifatto con una fonte nuova partendo dalle operazioni vecchie**: eredita i giorni saltati per i buchi della prima fonte (prova 1, 19 giorni del 2023, da +7,9 a +0,8%). Ripartire sempre dal calendario della regola (`p001_conti`).
23. **«Apertura del minuto» vuol dire due cose**: HistData è il primo scambio dopo l'ora, FXCM è la chiusura del minuto prima (prezzo in vigore all'ora). Nei minuti che saltano fanno fino a 17 punti base. Controllo `p001_etichette`.
24. **Prezzo che dura uno o due secondi** (cambi di riferimento: Tokyo 9:55, forse Londra 16:00 e Francoforte 14:15): uno scarto fisso non lo vede. Misurare il ritardo da 0 a 60 secondi sugli scambi veri (`p001_scambi`).
25. **Soglia delle versioni che sparisce**: `esame.soglia_versioni` toglie dalla dispersione chi ha t semplice oltre 3, anche in guadagno; restano versioni simili e la soglia va a zero. Confrontare con la dispersione del puro caso.
26. **Due fonti che sono la stessa**: dal 2019 gli scambi di HistData sono quelli di Dukascopy. Una conferma fra loro non vale; FXCM è indipendente. I suoi due prezzi a volte sono rovesciati (11% dei casi alle 9:55): mettere un minimo.
27. **Dati cinesi delle 10:00 di Pechino = 11:00 di Tokyo** (fra il 13 e il 21): mancano fra le ore con la spesa per 3.
28. **Giorni senza prezzi riempiti con la spesa media**: il 25 dicembre la differenza vera può essere 10 volte la tabella; contare a parte i giorni di ripiego.
29. **Dato scaricato oggi che parla del passato** (quote dei fondi, serie corrette dopo): l'archivio di allora da qui non si raggiunge. Misurare quanto può pesare: ritardo uguale per tutti (1-21 giorni), ritardo a caso per ogni fonte, un terzo delle fonti tolto (`p087_esami`, `p087_altri`).
30. **Esame su anni visti e anni nuovi insieme** (ricerca nei dati): t e probabilità sul 2016-2024 comprendono gli anni su cui si è scelto. Riportare sempre davanti la misura dei soli anni nuovi.
31. **Ricetta a più gambe giudicata solo intera**: una gamba può non funzionare negli anni nuovi e un'altra coprirla (prova 087: Europa giù, America su). Rifare il conto gamba per gamba e contro una posizione fissa dalla stessa parte.
32. **Feste spostate** (Natale inglese di sabato o domenica, 3 gennaio): mancano nelle regole usuali, il dato risulta noto un giorno prima. Confronto con `p087_conti.feste`.
33. **Programma che riscarica solo se il file manca** (`flussi.fondo`): va bene sul passato, dal vivo resterebbe fermo al primo giorno.
