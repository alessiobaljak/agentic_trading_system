# Prova 068: letture chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 10:14 UTC, prima di qualunque calcolo.

## Segnale
1. Candela di 5 minuti: dalle 04:00 di New York (B: 21:00); l'ultima finisce alle 16:00; vale con almeno un minuto.
2. L'uscita dal campo resta aperta finché non c'è il rientro o una chiusura oltre il lato opposto; altre chiusure dallo stesso lato non la fanno ripartire. Per la versione C i 75 minuti si contano dalla fine della prima candela chiusa fuori alla fine della candela del rientro (annullato se più di 75); dopo l'annullamento si riparte da capo.
3. I segnali nascono senza guardare le posizioni; il segnale è buttato se alla sua ora la posizione precedente della stessa coppia non è ancora uscita (un'uscita nel minuto m libera per i segnali dopo m).
4. Versione B: il campo comincia alle 17:00, dove il prezzo di vendita è distorto. Per la scelta fissa del README sul prezzo di mezzo, tutti i prezzi del **segnale** di B (campo, candele, E, C) sono di mezzo, prezzo x (1 + differenza/2), senza moltiplicatore delle notizie. A e C usano il prezzo di vendita. Per B il "giorno" è il giorno di scambio (da lunedì a venerdì, campo la sera prima).

## Entrata e uscita
5. Entrata: apertura del primo minuto con inizio in [fine candela, fine candela + 5 minuti).
6. "Prezzo di apertura già oltre la protezione o l'obiettivo": si guarda il prezzo di apertura dei dati (vendita). Se chi vende entra e il prezzo di acquisto è già oltre la protezione (ma quello di vendita no), l'operazione si fa e si chiude subito all'apertura sul prezzo di acquisto (lettura prudente: conta la perdita). Quante sono si scrive.
7. Protezione di chi ha venduto: scatta se massimo x (1 + differenza) arriva a E; si paga E (o l'apertura di acquisto se già oltre) più lo scarto. Di chi ha comprato: minimo <= E; si riceve E (o l'apertura) meno lo scarto. Obiettivo: superato di almeno lo scarto, si prende il livello.
8. Alle 16:50: apertura del primo minuto dalle 16:50 in poi, a mercato. Se passano le 17:00 si conta la notte e la posizione si valuta alle 17:00 all'ultimo prezzo. Le uscite slittate si contano a parte.

## Quote e conti
9. Valore = minore fra 0,00005 / (|E - C| / C) e 0,10, in volte il conto al momento (serie composta giorno per giorno). Coppia da sola: 1 volta il conto.
10. Guadagno in dollari: come `dati.guadagno`, con il cambio della seconda valuta al minuto dell'entrata e dell'uscita.
11. "Prima delle spese": stesso calcolo rifatto con differenza, commissione, scarto e interessi a zero. "Differenza doppia": calcolo rifatto con la differenza (commissione compresa) per due. Il conto senza le protezioni sotto 2 differenze toglie le operazioni dal calcolo netto, senza rifarlo (solo informazione).
12. Esame del gruppo: 28 coppie, sharpe delle tre versioni. Coppia da sola: esame con gli sharpe delle 48 coppie della versione A. Le altre 20 e le 48 insieme: stesso esame, solo per informazione. `serie_coppie_A.csv.gz` è la serie di ogni coppia da sola (1 volta il conto).
13. I quattro giorni: il 15 gennaio 2015 è fuori dal 2016-2024 ma è chiesto dalle regole ("accanto, senza decidere"): si calcola solo quel giorno, con i minuti del 2015 e le differenze di gennaio 2016. Non entra in nessuna serie.
14. Lira turca: si riporta a parte il conto con l'interesse di 20 punti più alto per chi compra USDTRY o EURTRY.

## Dove sta ogni spesa del README
| Spesa | Dove, in `forex/ricerca/prova_068/motore.py` |
|---|---|
| Differenza fra acquisto e vendita (tabella, con la maggiorazione 16:55-17:00) | `spese.differenza` a ogni minuto: entrata di chi compra, uscita di chi vende (livelli e mercato) |
| Commissione 0,007% a giro | dentro `spese.differenza` |
| Scarto 0,002% / 0,01% | `spese.scarto` su entrata, protezione e chiusura a mercato; non sull'obiettivo (lì serve il superamento) |
| Notizie forti per 3 (differenza di mercato e scarto, non la commissione) | maschera `forti`: ore fisse del README ogni giorno (da h a h+5 minuti compresi) e riunioni di `banche_centrali.csv`, su tutte le coppie |
| Interessi della notte | `spese.notte` per ogni 17:00 di New York attraversata |
| Lira turca più cara | voce 14, conto a parte |
| Niente acquisti in attesa 16:55-18:00 | nessun ordine resta dopo le 16:50; le uscite slittate sono a mercato |
