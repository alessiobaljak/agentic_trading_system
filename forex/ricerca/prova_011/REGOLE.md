# Prova 011 — Il rimbalzo sulla cifra tonda in giornata, su 28 coppie (si scambia contro il movimento, con ordini in attesa)

Scritta il 1° gennaio 2027 (giro delle 12:05 UTC), prima di ogni calcolo. Idea del proprietario: «fare proprio trading candele, proprio pure day trading», su tutte le coppie. Regola di pietra: strategia indipendente, si vede prima il 2016-2024.

## Perché dovrebbe funzionare
* Osler, «Support for Resistance: Technical Analysis and Intraday Exchange Rates», Federal Reserve di New York, Economic Policy Review, luglio 2000 (https://www.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.pdf): sui livelli pubblicati dalle banche (marco, yen, sterlina, 1996-1998) il prezzo si ferma o torna indietro entro 15 minuti più spesso che su livelli a caso (circa 57-64% contro 54-55% nella tabella a cinque giorni); molti di quei livelli sono cifre tonde.
* Osler, «Currency Orders and Exchange Rate Dynamics» (Journal of Finance, 2003): gli ordini di incasso si ammucchiano **sulle** cifre tonde e frenano il prezzo; quelli di protezione stanno **subito oltre**.
* Chi paga: chi entra a mercato contro un muro di ordini di incasso. Noi facciamo la parte di quegli ordini.
* Limite onesto: dati vecchi, effetto piccolo (pochi punti di percentuale sulla frequenza) e le spese lo possono mangiare tutto.

## Dati
Prezzi a un minuto 2016-2024 (`dati.py`). Nient'altro.

## Universo (deciso ora)
`coppie.PRINCIPALI + coppie.INCROCI`, 28 coppie. Giudizio **su tutto il gruppo**; ogni coppia da sola si riporta accanto, senza decidere.

## La candela, i livelli e il segnale
Orario di **Londra** (ora legale britannica). La giornata va dalle 07:00 alle 16:00 di Londra.
* `ampiezza` = media dei 14 giorni precedenti di (massimo − minimo)/apertura, misurati dalle 07:00 alle 21:00 di Londra; noto il giorno prima.
* Cifre tonde: multipli di **0,0100** (di **1,00** per le coppie con lo yen).
* Alle 07:00, con il primo prezzo `P`: livello alto = prima cifra tonda sopra `P × (1 + 0,15·ampiezza)`; livello basso = prima cifra tonda sotto `P × (1 − 0,15·ampiezza)`.

## Entrata e uscita (versione A)
* Alle 07:00: **ordine di vendita a limite** sul livello alto e **ordine d'acquisto a limite** sul livello basso, validi fino alle 15:00 di Londra. Al massimo un'entrata per livello al giorno e una posizione alla volta per coppia (con una posizione aperta l'altro ordine è sospeso; se il suo prezzo viene passato in quel tempo, è annullato).
* Eseguito solo se il prezzo passa oltre il livello di almeno una differenza (vendita: prezzo ≥ livello × (1 + differenza); acquisto: `prezzo × (1 + differenza)` ≤ livello × (1 − differenza)); riempito al livello.
* **Protezione**: 0,25·ampiezza oltre il livello. **Obiettivo**: 0,25·ampiezza dall'altra parte (ordine a limite, stessa regola di esecuzione).
* **Fine giornata**: uscita a mercato alle 16:00 di Londra. Mai la notte: nessun interesse.
* Stesso minuto con protezione e obiettivo: vale la protezione. Nel minuto di entrata conta la protezione, non l'obiettivo. Protezione saltata: si esce all'apertura del minuto.
* **Prezzo mancante**: nessun prezzo entro le 07:15, o meno di 10 giorni validi per l'ampiezza: niente ordini quel giorno; manca l'uscita: primo prezzo dopo. Si contano i salti.

## Quote e leva
Ogni posizione **0,3 volte il conto**. Al massimo 16 posizioni insieme (4,8 volte) e al massimo 6 nello stesso verso sulla stessa valuta (1,8 volte); le esecuzioni oltre il tetto, in ordine di tempo (a parità in ordine alfabetico), si saltano.

## Spese
`spese.differenza` intera per giro (metà all'entrata, metà all'uscita), anche per gli ordini a limite (prudenza); `spese.scarto` sulla protezione e sull'uscita di fine giornata. **Per 3** per le esecuzioni nei primi 5 minuti dopo le 07:00, le 09:30 e le 12:00 di Londra e le 08:30 e le 10:00 di New York.

## Versioni (al massimo tre; fissata la A)
* **A (fissata)**: come sopra.
* **B**: livelli ogni 0,0050 (0,50 per lo yen).
* **C**: «candela di rifiuto»: niente ordine a limite; se una candela di 15 minuti (07:00-15:00) tocca il livello e chiude dalla parte di partenza, si entra a mercato al minuto dopo, contro il tocco; protezione 0,05·ampiezza oltre l'estremo della candela, obiettivo pari alla distanza di protezione, stessa uscita di fine giornata.

## Conto a mente
Esecuzioni contate (senza rendimenti): **circa 2.550 l'anno** (da 2.020 a 3.150), circa 10 al giorno. Protezione e obiettivo circa 0,17% (0,25 × ampiezza di 0,7%); spesa circa 0,027%, cioè 0,16 volte l'obiettivo: **per pareggiare serve riuscire 58 volte su 100**. Spese l'anno: 2.550 × 0,3 × 0,027% = circa 21% del conto. **Ipotesi** con 60 su 100 (la zona dello studio): netto 0,007% × 0,3 × 2.550 = circa **+5% l'anno**; con 56 su 100 si perde.
Come può chiudere ogni anno in guadagno: solo se la frenata sulle cifre tonde resta di almeno 8 punti sopra la metà in ogni anno. È difficile.

## L'esame (2016-2024)
Guadagno netto positivo dopo tutte le spese; **nessun anno del 2016-2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80 sulla sola serie del gruppo, contando le tre versioni (`esame.py`). Serie: un numero per ogni giorno di `calendario()`, 0 nei giorni fermi. Accanto, senza decidere: ogni coppia da sola; quota per valuta; frequenza di obiettivo, protezione e fine giornata; differenza doppia; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (il 15 gennaio 2015 è fuori dai dati).

## 2025-2026 (solo se passa esame e revisore)
Stesso codice, versione A, stesse coppie: netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Riuscite sotto il 58%; un anno in perdita; guadagno che esiste solo se l'ordine a limite si considera eseguito al semplice tocco (vietato); perdite grandi nei giorni di tendenza forte.

## Parenti
Crypto 136 (numeri tondi su Bitcoin ed Ether, seguendo il passaggio) e crypto 171 (supporti e resistenze): qui si scambia il rimbalzo, sulle cifre dove nel mercato dei cambi si ammucchiano gli ordini di incasso dei clienti. Prova 6 del forex (ordini a limite di notte): altra ora, altro livello.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* **La differenza si paga una volta sola per giro, dentro i prezzi** (i prezzi del file sono di vendita). Chi compra a mercato paga `prezzo × (1 + differenza)`, chi vende riceve `prezzo`; chi compra con un ordine a un livello paga il livello quando il prezzo d'acquisto, `prezzo × (1 + differenza)`, ci arriva. Quando la spesa va per 3, si aggiungono altre due differenze e due scarti a quell'ordine.
* Lo stop di chi ha comprato scatta sul prezzo di vendita; quello di chi ha venduto sul prezzo d'acquisto. Se il minuto apre già oltre, si esce all'apertura.
* Il guadagno si riporta in dollari con il cambio del giorno prima.
* Un ordine a limite si riempie solo passando oltre il livello di una differenza, come scritto sopra, ma si paga il livello.
* Accanto, per tutte e 28 le coppie, in `per_coppia.csv`: operazioni, quota riuscita, guadagno prima e dopo le spese, anni in perdita, t. Informa, non decide.

## Tutte le 48 coppie (il proprietario, 1° gennaio 2027, prima di ogni calcolo: «Sterlina dollaro era un esempio ti ho detto di usare tutti i tipi di pair e monete»)
Il calcolo del gruppo di prima era appena partito ed è stato fermato: nessun file, nessun risultato. Si calcolano **tutte le 48 coppie** di `coppie.TUTTE`, con la versione A e le sue spese vere, e si fanno tre letture, tutte decise adesso:
1. **Gruppo delle 28** (principali e incroci): decide la prova, con le tre versioni, come scritto sopra.
2. **Gruppo delle altre 20** (scandinave, emergenti, Singapore, Hong Kong, corona danese, rand-yen): esame suo, versione A, stesse quote per coppia.
3. **Ogni coppia da sola**, versione A, con una posizione pari a 1 volta il conto: esame intero per ognuna delle 48, ma nella probabilità si contano **tutte le 48** (`sharpe_versioni` = gli Sharpe delle 48 coppie), perché provandone tante qualcuna va bene per caso. Una coppia che passa così va dal revisore come le altre; una che va bene ma non passa resta un numero nella tabella.
Una coppia senza operazioni si scrive lo stesso. In `per_coppia.csv`, per tutte e 48: operazioni, guadagno medio prima e dopo le spese, rendimento l'anno, discesa, anni in perdita, t, probabilità, passa o no.
* Cifre tonde per tutte le coppie, secondo il primo prezzo delle 07:00: passo **1,00** da 50 in su, **0,10** fra 5 e 50, **0,01** sotto 5 (per le 28 è uguale a prima). Versione B: metà passo.
* I tetti (16 posizioni, 6 nello stesso verso per valuta) valgono dentro ogni gruppo.
