# Prova 042: letture chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 06:50 UTC, prima di scaricare le differenze e prima di calcolare qualunque rendimento. Regole al salvataggio 11a0bb32.

## Letture
1. **Periodo**: dal 30 maggio 2000 al 31 dicembre 2015. La serie ha un numero per ogni giorno lunedì-venerdì senza 25 dicembre e 1° gennaio; un'operazione del 25 dicembre si somma al giorno dopo. Il 2000 (parziale) conta come uno dei 16 anni.
2. **Giorni di scadenza**: come nella versione B della 001 (il 5, 10, 15, 20, 25 spostati al giorno lavorativo precedente, più l'ultimo giorno lavorativo del mese, senza doppioni).
3. **Entrata e uscita**: entrata al primo minuto fra l'ora prevista e 5 minuti dopo (compresi); la vendita si fa solo se c'è stata la compra e se il prezzo di chiusura della compra arriva entro 5 minuti dalle 9:55; uscite al primo prezzo dall'ora prevista in poi.
4. **Lato del prezzo**: stessa formula per tutti gli anni (chi compra paga prezzo per (1 + differenza), chi vende riceve il prezzo), anche dove i minuti sono il prezzo di acquisto. Maggio 2009 si calcola e si segnala.
5. **Guadagno**: in frazione del valore, diviso per il prezzo di uscita (il guadagno è in yen, il conto in dollari). «Prima delle spese» = solo il movimento.
6. **Differenza di quegli anni**: marzo di ogni anno (giugno 2000), media per giorno della settimana e ora di New York; per ogni anno vale il più alto fra la sua cella e la mediana dei 16 anni di quella cella; una cella che nessun anno ha prende il massimo delle mediane (come lo strumento comune). Si legge all'ora di New York in cui si compra.
7. **Ultimo giorno di calendario del mese** (dato cinese): ogni tratto ha un ordine alle 9:55, quindi per tutti e due i tratti la differenza del mercato del giro va per 3 (lettura più cara, identica alla 001) e lo scarto del solo ordine delle 9:55 va per 3. La commissione mai.
8. **Vecchia spesa** (accanto): ricarico 0,010% al posto di 0,007%, e a fine mese tutta la differenza (mercato più ricarico) per 3. **Differenza doppia**: solo la parte del mercato per 2. **Senza scarto**: scarto zero.
9. **Controllo dell'orologio**: periodi 2000-2003, 2004-2007, 2008-2011, 2012-2015, ognuno diviso in estate e inverno di New York (8 caselle); giorni lavorativi giapponesi; il minuto con l'ampiezza media più grande fra le 9:45 e le 10:05 deve essere 9:54, 9:55 o 9:56 in tutte e otto.
10. **Condizione 2**: media del movimento per operazione, compra e vendi separati, ognuna almeno 2,0 punti base.
11. **Condizione 3**: per ogni giorno la somma del movimento dei tratti fatti quel giorno; media dei giorni di scadenza contro media degli altri giorni lavorativi giapponesi dello stesso periodo, con le stesse regole di entrata; t semplice a due campioni con varianze diverse. Accanto, senza decidere, lo stesso solo sui giorni con tutti e due i tratti.
12. **Condizioni 1 e 4**: guadagno positivo = somma dei giorni positiva e conto composto sopra 1; un anno è in perdita se lo è la somma oppure il conto composto (come l'esame comune). L'esame comune a t e probabilità qui non si applica: le regole scrivono le loro quattro condizioni.
13. **Versioni**: due, A (sola compra) e B (compra e vendi, quella giudicata). Gli scenari di spesa accanto sono righe del registro marcate «accanto», non versioni nuove.
14. **Dieci giorni migliori**: somma dei loro guadagni netti divisa per la somma di tutti i giorni, e il conto composto senza di loro.

## Dove sta ogni spesa della scheda del mercato
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita | `prova.py`, funzione `giro`: tabella misurata sul 2000-2015 (`differenze.py`), dentro il prezzo di chi compra |
| Commissione 0,007% per giro | `giro`: `spese.RICARICO` aggiunto dopo l'eventuale moltiplicazione, mai triplicato |
| Scarto 0,002% per ordine | `giro`: `spese.scarto("USDJPY")`, sull'ordine di acquisto e su quello di vendita |
| Notizie forti per 3 | solo il dato cinese di fine mese scritto nelle regole. Le altre ore fisse della scheda (New York 8:30, 10:00, 14:00; Londra 7:00, 9:30, 12:00; Francoforte 13:45 o 14:15) non cadono mai entro 5 minuti dai tre ordini di Tokyo: il programma lo conta |
| Allargamento 16:55-17:00 di New York | nessun ordine cade lì: il programma lo conta |
| Interessi della notte | nessuna posizione passa le 17:00 di New York: il programma lo conta e si ferma se succede (`tassi.csv` comincia a fine 2015) |
| Lira turca, cambi legati | non c'entrano (solo dollaro-yen) |

## Nota sugli strumenti
`scarica.differenze` scrive di suo nella cartella comune: nel mio programma la cartella di destinazione (`scarica.DATI`) è puntata, solo in memoria, su `forex/ricerca/dati/p042/`. Gli archivi grezzi restano in memoria e non toccano il disco. Nessuno strumento comune è modificato.

## Aggiunte delle 06:53 UTC (sempre prima di ogni rendimento)
15. **Giorni che l'archivio non ha**: in marzo 2002 gli archivi degli scambi (e i minuti) non hanno giovedì né venerdì (anche aprile 2002: il «mese dopo» non aiuta). Per quella cella vale la media dell'anno alla stessa ora sui giorni di New York presenti da lunedì a giovedì, mai sotto la mediana dei 16 anni («la media dell'anno a quell'ora»).
16. **Prova ferma, punto non chiuso da me**: fino all'inizio di aprile 2009 negli archivi degli scambi le due colonne dei prezzi sono invertite e `scarica.differenze` dà differenze negative (2004: metà mese). La proposta (larghezza senza segno, scambio per scambio) è in `/home/user/agentic_trading_system/forex/ricerca/prova_042/RISULTATI.md`: la decide la sessione principale.

## Aggiunte delle 06:56 UTC (sempre prima di ogni rendimento)
17. **Punto 16 chiuso dalla sessione principale** (aggiunta alle regole delle 06:55, strumento comune corretto). Le 16 tabelle rifatte con lo strumento corretto coincidono con quelle della diagnosi (scarto massimo zero su media, mediana e 90° percentile).
18. **Spese di oggi raddoppiate** (lettura che non decide): per giorno della settimana e ora di New York, media dei 108 mesi 2016-2024 della tabella comune delle differenze di mercato, per 2; a fine mese per 3 come nella lettura che decide; commissione e scarto invariati.
19. **Scarto a fine mese**: va per 3 sull'ordine delle 9:55, che in tutti e due i tratti è una vendita (chiusura della compra, apertura della vendita). La commissione di questa prova non si moltiplica mai.
