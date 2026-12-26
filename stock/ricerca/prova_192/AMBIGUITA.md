# Prova 192: punti non chiari e lettura scelta (scritti il 26/12/2026, prima di calcolare qualunque rendimento)

Nessun punto cambia il senso della prova, a patto della lettura del punto 1. Dove c'erano due letture si è presa la più prudente.

1. **Controllo 3, «fra 20% e 80% in tutto il 2018-2024»**: si legge come quota sull'intero periodo (tutti i giorni insieme), non anno per anno.
   La lettura «ogni anno» è più severa: la quota di ogni anno si riporta, e si dice quali versioni uscirebbero con quella lettura.
   Nella V1 e V2 la quota comprende i giorni di riscaldamento (che sono «agitati» per regola); si riporta anche senza.
2. **«Agitato»** = esattamente il rendimento della notte da sola a leva 1 di quel giorno (con gli stessi interessi sulla parte ferma, come nella 180); nessun interesse in più per «i contanti di giorno».
   **«Calmo»** = solo `spy_cc` (chiusura di g - chiusura dopo), senza interessi.
3. **Costo del cambio**: 0,02% nel giorno g in cui lo stato è diverso da quello di g-1; si paga anche il primo giorno se è calmo (primo acquisto); nessun costo sull'ultimo giorno. Lo SPY di confronto non paga spese.
4. **VIX «della seduta prima di g»**: l'ultima chiusura con data precedente a g; si controlla che sia la seduta di borsa precedente.
   Aggiunta dopo il primo giro di calcolo: il controllo ha trovato 3 date del 2026 in cui il file di Yahoo ha una riga in un giorno di festa (25/5, 7/9, 26/11); le righe fuori dalle sedute si tolgono (anche dalla mediana). Il 2018-2024 non cambia. `p34_yahoo_VIX.csv` fino al 2024, `chiuso_g1_yahoo_VIX.csv` dopo.
   «Mediana delle 2.520 chiusure che finiscono in quella seduta»: quella seduta compresa.
5. **V1, «scelti come in `conto()`»**: scelta a leva 1 (parte di 200 $), con il filtro sui titoli troppo cari e sui corti sceso oltre il 7%; media semplice dei punteggi. Lo stato è lo stesso per tutta la V1.
   La distanza di stanotte usa per forza i dati di g delle 15:45 (punteggio V2, prezzo P1): il controllo «con date tutte precedenti a g» vale per la sua storia; di g non si usa niente di quello che succede dopo le 15:45.
6. **V2**: movimento di una notte = media di `|y|` sui titoli della tavola (dopo `prudente`); le «ultime 20 notti» = media semplice delle medie notturne delle 20 righe di notti prima di g (la notte g-1 finisce all'apertura di g).
   Le notti senza `y` (31/12/2024) si saltano. Fra 2024 e 2025 la tavola non ha le notti dal 2 al 8 gennaio 2025: si usano le righe che ci sono.
7. **Riscaldamento V1 e V2**: la tavola parte dal 2/1/2018, quindi per circa il primo anno (V2: un anno e un mese) la versione è la notte da sola, come scritto.
8. **«Due numeri»** (condizione 3): come nella prova 190. Primo: probabilità che lo Sharpe oltre i contanti superi quello della notte da sola più la soglia dello sconto per 4 versioni. Secondo: serie differenza (versione meno notte da sola) con `esame` e sconto per 4 versioni.
   Si riporta accanto il primo numero senza sconto (`confronto=`). Gli interessi (DTB3) sono fermi all'ultimo valore del 2024 anche nel 2025-2026, come nella 180.
9. **Rendimento annuo** = composto su 252 giorni (come nella 180); **discesa** dal massimo del conto. «Guadagno in più togliendo il 2019» = annuo della versione meno annuo della notte da sola sui giorni senza il 2019.
10. **Stati fatti scorrere**: 1.000 spostamenti in cerchio di k notti, k intero a caso fra 60 e n-60, seme 192, sulla serie 2018-2024 (riscaldamento compreso per V1 e V2), con i costi di cambio rifatti; il confronto è sul rendimento annuo. La V «batte» se è strettamente maggiore in almeno 950 casi.
11. **V3, giorno calmo**: SPY al 100% più la notte a leva 1 senza interessi, meno il debito 6,75% su metà conto per i giorni di calendario (la somma della 180). Giorno agitato: notte da sola a leva 1,5. Confronto: notte da sola a leva 1,5.
12. **31/12/2024**: la tavola del 2018-2024 ha quella notte senza `y`, ma lo `spy_cc` di quel giorno è un rendimento del 2025. Si tiene come nella 180 (serve a rifare i suoi numeri); si riporta quanto pesa sulla V0.
13. **Tre gruppi**: tagli ai terzi sul 2018-2024, applicati anche al 2025-2026; «guadagno per notte della 176» = notte da sola a leva 1; si escludono le notti senza `y`.
