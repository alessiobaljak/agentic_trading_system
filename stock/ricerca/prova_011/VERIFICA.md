# Prova 11: verifica delle regole (ambiguità e come le chiudo), scritto PRIMA del calcolo (12 dicembre 2026)

Nota: non ho potuto controllare con `git log` che REGOLE.md sia committato (il blocco dell'area stock vieta la storia di git). Il file
esiste nella cartella e non ha modifiche non salvate secondo `git status` (nessuna riga per lui); lo segnalo come non verificato.

1. **Periodo del verdetto.** Le regole dicono due cose: «giorni di borsa 2016-2024 (o dall'inizio dei dati della variante)» e «il verdetto è
   sul periodo Yahoo 1999-2024». Chiuso (più prudente, più anni da tenere positivi): verdetto su tutto Yahoo, dall'inizio di ogni variante
   al 31/12/2024. Accanto scrivo lo stesso esame sul solo 2016-2024 (Yahoo) e su 2016-2024 con Alpaca. Se i due periodi danno esiti
   diversi lo scrivo in cima al rapporto.
2. **Segnale.** Su chiusure aggiustate. Variante 1: chiusura(t)/chiusura(t-21)-1. Variante 2: chiusura(t-21)/chiusura(t-126)-1.
   Variante 3: chiusura(t-21)/chiusura(t-252)-1 (t = ultimo giorno di borsa del mese, indice in giorni di borsa dei dati).
3. **Entrata e uscita.** «Entrata all'apertura del giorno dopo, uscita all'apertura del primo giorno di borsa del mese dopo» si legge: si
   entra all'apertura del primo giorno di borsa del mese M+1 (segnale alla chiusura del giorno prima) e si esce, e si rientra con il nuovo
   segnale, all'apertura del primo giorno di borsa del mese M+2. Posizione tenuta un mese intero.
4. **Ultimo blocco.** L'ultimo segnale (fine novembre 2024) ha la sua uscita a gennaio 2025, nel periodo chiuso: il blocco si tiene fino alla
   chiusura del 31/12/2024 senza costo di uscita. Il segnale di fine dicembre 2024 non viene usato.
5. **Fondi senza storia.** QQQ parte da marzo 1999, IWM da maggio 2000: entrano nella classifica quando hanno il segnale. Servono almeno
   6 fondi con segnale, altrimenti nessuna posizione (la serie di una variante comincia al primo mese possibile; niente giorni a zero prima).
6. **Parità.** Lunghi: ordine per segnale decrescente, poi nome alfabetico; corti: segnale crescente, poi nome alfabetico.
7. **Pesi.** 1/6 del capitale a ogni fondo alla data di entrata, poi lasciati andare (nessun ribilanciamento dentro il mese). Il capitale è
   quello a inizio mese (composto). Il guadagno dei corti è meno il rendimento del fondo; il margine non rende interessi.
8. **Rendimenti giornalieri.** Giorno di entrata: apertura-chiusura; giorni dopo: chiusura-chiusura; giorno di uscita: chiusura precedente-apertura
   (poi lo stesso giorno il nuovo mese fa apertura-chiusura: i due pezzi si compongono). Prezzi: apertura aggiustata e chiusura aggiustata.
9. **Costi.** Tutti gli scambi sono alle aperture (aste): 0,01% × valore scambiato (|variazione di peso|, in quota del capitale). Tassa SEC
   0,00206% × valore venduto (chiusura dei lunghi e apertura dei corti). Tassa FINRA zero. Prestito: 3%/365 × giorni di calendario tenuti × peso corto
   (0,5 del capitale a inizio mese), tolto giorno per giorno (il venerdì conta 3). Costi del giorno di scambio tolti dal rendimento di quel giorno.
   Entrata iniziale: costo pieno. Una scelta più cara (0,02%) non è scritta nelle regole: non la provo.
10. **Alpaca.** Barre giornaliere `barre_alpaca(simbolo, "1Day", "2016-01-01", "2024-12-31", "all")` per i 12 fondi + SPY; se la richiesta
    fallisce lo scrivo e il confronto resta vuoto (il verdetto non cambia). Le barre sono già aggiustate (apertura e chiusura).
11. **Esame.** Stessa funzione di `prova_001/esame.py` (importata, non modificata): giorni di borsa 252, ritardi 20, controllo 65, soglia 0,80, t 3,
    nessun sconto (famiglia sola). Passa anche solo se: probabilità di battere lo SPY (soglia = Sharpe dello SPY sugli stessi giorni, giorni
    efficaci) almeno 0,80 **e** beta fra -0,3 e +0,3; `esame.py` guarda solo lo Sharpe più alto, il resto lo calcolo io in `prova.py`.
12. **Beta e alfa.** Regressione dei rendimenti giornalieri della variante sui rendimenti giornalieri dello SPY chiusura-chiusura (stessi giorni).
    t dell'alfa con la varianza di Newey e West a 20 ritardi (come l'esame); accanto il t semplice. Alfa annualizzata × 252.
13. **Conto con tutte le famiglie (non per il verdetto).** N = 10. Soglia di Sharpe = valore atteso del massimo di 10 stime con varianza
    1/(n efficaci - 1) (formula di Bailey e Lopez de Prado). Numero non ufficiale, scelta mia.
14. **Giorni del mese.** «Ultimo giorno di borsa» = ultima data presente nei dati di SPY di quel mese; i buchi si controllano prima.
15. **Anni positivi.** Come prova 1: media × 252 per anno (anni parziali contati), accanto l'anno composto.

Nessuna di queste, a mia lettura, cambia l'esito in modo certo; il punto 1 è l'unico che potrebbe: lo controllo con i due periodi.
