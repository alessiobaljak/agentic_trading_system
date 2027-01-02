# Prova 057: ambiguità chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 08:31 (ora di Greenwich), prima di ogni calcolo di rendimenti. Regole: `forex/ricerca/prova_057/REGOLE.md` (salvate, impronta 22cf0f69).

## Letture scelte
1. **Finestra di H e B**: prezzi di vendita dalle 17:00 di New York del giorno di calendario prima (per il lunedì la domenica) fino al minuto 7:59 di Londra compreso; servono almeno 60 minuti presenti. Giorni di scambio: lunedì-venerdì.
2. **Passo e livelli**: `s` da H; livelli con una tolleranza di un milionesimo di passo, per non sbagliare di un multiplo per gli arrotondamenti del computer.
3. **Soglie dello stop**: 1,00002 e 0,99998 per tutte le coppie, come scritte, sul prezzo di vendita (massimo e minimo del minuto); poi differenza e scarto della coppia sul prezzo eseguito.
4. **Ordini validi**: minuti che cominciano dalle 8:00 alle 15:59 di Londra.
5. **Protezione**: si guarda dal minuto dell'entrata compreso fino all'ultimo minuto prima dell'uscita a tempo. Nel minuto dell'entrata l'uscita è al livello della protezione (l'apertura è prima dell'entrata); dopo, all'apertura se il minuto apre già oltre. Per chi ha venduto il prezzo guardato è vendita × (1 + differenza di quel minuto), che quindi comprende già la differenza.
6. **Uscita a tempo**: apertura del primo minuto presente da (minuto dell'entrata + 60 minuti), e comunque da 16:00 di Londra; nella C da 16:00 di Londra.
7. **Ordine rifiutato per i limiti** (10 aperte, 4 per valuta e direzione): annullato per quel giorno, non rientra dopo.
8. **Posto liberato**: vale solo per le entrate di un minuto successivo a quello dell'uscita.
9. **Stesso minuto**: ordine alfabetico delle coppie; per la stessa coppia prima l'acquisto.
10. **Limiti per valuta**: le posizioni comprate e vendute su una valuta si contano separatamente (al massimo 4 e 4), senza compensarle.
11. **Notti** (solo se un buco le provoca): posizione valutata alle 17:00 di New York all'ultimo prezzo, interessi di `spese.notte`, resto del guadagno nel giorno dell'uscita; cambio in dollari del giorno prima.
12. **25 dicembre e 1° gennaio**: le operazioni di quei giorni si sommano al primo giorno di `calendario()` successivo.
13. **Ore con spesa per 3**: quelle delle regole **più** quelle di `forex/README.md` che le regole non nominano (9:30 di Londra prima del 2020, 7:00 di Londra dal 2020): è la lettura più prudente. Finestra: minuti da t compreso a t + 5 escluso. Le riunioni di `banche_centrali.csv` valgono per **tutte** le coppie (più prudente).
14. **Differenza doppia**: tutta la differenza di `spese.differenza` per 2 (commissione compresa); cambia anche quando scatta la protezione di chi ha venduto.
15. **Controllo di mezzo passo**: per A e C livelli = multipli di `s` più `s`/2; per B multipli di `2s` più `s`/2 (stessa frequenza di B, cifre non tonde; multipli di `2s` più `s` sarebbero i «50», che sono tondi).
16. **Letture accanto**: gruppi «20 fuori» e «tutte le 48» con le stesse regole e limiti, per le tre versioni; le 48 coppie da sole (posizione 1 volta il conto, senza limiti di gruppo) per la versione fissata A, con lo Sharpe di tutte le 48 nella probabilità.
17. **Perdita peggiore dentro il giorno**: conto minuto per minuto con le posizioni aperte valutate alla chiusura di ogni minuto.
18. **15 gennaio 2015**: fuori dal periodo 2016-2024 della prova, non calcolato (le regole nominano solo 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024).
19. **Dati**: 2016-2024 di `dati.minuti` con la sua pulizia; i giorni di buco entrano con la regola dei 60 minuti e si contano.

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Dove |
|---|---|
| Differenza per coppia, mese, giorno, ora; commissione 0,007% già dentro | `spese.differenza`, in `prova_057/motore.py` (entrata di chi compra, uscita e protezione di chi ha venduto) |
| Allargamento 16:55-17:00 di New York | dentro `spese.differenza` |
| Scarto di ogni ordine a mercato o a stop | `spese.scarto`, in `motore.py` su entrata e uscita |
| Notizie forti: differenza del mercato e scarto per 3 | `motore.py`, funzione `finestre_forti`; la commissione no (`spese.differenza(..., forti)`) |
| Interessi della notte con margine, notte tripla | `spese.notte`, in `motore.py` (solo se un buco porta oltre le 17:00 di New York) |
| Lira venduta con 20 punti in più | `motore.py`, campo `lira` (comprare USDTRY o EURTRY tenuto una notte), solo nelle letture che hanno la lira |
| Cambio in dollari del guadagno | `dati.in_dollari`, cambio del giorno prima; in giornata il rapporto è 1 |
| Ordine a stop: livello più scarto, o apertura se ha saltato | `motore.py` |
| Margine, leva | nessun costo oltre i limiti di 5 volte e 2 volte per valuta, in `calcola.py` |
| Interessi sui contanti fermi | non si contano (scheda) |
