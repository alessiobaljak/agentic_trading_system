# Prova 013: ambiguità chiuse prima di ogni rendimento

Ora di chiusura: 2027-01-01 12:24 UTC (orologio della macchina). Nessun rendimento era stato calcolato.

## Letture scelte
1. Giorno: data di Londra, solo dal lunedì al venerdì, 2016-2024. Orari convertiti in ora di Greenwich con l'ora legale di Londra.
2. Candela 15:00-16:00: apertura del primo minuto e chiusura dell'ultimo minuto presenti nell'ora; valida con almeno 40 minuti.
3. Mediana dei 60 giorni: i 60 giorni di calendario di scambio precedenti (il giorno del segnale escluso), almeno 40 con candela valida. I dati partono dal 2016: nelle prime settimane del 2016 non si opera.
4. Corpo uguale a zero: nessun segnale.
5. Ultimo giorno di scambio del mese (versione C): ultimo giorno di `calendario()` del mese.
6. Entrata: apertura del primo minuto presente fra le 16:05 e le 16:10 di Londra comprese.
7. Differenza fra i prezzi: la paga l'ordine di acquisto, alla sua ora (vale l'ultima sezione delle regole, non la "metà e metà" della scheda).
8. Spesa per 3: entro 5 minuti (compresi) dalle 8:30, 10:00, 14:00 di New York e dalle 13:45 e 14:15 di Francoforte, **tutti i giorni** (senza calendario delle notizie: più prudente) e tutti e due gli orari di Francoforte in tutti gli anni. L'ordine colpito paga in più due differenze e due scarti.
9. Protezione: distanza pari al corpo, dal prezzo d'entrata davvero pagato o ricevuto. Si controlla dal minuto d'entrata compreso fino al minuto d'uscita escluso. Se il minuto apre già oltre, si esce all'apertura, **con lo scarto contro** (più prudente).
10. Uscita: apertura del primo minuto presente dalle 17:00 di Londra in poi.
11. Posizione aperta oltre le 17:00 di New York: valutata alla chiusura di quel giorno, interessi di ogni notte.
12. Quote: min(0,5; 4 diviso il numero dei segnali del giorno nel gruppo), nota alle 16:00. Serie del conto = somma delle quote per il guadagno di ogni operazione.
13. Cambio in dollari del giorno prima, lo stesso per entrata e uscita: il guadagno in frazione non cambia.
14. Lettura 2 (le altre 20): stesse quote. Per la probabilità, decisione prudente: tre versioni (il suo Sharpe più quelli di B e C delle 28); accanto il conto con una versione sola.
15. Lettura 3 (una coppia alla volta): solo versione A, posizione 1 volta il conto, `sharpe_versioni` = gli Sharpe delle 48 coppie (vale l'ultima sezione delle regole).
16. Quota per valuta: somma del netto di tutte le operazioni che contengono la valuta, divisa per il netto totale (ogni operazione conta per due valute).
17. Differenza doppia: tutta la differenza (ricarico compreso) moltiplicata per 2, anche nel prezzo d'entrata e nella protezione.
18. "Prima delle spese": stesse operazioni e stesse uscite, prezzi senza differenza e scarto.

## Dove sta ogni spesa della scheda
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita | `spese.differenza` sull'ordine di acquisto (motore.py) |
| Ricarico dell'intermediario 0,01% | già dentro `spese.differenza` |
| Scarto di ogni ordine a mercato o stop | `spese.scarto` su entrata e uscita |
| Notizie e salti, per 3 | lettura 8; salti: apertura del minuto (lettura 9) |
| Interessi della notte, margine compreso, notte tripla | `spese.notte`, solo se si passa le 17:00 di New York |
| Lira turca, interesse pagato più alto di 20 punti | conto accanto, solo per notti con lire vendute |
| Singapore | stima già dentro `tassi.csv` |
| Interessi sui contanti fermi | non contati |
