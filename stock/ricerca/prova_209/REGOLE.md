# Prova 209: comprare dopo l'annuncio di un frazionamento (4 versioni)
Regole scritte il 28/12/2026 (cercatore di idee), prima di ogni calcolo. Nessun rendimento guardato: contati solo i frazionamenti nei file dei prezzi e la presenza dei comunicati.

## Idea e chi paga
La società fraziona le azioni di solito dopo una forte salita e quando si aspetta di non tornare indietro. Chi vende subito dopo l'annuncio pensa «è solo un taglio della torta» e regala il segnale: il prezzo continuerebbe a salire nei mesi dopo. In più arrivano i piccoli compratori.
* A favore: Ikenberry, Rankine e Stice 1996, *JFQA* (+7,9% oltre il confronto nel primo anno, https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/what-do-stock-splits-really-signal/46D1B882F218BBED33C37FA9C4ED1709 ); Ikenberry e Ramnath 2002, *Review of Financial Studies* (+9%, https://ideas.repec.org/a/oup/rfinst/v15y2002i2p489-526.html ); nota di Bank of America 2024 (+25% contro circa +12% dell'S&P 500 nei 12 mesi; la banca stessa dice che parte è tendenza: https://fortune.com/2024/05/24/nvidia-stock-split-10-for-1-nvda-share-outlook-beating-sp500/ ).
* **Contro, forte**: uno studio del 2017 (1975-2011) non trova più la deriva nel 2000-2011, e nessuna fra le società grandi che frazionano spesso (https://acfr.aut.ac.nz/__data/assets/pdf_file/0005/105476/89582-Splits-Longrun-2017.pdf , letto solo il riassunto della ricerca web: la pagina risponde 403; autori da controllare). Boehme e Danielsen 2007: dopo la data del frazionamento non resta niente.
* Video (due ricerche): solo interviste a Jared Woodard di Bank of America (https://www.youtube.com/watch?v=s5lzMYg67fA), nessuna regola completa.

**Parentela**: prova 20, famiglia «frazionamento» (36 versioni): entrata **attorno al giorno del frazionamento** (da 5 sedute prima), tenute 5-63, 70 casi fra le 500; Sharpe massimo 0,34, mediana −0,04. Domanda nuova: entrare **all'annuncio** (circa un mese prima) e tenere **un anno**, su tutte le società con abbastanza scambi. La 109 (raggruppamenti) è il lato opposto; la 46 non ha l'annuncio.

## Dati (controllati il 28/12/2026)
1. **Eventi**: file Alpaca in casa `ricerca/dati/alpaca_*_1Day_2015-01-01_2024-12-31_{raw,all}.csv.gz` (volume zero buttato). Frazionamento diretto = giorno in cui il rapporto grezzo/aggiustato del giorno prima diviso quello del giorno sta entro l'1,5% da {1,5; 2; 3; 4; 5; 6; 7; 8; 10; 15; 20; 25; 50}, con il prezzo (rimesso in scala) che si muove meno del 20%. Contati 174; con prezzo grezzo almeno 20 $ e controvalore mediano di 63 sedute almeno 20 milioni, **123** (2016-2024: 9, 13, 8, 7, 15, 16, 17, 9, 29). Di questi 96 con la società legata da `ricerca/legame.py`.
2. **Società**: `legame.attacca()`; per chi manca, l'elenco simbolo-numero SEC, accettato solo se il nome nel documento coincide. I fondi quotati si escludono.
3. **Data dell'annuncio**: ricerca nel testo dei depositi SEC, `https://efts.sec.gov/LATEST/search-index?q="stock split"&forms=8-K&ciks=<10 cifre>&dateRange=custom&startdt=<data del frazionamento − 200 giorni>&enddt=<data del frazionamento>` (User-Agent «ricerca-azioni contatto@example.com», 2 richieste al secondo). Prova su 30 a caso: **28 trovati**, mediana 33 giorni prima. **Annuncio** = il primo documento trovato (8-K o allegato) in cui, entro 300 caratteri da «stock split», c'è il rapporto (per esempio «4-for-1», «four-for-one») uguale al fattore visto nei prezzi. Senza, l'evento si scarta e si conta. L'ora esatta si legge da `dati/p184/depositi.parquet` (colonna `utc`, stesso numero di deposito), solo per i controlli.
4. Attesi circa 100-130 annunci operabili (stima).

## Universo, segnale, entrata, uscita
* Segnale: l'annuncio, noto alla data di deposito.
* **Entrata: chiusura della prima seduta dopo il giorno di deposito** (nessun dubbio sull'ora).
* Operabile alla chiusura della seduta di deposito: prezzo grezzo almeno 20 $, controvalore mediano di 63 sedute almeno 20 milioni. Se no, l'operazione si perde.
* Titolo sparito prima dell'uscita: venduto all'ultimo prezzo.

| Versione | Entrata | Uscita |
|---|---|---|
| **V0 fissata** | prima seduta dopo il deposito | 252 sedute |
| V1 | idem | 63 sedute |
| V2 | idem | chiusura del giorno del frazionamento (la data è già annunciata) |
| V3 | chiusura del giorno del frazionamento | 252 sedute |

## Conto e spese
10.000 $, frazioni di quota, niente debito né corti. Posizioni a pesi uguali, **al massimo 10% l'una**, il resto in SPY; si ribilancia quando entra o esce qualcuno o se un peso si scosta di oltre un quarto. Spese per lato: 0,05% sui titoli, 0,02% sullo SPY, tassa SEC 0,00206% sulle vendite; accanto 0,10% sui titoli. Ordini normali vicino alla chiusura.

## Controlli prima dei rendimenti (se uno fallisce ci si ferma e si scrive)
1. 25 annunci a caso letti nel documento: almeno 22 sono davvero il primo annuncio di quel frazionamento (non una clausola di un contratto, non uno vecchio). Un annuncio «chiederemo ai soci di votare» vale come annuncio.
2. Almeno **70 operazioni** nella V0 e almeno 7 anni con una posizione: sotto, «non misurabile».
3. Nessuna riga dal 2025; nessuna entrata prima del deposito.
Limiti da scrivere: gli eventi nascono dai frazionamenti **eseguiti** (gli annunci poi ritirati, rarissimi, mancano); gli annunci del 2024 eseguiti nel 2025 mancano.

## Esame e lettura, scritti prima (dal primo ingresso possibile al 31/12/2024)
`esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)` (`ricerca/prova_001/esame.py`). La **V0** passa solo se valgono tutte:
1. rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. più dello SPY in almeno tre quarti degli anni (arrotondati per eccesso);
3. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (Sharpe sopra quello dello SPY; serie differenza), come in `prova_190/prova.py`;
4. con 0,10% per lato batte ancora lo SPY;
5. tolti i 3 titoli migliori il rendimento in più resta positivo;
6. **è il frazionamento e non la tendenza**: 200 giri (seme 209), stesse date, al posto di ogni titolo uno a caso fra quelli operabili quel giorno nello **stesso decimo di rendimento dei 12 mesi prima** (almeno 126 sedute di storia) e con controvalore da metà al doppio. Il rendimento della V0 supera il 95° centile.
Accanto, senza peso: MTUM al posto dello SPY; V0 senza i dieci titoli più grandi; guadagno medio per operazione oltre lo SPY con l'errore; esame intero (anni, t robusto). V1-V3 si riportano e non sostituiscono la V0.

## Periodo chiuso
Una volta sola, per la V0, stesso codice, solo dopo il PASS scritto di backtest-auditor. La prova 20 sta fra quelle aperte il 17 dicembre (versione non di questa famiglia): si scrive nel registro accanto.

## Stima (non misura) e cosa la farebbe fallire
+2 punti l'anno sopra lo SPY se la deriva c'è ancora; probabilità di passare **0,08**. Fallisce se: l'effetto è sparito dopo il 2000 come dice lo studio del 2017; è solo tendenza (condizione 6, la più probabile); il guadagno viene da pochi nomi (NVIDIA, Tesla, condizione 5); il 2022, quando i frazionati del 2021 sono crollati, rompe la discesa (condizione 1).

## Aggiunta del 28/12/2026, dopo il primo controllo e prima di ogni rendimento
Il controllo 1 si è fermato a 21 primi annunci su 25 (ne servivano 22): la società a volte annuncia prima in una **proposta ai soci**, o in un 8-K che non dice il rapporto. La lettura del controllo resta la più severa («primo annuncio pubblico»): non si cambia il controllo, si corregge la ricerca dell'annuncio.
1. **Documenti cercati**: 8-K e allegati, più PRE 14A, DEF 14A e DEFA14A, stessa ricerca e stessi 200 giorni prima del frazionamento; parole «stock split» oppure «forward split» oppure «split of».
2. **Annuncio** = il primo documento in cui, entro 300 caratteri dalle parole del frazionamento, c'è **o** il rapporto uguale al fattore visto nei prezzi, **o** una frase che dice che lo si vuole fare (approved, declared, announced, intends, plans, proposal, proposed, request, seek). Non vale se nelle stesse 300 lettere c'è una formula da contratto (in the event of, any stock split, adjusted for, equitably adjust, similar transaction, recapitalization) e manca il rapporto; non vale se il testo parla di un raggruppamento (reverse).
3. Un documento depositato il giorno del frazionamento o dopo non è un annuncio: l'evento si scarta e si conta.
4. **Controllo 1 rifatto su 25 eventi nuovi** (seme 2092, presi fra quelli non letti la prima volta; se sono meno di 25 si completa con i vecchi), stessa soglia: almeno 22. In più i 4 casi sbagliati della prima volta (SSNC, MCHP, DXCM, GME) devono risultare giusti in almeno 3 casi su 4.
5. Se fallisce ancora, la 209 si chiude come «non misurabile» e non si riapre.
Tutto il resto (versioni, conto, spese, sei condizioni) non cambia.
