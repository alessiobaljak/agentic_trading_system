# Scheda I103 — le due classi della stessa azienda

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I103 di
`REGISTRO.md`, lotto 1 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Alcune aziende hanno due classi di azioni con lo stesso diritto agli utili (per esempio GOOGL e GOOG): quando i due prezzi si allontanano
dal loro rapporto solito, poi si riavvicinano. Si compra la classe diventata più economica e si vende l'altra.

* Schultz e Shive, «Mispricing of Dual-Class Shares: Profit Opportunities, Arbitrage, and Trading», *Journal of Financial Economics* 98
  (2010). **Nessuna copia libera trovata** fuori da SSRN e dalla rivista. Letti solo il riassunto
  (https://econpapers.repec.org/RePEc:eee:jfinec:v:98:y:2010:i:3:p:524-549) e frasi di un riassunto di terzi riportate dal motore di
  ricerca (Alpha Architect, https://alphaarchitect.com/dual-class-shares-a-first-class-strategy/, pagina non aperta: «comprare lo scarto
  quando supera il 10% e tenerlo fino alla chiusura», «scarti iniziali dell'1% tenuti fino alla chiusura»).
* **La regola qui sotto è la versione più vicina a quello che si legge**; le soglie e il livello «normale» sono chiusi nella sezione 7.

## 2. La forma

**Nessuna delle quattro senza cambiarla.** La più vicina è la **C** con la copertura data **dall'altra classe** invece che dallo SPY
(come la I71): 2% del conto per lato, al massimo 40 posizioni aperte, ordini all'apertura del giorno dopo.

## 3. Il segnale esatto

* **Le coppie**, fissate prima di guardare i rendimenti: le aziende membri dell'S&P 500 fra il 2016 e il 2024 (`prove/dati/P028_membri.csv.gz`)
  con una seconda classe di azioni ordinarie quotata in una borsa americana (barre di Alpaca) e lo **stesso diritto agli utili per
  azione** (stessi dividendi per azione nell'archivio di Alpaca, e la parità scritta nel bilancio annuale), con un rapporto di conversione
  fisso k (per Berkshire 1 azione A = 1.500 B; altrimenti 1). Elenco da controllare, non deciso: GOOGL/GOOG, FOXA/FOX, NWSA/NWS, UAA/UA,
  DISCA/DISCK, BRK.B/BRK.A, BF.B/BF.A, LEN/LEN.B, VIAB/VIA (poi VIAC/VIACA, PARA/PARAA), CBS/CBS.A, HEI/HEI.A, MKC/MKC.V, BIO/BIO.B,
  LBTYA/LBTYK.
* **Lo scarto** alla chiusura di ogni giorno: g = log(prezzo A / (k × prezzo B)), chiusure rettificate. Il livello normale = la mediana di
  g nei **250 giorni di borsa** prima. x = g − livello normale.
* **Aprire:** se la coppia è chiusa e |x| supera **0,01** (1%), all'apertura del giorno dopo si compra la classe relativamente economica e
  si vende allo scoperto l'altra, 2% del conto ciascuna. Almeno una delle due classi deve essere nell'S&P 500 quel giorno.
* **Chiudere:** alla prima chiusura in cui x cambia segno (lo scarto torna al livello normale), ordini all'apertura dopo; oppure se una
  classe sparisce; oppure il 31 dicembre 2024.
* **Il verso:** comprata la classe economica, venduta la cara.

## 4. I dati

* Prezzi giornalieri e dividendi di Alpaca nel lavoro di GitHub (anche per le classi fuori dall'indice). Nessun caricatore nuovo; l'elenco
  delle coppie si controlla sui bilanci annuali della SEC, a mano o con un programma, prima del calcolo.
* 250 giorni di storia: prime aperture a gennaio 2017.

## 5. La famiglia

**«rimbalzo»** (con la I71: coppie che si riavvicinano).

## 6. La previsione scritta prima (non decide)

Revisore delle idee del 6 dicembre (riga del registro): **prima dei costi il vantaggio è quasi zero** sulle coppie di oggi. Nessun t
stimato.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il livello normale:** lo studio non si legge; misurare lo scarto contro zero (prezzi uguali) terrebbe aperte per anni le coppie dove la
  classe con il voto vale stabilmente di più. Contro la mediana di un anno si scommette solo sul ritorno allo scarto solito: lettura
  prudente.
* **La soglia dell'1%:** la più piccola delle due che si leggono nel riassunto (1% e 10%); fra le grandi americane il 10% non capita quasi
  mai.
* **Nessun limite di tempo** oltre il ritorno, come «tenuto fino alla chiusura» del riassunto.
* **Poche coppie** (una decina al massimo): poche operazioni e un t molto incerto; le classi poco scambiate (BRK.A, BF.A, LEN.B, MKC.V)
  hanno scarti fra denaro e lettera larghi, contati con `p011.costi_per` titolo per titolo.
