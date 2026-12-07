# Risultati della prova 180 (il prestito delle monete su OKX come segnale)

## Riepilogo
* Cancello 0: **PASSA**. 1720 giorni su 1795 (95,8%, soglia 60%) con almeno 15 monete con il tasso che varia (141 monete con tasso OKX, tutte scaricate). Per anno: 2022 336/365, 2023 345/365, 2024 340/366, 2025 365/365, 2026 334/334.
* Esame in vigore: **A NON promettente** (Sharpe 0,27, anni positivi 2/5, t robusto 0,58, probabilità che non sia fortuna 0,00). **A' NON promettente** (Sharpe -1,47, 0/5 anni, t robusto -3,05).
* Criteri in più (solo A, la dichiarata prima): correlazione con G1 +0,04 (sotto 0,3, ok); Sharpe dopo G1 0,22 con t 0,5 (sotto 2, fallisce). Non c'è segnale: la strategia non è G1 con un altro nome, ma non guadagna da sola.
* Tutte e due i versi falliscono, quindi nessuna delle due va avanti. Il conto passa da 342 a 344 (2 varianti, 1 famiglia).

## La prova come è scritta e scala di tempo
Regole: `research/programma7/CENTOTTANTESIMA.md` (commit 930e8162): segnale d = (media dei 3 giorni - media dei 30 giorni precedenti) / (deviazione dei 30 giorni + 0,001) del tasso orario OKX (`lendingRate`); A long il quinto con d più alto e short il più basso, metà capitale per gamba, pesi uguali, tetto 10% per moneta; A' con i segni scambiati; esecuzione all'apertura del giorno dopo il segnale, tenuta un giorno. Scala: **un giorno** (esame sulle settimane, 365 giorni per lo Sharpe qui sotto).

## Implementazione
`research/programma7/centottantesima.py` (comandi `scarica`, `cancello`, `prova`), motore `terza.conto` con costi ufficiali (0,05% a mercato, scarto 0,01% BTC/ETH/SOL e 0,02% le altre, funding vero del pannello). Dati: `research/data/okx_prestiti/` (fuori da git). Risultati in `risultati_centottantesima/` (`cancello.json`, `esame.json`, `giorni_monete_variabili.csv.gz`, `settimane_*.csv.gz`, `giorni_*.csv.gz`, `scarico.log`, `prova.log`). Non committato (lo fa la sessione principale); commit di partenza delle regole 930e8162.

## Varianti provate
3 righe in `research/trials/centottantesima.csv`: `cancello0`, `A`, `Ap`. Nessuna variante fallita.

## Risultati (1794 giorni, 1 gennaio 2022 - 29 novembre 2026)
| | A | A' |
|---|---|---|
| rendimento composto | +17,3% (+3,3% l'anno) | -74,0% (-24,0% l'anno) |
| discesa più grande | -49,8% | -75,1% |
| Sharpe su 365 giorni | 0,27 | -1,47 |
| anni (2022 2023 2024 2025 2026) | -15,2 -10,4 -12,2 +35,4 +29,7 | -10,3 -11,1 -5,6 -44,6 -37,7 |
| spese l'anno (punti di capitale) | 0,105 (giro medio 0,41 al giorno) | 0,105 |
| funding l'anno | -0,052 | +0,052 |
| giorni senza posizioni | 166 | 166 |
| monete aperte, media | 13,2 | 13,2 |
Esame in vigore: t robusto A 0,58 (259 settimane efficaci), A' -3,05; probabilità 0,00 per tutte e due.
Criteri in più, A: correlazione con G1 +0,039 (Spearman +0,032); nei giorni in cui G1 perde (827) -0,008; nei giorni con la media delle 100 monete oltre +3% (344) +0,045; con la media delle 100 monete +0,041. Sharpe dopo G1 0,22 (t intercetta 0,5). Miscela 50/50 con G1: Sharpe 1,62, peggior anno -1,7% (G1 sola sugli stessi giorni: Sharpe 1,83, peggior anno +5,8%): peggiora. A': correlazione -0,040, Sharpe dopo G1 -1,42 (t -3,1).

## Variante migliore e sensibilità
La migliore è A, ma non passa nulla. Le due varianti sono una lo specchio dell'altra: la differenza (0,27 contro -1,47, prima dei costi quasi uguali a meno delle spese) dice che il verso conta, ma A guadagna solo nel 2025-2026 e perde i tre anni prima. Nessuna variante vicina provata (non previste).

## Anomalie e possibili errori
* Il controllo dei buchi (`buchi_archivio`) ha segnalato 3 monete con giorni mancanti dal 1 settembre 2026, non riempiti (già noto: 28 ottobre).
* Il pannello settimanale arriva al 23 novembre (domenica 29): il 30 novembre non ha l'universo, quindi la prova va fino al 29.
* I tassi OKX partono da fine 2021 per le monete vecchie; nessun errore di scarico (0 errori).
* Nessun errore di motore visto.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: A va male prima del 2025 e A' sempre. Una tenuta più lunga (settimana) è l'unica idea ovvia, ma sarebbe una famiglia nuova da scrivere prima.

## Domande aperte
* Lettura di «30 giorni» per i tassi: ho usato i 30 giorni D-33..D-4 per tutti e due (cancello e denominatore); con i 30 giorni fino a ieri il cancello dà 96,2%, stesso esito.
* Letture scelte (non scritte nelle regole): tasso del giorno = media delle 24 ore con timbro in (D 00:00, D+1 00:00]; moneta variabile = deviazione dei 30 giorni sopra 0; sotto 15 monete variabili nel giorno non si apre niente; quinto = numero di monete diviso 5 (almeno 3), peso per gamba min(0,5/quinto; 0,10) con il resto in contanti (per questo l'esposizione resta bassa, 13 monete in media); nomi delle monete uguali al simbolo senza USDT (1000PEPE, 1000SHIB ecc. e le parti «prima del rilancio» non entrano); l'esame in vigore guarda le settimane fino al 5 ottobre 2026 (taglio del mazzo), le misure qui sopra sono su tutto il periodo.
* Il cancello è stato calcolato con tutto il periodo fino al 30 novembre, la prova fino al 29.

## Testo per il proprietario (parole semplici)
Il prezzo del prestito delle monete su OKX non dà un vantaggio. Il dato c'è ed è abbastanza ricco (quasi ogni giorno ci sono monete con il prezzo che cambia), ma scommettere sulla moneta con il prestito che rincara ha reso poco (+3% l'anno, tre anni su cinque in perdita) e il contrario ha perso quasi tutto. Non è una copia di G1 (non si muovono insieme), ma da sola non guadagna e mescolata a G1 la peggiora.

## Riga 180 proposta
`180: BP: il prestito delle monete come segnale (OKX, 141 monete, mai usato): cancello 0 passato (95,8% dei giorni con almeno 15 monete variabili); A (long il quinto che rincara di più) Sharpe 0,27, anni 2/5, t robusto 0,58, NON promettente; A' (il contrario) Sharpe -1,47, 0/5 anni, t -3,05, NON promettente; correlazione con G1 +0,04 ma Sharpe dopo G1 0,22 (t 0,5); conto 342 -> 344 (1 famiglia, 2 varianti).`
