# Prova 075: letture delle regole, chiuse prima di ogni rendimento

Scritto il 2 gennaio 2027 alle 11:01 UTC, sul commit 3f7c1ffa. Nessun rendimento era ancora stato calcolato. Il file delle regole non è stato toccato.

## Segnale
1. Le «470 settimane di segnale» sono i venerdì dal 1° gennaio 2016 al 27 dicembre 2024, scambiati nei 470 lunedì dal 4 gennaio 2016 al 30 dicembre 2024. Il 2015 è solo storia.
2. Blocco di 5 minuti: si toglie se il suo inizio cade fra le 16:00 e le 17:59 di New York. Il rendimento appartiene al giorno di scambio del secondo dei due blocchi.
3. La settimana va da lunedì a venerdì dei giorni di scambio. Settimana non valida (meno di 800 rendimenti): coppia ferma quella settimana, e la settimana non entra nella mediana. «Supera la mediana» = strettamente maggiore.
4. Versione B: il punteggio di una valuta è la media di S sulle coppie valide di quella settimana. A parità decide l'ordine alfabetico. Nessuna soglia. Le 4 coppie sono ciascuna delle 2 valute basse comprata contro ciascuna delle 2 alte.
5. Versione C: «terzo più alto» = |S| strettamente maggiore del quantile a due terzi dei 250 giorni validi precedenti (quello corrente escluso, almeno 125). Giorno non valido o debole: posizione chiusa alle 8:05 del giorno di scambio dopo. Il segnale del venerdì si scambia il lunedì. Se il segno resta, non si chiude e non si riapre. Se il prezzo delle 8:05 manca, la posizione resta fino alla decisione successiva (nessun recupero nei giorni dopo per la decisione persa: ne arriva una nuova).

## Entrata, uscita, quote
6. «Alle 8:05 di Londra entro 5 minuti»: apertura del primo minuto presente fra le 8:05 e le 8:10. In A e B, se manca, si riprova nei giorni dopo della stessa settimana.
7. La quota si fissa quando la posizione si apre (3/28, o 0,75, del conto delle 17:00 del giorno prima) e non si ritocca finché il segno resta: nessun ribilanciamento. La leva massima raggiunta si scrive.
8. Controllo sulle altre 20 coppie: 3/20 del conto per coppia (stesso tetto di 3 volte del gruppo principale).
9. Coppia da sola: posizione pari a 1 volta il conto, tutte le 48 con le regole della versione A.
10. Fine 2024: le posizioni aperte si valutano all'ultimo prezzo prima delle 17:00 di New York e, per prudenza, pagano anche la chiusura (scarto, e differenza per chi è venduto).
11. Posizioni aperte di giorno in giorno: valutate sul prezzo di vendita delle 17:00; chi è venduto paga la differenza alla chiusura, come dicono le regole.
12. Cambio in dollari: l'ultimo prezzo delle coppie col dollaro al momento in cui si conta (esecuzione alle 8:05, o le 17:00). Nella perdita minuto per minuto dentro il giorno si usa il cambio della sera prima.

## Dove sta ogni spesa di forex/README.md
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, per coppia, mese, giorno e ora | `spese.differenza` in `motore.py`, una volta per giro, all'ora in cui si compra |
| Allargamento fra le 16:55 e le 17:00 | già dentro `spese.differenza` |
| Commissione 0,007% a giro | già dentro `spese.differenza`, mai triplicata |
| Scarto di ogni ordine a mercato | `spese.scarto`, a ogni apertura e chiusura |
| Notizie forti (spesa e scarto per 3) | funzione `forti` in `motore.py`: ore fisse del README e riunioni di `banche_centrali.csv` (ora del posto di ogni banca), finestra di 5 minuti; il numero di ordini toccati si scrive |
| Interessi della notte con notte tripla (mercoledì; giovedì per USDCAD e USDTRY) | `spese.notte`, una per ogni sera di giorno di scambio con la posizione aperta, sul valore di quella sera; non si contano il 25 dicembre e il 1° gennaio |
| Margine dell'intermediario | dentro `spese.notte`; scritto a parte come metà di (comprata + venduta) |
| Lira venduta (interesse pagato più alto di 20 punti) | solo dove c'è la lira (controllo delle 20 e coppia da sola): `motore.py`, conto a parte |
| Interessi sui contanti fermi | non si contano (README) |
| Differenza doppia | conto a parte: tutta la differenza per 2 |
| Guadagno nella seconda valuta riportato in dollari | `motore.py` |
| Ordini a limite, protezioni, obiettivi | non ce ne sono in questa prova |
