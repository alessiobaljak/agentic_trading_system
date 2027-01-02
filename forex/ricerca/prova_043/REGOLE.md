# Prova 043: la differenza dei tassi fra quindici valute con il freno sulla paura, verificata sul 2001-2015

Scritta il 2 gennaio 2027 dalla sessione principale, prima di ogni calcolo su quegli anni. **Detto subito**: è la stessa strategia della prova 004 (versione A), senza ritocchi. Si è deciso di verificarla dopo averne visto il 2016-2024 e dopo la domanda del proprietario («ci sono strategie che non hanno mai perso negli ultimi 6?»). Lo studio da cui viene l'idea ha usato anche questi anni, fino al 2009-2012: passare qui è il **minimo**.

## Perché dovrebbe funzionare
Chi compra le valute con il tasso alto e vende quelle con il tasso basso incassa la differenza ogni notte; in cambio si prende i crolli, che colpiscono le valute ad alto tasso tutte insieme. Il freno chiude tutto quando i cambi sono agitati. Fonti: Koijen, Moskowitz, Pedersen, Vrugt, «Carry», Journal of Financial Economics 127, 2018; Menkhoff, Sarno, Schmeling, Schrimpf, Journal of Finance 67, 2012.

## Dati
* **Cambi**: Banca centrale europea, `https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip`, un prezzo al giorno alle 14:15 di Francoforte, contro euro; il cambio contro dollaro si ricava. Dal 4 gennaio 1999; il file contiene anche anni chiusi: si taglia al 31 dicembre 2015 appena letto.
* **Tassi ufficiali** giornalieri: Banca dei regolamenti internazionali (`WS_CBPOL`), la stessa fonte di `forex/ricerca/prepara_tabelle.py`; usati dal giorno dopo. Euro: tasso principale fino a ottobre 2008, poi tasso sui depositi (Banca centrale europea). Yen dove la fonte non ha un tasso: 0%. Corona ceca, fiorino, zloty, rand: dalla prima data che la fonte ha.
* Una valuta entra nel gruppo quando ha sia il cambio sia il tasso (il peso messicano dal 2008). Si scrive da quando c'è ognuna.
* **Controllo prima dei rendimenti**: per tre date a caso i tassi di tre valute confrontati con la pagina della loro banca centrale; nessun buco nei cambi oltre 5 giorni lavorativi.

## Gruppo (lo stesso)
USD, EUR, GBP, JPY, CHF, AUD, NZD, CAD, NOK, SEK, MXN, ZAR, PLN, HUF, CZK. Ogni valuta si scambia contro il dollaro; il dollaro, se scelto, è l'altra metà e non si scambia.

## La regola (identica alla versione A della 004, con un prezzo al giorno)
* **Composizione**: il primo giorno di scambio di ogni mese, con i tassi noti quel giorno (quelli del giorno prima): comprate le 4 valute col tasso più alto, vendute le 4 col più basso. Parità: ordine alfabetico.
* **Quote**: ogni lato 1,5 volte il conto in parti uguali (0,375 per valuta). Somma lorda al massimo 3 volte il conto.
* **Freno**: ogni lunedì (primo giorno di scambio della settimana) si calcola l'agitazione = media, sulle valute non dollaro presenti, del valore assoluto della variazione giornaliera contro dollaro; poi la media degli ultimi 20 giorni finiti al venerdì. Se supera il 75° percentile degli stessi valori dei 250 giorni precedenti, tutto chiuso quella settimana; altrimenti aperto. Il 1999-2000 serve solo da storia.
* **Cambio di composizione in una settimana di freno**: si aggiorna la lista e si resta chiusi fino alla riapertura del lunedì.
* **Ora**: l'ordine si esegue al cambio delle 14:15 di Francoforte dello stesso giorno (le 8:15 di New York, meno di due ore prima della regola originale): i tassi e il freno sono noti dal giorno prima. Fra un ordine e l'altro le quantità restano ferme. La posizione si valuta ogni giorno allo stesso cambio.

## Spese (di oggi, raddoppiate per prudenza)
* Differenza del mercato: due volte la media 2016-2024 di `spese.differenza` (senza commissione) alle 8:00-9:00 di New York per quella coppia; commissione 0,007% per giro (`spese.RICARICO`); scarto `spese.scarto` per ordine. Il prezzo della banca centrale è quello di mezzo: ogni ordine paga metà della differenza, metà della commissione e uno scarto. I giorni di composizione mensile: differenza del mercato e scarto per 3.
* Interessi: differenza dei tassi ufficiali meno il margine in tutti e due i versi (`spese.MARGINE_BASE`, `spese.MARGINE`), su 360, notte tripla il mercoledì (giovedì per USDCAD).
* Accanto: margini doppi; spese non raddoppiate.

## Cosa deve succedere (scritto prima)
È **confermata** solo se, sul 2001-2015, tutte e quattro:
1. guadagno netto positivo dopo tutte le spese;
2. al massimo **3 anni in perdita su 15**;
3. t robusto (`esame` usa Newey-West a 20 ritardi: stesso calcolo) da **2,0** in su;
4. discesa più grande non oltre **19%** (una volta e mezza quella del 2016-2024).
Se ne manca anche una sola: **non confermata**, l'idea si chiude, niente ritocchi.

## Accanto, senza decidere
Ogni anno; interessi e cambi separati; senza il freno; le due metà 2001-2007 e 2008-2015; il 2008 mese per mese; 15 gennaio 2015; quota di guadagno per valuta; mesi in guadagno su 100; quante settimane chiuse dal freno; le sole dieci valute principali.

## Cosa la fa fallire
Un crollo più veloce del freno settimanale (ottobre 2008); anni di tassi quasi uguali; il guadagno tutto da una valuta; tassi ufficiali lontani da quelli che si pagavano davvero sulle emergenti.
