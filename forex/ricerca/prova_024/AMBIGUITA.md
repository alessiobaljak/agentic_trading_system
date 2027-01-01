# Prova 024: ambiguità chiuse prima di ogni rendimento

Scritte il 2027-01-01 alle 13:37 UTC, regole al salvataggio 2b3cb06d. Seme: 0 (nel calcolo non c'è niente di casuale).

## Letture scelte
1. "Primo prezzo dell'ora scritta, entro 5 minuti": apertura del primo minuto che comincia all'ora scritta o dopo, al massimo 5 minuti dopo. Uscita: apertura del primo minuto dall'ora scritta in poi.
2. Il giorno: data di Londra per il tratto europeo, di New York per quello americano, di Tokyo per quello asiatico; le tre coincidono con il giorno di scambio di calendario().
3. Quote: 3/17 del conto all'apertura di ogni posizione. Il guadagno del giorno è la somma delle posizioni (due tratti nello stesso giorno si sommano, non si compongono fra loro).
4. Uscita rimandata oltre le 17:00 di New York: il giorno di entrata vale la posizione all'ultimo prezzo prima delle 17:00, il resto va nel giorno dell'uscita (o nel primo giorno di calendario dopo); interessi per ogni notte di calendario passata.
5. Minuti in cui la spesa va per 3: dall'ora del dato per 5 minuti ("per 5 minuti" delle Scelte fisse), sull'ordine che cade lì dentro (scarto, e differenza se è l'acquisto). Le regole dicono che gli orari ne stanno fuori, ma l'uscita delle 15:00 di Tokyo, d'estate, è alle 7:00 di Londra (dal 2020 nella lista): si applica il per 3, la lettura più prudente. Gli orari restano quelli scritti.
6. Coppie a parte: le europee, più il rand, contro valute di Asia, Oceania o America, fra le 48 degli strumenti: USDTRY USDPLN USDHUF USDCZK USDDKK USDZAR ZARJPY (il rand e la valuta "europea" qui è la prima citata nella regola: si vende nel tratto europeo). Solo versione A. Le altre coppie (due europee, oppure nessuna europea né rand) sono "non applicabile".
7. "Tutte le coppie provate" per la coppia da sola: tutte le serie di coppia calcolate (17 coppie per 3 versioni più 7 coppie in A, 58 Sharpe).
8. Risultato per valuta: somma delle coppie che contengono la valuta (ogni coppia conta per tutte e due: le quote delle valute sommano al doppio).
9. Perdita peggiore dentro il giorno: minuto per minuto sul prezzo di chiusura del minuto, dall'inizio del giorno di scambio.
10. serie_coppie_A.csv.gz e per_coppia.csv: coppia da sola a 1 volta il conto.
11. Senza mesi con i buchi (controllo di "cosa la fa fallire"): stesso calcolo togliendo i giorni dal 20 febbraio al 28 luglio 2023, solo riportato.

## Dove sta ogni spesa di forex/README.md
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, una per giro, all'ora in cui si compra | motore.py, spese.differenza sull'ordine di acquisto |
| Ricarico dell'intermediario | già dentro spese.differenza |
| Allargamento 16:55-17:00 | già dentro spese.differenza |
| Scarto di ogni ordine a mercato | motore.py, spese.scarto sui due ordini |
| Notizie forti: differenza e scarto per 3 | motore.py, funzione per_tre |
| Interessi della notte | motore.py, spese.notte, solo per le uscite oltre le 17:00 di New York |
| Lira turca, 20 punti in più a chi è venduto in lire | conti.py, riga a parte per USDTRY (solo se ha notti) |
| Dollaro di Singapore senza tasso ufficiale | già dentro spese.tassi; nessuna coppia provata lo usa |
| Guadagno in dollari con il cambio del giorno prima | motore.py: in giornata il rapporto è 1; oltre la notte in_dollari del giorno prima |
| Ordini in attesa, protezioni, obiettivi | non ce ne sono |
