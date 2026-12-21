# Prova 288 (BD): F5 con la copertura del contratto della dominanza del Bitcoin (BTCDOMUSDT)

Regole di strategy-scout del 21 dicembre 2026 (giro delle 20:17), **scritte prima di ogni calcolo** (nessun risultato di questa idea è stato visto, nemmeno un grafico).
Idea nuova (numero di coda da dare). Numero di prova provvisorio 288; file da non committare finché la sessione principale non lo fa.

## Da dove viene (il perché forte)
* **Un fatto visto in avanti.** Domenica 20 dicembre F5 −4,23%: le comprate −5,93 punti, le vendute +1,70 (`research/miglioramenti/misure_f5/f5_20dic.md`); lunedì 21 tutte le strategie
  −3/−5% con il mercato delle monete piccole in discesa. Il giorno brutto di F5 è quasi sempre lo stesso: **le monete piccole scendono tutte insieme contro il Bitcoin** e il lato
  comprato (funding basso = posizioni corte affollate, monete deboli) scende più di quanto il lato venduto guadagna.
* **Un dato mai usato.** Binance quota **BTCDOMUSDT**, un perpetuo sull'indice della dominanza del Bitcoin (sale quando le monete piccole scendono più del Bitcoin). Nel registro
  compare solo come moneta «strana» scelta 3 volte dalla prova 103 (`--cerca BTCDOM`: prove 103 e 165, mai come strumento). Esiste sul sito dei dati pubblici dal giugno 2021
  (`data.binance.vision/data/futures/um/monthly/klines/BTCDOMUSDT/1d/`, controllato oggi: 2021-06, 2022-01, 2023-01, 2024-12 rispondono 200; 2021-01 no). È **l'unico strumento di Binance
  che vende «le monete piccole contro il Bitcoin» con un solo ordine**, senza dover vendere 100 monete.
* **Cosa è già chiuso e perché questa è un'altra cosa.** F5N e G1N (prove 86 e 88) scalano i lati perché la somma dei beta sul **mercato medio** sia zero: tagliano le code di 2 punti
  nelle 15 settimane peggiori a costo di 3 punti l'anno, e **spostano pesi dentro F5** (correlazione 0,91-0,93). La prova 101 (RA) ha provato la rotazione fra le monete e il Bitcoin come
  strategia a sé, con un indice costruito da noi, non con il contratto. Il tetto per moneta (61, 152, 187, 282) e gli stop (183, 257, 258) non coprono il fattore comune. Qui **F5 non si
  tocca**: si aggiunge una gamba separata, a costo noto (spese + funding vero del contratto), che guadagna proprio nei giorni in cui le monete piccole scendono insieme.
  Ragione economica: chi paga il premio della copertura è chi vuole restare lungo sulle monete piccole contro il Bitcoin (flussi di speculatori al dettaglio); un portafoglio che già
  prende il premio del funding può comprare questa assicurazione quando costa poco. Letteratura: la copertura del fattore comune è la pratica standard dei portafogli lungo-corto
  (Frazzini-Pedersen 2014 sul beta; Daniel-Moskowitz 2016 sui crolli del momento, che arrivano quando il lato corto sale insieme al mercato).
* **Stima del guadagno** (su 1.000 USDT al 300%): non cerca rendimento ma meno giorni brutti (richiesta del proprietario del 21 dicembre). Se riesce: giorni sotto −4,5% ridotti di
  un terzo senza perdere più di 5% del composto; vale circa 6-8 punti l'anno in discesa meno profonda e più leva sostenibile; probabilità circa 0,3 (la dominanza ha una deriva e un funding
  suoi, e la copertura può costare quanto risparmia). **Atteso circa 3-5 USDT l'anno.** Esito onesto già scritto: «la copertura costa quanto risparmia».

