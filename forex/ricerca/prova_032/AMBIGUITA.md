# Prova 032: letture chiuse prima di ogni rendimento

Scritte il 2027-01-01 alle 14:52 UTC. Nessun rendimento calcolato o guardato prima di quest'ora.

## Letture delle regole
1. Giorni: lunedì-venerdì. Il "giorno di scambio precedente" di P0 è il giorno lun-ven prima (anche se è di festa): se lì manca il prezzo, il giorno è saltato. Il 25 dicembre e il 1° gennaio, se ci fosse un'operazione, si sommano al giorno di calendario() successivo.
2. P0: chiusura dell'ultimo minuto che comincia fra le 14:30 e le 14:59 di New York. P1: chiusura dell'ultimo minuto che comincia fra le 8:10 e le 8:14.
3. Entrata: apertura del primo minuto che comincia fra le 8:20 e le 8:24. Uscita: apertura del primo minuto che comincia dalle 15:00 in poi, quando c'è.
4. Soglia: quantile 2/3 (interpolazione lineare) dei D dei 60 giorni validi precedenti; si opera solo se D è strettamente sopra. Giorno valido = P0 e P1 presenti per tutte le 7 valute (per la coppia da sola: per quella coppia). La storia usa anche il 2014 (serve solo al 15 gennaio 2015) e il 2015.
5. Versione C: il filtro è uno solo per il giorno (D prima contro ultima); le due coppie si aprono ciascuna a 1,5 volte; se a una manca il prezzo, l'altra resta a 1,5 volte.
6. Finestre "per 3": da 5 minuti prima a 5 minuti dopo, estremi compresi ("entro 5 minuti"), attorno alle ore fisse della scheda e alle riunioni di banche_centrali.csv. Lettura più cara: da luglio 2022 le 8:20 di New York (14:20 di Francoforte) cadono dentro la finestra delle 14:15. Il rapporto dice quante operazioni tocca e quanto costa.
7. Valuta del guadagno: cambio del giorno prima sia all'entrata sia all'uscita (stesso giorno: il rapporto vale 1).
8. Quota per valuta: metà del risultato di ogni operazione a ciascuna delle due valute.
9. Perdita dentro il giorno: minuto per minuto sul peggiore fra minimo (comprati) o massimo (venduti) di ogni minuto, con le spese di chiusura; per la versione C si sommano le due coppie minuto per minuto.
10. Coppia da sola: |x| sopra il quantile 2/3 dei suoi 60 giorni validi precedenti; lato contrario al segno di x; 1 volta il conto. Panieri a quote uguali (28, 20, 48): media giornaliera delle serie. Per l'informazione sull'esame dei panieri si contano 6 prove (3 versioni e 3 panieri); per le coppie da sole le 48.
11. serie_coppie_A.csv.gz = contributo di ogni incrocio alla serie A (le 28 colonne sommate danno serie_A). Le coppie da sole vanno in serie_coppie_sole.csv.gz.
12. Differenza doppia: raddoppia la sola differenza fra i prezzi (ricarico compreso), non lo scarto.

## Dove sta ogni spesa della scheda (calcola.py, funzione operazioni)
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, mese/giorno/ora, ricarico 0,01% compreso, allargamento 16:55-17:00 | spese.differenza, all'ora in cui si compra (entrata se comprata, uscita se venduta) |
| Scarto di ogni ordine a mercato | spese.scarto, su entrata e uscita |
| Notizie e salti: per 3 | funzione tripla: moltiplica differenza e scarto |
| Interessi della notte (margine compreso, notte tripla) | spese.notte, solo per le uscite dopo le 17:00 |
| Interesse più caro per chi vende lire | solo nelle coppie da sole con lire: nessuna notte prevista, se ce ne fosse una si segnala |
| Contanti fermi | non si contano |
| Ordini in attesa, protezioni, obiettivi | non ce ne sono |
