# Prova 281: letture scelte prima di ogni rendimento

Scritte il 31/12/2026 alle 04:55 UTC, prima di calcolare rapporti e rendimenti.

## Dati e universo
1. Codice della 280 riusato per date di ribilanciamento, filtri dell'universo (serve la società legata; fuori fondi, strumenti non ordinari, ricevute estere; scartate le serie col nome diverso dalla società, lettura 21b della 280),
   un titolo sotto due nomi una volta sola. L'universo si rifà con il legame fra serie e società di oggi (`dati/legame_serie.parquet`, 04:47). Cade solo il filtro sul numero di azioni. I dati si leggono al giorno prima del ribilanciamento.
2. «Il codice della SEC» della fermata è il CUSIP dei file delle mancate consegne legato alla serie (`dati/p280/legame_cusip.parquet`). La fermata: per ogni anno, quota delle serie entrate nell'universo in quell'anno senza nessun CUSIP legato.
   Accanto, più severo e solo come informazione: quota senza nessuna riga della SEC in quell'anno.
3. Volume grezzo di ogni giorno: `dollari` diviso il prezzo medio grezzo (`vw_a * c_r / c_orig` del pannello di origine); per le serie aggiunte dalla prova 272 il volume grezzo scritto nel loro file.
4. «60 sedute che finiscono con la metà mese»: le ultime 60 sedute del calendario dello SPY fino al 15 (prima metà) o a fine mese (seconda). Somma dei volumi diviso 60; i giorni senza barra valgono zero.
   I volumi si portano nelle azioni di fine metà mese con i soli frazionamenti avvenuti dentro la finestra (`dati/p253/frazionamenti.parquet`, col simbolo della serie e con quello del file SEC); le quantità SEC lo sono già (codice della 280).
5. «Almeno 60 sedute di storia»: la serie deve avere almeno 60 barre fino alla fine della metà mese, così la finestra del volume è intera (niente volume di pochi giorni dopo una quotazione).
6. Il primo ribilanciamento è il primo in cui le 60 sedute esistono (le barre partono dal 2016). Prima il conto è solo SPY. Nessun dato dopo il 31/12/2024; l'ultima metà mese nota è la seconda di novembre 2024.
7. Versione C: «primi 50 in tutte e due le ultime metà mese note» usa la classifica di ogni ribilanciamento col suo universo; fra i titoli che passano si prendono i primi 10 per rapporto di oggi.

## Conto (scritte prima, si applicano dopo il primo passo)
8. SPY riportato al 100% del conto a ogni ribilanciamento. Ogni corto vale il 3% (1,5%) del conto al momento dell'apertura, in quote intere; IWM comprato per la stessa somma effettiva, legato a quel posto e venduto quando il posto si chiude. Chi resta non si tocca.
9. Ordini all'asta di chiusura del giorno del ribilanciamento. Prezzo: asta di chiusura grezza; se manca, chiusura della barra (si conta). SPY e IWM: chiusure di Yahoo con dividendi (`dati/SPY.csv`, `dati/yahoo_IWM.csv`); titoli: chiusure corrette (tutte, dividendi compresi) passate da `correggi()`.
10. Una serie che non ha più barre si chiude alla seduta dopo l'ultima, al suo ultimo prezzo (si conta). Un buco temporaneo si valuta all'ultimo prezzo. Titolo scelto senza barra il giorno dell'ordine: posto vuoto (si conta).
11. Margine ogni giorno (corti sotto 5 $: il più alto fra 2,50 $ a quota e 100%; da 5 $: fra 5 $ a quota e 30%; fondi comprati 30%). Sotto il minimo: si chiudono tutti i corti e l'IWM alla chiusura, e poi SPY quanto serve (si conta).
12. Segnale rimescolato: a ogni ribilanciamento, per ogni titolo scelto se ne estrae uno (senza ripetizioni) dall'universo dello stesso quinto di volume; seme 281, 100 giri. Vale anche se allunga il giro dei titoli.
13. Criterio 2: primo numero `probabilita_di_battere_lo_spy` di `esame`; secondo numero la probabilità con lo sconto della serie differenza (strategia meno SPY), con `sharpe_versioni` delle tre serie differenza. Criterio 4: `giudizio(esame(serie, SPY, contanti, sharpe delle tre versioni oltre i contanti, 3))`.
14. «Più dello SPY con discesa non peggiore»: rendimento totale composto e discesa massima dal 4/1/2016, SPY comprato alla prima chiusura e tenuto senza spese.

## Aggiunte
* Controllo dei 20 rapporti più alti: fatto fra le 04:57 e le 05:02 UTC, prima di ogni rendimento, ma scritto qui alle 05:32, dopo i rendimenti. Esito: nessuno dei 20 è un errore dei quattro tipi indicati (frazionamento, simbolo passato a un'altra società,
  ricevuta estera, volume di pochi giorni dopo una quotazione); nessuna correzione. Dubbi lasciati dentro: WSC 1/7/2020 (11,5 milioni sotto il simbolo provvisorio «WSCZZZZ», giorno della fusione) e PRMB 12-13/11/2024 (fusione): righe vere della SEC, sono 2 casi.
* Scritta alle 05:32, dopo i rendimenti (solo informazione): «quel giorno erano sulla lista delle soglie» è la lista con la data del giorno dell'ordine (Nasdaq, NYSE, NYSE Arca, NYSE American; manca Cboe).

## Dove sta ogni costo del README
| Costo | Nel calcolo |
|---|---|
| Commissione Alpaca | 0 |
| Tassa SEC 20,60 $ per milione | su ogni vendita (apertura dei corti, vendite di SPY e IWM), valore di oggi per tutti gli anni |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | su ogni vendita |
| 0,0043 $ per azione per lato (aste, misura 193) | su ogni ordine di titoli, SPY e IWM |
| Scarto in asta | 0; accanto, informazione, 0,05% per lato |
| Prestito 3% l'anno | sul valore dei corti di ogni sera, giorni di calendario su 360; accanto 0% e 25% |
| Debito 6,75% l'anno su 360 | su (SPY + IWM - conto) quando positivo; il ricavato dei corti non lo riduce; accanto compensato |
| Dividendi | dentro le chiusure corrette (SPY e IWM incassati, corti pagati) |
| Adesione a operazioni volontarie 100 $ | zero: i corti non aderiscono e SPY/IWM non ne hanno |
| Margine | lettura 11 |
| Contanti | il conto non tiene contanti fermi; l'esame si fa oltre gli interessi (`contanti.py`) |
