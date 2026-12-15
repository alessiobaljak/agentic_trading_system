# Prova 71: i fondi chiusi quotati venduti a sconto insolito sul loro valore, coperti con SPY e obbligazioni (regole scritte prima del calcolo, 15 dicembre 2026)

## Perché
Un fondo chiuso non si rimborsa: il prezzo in borsa può stare sotto il valore del suo portafoglio (il «NAV»). Lo sconto cambia con l'umore, con le vendite fiscali di dicembre e con i fondi a leva che vendono nei crolli (marzo 2020).
**Chi perde: chi vende per fretta o per vincolo**, a sconti oltre il suo livello abituale; chi guadagna: chi compra il fondo e vende contro il portafoglio (copertura), e incassa il rientro dello sconto più i pagamenti del fondo. Il rientro viene da riacquisti, offerte, attivisti e fusioni in fondi aperti.
Fonti (da ricontrollare, non lette per intero): Lee, Shleifer e Thaler 1991, «Investor sentiment and the closed-end fund puzzle», *Journal of Finance* 46; Pontiff 1995, «Closed-end fund premia and returns», *Journal of Financial Economics* 37; Pontiff 1996, «Costly arbitrage: evidence from closed-end funds», *Quarterly Journal of Economics* 111; Bradley, Brav, Goldstein e Jiang 2010, «Activist arbitrage: a study of open-ending attempts of closed-end funds», *Journal of Financial Economics* 95.
**Cercato nel registro** (fondo chiuso, closed-end, NAV, sconto, Lee, Pontiff): nessuna prova; la 64 e la 65 usano fondi quotati aperti (ETF), la 42 il credito. **Dato mai usato nella ricerca.** Famiglia nuova: **fondi chiusi a sconto**.
**Guadagna anche quando la borsa scende?** Sì per costruzione: lungo il fondo, corto la copertura del suo portafoglio; il guadagno è la variazione dello sconto. **2020**: lo sconto si allarga a marzo (rischio) e si richiude ad aprile-maggio (guadagno); **2022**: i tassi alzano gli sconti dei fondi su obbligazioni (rischio, da misurare); **2018**: dicembre. Rotazione bassa (tenuta 2-6 mesi), guadagno per operazione stimato 3-6% (sconto che rientra da −2 a 0 deviazioni più pagamenti).
Stima nostra: 6-10 punti l'anno sul conto sopra i contanti se regge, probabilità 0,2; guadagno atteso circa 1,6 (non è una misura).

## Dato (verificato il 15 dicembre 2026, una richiesta per fondo, nessun rendimento calcolato)
1. **Elenco dei candidati**: `dati/p64_elenco.csv` (Alpaca, attivi e usciti), borse NYSE, NASDAQ e AMEX, nome con «Fund», «Trust», «Income», «Portfolio» o «Strategic» (circa 1.800 simboli, 1.553 attivi e 204 usciti con «Fund» o «Trust»).
2. **Un fondo chiuso ha un NAV quotato**: Yahoo (`https://query1.finance.yahoo.com/v8/finance/chart/<simbolo>?period1=1420070400&period2=1735603200&interval=1d`, intestazione «Mozilla/5.0», al massimo 1 richiesta al secondo). Il simbolo del NAV è **`X` + simbolo + `X`** (verificato: XADEX = Adams Diversified Equity Fund, XPDIX = PIMCO Dynamic Income Fund, XGDVX = Gabelli Dividend and Income Trust, 2.263 giorni dal 2016). **Un candidato è un fondo chiuso se la serie del NAV esiste con almeno 500 giorni**; gli altri (fondi aperti, ETF) sono scartati e contati.
3. **Prezzo del fondo**: Yahoo, stesso simbolo (aperto, massimo, minimo, chiusura, chiusura aggiustata, volume). Il NAV usa chiusura e chiusura aggiustata. Lo **sconto del giorno** = `Chiusura(prezzo) / Chiusura(NAV) − 1` (chiusure non aggiustate, stesso giorno). Un NAV con data in ritardo si controlla **una volta per tutti i fondi** (non per fondo): correlazione mediana fra rendimento del NAV e rendimento del prezzo ai ritardi −1, 0, +1; se il massimo non è 0 per la mediana, tutti i NAV si spostano di un giorno e si scrive. Sconto fuori da [−60%, +60%] in un giorno = valore mancante; un fondo con più di 5% di giorni mancanti è scartato.
4. **Coperture**: SPY (`dati/SPY.csv`) e AGG (obbligazioni, Yahoo); contanti `DTB3`, tasso di prestito `DFF`.
**Limiti scritti, importanti**: (a) **sopravvissuti**: Yahoo non tiene il NAV dei fondi chiusi poi liquidati o fusi; si scrive quanti dei 204 usciti hanno il NAV (probabilmente pochi); i fondi che si liquidano a NAV chiudono lo sconto a loro favore: **il risultato è un limite superiore**; (b) niente denaro-lettera storico da Yahoo: costi stimati sotto, con prova di sensibilità; (c) i pagamenti dei fondi (ex-dividendo) sono dentro la chiusura aggiustata; lo sconto non si sposta perché prezzo e NAV scendono insieme; (d) il NAV è calcolato a fine giornata: nessun uso di dati dopo la decisione (sotto).

