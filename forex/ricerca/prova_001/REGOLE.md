# Prova 001: i giorni delle scadenze giapponesi prima del cambio di riferimento di Tokyo (solo USDJPY)

Scritta il 1° gennaio 2027 (giro delle 10:35 UTC), prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
Le imprese giapponesi regolano i pagamenti in valuta nei giorni multipli di 5 e a fine mese. Gli importatori devono comprare dollari al cambio di
riferimento delle 9:55 di Tokyo, qualunque sia il prezzo; le banche, sapendo che gli ordini dei clienti sono quasi tutti in un verso, comprano prima.
Paga chi compra al cambio di riferimento. Fonti: Ito e Yamada, «Puzzles in the Tokyo fixing in the forex market», Journal of International Economics, 2017
(dati 1999-2013: USDJPY sale verso le 9:55, di più nei giorni multipli di 5 e a fine mese, senza un ritorno stabile dopo); Bessho, Sugimoto, Suzuki,
«Forex trading strategy that might be executed due to the popularity of Gotobi anomaly», arXiv 2301.13204, 2023. Video: «Gotobi Days: Why the Dollar Peaks at
9:55 in Tokyo», https://www.youtube.com/watch?v=hREts1nEapY (autore e data non letti). Una coppia sola: il motivo riguarda solo lo yen.
Nota onesta: l'effetto è noto ai trader; il 2016-2024 viene però dopo i dati dello studio principale.

## Dati
* USDJPY a un minuto, HistData, `forex/ricerca/dati.py`, 2016-2024.
* Feste giapponesi: file del governo https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv (gratuito; risponde, controllato il 1° gennaio 2027); si salva in
  `forex/ricerca/dati/p001/`. Chiusure delle banche aggiunte: 31 dicembre, 1, 2 e 3 gennaio.

## Giorni di scadenza (noti in anticipo)
Il 5, 10, 15, 20, 25 di ogni mese e l'ultimo giorno lavorativo del mese. Se il 5, 10, 15, 20 o 25 non è lavorativo in Giappone (sabato, domenica, festa), si
usa il giorno lavorativo giapponese precedente. Due date che cadono sullo stesso giorno contano una volta. Circa 70 giorni l'anno, circa 640 in nove anni
(stima dal calendario, non contata sui dati).

## Segnale, entrata, uscita (ora di Tokyo, che non ha ora legale; a New York sono le 18:00 d'inverno e le 19:00 d'estate del giorno prima)
Il segnale è il calendario: noto il giorno prima.
* **A (fissata)**: compra USDJPY all'apertura del minuto delle **8:00** di Tokyo, esce all'apertura del minuto delle **9:55**.
* **B**: come A; in più alle 9:55 vende USDJPY (stessa quota) e chiude all'apertura del minuto delle 11:00.
* **C**: come A con entrata alle **9:00** di Tokyo (apertura della borsa di Tokyo).
Non si entra alle 7:00: d'inverno sono le 17:00 di New York, l'ora che costa di più.

## Prezzo mancante
Entrata: primo minuto fra l'ora prevista e 5 minuti dopo; se non c'è, quel giorno non si entra. Uscita: primo prezzo dall'ora prevista in poi.
I giorni saltati si contano e si scrivono.

## Quote e leva
Valore della posizione: **5 volte** il conto (10.000 $), ricalcolato a ogni entrata sul conto di quel momento. Mai più di una posizione. Nessuno stop,
nessun obiettivo (la durata è di due ore). Mai tenuta alle 17:00 di New York: interessi zero.

## Spese
Prezzo di HistData = vendita; chi compra paga `prezzo × (1 + spese.differenza("USDJPY", istante))`, che comprende il ricarico dell'intermediario di 0,01% per
giro. Scarto `spese.scarto` (0,002%) per ogni ordine. Un ordine entro 5 minuti da un dato forte o da una riunione di banca centrale (anche giapponese):
differenza e scarto per 3. La tabella ha USDJPY per il 2024; gli altri anni si aggiungono e devono esserci prima del calcolo.

## Conto a mente
Spese per giro: ricarico 1 punto base + differenza all'ingrosso circa 0,5 (la sera di New York; stima, da leggere nella tabella) + due scarti 0,4 = **circa 1,9 punti base**.
70 giorni × (4 lordi − 1,9) × leva 5 = **circa 7% l'anno**. Con 2 punti base lordi: zero. I 4 punti lordi sono un'ipotesi (4-5 punti dello yen): il numero non è
stato letto nello studio.
Come può chiudere in guadagno ogni anno: 70 volte l'anno, verso fisso, due ore di rischio; serve che il guadagno netto medio resti intorno a 2 punti base in
tutti gli anni. Probabilità di passare l'esame stimata: **0,10**.

## Esame (2016-2024)
Con `ricerca/esame.py`, serie del guadagno netto del conto in frazione per ogni giorno di `dati.calendario()`, 0 nei giorni fermi: guadagno netto positivo dopo
tutte le spese; **nessun anno dal 2016 al 2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80, contando solo le tre versioni di
questa prova. Si giudica la versione A; B e C si riportano e non la sostituiscono.
Accanto, senza decidere: 15 gennaio 2015 (fuori periodo, se i dati ci sono), 7 ottobre 2016, 3 gennaio 2019 (banche chiuse in Giappone: non si scambia),
5 agosto 2024; conto con la differenza doppia; giorni di scadenza contro gli altri giorni lavorativi alle stesse ore (solo per capire).

## 2025-2026 (solo dopo esame e revisione)
Stesso codice, versione A. Passa se: guadagno netto positivo, Sharpe almeno la metà di quello 2016-2024, discesa massima non oltre 1,5 volte.

## Cosa la farebbe fallire
Guadagno lordo medio sotto circa 3,5 punti base; un anno in perdita (yen in forte salita); spese della sera di New York più alte del previsto (soprattutto il
lunedì di Tokyo, domenica a New York); effetto consumato perché noto; interventi o riunioni della banca del Giappone nei giorni di scadenza.
