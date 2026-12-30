# Prova 231: ambiguità chiuse prima di ogni rendimento
Scritte il 2026-12-30 12:43 UTC, dopo i soli controlli dei dati e il conteggio dei giorni, prima di calcolare un rendimento di strategia.

## Controlli dei dati (risultati/controlli_dati.json): passati
2.264 sedute 2016-2024 in Yahoo, nelle barre giornaliere e al minuto di Alpaca, nessuna mancante; nessun prezzo mancante, doppio o a volume zero in Yahoo; unico buco oltre 5 giorni il 17/9/2001 (Borsa chiusa);
quattro dividendi l'anno (cinque nel 2004). La barra usata alle 15:45 (12:45 nelle mezze sedute) è sempre quella del minuto prima. Ultimo minuto di Alpaca contro chiusura di Yahoo: scarto mediano 0,009%,
massimo 0,6% (13 e 17/3/2020). Conteggio rifatto: 96 vendite grandi, 33 da 10 punti, nessun acquisto da 5 punti, come nelle regole.

## Scelte di lettura
1. **Formula.** g(t) = w(t) − w(t−1) = f(t+2). Alla chiusura di t: in arrivo se g(t−1) ≤ −0,05 (chiusure vere) o g stimato(t) ≤ −0,05 (prezzo delle 15:45). Le vendite passate (ultime 5 chiusure) sono calcolate con le chiusure vere.
2. **Prezzo delle 15:45.** Ultima barra al minuto iniziata prima delle 15:45 (12:45 nelle mezze sedute), riportata al prezzo non rettificato con il rapporto fra barra giornaliera grezza e rettificata di Alpaca dello stesso giorno; il rendimento stimato è contro la chiusura Yahoo del giorno prima.
3. **31/12/2015** (prima decisione): mancano le barre al minuto, si usa la chiusura. Nel 1993-2015 (solo informazione) si usa sempre la chiusura.
4. **«Ultime 5 chiusure (t compresa)»** = vendita grande in d fra t−4 e t. **C** usa la stessa finestra (d..d+4: compra già all'asta del giorno della vendita, come la A); con una vendita in arrivo la C sta al 100%.
5. **Quote** riportate all'obiettivo a ogni asta di chiusura (anche i piccoli aggiustamenti del 50% e 150%, con le spese); frazioni ammesse.
6. **Conto.** 10.000 $; la prima compera all'asta del 31/12/2015 (spesa nel primo giorno); rendimenti dal 4/1/2016 al 31/12/2024. SPY di confronto: rendimento totale Yahoo (Adj Close), senza spese.
7. **Contanti**: la parte non investita rende il tasso di contanti.py (buoni a 3 mesi del giorno prima, /252), lo stesso che l'esame sottrae. Il file parte dal 2006: nel 1994-2005 (solo informazione) i contanti rendono zero.
8. **Segnale rimescolato**: si spostano in tondo insieme le due serie (g vero e g stimato) sulle sedute da 6 prima del 31/12/2015 al 31/12/2024, scarto a caso fra 60 e lunghezza−60, 100 scarti diversi, seme 231, sulla versione A.
9. **Confronto col semplice calo**: al posto di «g(t) ≤ −0,05» si usa «rendimento dello SPY del giorno t fra i peggiori», con la soglia che dà 96 giorni di vendita nel 2016-2024 come il segnale vero (stessi tempi: f(t+1) = ieri, f(t+2) = oggi alle 15:45). La soglia si sceglie a posteriori: è solo informazione.
10. **Due probabilità** (stock/README.md): quella di avere Sharpe sopra lo SPY (oltre i contanti) e quella della serie differenza (versione meno SPY) con lo sconto per 3 versioni; tutte e due almeno 0,80.
11. **Discesa** contata sulle chiusure giornaliere.

## Dove sta ogni costo di stock/README.md
| Voce | Nel calcolo (prova.py) |
|---|---|
| Commissione Alpaca | zero |
| Tassa SEC 20,60 $ per milione venduto | su ogni vendita, per tutti gli anni (costante SEC) |
| Tassa FINRA 0,000166 $ per azione, al massimo 8,30 $ | su ogni vendita (FINRA, FINRA_MAX); senza arrotondamento al centesimo |
| Scarto e slittamento | zero: tutti gli ordini in asta di chiusura (regole) |
| Commissione d'asta 0,0043 $ per azione per lato | su ogni compera e vendita (ASTA) |
| Scoperto, prestito, margine dei corti, debito con gamba corta, corti sulle società | non si applicano: solo lunghi |
| Dividendi | dentro il rendimento totale di Yahoo |
| Debito oltre il 100% | 6,75% l'anno su 360 giorni di calendario fra una chiusura e l'altra (DEBITO) |
| Margine dei lunghi 30% sui fondi quotati | controllato a ogni chiusura, con riduzione forzata; accanto, controllo al minimo del giorno |
