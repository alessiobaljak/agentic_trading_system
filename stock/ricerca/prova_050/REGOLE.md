# Prova 50: gli indici Cboe delle strategie su opzioni e i segnali dalle opzioni mai usati (regole scritte prima del calcolo, 14 dicembre 2026)

## Perché (dato nuovo)
La Cboe pubblica gratis il storico giornaliero di indici che mettono in numeri strategie su opzioni dell'S&P 500: vendita di put (PUT, WPUT),
call coperte (BXM), put protettive (PPUT), collare (CLL), condor (CNDR) e farfalla (BFLY); e degli indici di paura che le prove 34-42
non hanno usato: **SKEW** (paura dei crolli), **VVIX** (volatilità della volatilità), **VIX9D** (9 giorni), **COR3M** (correlazione
implicita fra le azioni dell'indice). Cercato nel registro: le prove 34-42 usano VIX e VIX3M (VVIX solo come controllo); nessuna usa gli
indici di strategie su opzioni né SKEW, COR3M, VIX9D. Il rapporto put/call dell'indice e delle azioni (Cboe) esiste solo 2006-ottobre 2019.
Studi: Bondarenko 2014, «Why Are Put Options So Expensive?» (Quarterly Journal of Finance: vendere put sull'S&P 500 rende più del rischio);
Israelov e Nielsen 2015, «Covered Call Strategies: One Fact and Eight Myths» (Financial Analysts Journal: le call coperte sono SPY più
vendita di volatilità, niente pasto gratis: la prova lo controlla); Driessen, Maenhout e Vilkov 2009, «The Price of Correlation Risk»
(Journal of Finance: chi vende correlazione incassa un premio); Huang, Schlag, Shaliastovich e Thimme 2019, «Volatility-of-Volatility Risk»
(Journal of Financial and Quantitative Analysis); Billingsley e Chance 1988 sul rapporto put/call come segnale. Chi perde dall'altra parte: chi
compra protezione a prezzo alto (assicurazione). **Non guadagna quando la borsa scende** (la parte A è lunga e vende volatilità): è un premio
da affiancare allo SPY, non una copertura; la parte B può stare fuori. Pochi scambi: una ruota al mese o al giorno solo per la parte B.

## Dato (scarico di prova riuscito il 14 dicembre 2026)
Indirizzo: `https://cdn.cboe.com/api/global/us_indices/daily_prices/<NOME>_History.csv` (la Cboe risponde con un rinvio 307: si segue; risposta
200 il 14 dicembre). Provati e scaricati: SKEW (dal 1990), VIX9D (dal 2011), VVIX (dal 2006; le prime righe 2006 sono strane, 71,7 poi 15,7:
si scarta il primo anno e si controlla il resto), PUT (1986), BXM (2002), WPUT (2006), PPUT (1986), CLL (2008), CNDR (1986), BFLY (1986),
COR3M (dal 2006), tutti fino all'11 dicembre 2026. **Non scaricabili**: SDEX e TDEX (403). Rapporto put/call: `.../resources/options/volume_and_call_put_ratios/totalpc.csv` e
`equitypc.csv` (200, 2006-4 ottobre 2019). Gli indici sono teorici (nessun costo, nessuno scarto): vedi costi.
Periodo: dall'inizio disponibile di ogni serie al **31 dicembre 2024** (`vault.py`). Accanto, la prova scarica PUTW (ETF che copia la vendita
di put, dal 2016; Yahoo) per misurare quanto l'ETF reale si discosta dall'indice PUT.

## Parte A: l'indice tenuto al posto dello SPY (6 varianti, nessun segnale)
A1 PUT, A2 BXM, A3 WPUT, A4 CNDR, A5 BFLY, A6 CLL, ognuno tenuto sempre. Rendimento = variazione dell'indice (i rendimenti delle opzioni sono
già dentro; il contante è già dentro l'indice). Costo: **0,10% al mese** per la ruota delle opzioni (stima: la differenza denaro-lettera di
opzioni sullo SPY a un tick; **da misurare sul demo**, non c'è dato storico gratuito) e nulla altro. Il confronto è con lo SPY (rendimento
totale, Yahoo) sugli stessi giorni, anni 2006-2024 (CLL dal 2008, BXM dal 2002).

## Parte B: segnali per lo SPY (5 varianti)
Tutti i punteggi z sono sulle ultime 252 sedute (solo dati fino a t), decisione alla chiusura di t, ordine all'**asta di chiusura di t+1**
(un giorno di ritardo); SPY comprato o fuori (contante a zero); costo 1,5 punti base per lato (prova 30) più tassa SEC sulle vendite.
B1: fuori se z del VVIX sopra +1. B2: fuori se z dello SKEW sopra +1. B3: fuori se VIX9D sopra VIX (inversione a 9 giorni). B4: comprato
solo se z di COR3M sopra 0 (si compra quando la correlazione implicita è alta, cioè la paura). B5: rapporto put/call delle azioni, media
a 10 giorni, comprato solo se z sopra 0 (2006-2019 soltanto, e lo si dice). Segnali già visti fuori dal registro: la prova 34 ha usato VIX/VIX3M;
**B3 ci somiglia**: si calcola la correlazione dei voti con la V1 della 36 e se è sopra 0,9 si dichiara «stessa famiglia».

## L'esame
11 varianti, sconto **N = 44** (11 più le 33 varianti delle prove 34-42: la stessa idea del premio sulla volatilità), Sharpe netto, t robusto da 3,
probabilità che non sia fortuna almeno 0,80, ogni anno solare positivo (A: 2008 e 2022 quasi certi negativi: lo si registra lo stesso), batte
lo SPY con probabilità almeno 0,80 (o, per A, premio sopra lo SPY per unità di rischio, con differenza dei rendimenti mensili). Date di fine mese
allineate con quelle dello SPY (lezione 46-47; si stampa il numero di mesi tenuti). Accanto: beta sullo SPY, discesa massima nel 2008 e nel
2020, differenza fra PUTW e PUT, correlazione con le prove 36 e 40. Chi passa: revisore, periodo chiuso.

## Cosa si consegna
`scarica.py` (Cboe, PUTW; cartella a parte), `prova.py`, `RISULTATI.md`, `varianti.csv` (11 righe), test.
