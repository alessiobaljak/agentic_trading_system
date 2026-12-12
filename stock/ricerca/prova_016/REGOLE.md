# Prova 16: Vicino al massimo dell'anno fra le azioni, in pari (regole scritte prima del calcolo, 12 dicembre 2026)

## L'idea e il perché
Le azioni vicine al massimo delle 52 settimane continuano a salire, quelle lontane a scendere: chi guarda il massimo come punto di riferimento vende
troppo presto le vincenti e tiene troppo le perdenti (George e Hwang 2004, *Journal of Finance* 59, «The 52-week high and momentum investing»; spiega
la tendenza meglio del rendimento degli ultimi 12 mesi). Chi perde dall'altra parte: chi vende «per prendere il guadagno» vicino al massimo. **A mese,
lunghi e corti in pari**: guadagna anche in discesa; il rischio vero è il rimbalzo violento dei perdenti dopo un crollo (2009, 2020): si guarda.
Diversa dalla tendenza fra settori (prova 11, 12 fondi, fallita): azioni singole, segnale diverso; ragione per riprovare una tendenza: azioni
singole, costi veri, 2016-2024. Non è nel registro (cercato: «George», «Hwang», «massimo», «tendenza»).

## Il calcolo esatto
* Universo: `universo_mensile(500)`; barre giornaliere aggiustate «all» (`giornalieri_universo(500)`).
* Alla chiusura dell'ultimo giorno di borsa del mese, per ogni titolo con almeno 252 giorni di storia: rapporto = chiusura aggiustata / **massimo
  delle chiusure aggiustate degli ultimi 252 giorni** (compreso quel giorno). Più vicino a 1, più forte.
* Lunghi: i 50 col rapporto più alto; corti: i 50 col più basso (parità: alfabetico); pesi 0,5/50. Entrata all'**apertura del giorno di borsa dopo** il
  segnale (si salta un giorno: scelta fissa), uscita all'apertura del giorno dopo l'ultimo giorno del mese successivo.
* Rendimento giornaliero = media pesata dei titoli tenuti; i pesi dentro il mese si lasciano andare.

## Le varianti (tutte e sole queste, famiglia «vicinanza al massimo dell'anno»)
1. 50 lunghi / 50 corti. 2. 100 lunghi / 100 corti. 3. Come 1 con il massimo dei **126 giorni** (mezzo anno).

## I costi
Per lato, sui soli cambi di peso: 0,02% sulle 100 azioni più scambiate e 0,05% sulle altre (`stock/README.md`; nessuno sconto d'asta, si entra
all'apertura); tassa SEC sulle vendite; prestito 3% l'anno sul valore corto per i giorni di calendario; dividendi già nei prezzi.

## L'esame
* Rendimenti giornalieri netti, da gennaio 2017 (servono 252 giorni) al 2024. Niente sconto per le prove (11 dicembre 2026; scelta 3 di
  `prova_001/VERIFICA.md`): probabilità che lo Sharpe sia sopra 0 sui giorni efficaci (ritardi di 20 giorni, controllo a 65) almeno **0,80**; accanto,
  non per il verdetto, contando tutte le famiglie.
* Anni solari positivi **tutti**; t robusto (ritardi di 20 giorni) **almeno 3**.
* Sharpe più alto dello SPY tenuto (probabilità 0,80) **e** beta verso lo SPY fra −0,3 e +0,3. Si scrivono: rendimento annuo, Sharpe, discesa più grande,
  beta, alfa con il suo t, giorni in guadagno, 5 anni peggiori, 2020-2024 a parte, risultato senza costi.
* In più (lezione delle prove 1 e 2, gli anni brutti): i mesi peggiori e il rendimento di marzo-maggio 2020 e del 2022 a parte.
* Passa una variante solo se soddisfa tutto; ogni variante si registra, anche fallita.

## Il periodo chiuso (scritto prima)
Resta chiuso (`stock/VAULT.md`). Si apre una volta sola per la variante che passa esame e revisione, con lo stesso codice: dal 1° gennaio 2025 rendimento
netto positivo, Sharpe almeno metà di quello di sviluppo, discesa più grande non oltre 1,5 volte, Sharpe sopra lo SPY, beta fra −0,3 e +0,3.

## Cosa si consegna
`RISULTATI.md`, `varianti.csv`, `prova.py`, serie in `risultati/`, `VERIFICA.md` scritto prima. **Dati**: già pronti (`giornalieri_universo(500)`).
