# Prova 15: Il premio del mese del dividendo (regole scritte prima del calcolo, 12 dicembre 2026)

## L'idea e il perché
Le azioni rendono di più nei mesi in cui ci si aspetta che paghino il dividendo, e il mese si prevede da quello dell'anno prima (Hartzmark e
Solomon 2013, *Journal of Financial Economics* 109, «The dividend month premium»; gli autori lo spiegano con la domanda di chi compra prima del
pagamento, non con un rischio). Chi perde dall'altra parte: chi vende prima dello stacco senza guardare il calendario. Si comprano le azioni che hanno
staccato un dividendo nello stesso mese l'anno prima e si vendono allo scoperto quelle che non l'hanno fatto: in pari, quindi guadagna anche con la
borsa in discesa; 12 cambi l'anno, costi bassi. Dato mai usato (le date di stacco). Somiglia alla prova 5 (utili) solo per l'idea di prevedere il
calendario dall'anno prima: famiglia diversa. Su dati vecchi (dal 1927) l'effetto era forte; oggi si prova. Non è nel registro (cercato: «dividendo»,
«Hartzmark», «stacco»).

## Il calcolo esatto
* Date di stacco (ex-date) dei dividendi in contanti, 2015-2024, per i simboli dell'universo: fonte 1 l'API «corporate actions» di Alpaca [da
  verificare che sia nel piano gratuito]; fonte 2, se manca, il rapporto fra prezzo non aggiustato («raw») e aggiustato («all») del giorno: un salto del
  rapporto che non sia un frazionamento è uno stacco. Si scrive la fonte usata e la quota di titoli con almeno uno stacco.
* Universo: `universo_mensile(500)` del mese; rendimenti con prezzi aggiustati («all»).
* Alla chiusura dell'ultimo giorno di borsa del mese M−1, per ogni titolo con almeno 13 mesi di storia: **atteso** se nello stesso mese di calendario
  dell'anno prima ha avuto almeno uno stacco; **non atteso** se non ne ha avuto nessuno in quel mese.
* Lunghi: tutti gli «attesi»; corti: tutti i «non attesi»; pesi uguali dentro ogni lato (0,5 e 0,5). Entrata alla chiusura dell'ultimo giorno di
  M−1, uscita alla chiusura dell'ultimo giorno di M; si scambia solo il cambio di peso.

## Le varianti (tutte e sole queste, famiglia «premio del mese del dividendo»)
1. Come sopra (tutti). 2. Solo pagatori regolari: attesi quelli con stacco nel mese M sia l'anno prima sia due anni prima; corti quelli senza stacco in
nessuno dei due. 3. Come 1 ma con la finestra ritardata di un mese (dalla fine di M a quella di M+1): controllo che non sia un'altra stagionalità; si
registra come variante e deve passare l'esame anche lei per valere, ma serve soprattutto come controllo.

## I costi
Per lato, per ogni cambio di peso: 0,02% sulle 100 azioni più scambiate, 0,05% sulle altre (`stock/README.md`; costo pieno anche alla chiusura,
senza sconto d'asta); tassa SEC sulle vendite; prestito 3% l'anno sul valore corto per i giorni di calendario; i dividendi dei corti sono già nei prezzi
aggiustati.

## L'esame
* Rendimenti giornalieri netti (pesi lasciati andare dentro il mese), 2016-2024 (prima decisione a inizio 2017: servono 13 mesi). Niente sconto per le prove
  (11 dicembre 2026; scelta 3 di `prova_001/VERIFICA.md`): probabilità che lo Sharpe sia sopra 0 sui giorni efficaci (ritardi di 20 giorni, controllo a 65)
  almeno **0,80**; accanto, non per il verdetto, contando tutte le famiglie.
* Anni solari positivi **tutti**; t robusto (ritardi di 20 giorni) **almeno 3** (con 96 mesi è l'ostacolo vero: lo si dice senza cambiare la soglia).
* Sharpe più alto dello SPY tenuto (probabilità 0,80) **e** beta verso lo SPY fra −0,3 e +0,3. Si scrivono: rendimento annuo, Sharpe, discesa più grande,
  beta, alfa con il suo t, giorni in guadagno, 5 anni peggiori, 2020-2024 a parte, risultato senza costi.
* Passa una variante solo se soddisfa tutto; ogni variante si registra, anche fallita.

## Il periodo chiuso (scritto prima)
Resta chiuso (`stock/VAULT.md`). Si apre una volta sola per la variante che passa esame e revisione, con lo stesso codice: dal 1° gennaio 2025 rendimento
netto positivo, Sharpe almeno metà di quello di sviluppo, discesa più grande non oltre 1,5 volte, Sharpe sopra lo SPY, beta fra −0,3 e +0,3.

## Cosa si consegna
`RISULTATI.md`, `varianti.csv`, `prova.py`, serie in `risultati/`, `date_stacco.csv`, `VERIFICA.md` scritto prima. **Dato che serve**: le date di stacco
(vedi sopra); se Alpaca non le dà gratis e il rapporto raw/aggiustato non basta, si scrive che il dato manca e quanto costa.
