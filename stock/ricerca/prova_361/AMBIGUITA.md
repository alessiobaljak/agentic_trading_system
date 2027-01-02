# Prova 361: letture chiuse prima dei rendimenti (scritte il 2 gennaio 2027 alle 06:55 UTC; nessun rendimento calcolato)

**Fonte ricontrollata**: riassunto di Bollerslev, Tauchen e Zhou, Review of Financial Studies 22(11), letto il 2/1/2027 su ideas.repec.org/a/oup/rfinst/v22y2009i11p4463-4492.html (il `robots.txt` lo permette). Dice che i risultati dipendono in modo decisivo dalle opzioni «model-free» e da misure accurate della variabilità realizzata «from high-frequency intraday as opposed to daily data», e che la previsione è forte soprattutto a un trimestre. La citazione nelle regole è confermata.

1. **Soldi fermi** (chiesto dalla sessione): criteri 1, 2, 5, 6 a zero; esame (criterio 4) con i buoni del Tesoro, poi tolti. Per versioni, originale e SPY si riportano tutte e due le righe.
2. **Criterio 3** (le regole non dicono quale riga): si usa quella dell'esame (soldi fermi che rendono, oltre i contanti); accanto i numeri con i soldi fermi a zero. Se le due dessero esito diverso lo si scrive.
3. **Giorni**: la posizione che guadagna il rendimento del giorno d (chiusura d−1 → chiusura d) è il segnale di d−2, ordine alla chiusura di d−1. Primo rendimento 5 febbraio 2016. La spesa del primo acquisto cade nel primo giorno; quella di un cambio fatto alla chiusura di d cade in d (come l'originale). Alla fine non si vende.
4. **Quote intere**: q = parte intera del conto diviso la chiusura grezza dello SPY (`Close` di `SPY.csv`) al momento dell'ordine; il resto sta in contanti finché si è dentro. Il valore comprato segue il rendimento totale (dividendi reinvestiti); alla vendita le commissioni si contano su q e la tassa SEC sul valore venduto.
5. **Buoni del Tesoro**: `ricerca/contanti.py`, sul solo denaro in contanti (tutto il conto quando si è fuori, il resto quando si è dentro).
6. **SPY**: rendimento totale da `SPY.csv`, senza spese, sugli stessi giorni.
7. **Blocchi di 5 minuti**: dalle 9:30, 9:30-9:34 … 15:55-15:59; il prezzo di un blocco è l'ultima chiusura al minuto prima della sua fine; il primo rendimento parte dall'apertura della prima barra. Notte: apertura della prima barra di s su ultima chiusura al minuto della seduta prima. Il 4/1/2016 non ha la seduta prima: la sua varianza non si conta (per questo V1 parte il 3 febbraio).
8. **Seduta senza barre**: si salta e la media prende le ultime R sedute che ci sono.
9. **V2**: la notte usa l'apertura corretta per i dividendi (`Open` × `Adj Close` / `Close`) sulla `Adj Close` di prima; H/L e C/O sono i prezzi grezzi dello stesso giorno.
10. **VIX mancante in un giorno**: il segnale resta quello del giorno prima (si conta).
11. **Probabilità**: due numeri per confronto. (a) Sharpe della versione sopra quello del confronto, giorni efficaci mai sopra i veri; (b) serie differenza, con lo sconto per le 3 versioni (`sharpe_versioni` = gli Sharpe delle tre differenze), stesso tetto ai giorni.
12. **t e probabilità dell'esame**: giorni efficaci mai sopra i giorni veri; la condizione 4 chiede il t anche con questo tetto.
13. **Anni in perdita**: un anno è in perdita se è non positivo in una di queste letture: somma oltre i contanti, guadagno composto oltre i contanti, guadagno composto del conto meno quello dei contanti. Il 2016 (dal 5 febbraio) conta.
14. **Condizione 2**: «Sharpe oltre i contanti» si calcola sulla riga con i soldi fermi a zero (criterio 2), accanto quello della riga con gli interessi.
15. **Condizione 6**: vantaggio di un anno = guadagno composto di V0 meno quello dell'originale in quell'anno; si toglie l'anno più grande e si confronta il guadagno annuo composto sul resto.
16. **Parità 1**: si fa con le funzioni della prova 34 (`simula`, 0,01% per lato) sulle posizioni costruite da questo codice. In più: il conto a quote di questo codice, senza spese, senza quote intere e con i soldi fermi a zero, deve dare posizione × rendimento (differenza massima 1e-10).
