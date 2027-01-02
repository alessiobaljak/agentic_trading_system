# Prova 368: ambiguità chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 alle 08:27 UTC. Nessun rendimento della strategia, di un modello o di una misura calcolato fino a questo momento.

## Dati e misure
1. `col` di `barre_tutte.parquet` è la serie (`simbolo~n`); correzioni, fondi e titoli di prova si riconoscono da `simbolo`, tutto il resto va per `col`. Barre a volume zero tolte prima di ogni conto. Universo come in `scout_conta.py`. Controllato: nessuna coppia di serie dell'universo ha barre identiche (nessuna società contata due volte).
2. «Sedute della serie» = barre della serie. La rete, i movimenti comuni e l'obiettivo usano il calendario delle 2.264 sedute.
3. `dev.std` con divisore n−1 ovunque; nella matrice `Z` divisore n (così la diagonale di `C` è 1).
4. Medie esponenziali e di Wilder: vuote con meno di 0,8·P valori in ingresso (0,8·3P per la media lunga). «Arrotonda» = metà per eccesso.
5. CCI classico: scarto medio dei `TP` della finestra dalla media di oggi. Aroon classico: finestra di P+1 barre. Sedute dal massimo e dal minimo di 252: sulle chiusure.
6. Posto in percentile: `(posto − 1)/(n − 1) − 0,5`, pari merito alla media. Le misure si calcolano e si salvano solo per le sedute con `t % 5 == 0` (le sole usate per imparare e decidere); il risultato è uguale.
7. Misure E: media e dev.std sulle righe di allenamento di quell'anno e di quella durata (`H`); vuoto = 0 dopo la standardizzazione.
8. (Corretta alle 08:40 UTC, dopo la costruzione delle misure e prima di ogni rendimento.) Il primo universo vale da febbraio 2017, non da gennaio: a fine 2016 nessuna serie ha ancora 252 barre prima (le regole dicono «gennaio 2017», ma i loro conteggi, 397.279 righe, sono questi). La prima rete è quindi `t = 273`. Nelle prime 12 ricostruzioni le differenze con 12 ricostruzioni prima sono vuote. La rete di `t` usa l'universo del mese di `t`. Con le trasformazioni casuali senza le 178 misure D (solo informazione) la varianza di `W` è 12 diviso il numero di misure.
9. `L_k` = `Z[:250−k]' Z[k:] / (250−k)`. Nelle medie pesate chi non ha il valore quel giorno si salta e i pesi si rifanno; se non resta nessuno, vuoto.
10. Gruppi (D2): «media degli altri» esclude il titolo; quota con `E_W>0` e media di `dv_W` sono di tutto il gruppo; gruppo di un solo titolo = posto vuoto.
11. Movimenti comuni: somma sulle ultime W sedute del calendario, con autovettori e `σ` della rete in corso; la quota di varianza spiegata usa le 250 righe della rete.
12. `W` e `a` delle trasformazioni casuali: 12/480 è la varianza (così `X·w` ha varianza circa 1); si estraggono prima `W`, poi `a`.

12 bis. (Aggiunta alle 09:15 UTC, dopo il primo controllo «non guarda avanti», prima di ogni rendimento.) Le correzioni di `rettifiche.py` riscalano i prezzi passati e spostano l'ultima cifra dei conti: per non far decidere il posto al rumore di calcolo, i confronti fra prezzi hanno tolleranza relativa 1e-9 (massimo più recente, +DM e −DM, MFI, segno di `r`, CCI con scarto nullo) e ogni misura grezza è arrotondata a 9 decimali prima del posto in percentile.

## Obiettivo e allenamento
13. Entrata alla prima apertura dopo `t` (da `t+1` in poi), uscita alla prima apertura da `t+1+H` in poi; se non c'è, ultima chiusura. Si toglie dall'allenamento la riga la cui uscita vera (per un buco) cadrebbe dalla prima seduta dell'anno `Y` in poi.
14. Nel controllo 1 la stessa permutazione vale per `H` = 5 e `H` = 21; giri numerati da 1. Nel controllo 2 (punteggi) ogni titolo ha una chiave a caso per blocco e i punteggi del giorno si riassegnano secondo l'ordine delle chiavi: è la stessa permutazione per tutto il blocco e resta completa anche quando l'universo cambia a metà blocco.

## Il conto
15. Serie dei rendimenti dalla prima seduta di esecuzione del 2019 al 31/12/2024; SPY negli stessi giorni, chiusura su chiusura, con dividendi. Alla fine le posizioni restano segnate alla chiusura.
16. «Uscito dall'universo» e gruppo: universo e rete del giorno della decisione `t`. Il limite per gruppo vale solo per le aperture nuove; chi non ha gruppo non ha limite.
17. Una posizione tenuta con `n* = 0` si chiude insieme alle uscite. «Si è scostata più del 25%»: `|n − n*| > 0,25·n*`, con `n` = valore di oggi diviso `c_r(t)`. Ogni quarta decisione = la 4ª, 8ª, 12ª … contate dalla prima.
18. Regola 201: si salta anche l'aumento di una vendita già aperta (e dello SPY venduto nella B), non solo l'apertura.
19. Lordo oltre il 200% alla chiusura `t`: a quella decisione nessuna apertura e nessun aumento.
20. Titolo senza barra il giorno dell'esecuzione: l'ordine non si esegue. Serie finita prima del 31/12/2024: si chiude all'ultima chiusura, con spese e tasse.
21. Margine non rispettato alla chiusura: si chiudono tutte le posizioni a quella chiusura.
22. Confronto 4: «Sharpe di A» e dei giri = Sharpe oltre i contanti, su 252 giorni; il giro conta contro se è maggiore o uguale a quello di A.
23. Informazioni accanto solo sulla A («senza i titoli oggi non facili» li toglie dalle sole vendite); per la C, che ha debito, anche il debito compensato dal ricavato (`stock/README.md`). Non sono versioni: in `varianti.csv` sono segnate «informazione».
24. «Spese 0 in asta»: scarto di prezzo zero, tasse e prestito restano. «Spese 0,10%»: 0,10% al posto di 0,02% e 0,05%.

## Dove sta ogni costo di `stock/README.md` (tutti in `conto.py`)
* Commissione 0: nessuna riga. Tassa SEC e FINRA sulle vendite: `tasse_vendita`. Scarto 0,02% (100 più scambiate e SPY) e 0,05%: `tasso_scarto`, applicato in `scambia`.
* Prestito 3% sul valore vero, giorni di calendario su 360: fine giornata, voce `prestito`. Debito 6,75% sui lunghi oltre il conto (il ricavato dei corti non lo riduce): voce `debito`.
* Dividendi: dentro le chiusure corrette (chi vende allo scoperto li paga). Margine minimo: `margine`. Tetto 200%: `decidi`. Regola 201: `decidi`. Quote intere: `floor` in `decidi`.
* Registro degli scambi, 0,000003 $ per azione comprata o venduta: `scambia`. Adesioni a operazioni volontarie (100 $): non ci sono operazioni volontarie.
