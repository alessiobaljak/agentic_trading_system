# Prova 055: i mesi e i giorni del mese che si ripetono, tutte le 48 coppie

Scritta il 2 gennaio 2027, prima di ogni calcolo di rendimento. Area forex.

## Perché dovrebbe funzionare, e la fonte
* Keloharju, Linnainmaa, Nyberg, «Return Seasonalities», Journal of Finance 71 (2016), 1557-1590 (versione precedente: [NBER 20815](https://www.nber.org/papers/w20815.pdf)): chi è andato meglio nello stesso mese degli anni passati va meglio anche quest'anno; lo stesso per materie prime, indici di borsa e a passo giornaliero.
* **Onestà**: le valute nella fonte non risultano (controllato con una ricerca il 2 gennaio 2027, non confermato): qui è un trasferimento nostro.
* Chi paga: flussi di calendario obbligati (chiusura dei bilanci, dividendi e cedole rimpatriati, tasse, turismo, regole di copertura a fine periodo).
* Parenti (solo i nomi): prove 24 e 34 (ore del giorno). Domanda diversa: mese dell'anno e parte del mese.

## Dati
* Per il segnale: cambi giornalieri della Banca centrale europea dal 1999, [eurofxref-hist.zip](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip) (gratis, controllato il 2 gennaio 2027). Si taglia al 31/12/2024 appena letto e il file intero non si salva. Lira dal 2005, peso messicano dal 2008, le altre dal 1999. **È solo storia per il segnale**: si giudica solo il 2016-2024.
* Per scambiare: minuti 2016-2024, `spese.py`, `dati.calendario()`.

## Universo
Gruppo deciso prima: **tutte le 48 coppie**. Accanto: le 28, le altre 20, ogni coppia da sola (verso della coppia × 1 volta il conto; `sharpe_versioni` = gli Sharpe delle 48).

## Segnale
* Valore di una valuta: v = −ln(cambio contro euro) (euro = 0), meno la media dei v di USD EUR GBP JPY CHF AUD NZD CAD SEK NOK.
* Versione A, per il mese m: variazione di v in ogni mese passato (da fine mese a fine mese). Punteggio della valuta = media delle variazioni dei mesi uguali a m negli ultimi **20 anni** al massimo (almeno 5), **meno** la media di tutti i mesi della stessa finestra (scelta nostra: si isola la stagione dalla tendenza di sempre).
* Punteggio della coppia D = punteggio della prima valuta − della seconda.
* Si scambiano le **16 coppie** con |D| più grande, nel verso del segno di D (scelta nostra: il terzo più forte, e girare una coppia non cambia niente). A parità, ordine alfabetico.
* Versione B (parti del mese): quattro parti in giorni di scambio: 1ª = giorni 1-5, 2ª = 6-10, 3ª = dall'11 al sestultimo, 4ª = ultimi 5. Variazione di v dalla fine della parte prima; punteggio = media della stessa parte negli ultimi **120 mesi** meno la media di tutte le parti della finestra; stessa scelta delle 16.

## Entrata e uscita (ora di Francoforte, con la sua ora legale)
* Il segnale usa solo mesi già finiti; l'ultimo cambio usato è quello delle 14:15.
* Alle **15:00 di Francoforte dell'ultimo giorno di `calendario()`** del mese prima (B: della parte prima) si porta ogni coppia al valore nuovo, scambiando solo la differenza. Se è una festa senza cambio della banca centrale, il segnale usa l'ultimo disponibile.
* Manca il prezzo: primo prezzo dopo. Primo ingresso: fine dicembre 2015 non si fa; si entra al primo giorno di scambio del 2016 alle 15:00. Ultimo giorno del 2024: si chiude tutto.
* Niente protezioni né obiettivi.

## Quote
0,2 volte il conto per coppia scelta (totale 3,2, sempre sotto 5). Conto 10.000 $.

## Spese (tutte accese)
Chi compra paga prezzo × (1 + `differenza(coppia, istante, forti)`) sul valore comprato, chi vende riceve il prezzo; `scarto(coppia)` su ogni ordine; commissione già dentro; `notte()` ogni notte; `forti` entro 5 minuti da banche centrali e orari del README. Lira turca: anche il conto con 20 punti in più per chi vende lire. Dollari al cambio del giorno prima.

## Versioni (tre, fissata la A)
* **A (fissata)**: lo stesso mese degli anni passati.
* B: la stessa parte del mese.
* C: A e B insieme, 0,1 volte il conto per scelta, posizioni sommate.

Il giorno della settimana della fonte non si prova: un giro al giorno costerebbe troppo (scelta nostra).

## Il conto a mente
* Contati 2016-2024, versione A: circa 270 cambi di posizione l'anno, circa 32 volte il conto scambiate andata e ritorno, differenza e scarto **1,3% l'anno**, margine sulle notti **4,1% l'anno** (32 valori su 100 su emergenti). Versione B: spesa di scambio stimata circa 4 volte quella di A.
* Nessun numero della fonte per le valute (13% l'anno è per le azioni e non si trasferisce). Ipotesi nostra: 3% l'anno lordo per volta il conto, cioè 3,2 × 3 = 9,6%, meno 5,4% = **+4%**. Se la stagione nelle valute è metà, il netto è negativo.
* Come può chiudere in guadagno ogni anno: 16 coppie diverse ogni mese, 12 scommesse diverse l'anno; serve un flusso di calendario stabile. Probabilità di passare: bassa.

## Esame (2016-2024)
`esame.esame` sulla A con le tre versioni: netto positivo, nessun anno in perdita, t robusto da 3, probabilità da 0,80. Accanto: mesi in guadagno su 100, esposizione netta massima per valuta, quota da una sola valuta, conto con differenza doppia, perdita peggiore dentro il giorno, giorni 7/10/2016, 3/1/2019, 5/8/2024.

## 2025-2026 (solo se passa, dopo il revisore)
Stesso codice, versione A (si scarica solo allora il resto del file della banca centrale): netto positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
La stagione vecchia che non si ripete; il margine sulle notti; pochi anni di storia per lira e peso; guadagno da una sola valuta.

## Controllo prima del calcolo
A mano: il punteggio di una valuta in un mese (solo anni precedenti), un acquisto, una vendita, una notte. Nei file salvati niente prezzi.
