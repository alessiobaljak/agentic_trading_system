# Prova 16: verifica delle regole (scritta prima del calcolo, 12 dicembre 2026)

Le regole (`REGOLE.md`) sono nel repository senza modifiche in sospeso. Non ho potuto guardare la storia di git (bloccata dall'area): controllato
solo che il file non risulti modificato. Ambiguità trovate e come le chiudo (scelta più prudente). In fondo a ogni punto: se può cambiare l'esito.

1. **Universo e data del segnale.** Segnale alla chiusura dell'ultimo giorno di borsa del mese T; si usano i titoli di `universo_mensile(500)` del
   mese successivo (scelti con i dati del mese T, già noti). Non cambia l'esito.
2. **«Entrata all'apertura del giorno dopo il segnale (si salta un giorno)»**: letto alla lettera, entrata all'apertura del primo giorno di borsa
   dopo il segnale; il «giorno saltato» è quello del segnale stesso. Uscita all'apertura del primo giorno del mese dopo (che è anche l'entrata
   del mese nuovo). Nessuna notte scoperta. Possibile lettura diversa (entrare due giorni dopo): non la provo, la riporto come domanda.
3. **«Almeno 252 giorni di storia»**: almeno 252 barre giornaliere del titolo fino alla data. Il massimo si calcola sulle ultime 252 (o 126) date di
   borsa (calendario = date in cui almeno 100 titoli hanno la barra), ignorando i giorni senza barra del titolo. Per la variante 3 la richiesta di
   252 giorni di storia resta (stesso insieme di titoli delle altre). Il primo segnale è l'ultimo giorno di dicembre 2016 (prima entrata 3 gennaio 2017).
4. **Meno titoli del necessario** (se i titoli ammessi sono meno di 2×n): n = metà dei titoli ammessi, uguale per i due lati; pesi sempre 0,5/n.
5. **Rendimento giornaliero e pesi lasciati andare.** Capitale del mese = 1; lunghi investiti 0,5 e corti 0,5 (valore venduto) all'apertura
   d'entrata, numero di azioni fisso nel mese; il profitto giornaliero si divide per il valore del portafoglio del giorno prima (capitale + profitto
   accumulato nel mese), a ogni inizio mese il capitale torna a 1 (il profitto si considera già incassato/reinvestito: rendimenti composti
   giorno per giorno dentro il mese, tutto lo scarto sta nei pesi). Giorno d'entrata: chiusura/apertura; poi chiusura/chiusura precedente; giorno
   d'uscita: apertura/chiusura precedente (solo per i titoli ancora quotati). Non cambia l'esito (convenzione di contabilità).
6. **Titolo senza barra** (sospeso o uscito dalla borsa) durante la posizione: si usa l'ultima chiusura disponibile (rendimento 0 nei giorni
   senza barra, scritto), la posizione si chiude all'uscita con quella chiusura. Se manca la barra d'entrata il titolo non si compra (peso lasciato
   in contanti, non ridistribuito); se manca l'apertura d'uscita si esce all'ultima chiusura. Per i corti è un'ipotesi non prudente verso i
   fallimenti (un titolo che fallisce sarebbe un guadagno del corto fino all'ultima chiusura), per i lunghi è la perdita fino all'ultima chiusura:
   conto quanti casi sono e li scrivo. Può cambiare l'esito solo se sono molti: lo guardo ma non lo cambio.
7. **Costi.** Per lato: 0,02% sulle 100 azioni con più scambi in dollari nel mese del segnale (calcolati dalle barre giornaliere dell'universo:
   somma di volume × prezzo medio), 0,05% sulle altre; costo = costo per lato × |peso nuovo − peso vecchio lasciato andare| alla ribilanciata
   (entrata all'apertura, tolto dal rendimento del giorno d'entrata). Titoli che escono/entrano contano per tutto il peso. Tassa SEC 20,60 $ per
   milione venduto (0,00206%) sulle vendite: titoli lunghi venduti e titoli corti aperti, sui cambi di peso. Tassa FINRA e dividendi sui corti
   non contati (i dividendi sono nei prezzi aggiustati; il prestito 3% vale su tutto il valore corto, anche il resto). Prestito: 3% l'anno ×
   valore corto del giorno prima (pesi lasciati andare) × giorni di calendario dalla barra precedente / 365. Non cambia l'esito.
8. **Confronto con lo SPY tenuto**: chiusura/chiusura aggiustata di Yahoo (`giornalieri_yahoo`) sulle stesse date; senza costi. Beta e alfa: regressione
   dei rendimenti giornalieri netti sullo SPY, t dell'alfa con ritardi di 20 giorni (Newey-West a mano). Alfa annualizzato ×252. Un po' di
   disallineamento fra apertura e chiusura nel giorno d'entrata e d'uscita (la strategia ha rendimenti da apertura, lo SPY da chiusura): nota.
9. **Anni positivi**: media del rendimento giornaliero × 252 sopra zero (come `esame.py`), anno composto accanto. 2017 e 2024 interi.
10. **Marzo-maggio 2020 e 2022**: rendimento composto netto della variante; i «mesi peggiori» = i 5 mesi di calendario peggiori (composto).
11. **«Contando tutte le famiglie» accanto**: non c'è un conto delle famiglie delle azioni disponibile; scrivo solo il numero senza sconto (famiglie = 1),
    e dico che la versione con sconto non è calcolata. Non cambia il verdetto, che è senza sconto.
12. **Seme**: nessuna parte casuale. Nessun cambiamento ai motori comuni: `esame.py` importato da prova_001.

Nessuna ambiguità, secondo me, cambia l'esito; la 2 (due giorni dopo) e la 6 (titoli usciti) sono le uniche da tenere d'occhio.
