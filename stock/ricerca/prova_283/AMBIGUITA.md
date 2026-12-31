# Prova 283: ambiguità chiuse prima di ogni rendimento

Scritto il 31 dicembre 2026 alle 05:45 UTC, prima di ogni calcolo di rendimenti. Le aggiunte successive hanno la loro ora.

## Universo e dati
1. «Azioni ordinarie americane»: società con un numero SEC (`attacca_serie`) che ha depositato un 10-K o un 10-Q nei 540 giorni prima della data (le estere con 20-F o 40-F restano fuori).
2. «Fondi esclusi»: codice di attività 6221 (fondi su materie prime) o nome con ETF, ETN, Fund, ProShares, iShares, SPDR, Index.
3. «Fra le 1.500 più scambiate»: prima si scelgono le azioni ammesse (americane, niente fondi, prezzo almeno 5 $), poi le 1.500 con più dollari scambiati nelle 20 sedute **prima** della data.
   Il prezzo è la chiusura vera dell'ultima di quelle sedute.
4. Una società conta una volta: fra le sue serie (classi, nome vecchio e nuovo) si tiene quella presente nel file FINRA e con più scambi.
5. Simbolo FINRA e simbolo della serie di prezzi si confrontano senza punti e barre.
6. Numero di azioni: frontespizio con `depositato` prima della data FINRA e non più vecchio di 540 giorni; dove manca, `conti/`: prima `CommonStockSharesOutstanding`, poi la media ponderata delle azioni (base).
   Frontespizi senza data di deposito: non si usano. Si usa il documento depositato per ultimo.
7. «Frazionamento dopo l'ultimo numero di azioni»: elenco vero dei frazionamenti di Alpaca già in casa (`dati/p253/frazionamenti.parquet`, 2016-2024), con data ex dopo la data a cui si riferisce il numero e fino alla data FINRA.
8. «`stockSplitFlag`»: campo FINRA non vuoto.
9. Ordine delle uscite (ognuna contata una volta): non in FINRA, senza numero, segno di frazionamento, frazionamento dopo il numero, meno di 1 milione di azioni, rapporto sopra 1, poi 1% più alto e più basso (numero arrotondato di società).
10. Una società fra le 1.500 senza riga FINRA esce (non si mette zero).

## Segnale
11. «Retta nel tempo»: tempo in giorni di calendario dalla prima data; deviazione standard degli scarti con n-1.
12. La 36ª data è la prima con un segnale. «11 sedute dopo»: detta s l'ultima seduta fino alla data di regolamento, il dato è noto alla chiusura di s+11 e si scambia all'apertura di s+12.
    Se la pubblicazione FINRA di una data è più tarda di 11 sedute, si usa quella.
13. Versione C: la soglia dei 10 punti si confronta con l'ultimo peso scelto (non con quello che il conto ha in quel momento).

