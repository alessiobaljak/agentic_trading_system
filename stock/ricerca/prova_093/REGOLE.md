# Prova 93: l'arbitraggio statistico sui residui (Avellaneda e Lee) (regole scritte prima del calcolo, 17 dicembre 2026)

## Perché
Fonte: libreria del proprietario (non nel repository), LIB-0250 «Statistical Arbitrage in the U.S. Equities Market» (Avellaneda e Lee, Quantitative Finance 2010), LIB-0234 (Krauss 2017, rassegna), LIB-0222 (Isichenko 2021, libro). Idea: il rendimento di ogni azione si divide in una parte dovuta a pochi fattori comuni (i primi componenti principali dei rendimenti di 500 azioni, oppure l'ETF di settore) e un residuo; il residuo cumulato ritorna verso lo zero. Si compra il residuo molto basso, si vende il molto alto, in pari. Chi perde: chi spinge un'azione lontano dal suo gruppo con un ordine grande e urgente (chi fornisce liquidità incassa). Dichiarato dagli autori: Sharpe lordo circa 1,4 (ETF) e 0,9 (componenti) dal 1997 al 2007, in calo dopo il 2003.
**Cercato nel registro** («Avellaneda», «residuo», «componenti principali», «PCA»: nessuna riga tranne la 33): la 33 fa le **coppie** (distanza e cointegrazione, 20 varianti, nessuna con Sharpe netto positivo, migliore −0,22); la 4 e la 10 il rimbalzo grezzo della settimana; la 91 usa il residuo contro lo SPY solo per scegliere i colleghi. **Nessuna prova toglie i fattori comuni (componenti o ETF) e compra il residuo dal punteggio di scostamento.** Famiglia nuova: «arbitraggio sui residui» (vicine: 4, 33, 18).
Probabilità bassa: i costi (turnover alto) sono il nemico, come nella 33 e nella 4. Stima nostra, non misura: 5-10 punti l'anno in pari se il lordo regge, probabilità 0,05; **guadagno atteso circa 0,4**.

## Dati (già in casa)
`giornalieri_universo(500)` e `universo_mensile(500)` (aggiustati 2016-2024, con volume); ETF di settore SPDR (XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, XLRE, XLC dove esistono) da Yahoo giornaliero (`dati_comuni.giornalieri_yahoo`), solo fino al 31/12/2024; `dati/SPY.csv`; contanti. Si giudica 2017-2024 (il 2016 serve per le finestre di 252 giorni; scritto).

## Segnale (ogni giorno, dati fino alla chiusura di t)
Per ogni azione dell'universo del mese con tutti i 252 giorni prima:
* **Componenti (varianti 1, 3, 4, 5)**: matrice di correlazione dei rendimenti giornalieri standardizzati di 252 giorni delle azioni dell'universo; i primi 15 autovettori (numero fisso, scritto ora); residuo = rendimento − combinazione dei 15 fattori (pesi da regressione sui 60 giorni prima).
* **ETF (variante 2)**: residuo = rendimento − beta × ETF del settore, dove l'ETF è quello con la correlazione più alta sui 252 giorni prima (nessun legame con il codice SIC), beta sui 60 giorni prima.
* **Punteggio**: X(t) = somma dei residui degli ultimi 60 giorni; si adatta X(t+1) = a + b·X(t) + errore e si calcola `s = (X − media) / σ_eq` come nell'articolo (processo che si smorza); l'azione entra solo se b < 0,9672 (tempo di ritorno sotto 15 giorni). Punteggio al netto della media di tutte le azioni (neutralità).
* **Regole** (numeri dell'articolo, non cambiano): entra **lungo** se `s < −1,25`, **corto** se `s > +1,25`; esce dal lungo se `s > −0,50`, dal corto se `s < +0,75`.
* Ordini all'**apertura del giorno t+1**. Peso per posizione 1% del capitale, al massimo 100 posizioni per lato (se i segnali sono di più si tengono i più estremi), 100% lungo e 100% corto al massimo; copertura: il beta residuo verso lo SPY si porta a zero con una gamba in SPY (quota fra −0,3 e +0,3 del capitale).

## Costi
Come la 91: 0,01% per lato a mercato all'apertura + 0,02% di scarto + tassa SEC; prestito del corto 2% l'anno (accanto 0%/3%); si paga quando la posizione cambia.

## Varianti (6, tutte e sole queste)
1. **Componenti**, soglie dell'articolo (1,25 / 0,50 / 0,75).
2. **ETF di settore**, soglie dell'articolo.
3. Componenti con rendimenti **corretti per il volume** (rendimento × volume medio a 10 giorni / volume del giorno, «tempo di scambi» dell'articolo).
4. Componenti, soglie più alte: entrata `|s| > 2,0`, uscita `|s| < 0,5` (meno scambi).
5. Componenti con **tenuta massima 5 giorni** di borsa.
6. **Controllo a caso**: come la 1 ma il verso (lungo o corto) è sorteggiato (1.000 estrazioni, seme 7) con gli stessi giorni, numeri e costi; la 1 si confronta con la distribuzione.
Perché 6: componenti (1), ETF (2), volume (3), meno scambi (4), tenuta corta (5), caso (6). Nessuna soglia scelta dopo.

## L'esame (2017-2024, oltre i contanti, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`. Serie in pari, già oltre i contanti. Sharpe, t robusto da 3, probabilità con sconto N = 9 (6 + le famiglie vicine 4, 33, 18; accanto N = 6 e N = tutte fino alla 91) almeno 0,80; ogni anno solare positivo; la migliore fra 1-5 sopra il 95° percentile del controllo (6); batte lo SPY tenuto con probabilità almeno 0,80.
Accanto, senza giudicare: Sharpe **lordo** (costo 0) e costo contro guadagno lordo per scambio; scambi al giorno e durata media; beta e correlazione con lo SPY; anni 2018, 2020, 2022; 2017-2020 contro 2021-2024; quota del guadagno nei giorni con VIX sopra 25.

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test: fattori e pesi usano solo i giorni prima di t; soglie dell'articolo; entrata all'apertura di t+1; la 5 chiude a 5 giorni; neutralità del punteggio; la 6 usa il seme 7; nessun dato dal 2025.
