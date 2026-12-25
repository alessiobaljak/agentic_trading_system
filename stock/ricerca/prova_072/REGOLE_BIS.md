# Prova 72 bis: gli scorpori al posto di una parte dello SPY, senza debito
Regole scritte il 25/12/2026 dalla sessione, prima di ogni rendimento. La 72 era ferma per mancanza dei simboli: **nessun rendimento è mai stato calcolato**. La 44 (stessa idea) era «non misurabile» con 44 scorpori.

## Cosa cambia
1. **Il simbolo** viene dai moduli 3/4/5 degli amministratori della società nuova, che lo scrivono loro (`prova_151/dati/form345`).
2. **L'elenco** viene dai depositi di tutte le società, anche uscite dalla borsa: `dati/depositi_sec/depositi.parquet` e `societa.parquet` (`ricerca/scarica_depositi.py`, fino al 31/12/2024).
3. Niente vendita allo scoperto: gli scorpori **prendono il posto** di una parte dello SPY. Così il confronto è diretto e non c'è debito.

## Perché può rendere
Chi riceve azioni che non ha scelto le vende senza guardare il prezzo; nessuno segue la società appena nata (Cusatis, Miles e Woolridge 1993, *Journal of Financial Economics* 33; McConnell e Ovtchinnikov 2004, *Financial Analysts Journal* 60). Contro: il guadagno degli studi è più debole dopo il 2000, e dal 2016 le società piccole hanno reso meno dello SPY.

## Lo scorporo
Società con un `10-12B` (o `10-12B/A`) depositato fra 1/7/2015 e 31/12/2023 e **nessun** `S-1`, `424B1` o `424B4` depositato prima del giorno 1.
**Simbolo**: quello del primo modulo 3/4/5 della società depositato dal primo `10-12B` fino a 30 giorni di calendario dopo il giorno 1 (`moduli()` in `prova_184/scarica.py`).
**Giorno 1**: prima barra Alpaca con volume sopra zero di quel simbolo; deve cadere fra 10 giorni prima e 120 giorni dopo l'ultimo `10-12B` o `10-12B/A`. Il simbolo non deve avere barre prima. Gli altri controlli sui simboli riusati sono quelli della 72, invariati (nessun vuoto oltre 20 sedute fra il giorno 1 e il 21; nessuna barra oltre 30 giorni dopo il `25-NSE`).
**Copertura, contata prima dei rendimenti**: denominatore = società con `10-12B` che hanno poi depositato almeno un `10-K` o un `10-Q` (le altre non sono mai nate). Se quelle con simbolo e giorno 1 validi sono meno del 60%, o meno di 100 nel 2016-2023, ci si ferma: «non misurabile». Gli scartati si elencano con il motivo.

## La regola
Decisione alla chiusura del giorno 21, **ordine all'apertura del giorno 22**; uscita alla chiusura del giorno 21+252, o all'ultimo giorno con prezzo se esce prima.
Filtri noti al giorno 21: valore scambiato mediano dei giorni 1-21 almeno 2 milioni di $; chiusura non aggiustata almeno 3 $.
**Il conto**: ogni scorporo pesa `min(5%, 100%/n)` del conto, con `n` scorpori aperti; tutto il resto è SPY. Si ribilancia solo quando uno scorporo entra o esce. Mai debito, mai vendite allo scoperto.
Spese: 0,05% per lato sugli scorpori (accanto 0,15%), 0,01% sullo SPY, tassa SEC sulle vendite.

## Versioni: 4
* **V0 fissata**: come sopra.
* V1: uscita dopo 126 sedute.
* V2: decisione al giorno 63 invece che 21.
* V3: peso `min(2,5%, 50%/n)`: al massimo metà del conto negli scorpori.

## Esame e lettura, scritti prima
Sviluppo 4/1/2016 - 31/12/2024. Si riporta l'esame intero con `esame(x, confronto=SPY, contanti=contanti, sharpe_versioni=[le quattro], n_versioni=4)` (`prova_001/esame.py`); accanto, senza giudicare, 12 versioni (le 8 della 44, mai misurate).
La **V0** passa solo se valgono tutte:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con una discesa peggiore non superiore;
2. differenza positiva in almeno 6 anni su 9, e ancora positiva togliendo l'anno migliore e i 3 scorpori migliori;
3. t robusto della differenza giornaliera almeno 2;
4. probabilità di battere lo SPY, con lo sconto, almeno 0,80.
V1, V2 e V3 si riportano e non sostituiscono la V0.
**Rimescolati**: ogni scorporo si sostituisce con un titolo a caso dello stesso decimo di valore scambiato (mediana delle 21 sedute prima dell'ordine), stessa entrata e stessa uscita, 20 volte. L'universo sono i titoli con barre in casa in quel giorno, anche usciti dopo. Si conta quante volte passano le condizioni 1-4 e dove sta la V0 vera. Vale solo se passano al massimo 1 volta su 20. Si eseguono **comunque**: dicono se il risultato viene dagli scorpori o dalla misura delle società.

## Da riportare comunque
Scorpori trovati, con simbolo, validi, comprati, per anno; aperti in media; guadagno medio e mediano per scorporo meno lo SPY degli stessi giorni; peso dei 3 migliori; quanti sono usciti dalla borsa durante la tenuta.

## Periodo chiuso
Una volta sola, dopo il PASS scritto di backtest-auditor, per la V0 senza cambiamenti; scorpori con giorno 1 dal 1/1/2024 in poi. Per questa idea il 2025-2026 non è mai stato letto.

## Stima
+1,5 punti l'anno sopra lo SPY, probabilità 0,10. È una stima, non una misura.
