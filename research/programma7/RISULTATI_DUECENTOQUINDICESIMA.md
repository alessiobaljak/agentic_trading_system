# Risultati della prova 215 (solo acquisto, previsione imparata in avanti), 13 dicembre 2026

## Riepilogo
Esito secondo l'esame scritto prima: **non promettente**. La variante A (Ridge) si ferma al cancello 0 (quota di monete sul lato lungo di F5 49,7%, soglia 40%). La variante B (alberi) passa il cancello 0 ma
sbaglia le condizioni 1, 2, 3 e 4: composto -52% sul periodo, Sharpe 0,01, discesa -80%, percentile 40 fra i 20 controlli, e il «motivo proprio» (meglio del paniere uguale) e' nullo (media -0,06 punti a settimana, t -0,21).
Giudizio dal 30 agosto 2021 (non dal 4 gennaio): il pannello non ha l'anno prima. Periodo: solo sviluppo (ultima settimana finita entro il 31 dicembre 2024).

## La prova come e' scritta (citata) e scala di tempo
File: `research/programma7/DUECENTOQUINDICESIMA.md` (commit f141ded). Citazioni principali: «solo acquisto ... ogni lunedi' le 10 monete con la previsione piu' alta ... esposizione 100%, pesi inverso di σ30, quantita' ferme una settimana;
entra una moneta gia' in portafoglio solo se resta nelle prime 20»; A «Ridge(alpha=100) sui 14 ranghi, finestra mobile 104 settimane, riallenato ogni 4 lunedi'»; B «HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=200,
min_samples_leaf=50, l2_regularization=1.0, early_stopping=False, random_state=215), finestra che cresce»; condizione per «promettente»: (1)-(5) del file. Scala: settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora.

## Implementazione
`research/programma7/duecentoquindicesima.py` (modo `prova`, 768 secondi in tutto, al massimo 2 processori). Commit di partenza: cc3e2bc (nulla committato da me). Letture scelte: `risultati_duecentoquindicesima/VERIFICA.md`.
Seme 215 (+i per i giri dei controlli). Motore: `centosettantaquattresima.conta` (spese a limite poi a mercato, funding, come 212 e 213).

## Varianti provate
2 varianti (A, B) piu' 3 riferimenti (F5, paniere uguale, Bitcoin). A: ferma al cancello 0, nessun conto di rendimento. Registro: `research/trials/duecentoquindicesima.csv` (5 righe). Risultati: `research/programma7/risultati_duecentoquindicesima/`
(`settimane_B`, `settimane_riferimento`, `settimane_paniere`, `settimane_bitcoin`, `settimane_miscela_B`, `cancello0.json`, `controlli.json`, `esame.json`, `risultati.json`).

