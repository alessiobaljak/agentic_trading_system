# Prova 116: l'indice dei mercati oscuri (DIX) e la gamma dei grandi operatori di opzioni (GEX) come luci per lo SPY, anche lungo-corto e con la quota dosata, regole scritte prima del calcolo, 20 dicembre 2026

## Perché
Fonti: SqueezeMetrics, «Short is Long» (2016) e «The Implied Order Book» (2017): il DIX è la quota di vendite allo scoperto negli scambi fuori borsa (mercati oscuri) pesata sulle azioni dell'S&P 500; quando è alta i compratori dietro quelle vendite sono grandi operatori che coprono, e i rendimenti dei mesi dopo sono più alti; la GEX stima la gamma netta dei grandi operatori di opzioni sull'S&P 500 (dollari di azioni da comprare o vendere per ogni 1% di mossa): sotto zero devono vendere quando scende e comprare quando sale, e il mercato diventa più nervoso. Studi seri sul meccanismo: Barbon e Buraschi, «Gamma Fragility» (lavoro dell'Università di San Gallo, versione 2020-2021: gamma negativa dei grandi operatori e mosse in giornata, più forti nei titoli poco liquidi; legata ai crolli lampo); Baltussen, Da, Lammers e Martens, «Hedging demand and market intraday momentum», *Journal of Financial Economics* 2021; Ni, Pearson, Poteshman e White, «Does Option Trading Have a Pervasive Impact on Underlying Stock Prices?», *Review of Financial Studies* 2021. Dichiarato: i lavori di SqueezeMetrics e di Baltussen e altri non sono stati letti per intero (titoli e cifre da riassunti e da ricerca web del 20 dicembre); una rassegna (BSIC) trova anche una relazione contraria fra gamma e volatilità giornaliera: l'effetto è discusso. Video: ricerca del 20 dicembre su youtube.com (per esempio «Backtesting SPX/SPY Options with DIX», https://www.youtube.com/watch?v=dGsAdXFUzIY, autore e data non letti): solo titoli, nessuna regola precisa; non contano come fonte.
**Chi paga dall'altra parte**: i grandi operatori di opzioni con gamma negativa sono costretti a vendere nei ribassi e comprare nei rialzi (coperture meccaniche, non scelte); chi tiene lo SPY in quei giorni paga il rischio che la loro copertura amplifica; con il DIX alto, chi vende allo scoperto per coprire clienti compra da chi ha fretta.
**Cercato nel registro** (parole «DIX», «GEX», «gamma», «mercati oscuri», «SqueezeMetrics», «opzioni», «dark»; prove 34, 36, 40-42, 50, 55, 58, 60, 62, 69, 96, 113): nessuna usa DIX né GEX. La 50 usa solo indici Cboe di strategie e VVIX, SKEW, VIX9D, COR3M e put/call; la 51 e la 62 le vendite allo scoperto della FINRA (non la quota nei mercati oscuri); la 96 e la 113 sono le luci di rischio vicine.
**Guadagna quando lo SPY scende?** V3 e V5 evitano o riducono le discese; V4 va corto SPY quando le due luci sono rosse insieme; tutte hanno anche un lato lungo e il beta verso SPY si scrive (nel 2022 le luci possono restare verdi: anno di rischio dichiarato).
Stima nostra, non misura: se regge, +4-6 punti l'anno oltre lo SPY con discesa massima dimezzata; probabilità 0,07 (le luci di rischio delle prove 96, 113 e 50 hanno battuto lo SPY nel 2016-2024 e non nel 2025-2026; DIX e GEX sono molto seguiti da tempo, l'effetto può essere già consumato); **guadagno atteso circa 0,35**.

## Dati e data di uscita
* `https://squeezemetrics.com/monitor/static/DIX.csv` (gratuito, risponde da questa macchina il 20 dicembre): colonne data, price (chiusura S&P 500), dix, gex; 3.933 righe dal 2011-05-02 al 2026-12-18, nessun campo vuoto, 250-253 righe l'anno (controllato il 20 dicembre solo sulle date e sui buchi, nessun valore guardato). Si scarica una volta e si salva con la data di scarico: **i valori sono quelli di oggi, non quelli del giorno** (SqueezeMetrics può aver corretto la serie: rischio dichiarato, non misurabile).
* **Ora di uscita non verificata**: il valore del giorno t esce dopo la chiusura di t. Per non guardare nel futuro il valore di t si usa per l'ordine **all'apertura di t+2** (un giorno pieno di margine). Accanto, senza giudicare: apertura di t+1.
* Controllo dei dati prima del calcolo: la colonna price contro la chiusura di ^GSPC di Yahoo (stessi giorni; differenza del rendimento sotto 0,05% sul 99% dei giorni, altrimenti si scrive); giorni mancanti contro il calendario della borsa.
* Prezzi: barre giornaliere di Alpaca aggiustate per i dividendi (SPY), apertura per gli ordini; 2016-2024 per il giudizio (2011-2015 solo per le finestre dei percentili); contanti `contanti_giornalieri`; tutto passa da `vault.taglia`; niente dal 2 gennaio 2025.

## Segnale
Soglie dai soli dati passati: per ogni giorno t, il percentile del valore di t dentro i 504 giorni di borsa **precedenti** (t escluso). D50 = DIX sopra il suo 50° percentile; D20 = DIX sotto il suo 20° percentile; G20 = GEX sotto il suo 20° percentile; dD = DIX di t meno la media del DIX degli ultimi 21 giorni (t incluso), maggiore di zero.
Posizione: il 100% del capitale in SPY (o la quota scritta) nei giorni «verdi», altrimenti contanti; il lato corto (V4) è SPY venduto allo scoperto con prestito 3% l'anno, margine come nel README (30% dei corti), conto mai sotto zero, chiusura forzata.

## Varianti (8, tutte e sole queste)
1. **DIX**: SPY se D50, contanti altrimenti.
2. **GEX**: SPY se non G20, contanti altrimenti.
3. **Due luci**: SPY sempre, tranne quando G20 e non D50 insieme (contanti).
4. **Lungo-corto**: come la 3; in più SPY corto al 100% quando G20 e D20 insieme (luci rosse piene); mai contanti negli altri giorni (lungo). **Chiarimento del 20 dicembre, prima di ogni calcolo (domanda della verifica in `AMBIGUITA.md`)**: tre casi, nell'ordine: (G20 e D20) = SPY corto al 100%; (G20, non D50, non D20) = contanti, come nella 3; tutti gli altri giorni = SPY lungo al 100%.
5. **Quota dosata**: SPY al 125% se non G20 e D50; al 50% se G20; al 100% altrimenti; prestito 3% sulla parte oltre il 100%.
6. **Voto delle tre luci**: quota SPY = (D50 + non G20 + dD) diviso 3 (0, 1/3, 2/3, 1).
7. **Controllo a caso**: stessa frazione di giorni «fuori» della V3, scelti a caso in blocchi della stessa lunghezza media (200 estrazioni, seme 116); la V3 deve stare sopra il 95° percentile.
8. **Controllo spostato**: V3 con il segnale ritardato di 20 giorni di borsa (deve valere circa quanto il caso).
Candidate: V1-V6 (N = 6; accanto N = 6 più le vicine 34, 36, 50, 55, 96 e 113, e N = tutte). V7 e V8 sono controlli.
Accanto, senza giudicare: giorni in posizione, cambi l'anno, correlazione e quota di giorni uguali con la luce della 96-V4 e della 113-V1, beta verso SPY, 2020 e 2022 a parte, 2016-2019 contro 2020-2024, DIX da solo contro GEX da solo per anno, apertura di t+1 invece di t+2, metà costi.

## Costi
Commissione 0 (README); scarto 0,02% per lato su SPY; tassa SEC sulle vendite 20,60 $ per milione; prestito 3% l'anno per i corti e per la quota oltre 100%. Un giro completo costa circa 0,04% più la tassa.

## Esame
`stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; giudizio 2016-2024; t robusto da 3; probabilità non fortuna con lo sconto per le prove almeno 0,80; **ogni anno positivo** oltre i contanti (un anno senza posizioni non è positivo: si scrive); batte lo SPY tenuto con probabilità almeno 0,80. Promozione: Sharpe oltre i contanti più alto dello SPY (0,73) nel 2016-2024 e nel 2025-2026 (0,46), rendimento positivo in entrambi; il 2025-2026 si apre una volta sola per chi passa (`stock/ricerca/vault.py`).
**Non passa** se: un anno non positivo; t robusto sotto 3; V3 sotto il 95° percentile del controllo a caso (V7) o V8 non molto più bassa; un anno del dato manca o ha giorni impossibili; discesa massima peggiore di quella dello SPY (−34%) per le V1-V3.

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima: dati rivisti dopo, ora di uscita ignota, effetto già noto al mercato), `varianti.csv` (8 righe, solo aggiunta), test: il percentile usa solo i 504 giorni prima di t; l'ordine è all'apertura di t+2; conti mai sotto zero e chiusura forzata su un caso costruito; nessun dato dal 2025; seme 116; il file è salvato con la data di scarico.
