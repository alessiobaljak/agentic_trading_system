# Prova 80: le posizioni dei commerciali e dei fondi gestiti nei futures di oro, argento, petrolio, rame, euro e yen (CFTC, dati completi), fatte con i fondi quotati (regole scritte prima del calcolo, 16 dicembre 2026)

## Perché
Ogni martedì la CFTC conta le posizioni dei commerciali (chi produce o usa il bene e si copre) e dei fondi gestiti (speculatori) nei futures; il dato è pubblico, completo e non ha società uscite (nessun problema di sopravvissuti). Chi perde: i fondi gestiti quando la loro posizione è affollata (devono chiudere insieme) e chi vende ai commerciali a prezzo alto. Fonti: Kang, Rouwenhorst e Tang 2020, «A tale of two premiums: the role of hedgers and speculators in commodity futures markets», *Journal of Finance* 75(1); Hong e Yogo 2012, «What does futures market interest tell us about the macroeconomy and asset prices?», *Journal of Financial Economics* 105(3); libro di Larry Williams, *Trade Stocks and Commodities with the Insiders* (Wiley 2005: l'«indice COT») (da ricontrollare, non letti per intero). Forum: script TradingView «COT Hedger Positioning Extremes» (https://www.tradingview.com/script/bdK56MJA/: posizione dei commerciali in quota dell'interesse aperto, 156 settimane, soglie 80° e 20° percentile, trovato il 16/12/2026) e articolo freeCodeCamp «build a positioning based crude oil strategy in python» (finestra di 104 settimane). Video: «The "Dumb Money" Beat the Smart Money (4,889 Backtests)», YouTube, https://www.youtube.com/watch?v=WkHFi609MXc (trovato con la ricerca limitata a youtube.com il 16/12/2026; la pagina non si è lasciata leggere: autore, data e regole **non verificati**, vale solo come traccia; i guadagni dichiarati non contano).
**Cercato nel registro** (CFTC, Commitments, futures, oro, GLD, petrolio, valute, 49, 61, 73): la 49 usa solo i fondi con leva nei futures di S&P 500 e titoli di Stato (non passa); la 61 e la 73 usano la tendenza dei prezzi, non le posizioni. Nessuna prova usa i commerciali né le materie prime e le valute con questo dato. **Famiglia nuova: «posizioni nei futures delle materie prime» (vicine: 49, 61, 73).**
Stima nostra: 2-5 punti l'anno oltre i contanti se regge (6 mercati, 2-4 posizioni aperte per volta, tenuta media 8-12 settimane, guadagno atteso 2-3% a operazione contro un costo di circa 0,3%), probabilità 0,10; guadagno atteso circa 0,3. Per l'ordine: prima fra le tre.

## Dati (verificati il 16 dicembre 2026, UNA richiesta ciascuno, nessun rendimento)
* CFTC rapporto «disaggregated futures only»: `https://publicreporting.cftc.gov/resource/72hh-3qpy.json` (risposta 200; prima riga 13/6/2006; oro codice 088691 con `prod_merc_positions_long/short` e `m_money_positions_long_all` presenti). Campi: `prod_merc_positions_long/short` (commerciali), `m_money_positions_long_all/short_all` (fondi gestiti), `open_interest_all`.
* Mercati e fondi (decisi ora, senza leva; prime date Yahoo controllate): oro 088691 e GLD (dal 1/12/2004); argento 084691 e SLV (5/2006); petrolio WTI 067651 e USO (5/2006); euro 099741 e FXE (1/2006); yen 097741 e FXY (3/2007); rame 085692 e CPER (dal 12/2011). I **codici si controllano nello scarico con il nome del mercato**; un nome che non torna ferma la prova (non si sostituisce). Prezzi Yahoo («Mozilla/5.0»), rendimenti aggiustati; contanti `DTB3`.
* **Limiti scritti**: USO e CPER non seguono il prezzo a pronti (riporto dei contratti); FXE e FXY pagano l'interesse con i dividendi (rendimento aggiustato); le cifre della CFTC possono essere corrette dopo (si usa il valore di oggi). Settimane senza pubblicazione regolare (chiusure del governo 1-16/10/2013 e 22/12/2018-25/1/2019): si tiene l'ultima posizione nota e si contano.

