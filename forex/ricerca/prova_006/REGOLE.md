# Prova 006 (forex): di notte, ordini a limite ai lati del prezzo sulle coppie in cui tutti e due i paesi dormono

Scritta il 1° gennaio 2027 (strategy-scout-forex, giro delle 10:55 UTC), prima di ogni calcolo. Nessun prezzo è stato guardato.

## La domanda
Nelle ore asiatiche, uno spostamento insolito di una coppia fra due valute europee o americane torna indietro prima dell'apertura di Londra, abbastanza da pagare le differenze più larghe della notte?

## Perché e fonte
* Chi paga: chi è costretto a scambiare fuori dagli orari del proprio mercato (turismo, carte, rimesse, ordini di clienti asiatici) in un momento con pochi compratori; chi sta fermo con un ordine a limite fa da banco.
  Nelle ore in cui nessuno dei due paesi è aperto arrivano poche notizie, quindi lo spostamento è più spesso rumore.
* Studi vicini: «Liquidity provision in the overnight foreign exchange market», Journal of International Money and Finance
  (https://www.sciencedirect.com/science/article/abs/pii/S0261560604001123); Breedon e Ranaldo 2013 sulle differenze fra le ore del giorno. Nessuno dei due prova questa regola: l'idea è nostra e dei forum.
* Forum: sistemi «night scalper» su mql5.com (per esempio https://www.mql5.com/en/blogs/post/768712 e le discussioni su https://mql5.com/en/forum/179042). I guadagni dichiarati non contano; il difetto citato più spesso è la differenza larga intorno alle 17:00.
* Parenti: forex 2 (valute gemelle che tornano, ogni giorno), forex 3 (dollaro ai cambi di riferimento). Domanda diversa: dentro la notte, con ordini in attesa, uscita la mattina.

## Dati
Prezzi a un minuto 2016-2024 (`ricerca/dati.py`), `ricerca/spese.py`. Niente di nuovo da scaricare. I prezzi sono di **vendita**: vedi la regola di riempimento.

## Universo (deciso prima)
Le 10 coppie fra dollaro americano, euro, sterlina, franco e dollaro canadese: EURUSD, GBPUSD, USDCHF, USDCAD, EURGBP, EURCHF, EURCAD, GBPCHF, GBPCAD, CADCHF.
Fuori yen, australiano e neozelandese, svegli di notte. Si giudica tutto il gruppo.

## Segnale e ora
* `P0` = ultimo prezzo prima delle **19:00** di New York (dopo l'ora delle differenze larghe).
* `s` = mediana, sulle ultime 20 notti finite, dello spostamento massimo da `P0` (il più grande fra massimo − `P0` e `P0` − minimo) fra le 19:00 di New York e le **07:00 di Londra**, in percentuale di `P0`.
* Ognuna delle due città con la sua ora legale.

## Entrata, uscita, quote
* Dalle 19:00 alle **24:00** di New York: ordine a limite di acquisto a `P0 × (1 − k·s)` e di vendita a `P0 × (1 + k·s)`. Massimo una operazione per coppia e per notte.
* Riempimento (più severo per via del solo prezzo di vendita): l'acquisto a livello L si riempie solo se il prezzo di acquisto, `prezzo × (1 + differenza)`, scende fino a `L × (1 − differenza)`; la vendita solo se il prezzo
  di vendita sale fino a `L × (1 + differenza)`.
* Obiettivo: ritorno a `P0`, a limite (stessa regola di riempimento). Stop: a distanza `3·s` da `P0`, a mercato con lo scarto. Uscita di tutto il resto alle **07:00 di Londra**, a mercato.
* Nello stesso minuto stop e obiettivo: vale lo stop. Nel minuto dell'entrata l'obiettivo non vale.
* Nessuna notte di interessi (si apre e si chiude fra due chiusure delle 17:00).
* Quota: ogni posizione **0,5 volte il conto**; massimo 5 volte in tutto; massimo 4 posizioni sulla stessa valuta nello stesso verso (2 volte il conto). Rifiuto in ordine di riempimento, poi alfabetico.

## Versioni (solo queste; la fissata è la A)
* **A (fissata)**: k = 1, obiettivo `P0`, stop `3·s`.
* B: k = 1,5, obiettivo `P0`, stop `3·s`.
* C: k = 1, senza obiettivo: stop `3·s` e uscita alle 07:00 di Londra.

## Spese
Differenza intera per ogni andata e ritorno secondo l'ora di entrata e di uscita (`spese.differenza`), scarto solo sugli ordini a stop o a mercato (`spese.scarto`). Lo stesso conto si mostra anche con la differenza doppia.

## Prezzo mancante
Se manca `P0` o ci sono meno di 15 notti valide fra le ultime 20, la coppia non opera. Minuti mancanti non si riempiono; se manca il prezzo delle 07:00 di Londra si esce al primo dopo. Si contano le notti saltate.

## Il conto a mente (stime mie, non lette dai dati)
* Operazioni: livello toccato circa nel 15-20% delle notti; 10 × 260 × 0,17 = circa 440 l'anno. Il calcolatore le conta prima di ogni rendimento.
* Guadagno medio ipotizzato prima delle spese: **0,04%**. Nessuno studio dà il numero per questa regola.
* Spese stimate: 0,02% a giro (di notte più larghe, specie sugli incroci). Il calcolatore scrive la media vera.
* Conto: 440 × (0,04% − 0,02%) × 0,5 = circa **4-5% l'anno**.
* Come può chiudere ogni anno in guadagno: centinaia di piccole operazioni in notti diverse; regge solo se il ritorno c'è in tutti gli anni e se nessuna notte di notizie (Brexit, 7 ottobre 2016) mangia un anno.
* Probabilità che passi l'esame: **circa 8%**.

## Esame (2016-2024)
Guadagno netto del conto positivo dopo tutte le spese; **nessun anno del 2016-2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80, sulla sola serie della versione A, contando le 3 versioni
(`ricerca/esame.py`). Serie: un numero per ogni giorno di `calendario()`, 0 nei giorni senza operazioni.
Accanto, senza decidere: 23-24 giugno 2016 e 7 ottobre 2016 (cadono di notte), 3 gennaio 2019, 5 agosto 2024; il 15 gennaio 2015 è fuori dai dati (la mossa del franco fu alle 9:30 di Zurigo, dopo l'uscita: si dice);
quota del guadagno per valuta; differenza doppia; quota uscita a stop.

## 2025-2026 (solo dopo «esame intero: passa» e PASS del revisore)
Passa se la versione A, con lo stesso codice, ha guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024 e discesa massima non oltre 1,5 volte.

## Cosa la fa fallire
Il guadagno che sparisce con la regola di riempimento severa o con la differenza doppia; il guadagno concentrato nei minuti subito dopo le 19:00 (artefatto delle differenze sul solo prezzo di vendita: il calcolatore
riporta il guadagno per ora di entrata); gli stop che cancellano mesi di piccoli guadagni; un anno in perdita.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* La differenza si paga una volta, dentro i prezzi, non due. Comprato: paga L (prezzo d'acquisto), esce al prezzo di vendita. Venduto: riceve L (prezzo di vendita), ricompra al prezzo d'acquisto `prezzo × (1 + differenza)`; l'obiettivo del venduto si riempie solo se il prezzo d'acquisto scende fino a `P0 × (1 − differenza)` e paga P0. Ordini a limite senza scarto; stop e uscite a mercato con lo scarto.
* Lo stop del comprato scatta sul prezzo di vendita, quello del venduto sul prezzo d'acquisto. Se il minuto apre già oltre lo stop si esce all'apertura.
* `P0` è un prezzo di vendita. Livelli riempiti in ordine di tempo; nello stesso minuto tutti e due i livelli: si salta la notte e si conta.
* La domenica sera conta come notte normale; il venerdì non c'è.
