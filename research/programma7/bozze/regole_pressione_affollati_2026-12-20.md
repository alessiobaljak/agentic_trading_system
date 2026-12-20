# Prova 285 (numero provvisorio) — PA: la pressione di chi è affollato, il funding pesato dai giorni che servono per sciogliere le posizioni

Bozza di strategy-scout del 20 dicembre 2026 (giro delle 08:17), **scritta prima di ogni calcolo**: nessun rendimento o grafico guardato. La numera e la committa la sessione principale.

## 1. Il perché
* **Ragione economica** (chi perde dall'altra parte): il funding dice **chi paga**, non **quanto è difficile uscire**. Una moneta con funding alto e interesse aperto grande rispetto al volume ha una folla che per chiudere ha bisogno di molti giorni di scambi: quando il prezzo si muove contro di lei, le chiusure forzate spingono (Brunnermeier e Pedersen, «Market Liquidity and Funding Liquidity», RFS 2009: le posizioni affollate e poco liquide si sciolgono in cascata). Una moneta con lo stesso funding ma folla piccola rispetto al volume si scioglie senza danni. F5 le tratta alla pari.
* **Fonte e controllo**: ricerca web del 20 dicembre: nessuno studio pubblicato mette il rapporto interesse aperto / volume in una classifica fra monete (solo spiegazioni; Giagkiozis e Said, Ledger 2024, avvertono che l'interesse aperto di alcune borse è riportato male: si usa quello di Binance, dall'archivio nostro). Registro (`--cerca interesse aperto`): 11 (grandi contro piccoli), 63, 80, 112, 185, 218 usano il **livello o la crescita** dell'interesse aperto, mai **il rapporto con il volume moltiplicato per il funding**. Segnale nuovo, dato già nostro.
* **Stima**: +10 punti l'anno su F5 se riesce (circa 100 USDT su 1.000), probabilità 0,06 (il funding è già nel segnale; servono 3 anni di interesse aperto): **atteso circa 6 USDT l'anno**.

## 2. Dati e universo
Archivio `metrics` di Binance (interesse aperto in dollari, a ore, dal 1° dicembre 2021), volume in dollari del perpetuo dal pannello, funding come in F5. Universo di F5. **Periodo: dal primo lunedì con 30 giorni di interesse aperto (3 gennaio 2022) al 31 dicembre 2024: 156 settimane, 3 anni** (limite del dato, scritto: il t da 3 è più difficile, nessuna deroga).

## 3. Segnale (noto al lunedì 00:00, solo dati prima)
`D = interesse aperto in dollari (ultima ora prima del lunedì) / volume medio giornaliero dei 7 giorni prima` (giorni per sciogliere). `S = funding medio dei 7 giorni (lo stesso di F5) × D`. Si vende il 20% con S più alto (folla lunga grande), si compra il 20% con S più basso (folla corta grande); pesi, quote, 300%, stop e spese come F5 (motore della 282, senza tendenza).
Varianti: **A** `S = funding × D`; **B** `S = funding × log(1 + D)` (meno peso ai valori estremi); **C** la A con la tendenza T1_s e il tetto 30% della 282-C (compagna in cui entra il filtro). Totale **3**.

## 4. Cancello 0 (lezione delle prove 189-196)
Quota di monete **sullo stesso lato** di F5 (a caso circa 25%) e correlazione per rango fra S e il solo funding. Si ferma la variante se la quota sullo stesso lato è sopra 70% o la correlazione per rango sopra 0,9 (è F5 con un altro nome); si scrivono tutti i numeri. Controllo del caso: 1.000 classifiche con D mescolato fra le monete, stesso funding.

## 5. Esame
Contro F5 sugli stessi lunedì (A e B) e contro la 282-C (C): rendimento composto più alto e in almeno 2 anni su 3, Sharpe non più basso, discesa non più profonda di oltre 3 punti, caso sotto il 95° percentile, esame in vigore con le 3 varianti nel conto e regola delle compagne (224). Si scrivono le settimane migliori e la quota del guadagno nelle 5 migliori.

## 6. Periodo e consegna
Fino al 31 dicembre 2024 (`research/VAULT.md`). `research/programma7/duecentottantacinquesima.py`, `RISULTATI_...`, `research/trials/duecentottantacinquesima.csv`; 20 righe a schermo. Una famiglia nuova, 3 varianti.
