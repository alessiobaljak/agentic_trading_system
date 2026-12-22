# Prova 135: controllo dei dati e ambiguità (scritto il 22 dicembre 2026 PRIMA di calcolare qualunque rendimento)

## Controllo delle date (primo passo)
* **Cosa garantiscono le fonti.** federalreserve.gov dà il calendario delle riunioni (programmate, non programmate e cancellate sono
  segnate). ALFRED (rid 10 e 50) dà le date **effettive** di pubblicazione, **non** il calendario pubblicato in anticipo: la nota del
  file dice anche che, quando la fonte manca, può scrivere il giorno in cui il dato è comparso in FRED. **La fonte, da sola, non
  garantisce che la data fosse nota prima.** Il calendario annuale dell'ufficio del lavoro (bls.gov) risponde 403 e non è stato letto;
  l'archivio web non è raggiungibile; l'elenco dei vecchi comunicati di FRASER non si legge senza chiave.
* **Cosa si è potuto controllare (2016-2024).** Lavoro: 104 date su 108 seguono la regola pubblicata dall'ufficio (terzo venerdì dopo la
  fine della settimana che contiene il 12 del mese di riferimento); le altre 4 (8/1/2016, 10/1/2020, 2/7/2020, 8/1/2021) sono spostamenti
  per festa, noti in anticipo. Prezzi: 12 date l'anno, una al mese, tutte nel giorno atteso di metà mese. Nessun rinvio per chiusura del
  governo nel 2016-2024 [Probabile: per quanto noto a chi ha eseguito; nessun documento letto lo certifica].
* **Rinvii noti fuori dal periodo di giudizio:** chiusura del governo del 1995-96 (fuori dalla serie, che parte dal 1997) e
  dell'ottobre 2013 (lavoro 22/10 e 8/11, prezzi 30/10 e 20/11): le date nuove furono annunciate prima del giorno della pubblicazione
  [Probabile: a memoria], quindi l'ordine di d-1 le conosceva; si contano.
* **Lettura prudente scelta:** si usano le date effettive filtrate a una al mese; nel 2016-2024 coincidono con il calendario atteso, quindi
  la scelta non può cambiare l'esito del giudizio. **Non mi ferma.**

## Filtro a un comunicato al mese
* Lavoro: nei mesi con due date si tiene la **prima** (le altre sono correzioni: 2002-12, 2003-10, 2006-05, 2012-12, 2013-05, 2020-05,
  2024-01, 2024-08).
* Prezzi: nei mesi con due date si tiene la **seconda** (la prima, in febbraio, è la revisione dei fattori stagionali), salvo 2000-02 e
  2000-09 (la seconda è una correzione). Le date scartate sono in `dati/date_annunci.csv`. Dopo il filtro: 12 per anno per serie, 1997-2024.
* 1998-11-05 (lavoro, un giovedì) resta com'è in ALFRED; è fuori dal periodo di giudizio.
* Banca centrale: ultimo giorno delle sole riunioni programmate; 71 nel 2016-2024, identiche a quelle della prova 17 (la riunione del
  17-18 marzo 2020 fu cancellata il 15 marzo, prima dell'ordine: non si conta).

## Ambiguità minori (nessuna può cambiare l'esito in modo sostanziale; scelta la lettura prudente)
1. **Annuncio a borsa chiusa** (venerdì santo: nel 2016-2024 il 14/4/2017, 10/4/2020, 2/4/2021, 7/4/2023): il giorno d non esiste, non si
   compra (non si sposta al giorno dopo).
2. **Due annunci nello stesso giorno:** una posizione sola (al massimo 200% in tutto). **Giorni d consecutivi:** la parte in più resta,
   senza vendere e ricomprare; l'interesse si paga ogni notte.
3. **Debito:** 6,75% l'anno su 360 giorni, contato sui giorni di calendario fra d-1 e d (lunedì = 3 giorni), sul 100% del conto.
4. **V6** (comprata all'apertura, venduta in chiusura): si paga comunque 1 giorno di interesse, anche se il debito non resta la notte
   (lettura prudente); la parte in più vale il 100% del conto all'apertura di d.
5. **V1 nei giorni d:** 200% SPY, quindi niente contanti e debito sul 100%; negli altri giorni tasso dei contanti (buoni a 3 mesi del
   giorno prima, `contanti.py`). La serie è il rendimento del conto (tipo C0): l'esame sottrae i contanti una volta sola.
6. **V5:** filtro = chiusura rettificata di d-2 sopra la media semplice delle 200 chiusure fino a d-2.
7. **Costi:** 0,02% per lato sul valore scambiato dalla parte variabile, più tassa SEC 20,60 $ per milione sulle vendite. «Accanto 0» =
   scarto a zero (la tassa e l'interesse restano). La base 100% SPY paga solo l'acquisto del primo giorno.
8. **1997-2015 (solo informazione):** date delle stesse fonti; contanti DTB3 dal 1996 (`dati/fred_DTB3_1996.csv`), stessa formula. V4 non
   ha la parte in più prima che IWM esista (maggio 2000).
9. **Date a caso:** per ogni variante, 1.000 estrazioni con seme 135; ogni anno tanti giorni quanti i giorni d veri di quella variante,
   fra tutti i giorni di borsa dell'anno, senza ripetizione. In V5 il filtro della media si applica dopo l'estrazione, partendo dagli
   stessi giorni di V2. Misure: annuo composto sul conto e Sharpe oltre i contanti; il vero deve stare sopra il 95° percentile per dirsi
   distinto dal caso.
10. **Giorno d+1:** le sei varianti con ogni data spostata al giorno di borsa successivo (filtri ricalcolati).
11. **Periodo chiuso:** si apre solo se V2 passa il criterio del proprietario nel 2016-2024 (rendimento annuo sopra lo SPY e discesa non
    peggiore), come da regole e brief.
