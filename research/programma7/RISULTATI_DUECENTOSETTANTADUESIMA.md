# Prova 272: presa di guadagno e stop su ogni moneta di G1: risultati

## Riepilogo
* **Esito secondo l'esame scritto prima: NON promettente.** La scelta sugli anni prima dà «nessuna presa, nessuno stop» in tutti e tre gli anni (2022, 2023, 2024): la serie in avanti coincide con G1 com'è (+2,92, Sharpe 1,46, discesa -45,9%), quindi il punto 1 fallisce; esame in vigore: probabilita 0,36, t 1,90.
* Sul 2021-2024 intero nessuna coppia a stop stretto regge: con stop del 2-5% il conto va quasi a zero (le uscite e le riaperture costano piu di quanto salvino); gli stop larghi (10-15%) e le prese del 10-15% lasciano la strategia viva ma peggio di G1 com'e (+16,1) salvo la sola presa a 15% e 10% senza stop (+24,7 e +19,0) che pero hanno la discesa piu profonda (-55% e -64%).
* Periodo 4 gennaio 2021 - 29 dicembre 2024; periodo chiuso non toccato.

## La prova come e scritta
`DUECENTOSETTANTADUESIMA.md` (b94a979). Scala giornaliera con candele a 1 ora, G1 al 300%.

## Implementazione
`research/programma7/duecentosettantaduesima.py` (importa il motore della 257; `simula4` aggiunge presa e stop per moneta; non committato). **Controllo: con «nessuna presa, nessuno stop» ridà `base_G1` della 257 byte per byte.**
Esecuzione per moneta (letture): la moneta esce alla prima ora 0-22 in cui il massimo o il minimo della candela a 1 ora tocca il livello (rispetto al prezzo delle 00:00, nel verso della posizione); prezzo di uscita = il livello; stop con costo di mercato della moneta piu 0,05%, presa con 0,02%; se nella stessa ora si toccano tutte e due vale lo stop; il funding della moneta si paga fino all'ora di uscita; il giorno dopo la moneta rientra ai pesi di G1 con le spese di apertura a limite della moneta al posto della sua variazione di peso (`spese_a_limite` per moneta); le monete senza candele orarie non possono uscire; lo stop del conto vero resta come nel motore.

## Le candele di ogni posizione (75.370 posizioni-giorno, 620 senza candele orarie)
File `risultati_duecentosettantaduesima/candele_posizioni_G1.csv.gz` (giorno, moneta, lato, peso al 300%, massimo, minimo, chiusura rispetto alle 00:00, ore del massimo e del minimo, guadagno piu alto e perdita piu grande nel verso della posizione) e `riassunto_candele_per_livello.csv` (livelli da 1% a 20%).
| livello | posizioni che lo toccano a favore | chiudono in media a | di queste chiudono sotto il livello | lasciato fra il massimo e la chiusura | posizioni che lo toccano contro | chiudono in media a | chiudono oltre il livello | chiudono in positivo |
|---|---|---|---|---|---|---|---|---|
| 3% | 38.624 | +2,9% | 52,6% | 4,75 punti | 38.773 | -2,8% | 47,0% | 24,4% |
| 5% | 23.608 | +4,9% | 53,7% | 5,10 punti | 23.465 | -4,8% | 45,8% | 15,1% |
| 10% | 7.411 | +9,6% | 57,3% | 7,02 punti | 7.137 | -9,5% | 41,8% | 6,6% |

Metà delle posizioni tocca +3% a favore (e metà -3% contro) nel giorno; di quelle che toccano +5%, il 54% chiude sotto +5%.

## Le 64 coppie sul 2021-2024 (composto; discesa orarie nella mappa a parte: `mappa_composto_64.csv`, `mappa_discesa_64.csv`)
* G1 com'e: composto +16,10, discesa -45,9%. La coppia scelta con la regola scritta (media lisciata sulle vicine, discesa non piu profonda): **presa 15% e stop 15%: +4,88, discesa -44,8%** (uscite: 2.681 prese, 2.476 stop in quattro anni), cioe peggio di G1 com'e.
* Senza lisciare, i numeri piu alti sono: presa 15% senza stop +24,7 (discesa -55,1%), presa 10% senza stop +19,0 (-63,5%): la discesa e piu profonda della base, quindi fuori dalla regola della scelta.

## Le coppie scelte anno per anno (sulla prova in avanti)
| anno applicato | scelta sugli anni prima | coppia |
|---|---|---|
| 2022 | 2021 | nessuna presa, nessuno stop |
| 2023 | 2021-22 | nessuna presa, nessuno stop |
| 2024 | 2021-23 | nessuna presa, nessuno stop |

## I quattro punti sulla serie in avanti (2022-2024)
G1 con la regola scelta e G1 senza regola coincidono (nessuna uscita): composto +2,92 (+2,92), Sharpe 1,46 (1,46), discesa -45,9% (-45,9%). Punti 1-2-3-4: no-si-si-no (il punto 4: esame in vigore, probabilita 0,36, t 1,90). Differenza settimanale: 0.

## Anomalie
Nessuna. Il motore senza regola ridà la 257. La scelta lisciata considera adiacente «nessuno» e la prima soglia (come nella 258): per questo in tutte le 64 la zona «nessuna presa» e «nessuno stop» ha vicini pessimi e la regola ha comunque scelto la strategia com'e.

## Varianti non previste che proporrei (non eseguite)
La presa di guadagno sola a 10-15% (senza stop) ha il composto piu alto sul 2021-2024 ma una discesa piu profonda: sarebbe da provare solo come regola nuova scritta prima, in avanti.

## Letture scelte (le piu vicine alla 258)
Vedi sopra: esecuzione per moneta; livelli e stop contano solo le ore 0-22; le candele del riassunto usano le ore 0-23 e solo le posizioni con candele orarie; discesa dell'esame = quella oraria del conto.

## Domande aperte
Nessuna.
