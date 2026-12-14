# Prova 58: la volatilità negoziata: incasso del premio in calma, protezione in tempesta (regole scritte prima del calcolo, 14 dicembre 2026)

## Perché (chi perde dall'altra parte)
Le prove 34, 36, 40, 41, 42 e 50 hanno usato il VIX e la sua struttura a termine **solo per decidere lo SPY**: il vantaggio sta nel tenere meno SPY e rende meno dello SPY. Qui il segnale non decide lo SPY ma entra nei prodotti sulla volatilità
(**mai provati** nel registro: cercato `VXX`, `SVXY`, `UVXY`, `volatilità negoziata`: nessuna riga). Ragione: chi compra assicurazione (futures sul VIX, prodotti lunghi) paga ogni giorno il costo del rinnovo quando la curva è in contango (VIX sotto VIX a tre mesi); chi vende
quella assicurazione (prodotto corto, SVXY) incassa il premio, a costo di perdite enormi nelle tempeste; chi compra protezione (UVXY) guadagna **quando la borsa scende** ma perde il decadimento nelle calme. Il punto è usare la struttura a termine per stare dalla parte che incassa in calma e
dalla parte protetta in tempesta. Studi vicini, **non letti per intero**: Simon e Campasano 2014 (Journal of Derivatives 21(3), «The VIX futures basis»); Eraker e Wu 2017 (Journal of Financial Economics 125, «Explaining the negative returns to VIX futures and ETNs»);
Whaley 2013 (Journal of Portfolio Management, «Trading volatility: at what cost?»); video già in `stock/fonti/video_youtube.md` (struttura a termine). Avvertenze scritte: (1) **5 febbraio 2018**: SVXY perse oltre l'80% in un giorno e dal 28 febbraio 2018 passò da −1x a −0,5x; UVXY da 2x a 1,5x: il prodotto cambia, i dati
sono quelli del prodotto com'è. (2) il corto sui prodotti lunghi è caro o impossibile: **solo posizioni lunghe** (SVXY per incassare, UVXY per proteggersi). (3) la gamba lunga di UVXY perde il 50-90% l'anno se tenuta: si tiene solo con il segnale acceso, pesi piccoli.

## Dato (verificato il 14 dicembre 2026, una richiesta per serie, nessun rendimento calcolato)
Yahoo `UVXY` e `SVXY`, giornaliero: risposta 200, 3.332 giorni ciascuno, 4 ottobre 2011 - 30 dicembre 2024, aperture vuote non contate (si usa solo `Close`; da contare nel controllo). VIX e VIX3M: `stock/ricerca/dati/p34_yahoo_VIX.csv` e `p34_yahoo_VIX3M.csv` (richiesta di controllo 14 dicembre: 200; il VIX ha 83 aperture vuote nel 2016-2024: si usa solo `Close`). SPY da `dati/SPY.csv`.
**Controllo prima del calcolo** (scritto in `risultati/controllo_dati.md`): prezzi `Close` già aggiustati per i raggruppamenti di azioni di Yahoo; elencare i giorni con |variazione| oltre il 60% (attesi: 5-6 febbraio 2018, 9-12 marzo 2020); se un salto è un raggruppamento non aggiustato si ferma tutto e si scrive. Nessun dato dal 2025.

## Segnale e tempi
`S(t) = VIX(t) / VIX3M(t)` con le chiusure del giorno t (alle 16:00 New York entrambi). Ordine alla **chiusura di t+1** (la stessa convenzione della prova 34), posizione tenuta fino al cambio di segnale. Costi: **0,05% per lato** (prodotti meno liquidi dello SPY; valore del brief), tassa SEC sulle vendite; solo lunghi, nessun prestito, mai leva sopra 1, somma dei pesi mai sopra 1; il resto in denaro senza interesse.
Stato di tempesta con isteresi: acceso se `S(t) ≥ 1,00`, resta acceso finché `S(t) < 0,95` (primo giorno in cui scende sotto); stato iniziale spento.
`SPYs(t)` = SPY chiude sotto la media a 200 giorni. `VIX3g(t) = VIX(t)/VIX(t−3) − 1` (tre giorni di borsa).

## Varianti (6, tutte e sole queste)
1. SVXY al **25%** se `S < 0,90`, altrimenti fuori (premio in calma).
2. Come la 1 ma fuori anche se `VIX3g > +15%` (niente premio durante un picco in corso).
3. UVXY al **20%** se lo stato di tempesta è acceso, altrimenti fuori.
4. Come la 3 ma si entra solo se vale anche `SPYs` (tempesta confermata dal prezzo); l'uscita è la stessa (S < 0,95).
5. Miscela: variante 2 (SVXY 25%) e variante 3 (UVXY 20%), mai insieme (se tempesta, vale la 3).
6. Miscela: variante 2 e variante 4.
Perché 6: premio da solo (1), premio con uscita rapida (2), protezione da sola (3), protezione confermata (4), due miscele (5, 6). Pesi 25% e 20% fissati ora perché con 100% la sola giornata del 5 febbraio 2018 azzera la strategia; nessun altro peso. Nessuna soglia ritoccata.

## L'esame (2016-2024)
`ricerca/prova_001/esame.py`; Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto **N = 12** (le 6 di questa prova + le 6 della parte A della prova 34, stesso segnale `VIX/VIX3M` su un altro strumento), ogni anno solare positivo, batte lo SPY con
probabilità almeno 0,80 oppure guadagno per unità di rischio sopra lo SPY. **Il 2018 si conta come viene** (nessuna esclusione di febbraio). Accanto, senza giudicare: lordo e netto per anno, beta sullo SPY, rendimento nei giorni in cui lo SPY perde più del 2% (la tesi «guadagna anche in discesa»),
risultato senza il 2020, giorni in tempesta e in calma, correlazione con le prove 34 (parte A), 36 e 50, peso medio e numero di cambi.

## Cosa si consegna
`scarica.py` (Yahoo UVXY e SVXY, cartella `dati` a parte), `prova.py`, `RISULTATI.md`, `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test (segnale di t usato solo dalla chiusura di t+1; isteresi 1,00/0,95; miscela mai oltre 1; i salti di febbraio 2018 e marzo 2020 presenti nei dati).
