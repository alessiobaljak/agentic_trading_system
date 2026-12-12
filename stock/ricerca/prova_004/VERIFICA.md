# Prova 4: verifica delle regole (ambiguità e come le chiudo), scritta PRIMA del calcolo (12 dicembre 2026)

Regole committate (il file è pulito in git). Scelta sempre la lettura più prudente. Nessuna cambia l'esito in modo prevedibile: dove
può spostare un numero lo dico. Il calcolo non è ancora stato lanciato quando scrivo.

1. **Aggiustamento**: le barre di Alpaca con «all» hanno già apertura, massimo, minimo e chiusura aggiustati. «Apertura × (chiusura
   aggiustata / chiusura)» sarebbe un doppio aggiustamento. Chiuso: si usano le barre così come sono, senza moltiplicare. Volume grezzo
   come da regole (Alpaca «all» non lo cambia in modo che io possa verificare: si usa quello del file).
2. **Universo e inizio**: l'elenco mensile comincia a febbraio 2016 e i prezzi a gennaio 2016. Con 60 giorni di storia richiesti i primi
   segnali sono ad aprile 2016. La lista del mese del venerdì di segnale decide chi c'è (anche se l'ingresso è nel mese dopo): nessuno
   sguardo nel futuro. Chiusura al venerdì almeno 5 $ (la chiusura del segnale, nota all'ordine).
3. **Calendario**: giorni di borsa = le date di SPY (Alpaca). Il «venerdì» è l'ultimo giorno di borsa della settimana di calendario. Il
   rendimento della settimana usa la chiusura di 5 giorni di borsa prima (calendario di SPY); un titolo senza barra in uno dei due giorni
   non è candidato (niente riempimento per il segnale).
4. **Uscita nelle settimane corte**: si esce all'apertura del giorno di ingresso della settimana dopo (quindi 4 giorni se c'è una festa).
5. **Mosse giornaliere**: ingresso all'apertura del primo giorno; lunedì rendimento = (notte dalla chiusura precedente all'apertura delle
   vecchie posizioni) + (costi) + (apertura-chiusura delle nuove); poi chiusura su chiusura. Il capitale totale E segue le posizioni a
   quantità fisse (i pesi si spostano dentro la settimana). Contanti senza interesse.
6. **Pesi dopo il rinvio**: a ogni ribilanciamento ogni titolo scelto torna all'1% di E (50 lunghi, 50 corti). Per un titolo che resta nello
   stesso lato le regole dicono «non si scambia e non si paga il costo»: più prudente e più semplice pagare il costo sulla differenza
   reale fra quantità vecchia e nuova (il piccolo scarto dovuto alla deriva). Scelto questo: è un costo in più, non in meno.
7. **Titolo che non ha la barra**: se manca la barra di apertura del giorno di ingresso, il titolo non si compra (contanti). Se esce dalla borsa
   durante la posizione: si tiene l'ultima chiusura disponibile (nessun guadagno né perdita dopo) fino all'uscita, che avviene a
   quell'ultimo prezzo. Contati e scritti nelle anomalie. Nessun rendimento di un delisting reale (fallimento) è noto dai dati: limite.
8. **Costi**: categoria «le 100 più scambiate» = le prime 100 per mediana a 60 giorni di (volume × prezzo medio) fra i membri al venerdì di
   segnale; chi non è membro o non ha 60 giorni è «altre». Tutti gli scambi sono alle aste (apertura): metà costo (0,01% / 0,025%).
   Tassa SEC 0,00206% sul valore venduto: uscite dei lunghi e ingressi dei corti (più la parte venduta degli aggiustamenti dei lunghi,
   le coperture dei corti no). Prestito 3% annuo × valore corto a fine del giorno prima × giorni di calendario fino al giorno dopo (il
   venerdì conta 3 giorni; la notte vecchia paga il lunedì). Nessun titolo «difficile da prendere in prestito» ha tariffa più alta:
   limite scritto (i titoli nuovi o piccoli possono costare di più: ottimistico).
9. **Variante 2 («notizia»)**: un titolo è escluso se in uno dei 5 giorni della settimana il volume ≥ 3 × la mediana dei 60 giorni di borsa
   PRIMA di quel giorno (il giorno stesso non entra nella mediana). Esclusione prima della classifica, sia lunghi che corti.
10. **Variante 3**: deviazione standard dei rendimenti giornalieri di SPY (chiusura su chiusura) su 20 giorni fino al venerdì, confrontata con
    la mediana dei 252 valori della stessa misura dei giorni PRIMA (esclusi il venerdì). Letto prudente: serve la finestra piena di 252
    valori, quindi le settimane fino a circa 272 giorni dall'inizio sono fuori. Settimana fuori = obiettivo zero: le posizioni aperte si chiudono
    all'apertura dopo (con costi) e poi contanti a zero. Serie continua dal primo giorno come le altre varianti, ma il confronto con lo
    SPY e gli anni si calcolano sui giorni della serie dall'inizio dei dati della variante 1 (giorni fuori a zero inclusi, scritto).
11. **Parità**: ordine alfabetico, a pari rendimento si prende prima il simbolo alfabeticamente (per i lunghi e per i corti).
12. **Esame**: si usa `prova_001/esame.py` senza cambiarlo. Giorni 252 l'anno, ritardi 20 e controllo a 65, soglia 0,80, t≥3, tutti gli anni
    positivi (anche parziali). Il «passa» di `esame()` guarda anche lo Sharpe più alto dello SPY; in più, come dicono le regole, chiedo
    probabilità di battere lo SPY ≥ 0,80 (quella della funzione `esame`, soglia = Sharpe dello SPY) **e** beta in [−0,3; +0,3]. Le
    regole parlano di «differenza sopra zero»: calcolo anche la probabilità sulla serie delle differenze giornaliere (variante − SPY) e
    la scrivo accanto; il verdetto usa la più severa delle due.
13. **Famiglie nel registro (10)**: non calcolabile senza gli Sharpe delle altre famiglie (non devo leggerli). Non scritto; non cambia il
    verdetto (che vale con una famiglia).
14. **Alfa e beta**: regressione dei rendimenti giornalieri della variante su quelli di SPY (chiusura su chiusura, stessi giorni); t
    dell'alfa semplice e con ritardi 20 (Newey e West). Le «anni peggiori» sono i 5 anni solari con rendimento più basso (composto).
15. **Seme**: nessun caso; risultato ripetibile dal commit. «Serie piccole»: non si salvano prezzi.
16. **Controlli dati**: si contano buchi (giorni di SPY senza barra dentro la vita di un titolo), aperture a zero o negative, salti
    oltre il 40% in un giorno (chiusura su chiusura). Si scrivono, non si tolgono.