## Risultati (174 settimane, dal 30 agosto 2021)
| serie | composto | discesa | Sharpe 52 | spese l'anno | costo per unita' di giro | 2021* / 2022 / 2023 / 2024 |
|---|---|---|---|---|---|---|
| F5 (200%) | +329,0% | -26,7% | 1,83 | 3,1% | 0,043% | +25,5 / +36,5 / +33,5 / +87,6 |
| B (100% acquisto) | -52,2% | -80,4% | 0,01 | 2,3% | 0,047% | -5,1 / -75,0 / +99,2 / +1,3 |
| paniere uguale | -59,5% | -85,3% | 0,05 | 0,4% | 0,049% | -0,4 / -80,7 / +104,7 / +3,1 |
| Bitcoin | +42,7% | -76,5% | 0,46 | 0 | - | -9,1 / -66,3 / +135,9 / +97,4 |
| miscela 75% F5 + 25% B | +197,2% | -16,5% | 1,47 | - | - | +19,7 / -5,0 / +52,1 / +71,8 |
(* 2021 = 18 settimane.) Giro medio a settimana: B 0,95 (peso), F5 1,39. Senza la settimana migliore: B -62,3%.
Esame in vigore (B): non promettente (netto non positivo, anni 2021 e 2022 negativi, t robusto 0,03, probabilita' 0,0001). F5 da sola nello stesso periodo: t 2,87, probabilita' 0,40, ogni anno positivo.

Cancello 0 (periodo di giudizio):
| | A | B |
|---|---|---|
| quota di monete sul lato lungo di F5 (a caso 26,4%) | **49,7%** (peso 51,3%) FERMA | 35,6% (peso 38,2%) passa |
| correlazione di rango previsione / -S7 (media; min; max) | +0,30 (-0,26; +0,76) | +0,19 (-0,11; +0,56) |
| monete diverse in 3 anni e mezzo | 142 | 198 |
| monete in portafoglio (media) / giro medio peso | 12,8 / 0,73 | 12,1 / 0,94 |
| beta a Bitcoin (t) | 0,99 (13,1) | 0,98 (13,7) |
Correlazione dentro le soglie -0,3 / +0,5 per tutte e due; monete diverse non sotto 15.

Controlli (B, 20 giri con obiettivi mescolati): Sharpe medio 0,02, mediana 0,05, 95° percentile 0,23, massimo 0,24; B 0,01 = percentile 40. Per A non eseguiti (variante ferma).

Condizioni per B: (1) no (Sharpe 0,01, t 0,03, anni 2021 e 2022 negativi); (2) no (miscela Sharpe 1,47 contro 1,83 di F5, serve almeno 1,93; la discesa e' migliore, -16,5% contro -26,7%); (3) no (B meno paniere: media -0,058 punti a settimana, t -0,21;
costante sul Bitcoin della differenza +0,056 punti a settimana, t 0,23; lettura alternativa della costante della sola B sul Bitcoin: -0,63 punti, t -1,77: stessa risposta); (4) no (percentile 40); (5) si.
Differenza B meno paniere per anno: 2021 -4,7, 2022 +5,7, 2023 -5,5, 2024 -1,8 punti.
Verdetto: A «ferma al cancello 0» (condizione 5 no, quindi non promettente); B non promettente.

## Variante migliore e sensibilita'
Nessuna variante utile. B e' indistinguibile dal paniere uguale (beta a Bitcoin 0,98; la differenza dal paniere ha beta -0,17 con t -4,3, cioe' B ha un po' meno rialzo del paniere). Varianti vicine non previste dalle regole: non provate.

## Anomalie e possibili errori di motore o dati
- Nessun errore di motore o dati trovato. Il controllo dati dice 3 monete con giorni mancanti, tutti dal 1 settembre 2026 (fuori dal periodo di sviluppo).
- Il pannello ha almeno 20 monete nell'universo solo da meta' 2020: il giudizio comincia il 30 agosto 2021 e il 2021 ha 18 settimane. Il paragone con prove su 2021-2024 intero non e' diretto.
- Il costo medio per unita' di giro di B (0,047%) e' fra quello del paniere e quello di F5: nessuna sorpresa.

## Varianti non previste che proporrei (non eseguite)
Nessuna proposta con un perche' forte: il risultato di B e' piatto, uguale al paniere, e i controlli sono nel caso. (Se la sessione principale vuole il numero di A per completezza: non e' previsto, la regola lo ferma.)

## Domande aperte
1. Inizio del giudizio: le regole dicono «dal primo lunedi' possibile» se manca l'anno prima. Letto come 30 agosto 2021 (52 settimane dopo le prime 20 monete). Se si volevano le settimane in contanti dal 4 gennaio 2021, i numeri cambiano (ma B resta no: composto, Sharpe e percentile).
2. Banda 10/20 letta come F5 (le tenute restano se nelle prime 20, piu' le prime 10): 10-20 monete, media 12. Se si voleva sempre 10, i numeri cambiano.
3. «Il termine costante sul Bitcoin» letto sulla differenza (variante meno paniere); la lettura alternativa (sola variante) da' lo stesso esito (no).
4. Il cancello ferma la variante A (non tutta la prova): come nelle prove 212 e 213. Confermare.
5. Conto delle prove: la regola dice +2 (varianti A e B); A e' ferma ma e' stata costruita e registrata.

`python -m pytest tests/test_vault.py -q`: 4 passati.
