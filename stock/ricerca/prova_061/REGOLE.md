# Prova 61: lo SPY sempre tenuto, più una gamba di tendenza su obbligazioni, oro, materie prime e dollaro (regole scritte prima del calcolo, 15 dicembre 2026)

## Perché
Si tiene lo SPY al 100% **e in più** una gamba piccola che segue la tendenza di 12 mesi di quattro classi diverse dalle azioni: lunga se la classe sale, **corta se scende**. Ragione economica: gli investitori che hanno obiettivi di rischio, le banche centrali e chi copre materie prime reagiscono in ritardo, quindi i prezzi di queste classi proseguono per mesi; il profitto viene da chi vende tardi (e da chi compra tardi nei ribassi). Nel 2022, quando azioni e obbligazioni sono scese insieme, i fondi a tendenza hanno guadagnato: la gamba corta è proprio il guadagno che manca allo SPY quando la borsa scende. Fonti (non lette per intero, estremi da ricontrollare): Moskowitz, Ooi e Pedersen 2012 (JFE 104, «Time Series Momentum»); Hurst, Ooi e Pedersen 2017 (Journal of Portfolio Management, «A Century of Evidence on Trend-Following Investing»); **contro**: Huang, Li, Wang e Zhou 2020 (JFE 135, «Time series momentum: Is it there?»); i fondi a tendenza quotati (per esempio DBMF, KMLM) si sono visti solo dal 2019 e **non** si usano come dato.
Nel registro: la prova 28 ha la tendenza nel tempo (famiglia B) solo su SPY e cesto di paesi, e le miscele con obbligazioni e oro (G) senza tendenza; la 40 usa TLT/IEF/oro solo come rifugio quando lo SPY è fuori. **Mai provati**: dollaro e materie prime come fondi, il corto su obbligazioni e oro, la tendenza di 12 mesi come gamba sopra lo SPY. Famiglia nuova «tendenza su classi, come gamba» (sconto N = 5 + le 16 della famiglia B della prova 28 = **21**, da confermare con `asticella`).

## Dato (verificato il 15 dicembre 2026, una richiesta per fondo, nessun rendimento calcolato)
Yahoo (agente «Mozilla/5.0»), giornaliero, 3 gennaio 2007 - 31 dicembre 2024, risposta 200, prezzi aggiustati presenti: `TLT` (obbligazioni lunghe, 4.530 giorni), `GLD` (oro, 4.530), `DBC` (materie prime, 4.530), `UUP` (dollaro, 4.491, dal 1° marzo 2007), `SHY` (obbligazioni corte, 4.530, solo per il confronto). SPY da `dati/SPY.csv`. FRED `DFF` e `DTB3` (6.576 e 4.697 righe, risposta 200). Il periodo giudicato è il **2016-2024**; il 2007-2015 serve per la finestra di 12 mesi e, **senza giudizio**, per una colonna accanto (2008-2015). Nessun dato dal 2025. Controllo: stacchi di dividendo (`TLT`, `DBC`) senza salti falsi fra `Close` e `Open`.

## Segnale e tempi
Per ogni classe `i` e l'ultimo giorno di borsa di ogni mese `t` (chiusura): `R_i(t)` = rendimento totale aggiustato su `L` giorni (L secondo la variante), `s_i = +1` se `R_i > 0`, altrimenti `−1`; `σ_i(t)` = volatilità annualizzata su 63 giorni. Posizione sulla classe: `p_i = s_i · min(0,5; r/σ_i)` con `r` = 4% (contributo di rischio per classe; variante 5: 8%), come quota del capitale, **sopra** il 100% dello SPY. Ordine all'**apertura del giorno dopo**; si cambia la posizione solo se il segno cambia o `|Δp_i| ≥ 0,10`.
Costi: **0,05% per lato** su ogni scambio della gamba (fondi meno liquidi dello SPY, valore del brief), nessuno scambio sullo SPY; sul **lungo** della gamba prestito a `DFF + 1,0%` l'anno (tutto il lungo, per prudenza); sul **corto** prestito titoli 0,3% l'anno e nessun interesse sul ricavato; dividendi dei fondi venduti allo scoperto pagati. Mai somma dei valori assoluti della gamba sopra 1,5.

## Varianti (5, tutte e sole queste)
1. `L` = 252 giorni, 4 classi (TLT, GLD, DBC, UUP), lunghe e corte, `r` = 4%.
2. `L` = 126 giorni, come la 1.
3. Media dei segni a 21, 63 e 252 giorni (`s_i` = media dei tre, fra −1 e +1), come la 1.
4. Come la 1 ma **solo lunghe** (`s_i = −1` vale 0): controllo di dove nasce il guadagno.
5. Come la 1 con `r` = 8% (gamba doppia).
Perché 5: la base (1), un orizzonte più corto (2), tre orizzonti (3, come nello studio del 2017), il controllo senza corto (4), la gamba doppia (5). Nessun fondo aggiunto o tolto dopo.

## L'esame (2016-2024)
`stock/ricerca/prova_001/esame.py` sul rendimento **dell'insieme** (SPY + gamba) contro lo SPY da solo: Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto N = 21 (da confermare), ogni anno solare positivo, batte lo SPY con probabilità almeno 0,80 oppure guadagno per unità di rischio sopra lo SPY. **Regola delle compagne** (15 dicembre, prova 224 delle crypto, vale come riferimento scritto): la gamba da sola può perdere in qualche anno se, accanto allo SPY, batte lo SPY da solo.
Accanto, senza giudicare: la gamba da sola (lordo, netto, per anno, per classe), rendimento della gamba nei giorni con lo SPY sotto −2% e nel 2018, 2020, 2022, correlazione gamba-SPY, rotazione e costo per anno, 2016-2019 contro 2020-2024, la colonna 2008-2015.

## Cosa si consegna
`scarica.py` (Yahoo, 5 fondi, cartella `dati` a parte), `prova.py`, `RISULTATI.md`, `varianti.csv` (5 righe), `risultati/controllo_dati.md`, test (la finestra non contiene il giorno dopo la decisione; ordine all'apertura del giorno dopo; il corto paga il prestito titoli e nessun interesse; la gamba mai sopra 1,5; lo SPY non scambiato).
