# Risultati della prova 237 (F5 con i pesi che tolgono il rischio in comune)

Eseguita il 16 dicembre 2026 da strategy-researcher, solo periodo di sviluppo (lunedì 4 gennaio 2021 – lunedì 23 dicembre 2024, 208 settimane; niente dopo il 2024 letto o stampato).
Codice `research/programma7/duecentotrentasettesima.py`, commit di partenza 8b82a71 (regole committate in 44ef758, non toccate). Il codice non è committato.

## Riepilogo
**Non promettente.** Il cancello 0 passa (i pesi sono diversi da quelli di F5), ma le due varianti perdono contro F5 su tutte le condizioni tranne il numero di stop: composto 5,5 e 5,5 volte contro 9,8 di F5, Sharpe 1,88 e 1,85 contro 2,10, discesa più profonda, differenza settimanale negativa (t −2,09 e −1,84), sotto il 95° percentile del controllo contro il caso (27° e 30° percentile: peggio o pari a una matrice presa a caso). La volatilità scende (27% contro 31%) ma il rendimento scende di più.

## La prova come è scritta e scala di tempo
Citata da `DUECENTOTRENTASETTESIMA.md`: «F5 con gli stessi acquisti e le stesse vendite, ma con i pesi che tolgono il rischio in comune (varianza minima del paniere intero)»; 90 giorni di rendimenti logaritmici, covarianza ridotta `C = 0,5·S + 0,5·diag(S)`, SLSQP (`ftol 1e-12`, `maxiter 500`), limiti A (0,5; 2) e B (0,25; 4) sul peso di F5, ogni lato somma 1. Scala di tempo: settimanale (lunedì a lunedì), ordini limite con candele a 1 ora; 200% (ogni lato 100%) come la 212, e 300% con stop e ripartenza il lunedì dopo come la 187.

## Implementazione
`research/programma7/duecentotrentasettesima.py` (usa `centosettantaquattresima`, `centottantasettesima.contesto_sviluppo`, `centottantaseiesima.misure`, `asticella.esame`). Risultati in `research/programma7/risultati_duecentotrentasettesima/` (`cancello0.json`, `risultati.json`, `esame.json`, `controllo_caso.json`, `settimane_{riferimento,A,B}.csv.gz` colonna `netto` al 200%, `settimane_*_dettaglio.csv.gz`, `settimane_*_300_con_stop.csv.gz`, `settimane_tornate.csv`). `vault.controlla_serie` eseguita prima di ogni salvataggio. Seme 237 + i (i = 1..100).

## Varianti provate
3 righe di calcolo (F5 di riferimento, A, B) più 100 giri per variante del controllo contro il caso (nel file del controllo, non una riga ciascuno). Registro: `research/trials/duecentotrentasettesima.csv` (3 righe: riferimento, A, B; nessuna variante fallita). Conto delle prove: +2 (A e B).

## Risultati (al 200%, stesse 208 settimane; F5 dal suo motore)
| | composto | annuo | discesa a fine settimana | Sharpe 52 | volatilità | spese annue | giro medio | costo per unità di giro | beta su Bitcoin |
|---|---|---|---|---|---|---|---|---|---|
| F5 | +982% | 81,7% | −26,7% | 2,10 | 30,8% | 3,1 punti | 1,39 | 0,043% | −0,077 |
| A | +553% | 60,1% | −30,1% | 1,88 | 27,0% | 3,3 punti | 1,49 | 0,043% | −0,059 |
| B | +546% | 59,6% | −31,0% | 1,85 | 27,3% | 3,4 punti | 1,51 | 0,043% | −0,063 |

Per anno (2021, 2022, 2023, 2024): F5 +217%, +37%, +33%, +88%; A +205%, +23%, +23%, +40%; B +219%, +22%, +23%, +35%.
Senza la settimana migliore: F5 +812%, A +456%, B +450%.
Differenza settimanale con F5: A media −0,27 punti, t robusto −2,09, correlazione 0,94, differenza annua negativa in 4 anni su 4; B media −0,27 punti, t −1,84, correlazione 0,92, positiva solo nel 2021 (+2,4 punti).
Alla stessa volatilità (descrittivo): annuo A 68,5%, B 67,2%, contro F5 81,7%.

**Al 300% con stop (come la 187):** F5 composto +2585%, 2 stop, discesa a fine settimana −40,5% (nel caso peggiore dentro la settimana −51,8%), Sharpe 1,99; A +1405%, 1 stop, −42,1% (−55,9%), Sharpe 1,89, t differenza −1,68; B +1247%, 2 stop, −43,0% (−55,7%), Sharpe 1,77, t differenza −1,74. Liquidazioni: zero per tutte.

