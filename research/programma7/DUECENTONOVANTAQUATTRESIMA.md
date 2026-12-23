# Prova 294 — PA: la pressione di chi è affollato, il funding pesato dai giorni che servono per sciogliere le posizioni

Regole di strategy-scout del 20 dicembre 2026 (idea 285), **scritte prima di ogni calcolo**: nessun rendimento o grafico guardato; numerate e committate dalla sessione principale il 23 dicembre 2026, con tre cambi fatti prima del calcolo: la variante C usa il tetto al 50% per moneta (quello della candidata del 4 gennaio e del secondo demo) al posto del 30%; la base della C è F5 con la tendenza e lo stesso tetto; l'esame ha anche il confronto a quote fisse con F5 (regola delle compagne).

## 1. Il perché
* **Ragione economica** (chi perde dall'altra parte): il funding dice **chi paga**, non **quanto è difficile uscire**. Una moneta con funding alto e interesse aperto grande rispetto al volume ha una folla che per chiudere ha bisogno di molti giorni di scambi: quando il prezzo si muove contro di lei, le chiusure forzate spingono (Brunnermeier e Pedersen, «Market Liquidity and Funding Liquidity», RFS 2009: le posizioni affollate e poco liquide si sciolgono in cascata). Una moneta con lo stesso funding ma folla piccola rispetto al volume si scioglie senza danni. F5 le tratta alla pari.
* **Fonte e controllo**: ricerca web del 20 dicembre: nessuno studio pubblicato mette il rapporto interesse aperto / volume in una classifica fra monete (solo spiegazioni; Giagkiozis e Said, Ledger 2024, avvertono che l'interesse aperto di alcune borse è riportato male: si usa quello di Binance, dall'archivio nostro). Registro (`--cerca interesse aperto`): 11 (grandi contro piccoli), 63, 80, 112, 185, 218 usano il **livello o la crescita** dell'interesse aperto, mai **il rapporto con il volume moltiplicato per il funding**. Segnale nuovo, dato già nostro.
* **Stima**: +10 punti l'anno su F5 se riesce (circa 100 USDT su 1.000), probabilità 0,06 (il funding è già nel segnale; servono 3 anni di interesse aperto): **atteso circa 6 USDT l'anno**.

## 2. Dati e universo
Archivio `metrics` di Binance (interesse aperto in dollari, a ore, dal 1° dicembre 2021), volume in dollari del perpetuo dal pannello, funding come in F5. Universo di F5. **Periodo: dal primo lunedì con 30 giorni di interesse aperto (3 gennaio 2022) al 31 dicembre 2024: 156 settimane, 3 anni** (limite del dato, scritto: il t da 3 è più difficile, nessuna deroga).

## 3. Segnale (noto al lunedì 00:00, solo dati prima)
`D = interesse aperto in dollari (ultima ora prima del lunedì) / volume medio giornaliero dei 7 giorni prima` (giorni per sciogliere). `S = funding medio dei 7 giorni (lo stesso di F5) × D`. Si vende il 20% con S più alto (folla lunga grande), si compra il 20% con S più basso (folla corta grande); pesi, quote, 300%, stop e spese come F5 (motore della 282, senza tendenza).
Varianti: **A** `S = funding × D`; **B** `S = funding × log(1 + D)` (meno peso ai valori estremi); **C** la A con la tendenza T1_s della 278 e il tetto al 50% della 282-B. Totale **3**.

## 4. Cancello 0 (lezione delle prove 189-196)
Quota di monete **sullo stesso lato** di F5 (a caso circa 25%) e correlazione per rango fra S e il solo funding. Si ferma la variante se la quota sullo stesso lato è sopra 70% o la correlazione per rango sopra 0,9 (è F5 con un altro nome); si scrivono tutti i numeri. Controllo del caso: 1.000 classifiche con D mescolato fra le monete, stesso funding.

## 5. Esame
Contro F5 sugli stessi lunedì (A e B) e contro la 282-B, F5 con la tendenza e il tetto al 50% (C): rendimento composto più alto e in almeno 2 anni su 3, Sharpe non più basso, discesa non più profonda di oltre 3 punti, caso sotto il 95° percentile, esame in vigore (`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`) con le 3 varianti nel conto. **Regola delle compagne** (prova 224), letta anche se una variante non batte la sua base da sola: metà F5 e metà variante, contro F5 da sola e contro F5 + 20% Bitcoin, sugli stessi lunedì; si scrive il risultato e basta, un eventuale passo dopo lo decide la sessione. Si scrivono le settimane migliori e la quota del guadagno nelle 5 migliori.

## 6. Periodo e consegna
Fino al 31 dicembre 2024 (`research/VAULT.md`). `research/programma7/duecentonovantaquattresima.py`, `RISULTATI_DUECENTONOVANTAQUATTRESIMA.md`, `risultati_duecentonovantaquattresima/` (serie giornaliere `giorni_PA-A.csv.gz`, `giorni_PA-B.csv.gz`, `giorni_PA-C.csv.gz`), `research/trials/duecentonovantaquattresima.csv`; 20 righe a schermo. Una famiglia nuova, 3 varianti.

## Chiuso prima del calcolo (sessione principale, 23 dicembre 2026, 08:28 UTC; verifica in `verifica_duecentonovantaquattresima.md`)
0. **Il dato**: la verifica ha trovato che «l'ultimo valore del giorno» dell'interesse aperto era l'ultima riga del file, non l'ora più tarda. Controllato alla fonte su 56 file: in ordine nel
   2022-2023 (salvo 1), in disordine in tutti quelli del 2024 visti. Corretto (`scarico_metrics.riassunto`, con un test) e riassunti rifatti (`rifai_metrics`). **Il cancello 0 si rifà sul dato
   corretto e vale quello**, qualunque numero dia; quello sul dato sbagliato (A 70,85%, B 72,15%, C 69,50%) non conta.
1. Ogni variante si giudica da sola al cancello 0, come scritto nelle regole («si ferma la variante»): la quota è quella contro F5 per tutte e tre, la media dei lunedì, soglia 70%, e la correlazione
   per rango 0,9. Se la A si ferma e la C no, la C si calcola. Una variante ferma si registra senza rendimenti.
2. Le altre scelte della verifica sono accettate tutte: interesse aperto di fine domenica (mancante = moneta esclusa quella settimana), volume medio con almeno 5 giorni su 7, nessun taglio agli
   estremi, funding col suo segno, banda 20-40% su S, liste vuote e conto nuovo il 3 gennaio 2022 per varianti e basi, stop orario per tutte, ultimo lunedì 23 dicembre 2024, il caso con D mescolato
   (seme 294, 1.000 giri, senza spese e senza stop anche per la variante vera), le compagne a metà e metà ogni settimana contro F5 e contro 80% F5 e 20% Bitcoin.
