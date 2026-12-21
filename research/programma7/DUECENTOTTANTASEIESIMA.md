# Prova 286 — DS: funding e tendenza in un solo punteggio, non uno come filtro dell'altro

Bozza di strategy-scout del 19 dicembre 2026 (giro delle 20:17), **scritta prima di ogni calcolo**: nessun rendimento, media o grafico guardato. La numera e la committa la sessione principale; la esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor se promettente.

## 1. Il perché
* **Studio**: Asness, Moskowitz e Pedersen, «Value and Momentum Everywhere», Journal of Finance 68, 2013: carry/valore e momento sono **correlati in negativo** e il punteggio che li somma a pari peso rende più dei due da soli. In G1 e F5 il funding è il carry e la tendenza dei 20 giorni è il momento.
* **Fatto visto** (prove 275 e 278): il filtro «tutto o niente» toglie monete e lascia lati con pochi nomi (regola dei 5); un punteggio usa la tendenza **anche per le monete con funding mite** e dà più peso a chi ha le due cose insieme.
* **Registro** (`--cerca tendenza`, `momento`, `rango`): 184/204 (tendenza da sola o a fianco di F5), 275-278 (filtro). Nessuna prova ordina le monete con un punteggio unico di funding e tendenza.
* **Stima**: +10% l'anno su F5 con filtro (circa 100 USDT su 1.000), probabilità 0,10; **atteso circa 10 USDT l'anno**.

## Strategia e motore
G1 e F5 **al 300%** con lo stop del conto vero, nel motore orario della prova 257 (`research/programma7/duecentocinquantasettesima.py`, punti 1-15 della sua sezione «Chiuso prima del calcolo»; per F5 `periodi_F5`, per G1 `periodi_G`), copiato nel file della prova. Senza il filtro deve ridare `risultati_duecentocinquantasettesima/base_G1.csv.gz` e `base_F5.csv.gz` (capitale finale entro lo 0,1%). Il filtro T1_s è quello della prova 275/278 (`duecentosettantacinquesima.py`, `duecentosettantottesima.py`), importato e non modificato; ogni tendenza si legge solo con le righe del pannello prima del giorno (o del lunedì) di decisione.

## 2. Il segnale (fissato)
Ogni giorno (G1) o lunedì (F5), tra le monete dell'universo della strategia: rango del funding (lo stesso segnale della strategia, in percentuale 0-1, alto = da vendere) e rango della tendenza `D = (C[i-1] − media20) / media20` diviso la volatilità a 30 giorni (in percentuale 0-1, alto = su). Punteggio **P = w · (1 − rango_funding) + (1 − w) · rango_D** (alto = da comprare); il lato venduto è il quinto più basso di P. `w = 0,5` o `w = 0,75`. Quota scelta (quinto con entrata al 20% e uscita al 40% come F5/G1), pesi, banda e stop come la strategia di base. Nessun altro `w`.
Varianti: {w 0,5; w 0,75} × {G1, F5} = **4**; scelta sul 2021 per strategia, prova sul 2022-2024.

## 3. Cancello 0 (lezione delle prove 189-196)
Quota di monete **sullo stesso lato** di G1 e di F5 (a caso circa 25%) e correlazione per rango fra P e il segnale del funding. Si ferma la variante se la quota sullo stesso lato è sopra 85% (è la strategia di base con un altro nome); si scrive la quota per ogni lato.

## Esame (come la 275/278)
Cinque punti sul 2022-2024 contro la stessa strategia senza il filtro, stesso motore e stessi costi: (1) rendimento composto più alto e in almeno 2 anni su 3; (2) Sharpe non più basso; (3) somma dei giorni in perdita più piccola; (4) discesa oraria non più profonda di oltre 3 punti; (5) `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` con **tutte le varianti nel conto** (famiglia «la tendenza del prezzo come filtro delle scelte del funding», quella della 275) e nessun anno negativo. Si scrive accanto, senza peso, il confronto con T1_s. Rapporto: rendimento l'anno, Sharpe, discesa, spese, stop, settimane migliori tolte. Costi: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC/ETH/SOL e 0,02% sulle altre, funding vero.