## Segnale (solo dati fino alla chiusura di `t`; ordine all'apertura di `t+1`)
- Universo del giorno: fondi con almeno 252 giorni di sconto, prezzo ≥ 5 $, valore scambiato mediano degli ultimi 60 giorni ≥ 1 milione di dollari.
- **Valore z** del fondo: `z = (sconto_t − media dello sconto nei 252 giorni fino a t) / deviazione standard degli stessi 252 giorni`.
- **Entrata**: `z ≤ Z` (secondo la variante) e sconto ≤ 0 (e, dove scritto, sconto ≤ −8%). **Uscita**: all'apertura dopo il primo giorno con `z ≥ Zu`, oppure alla chiusura del giorno `H`. Mai due posizioni sullo stesso fondo.
- **Peso**: 5% del capitale per fondo, al massimo 20 fondi insieme (oltre si saltano i più recenti); se i candidati del giorno sono troppi si prendono quelli con `z` più basso.
- **Copertura** (le varianti con copertura): per ogni fondo, beta verso SPY e AGG con una regressione dei rendimenti **del NAV** (non del prezzo) sugli ultimi 252 giorni fino a `t`, beta limitati a [−0,5; 1,5]; si vende, in valore, `beta_SPY × peso` di SPY e `beta_AGG × peso` di AGG, ricalcolati ogni lunedì. Per un fondo chiuso con portafoglio non coperto bene (alta deviazione del residuo) il residuo resta: è il rischio, si misura.

## Varianti (6, tutte e sole queste)
1. Base: `Z` = −2, `Zu` = 0, `H` = 126, coperta.
2. Come la 1 **senza copertura** (solo lungo): separa lo sconto dal mercato.
3. Come la 1 con `Z` = −1,5 (più operazioni).
4. Sconto assoluto: sconto ≤ −8% e `Z` = −1, `Zu` = 0, `H` = 126, coperta.
5. Tenuta corta: `Z` = −2, `Zu` = −0,5, `H` = 63, coperta.
6. **Controllo «tenere lo stesso titolo»**: tutti i fondi dell'universo, peso uguale, tenuti sempre, copertura uguale alla 1, ribilanciati a fine mese (il fondo medio coperto, senza segnale).
Perché 6: base (1), mercato contro sconto (2), soglia (3), sconto assoluto (4), tenuta corta (5), controllo senza segnale (6). Nessuna soglia decisa dopo il calcolo.

## Costi
Commissione 0,05% per lato; **scarto 0,10% per lato sui fondi chiusi** (i meno scambiati hanno denaro-lettera di 10-30 punti base; sopra la stima 0,02% delle prove con titoli grandi), accanto, senza giudicare, 0,05% e 0,20%; copertura: 0,02% per lato su SPY e AGG; prestito della copertura 0,3% l'anno (titoli liquidi); SEC 20,60 $ per milione venduto. Prima del 2018 nessuna tassa sugli acquisti.

## L'esame (2016-2024, oltre i contanti)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**: Sharpe oltre i contanti, t robusto da 3, probabilità almeno 0,80 con sconto **N = 8** (6 varianti + le famiglie vicine 64 e 65, una ciascuna); accanto, senza giudicare, N = 6 e N = 75. Ogni anno solare positivo (conto oltre i contanti). **Confronti, tutti con probabilità almeno 0,80**: (1) la variante 6 (tenere i fondi coperti senza segnale) — per le varianti coperte è «la copertura tenuta» più il fondo tenuto; (2) lo SPY tenuto oltre i contanti; (3) per la variante 2 (solo lungo) il paniere dei fondi tenuto, non coperto.
Accanto, senza giudicare: **scomposizione del guadagno** in variazione dello sconto, NAV meno copertura (con i pagamenti) e costi; operazioni per anno e per fondo; guadagno medio per operazione e tenuta media; **marzo 2020** (20/2-31/3 e aprile-giugno) e **2022 per mese** per tutte e 6; **2018**; quota di fondi per tipo (con NAV vicino a SPY o AGG per correlazione); correlazione con lo SPY; risultato con gli scarti raddoppiati; quanti dei 204 usciti hanno il NAV (limite del campione).
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`scarica.py` (elenco, serie NAV e prezzo di Yahoo; riprende; 1 richiesta al secondo), `prova.py`, `RISULTATI.md` (max 25 righe, «sopravvissuti: limite superiore» in prima riga), `varianti.csv` (6 righe), `risultati/fondi.csv` (simbolo, NAV, giorni, sconto medio, esito del controllo, motivo di scarto), `risultati/operazioni.csv`, test (decisione a `t` e ordine all'apertura di `t+1`; `z` e beta calcolati senza il giorno `t+1`; sconto con chiusure dello stesso giorno; uscita a `H`; al massimo 20 fondi e 5%; spostamento del NAV scelto una volta per tutti; copertura che porta il rendimento del fondo-modello a quello del NAV meno la copertura).
