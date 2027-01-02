# Prova 059: ambiguità chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 08:45 UTC (regole salvate in git, ultimo salvataggio del repository e6ec4a2a). Nessun rendimento calcolato prima di questo file.

## Letture scelte
1. **Giorni**: i giorni del segnale sono quelli del calendario comune (lunedì-venerdì, senza 25 dicembre e 1° gennaio), data di New York. Il prezzo del giorno è la chiusura dell'ultimo minuto che comincia fra le 09:00 e le 10:59. Media di 200, massimo e minimo di 7, media di 5 e indicatore di forza si contano sui soli giorni che hanno quel prezzo.
2. **Entrata**: apertura del primo minuto che comincia fra le 11:00 e le 11:05 comprese. **Uscita di regola**: apertura del primo minuto dalle 11:00 in poi del giorno del segnale di uscita (se quel giorno non ce n'è, il primo dei giorni dopo). Il segnale di uscita si guarda dal giorno dopo l'entrata.
3. **Protezione**: la distanza 5 A parte dal prezzo di entrata: per chi compra il prezzo pagato senza lo scarto (vendita + differenza), per chi vende il prezzo ricevuto senza lo scarto (vendita). Chi ha comprato si guarda sul prezzo di vendita, chi ha venduto sul prezzo di acquisto (vendita per 1 + differenza di quel minuto). Vale dal minuto dell'entrata. Se il minuto apre oltre il livello si esce all'apertura. A usa i 20 giorni di scambio (17:00-17:00, almeno 600 minuti) finiti prima del giorno dell'entrata.
4. **Rientro**: si può entrare solo se la data di New York dell'entrata è successiva alla data di New York dell'ultima uscita di quella coppia. Nel giorno di un'uscita non si entra, nemmeno nell'altro verso.
5. **Massimo e minimo insieme** (sette prezzi tutti uguali, solo versione B): non si entra.
6. **Versione C**: forza a 2 giorni con la media di Wilder, avviata con la media semplice delle prime due variazioni; soglie strette (sotto 10, sopra 90); media di 5 giorni con oggi compreso; uscita strettamente sopra (sotto per chi ha venduto). Anche B e C chiedono 200 prezzi di storia (la regola del prezzo mancante vale per tutte).
7. **Fine del periodo**: il 31 dicembre 2024 non si entra; le posizioni aperte si chiudono alle 11:00 di quel giorno con tutte le spese.
8. **Limiti di quota e leva**: si guardano al momento dell'entrata, con i valori in dollari delle posizioni alla loro apertura e il conto delle ultime 17:00. Le uscite delle 11:00 liberano posto prima delle entrate. Fra entrate della stessa ora, ordine alfabetico.
9. **Gruppi accanto** (altre 20, tutte le 48): stesse quote, stessi limiti, stesse tre versioni; nella probabilità contano le tre versioni. **Coppia da sola**: solo la versione A, posizione di 1 volta il conto; nella probabilità contano tutte le 48.
10. **15 gennaio 2015**: la media di 200 giorni ha bisogno dei prezzi del 2014 (già scaricati). Si usano solo per il conto a parte di quel giorno, senza interessi e con le differenze di gennaio 2016.
11. **Notti**: si contano i giorni del calendario comune; le notti del 25 dicembre e del 1° gennaio non si contano (scheda del mercato). Un'operazione chiusa in quei giorni si somma al giorno dopo.
12. **Valutazione**: posizioni aperte al prezzo di vendita delle 17:00 (ultimo prezzo, anche vecchio se il giorno ha buchi), convertite col cambio del giorno di calendario prima.
13. **Lira turca**: per le coppie e i gruppi che la contengono si riporta anche il conto con 20 punti l'anno in più pagati da chi compra USDTRY o EURTRY.

## Dove sta ogni spesa della scheda del mercato
| Spesa | Dove nel calcolo |
|---|---|
| Differenza fra acquisto e vendita, una per giro, all'ora in cui si compra | `spese.differenza` in `calcolo.py`: al minuto dell'entrata per chi compra, al minuto dell'uscita per chi ha venduto (anche se esce con la protezione) |
| Commissione 0,007% per giro | dentro `spese.differenza`; mai triplicata |
| Allargamento fra le 16:55 e le 17:00 | dentro `spese.differenza` |
| Scarto di ogni ordine a mercato o a stop | `spese.scarto` in entrata e in uscita |
| Per 3 alle notizie (differenza del mercato e scarto) | 5 minuti prima e dopo le riunioni di `banche_centrali.csv` **e** le ore fisse della scheda (8:30, 10:00, 14:00 di New York; 7:00 dal 2020, 9:30 prima, 12:00 di Londra; 13:45 o 14:15 di Francoforte). Le regole dicono che le entrate delle 11:00 non cadono in quelle ore; le protezioni e le uscite in ritardo possono caderci, quindi si applicano (lettura più prudente) |
| Interessi di ogni notte, mercoledì triplo, giovedì per USDCAD e USDTRY, margine dell'intermediario nei due versi | `spese.notte`, una per ogni notte tenuta |
| Lira turca, interesse più alto di 20 punti | conto a parte (punto 13) |
| Prezzo di acquisto per le protezioni di chi ha venduto | punto 3 |
| Ordini a limite fra le 16:55 e le 18:00 | non ce ne sono |