## Periodo di sviluppo e periodo chiuso
Solo fino al 31 dicembre 2024 (`research/VAULT.md`, `vault.pannello_sviluppo`). **Avviso**: il periodo chiuso è già stato aperto per T1_s di G1 (prova 275) e di F5 (prova 278) la finestra di 20 giorni è stata proposta guardando il 2022-2024; ogni prova di questa famiglia sul chiuso è quindi una **seconda apertura** della stessa idea: la decide il proprietario, non si fa in automatico. La scelta fra varianti, quando c'è, si fa sul 2021 e si prova sul 2022-2024.

## Consegna
`research/programma7/duecentottantaduesima.py`, `RISULTATI_DUECENTOTTANTADUESIMA.md`, `risultati_duecentottantaduesima/` e `research/trials/duecentottantaduesima.csv`. A schermo al massimo 20 righe. Il file di verifica di strategy-researcher chiude le ambiguità prima del calcolo.

## Conto delle prove
4 varianti nella famiglia della 275.

## Riga del registro proposta
`DS: un solo punteggio con il funding e la tendenza dei 20 giorni per scegliere le monete di G1 e F5 (Asness, Moskowitz e Pedersen JF 2013): w 0,5 e 0,75; 4 varianti; sviluppo fino al 31 dicembre 2024.`


## Numero e confronto in più (sessione principale, 21 dicembre 2026, 08:35 UTC, prima di ogni calcolo)
Il numero è 286 (la 282 della bozza è già usata). Dal 20-21 dicembre la strategia da battere è quella con il filtro della tendenza (T1_s, prove 275 e 278:
G1T e F5T nel paper): oltre al confronto scritto sopra contro la strategia senza filtro, ogni variante si scrive anche contro T1_s con lo stesso motore,
gli stessi costi e gli stessi anni (rendimento, Sharpe, discesa, anni positivi, esame). Il verdetto «promettente» resta quello dei cinque punti; il confronto
con T1_s si scrive accanto e decide se vale la pena portarla dal revisore.

## Chiuso prima del calcolo (sessione principale, 21 dicembre 2026, 09:05 UTC; verifica in `verifica_duecentottantaseiesima.md`)
Le undici scelte della verifica sono accettate tutte, prima di vedere qualunque rendimento (la verifica ha contato solo quote di monete).
1. I file si chiamano `duecentottantaseiesima.py`, `RISULTATI_DUECENTOTTANTASEIESIMA.md`, `risultati_duecentottantaseiesima/`, `research/trials/duecentottantaseiesima.csv`
   (il nome «duecentottantaduesima» della bozza è della prova 282 e non si tocca).
2. La volatilità a 30 giorni è `ottava.sigma_30` (dati fino al giorno prima, almeno 20 validi); D = (C[i−1] − media20) / media20 / sigma.
3. Con D mancante il rango della tendenza vale 0,5 e la moneta resta nell'universo (con w = 1 ridà esattamente la base: è il controllo di partenza).
4. Il rango del funding è `rank(pct=True)` del segnale con il segno della strategia.
5. Il portafoglio dal punteggio P: `pesi_e(P, U, sig, None)` della 275 (entrata nel 20% estremo, uscita al 40%, pesi a volatilità inversa), 300%, stop e costi del motore.
6. La regola dei 5 monete per lato non si applica (nessun filtro toglie monete); si scrive il numero medio di monete per lato.
7. Cancello 0: quota = monete del lato di P che sono sullo stesso lato della base / monete del lato di P, media sui giorni (G1) o sui lunedì (F5); la variante si
   ferma se un lato supera l'85%.
8. La scelta di w sul 2021: il composto 2021 più alto per strategia; a parità entro 0,1 punti, w = 0,5. Si calcolano comunque tutte e 4 le varianti.
9. I cinque punti come nella 278; la discesa oraria sul 2021-2024.
10. L'esame: le 4 serie («286 G1_w0.5», ecc.) in una sola chiamata di `asticella.esame`; accanto, senza peso, la chiamata con le 2 serie per strategia.
11. Il confronto con il filtro: `G1_T1_s` e `F5_T1_s` (la versione nel paper), ricalcolati con le funzioni importate e controllati contro i file salvati (1e-9).
