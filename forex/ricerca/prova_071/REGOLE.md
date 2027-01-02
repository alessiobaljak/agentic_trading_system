# Prova 071: seguire i grandi gestori di fondi, per categoria

Scritta il 2 gennaio 2027 (giro delle 10:20 UTC), prima di ogni calcolo. Nessun rendimento guardato. Nome nel registro: «I grandi gestori di fondi spostano le valute piano: ogni lunedì si comprano le tre che hanno aggiunto di più nelle ultime quattro settimane e si vendono le tre che hanno tolto di più (rapporto dei contratti a termine diviso per categorie), su nove valute» (a settimana; flussi dei clienti lenti; autori: Menkhoff, Sarno, Schmeling, Schrimpf).

## Perché dovrebbe funzionare
* Menkhoff, Sarno, Schmeling e Schrimpf, «Information flows in foreign exchange markets: dissecting customer currency trades», Journal of Finance 2016 (versione aperta: Banca dei regolamenti internazionali, documento 405): le categorie di clienti non sono uguali; i flussi di alcune (gestori di lungo periodo, fondi speculativi) anticipano il cambio, quelli dei privati e delle imprese no o al contrario.
* I gestori spostano somme grandi a pezzi, per settimane: chi vede che hanno cominciato può stare dalla loro parte. Dall'altra parte: chi fornisce loro le valute e i piccoli operatori che vanno contro.
* Dato mai separato così: il rapporto americano **per categorie** (gestori di fondi, fondi a leva, piccoli), non il solo totale dei «grandi operatori».
* Onestà: lo studio usa flussi di banche giorno per giorno, non questo rapporto settimanale che esce con tre giorni di ritardo. È una prova più debole dello studio.

## Dati
* `https://publicreporting.cftc.gov/resource/gpe5-46if.json` (rapporto «Traders in Financial Futures», solo contratti a termine; gratis, senza chiave). Scaricato e controllato il 2 gennaio 2027: `forex/ricerca/dati/p071/tmp/tff.csv` (4.597 righe, 2015-2024).
* Codici: EUR 099741, JPY 097741, GBP 096742, CHF 092741, CAD 090741, AUD 232741, NZD 112741, MXN 095741. Il rand è escluso (nel 2016 ha solo 9 settimane). Il contratto dello yen, del franco, del dollaro canadese e del peso è già «valuta contro dollaro»: comprato = comprata la valuta.
* Colonne: `open_interest_all`, `asset_mgr_positions_long/short`, `lev_money_positions_long/short`, `nonrept_positions_long_all/short_all`.
* **Quando è noto**: fotografia del martedì, pubblicata il venerdì alle 15:30 di New York (più tardi nelle settimane di festa).

## Il segnale
Per ogni valuta e categoria: n = (comprati − venduti) / contratti aperti. Flusso F = n di questo rapporto − n di quattro rapporti prima. Segnale = F diviso la deviazione di F nei 52 rapporti precedenti (senza quello di oggi; almeno 40). Il dollaro vale 0.

