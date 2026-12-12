# Prova 23: verifica delle regole (scritta prima del calcolo, 12 dicembre 2026)

Esito: **la prova parte**, senza la parte (a) (file della SEC bloccato, previsto dalle regole). Nessuna variante calcolata quando questo file è stato scritto.
Letture fatte: `REGOLE.md`, `griglia.py` (3 varianti, 1 famiglia, nomi distinti), `prova_022/{segnali22,scarica_sec,prova}.py`, `prova_018/{fabbrica,conto,prova}.py`,
`prova_001/esame.py`, `vault.py`. Dati controllati con uno script: `p20_raw_universo` e `p20_split_universo` hanno le stesse 2.816.113 righe e gli stessi 1.472 simboli di
`giornalieri_universo_500` (nessuna riga mancante, nessun doppione, ultimo giorno 31/12/2024); il file «solo frazionamenti» cambia rapporto con il «non aggiustato» solo nei
giorni dei frazionamenti (per esempio NVDA: 1/40, 1/10, 1 con i salti il 20/7/2021 e il 10/6/2024).

## Parte (a): non eseguita
Alle 14:04-14:08 UTC del 12 dicembre, 5 tentativi a 60 secondi l'uno (regole del brief) su `https://www.sec.gov/Archives/edgar/cik-lookup-data.txt` con l'intestazione
`ricerca-azioni/1.0`: sempre 403 (la pagina dice «Your Request Originates from an Undeclared Automated Tool», non «Rate Threshold»: la SEC vuole un'intestazione con un contatto,
che non si mette). Come scrivono le regole: **«non eseguita: file bloccato»**, nessun'altra fonte di nomi, la prova va avanti con (b) e (c). Quota di righe con CIK prima = dopo
(misurata nei risultati).

## Ambiguità e come le chiudo
1. **V dello sconto (il punto che può cambiare l'esito).** Le regole dicono «N = 111 (le 108 della 22 + queste 3)» ma non dicono da quali Sharpe si calcola la dispersione V.
   Con la sola V delle 3 varianti nuove (come fa il codice della 18 con le proprie varianti) la soglia sarebbe quasi zero; con la V delle 111 è circa 0,98 (soglia della 22).
   Chiusura: **ufficiale = V dei 111 Sharpe (i 108 di `prova_022/risultati/risultati.json` + i 3 nuovi) con N = 111**; accanto, non ufficiale, V dei soli 3 con N = 3 (come scrivono le regole).
   Se i due danno un esito diverso sulla candidata lo scrivo in cima al rapporto.
2. **Famiglie.** Con 3 serie da sole non si calcola V per famiglie. Chiusura: `conto.gruppi` sulle 108 serie nette della 22 (`prova_022/risultati/serie_nette.csv.gz`) + le 3 nuove; V simmetrica e
   probabilità per famiglie come nel codice della 22; se le 3 nuove finiscono in un gruppo con serie della 22 lo scrivo.
3. **Il «giorno di borsa ≤ f» per il prezzo non aggiustato.** Chiusura: ultimo giorno del calendario del pannello ≤ f in cui il titolo ha il `Close` non aggiustato; se non c'è nessun giorno (deposito prima
   del 4/1/2016, o titolo non ancora quotato) o il giorno è più vecchio di 10 giorni di calendario, quel deposito delle azioni non dà capitalizzazione (conto quanti). Conseguenza: i depositi del 2015
   non valgono (nella 22 valevano), il segnale parte quando arrivano i depositi del 2016 (probabilmente febbraio): lo si vede nei «giorni senza posizione» e nell'inizio della serie.
4. **«Nessun deposito con data > t−1».** Chiusura: t−1 = il giorno di calendario prima di t; per ogni cella (giorno, titolo) con segnale controllo, su **tutte** le celle e non a campione, che la data di
   deposito del documento delle azioni, quella dei riacquisti e la data del prezzo usato per la capitalizzazione siano ≤ data(t) − 1 giorno. Si scrive il numero di celle controllate.
5. **Azioni in circolazione, più classi.** I dati scaricati dalla 22 tengono un solo valore per concetto e data di fine (le classi con la stessa data di fine sono già state ridotte a una, in modo non recuperabile
   senza riscaricare). Chiusura: dopo la riduzione, se più depositi con lo stesso `filed` hanno valori diversi, vale il più grande (come dicono i limiti). Limite dichiarato.
6. **Effetto di ogni cambio da solo.** (a) non eseguita: nessun effetto. (c) è un controllo, non cambia i numeri: effetto nullo per costruzione (si scrive quante celle controllate). (b): la variante
   principale con il vecchio denominatore (codice della 22 intero, stesso pannello) accanto alla principale nuova; la riga di diagnostica va in `varianti.csv` con esito «diagnostica» e **non** conta come
   variante (N resta 111). Se la ricostruzione non riproduce lo Sharpe della 22 (0,966) lo scrivo.
7. **Quota di righe con CIK.** Due misure, entrambe scritte: righe prezzo-giorno dei 1.472 simboli (le regole) e quota di azioni-giorno ammesse con dati SEC (la misura della 22, 95,4%).
8. **Commit.** Il campo commit del registro è quello della testa del repository al lancio; il codice di `prova_023/` è scritto dopo il commit 30478d1 delle regole e non è committato da me.
9. **Resto uguale alla 22 e alla 18** (nessuna ambiguità): 4 trimestri consecutivi (passi di 70-115 giorni), primo deposito, validità 400 giorni, 10% per lato, tenuta, costi, minimo 50 titoli,
   copertura con SPY (`gamba_spy` della 22), esame `esame.py`, beta, candidata come nel codice della 22 (`motivi` vuoti = netto positivo, ogni anno positivo, t robusto ≥ 3, probabilità ≥ 0,80, beta fra −0,3 e +0,3,
   Sharpe sopra lo SPY e probabilità di battere lo SPY ≥ 0,80). L'anno 2016 conta per la parte in cui c'è la serie.

Nessuna di queste cambia le regole del segnale; la 1 è l'unica che può cambiare il giudizio e per questo si riportano entrambi i conti.