**Cancello 0** (passa per A e B in ogni lettura): distanza dei pesi da F5 (½·Σ|Δ| sui due lati) 31,4% (A) e 33,7% (B), cioè 15,7% e 16,9% per lato; correlazione per rango 0,66 e 0,63 (soglia di stop 0,95); quota dei pesi sul limite 16% (A) e 4% (B) (non «di bordo»); peso massimo per moneta 0,40; numero efficace di monete per lato 18,9 (A), 18,2 (B), 22,1 (F5); settimane tornate ai pesi di F5: 0 su 208; stesse monete di F5 e somma dei lati uguale: sì; matrice ridotta sempre definita positiva (autovalore minimo 1e-4).

**Controllo contro il caso** (100 giri, matrice di un altro lunedì): Sharpe medio 1,98 (A) e 1,96 (B), 95° percentile 2,26 e 2,33; la variante sta al 27° e 30° percentile. Anche la matrice a caso rende meno di F5 (2,10): la perdita viene soprattutto dal cambiare i pesi lontano dall'inverso della volatilità, non dalla matrice scelta.

**Esame in vigore** (`asticella.esame`, 200%): A probabilità 0,44, t 3,12, ogni anno positivo, 143 settimane efficaci; B 0,43, t 3,07; F5 da sola 0,58, t 3,42 (anche F5 da sola sta sotto 0,80 in questo calcolo). Entrambe NON PROMETTENTE. Esame sulle serie al 300% con stop: in `esame.json`.
**Parità con F5:** il file `risultati_controllo_parita/settimane_F5.csv.gz` (stesse 208 settimane) differisce dal motore: scarto lordo massimo 0,63 punti, in 16 settimane su 208 (tutte nel 2023: marzo-giugno), con 11 settimane che hanno un numero di monete diverso (vedi Anomalie).

## Variante migliore e sensibilità
Nessuna variante migliora F5. A e B sono vicine fra loro (Sharpe 1,88 e 1,85, composto 5,5 e 5,5): l'allargamento dei limiti da 0,5-2 a 0,25-4 non cambia il risultato.

## Anomalie e possibili errori di motore o dati
1. **Scarto di parità con F5 del 7 dicembre** (sopra): 16 settimane del 2023 con lordo diverso fino a 0,63 punti e 11 con un diverso numero di monete. Il file di parità è del 7 dicembre (commit 6e17c85); probabile cambio del pannello o dell'elenco monete da allora. Non l'ho indagato né corretto. Non cambia il giudizio (confronto fatto col motore sugli stessi lunedì, come chiede il brief), ma la parità scritta nelle regole non è esatta.
2. In 1 settimana di sviluppo una coppia di monete aveva meno di 60 giornate comuni: la covarianza di quella coppia è stata messa a zero (vedi letture).

## Varianti non previste che proporrei (non eseguite)
Nessuna. (Si nota solo che il controllo contro il caso rende quanto A e B: la regola non ha un segnale in più della semplice cautela sui pesi.)

## Domande aperte
1. La parità con `settimane_F5.csv.gz` mostra 16 settimane del 2023 diverse: da chiarire se il pannello è cambiato dopo il 7 dicembre.
2. Esame in vigore della F5 da sola: 0,58 (sotto 0,80) in questo calcolo con 208 settimane di sviluppo; la condizione 7 è quindi fallita per tutti, per regola delle compagne la variante peggiora comunque la base su ogni criterio.

## Letture delle regole che ho dovuto scegliere (Chiuso prima del calcolo)
* I rendimenti dei 90 giorni prima del 4 gennaio 2021 ci sono (369 giorni di prezzo prima del primo lunedì, tutte le monete scelte con 90 rendimenti validi nel primo lunedì). Il rendimento del giorno d è log(chiusura d / chiusura d−1) per d da k−90 a k−1, la stessa convenzione di `ottava.sigma_30`.
* Coppie con meno di 60 giornate in comune: covarianza messa a 0 (la regola non dice cosa fare); accaduto in 1 settimana.
* Distanza del cancello 0: ho calcolato tutte le letture (somma sui due lati o per lato, tutte le settimane o solo quelle con posizioni): in ogni lettura è sopra il 5%, quindi non cambia l'esito.
* Correlazione per rango: Spearman dentro il lato, media su settimane e lati con almeno 3 monete.
* «Quota sul limite»: monete con peso a `a·w5` o `b·w5` entro 1e-6 relativo.
* Resti numerici del solutore: peso rinormalizzato per lato a somma 1 solo dopo il controllo dei limiti a 1e-6.
* Righe prima del 4 gennaio 2021 (usate dal motore solo per il giro della prima settimana): pesi nuovi calcolati anche lì quando i 90 giorni ci sono.
* Controllo contro il caso: il lunedì estratto a caso è fra le 208 settimane di sviluppo, diverso da k; se una moneta lì ha meno di 60 rendimenti si riestrae (fino a 20 volte, poi i pesi di F5); semi 238 … 337.
* Condizione 2 (discesa) letta in senso stretto (nessuna tolleranza), sulla discesa a fine settimana al 200%. Condizione 7 (esame) sulla serie al 200%; l'esame sulla serie 300% con stop è in `esame.json` come informazione.
* Beta su Bitcoin: pendenza della regressione del netto settimanale (200%) sul rendimento settimanale di Bitcoin del pannello.