## Segnale e tempi
La posizione del martedì `X` è nota il venerdì `X+3` alle 15:30 (New York): **ordine all'apertura del primo giorno di borsa dopo il venerdì** (lunedì, o dopo se festivo). Per ogni mercato e ogni settimana nota: `C` = (commerciali lunghi − corti) / interesse aperto; `F` = (fondi gestiti lunghi − corti) / interesse aperto; **indice** = rango percentile (0-100) del valore sulle ultime 156 settimane **già note** (almeno 104). Il giudizio parte dal 2016; i dati dal 2006 servono per le finestre.
Capitale: ogni mercato ha una quota di 1/6 (un sesto) del capitale quando ha una posizione, il resto in contanti a `DTB3`; il rame solo da quando ha il fondo e 104 settimane.

## Costi
Commissione 0,05% per lato e scarto 0,02% (0,01% su GLD e FXE); tassa SEC sulle vendite; prestito del corto 2% l'anno (accanto, senza giudicare, 0% e 5%); si paga quando la posizione cambia, non ogni settimana.

## Varianti (6, tutte e sole queste)
1. **Commerciali contro la folla**: lungo se l'indice di `C` ≥ 80, corto se ≤ 20; si esce quando l'indice rientra fra 40 e 60 (isteresi, regola del forum).
2. Come la 1 **solo lunghi** (il lato dei commerciali che comprano).
3. **Fondi gestiti affollati**: corto se l'indice di `F` ≥ 90, lungo se ≤ 10, uscita fra 40 e 60 (Kang e altri: pressione di chi si copre).
4. **Accordo dei due**: punteggio = (indice di `C` + (100 − indice di `F`)) / 2; lungo se ≥ 75, corto se ≤ 25, uscita fra 40 e 60.
5. Come la 1 con finestra di **260 settimane** e soglie 90 e 10 (estremi più rari).
6. **Placebo**: come la 1 con l'indice **sfasato di 52 settimane** (si usa la posizione di un anno prima): se anche lui regge, è la media del periodo.
Perché 6: base (1), solo lunghi (2), l'altro lato della posizione (3), i due insieme (4), estremi e memoria diversi (5), placebo (6). Nessuna soglia decisa dopo.

## L'esame (2016-2024, oltre i contanti, contro il paniere dei 6 fondi tenuti sempre a pesi uguali)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**: Sharpe oltre i contanti, t robusto da 3, probabilità con sconto **N = 9** (6 varianti + le famiglie vicine 49, 61 e 73, una ciascuna; accanto, senza giudicare, N = 6 e N = tutte le varianti registrate fino alla 79) almeno 0,80; **ogni anno solare positivo** (regola comune; letture più larghe solo accanto); batte il **placebo (6)** e il **paniere sempre lungo** con probabilità almeno 0,80.
Accanto, senza giudicare: 2018, 2020, 2021, 2022 per mese; operazioni per anno e per mercato; **rendimento lordo medio per operazione diviso per costo medio**; tenuta media; risultato per mercato (quanti dei 6 sono positivi); colonna 2009-2015; sensibilità con 104 e 208 settimane (non giudicata); prestito 0% e 5%.
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`scarica.py` (CFTC, Yahoo, DTB3; controllo dei nomi dei mercati), `prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test: ordine all'apertura dopo il venerdì; finestra senza settimane non note; placebo sfasato di 52 settimane; isteresi 40-60; quota 1/6; prestito solo sul corto; settimane senza pubblicazione.

## Correzione della sessione principale (16 dicembre 2026, prima di ogni rendimento)
La verifica ha trovato che euro (099741) e yen (097741) non sono nel rapporto CFTC per categoria (stanno nel rapporto finanziario, senza
commerciali né fondi gestiti). Decisione (lettura A): la prova si fa con **4 mercati**, oro, argento, petrolio e rame, quota 1/4 ciascuno,
paniere dei 4 fondi (GLD, SLV, USO, CPER) come confronto; tutto il resto invariato. Euro e yen non si sostituiscono. Il controllo a caso
è il placebo sfasato di 52 settimane (variante 6). Sconto ufficiale N = 9, gli altri conteggi solo accanto. Il registro va in
`risultati/varianti.csv`.
