# Prova 346: letture, scritte il 1° gennaio 2027 prima di ogni rendimento della prova

Già visto a questo punto: quanto in `REGOLE_346.md`, sezione 0. Nessun rendimento di A, B, C, parti uguali, né della notte rifatta per questa prova. Le regole non si cambiano.

## La notte
1. **Metodo di `conto_finale.py`** vuol dire la funzione `conto` di `conto_vero.py`: fuori **prima** i titoli che con la fetta non si comprano interi (`P1 * 1,01 > fetta`), poi i 25 migliori e i 25 peggiori fra quelli rimasti. Il posto di un titolo caro lo prende il successivo.
   La misura della sezione 1 delle regole (posizioni non apribili, gambe poco investite) contava invece le scelte **senza** questo rimpiazzo: a quota più bassa la notte non resta vuota, diventa un'altra scelta di titoli. Si riporta quanto è davvero investita.
2. La tavola è `ricerca/dati/p176d/tavola.parquet`. `conto_finale.csv` fu fatto con `prudente`; le regole chiedono `pulita` (due correzioni in più). La parità con il file si fa con `prudente`, il calcolo con `pulita`.
3. Per notte: guadagno = somma(quote x prezzo d'asta x rendimento netto di tassa SEC e prestito) / 10.000, meno 2 x 0,0043 $ x quote / 10.000. Il conto cresce: la notte aggiunge quella frazione al valore del conto del momento (come `conto_finale`, fetta sempre su 10.000 $).
4. La notte decisa il giorno t entra nel rendimento di t+1. Quella del 31/12/2024 non entra (esce a un prezzo del 2025).
5. Comprato e venduto della notte, per debito, contanti, margine ed esposizione, sono quelli veri dopo l'arrotondamento. Margine minimo: 25% sul comprato, 30% sul venduto (la soglia per i titoli sotto 5 $ non è simulata).
6. **Parti uguali teoriche**: 25 e 25 senza filtro di prezzo, ognuno 1/50 della quota (frazioni), stesse spese.

## La borsa
7. conto224 = le posizioni della versione A della 224 con il suo moltiplicatore (dalla storia dal 2016) e il suo tetto di 1,9 applicato alle sue posizioni unite; poi il terzo.
8. Il tetto della borsa (0,9 o 1,9) si applica alla somma dei valori assoluti delle posizioni **unite fondo per fondo**, in apertura e in chiusura. La notte non si riduce mai.
9. feste a leva 2 = posizioni della 20 per 2. La parità si fa a leva 1.

## Confronti e controlli
10. Migliore da sola: guadagno l'anno più alto 2018-2024 fra conto224, vix, feste a leva 2, notte intera, con lo stesso motore.
11. Stessa discesa: moltiplicatore fisso da 0,05 fino a quello che porta l'esposizione massima a 2 (per la notte cambia anche la fetta).
12. Condizioni 2, 3 e 4 anche per B e C, contro le stesse cose di A.
13. Ritardo: le posizioni di borsa (dopo somma e tetto) una seduta dopo; la notte com'è. Spese doppie: scarto, SEC e FINRA dei fondi doppi; notte con commissione doppia e in più 0,01% per lato; debito e prestito no.
14. Episodio: le 60 sedute consecutive con la somma più alta di (versione meno parti uguali vere), tolte a tutti.
15. Nei controlli si rifanno la condizione 1, la 2 (anche la migliore da sola passa nello stesso controllo) e «nessun anno in perdita oltre gli interessi».
16. Caso: in ogni giro le posizioni di vix e quelle delle feste scorrono in tondo dentro 2018-2024, ognuna del suo numero a caso fra 63 e T-63; poi si risomma e si ritaglia. Percentile = quota dei giri con valore strettamente più basso.
17. Probabilità ed esame: come nella 224, con A, B, C come versioni (3); per le parti uguali, se servono, 4.
18. Mesi in guadagno: guadagno composto del mese (interessi compresi), mesi con almeno 10 sedute. Anni in perdita: oltre gli interessi (come nell'esame); accanto i totali.
19. «A senza ciascuna»: si toglie il pezzo e gli altri restano con la stessa quota e lo stesso tetto.

## Parità (1° gennaio 2027): una non torna, calcolo fermo
`risultati_346/parita.csv`, `risultati_346/diagnosi_parita.csv`.

| Pezzo | Somiglianza | L'anno rifatto / salvato | Esito |
|---|---|---|---|
| conto224, vix, feste a leva 1 | 1,00000 | uguali | torna |
| notte senza commissione contro `conto_finale.csv` | 1,00000 | 36,36% / 36,36% | torna |
| notte del calcolo (`pulita`, quote intere, commissione) contro `serie_176.csv` | 0,98447 (serve 0,998) | 21,99% / 19,74% | **non torna** |

Diagnosi: sulla tavola com'è, a frazioni e senza filtro di prezzo, lo stesso codice ridà `serie_176.csv` (0,99994, 0,18 punti). La differenza viene da quello che le regole chiedono di diverso (correzioni di `pulita`, filtro delle quote intere), non da un errore di codice:
la seconda metà della parità della notte era scritta male (confronta due notti diverse). La regola non è stata cambiata: **A, B, C, parti uguali e confronti non sono stati calcolati**.
Già visto a questo punto, oltre alla sezione 0: la notte da sola 2018-2024 a quote intere con commissione (22,0% l'anno) e le varianti della diagnosi.

## Ripresa del calcolo (1° gennaio 2027, dopo la «Nota della sessione» in fondo alle regole, prima di ogni rendimento combinato)
20. Parità della notte come nella nota (frazioni, senza filtro, tavola com'è, commissione, 0,01% per lato). La riga «non torna» qui sopra è superata.
21. Motore: lo stesso giro di `calcolo_224.motore`, con la notte data per giorno (guadagno, comprato, venduto veri) al posto della serie fissa. Prima delle versioni ridà la serie A della 224 e la regola sul VIX (parità del motore).
22. «Titolo troppo caro sostituito»: posizione che le scelte senza filtro di prezzo avrebbero preso e che con la fetta di 200 $ non si compra intera (`P1 * 1,01 > 200`).
23. «0,01% per lato in più sulla notte» (nota): A e B rifatti con la notte così; anche i confronti che contengono la notte (notte da sola, parti uguali) nello stesso modo. Si riportano le condizioni 1-6; non è una condizione nuova.
