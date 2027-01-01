# Prova 032: quello che le valute fanno mentre New York dorme torna indietro di giorno

Regole scritte il 1° gennaio 2027 (giro delle 14:55 UTC), prima di ogni calcolo. Nessun prezzo e nessun rendimento guardato.

## Perché dovrebbe funzionare
Fra la chiusura americana e l'apertura dei contratti a termine di Chicago chi fa da controparte ha meno spazio e chiede di più per assorbire ordini urgenti (importatori, coperture, ordini asiatici ed europei): una parte della spinta è il prezzo di quel servizio e si restituisce nelle ore in cui arrivano i capitali americani. Paga chi ha dovuto scambiare per forza fuori dalle ore americane.

Fonte: Pasquale Della Corte, Robert Kosowski, Tianyu Wang, «Market Closure and Short-Term Reversal», poi «Overnight-Intraday Reversal Everywhere» (2015-2016, https://www.cicfconf.org/sites/default/files/paper_357.pdf). Lo studio compra chi è sceso di più fra la chiusura e l'apertura e vende chi è salito di più, fino alla chiusura, anche sui contratti a termine sulle valute; dice che l'effetto cresce con l'agitazione del mercato.
**Non verificato**: il guadagno dello studio sulle sole valute non è stato letto (da una ricerca web si vede solo un frammento di circa 0,009% al giorno). Lo studio pesa tutte le valute; qui si scambia solo la coppia estrema, e il filtro sulla dispersione è una scelta nostra al posto del loro indice di agitazione delle borse.

Parenti (solo i nomi): forex 13, 18, 24, 26. Domanda diversa: la spinta misurata è quella da ieri alle 15:00 a oggi prima dell'apertura di New York, confrontata **fra valute**, e si va contro solo durante le ore americane.

## Dati
Prezzi a un minuto HistData già usati dall'area (`ricerca/dati.py`); spese `ricerca/spese.py`. Nessun dato nuovo. La storia per il filtro viene dagli ultimi mesi del 2015 (prezzi già scaricati, nessuna operazione prima del 2016). Sviluppo: 4 gennaio 2016 - 31 dicembre 2024.

## Gruppo deciso prima
Otto valute: USD EUR GBP JPY CHF AUD NZD CAD, cioè le **28 coppie** fra loro (`PRINCIPALI` + `INCROCI` di `ricerca/coppie.py`). SEK e NOK restano fuori dal gruppo perché mancano quasi tutti i loro incroci.

## Segnale (ora di New York, con la sua ora legale)
Ogni giorno di scambio dal lunedì al venerdì:
1. Per ognuna delle 7 valute contro dollaro: valore in dollari = prezzo della coppia principale (rovesciato per USDJPY, USDCHF, USDCAD). `P0` = ultimo prezzo prima delle **15:00 del giorno di scambio precedente** (il lunedì: venerdì), non più vecchio di 30 minuti. `P1` = prezzo alla fine del minuto delle **8:14**, non più vecchio di 5 minuti.
2. `r = log(P1/P0)`; per il dollaro `r = 0`.
3. Vincitrice = valuta con `r` più alto, perdente = con `r` più basso. `D = r vincitrice - r perdente`.
4. Soglia: il valore che lascia sotto i due terzi dei `D` dei **60 giorni validi precedenti** (oggi escluso). Si opera solo se `D` è sopra.

## Entrata e uscita
* **8:20 di New York**: a mercato, si compra la perdente contro la vincitrice, con l'incrocio diretto fra le due (il lato si ricava da quale delle due sta davanti nel nome).
* **15:00 di New York**: si chiude. Nessuna protezione e nessun obiettivo (lo studio non ne ha). Niente notte.

## Se manca il prezzo
Manca `P0` o `P1` di una delle 7: giorno saltato (e non entra nei 60). Manca il prezzo dell'incrocio entro 5 minuti dalle 8:20: non si entra. Manca alle 15:00: si esce al primo prezzo dopo, e se passano le 17:00 si conta la notte (`spese.notte`). I giorni saltati si contano e si scrivono.

## Quote, leva, spese
* Posizione = **3 volte il conto** (conto 10.000 $, ricalcolato ogni giorno). Esposizione: +3 su una valuta, -3 su un'altra, mai di notte.
* `spese.differenza` all'ora dell'acquisto (8:20 per chi apre comprando l'incrocio, 15:00 per chi richiude una vendita), `spese.scarto` su entrambi gli ordini; le finestre «per 3» della scheda valgono.

## Tre versioni (fissata la A)
| | Filtro sulla dispersione | Posizioni |
|---|---|---|
| **A (fissata)** | sì | una coppia (prima contro ultima), 3x |
| B | no, ogni giorno | una coppia, 3x |
| C | sì | due coppie (prima contro ultima, seconda contro penultima), 1,5x ciascuna |

## Letture in più (non decidono)
* **Ogni coppia da sola, tutte le 48**: `x = log(P1/P0)` della coppia stessa; si opera se `|x|` è sopra i due terzi dei suoi `|x|` dei 60 giorni validi precedenti, nel verso contrario a `x`, 8:20 - 15:00, 1x. Si riportano `per_coppia.csv`, il paniere a quote uguali delle 28, delle altre 20 e di tutte le 48. Una coppia da sola passa solo contando nella probabilità tutte le 48.
* Per ogni versione: media per operazione prima e dopo le spese; differenza doppia; quota di guadagno per valuta; 15 gennaio 2015 (informativo, si calcola la regola quel giorno), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; perdita peggiore dentro il giorno, minuto per minuto.

## Il conto a mente
* Operazioni: circa un giorno su tre, **circa 85 l'anno** (per costruzione del filtro, non contate sui dati).
* Spesa di un giro su un incrocio: circa 0,025% (scheda del mercato più due scarti).
* Se l'effetto sulla coppia estrema nei giorni larghi è 0,05% (ipotesi nostra, circa cinque volte la media dello studio): 85 × (0,05 - 0,025)% × 3 = **circa +6% l'anno**.
* Se vale solo la media dello studio (0,009%): 85 × (0,009 - 0,025)% × 3 = circa **-4% l'anno**. La prova sta tutta in questa differenza.
* Come può chiudere ogni anno in guadagno: tante operazioni brevi e scollegate, senza interessi e senza una valuta da indovinare, con il bisogno di liquidità che c'è in tutti gli anni. Probabilità di passare l'esame stimata: **0,07**.

## Esame
Quello del forex, sulla serie giornaliera della versione A (e per informazione B e C): guadagno netto positivo dopo tutte le spese; **nessun anno del 2016-2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80 contando solo le tre versioni. `ricerca/esame.py`.

## Nel 2025-2026 (solo se passa e dopo il PASS del revisore)
Stessa versione e stesso codice: guadagno netto positivo; Sharpe almeno la metà di quello del 2016-2024; discesa non oltre 1,5 volte; guadagno medio per operazione prima delle spese ancora sopra la spesa media.

## Cosa la farebbe fallire
Guadagno lordo per operazione sotto la spesa; un anno in perdita; guadagno che viene quasi tutto da un anno o da una valuta; segno che si rovescia con la differenza doppia; il filtro che non migliora la media per operazione rispetto a B (informativo: il perché sarebbe debole).
