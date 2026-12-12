# Prova 7: verifica delle regole (ambiguità e come le chiudo), scritta PRIMA del calcolo (12 dicembre 2026)

Nessun numero di risultato è stato visto quando ho scritto questo file. Dove le regole si contraddicono scelgo la lettura più prudente
(costi più alti, filtri più stretti, confronto più difficile). Per l'ambiguità 1 (l'unica che potrebbe cambiare l'esito) dopo il calcolo
guardo anche la lettura più leggera, solo come controllo scritto in `varianti.csv` come nota: se cambiasse l'esito lo riporto e non scelgo io.

1. **Due serie di costi nelle regole.** Il «calcolo esatto» dice: 0,10% per lato sul titolo nei primi 30 giorni, poi 0,05%; SPY 0,02%; prestito
   10% l'anno. La sezione «I costi (da README)» dice 0,02%/0,05% con metà alle aste e prestito 3%. Chiuso: valgono i costi del «calcolo esatto»
   (più alti, scritti apposta per questa prova), nessuna metà alle aste, tassa SEC 0,00206% sulle vendite (titolo venduto allo scoperto
   all'entrata, SPY venduto all'uscita). Controllo sulla lettura leggera (0,05%/0,025% sul titolo, SPY 0,01%, prestito 3%): vedi sopra.
2. **Il paragrafo «Universo: membri dell'S&P 500, almeno 60 giorni di storia, chiusura ≥ 5 $» è del modello standard**, non di questa prova:
   l'universo qui sono le quotazioni nuove. Non applico i 60 giorni di storia (la variante 3 entra al giorno 2: sarebbe vuota). Il filtro del
   prezzo è quello del «calcolo esatto» (chiusura del primo giorno ≥ 5 $).
3. **Primo giorno.** Dalla prima barra giornaliera di Alpaca dal 1° gennaio 2016 (barre mensili del caricatore per trovare il mese, poi barre
   giornaliere per il giorno). Finestra: primo giorno fra il 1° febbraio 2016 e il 30 giugno 2024. Solo simboli di forma normale (lettere, al
   massimo una classe «.X»): fuori diritti, privilegiate e codici numerici, come fa il caricatore.
4. **Borsa e nome sono quelli di OGGI** (elenco di Alpaca): un titolo passato da AMEX a NYSE o rinominato può essere visto diversamente. Borsa:
   solo NYSE e NASDAQ (AMEX fuori). Nome: parole intere, senza badare alle maiuscole, anche al plurale (Acquisition, Capital Corp, Trust,
   Fund, ETF, Warrant, Rights, Units); «Acquisition Corp» è già coperto da «Acquisition».
5. **Prezzo e valore del primo giorno.** Chiusura ≥ 5 $ sul prezzo NON aggiustato (barra «raw» del primo giorno: è quello che un operatore vede;
   l'aggiustato cambia con frazionamenti successivi). Valore scambiato = volume × prezzo medio del giorno (chiusura se manca), ≥ 20 milioni.
   Le barre usate per il resto sono aggiustate («all», come il caricatore).
6. **Numerazione dei giorni.** Giorno n = n-esimo giorno di borsa del calendario dello SPY contando il primo giorno come giorno 1. Se il titolo non
   ha la barra nel giorno esatto di entrata, la posizione si salta (prudente); se non ha la barra nel giorno di uscita (uscito dalla borsa) si
   esce alla sua ultima chiusura disponibile (per un fallimento è prudente: l'ultima chiusura è prima del crollo).
7. **«Primi 30 giorni di vita»** = primi 30 giorni di borsa dal giorno 1 (più giorni a costo alto: prudente). Variante 1: entrata al giorno 21
   (0,10%), uscita al giorno 250 (0,05%); variante 2: 0,05% e 0,05%; variante 3: 0,10% e 0,10%.
8. **Peso e limite.** 1/20 del capitale per il titolo e 1/20 per lo SPY, tenuti a 1/20 ogni giorno (rendimento del giorno = 1/20 × (SPY − titolo)
   per posizione); il capitale non investito non rende. Limite 20 posizioni aperte: al giorno di entrata si prendono per ordine alfabetico
   (stessa data) finché ce n'è posto; le altre si saltano.
9. **Prestito:** 10% l'anno / 365 × giorni di calendario fra la chiusura precedente e quella del giorno (3 per il lunedì), sul valore corto
   (1/20), per ogni giorno di posizione. Variante 3 (entrata all'apertura): 1 giorno nel giorno 2.
10. **Costi e rendimento del giorno dello scambio:** il costo si toglie dal rendimento del giorno in cui si scambia (entrata e uscita).
11. **Serie e confronto.** Serie giornaliera sul calendario SPY dal primo giorno di entrata della variante al 31 dicembre 2024, con zero nei giorni senza
    posizioni. Il confronto è lo SPY tenuto in TUTTI gli stessi giorni (aggiustato, senza costi): più duro di uno SPY tenuto solo quando c'è
    posizione. Beta e alfa: regressione dei rendimenti giornalieri sullo SPY, t dell'alfa con ritardi 20 (stessa correzione dell'esame).
12. **Sharpe delle altre famiglie (numero accanto, non ufficiale).** Le regole non danno la dispersione V delle prove: uso lo sconto di
    10 famiglie con V = 1/(giorni efficaci − 1) (varianza dello Sharpe sotto «nessun valore»), formula di Bailey e López de Prado. Solo informativo.
13. **«I 5 anni peggiori» e «ultimi 5 anni»:** rendimento annuo dei 5 anni solari più bassi; per 2020-2024 Sharpe, rendimento e t robusto a parte.
14. **Spin-off e cambi di simbolo:** non distinguibili con i dati comuni (scritto nelle regole per gli spin-off). Controllo a mano su alcuni casi
    noti (per esempio i cambi di nome famosi) e lo scrivo fra le anomalie; non tolgo nulla.
15. **Fattibilità (sezione sul periodo chiuso):** `vendibile_scoperto` e `facile_prestito` sono di OGGI, non del passato: li riporto come quota dei titoli
    presi solo a titolo informativo; non si usano per scartare titoli nel calcolo. Il periodo chiuso non si tocca.
16. **Dati:** solo barre giornaliere tramite `dati_comuni` (barre_alpaca / lo stesso caricatore a gruppi); solo fino al 31 dicembre 2024; un titolo
    uscito prima di aver finito la finestra resta con i giorni che ha.

Nessuna di queste scelte cambia di per sé l'esito atteso, salvo possibilmente la 1 (costi): vedi il controllo scritto sopra.
