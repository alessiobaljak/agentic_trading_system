# Prova 364: ambiguità chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 alle 08:51 UTC, con la lettura più ovvia. Nessun rendimento calcolato a quest'ora.

## Segnale e universo
1. Definizioni (ConnorsRSI, variabilità a 100 giorni, media a 21 sedute, società, fondi, titoli di prova): esattamente il codice `scout_conta.py` di questa cartella. Nessun altro documento della 363 è stato aperto.
2. Prima di calcolare gli indicatori le barre passano da `correggi()` di `ricerca/rettifiche.py` (lo chiede `stock/README.md`; il conteggio dello scout non lo faceva).
3. "Prezzo grezzo sopra 5 $" è la chiusura grezza di t. Le barre a volume zero (dollari zero) si buttano.
4. "2016 da metà anno": primi ordini la sera del 1° luglio 2016 o del primo giorno di borsa dopo; il giorno del primo rendimento è il primo giorno di borsa dal 1° luglio 2016.
5. Massimo e minimo: la base dei prezzi è `barre_tutte.parquet` (apertura, chiusura, grezzo); da `p176d_barre.parquet` o da Alpaca si prendono solo i rapporti massimo/chiusura e minimo/chiusura dello stesso giorno (non cambiano con la data di rettifica). Si usa p176d quando copre tutti i giorni della serie in quell'anno con la stessa chiusura grezza; altrimenti Alpaca, senza data di riferimento, e se la serie non torna con `asof` alla data del primo segnale.

## Ordini e uscite
6. Posti liberi la sera di t: 10 meno le posizioni che non escono all'apertura di t+1 (come nel conteggio). Un ordine non riempito occupa il suo posto solo per t+1. Pari ConnorsRSI: ordine per simbolo.
7. Limite: chiusura grezza di t per 1,05 (1,03 nella B), arrotondato al centesimo in su, riportato sulla scala corretta. Riempito se il massimo di t+1 è strettamente sopra; prezzo = il più alto fra limite e apertura.
8. Quote: 10% del valore del conto alla chiusura di t diviso il limite grezzo, arrotondato in giù. Se le quote sono zero l'ordine non si mette e il posto resta libero.
9. Tetto del 200%: non si mette un ordine se il valore venduto già aperto più gli ordini della sera supera il 200% del conto.
10. Uscita: ConnorsRSI sotto 30 alla chiusura, dal giorno dell'entrata; si ricompra all'apertura della prima seduta dopo in cui la serie ha una barra. Serie finita (nessuna barra dopo): chiusura all'ultima chiusura nota. Alla fine del 31 dicembre 2024 le posizioni aperte si chiudono alla chiusura.
11. Margine: controllato a ogni chiusura (corti sotto 5 $: il più alto fra 2,50 $ a quota e il 100% del valore; da 5 $: il più alto fra 5 $ a quota e il 30%). Sotto il minimo si chiude alla chiusura la posizione col requisito più grande, e così via finché il conto basta; costo 0,05% più le tasse.

## Dove sta ogni costo di `stock/README.md` (file `motore.py`)
12. Commissione 0. Scarto 0,05% sull'entrata (`SCARTO`). Asta d'apertura: nessuno scarto, 0,0043 $ a quota (`ASTA`). Tassa SEC 20,60 $ per milione e tassa FINRA 0,000166 $ a quota (massimo 8,30 $) sulla vendita d'entrata (`tasse`).
13. Prestito 3% l'anno sul valore della chiusura precedente, per giorni di calendario su 360 (`PRESTITO`); accanto 0% e 15%.
14. Dividendi pagati da chi è venduto: sono dentro i prezzi corretti (il valore della posizione segue il rapporto fra prezzi corretti).
15. Interessi sui contanti: buoni a 3 mesi (`contanti.py`) sul valore del conto della sera prima; il ricavato dei corti non rende niente in più. Nessun debito (nessun comprato). Niente adesioni a operazioni volontarie (un corto non aderisce).
16. Margine dei corti e conto mai sotto zero: punto 11. Regola SEC 201: si conta soltanto, come scritto nelle regole (il limite sta sopra il prezzo).

## Confronto ed esame
17. SPY: `dati/SPY.csv`, colonna corretta (dividendi dentro), stessi giorni.
18. "Più dello SPY con discesa non peggiore": guadagno composto l'anno di tutto il periodo e discesa più grande del conto sulle chiusure.
19. Le due probabilità: quella di `esame()` (Sharpe sopra quello dello SPY) e quella della serie differenza (strategia meno SPY) con lo sconto per le 2 versioni; tutte e due almeno 0,80.
20. "Senza i difficili": i segnali dei titoli con `facile_prestito` falso oggi si tolgono prima di assegnare i posti.
21. Rimescolato: 200 giri, ogni sera lo stesso numero di ordini della A (se i posti liberi bastano), titoli presi a caso fra le serie scaricate quell'anno che quella sera hanno variabilità almeno 100%, 1.000.000 di azioni di media e prezzo sopra 5 $; stesse regole di riempimento, uscita e spese.
22. Controllo dei riempimenti: tutti i riempimenti di A e B (più dei 30 chiesti) contro le barre al minuto di Alpaca nella seduta 09:30-16:00.
