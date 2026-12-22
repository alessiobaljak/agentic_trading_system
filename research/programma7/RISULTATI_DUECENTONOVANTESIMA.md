# Prova 290: smettere di aspettare il prezzo quando scappa

## Riepilogo
**Non passa: nessuno dei sei punti.** La regola di oggi resta. Variante scelta sul 2021: attesa 15 minuti; sul 2022-2024 spende quasi quanto la base
(risparmio 0,22% contro il 15% richiesto). Tutte le soglie spendono più della base; la soglia 0,25% spende più che comprare subito.

## La prova come è scritta e scala di tempo
«La variante si sceglie sul 2021 (la spesa più bassa) e si giudica sul 2022-2024 (157 lunedì)», con i sei punti di `DUECENTONOVANTESIMA.md` e le undici scelte di
«Chiuso prima del calcolo» (commit 8154c3e). Scala: lunedì, candele da 1 minuto dalle 00:00 alle 01:00 UTC, dal 4 gennaio 2021 al 30 dicembre 2024.

## Implementazione
`research/programma7/duecentonovantesima.py` (non committato; albero al commit 8154c3e). Comando: `python3 -m research.programma7.duecentonovantesima`. Nessun caso casuale.
Dati: `research/data/minuti_lunedi/minuti_2021-01-04_2024-12-30.npz` (scaricati dalla sessione principale). Pesi da `vault.pannello_sviluppo()`.

## Varianti provate
5 varianti (S25, S50, S100, A15, A30), più base e «subito» accanto, per due famiglie. Registro: `research/trials/duecentonovantesima.csv` (cancello e 14 righe).

## Risultati
Ordini: F5 12757, con tendenza e tetto 10905; 209 lunedì. File da 1 minuto: 12751 presenti, 6 inesistenti
(ordini senza dati: 6 e 5, a mercato a p0 per base e varianti).

**Cancello di partenza: passa.** Base F5 2021-2024: 19,19% del conto con i minuti, 19,18% con le ore; differenza 0,09% (limite 5%).

Spesa totale, in percentuale del conto (somma dei lunedì, al 300%):


**F5**

| variante | 2021 | 2022-2024 | 2022 | 2023 | 2024 | scarto triplo 22-24 | lunedì peggiore | spesa dei mancati | mancati | scattati (la base li prendeva) |
|---|---|---|---|---|---|---|---|---|---|---|
| base (regola di oggi) | 4,64 | 14,55 | 4,88 | 4,26 | 5,41 | 14,79 | 1,04 | 8,18 | 173 | 0 (0) |
| soglia 0,25% | 17,62 | 26,80 | 8,02 | 8,68 | 10,10 | 28,43 | 0,80 | 21,12 | 1255 | 1246 (1082) |
| soglia 0,50% | 14,15 | 20,50 | 5,42 | 7,19 | 7,89 | 21,22 | 0,75 | 14,37 | 540 | 528 (367) |
| soglia 1,00% | 7,95 | 17,23 | 4,76 | 6,23 | 6,24 | 17,60 | 0,55 | 10,92 | 257 | 208 (84) |
| attesa 15 minuti | 4,36 | 14,52 | 4,21 | 5,08 | 5,23 | 14,97 | 0,62 | 8,25 | 328 | 325 (155) |
| attesa 30 minuti | 5,31 | 15,29 | 4,59 | 5,06 | 5,64 | 15,64 | 0,83 | 8,97 | 251 | 248 (78) |
| a mercato subito | 7,95 | 22,63 | 7,09 | 7,37 | 8,18 | 35,43 | 0,26 | 22,63 | 10281 | 0 (0) |

**F5 con la tendenza e il tetto al 50%**

| variante | 2021 | 2022-2024 | 2022 | 2023 | 2024 | scarto triplo 22-24 | lunedì peggiore | spesa dei mancati | mancati | scattati (la base li prendeva) |
|---|---|---|---|---|---|---|---|---|---|---|
| base (regola di oggi) | 6,40 | 22,33 | 6,50 | 6,56 | 9,28 | 22,69 | 2,22 | 12,09 | 153 | 0 (0) |
| soglia 0,25% | 24,50 | 40,46 | 11,40 | 13,61 | 15,45 | 43,00 | 1,19 | 31,32 | 1164 | 1155 (1011) |
| soglia 0,50% | 19,72 | 30,16 | 7,68 | 10,62 | 11,86 | 31,21 | 0,89 | 20,27 | 479 | 463 (326) |
| soglia 1,00% | 12,40 | 24,61 | 6,65 | 8,54 | 9,42 | 25,12 | 0,99 | 14,45 | 231 | 188 (78) |
| attesa 15 minuti | 5,97 | 22,35 | 5,78 | 7,88 | 8,70 | 23,06 | 1,33 | 12,29 | 276 | 273 (123) |
| attesa 30 minuti | 7,08 | 23,16 | 6,59 | 7,61 | 8,96 | 23,71 | 0,89 | 13,02 | 220 | 217 (67) |
| a mercato subito | 11,48 | 36,31 | 11,17 | 12,28 | 12,87 | 56,85 | 0,38 | 36,31 | 8708 | 0 (0) |

(Mancati, spesa dei mancati, scattati e lunedì peggiore: 2022-2024. Per «subito» tutti gli ordini sono a mercato.)

### I sei punti, variante scelta A15
1. Spesa più bassa di almeno il 15%: 0,22%. **non passa**
2. Più bassa in ogni anno: 2022 4,21 contro 4,88, 2023 5,08 contro 4,26, 2024 5,23 contro 5,41. **non passa**
3. Senza i 5 lunedì di maggior risparmio: 12,77% contro 10,87%. **non passa**
4. t della differenza per lunedì: 0,03 (robusto 0,03), serve 2. **non passa**
5. Scarto triplo: 14,97% contro 14,79%. **non passa**
6. Con la tendenza e il tetto: 22,35% contro 22,33%. **non passa**

Le altre varianti (solo da mostrare, non scelte):

| variante | risparmio sul 2022-2024 | t |
|---|---|---|
| soglia 0,25% | -84,17% | -6,71 |
| soglia 0,50% | -40,89% | -3,67 |
| soglia 1,00% | -18,38% | -1,94 |
| attesa 15 minuti | 0,22% | 0,03 |
| attesa 30 minuti | -5,07% | -0,82 |

## Variante migliore e sensibilità alle vicine
Sul 2022-2024 la spesa più bassa è di A15 per F5 (14,52% contro 14,55% della base) e della base per F5 con la tendenza
(22,33%). Le soglie peggiorano in modo ordinato: più la soglia è stretta, più si spende. A15 e A30 stanno intorno alla base.

## Anomalie e possibili errori di motore o dati
* 6 file giornalieri inesistenti. La verifica proponeva di cercarli nel file del mese; lo scaricatore non lo fa, e «Chiuso prima del calcolo»
  dice «file assente: a mercato a p0»: così ho fatto. Sono 6 ordini su 12757.
* Lo scaricatore sceglie le coppie dal pannello intero (`seconda.pannello()`); tutti gli ordini calcolati dal pannello di sviluppo sono presenti nel file.
* Candele del prezzo scambiato; il bot nel paper decide l'eseguito con il prezzo mark.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Le undici della verifica (accettate). In più: i punti 1-6 delle varianti non scelte sono calcolati solo da mostrare; «spesa dei mancati» è la spesa degli ordini non
eseguiti a p0 dalla variante; «scattato» è soglia scattata prima delle 01:00 o attesa finita prima dell'ora senza esecuzione.
