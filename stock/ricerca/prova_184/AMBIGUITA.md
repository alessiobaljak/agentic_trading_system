# Prova 184: punti a più letture e scelta fatta (scritti il 25/12/2026, prima di scaricare e di calcolare qualunque risultato)

## Dati e legame
1. «Accettate entro il 31/12/2024»: data di accettazione convertita in ora di New York <= 31/12/2024. Il resto è scartato già in lettura.
2. «8-K»: solo il modulo `8-K`; le correzioni `8-K/A` sono escluse (arrivano dopo e rifarebbero contare lo stesso fatto).
3. «424B»: ogni modulo il cui nome comincia per `424B`. I moduli S-3 non entrano in nessuna colonna (le 8 colonne non li nominano).
4. Simbolo nei moduli 3/4/5: maiuscolo, senza spazi ai lati, `/` e `-` letti come `.`. Nessun'altra correzione a mano.
5. «Depositato prima di g»: data di deposito strettamente prima di g, non più vecchia di 540 giorni. Se nell'ultimo giorno ci sono due società
   con lo stesso simbolo vince quella con più moduli in quel giorno; se ancora pari, il numero di società più basso.
6. Titoli «nome~N» dell'elenco completo: il simbolo è il nome prima di `~`.
7. Voci e ora di un 8-K: quelle del file della SEC di oggi.

## Notizie
8. «Quattro trimestri prima»: si contano i comunicati 2.02 di quella società già accettati alle 15:30 di g, unendo quelli a meno di 45 giorni
   dal precedente contato (resta il primo); la data è quella del quarto dall'ultimo, più 364 giorni, spostata sulla seduta uguale o dopo.
   Meno di 4: nessuna previsione. Oltre il 31/12/2024 il calendario è quello dei giorni feriali senza le feste note.
9. «Ora solita»: «dopo» se almeno 3 degli ultimi 4 comunicati sono alle 16:00 o più tardi, «prima» se almeno 3 sono prima delle 9:30, altrimenti mista.
   È calcolata anche quando non c'è la data prevista (se ci sono 4 comunicati).
10. `stanotte`: la notte prevista è quella della data prevista (ora «dopo»), quella prima (ora «prima»); con ora mista entrambe. Tolleranza di
    una seduta prima e dopo.
11. `distanza` senza previsione (manca la storia o c'è un 2.02 negli ultimi 45 giorni): +15; `stanotte` 0.
12. `emissione`, «ultime 2 sedute»: accettato dopo le 16:00 di due sedute prima e entro le 15:30 di g.
13. `usciti` e `altro_8k`: dopo le 16:00 della seduta prima, entro le 15:30 di g.
14. `notti_prima`: per ogni comunicato la notte che lo contiene (dopo le 16:00 di X: quella di X; prima delle 9:30 di X: quella della seduta prima;
    durante la seduta di X: la prima che segue, quella di X). Solo notti finite entro l'apertura di g; ultimi 8 comunicati; meno di 4 notti: 0.
15. Società non legata: stanotte 0, distanza 15, ora_solita 0, usciti 0, da_ultimi 120, altro_8k 0, emissione 0, notti_prima 0.

## Settore, gemelli, vendite allo scoperto
16. «Titoli dello stesso settore»: fra quelli con una riga nella tabella di quel giorno (l'universo di quel conto), escluso il titolo. Meno di 5: 0 e 0.
17. Gemelli: i 10 con correlazione più alta fra i titoli della tabella di quel giorno, rendimenti giornalieri chiusura su chiusura aggiustati,
    252 sedute fino a g-1, almeno 200 valori per entrare (un valore mancante vale la media). Senza gemelli o senza movimento di oggi: 0 e 0.
18. Vendite: quota = volume allo scoperto / volume totale del file FINRA di g-1; la media è delle 20 sedute prima di g-1 (almeno 10, se no 0).
    Mancante: 0 (come prima del 1/8/2018). Simbolo FINRA con `/` letto come `.`.

## Conto e lettura (la scelta è la più severa)
19. Conto che si legge: elenco completo, come `conto_finale.py` (10 mila $, azioni intere, leva 1, 25 per lato, interessi compresi, prezzo peggiore
    deciso dal lato che sceglie quella versione), 0,01% per lato. «Oltre i contanti» = l'esame toglie i contanti.
    Conto dell'elenco di partenza, come `insieme.conto`: è già oltre i contanti e si riporta accanto.
20. «Punti l'anno più della V2»: la soglia dei 2 punti deve valere sia per il rendimento composto annuo sia per la media giornaliera per 252.
    «Anni positivi»: rendimento composto dell'anno di V0 meno quello di V2.
21. «t robusto della serie differenza»: serie giornaliera V0 meno V2, correzione di Newey e West a 20 giorni come nell'esame.
22. «Probabilità di battere la V2, con lo sconto»: due letture; devono stare sopra 0,80 tutte e due: (a) l'esame con lo sconto per 3 versioni
    sulla serie differenza; (b) la probabilità che lo Sharpe della versione superi quello della V2 (senza sconto, è la riga «confronto» di `esame`).
23. «Senza il 2020»: la differenza deve restare positiva con tutte e due le misure del punto 20.
24. Controllo C: si annullano V0 e V2bis se nell'elenco completo, 0,01%, C supera la V2 di oltre 1 punto l'anno con la misura più alta delle due.
25. Discesa: tolleranza 1e-9 nei confronti.
26. Sconto: 3 versioni (V0, V1, V2bis); C e la diagnostica con la data vera non contano e non si possono scegliere.
