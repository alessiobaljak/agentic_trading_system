# Prova 033: letture chiuse prima di ogni rendimento

Scritte il 1° gennaio 2027 alle 14:52 UTC, prima di ogni calcolo sui prezzi. Commit delle regole: fc1ba920.

## Dati e segnale
1. Prezzo delle 11:59: chiusura dell'ultimo minuto che comincia fra le 11:30 e le 11:59 di New York.
2. Giorni: quelli di calendario() (lun-ven senza 25 dicembre e 1° gennaio); per la prima finestra gli stessi giorni dal 1° luglio 2015. Giorno valido = tutte le valute del gruppo.
3. Deviazione e varianza di z con divisore n-1. Rendimenti dei fattori non centrati (i pesi v/dev applicati ai rendimenti grezzi). X = 60 residui sommati; X(t) su X(t-1) sui 59 passi, con costante.
4. Con la costante nella regressione la somma dei residui finisce a zero: s = -m/q. La regola è scritta così ed è quella della fonte: si esegue alla lettera.
5. Se b non è fra 0 e 0,967 per una valuta con posizione aperta: non si chiude per s, vale solo il limite dei 20 giorni.
6. Giorno senza segnale: nessuna decisione, nemmeno la scadenza dei 20 giorni (si esegue al primo giorno di decisione dopo). 20 giorni = 20 giorni di calendario() dopo quello di apertura.

## Esecuzione
7. Prezzo delle 12:05: apertura del primo minuto che comincia alle 12:05 o dopo. Aperture solo se TUTTE le coppie del gruppo ce l'hanno entro le 12:09; chiusure di ogni coppia al primo prezzo dopo.
8. Le posizioni sono quantità di valuta fissate all'apertura (quota in dollari = 0,5 volte il conto alle 17:00 precedenti, al prezzo di esecuzione). La copertura è su tutte le valute del gruppo, compresa la stessa della gamba principale (si somma).
9. Prima le chiusure, poi le aperture in ordine di |s|; una che porta la somma dei valori assoluti delle coppie oltre 4 volte il conto si salta e si prova la successiva.
10. B: fattore = media semplice dei nove rendimenti (peso 1/9), stessa regressione con un solo fattore.
11. Conto composto. Serie = guadagno del giorno diviso il conto della sera prima. Alla fine del 2024 le posizioni aperte restano valutate, non chiuse.

## Dove sta ogni spesa (programma motore.py)
* Differenza: spese.differenza su ogni acquisto della coppia netta, all'ora di esecuzione (moltiplicata per 2 solo nella lettura "differenza doppia"). Il ricarico 0,01% e l'aggiunta 16:55-17:00 sono dentro la funzione.
* Scarto: spese.scarto su ogni ordine netto (0,002% o 0,01%).
* Notizie: differenza e scarto per 3 se l'esecuzione è entro 5 minuti (prima o dopo) dalle ore della scheda (8:30, 10:00, 14:00 New York; 7:00 dal 2020, 9:30 prima, 12:00 Londra; 13:45 o 14:15 Francoforte) o da una riunione di banca_centrali.csv.
* Interessi: spese.notte sulla posizione netta di ogni coppia alle 17:00 (margine, notte tripla del mercoledì e del giovedì dentro la funzione). Pagati e incassati contati separati per coppia e giorno.
* Lira +20 punti (lettura a 16): 0,20/360 per notte (tripla come le altre) sulle posizioni comprate in USDTRY.
* Ordini in attesa, protezioni, obiettivi, candele di ore: non ci sono in questa prova.
* Acquisti fra le 16:55 e le 18:00: la regola della scheda riguarda gli ordini in attesa; un ordine a mercato eseguito lì (solo chiusure in ritardo) paga la differenza della tabella.

## Letture in più
12. 16 valute: stessa regola A con fattori, giorni validi e copertura sulle sedici.
13. Coppia da sola: fattori dalle nove valute; giorni validi = nove valute più il prezzo delle 11:59 della coppia (rendimenti di coppia e fattori sugli stessi giorni). Rendimento = logaritmo del prezzo della coppia. Posizione 1 volta il suo conto; apertura solo se la coppia ha il prezzo entro le 12:09. Cambio della seconda valuta del giorno prima.
14. Probabilità: versioni = Sharpe di A, B, C. Per le 16 valute e per il paniere delle 48: A, B, C più la lettura stessa. Per la coppia sola: tutte le 48.
15. "Quota per valuta": per la valuta della posizione (gambe e coperture insieme) e, accanto, per coppia.
