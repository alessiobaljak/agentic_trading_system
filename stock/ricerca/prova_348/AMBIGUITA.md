# Prova 348: letture scelte prima di ogni rendimento (1° gennaio 2027)

1. **SPY nella tavola.** `nspy` viene dalle barre di Alpaca aggiustate, dividendi compresi: le differenze attese con il mio conto (Yahoo, con il dividendo) sono solo rumore fra le due fonti, anche nei giorni di stacco. «Uguale» = differenza fino a 0,10%. Il controllo passa se le notti oltre la soglia sono al massimo 1 su 100 e la loro somma con segno, 2018-2024, sta entro 1 punto; altrimenti ci si ferma.
2. **Dividendo.** D(t) = chiusura(t-1) − chiusura(t) × aggiustata(t-1) / aggiustata(t); sotto 0,05 $ vale zero (rumore dei decimali). Si contano gli stacchi trovati (attesi circa 4 l'anno).
3. **Valore della gamba comprata**: somma di quote × `ch` (come l'originale valuta le posizioni). Le quote dello SPY usano quindi la chiusura dei comprati, nota solo all'asta: differenza piccola, la stessa convenzione dell'originale.
4. **Quote dello SPY**: intero più vicino; 0 quote possibili. Commissione, FINRA (tetto 8,30 $ a ordine), SEC, prestito e scarto in più si contano sullo SPY come sui titoli.
5. **V1**: i 12 sono quelli col punteggio più basso fra i venduti che l'originale apre quella notte (ordine per `V2` crescente); SPY per la differenza fra valore comprato e venduto in titoli, mai sotto zero. La regola SEC 201 salta solo lo SPY.
6. **V2**: rendimento della gamba comprata = Σ(quote × `ch` × `y`) / Σ(quote × `ch`), senza spese; SPY = rendimento della notte con dividendo. Finestra: le 60 righe precedenti del calendario (notti già concluse alla decisione).
7. **Contanti**: buono del Tesoro su metà del conto, in tutte le righe.
8. **Anni in perdita** (esame): oltre gli interessi, sia come somma (`giudizio.py`) sia col guadagno composto; ne basta uno con uno dei due modi. In tabella si segnano anche gli anni in cui il conto finisce più basso di come è partito.
9. **Mesi in guadagno su cento**: mesi con almeno 10 sedute, guadagno composto del conto (interessi compresi) sopra zero; SPY sugli stessi giorni.
10. **SPY di confronto**: chiusura aggiustata, da chiusura di g a chiusura di g+1 (come la 258). Solo righe di `SPY.csv` fino al 31/12/2024.
11. **Condizione 3**: prima probabilità = `prob_non_fortuna` dello Sharpe di V0 oltre i contanti con soglia lo Sharpe dell'originale (giorni efficaci dell'esame); seconda = probabilità con lo sconto dell'esame sulla serie V0 − originale (gli Sharpe delle tre differenze, 3 versioni). Accanto, con i giorni efficaci limitati ai veri.
12. **Condizione 4**: come la 3 ma contro lo SPY.
13. **Condizione 7**: decide `giudizio.py` come è scritto, più il conto composto (punto 8); i numeri con i giorni limitati ai veri si riportano accanto.
14. **Condizione 6**: punteggi a caso su tutta la tavola, poi `pulita` (il prezzo peggiore segue il lato scelto a caso), come la 258; si confronta il guadagno annuo composto senza scarto in più.
15. **Commissioni l'anno**: media per seduta × 252, in dollari (commissione d'asta più FINRA).
16. **Dopo la Nota della sessione** (scritto prima di ogni rendimento delle versioni): notte e valore aperto dello SPY dalle aste di `dati/aste1500`; il numero di quote resta diviso per la chiusura del giorno prima di `SPY.csv` e la regola SEC 201 resta sul minimo di `SPY.csv` (punti della sezione 3 non cambiati). La sensibilità di V2 usa la notte d'asta. I punti 1 e 2 sul confronto con `nspy` sono superati.
