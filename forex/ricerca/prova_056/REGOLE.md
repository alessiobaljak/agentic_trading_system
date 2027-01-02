# Prova 056: dopo una giornata molto forte di una valuta si segue per qualche giorno, confronto fra valute

Scritta il 2 gennaio 2027, prima di ogni calcolo di rendimento. Area forex.

## Perché dovrebbe funzionare, e le fonti
* Menkhoff, Sarno, Schmeling, Schrimpf, «Currency momentum strategies», Journal of Financial Economics 106 (2012), 660-684 ([BIS 366](https://www.bis.org/publ/work366.pdf)): le valute migliori continuano a battere le peggiori, fino a 10% l'anno di distacco; in parte spiegato dai costi, e difficile da sfruttare.
* Caporale e Plastun, studi sui movimenti anomali di un giorno nelle valute (Journal of Economic Studies, 2020, e lavori vicini, [testo](https://www.brunel.ac.uk/economics-finance-and-accounting/research/pdf/1909-Mar-GMC-Overreactions-and-trading-strategies.pdf)): dopo un giorno anomalo il giorno dopo tende a continuare; le prove sono miste (letto solo dai riassunti della ricerca).
* Chi paga: chi deve coprirsi e lo fa in ritardo (imprese e fondi che decidono il giorno dopo o nelle riunioni della settimana).
* Parenti (solo i nomi): prove 5, 12, 26, 27. Domanda diversa: si guarda la giornata chiusa, si confrontano le valute fra loro e si tiene per più giorni.

## Dati (tutti già presenti)
Minuti: `dati.minuti(coppia, range(2015, 2025))`; il 2015 solo storia. `spese.py`, `banche_centrali.csv`, `dati.calendario()`. Nessun dato dopo il 31/12/2024.

## Universo
Gruppo deciso prima: **tutte le 48 coppie**. Accanto: le 28, le altre 20, ogni coppia da sola (1 volta il conto; `sharpe_versioni` = gli Sharpe delle 48).

## Segnale (ora di New York, con la sua ora legale)
* Prezzo del giorno: ultimo prezzo di vendita prima delle **16:00** (non più vecchio di 30 minuti).
* 19 valute: valore in dollari di ognuna dalle coppie col dollaro (dollaro = 0), in logaritmo.
* r = variazione del giorno di ogni valuta meno la media delle variazioni di USD EUR GBP JPY CHF AUD NZD CAD SEK NOK.
* z = r / deviazione standard di r nei 60 giorni **prima** di oggi (almeno 40). Se manca il prezzo, quella valuta quel giorno non ha z.
* Per la coppia base/seconda: segnale se max(|z_base|, |z_seconda|) ≥ 2 **e** |z_base − z_seconda| ≥ 2. Verso: segno di z_base − z_seconda (positivo = comprare).

La soglia 2 e le durate sono scelte nostre.

## Entrata e uscita (ora di Londra, con la sua ora legale)
* Entrata il giorno di `calendario()` dopo il segnale, alle **9:00 di Londra**; se non c'è prezzo entro 5 minuti, niente.
* Uscita: il quinto giorno di calendario dopo l'entrata alle 9:00 di Londra (B: il primo; C: il ventesimo). Manca il prezzo: primo prezzo dopo.
* Se la coppia è già aperta: un segnale nello stesso verso **sposta la scadenza** (senza comprare altro); un segnale contrario chiude e apre al contrario.
* Niente protezioni né obiettivi. Il 2024 si chiude l'ultimo giorno.

## Quote
Per operazione, in volte il conto: A 0,15; B 0,4; C 0,05. Totale massimo **4**: se le nuove di un giorno lo supererebbero, si riducono tutte in parti uguali fino a starci (zero se è pieno). Conto 10.000 $.

## Spese (tutte accese)
Chi compra paga prezzo × (1 + `differenza(coppia, istante, forti)`), chi vende riceve il prezzo; `scarto(coppia)` su ogni ordine; commissione già dentro; `forti` entro 5 minuti da banche centrali e orari del README (prima del 2020 le 9:30 di Londra, non le 9:00); `notte()` ogni notte. Lira turca: anche il conto con 20 punti in più per chi vende lire. Dollari al cambio del giorno prima.

## Versioni (tre, fissata la A)
* **A (fissata)**: tenuta 5 giorni.
* B: tenuta 1 giorno.
* C: tenuta 20 giorni.

## Il conto a mente
* Contati 2016-2024 (solo casi): fino a circa **870 segnali di coppia l'anno** (meno con gli spostamenti di scadenza), in un giorno su due; aperte insieme in media 17, 90 volte su 100 fino a 36. Giro medio 3,8 punti base; cinque notti circa 2.
* Volume circa 130 volte il conto l'anno. Fonte: fino a 10% l'anno fra le due estremità, al mese; ipotesi nostra per 5 giorni 10 punti base lordi, cioè 130 × (10 − 5,8) = **+5% l'anno**; con 5 punti base circa −1%.
* Come può chiudere in guadagno ogni anno: tante operazioni su valute diverse ogni anno; serve che la deriva superi circa 6 punti base anche negli anni calmi.

## Esame (2016-2024)
`esame.esame` sulla A con le tre versioni: netto positivo, nessun anno in perdita, t robusto da 3, probabilità da 0,80. Accanto: mesi in guadagno su 100, guadagno medio per operazione prima e dopo le spese, quota delle operazioni ridotte dal limite, esposizione netta massima per valuta, quota da emergenti, conto con differenza doppia, perdita peggiore dentro il giorno, giorni 7/10/2016, 3/1/2019, 5/8/2024.

## 2025-2026 (solo se passa, dopo il revisore)
Stesso codice, versione A: netto positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Ritorno invece di deriva; salti di emergenti che rientrano; spese più alte del guadagno; molte coppie aperte sulla stessa valuta (una sola scommessa).

## Controllo prima del calcolo
A mano: lo z di due valute in un giorno (senza dati del giorno dopo), un acquisto, una vendita, una notte, uno spostamento di scadenza. Nei file salvati niente prezzi.
