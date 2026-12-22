# Prova 145: ambiguità delle regole, scritte il 22 dicembre 2026 prima di ogni rendimento (nessuno è stato calcolato)

| N | Punto delle regole | Scelta proposta |
|---|---|---|
| 1 | «Prezzo delle 15:30»: segnale ed esecuzione allo stesso prezzo | Segnale: chiusura della barra delle 15:29. Esecuzione: apertura della barra delle 15:30 |
| 2 | «Chiusura rettificata» di t−1 contro prezzo al minuto | Minuti e chiusura con la stessa rettifica (`adjustment=all`) |
| 3 | Prezzo dell'asta di chiusura (le barre di Alpaca non sono sempre la chiusura ufficiale, trappole 2 e 43) | Chiusura ufficiale giornaliera (Yahoo), confrontata con Alpaca |
| 4 | Quota «al 100% alla chiusura» con ordine inviato alle 15:45 | Quota esattamente 100%; lo scarto fra 15:45 e 16:00 si trascura e si dichiara |
| 5 | 20° percentile «degli ultimi 252 giorni (fino a t−1)» | 252 righe del file GEX con t−1 compreso, interpolazione lineare, «sotto» stretto; V4 «sopra» stretto |
| 6 | ROD = 0 o GEX di t−1 mancante | Quota invariata al 100% (V5: in contanti) |
| 7 | Mezze sedute | Segnale ed esecuzione 30 minuti prima della chiusura di quel giorno |
| 8 | Quota 200%: interessi sul debito (6,75% in README contro «nessun interesse» nelle regole) | Nessun interesse: il debito si apre e chiude nella mezz'ora |
| 9 | Costo di V1-V4 e V6 nel giorno di segnale | 0,02% sul 100% del conto scambiato alle 15:30, tassa SEC sulle vendite; asta a costo 0 |
| 10 | V5: parte in contanti e vendita allo scoperto | Contanti al tasso di `contanti.py` sul 100%; prestito 0 (in giornata) |
| 11 | Primo giorno: manca la chiusura del 31/12/2015 in Alpaca | Chiusura ufficiale Yahoo |
| 12 | «1.000 estrazioni di giorni a caso in numero uguale» | Fra tutti i giorni dal 2016, stessa regola sul segno di ROD, seme 145 |
| 13 | «Correlazione con le promosse» | Serie della versione fissata di ciascuna, sugli stessi giorni |
| 14 | «Solo il valore del giorno prima»: ora di pubblicazione | Il file di oggi porta «Last-Modified» 21/12 22:58 UTC: un solo giorno osservato; il paper dovrebbe salvarlo ogni sera |
| 15 | Limite delle regole («se il revisore non lo accetta, la prova vale solo in avanti») contro l'incarico («se non si può dimostrare, fermati») | Seguito l'incarico: fermata prima dei rendimenti |

## Decisione della sessione principale (22 dicembre 2026, prima di ogni rendimento)
* Scelte 1-14: approvate come scritte.
* Scelta 15: si calcola, con il limite dichiarato. Motivo: in 20 copie su 21 di anni diversi (dal 3/12/2020) nessun valore è cambiato e nessun giorno di
  segnale è diverso; la prova della riscrittura non c'è, e il limite era già scritto nelle regole, che lasciano il giudizio al revisore.
* Lettura fissata adesso: se V1 passa esame e criterio sul 2016-2024, va dal revisore **con la domanda sul dato del 2016-2020 aperta**; se il
  vantaggio di V1 sullo SPY non c'è anche nel solo 2021-2024 (dove le copie confermano i valori), non è promettente comunque. Nessuna variante nuova.

## Scelte di dettaglio aggiunte dal ricercatore (22 dicembre 2026, dopo lo scarico dei minuti e prima di ogni rendimento)
| N | Punto | Scelta |
|---|---|---|
| 16 | Scelte 2 e 3 insieme (rettifica e asta ufficiale) | ROD = chiusura della barra 15:29 rettificata / chiusura giornaliera rettificata di Alpaca di t−1 − 1 (primo giorno: Yahoo). Ultima mezz'ora = chiusura Yahoo / apertura 15:30 **grezza** (stesse unità). Resto del giorno = rendimento totale Yahoo (AdjClose) diviso per l'ultima mezz'ora |
| 17 | Tassa SEC | 0,00206% fisso su ogni vendita (anche quella in asta che riporta da 200% a 100%); tassa FINRA trascurata |
| 18 | «Il vantaggio di V1 sullo SPY nel 2021-2024» (lettura della sessione principale) | Rendimento annuo composto sul conto sopra quello dello SPY; accanto si scrivono Sharpe oltre i contanti e discesa |
| 19 | «Estrazioni di giorni a caso» | Per V1-V5, stesso numero di giorni per lato (V4: basso e alto separati), stessa regola sul segno di ROD |
| 20 | «Giorni mancanti» | Seduta di borsa senza la barra 15:29 o 15:30 (mezze sedute: 12:29 e 12:30); in quel giorno quota 100% |
