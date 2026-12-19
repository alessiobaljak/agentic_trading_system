# Prova 284 (numero provvisorio) — CB: il prezzo contro il costo medio di chi ha comprato (media pesata sul volume) come filtro del funding

Bozza di strategy-scout del 19 dicembre 2026 (giro delle 20:17), **scritta prima di ogni calcolo**: nessun rendimento, media o grafico guardato. La numera e la committa la sessione principale; la esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor se promettente.

## 1. Il perché
* **Studi**: Grinblatt e Han, «Prospect theory, mental accounting, and momentum», Journal of Financial Economics 78, 2005 (il prezzo di riferimento, cioè il costo medio di chi ha comprato, spiega il momento); Frazzini, «The disposition effect and underreaction to news», Journal of Finance 61, 2006. Numeri non verificati sui testi: sono azioni su dati vecchi.
* **Ragionamento**: chi compra con il funding alto (la folla dei long che paga) ha un costo medio dove ha scambiato di più. Se il prezzo è sotto quel costo la folla è in perdita e vende al ritorno (o è liquidata); se è sopra tiene. Il filtro della media semplice non pesa il volume: la media pesata sul volume (VWAP) dice **dove si è scambiato davvero**.
* **Registro** (`--cerca VWAP`, `costo medio`, `overhang`): VWAP compare solo nello scalping a 1-5 minuti (54, 108); nessuna prova usa il costo medio a giorni. Rischio alto: sarà quasi uguale a T1 (cancello 0).
* **Stima**: +5% l'anno su F5 con filtro (circa 50 USDT), probabilità 0,05-0,10; **atteso circa 4 USDT l'anno**.

## Strategia e motore
G1 e F5 **al 300%** con lo stop del conto vero, nel motore orario della prova 257 (`research/programma7/duecentocinquantasettesima.py`, punti 1-15 della sua sezione «Chiuso prima del calcolo»; per F5 `periodi_F5`, per G1 `periodi_G`), copiato nel file della prova. Senza il filtro deve ridare `risultati_duecentocinquantasettesima/base_G1.csv.gz` e `base_F5.csv.gz` (capitale finale entro lo 0,1%). Il filtro T1_s è quello della prova 275/278 (`duecentosettantacinquesima.py`, `duecentosettantottesima.py`), importato e non modificato; ogni tendenza si legge solo con le righe del pannello prima del giorno (o del lunedì) di decisione.

## 2. Il segnale (fissato)
`V_N[i] = somma(quote_volume[i-N..i-1]) / somma(volume_in_moneta[i-N..i-1])`; se il pannello non ha il volume in moneta, `somma(quote_volume) / somma(quote_volume/close)` (media armonica pesata, scritto nel rapporto). Stato: «su» se `C[i-1] > V_N[i]`, «giù» altrimenti. Modo «sempre» con la regola dei 5, come T1_s.
Varianti: N ∈ {20, 50} × {G1, F5} = **4**, nessuna scelta (N 20 è la finestra di T1; 50 è la sola altra).

## 3. Cancello 0
Quota di giorni-moneta con lo stato uguale a T1_s: **se sopra 0,92 per N = 20** si scrive che è T1_s con un altro nome e la variante non si calcola (non porta informazione nuova); solo N = 50 si misura.

## Esame (come la 275/278)
Cinque punti sul 2022-2024 contro la stessa strategia senza il filtro, stesso motore e stessi costi: (1) rendimento composto più alto e in almeno 2 anni su 3; (2) Sharpe non più basso; (3) somma dei giorni in perdita più piccola; (4) discesa oraria non più profonda di oltre 3 punti; (5) `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` con **tutte le varianti nel conto** (famiglia «la tendenza del prezzo come filtro delle scelte del funding», quella della 275) e nessun anno negativo. Si scrive accanto, senza peso, il confronto con T1_s. Rapporto: rendimento l'anno, Sharpe, discesa, spese, stop, settimane migliori tolte. Costi: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC/ETH/SOL e 0,02% sulle altre, funding vero.

## Periodo di sviluppo e periodo chiuso
Solo fino al 31 dicembre 2024 (`research/VAULT.md`, `vault.pannello_sviluppo`). **Avviso**: il periodo chiuso è già stato aperto per T1_s di G1 (prova 275) e di F5 (prova 278) la finestra di 20 giorni è stata proposta guardando il 2022-2024; ogni prova di questa famiglia sul chiuso è quindi una **seconda apertura** della stessa idea: la decide il proprietario, non si fa in automatico. La scelta fra varianti, quando c'è, si fa sul 2021 e si prova sul 2022-2024.

## Consegna
`research/programma7/duecentottantaquattresima.py`, `RISULTATI_DUECENTOTTANTAQUATTRESIMA.md`, `risultati_duecentottantaquattresima/` e `research/trials/duecentottantaquattresima.csv`. A schermo al massimo 20 righe. Il file di verifica di strategy-researcher chiude le ambiguità prima del calcolo.

## Conto delle prove
Fino a 4 varianti nella famiglia della 275.

## Riga del registro proposta
`CB: la tendenza misurata dal prezzo contro il costo medio dei compratori (media pesata sul volume a 20 e 50 giorni; Grinblatt e Han JFE 2005, Frazzini JF 2006) come filtro del funding di G1 e F5; 4 varianti; sviluppo fino al 31 dicembre 2024.`
