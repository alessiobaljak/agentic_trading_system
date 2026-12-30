# Prova 251: letture scelte

Scritto il 30 dicembre 2026 alle 19:30 UTC, **prima di ogni rendimento** (nessun rendimento calcolato o guardato).

## Dati
1. Comunicati: `dati/p184/depositi.parquet` (tutto `submissions.zip` della SEC, file aggiuntivi compresi, solo moduli «8-K» con voce 2.02, fino al 31/12/2024). Niente «8-K/A». Ora di arrivo in ora universale, portata a New York; controllo su 20 pagine della SEC.
2. SIC: `dati/p184/settori.csv` (codice di oggi: limite già scritto nelle regole).
3. Barre: `dati/p176d_barre.parquet` (giornaliere Alpaca per società, comprese le uscite dalla borsa, volume zero già tolto; `correggi()` applicata; simboli = ultimo nome della società). L'elenco dei simboli con cui fu costruito è più largo di quello dell'elenco di Alpaca; la copertura delle uscite è stata controllata a campione.
4. Società di ogni serie: `legame.impronte` + `legame.scegli` sulle serie del pannello (codice `prova_214/dati.lega`).
5. «Azioni ordinarie americane»: fuori fondi, privilegiate, diritti, unità e certificati di deposito esteri (filtro dei nomi `vietati()`); dentro solo società con un 10-K o 10-Q nei 18 mesi prima (`dati/depositi_sec`), e solo serie con società riconosciuta. Più classi della stessa società: la più scambiata.
6. Le «1.000 più scambiate nei 63 giorni prima» e il prezzo di almeno 5 $ (prezzo grezzo) si leggono alla chiusura di D-3; le «100 più scambiate» (scarto 0,02%) nello stesso momento.
7. SPY: `dati/SPY.csv` (rendimento totale Yahoo). Contanti: `contanti.py`.

## Segnale
8. «Stesso trimestre»: ogni comunicato con giorno di reazione R genera una data prevista D = primo giorno di borsa da R + 364 giorni di calendario. Un comunicato per trimestre: si scarta un 8-K 2.02 entro 45 giorni di calendario dal comunicato tenuto prima (vale anche per i vicini).
9. Giorno di reazione: stesso giorno se arriva prima delle 16:00 di New York di un giorno di borsa (anche nei giorni a chiusura anticipata), altrimenti il giorno di borsa dopo.
10. «La società non deve aver già pubblicato nel trimestre»: nessun 8-K 2.02 della società (anche quelli scartati al punto 8) con giorno di reazione negli ultimi 45 giorni, né arrivato prima delle 9:30 di D-2 (noto quando si manda l'ordine).
11. P: somma, sui giorni **distinti** in cui ha pubblicato almeno un vicino, del rendimento chiusura su chiusura **della società del caso** meno quello dello SPY (lettura alla lettera). Finestra: giorni di reazione da D-45 (calendario) a D-3 compreso.
12. Vicini: altre società dell'universo di quel giorno (D-3) con le stesse prime 3 cifre del SIC; almeno 2 società distinte.
13. «Casi dei 90 giorni prima»: casi con il loro D-3 nei 90 giorni di calendario prima, giorno corrente escluso; almeno 50 casi per avere le soglie. Lungo se P è minore o uguale al quinto basso, corto se maggiore o uguale al quinto alto.

## Conto
14. Periodo del conto: 3 gennaio 2017 - 31 dicembre 2024, partenza 10.000 $ già nello SPY alla chiusura del 30 dicembre 2016; entrate dal 3 gennaio 2017. SPY di confronto comprato e tenuto, senza costi. Uscite oltre il 2024: caso non aperto.
15. Peso di una posizione: 4% (V1) o 2% (V2, V3) del conto alla chiusura prima dell'entrata. Una posizione occupa il posto fino alla chiusura di D+1 (il posto si libera dal giorno dopo). Stessa società già in mano: si salta. Posti pieni: entrano i P più estremi.
16. V1: lo SPY è tutto il resto; si vende all'apertura per comprare e si ricompra alla chiusura di uscita (con scarto e tasse). La posizione non supera mai lo SPY disponibile (niente debito).
17. V2: lo SPY si riporta al 100% del conto a ogni chiusura (costi sul solo scostamento). V3: senza SPY; rende il tasso dei buoni il conto meno il valore dei lunghi; il ricavato dei corti non rende e non riduce niente.
18. Corti: quote intere sul prezzo grezzo di apertura; se la quota costa più del 2% del conto il corto è «impossibile» e il posto resta libero per il successivo. Il dividendo è nel prezzo corretto (il venduto lo paga).
19. Senza apertura il giorno di entrata: caso saltato. Senza prezzo il giorno di uscita (sospesa, uscita dalla borsa): ultimo prezzo noto.
20. Segnale rimescolato: P permutato fra i casi (quelli con 2 vicini e non già pubblicati) con D nello stesso mese; soglie e scelta rifatte; 200 giri, seme 251. «Al massimo 5 su 100» = al massimo 10 giri su 200.
21. Criterio 2b: la serie V1 - SPY senza togliere i contanti (la differenza li toglie già). Versioni per lo sconto: le tre di questa prova.
22. Anni in perdita «col guadagno composto oltre gli interessi»: composto del conto dell'anno meno composto dei contanti dell'anno (accanto anche quello dell'esame, composto dei rendimenti in più).

## Dove sta ogni costo di `stock/README.md` (file `prova.py`, funzione `conto`)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | niente da togliere |
| Tassa SEC 20,60 $ per milione venduto (valore di oggi su tutti gli anni, prudente) | `tasse()`, su ogni vendita di azioni e SPY, corti compresi |
| Tassa FINRA 0,000166 $ per azione, al massimo 8,30 $ | `tasse()` |
| Scarto per lato 0,02% (100 più scambiate e SPY), 0,05% le altre | prezzo di acquisto × (1+s), di vendita × (1−s) |
| Aste (0,0043 $ per azione) e fuori seduta 0,10% | non si usano: apertura e chiusura con lo scarto |
| Prestito dei corti 3% l'anno (su 360, giorni di calendario); accanto 0% come informazione | interessi di ogni giorno |
| Dividendi | prezzi corretti (tutti); SPY da Yahoo |
| Debito 6,75% l'anno su 360 sui lunghi oltre il 100%, senza compensare col ricavato dei corti; accanto compensato come informazione | interessi di ogni giorno |
| Margini (lunghi 25%, SPY 30%, corti il più alto fra 5 $ a quota e 30%; sotto 5 $ fra 2,50 $ e 100%) | controllo di ogni chiusura, violazioni contate |
| Corti: niente fondi quotati | filtro del punto 5; il segno di prestabilità di allora non c'è nei dati |
| Base 10.000 $ | `BASE` |
