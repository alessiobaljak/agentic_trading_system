# Prova 053: la tendenza di ogni coppia su più durate insieme, al mese, tutte le 48 coppie

Scritta il 2 gennaio 2027, prima di ogni calcolo di rendimento. Area forex.

## Perché dovrebbe funzionare, e la fonte
* Moskowitz, Ooi, Pedersen, «Time series momentum», Journal of Financial Economics 104 (2012), 228-250 ([pdf](https://fairmodel.econ.yale.edu/ec439/jpde.pdf)): su 58 contratti (12 coppie di valute) il segno del rendimento passato da 1 a 12 mesi continua nel mese dopo; dal 2° anno si inverte. La posizione è 40% diviso la volatilità attesa dello strumento.
* Chi paga: chi si copre (imprese, fondi) senza guardare il prezzo e chi si adegua piano alle notizie (banche centrali che muovono i tassi a passi, investitori lenti).
* Più durate insieme: Hurst, Ooi, Pedersen, «A Century of Evidence on Trend-Following Investing» (2017), 1, 3 e 12 mesi a peso uguale (citato a memoria).
* Parenti (solo i nomi): prove 15, 27, 37, 44. Domanda diversa: regola fissa al mese, sul rendimento passato della coppia stessa, da 1 a 12 mesi, quota secondo la volatilità.

## Dati (tutti già presenti)
* Prezzi a un minuto 2014-2024: `dati.minuti(coppia, range(2014, 2025))` (`dati.giorni` parte dal 2016, non basta). 2014-2015 solo storia per segnale e volatilità. Nessun dato dopo il 31/12/2024.
* Spese: `spese.differenza`, `spese.scarto`, `spese.notte`; `banche_centrali.csv`; serie dell'esame su `dati.calendario()`.

## Universo
Gruppo deciso prima: **tutte le 48 coppie** (`coppie.TUTTE`). Letture accanto, senza decidere: le 28 (principali e incroci), le altre 20, ogni coppia da sola (posizione = segno medio × 1 volta il conto; nella probabilità si contano tutte le 48, `sharpe_versioni` = gli Sharpe delle 48).

## Segnale (ora di New York, con la sua ora legale)
* Prezzo di segnale P: ultimo prezzo di vendita noto prima delle **16:00 di New York** (non più vecchio di 30 minuti).
* M = ultimo giorno di scambio del mese (per il 2014-2015: ultimo giorno lunedì-venerdì). Se M non ha P, si usa il giorno prima (fino a 5 giorni); se manca ancora, la coppia resta com'era.
* Per ogni durata h (mesi): s_h = segno di P(fine M) / P(fine M−h) − 1.
* **Si usa il solo cambio, senza differenza dei tassi** (scelta nostra: la fonte usa il rendimento con gli interessi, ma `tassi.csv` parte da dicembre 2015 e non copre le durate di allora). Gli interessi si pagano e si incassano comunque nelle spese.
* Volatilità, formula della fonte: sigma² = 261 × somma dei pesi (1−d)·d^i × (r_i − media)², con r = variazione logaritmica giornaliera di P, d/(1−d) = 60 giorni, media con gli stessi pesi; almeno 120 giorni. Nota alla fine di M. Minimo imposto: 5% l'anno (scelta nostra, per i cambi legati).

## Quote
* Valore di ogni coppia, in volte il conto: S × min(40% / sigma, 8) / 48, dove S è il segno medio della versione.
* Se la somma dei valori assoluti supera **5**, si riducono tutti in proporzione.
* Conto 10.000 $; le quote si calcolano sul conto del momento.

## Entrata e uscita
* Il primo giorno di `calendario()` del mese nuovo alle **9:00 di New York** si porta ogni coppia al valore nuovo: si compra o si vende **solo la differenza**. Il resto resta aperto.
* Niente protezioni né obiettivi; niente ritocchi dentro il mese.
* Primo ingresso: gennaio 2016. All'ultimo giorno del 2024 si chiude tutto alle 16:00.
* Manca il prezzo alle 9:00: primo prezzo dopo nello stesso giorno; se manca tutto il giorno, il giorno dopo. I casi si contano nei risultati.

## Spese (tutte accese)
* Chi compra paga prezzo × (1 + `differenza(coppia, istante, forti)`) su tutto il valore comprato (anche per richiudere una vendita); chi vende riceve il prezzo. `scarto(coppia)` su ogni ordine. La commissione è già dentro.
* `forti`: entro 5 minuti da una riunione di banca centrale o dagli orari fissi del README (a quest'ora di norma nessuno).
* `notte(coppia, giorno, lato)` per ogni notte tenuta. Valutazione alle 17:00 di New York, dollari al cambio del giorno prima.
* Lira turca: si rifà anche il conto con 20 punti in più pagati da chi vende lire; se cambia l'esito si scrive in cima.

## Versioni (tre, fissata la A)
* **A (fissata)**: S = media di s_1, s_3, s_6, s_9, s_12.
* B: S = media di s_1, s_3, s_12.
* C: S = s_12 (la regola principale della fonte).

## Il conto a mente
* Contati sui dati 2016-2024 (solo casi, nessun rendimento), versione A: valore aperto medio 3,25 volte il conto (massimo 5,06); circa 140 cambi di verso l'anno; circa 15 volte il conto scambiate andata e ritorno; differenza e scarto circa **0,5% l'anno**; margine dell'intermediario sulle notti circa **3,5% l'anno** (la differenza dei tassi è in più o in meno).
* Fonte: Sharpe lordo per singola coppia fra 0,05 e 0,53 (figura 2, letto a occhio). Ipotesi nostra: 0,5 per l'insieme, volatilità circa 10%, cioè **5% l'anno lordo**, quindi circa **+1%** netto; se dopo la pubblicazione è la metà, circa −1,5%. Il costo che pesa è il margine sulle notti.
* Come può chiudere in guadagno ogni anno: solo se ogni anno c'è qualche valuta con una tendenza lunga (dollaro, yen, emergenti) e le quote piccole su 48 coppie compensano i mesi di inversione. Probabilità di passare: bassa.

## Esame (2016-2024)
`esame.esame(serie, sharpe_versioni)` sulla versione A con le tre versioni: guadagno netto positivo, nessun anno in perdita, t robusto da 3, probabilità da 0,80. Accanto: mesi in guadagno su 100, rendimento per anno, discesa massima e perdita peggiore dentro il giorno, massimo valore aperto, esposizione netta massima per valuta, quota del guadagno di una sola valuta, conto con differenza doppia, giorni 7/10/2016, 3/1/2019, 5/8/2024 (il 15/1/2015 è prima del periodo).

## 2025-2026 (solo se passa, dopo il revisore)
Stesso codice, versione A: guadagno netto positivo, Sharpe almeno la metà di quello 2016-2024, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Un anno di tendenze che si invertono; il margine sulle notti più grande del guadagno lordo; tutto il risultato da lira, fiorino o yen.

## Controllo prima del calcolo
A mano: un acquisto, una vendita, un cambio di quota, una notte di interessi. Nessuna protezione in questa prova. Nei file salvati niente prezzi.
