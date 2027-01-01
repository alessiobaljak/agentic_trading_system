# Prova 020: il salto del fine settimana che torna indietro

Scritta il 1° gennaio 2027, prima di ogni calcolo di rendimento. Tipo: a settimana, a evento (la riapertura della domenica).

## 1. Perché dovrebbe funzionare, e la fonte
* Nel fine settimana le notizie si accumulano e il mercato è chiuso. Alla riapertura pochi scambiano, la differenza è larga e chi deve muoversi subito spinge il prezzo troppo in là; quando arrivano le piazze grandi una parte del salto rientra.
  **Chi paga**: chi chiude o copre per paura alla riapertura, nelle ore sottili.
* Fonte: Thong M. Dao, Frank McGroarty, Andrew Urquhart, «A calendar effect: weekend overreaction (and subsequent reversal) in spot FX rates», Journal of Multinational Financial Management 37-38, 2016, pagine 158-167 (ideas.repec.org/a/eee/mulfin/v37-38y2016ip158-167.html).
  Dal riassunto: 8 valute principali e 9 emergenti; dopo un salto grande il prezzo tende a tornare durante la settimana; la regola regge a spese e interessi, anche fuori dal campione. **Il testo intero non è stato letto**: soglie, ore e guadagno medio qui sotto sono nostri.

## 2. Dati
Prezzi a un minuto HistData 2016-2024 (`dati.minuti`, prezzo di **vendita**), spese da `spese.py`. Nessun dato nuovo. Solo fino al 31/12/2024.

## 3. Coppie
* **Gruppo che si giudica: tutte le 45 coppie non legate** (le 48 senza USDHKD, EURDKK, USDDKK), come lo studio (principali ed emergenti).
* Accanto: le 32 fra le dieci valute più scambiate, le emergenti, e **ognuna delle 48 da sola** (passa da sola solo contando tutte le 48 coppie per tutte le versioni).

## 4. Il salto e il segnale (ore di New York, con la sua ora legale)
* **Venerdì** V = ultimo prezzo prima delle **16:00** di venerdì. **Domenica** D = primo prezzo del minuto dalle **18:00** di domenica (un'ora dopo l'apertura, per saltare le quotazioni sporche). Se manca il prezzo in quell'ora, la coppia salta la settimana.
* I prezzi sono di vendita e la domenica la differenza è larga: salto misurato sui **prezzi di mezzo**, `vendita × (1 + differenza/2)` per V e per D, ognuno con la sua ora.
* Misura: ampiezza vera media (semplice) degli ultimi 20 giorni di scambio finiti il venerdì (giorno dalle 17:00 alle 17:00).
* **Segnale**: |D − V| maggiore di **0,5** volte l'ampiezza media.
* **Controllo prima di entrare**: alle **03:00 di New York di lunedì** il prezzo di mezzo deve essere ancora dalla parte del salto rispetto a V, lontano almeno un terzo del salto iniziale. Altrimenti niente.

## 5. Entrata, uscita, stop
* Entrata a mercato al primo prezzo dalle **03:00 di New York di lunedì** (mattina di Londra; se manca entro 30 minuti, niente), **contro** il salto: salto in su si vende, in giù si compra. Acquisto a `vendita × (1 + differenza)`, vendita al prezzo di vendita, più lo scarto.
* **Obiettivo**: V (il salto richiuso), ordine a limite.
* **Stop**: a una volta l'ampiezza media dal prezzo d'entrata, contro di noi.
* Stop e obiettivo si guardano sul prezzo del lato che chiude (vendita per chi è comprato, acquisto per chi è venduto). Stop riempito al livello più lo scarto o all'apertura del minuto dopo un salto; stesso minuto: vale lo stop.
* **Fine**: quello che resta si chiude alle **16:00 di venerdì**. Se manca il prezzo, al primo dopo.
* Interessi: `spese.notte` per ogni chiusura delle 17:00 attraversata (notte tripla compresa). Entro 5 minuti da un dato forte o da una banca centrale differenza e scarto per 3. Lira turca: anche il conto con 20 punti in più per chi la vende.
* Festa di lunedì: si fa lo stesso se ci sono prezzi. Settimana senza venerdì (1° gennaio, 25 dicembre): V è l'ultimo giorno di scambio.

## 6. Quote e leva
Conto di 10.000 $. Ogni posizione **0,5 volte** il conto. Somma al massimo **4 volte**, netto su una valuta al massimo **2 volte**; se i segnali sono troppi entrano per primi i salti più grandi (in ampiezze medie), a pari, ordine alfabetico. Coppia da sola: 1 volta il conto.

## 7. Versioni
* **A (fissata)**: soglia 0,5; chiusura venerdì.
* B: soglia 0,5; chiusura alle 16:00 di lunedì.
* C: soglia 1,0; chiusura venerdì.

## 8. Il conto a mente (ipotesi dichiarate)
* Casi contati su 48 coppie, 2016-2024 (solo il salto, senza il controllo del lunedì): soglia 0,25 circa 330 l'anno; **soglia 0,5 circa 85 l'anno**; soglia 1,0 circa 15 l'anno.
* Con la versione A dopo il controllo del lunedì circa 45-60 operazioni l'anno. Salto di 0,5 ampiezze è circa 0,3-0,4%; se ne rientra in media un terzo, lordo 0,12%; spesa lunedì mattina circa 0,03% (emergenti molto di più, fino a 0,12%) e interessi circa 0,01%: resta circa 0,08%.
  50 × 0,08% × 0,5 = **circa 2% l'anno**, con discesa piccola. Il guadagno medio non viene dallo studio: è un'ipotesi. Probabilità che passi: **circa 5%**.
* Come può chiudere in guadagno ogni anno: il salto eccessivo si ripete in ogni anno e su molte coppie; il rischio è che i salti si ammassino in pochi fine settimana (referendum britannico 2016, elezioni francesi 2017, marzo 2020) e uno di questi continui invece di tornare.

## 9. Esame, secondo periodo, cosa la fa fallire
* Serie del conto per ogni giorno di `calendario()`, posizioni aperte valutate ogni giorno. **Esame** (`esame.py`): netto positivo; **nessun anno del 2016-2024 in perdita**; t robusto almeno 3; probabilità almeno 0,80 contando le versioni di questa prova. Si giudica A sulle 45 coppie.
* Accanto: 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; quota del guadagno da una sola valuta e dai 10 fine settimana migliori; differenza doppia; conto senza il controllo delle 03:00 non si fa (sarebbe un'altra versione).
* **2025-2026**: stesso codice, versione A; netto positivo, Sharpe almeno metà, discesa non oltre 1,5 volte.
* **Fallisce se**: i salti grandi di notizia vera continuano più spesso di quanto tornino; il guadagno viene solo dalle emergenti con spese sottostimate o da pochi fine settimana; un anno è in perdita.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Dove le regole qui sopra non dicono altro valgono le «Scelte fisse» di `forex/README.md`. La differenza si paga una volta sola per giro.
* Accanto all'esame, `mesi_in_guadagno` (quanti mesi su 100 chiudono in guadagno).
* **Letture, decise adesso**: (1) le 45 coppie con le tre versioni **decidono**; (2) ognuna delle 48 da sola, versione A, `sharpe_versioni` = gli Sharpe di tutte le 48 nelle tre versioni; le 32 e le emergenti si riportano.
* I casi del conto a mente erano contati sui prezzi di vendita, non su quelli di mezzo: il calcolo li riconta e scrive il numero vero.