## Conto e costi (dove sta ogni costo di `stock/README.md`; tutto in `calcolo.py`, funzione `conto`)
14. Prezzo: asta d'apertura vera di SPY (`dati/p234/aste_SPY.parquet`); scarto e slittamento 0 perché è un'asta. Commissione Alpaca 0.
15. 0,0043 $ per quota per lato (aste, misura 193). Tassa SEC 20,60 $ per milione venduto (valore di oggi su tutti gli anni). Tassa FINRA 0,000166 $ per quota venduta, al massimo 8,30 $ per ordine. Registro degli scambi 0,000003 $ per quota per lato.
16. Debito: 6,75% l'anno su 360 giorni sul contante sotto zero. Il ricavato dei corti non lo riduce (con un solo titolo non ci sono mai insieme lunghi e corti).
17. Corti: prestito 3% l'anno sul valore (giorni di calendario su 360); dividendi pagati. Accanto, solo informazione, prestito zero.
18. Dividendi di SPY: da Yahoo (`dati/SPY.csv`), ricavati da «Adj Close» contro «Close», accreditati o addebitati alla data ex.
19. «Contanti fermi agli interessi come in `esame.py`»: i contanti propri rendono il tasso dei buoni del Tesoro a 3 mesi di `contanti.py` (come nell'esame); il ricavato dei corti non rende.
20. Margine: ogni giorno si controlla il minimo (30% sul lungo; sul corto il più alto fra 5 $ a quota e 30%); si contano le violazioni. Adesioni a operazioni volontarie: non ce ne sono su SPY.
21. Quote intere. Si scambia quando cambia il peso scelto e all'apertura della seduta dopo un dividendo (per rimettere il dividendo al peso scelto); fra uno scambio e l'altro il peso si muove con il mercato.
22. Partenza: 10.000 $, comprati all'asta d'apertura del 4/1/2016. Confronto: SPY comprato e tenuto dalla stessa apertura, dividendi reinvestiti, senza costi (più severo per la strategia).

## Lettura
23. «Discesa peggiore non superiore»: discesa massima sulle chiusure giornaliere. «Rende più»: rendimento composto.
24. Due probabilità: (a) di battere lo SPY in Sharpe oltre i contanti; (b) la serie differenza (strategia meno SPY) con lo sconto per le 3 versioni.
25. Segnale rimescolato: si fa scorrere in cerchio la serie dei pesi per seduta dal primo scambio in poi, di un numero di sedute a caso fra 126 e lunghezza meno 126; 100 giri, seme 283.
26. Il confronto con lo SPY «contato dal primo segnale» usa le stesse regole sul tratto dalla prima seduta di scambio del segnale al 31/12/2024.

## Aggiunte del 31 dicembre 2026, 05:59 UTC (dopo i controlli dei dati, prima di ogni rendimento; ora corretta, avevo scritto a stima 06:05)
28. 800 società: restano fra 1.336 e 1.412 per data (mediana 1.378), nessuna data sotto 800.
29. 20 rapporti a caso (seme 283, `dati/p283/ispezione_283.txt`): 1 errore di dato (CFLT 14/4/2022: azioni di prima della quotazione, riferite al 31/12/2020). Fra i 20 più alti: 1 errore
    (AMC 29/11/2019: 75,8 milioni sono la sola classe B, riferiti al 2017). Gli errori a caso non sono più di 2: **nessuna correzione**.
30. Ritardo FINRA: date di caricamento dei file leggibili solo dal 28/7/2023 (35 date): da 7 a 12 sedute, mediana 10; 4 date a 12 sedute (15/11/2023, 30/11/2023, 29/2/2024, 31/10/2024): per quelle si usano 12.
    Calendario pubblico FINRA 2026-2027: sempre 7 sedute. Per il 2017-metà 2023 il ritardo vero non è verificato (l'archivio del sito non è raggiungibile). Si usano 11.
31. Prima di giugno 2021 lo scoperto dei titoli quotati lo pubblicavano le borse, non la FINRA: i numeri di allora nell'interrogazione FINRA sono un archivio caricato dopo.
32. «Fermarsi a meno di 800» e le uscite: «non in FINRA» (in media 50 per data) sono quasi sempre società che hanno cambiato simbolo dopo (la serie di prezzi porta il simbolo nuovo). Nessuna correzione.

33. (06:00 UTC) Primo avvio di `calcolo.py` fermato dal controllo sull'asta di SPY prima di qualunque rendimento: avevo scritto 2.265 sedute, sono 2.264 (tutte con l'asta). Il file delle aste ha
    una riga in più, sabato 20/7/2024, che si ignora. L'asta e l'apertura di Yahoo differiscono oltre lo 0,5% in 2 sedute (oltre l'1% solo il 7/11/2016, dove è sbagliata quella di Yahoo).

## Non verificabile
27. Il registro in git delle regole non è stato letto (vietato dall'incarico): non ho controllato che `REGOLE.md` fosse salvato.
