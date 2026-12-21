# Prova 121: ambiguità trovate nella verifica (21 dicembre 2026). NIENTE è stato calcolato.

Le regole sono in `REGOLE.md`. Controllo fatto solo leggendo le serie salvate delle sei basi (2016-2024) e `dati/SPY.csv`; nessuna variante eseguita, nessun file di risultati.
La quadratura delle sei basi a leva 1 e senza stop (esame con `contanti=`, serie come da tabella) torna: 20 → 0,908; 50 → 0,742; 56 → 0,737; 96 → 0,910; 116 → 0,791; 34 (colonna `B premio|R=10|positivo|lungo_o_fuori`) → 1,079. Scarto sotto 0,002 su tutte.

## 1. Il primo giorno di molte operazioni è un giorno di solo costo (cambia il prezzo d'entrata e quindi gli stop)
La tabella dice «posizione = giorni con rendimento diverso da zero» per 20, 50, 56, 34, e il prezzo d'entrata si deduce dal rendimento scritto nel «primo giorno dell'operazione».
Ma in queste serie il primo giorno con rendimento diverso da zero è spesso il giorno del solo costo d'ingresso (rendimento scritto circa −1 punto base, mentre lo SPY quel giorno si muove oltre 0,15%): la posizione rende dal giorno dopo.
Conteggio (operazioni = gruppi di giorni consecutivi diversi da zero; primo giorno di solo costo = |serie| sotto 0,03% e |SPY| sopra 0,15%):
* 20: 59 operazioni su 71; 50: 81 su 100; 56: 36 su 49; 34: 48 su 62. Ultimo giorno di solo costo: zero (il costo d'uscita sta sul giorno con rendimento).
Letta alla lettera, la regola sceglie fra Close(t−1) e Open(t) il prezzo più vicino a un rendimento di circa zero (cioè quello più vicino a Adj Close(t)): un prezzo d'entrata sbagliato di circa un giorno, e il primo giorno vero con rendimento viene trattato come giorno dopo l'entrata.
**Letture possibili:** (a) alla lettera (entrata sul giorno di solo costo, prezzo quasi arbitrario); (b) il primo giorno dell'operazione è il primo giorno con rendimento che non è di solo costo, e il prezzo d'entrata è Close del giorno di solo costo.
Cambia i giorni in cui scatta lo stop −3% e −5% fisso (soglie vicine al movimento di un giorno) e la durata di ogni operazione di un giorno. Per 96 e 116 il problema non c'è (quota da `posizioni.csv`, posizioni tenute dall'apertura).
**Domanda:** vale (a) o (b)? Per (b) serve anche la definizione di «solo costo» (soglia scritta prima).

## 2. La 116 (V5) non è mai a zero: c'è una sola operazione su tutto il 2016-2024
`posizioni.csv`, colonna `V5_quota`: valori solo 1,25 (1032 giorni), 1,00 (815), 0,50 (417); nessun giorno a zero. Per la regola «un cambio di quota dentro non apre una nuova operazione» e «non si rientra dentro la stessa operazione», la 116 con V1, V2, V3, V4, V7, V8 è **una sola operazione dal 4 gennaio 2016**.
Primo stop sullo SPY (prezzo d'entrata = Open del 4/1/2016): −3% fisso il 7/1/2016; −5% fisso il 13/1/2016; −5% mobile il 13/1/2016; −8% mobile l'11/2/2016. Dopo: contanti fino al 31/12/2024 (nove anni), cioè le sei varianti con stop della 116 rendono i contanti e sono prive di senso.
La regola è chiara alla lettera, ma il risultato è degenerato e il perché (la 116 è sempre dentro) non era previsto.
**Letture possibili:** (a) alla lettera: sei celle della 116 uguali ai contanti (si riportano come tali); (b) l'operazione della 116 si riapre quando la quota passa da 50% a 100% o 125% («nuova entrata della serie», contro il testo che esclude i cambi di quota); (c) la 116 si prova solo con V5 e V6 (fondi) e non con gli stop.
**Domanda:** (a), (b) o (c)?

## 3. «Ordini agli stessi momenti» per i fondi e il momento dell'uscita non sono definiti
Le basi 20, 34, 50, 56 sono tenute da chiusura a chiusura (ingresso alla chiusura del giorno di solo costo, punto 1); la 96 e la 116 dall'apertura all'apertura (posizione `pos[t]` tenuta dall'apertura di t; notte con la posizione vecchia). Per SSO e SPXL (V5-V8) la regola dice «rendimento giornaliero del fondo × quota» e «ordini agli stessi momenti» ma:
* non dice come si ottiene il rendimento del fondo in un giorno di ingresso e di uscita (chiusura-chiusura, apertura-chiusura o notte): la differenza è la notte, che con SSO e SPXL pesa 2 e 3 volte;
* nella 96 l'uscita è all'apertura del giorno con quota zero: quella mattina `quota` vale 0, ma la notte prima è ancora dentro (il rendimento di quel giorno è nella serie). Con «operazione = giorni con quota maggiore di zero» quella notte resta fuori dall'operazione e, per un'operazione fermata dallo stop, resterebbe lo SPY invece dei contanti.
**Domanda:** per i fondi si usano gli stessi istanti della base (ingresso e uscita) e la notte di uscita della 96 e della 116 appartiene all'operazione? Proposta (non applicata): sì a entrambe, con i prezzi aggiustati del fondo nello stesso istante dello SPY.

## 4. Le serie della 20 (e di altre basi) sono costruite con prezzi di Alpaca, non con `SPY.csv` di Yahoo
Giorni con la serie diversa da quota × rendimento chiusura-chiusura di `SPY.csv` oltre 2 punti base: 20 → 342 su 801; 50 → 146 su 1859; 56 → 44 su 1981; 34 → 75 su 1973 (costi e base di aggiustamento diversa, vedi nota del 17 dicembre in `CHIUSO_TUTTE.md`: correlazione 0,984-0,9996).
Per gli stop (ingresso e controllo alla chiusura) la regola usa `SPY.csv`: il prezzo d'entrata inferito e il controllo dello stop usano un'altra base di aggiustamento della serie. Non cambia molto, ma i giorni di stop vicino alla soglia possono spostarsi. Da confermare che va bene (limite da scrivere).

## Cosa serve per ripartire
Risposte ai punti 1, 2 e 3 (il 4 è una conferma). Il codice non esiste ancora: nessun file in `prova_121/` tranne questo e `REGOLE.md`. Alla ripartenza le regole (con le risposte) vanno ricommittate prima del calcolo.
Nota: il comando `git log` sulle cartelle di `stock/` è bloccato dall'area (storia vecchia chiusa); `git status` mostra `REGOLE.md` senza modifiche rispetto all'ultimo commit (il brief dà ac2b3cc).
