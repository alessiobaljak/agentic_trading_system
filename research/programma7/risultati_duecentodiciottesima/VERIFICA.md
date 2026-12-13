# Verifica della prova 218 (13 dicembre 2026) - ESITO: FERMA, un'ambiguita' che cambia i numeri

## Bloccante
Le regole chiedono l'interesse aperto **in monete** (`sum_open_interest`), media dei 288 valori di ogni giorno UTC, giorni con meno di 200 valori = mancanti.
`research.programma6.undicesima.pannello_metrics` (file `research/data/p6m/<SIMBOLO>.pkl`, colonne verificate su BTCUSDT: oi_valore_fine,
count_toptrader_long_short_ratio, sum_toptrader_long_short_ratio, count_long_short_ratio, sum_taker_long_short_vol_ratio) da' solo l'interesse aperto **in dollari**
e solo **l'ultimo valore del giorno** (`oi_valore_fine`), non la media dei 288 e non le monete. Nemmeno i file della 185 (`p7oi`) servono: tengono il dollaro delle 00:00.
Copertura del pannello: 264 monete su 685 con almeno un valore; dal 3 gennaio 2022 tutti i 1094 giorni hanno almeno 60 monete. Il problema non e' la copertura ma il tipo di dato.
Le regole dicono perche' contano le monete: i dollari salgono col prezzo (il segnale diventerebbe il momento).
Non eseguo nessuna sostituzione (dollaro diviso per prezzo di chiusura = monete ultime del giorno, non la media: numeri diversi, scelta non mia).

## Letture minori (non cambiano i numeri, le scelgo io)
1. Universo e motore: come la 214 (pannello_sviluppo, te.pannello_settimane, sigma_30, b.conta, costi come la 214).
2. Settimane giudicate: dal 3 gennaio 2022 all'ultimo lunedi' con la settimana finita entro il 31 dicembre 2024; stesse per F5, A, B, C.
3. Banda 20/40 e pesi: `vq.pesi_banda` con il segnale al posto di -S7 (per B solo il lato lungo, somma 1, esposizione 100%).
4. Controllo contro il caso: rango mescolato fra le monete valide dello stesso lunedi', semi 218+i, 200 giri, per A, B e C.
