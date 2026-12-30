# Prova 223: l'oro di notte (regole scritte il 30 dicembre 2026, prima di ogni rendimento)

## Perché dovrebbe funzionare
L'oro tende a salire mentre New York è chiusa (domanda fisica in Asia) e a scendere di giorno (intorno al prezzo di riferimento di Londra, circa le 10:00 di New York, vendono
produttori e banche che si coprono). Fonte: Blose, Gondhalekar e Kort, «Overnight versus day returns in gold and gold related assets», Journal of Economics and Finance, 2018
(https://link.springer.com/article/10.1007/s12197-017-9403-0); Baur, SSRN 2326606. Il loro campione finisce in gran parte prima del 2016. L'oro spesso tiene quando la borsa scende.
Parenti (solo nomi; prove 1, 59, 95, 101). Domanda diversa: la parte della giornata sull'oro.

## Dati
Barre giornaliere (aperture e chiusure d'asta) di GLD da Alpaca dal 2016, controllate con Yahoo (2.264 giorni 2016-2024, contati il 30 dicembre); barre al minuto per la versione C.

## Operazioni
Calendario fisso, nessun segnale da stimare. Compro GLD all'asta di chiusura («cls») e vendo all'asta d'apertura del giorno dopo («opg»). Conto 10.000 $.
Spese (`stock/README.md`): aste senza scarto, 0,0043 $ per azione per lato, tassa SEC e FINRA sulle vendite; debito 6,75% su 360 oltre il 100%, per ogni notte di calendario;
commissione di GLD già dentro il prezzo; contanti di giorno senza interessi (l'esame li sottrae comunque: scelta prudente).

## Versioni (3, fissata la A)
* **A (fissata)**: notte, quota 1,0.
* B: notte, quota 2,0 (quella che può arrivare al rendimento dello SPY).
* C: A più il giorno venduto allo scoperto a quota 1,0: entrata alla barra delle 09:31, ricopertura alle 15:50, 0,02% per lato; prestito 0 in giornata.

## Lettura (scritta prima)
1. Criterio del proprietario: annuo composto più dello SPY degli stessi giorni (2016-2024) con discesa massima non peggiore.
2. Probabilità di battere lo SPY almeno 0,80, tutti e due i numeri (`README.md`, `prova_001/esame.py`; serie differenza con lo sconto per le 3 versioni).
3. Segnale rimescolato: 100 giri (semi 0-99) in cui ogni giorno si tiene a caso la notte o la seduta (stesse spese); il criterio 1 passa al massimo in 5 e la media
   della notte vera deve stare sopra il 95% dei giri (controlla che il guadagno non sia solo l'oro che è salito).
4. Esame intero con `giudizio.py`, `contanti=`, `sharpe_versioni=` delle 3 versioni, `n_versioni=3`: al massimo un anno in perdita, t robusto ≥ 3, probabilità ≥ 0,80.

**2025-2026** (solo dopo PASS del revisore): stesso codice, versione A; rende più dello SPY con discesa non peggiore.
**La fa fallire**: uno dei quattro punti. Fuori dal voto: GLD comprato e tenuto sugli stessi giorni.

## Cosa si consegna
`AMBIGUITA.md`, `varianti.csv`, `RISULTATI.md`, tabella delle versioni contro lo SPY.

## Stima prima del calcolo (ipotesi)
Se riesce: B 8-14 punti l'anno. Probabilità di passare tutto: circa 4% (serve un guadagno per rischio sopra 1, raro per una sola materia prima).

## Aggiunta sui dati (30 dicembre 2026, sessione principale, prima di ogni rendimento)
* **12/8/2016**: vale il prezzo d'asta d'apertura di Alpaca (129,10), confermato dalle barre al minuto (129,0-129,1); quello di Yahoo (127,67) è sbagliato. In generale comanda l'asta di Alpaca quando le barre al minuto la confermano.
* **Versione C, barra delle 09:31 mancante**: si vende alla prima barra al minuto dopo le 09:31. Succede il 16/3/2020 (sospensione degli scambi di 15 minuti: 09:45). Regola generale, non scelta su quel giorno.
* **Versione C, solo riportato**: la regola americana sui conti sotto i 25.000 $ che comprano e vendono in giornata potrebbe impedirla con 10.000 $; si scrive accanto al risultato, non cambia il voto.
Versioni, lettura e soglie non cambiano.
