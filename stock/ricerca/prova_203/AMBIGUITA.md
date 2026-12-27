# Prova 203: punti non chiari e lettura scelta (scritti PRIMA di ogni classifica e di ogni rendimento)

Scritti leggendo solo nomi di file, colonne, date, regole e programmi delle prove. In ogni dubbio si è presa la lettura più prudente.

## Universo
1. **Nomi dei file**: valgono alla lettera i quattro nomi delle regole (maiuscole comprese) più `rendimenti_*.csv` quando la prova non ha nessuno dei quattro
   (indicazione di chi ha chiesto il calcolo). Restano fuori le prove la cui serie ha un altro nome (4, 6, 7, 10, 11, 14, 16, 17, 25, 63, 70, 72, 84, 114, 156).
   **Punto aperto** (Alto), non si è calcolata la lettura larga.
2. **95% dei giorni di borsa**: sui giorni di borsa dal 1/1/2016 al 31/12/2024 (2.264), contando i giorni con un valore nella colonna; soglia 2.151. Ultimo giorno: 31/12/2024. Si accetta anche il 30/12/2024 come ultimo giorno (71, 73, 74, 80, 97: l'ultima seduta non ha rendimento per costruzione; vale fermo).
3. **Prova 140**: è la 13 (solo aste) rifatta con un altro universo: fuori con la 13 (parte anche sotto il 95%).
4. **Controlli e diagnosi**: fuori le colonne che le regole della prova chiamano controllo, placebo, «contrario di controllo», confronto, costo alternativo o «accanto».
   Fuori quindi: il contrario di controllo (51 colonne 13-14; 54 e 59 variante 4; 85/86 placebo e contrario; 103, 104, 105, 106 il contrario di un'altra variante),
   il «sempre acceso» della 112 (V5), T10/T210 della 110, la serie a 200 giorni della 111, le colonne di confronto (SPY, contanti, fondi tenuti).
   Le griglie con i due versi «con» e «contro» alla pari (19, 20, ...) restano intere: nessuno dei due è il controllo dell'altro.
5. **Ordini con limite della 19** (copie «LIMITE»): fuori, sono un'ipotesi di esecuzione e di costo diversa da quella di base (e favorevole).
6. **61 e 73**: le regole giudicano l'insieme (SPY più gamba): si usa `..._insieme`; la «gamba netta» da sola è scritta «accanto, senza giudicare»: fuori.
   La 76 aveva scelto la gamba.
7. **31**: `serie_nette_A.csv.gz` è il primo stadio di `serie_nette.csv.gz`: si usa solo il secondo.
8. **18 e 31**: si usano le serie originali (costi di base della prova), non quelle della 39 (esclusa per regola).

## Tipo (oltre i contanti)
9. Fino alla 75 il tipo è quello di `prova_076/universo.csv`, con le correzioni del «Controllo dei tipi» (54 e 57 già oltre i contanti; 64, 66, 67 sul conto).
   Dalla 78 si legge dal programma della prova: colonne «oltre_contanti», 124, 126, 127: già oltre; tutte le altre sono sul conto e si tolgono i contanti del giorno (una volta sola).
10. **Giorni mancanti** = fermo: rendimento oltre i contanti zero (anche nelle serie sul conto).
11. Le serie che contengono già lo SPY o una leva restano come sono (le regole non le escludono).

## Scelta e pesi
12. **Strategia rifatta in prove diverse** (deciso prima di vedere rendimenti): a ogni 1° gennaio, con i soli giorni dal 2016 al 31/12 precedente, si scorre la classifica
    dall'alto e si salta chi ha **correlazione giornaliera almeno 0,95** (oltre i contanti) con una già presa; si va avanti finché le prese sono N.
13. Serie con oscillazione zero nelle 252 sedute prima: non si può pesare, si salta. Con Sharpe non positivo non si prende.
14. **Leva**: oscillazione dello SPY diviso quella della miscela (pesi dell'anno) sulle 252 sedute prima, massimo 2, anche sotto 1.
    Conto del giorno = contanti + L x miscela (oltre i contanti) - max(0, L-1) x 6,75%/360 x giorni di calendario. Lettura prudente: sulla parte presa a prestito non si contano interessi attivi.
15. **0,05% sul cambio dei pesi**: sulla somma dei cambi assoluti delle esposizioni L x peso (il primo anno da zero), il primo giorno dell'anno. In V3 l'esposizione è il peso.
16. **V3**: «legame con lo SPY» = **beta** (il criterio dell'area) sui giorni 2016-anno prima, fra -0,3 e +0,3. Il filtro si applica alla colonna migliore di ogni prova (prima la migliore per prova, poi il filtro). Conto = SPY + miscela oltre i contanti al 100% - 6,75%/360 x giorni (debito su tutto il secondo 100%).

## Lettura
17. Condizione 1: annuo composto sopra quello dello SPY e discesa massima (chiusure, 2019-2024) non peggiore. Condizione 2: rendimento totale dell'anno sopra lo SPY in almeno 4 su 6.
18. Condizione 3: come `prova_190` (due probabilità con lo sconto per 4 versioni; vale la più bassa).
19. Condizione 5: le 200 miscele pescano **di nuovo ogni gennaio** 10 prove fra quelle dell'universo (una colonna a caso per prova, anche con Sharpe negativo), stessi pesi, leva, costo
    e stessa regola dei doppioni. «La V0 supera il 95° centile»: richiesto sia per il rendimento annuo sia per lo Sharpe oltre i contanti (la lettura più severa).
20. **Legame passato-futuro**: per ogni anno 2019-2024, correlazione fra tutte le colonne (Sharpe dal 2016 all'anno prima, Sharpe di quell'anno), normale e sui ranghi; le colonne ferme nell'anno non si contano.