## Dati (da scaricare: nessun calcolo senza)
* BTCDOMUSDT, candele orarie e giornaliere e funding vero (`fundingRate` mensili) dal sito dei dati pubblici di Binance, dal primo giorno disponibile al 31 dicembre 2024.
  Spazio: poche decine di megabyte. Si scarica con lo stesso programma delle altre monete (se il contratto non è nell'universo, un'eccezione scritta nel rapporto). Prima del calcolo
  si scrivono: primo giorno, giorni mancanti, volume medio del contratto (per il limite della grandezza dell'ordine: a 10.000 USDT di conto il peso della copertura non deve superare
  l'1% del volume giornaliero, altrimenti la variante B è fuori dal conto).
* F5T: `giorni_F5_T1_s.csv.gz` della prova 278 (rendimento al giorno di F5 con il filtro e lo stop) e la 282 C (tetto 30%): la base è la stessa della 287.
* Periodo: 2022-2024 (primario, prima del 3 gennaio 2022 serve la storia di 90 giorni della variante B) e dal primo giorno possibile del 2021 (secondario). Solo fino al 31 dicembre 2024.

## Strategia
Il riferimento è F5T come nella 287 (278 + tetto 282 C), senza copertura. La gamba di copertura: **long BTCDOMUSDT** (compra la dominanza = vende le monete piccole contro il Bitcoin),
valore nozionale = quota *h* del valore del conto, rivista ogni giorno alle 00:00 UTC con ordine a mercato all'apertura del giorno dopo il segnale; il conto vero non ha altro cambiamento.
Costi: 0,05% a mercato più scarto 0,02% (contratto non BTC/ETH/SOL) sul volume scambiato; funding vero del contratto (positivo o negativo) sul valore tenuto; stress: scarto triplo.

## Le 3 varianti (fissate qui; *h* in quota del valore del conto, non dell'esposizione di F5)
* **A, 10% fisso**: h = 0,10 ogni giorno (assicurazione piccola).
* **B, 25% fisso**: h = 0,25 ogni giorno.
* **C, a beta stimato**: ogni giorno h = −β, tagliato fra 0 e 0,40, dove β è la pendenza della retta fra il rendimento giornaliero di F5T (variabile da spiegare) e quello giornaliero di
  BTCDOMUSDT (spiegante) sugli ultimi 90 giorni chiusi (stima nota prima, i giorni vanno fino alla chiusura del giorno prima). β negativo (F5 perde quando la dominanza sale) → copertura lunga.
  Se β ≥ 0, h = 0.
Non si cercano altre quote o finestre: sono 3 varianti e basta. Riferimento (non è variante): F5T senza copertura.

## Cosa si scrive per ogni variante e per il riferimento (2022-2024 e dal 2021)
Rendimento di ogni anno composto, Sharpe dei giorni, deviazione di un giorno, **numero e quota dei giorni sotto −4,5% e sotto −3%**, peggior giorno, discesa più grande, stop, spese e funding della
gamba (in punti l'anno separati), rendimento della gamba da sola (non come strategia: per sapere quanto costa l'assicurazione), correlazione della gamba con F5T nel 5% dei giorni peggiori di
F5T (descrizione: deve essere negativa, altrimenti la copertura non copre), differenza giornaliera contro il riferimento con t robusto (28 ritardi e settimanale).

## Cancello zero contro F5 e G1
È F5T più una gamba separata: quota sullo stesso lato 100% per costruzione sulle monete di F5, correlazione dei rendimenti giornalieri con il riferimento attesa sopra 0,95 e scritta. Non è una
strategia nuova e non una compagna: se passa entra accanto a F5T e non al suo posto. La **gamba da sola** si confronta con F5 (correlazione per rango del rendimento giornaliero con quello di F5)
e con G1 e dice se è un vero «contro»: rango molto negativo = vera copertura, vicino a zero = non copre.

## Quando passa (con le regole scritte ora)
Una variante passa se, sul 2022-2024 e dal 2021: (1) il composto è almeno il 95% di quello del riferimento; (2) i giorni sotto −4,5% sono al massimo 0,75 volte quelli del riferimento
(con meno di 4 giorni nel riferimento: non valutabile, non passa) e la deviazione di un giorno e la discesa più grande non peggiorano, senza tolleranza; (3) ogni anno positivo; (4) con scarto
triplo il composto resta almeno il 90% del riferimento (anche il riferimento a scarto triplo); (5) Sharpe non più basso del riferimento; (6) la correlazione della gamba con F5T nei giorni
peggiori è negativa. Le 3 varianti entrano nel conto delle famiglie (`asticella.esame`). Se passano più varianti vale la più piccola (A prima di C prima di B). L'esame ufficiale
(Sharpe corretto 0,80, t, ogni anno positivo) si scrive accanto, come numero in più, non come condizione. Esito possibile e da scrivere: «la copertura costa quanto risparmia».
Il periodo chiuso (dal 1° gennaio 2025) non si tocca.

## Cosa si consegna
Tabella delle 3 varianti e del riferimento, i giorni di F5T sotto −4,5% con il rendimento della gamba in quei giorni (elenco, 2022-2024), costo dell'assicurazione in punti l'anno,
scrittura del limite: il bot oggi non tiene un contratto di indice (se passa, serve un ordine nuovo nel percorso degli ordini: revisore e ok del proprietario). Registro varianti
`research/trials/duecentottantottesima.csv`; nomi `288_A_10`, `288_B_25`, `288_C_beta`, `288_rif`.

## Chiuso prima del calcolo (sessione principale, 21 dicembre 2026, 21:05 UTC; verifica in `verifica_duecentottantottesima.md`)
Le dieci scelte della verifica sono accettate tutte, prima di vedere qualunque rendimento, e le quattro domande si chiudono così:
* l'ordine di preferenza «A prima di C prima di B» vuol dire A, poi C, poi B;
* lo stop guarda il conto intero (F5 con la tendenza più la gamba), ora per ora; allo scatto si chiude anche la gamba, che resta ferma finché F5 è fermo (il bot non
  ha ancora lo stop del conto con un contratto di indice: limite scritto);
* «ogni anno positivo» vale anche per il 2021 così com'è (la gamba parte il 22 giugno, la C il 20 settembre);
* le quote 10%, 25% e quella dal beta non si cercano di nuovo e nessuna variante si rifà con una quota più piccola (oggi il limite dell'1% del volume non è superato).
**Nota sul periodo chiuso**: in verifica il primo conteggio ha letto per errore i file di BTCDOMUSDT già sul disco per il 2025-2026, stampando solo l'ultima data e il
numero di righe, nessun prezzo né rendimento (verifica, punto «Dati»); i conteggi sono stati rifatti fino al 31 dicembre 2024. Il codice della prova taglia ogni serie
al 31 dicembre 2024 (`vault.ore_sviluppo` e il taglio di `risultati_prima/giorni_G1.csv.gz` al giorno 20088).
