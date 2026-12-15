# Prova 60: lo SPY con la leva dosata dalla volatilità degli ultimi giorni (regole scritte prima del calcolo, 15 dicembre 2026)

## Perché
Si resta sempre dentro lo SPY e si cambia solo **quanto**: si tiene più di 1 quando il mercato è calmo e meno di 1 quando è agitato. Ragione economica: la volatilità dello SPY dura (oggi agitato = domani agitato) ma il rendimento atteso non sale in proporzione; quindi nei giorni agitati si prende più rischio per lo stesso guadagno atteso. Chi perde dall'altra parte: chi tiene la stessa quota sempre, e chi vende nel panico dopo il crollo. Fonti (non lette per intero, da ricontrollare gli estremi): Moreira e Muir 2017 (Journal of Finance 72, «Volatility-Managed Portfolios»); Barroso e Santa-Clara 2015 (Journal of Financial Economics 116); Harvey e altri 2018 (Journal of Portfolio Management, «The Impact of Volatility Targeting»); **contro**: Cederburg, O'Doherty, Wang e Yan 2020 (JFE 138, «On the Performance of Volatility-Managed Portfolios»: fuori campione non batte la quota fissa), quindi la probabilità è bassa.
Nel registro: la prova 28 ha la famiglia K «volatilità gestita» con **2 varianti** (1996-2024, sotto o vicino allo SPY come rendimento, ma senza leva e senza costo del prestito scritti come qui); le prove 34, 36, 40, 41, 42 usano il VIX per stare dentro o fuori (tutto o niente); qui la quota è continua, fino a 2 volte, con la volatilità realizzata e la banda contro la rotazione. Famiglia: «volatilità gestita» (la conta la sessione principale con `asticella`; sconto N = 5 + le 2 della 28 = **7**).
Guadagna anche quando la borsa scende? Solo in parte: la quota scende nei crolli (meno perdita), ma non c'è un corto. Il criterio è battere lo SPY con probabilità 0,80, non avere meno rischio.

## Dato (verificato il 15 dicembre 2026, una richiesta per fonte, nessun rendimento calcolato)
`stock/ricerca/dati/SPY.csv` (colonne `Adj Close`, `Close`, `Open`; l'`Open` non è aggiustato: si usa `Open × Adj Close / Close`, e si controlla in `risultati/controllo_dati.md` che nei giorni di stacco non nasca un salto falso). FRED, `DFF` (tasso dei fondi federali al giorno: 6.576 righe, 2007-2024, risposta 200) e `DTB3` (buoni a 3 mesi: 4.697 righe, risposta 200). Periodo **4 gennaio 2016 - 31 dicembre 2024**; i dati prima del 2016 servono solo per riempire le finestre del segnale (63 giorni). Nessun dato dal 2025.

## Segnale e tempi
Rendimenti giornalieri `r(t) = Close(t)/Close(t−1) − 1` (aggiustati). `σ(t)` = deviazione standard annualizzata (×√252) fino alla chiusura di t, secondo la variante. Si decide **l'ultimo giorno di borsa di ogni settimana alla chiusura**; l'ordine va all'**apertura del primo giorno di borsa dopo**. Quota nuova `E = clip(target/σ, 0,25; tetto)`. Banda: si cambia la quota solo se `|E_nuova − E_attuale| ≥ 0,10`, altrimenti resta (rotazione bassa). Il rendimento di ogni giorno è `E × (apertura-apertura dello SPY)`. Prima quota: `E` del primo venerdì con 63 giorni di dati.
Costi: **0,01% per lato** sullo SPY sulla quota scambiata `|ΔE|` più la tassa SEC sulle vendite; sulla parte **sopra 1** il prestito costa `DFF + 1,0%` l'anno (ogni giorno di calendario, sulla quota `E − 1`); la parte **sotto 1** è in contanti e rende `DTB3`. Lo SPY di confronto è tenuto al 100% sullo stesso periodo.

## Varianti (5, tutte e sole queste)
1. Finestra 21 giorni, target 15%, tetto 1,5.
2. Come la 1 ma tetto 1,0 (niente leva: misura quanto viene dalla riduzione e quanto dalla leva).
3. Volatilità a memoria esponenziale (λ = 0,94, partenza da 60 giorni), target 15%, tetto 1,5.
4. `σ = max(finestra 21, finestra 63)` (più prudente al ritorno della calma), target 15%, tetto 1,5.
5. Finestra 21 giorni, target 20%, tetto 2,0 (leva piena).
Perché 5: la base (1), il controllo senza leva (2), due modi di stimare σ (3, 4), una leva più alta (5). Nessuna soglia, finestra o target ritoccati dopo.

## L'esame (2016-2024)
`stock/ricerca/prova_001/esame.py`: Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto N = 7 (da confermare dalla sessione principale), ogni anno solare positivo, batte lo SPY con probabilità almeno 0,80 oppure guadagno per unità di rischio sopra lo SPY.
Accanto, senza giudicare: lordo e netto per anno, quota media, giorni con `E > 1`, rotazione e costo del prestito per anno, discesa massima, risultato nei giorni con lo SPY sotto −2%, anni 2018, 2020 e 2022, 2016-2019 contro 2020-2024, quota tenuta a metà febbraio 2020, correlazione con la prova 36.

## Cosa si consegna
`prova.py`, `RISULTATI.md`, `varianti.csv` (5 righe), `risultati/controllo_dati.md`, test (σ calcolata senza i giorni dopo la decisione; ordine all'apertura del giorno dopo; banda 0,10 rispettata; il prestito solo sulla parte sopra 1; quota mai fuori da 0,25-tetto).
