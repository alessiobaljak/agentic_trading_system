# Prova 266: letture scelte

Scritte il 31 dicembre 2026 alle 00:22 UTC, prima di scaricare i dati e prima di ogni segnale e rendimento. Si sceglie la lettura più ovvia.

## Segnale
1. Rendimenti: semplici, giornalieri, sulla chiusura corretta di Yahoo.
2. Pesi: per i 500 giorni che finiscono in t (compreso) il peso è 0,5^(k/250), k = 0 il giorno t; media pesata tolta, pesi che sommano a 1.
3. AR: la «somma delle 6 autovalori» è dei 6 più grandi. Se qualche fondo si esclude, il numero è l'intero più vicino a un quinto dei fondi rimasti.
4. Medie di 15 e 252 giorni di borsa, t compreso; scarto tipo con divisore n−1. S esiste dal primo giorno con 252 valori di AR.

## Conto
5. Il conto è «già in corso» il primo giorno del 2016: la posizione tenuta nella notte del 31/12/2015 è quella decisa dalla regola (S del 30/12/2015),
   come nella sua storia; l'eventuale cambio deciso il 31/12/2015 si fa all'apertura del 4/1/2016. L'acquisto iniziale paga scarto e spese il primo giorno. Così conto e SPY coprono gli stessi giorni, chiusura su chiusura.
6. Si compra e si vende solo quando lo stato cambia; in mezzo le quote scivolano coi prezzi (nessun ribilanciamento giornaliero).
7. Esecuzione all'apertura di t+1; apertura corretta = apertura × (chiusura corretta / chiusura). Quote a frazioni ammesse (solo comprato).
8. Contanti: la parte in contanti dopo la chiusura di t−1 prende il tasso del giorno t (`ricerca/contanti.py`, file `dati/p61_fred_DTB3.csv`); il giorno in cui si vende non matura, il giorno in cui si ricompra matura.

## Lettura ed esame
9. Criterio 1: rendimento composto 2016-2024 maggiore di quello dello SPY (comprato e tenuto, dividendi compresi, senza spese) e discesa peggiore sulle chiusure, in valore assoluto, non maggiore.
10. Le tre versioni per lo sconto di A: gli Sharpe oltre i contanti di A, B, C. Per la serie differenza: A−SPY, B−SPY, C−SPY (i contanti si elidono), `esame(A−SPY, sharpe_versioni=..., n_versioni=3)` senza `contanti`.
11. Segnale rimescolato: si sposta la serie di S usata nel periodo (dalle decisioni del 30/12/2015 al 31/12/2024), di un numero di giorni fra 252 e (lunghezza − 252), seme 266, 1.000 giri, stessa versione A con le stesse spese.
12. Anni in perdita col guadagno composto: anno in perdita se prodotto(1 + rendimento del conto) − prodotto(1 + contanti) non è positivo.
13. «Giorni efficaci mai sopra i giorni veri»: t e le due probabilità si rifanno con il minore dei due.

## Spese: dove sta ciascuna voce di `stock/README.md` (tutte in `prova.py`)
| Voce | Nel calcolo |
|---|---|
| Commissione Alpaca | 0, costante `COMMISSIONE` |
| Tassa SEC sulle vendite | 20,60 $ per milione venduto, per tutti gli anni (più prudente), funzione `spese` |
| Tassa FINRA sulle vendite | 0,000166 $ per quota, al massimo 8,30 $ per ordine, funzione `spese` |
| Registro degli scambi | 0,000003 $ per quota comprata o venduta, funzione `spese` |
| Scarto e slittamento | 0,02% per lato su SPY e SSO, funzione `spese` |
| 0,0043 $ per quota di chi usa le aste (misura 193) | contata per prudenza su ogni ordine all'apertura, in aggiunta allo scarto, funzione `spese` |
| Dividendi | dentro le chiusure e le aperture corrette |
| Adesione a operazioni volontarie (100 $) | nessuna: solo fondi quotati, nessuna adesione |
| Debito oltre il 100%, margine dei corti, prestito, corti sulle società | non si applicano: nessun debito e nessuno scoperto; la leva è dentro SSO |
| Interessi sui contanti | punto 8 |

Il numero di quote si conta sui prezzi di Yahoo corretti per i soli frazionamenti (anche quelli successivi al 2024): cambia solo di centesimi le voci «per quota».

## Parametri dello studio e altro
14. I parametri del file di regole valgono comunque. La loro verifica sul testo dello studio è riportata in fondo.
14 bis. (aggiunta dopo il calcolo) Il testo dello studio non si è aperto (SSRN ha risposto 403 a una richiesta): i parametri del file di regole non sono stati ricontrollati.

15. Il controllo «regole salvate in git» del mio ruolo è fatto solo con lo stato del file (nessuna modifica in sospeso); la storia di git non si legge, per ordine dell'incarico.
