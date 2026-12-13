# Risultati prova 219 (MT): Bitcoin ed Ether in acquisto con i mercati tradizionali in rialzo

### Riepilogo
Esito secondo l'esame scritto prima: **NON promettente** (A, B e C: 0 su 3). Falliscono la condizione 1 (eccesso a mercato fermo: t robusto 0,43 / 1,21 / 1,06, soglia 2; intercetta giornaliera t 0,67 / 1,20 / 0,97) e la 5 (percentile contro il caso 0,80 / 0,90 / 0,89, soglia 0,95); A e C anche la 2 e la 3. Sole condizioni soddisfatte da tutte: la 4 (miscela 80/20) e la 6 (correlazione con R1 0,55 / 0,25 / 0,50). Sviluppo 2021-01-01..2024-12-31, nessun dato dal 2025.

### La prova come è scritta e scala di tempo
`research/programma7/DUECENTODICIANNOVESIMA.md` (regole 5ac70df, prima c799051). Scala: una decisione al giorno, apertura 00:00 UTC; esame sulle settimane lunedì-domenica come F5 (208 settimane).

### Implementazione
`research/programma7/duecentodiciannovesima.py` (commit di base al momento del calcolo: vedi colonna commit del registro; file non committati). Un processore.

### Varianti provate
6 righe (A, B, C, R0, R1, R2; nessuna fallita, nessuna extra). Registro `research/trials/duecentodiciannovesima.csv`.

### Risultati (1461 giorni; Sharpe su 365 giorni; costo per giro 0,06% sul conto)
| | composto | discesa max (giorni) | Sharpe | quota | giri/anno | spese/anno | per anno 2021/22/23/24 |
|---|---|---|---|---|---|---|---|
| R0 tenuta | +142% | -77% | 0,67 | 1,00 | 0,1 | 0,03% | +114 / -66 / +106 / +62 |
| R1 prezzo | +124% | -55% | 0,66 | 0,58 | 7,9 | 0,98% | +71 / -33 / +57 / +25 |
| R2 voto | +151% | -57% | 0,70 | 0,56 | 5,6 | 0,69% | +59 / -27 / +64 / +31 |
| A Nasdaq | +177% | -56% | 0,74 | 0,72 | 5,1 | 0,63% | +99 / -31 / +19 / +71 |
| B dollaro | +228% | -59% | 0,89 | 0,40 | 5,0 | 0,60% | +39 / -22 / +92 / +59 |
| C liquidità | +207% | -51% | 0,82 | 0,47 | 3,1 | 0,39% | +72 / -23 / +83 / +28 |

Eccesso a mercato fermo (annuo; per anno 21/22/23/24; t robusto settimanale; intercetta annua e t semplice/robusto):
A +7,9% (+0,21/+0,24/-0,34/+0,21; t 0,43; alfa +10,7%, 0,67/0,68); B +21,8% (+0,10/+0,11/+0,39/+0,27; t 1,21; alfa +20,2%, 1,20/1,21); C +19,2% (+0,37/+0,13/+0,28/-0,01; t 1,06; alfa +16,4%, 0,97/0,98).
Esame in vigore sulla variante da sola (settimane): A t 1,39, B 1,78, C 1,49; probabilità 0,00 / 0,01; tutte non promettenti (2022 negativo). Sull'eccesso: t 0,43 / 1,21 / 1,06, probabilità sotto 0,01.
Miscela 80% F5 + 20% variante: Sharpe 52 settimane +0,14 / +0,19 / +0,14 su F5 (F5 2,10; R0 +0,09); discesa -15,7% contro -26,7% di F5 (identica per tutte, stessa fase di mercato in cui le varianti sono tutte in acquisto).
Controllo contro il caso (500 rimescolii a blocchi di 20 giorni, seme 219): percentile A 0,80 (95° = 0,95 contro Sharpe 0,74), B 0,90 (1,02 contro 0,89), C 0,89 (0,96 contro 0,82).
Correlazione posizioni: con R1 A 0,55, B 0,25, C 0,50, R2 0,55; fra varianti A-B 0,22, A-C 0,38, B-C 0,24.

### Variante migliore e sensibilità
Per Sharpe B (0,89 contro 0,67 della tenuta), ma il vantaggio è in gran parte la minor quota in un periodo con un -66% (2022): dall'eccesso a mercato fermo sale solo un t di 1,2. Nessuna variante vicina è prevista (soglie fisse). Il vantaggio su R0 e R1 è dentro il caso (percentile 0,80-0,90).

### Anomalie e possibili errori di motore o dati
Nessuna. Avvisi numpy sulla correlazione di R0 (posizione costante, correlazione non definita). La discesa identica delle miscele è coerente (vedi sopra).

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Letture minori (9, in `risultati_duecentodiciannovesima/VERIFICA.md`): R1 per gamba, t dell'intercetta come il più basso fra semplice e Newey e West, eccesso settimanale come somma, quota costante. Nessuna cambia l'esito (le condizioni 1 e 5 falliscono con margine in ogni lettura ragionevole).
