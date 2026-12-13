# Risultati prova 212 (F5 con più peso dove il segnale è più forte)

## Riepilogo
Esito secondo l'esame scritto prima: **non promettente** (A e B, 0 condizioni su 4 ciascuna). Solo periodo di sviluppo (208 settimane, 4 gen 2021 - settimane finite entro il 31 dic 2024). Entrambe le varianti peggiorano F5: Sharpe 1,75 e 1,80 contro 2,10, discesa più profonda di 4-5 punti, spese e funding più alti. Rispetto ai 200 rimescolamenti stanno sotto la media (percentile 18,5 e 10). Il vantaggio non cresce con l'estremità del segnale.

## La prova come è scritta e scala di tempo
Regole: `research/programma7/DUECENTODODICESIMA.md` (commit 3f40965). Stesse monete e lati di F5; A: pesi di F5 x0,5/x1/x1,5 per terzi di forza (forza = p-0,5 lungo, 0,5-p corto), lato riportato a somma 1; B: peso forza/volatilità a 30 giorni. Scala settimanale (lunedì a lunedì), ordini limite con candele a 1 ora, esposizione 200%, costi del motore ufficiale.

## Implementazione
`research/programma7/duecentododicesima.py` (motore come 186 e 206, `centosettantaquattresima.conta`). Non committato; commit di base al momento del calcolo = HEAD (vedi colonna commit del registro). Seme 212.

## Varianti provate
3 righe calcolate: F5 ricalcolata, A, B (nessuna fallita). Registro: `research/trials/duecentododicesima.csv` (la riga di intestazione più le 3 righe). Più 2 x 200 rimescolamenti (controllo, non varianti).

## Risultati (208 settimane ciascuna)
| | F5 | A | B |
|---|---|---|---|
| composto totale | +982% | +884% | +859% |
| annuo composto | 81,7% | 77,4% | 76,3% |
| discesa più grande | -26,7% | -31,5% | -31,9% |
| Sharpe 52 sett. | 2,10 | 1,75 | 1,80 |
| spese annue | 3,1% | 3,8% | 3,6% |
| funding annuo (nel file il segno è del costo: negativo = guadagno) | -20,4% | -25,2% | -23,8% |
| giro medio settimanale (dal conto) | 1,39 | 1,74 | 1,62 |
| composto senza settimana migliore | +812% | +710% | +686% |
Per anno (composto) 2021/2022/2023/2024: F5 +217/+37/+33/+88%; A +133/+50/+36/+106%; B +168/+42/+32/+91%.
Spese per anno (2021-24): F5 2,9/3,3/2,8/3,5%; A 3,6/3,9/3,8/4,0%; B 3,5/3,6/3,6/3,9%. Funding per anno (negativo = guadagno): F5 -27,5/-23,5/-16,6/-14,0%; A -33,2/-28,6/-21,5/-17,4%; B -31,7/-27,2/-20,0/-16,2%.
Costo per unità di giro: circa 0,04% per tutte (spese annue / giro annuo; il file lo riporta in `risultati.json`).
Cancello 0: distanza media dei pesi da F5 (½·Σ|Δ|) A 34,9%, B 22,4% (sopra il 5%: passa); monete per lato F5/A/B 24,6 lungo e 24,6 corto (stesse); giro dei pesi F5 1,33, A 1,69, B 1,57.
Differenza con F5 settimana per settimana: A media -0,007%, t robusto -0,04; B media -0,032%, t -0,31. Differenza per anno (composto): A -84/+14/+3/+18 punti; B -48/+6/-1/+3.
Esame in vigore: A t 2,80, probabilità 0,35, 133 settimane efficaci; B t 2,90, probabilità 0,38, 135; F5 da sola probabilità 0,56 (anche lei sotto 0,80). Ogni anno positivo: sì per tutte.
Rimescolamenti (200, seme 212): A Sharpe medio 1,98, 95° percentile 2,34, la variante al percentile 18,5; B medio 2,02, 95° 2,26, variante al percentile 10,0.

## Variante migliore e sensibilità
Nessuna è migliore di F5. A e B sono vicine fra loro (Sharpe 1,75 e 1,80). Il peggioramento è quasi tutto nel 2021 (-84 e -48 punti); negli altri anni A è sopra F5 in 3 anni su 4 per la differenza composta (+14, +3, +18) ma il totale e la condizione sulla settimana migliore falliscono.

## Verdetto sulle 4 condizioni (sì/no)
A: (1) Sharpe +0,10 sopra F5: no (-0,35); (2) discesa non oltre 3 punti: no (-4,8 punti); (3) 3 anni su 4 e senza la settimana migliore: no (3 anni sì, ma senza settimana migliore A 7,70 contro F5 9,37); (4) sopra il 95° dei mescolati: no.
B: (1) no (-0,30); (2) no (-5,2 punti); (3) no (2 anni su 4); (4) no.

## Anomalie e possibili errori di motore o dati
Nessun errore trovato. Annotazione: i mescolati hanno Sharpe medio (1,98 e 2,02) sotto F5 (2,10): il solo cambiare i pesi dentro il lato, in modo casuale, costa circa 0,1 di Sharpe (più giro). Il `costo_medio_per_unita_di_giro` nel file è un numero molto piccolo (circa 0,0004), non un errore.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: la riserva scritta prima (le monete più estreme sono anche le più rischiose) è coerente col risultato. Eventuale idea opposta (più peso al segnale più debole dentro il lato) non è proposta: sarebbe una ricerca del segno dopo il risultato.

## Domande aperte e letture delle regole scelte
1. Cancello 0 «distanza media»: calcolata su tutte le 208 settimane (tutte con posizioni, quindi uguale alle sole settimane con posizioni).
2. «Giro medio a settimana» del cancello: calcolato sui pesi (somma |Δpeso|, prima settimana da zero); il giro del conto (te.conto) è riportato a parte.
3. Rimescolamenti: un generatore `numpy.random.default_rng(212)` per variante, ricominciato da capo per A e per B; ogni lunedì e lato una permutazione della forza (in A rifatti i terzi sulla forza mescolata, che equivale a mescolare i moltiplicatori; in B la forza mescolata divisa per la volatilità della moneta). Il percentile = quota di mescolati con Sharpe sotto quello della variante.
4. Condizione 2: «non più profonda di 3 punti» letta come discesa variante >= discesa F5 - 0,03.
5. Condizione 3: «senza la settimana migliore» letta come in 206: tolta la settimana con la massima differenza con F5, il composto della variante deve restare sopra quello di F5 sulle stesse settimane.
6. Condizione 4: Sharpe della variante strettamente sopra il 95° percentile (interpolazione lineare) dei 200.
7. Ordine delle monete per la parità nei terzi: ordine delle colonne del pannello (`ps["simboli"]`); il terzo più debole prende le monete in più se il numero non è multiplo di 3 (`np.array_split`).
Nessuna di queste scelte cambia l'esito (distanze enormi dalle soglie).
