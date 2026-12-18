# Prova 261 (GB): Bitcoin ed Ether in acquisto quando i grandi conti sono più long della folla (rialzi)

Regole di strategy-scout, 18 dicembre 2026 (giro delle 20:17), **scritte prima di ogni calcolo**. Richiesta del proprietario del 12 dicembre: una strategia che guadagni quando il mercato sale.

## Il perché
* **Ragionamento (chi perde dall'altra parte)**: Binance pubblica due rapporti long/short: `sum_toptrader_long_short_ratio` (il 20% dei conti con più margine, **pesato per la
  dimensione delle posizioni**) e `count_long_short_ratio` (tutti i conti, uno ciascuno, quindi dominato dai piccoli). Quando i grandi sono più long della folla il rialzo è
  sostenuto da chi ha capitale; quando la folla è molto più long dei grandi, i piccoli sono la liquidità in uscita. Il dato è lo stesso tipo di quello che l'idea BY del mattino
  (Bitcoin ed Ether con i conti Bybit) aspettava da Bybit, che qui c'è gratis per Binance.
* **Non è già provata**: stesso controllo di FB (`metrics`, `toptrader`): mai usato come segnale di tempo su Bitcoin ed Ether; le prove 184, 204, 205, 207 sono tendenze sul prezzo.
* **Dubbio dichiarato**: colonne spesso vuote (visto il 18 dicembre: BTC gennaio 2022 vuote). Cancello 0 sotto.
* **Stima onesta (1.000 USDT l'anno)**: se riesce, +4 punti l'anno accanto a F5 (la guadagna nei rialzi); probabilità 0,10; atteso circa 4 USDT.

## Periodo
Sviluppo dal primo giorno con dati validi al 31 dicembre 2024; periodo chiuso dal 2025 (`research/VAULT.md`).

## Dati
`data.binance.vision/data/futures/um/daily/metrics/BTCUSDT` e `ETHUSDT`, un file al giorno (circa 1.100 per moneta), colonne `sum_toptrader_long_short_ratio` (T) e
`count_long_short_ratio` (C). Valore del giorno = mediana dei valori non vuoti delle 24 ore (almeno 100 su 288). Prezzi e funding veri dal pannello giornaliero.

## Cancello 0
Giorni con T e C validi per moneta, per anno; il periodo parte dal primo giorno con almeno 60 giorni di fila validi. **Se i giorni validi sono meno di 2 anni interi → si ferma.**
Si dice anche la correlazione fra z(T) e z(C) (se sopra 0,9 non c'è «grandi contro folla»: si ferma).

## Il segnale (fissato, due varianti)
Per ogni moneta e giorno d (dati fino alle 24:00 di d−1): z90(X) = (log X di ieri − media a 90 giorni di log X) / deviazione a 90 giorni.
* **A**: in acquisto se z90(T) − z90(C) > 0 (grandi più long della folla rispetto alla storia); altrimenti fuori.
* **B**: in acquisto se z90(T) > 0 **e** z90(C) < 0,5.
Mai in vendita. Esecuzione: il segnale del giorno d si legge a mezzanotte e si compra all'apertura di d (ordine a mercato 0,05%), si tiene finché il segnale resta; peso: 50% del conto su
ciascuna delle due monete in posizione (massimo 100% di esposizione, leva 1), funding vero pagato, scarto 0,01%. Il resto in contanti a zero.

## Esame
Sharpe corretto da 0,80 (`asticella.esame`, in vigore), ogni anno del periodo positivo, t da 3, t robusto, settimane efficaci. Riferimenti: Bitcoin ed Ether tenuti sempre (50/50), e la
stessa regola con segnale mescolato (stesso numero di giorni in posizione, a caso, 1.000 mescolamenti). **In più, il vincolo del proprietario**: correlazione con F5 sugli stessi giorni,
**e rendimento nei giorni in cui F5 perde** (devono essere positivi in media). Si dice quanta parte dei giorni in posizione cade nei mesi di rialzo del Bitcoin.

## Conto
Famiglia nuova («grandi contro folla»), 2 varianti.

## Consegna
`research/programma7/<nome>.py`, `RISULTATI_<nome>.md`, `research/trials/<nome>.csv`; a schermo al massimo 20 righe; niente dati dopo il 31 dicembre 2024.

## Nota della sessione principale (18 dicembre 2026)
Regole di strategy-scout (giro delle 20:17), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_grandi_contro_folla_btc_eth_2026-12-18.md`). Solo il periodo di sviluppo (`research/VAULT.md`). F5 di confronto: dal suo motore sugli stessi giorni, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai `programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44). I file dei rapporti di metrics già scaricati per la prova 185 (`research/data/p7oi/`) si riusano se servono, senza leggere la cartella del periodo chiuso.