## Entrata, uscita, quote
* Ordini a mercato il **lunedì dopo la pubblicazione alle 11:00 di New York**. Se mercoledì, giovedì o venerdì della settimana del rapporto è festa federale americana (pubblicazione il lunedì), si entra il **martedì** alle 11:00. Si tiene fino all'entrata seguente; si scambia solo la parte che cambia.
* **Pubblicazioni in ritardo**: rapporti datati dal 18 dicembre 2018 al 5 marzo 2019 e dal 31 gennaio al 14 marzo 2023: nessun segnale, tutto chiuso. Per altri ritardi vale il calendario della Commissione; se non si sa quando è uscito, quella settimana si resta chiusi.
* Manca il prezzo entro 30 minuti: quella coppia resta com'era. Giorno senza mercato: il giorno di scambio dopo, stessa ora.
* **A (fissata), i gestori di fondi**: si ordinano le nove valute per segnale; prime 3 comprate, ultime 3 vendute. Ogni valuta diversa dal dollaro pesa +0,5 o −0,5 del conto contro il dollaro (USDJPY, USDCHF, USDCAD, USDMXN al rovescio); il dollaro prende il resto. Somma massima 3 volte il conto. A pari segnale: ordine alfabetico.
* **B, i fondi a leva**: come A con le loro colonne.
* **C, contro i piccoli**: come A con le colonne dei piccoli, **al rovescio** (si vende quello che hanno aggiunto).
* Accanto, senza decidere: ognuna delle 48 coppie da sola a 1 volta il conto con il segnale di A (comprata se il segnale della prima valuta supera quello della seconda). Le coppie con una valuta senza dati restano a zero. Passa da sola solo contando tutte le coppie provate.
* Scritta quanta esposizione resta su ogni valuta, media per anno (il peso ha costi di notte molto più alti: margine del 2% l'anno).

## Spese
`spese.differenza` (una per giro, all'ora in cui si compra), `spese.scarto` su ogni ordine (0,01% per il peso), `spese.notte` per ogni notte (mercoledì tripla, giovedì per USDCAD). Le 11:00 di New York non sono un'ora con la spesa per 3. Accanto: lo stesso conto con la differenza doppia.

## Controlli sui dati (prima di ogni rendimento; se uno fallisce ci si ferma)
1. Per ognuna delle otto valute, almeno 51 rapporti in ogni anno 2016-2024.
2. In 3 righe a caso per anno (seme 71), i numeri scaricati coincidono con quelli di una seconda richiesta alla stessa fonte fatta riga per riga (identici, scarto zero).
3. Nessun ordine prima di 40 ore dopo la pubblicazione prevista: il programma stampa il minimo, che deve essere almeno 40.
4. In 470 settimane circa, quelle senza segnale sono al massimo 25.

## L'esame
Quello del forex, sul 2016-2024: guadagno netto positivo dopo tutte le spese, nessun anno in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie di A contando le tre versioni (`esame.esame`). Accanto: mesi in guadagno su 100; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; quota di guadagno da una sola valuta.

## Nel 2025-2026 per passare
Stesso codice, versione A: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte, il 2025 in guadagno. La chiusura del governo americano di fine 2025 rende in ritardo diversi rapporti: quelle settimane si resta chiusi.

## Cosa la fa fallire
Il ritardo di tre giorni più il fine settimana mangia l'anticipo; i contratti a termine sono una fetta piccola del mercato; i gestori di fondi spesso coprono azioni e obbligazioni e non «sanno» niente sul cambio.

## Il conto a mente
Conteggio sui soli rapporti, senza prezzi: in A circa **160 cambi di posizione l'anno**, 94 volte il conto scambiato, somma media delle posizioni 2,8 volte il conto. Spesa di scambio circa 94 × 0,02% = **1,9% l'anno**; margine sugli interessi 0,75% × 2,8 = **2,1% l'anno** (di più quando c'è il peso). Serve un lordo di oltre il 4% l'anno per pareggiare. Lo studio, sui suoi dati, trova guadagni di diversi punti l'anno prima delle spese per i flussi migliori; con il ritardo di questo rapporto la mia ipotesi è lordo 2-6%, netto da −2% a +2%.
**Come può chiudere in guadagno ogni anno**: solo se i gestori anticipano il cambio in quasi tutte le fasi; sei valute a settimana danno un po' di varietà. Poco probabile: **3 su 100**.

## Parenti (solo il nome e la domanda diversa)
La 23, la 25 e la 65 (posizioni dei grandi operatori, contro la folla): lì si va **contro** il totale degli speculatori quando è affollato; qui si **segue** il cambiamento di quattro settimane di una categoria precisa, i gestori di fondi.

## Aggiunta della sessione principale (2 gennaio 2027, 10:34 UTC, prima di ogni prezzo e di ogni rendimento)
Il controllo 3 si contraddiceva con la regola delle settimane di festa (pubblicazione il lunedì alle 15:30, entrata il martedì alle 11:00: 19,5 ore). **L'entrata resta quella scritta.** Il controllo 3 diventa: nessun ordine prima della pubblicazione prevista, feste comprese, e almeno 40 ore dopo il venerdì ordinario delle 15:30.
Chiusure: (1) ritardi del 2023, si resta chiusi anche per il rapporto del 21 marzo, come dice la scheda del forex; (2) 5 dicembre 2018 (lutto nazionale, uffici federali chiusi): vale come festa, entrata martedì 11 dicembre; (3) coppie da sole: nella probabilità contano tutte le 48, anche quelle a zero; (4) una posizione che resta dallo stesso lato non si tocca: la quantità si rimisura solo quando si riapre.
