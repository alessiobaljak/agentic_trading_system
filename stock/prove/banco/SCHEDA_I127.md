# Scheda I127 — gli annunci dei dividendi speciali

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I127 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Dopo l'annuncio di un dividendo speciale (una tantum) il prezzo continua a salire per qualche settimana: il mercato reagisce poco a
un'uscita di cassa certa.

* Ahn 2026, «The Special-Dividend Drift: Six Decades of Unmeasured Post-Announcement Returns»: **solo su SSRN, non letto**. Il numero
  (circa +1,2% fra le sedute +2 e +20 dopo l'annuncio; t 6,03 su 5'246 annunci 2003-2024) viene da un riassunto di terzi, non verificato.
* Contro: Chou, Liu e Zantout, *Quarterly Review of Economics and Finance* 49 (2009) (solo il riassunto su RePEc): sugli speciali
  1926-2001 nessun rendimento anomalo che regga; Boehme e Sorescu, *Journal of Finance* 57 (2002) (riassunto): inizi e riprese positivi
  solo a pesi uguali. Michaely, Thaler e Womack, NBER w4778 (scheda): https://www.nber.org/papers/w4778.
* Dettagli e fonti: `IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 1, e allegato C.

## 2. La forma

**C** (un evento, il titolo seguito per N giorni, coperto con lo SPY), comprato, **N = 19** giorni di borsa, con l'ingresso al **secondo**
giorno di borsa dopo l'annuncio (non al primo: la finestra dello studio parte dal giorno +2).

## 3. L'evento esatto

* **Cos'è:** un dividendo in contanti con il campo `special` vero nelle azioni societarie di Alpaca, di un membro dell'S&P 500 nel giorno
  0 qui sotto; fuori quelli con `foreign` vero e quelli con un `sub_type` (interessi o restituzione di capitale).
* **Quando è pubblico** (Alpaca non dà la data della dichiarazione): la **prima notizia** dell'archivio di Alpaca nei 60 giorni di
  calendario prima della data di stacco che ha il simbolo fra i suoi e, nel titolo, «special» e «dividend» (o «distribution»), senza
  badare a maiuscole e minuscole. Senza una notizia così l'evento si salta e si conta.
* **Giorno 0:** il giorno di borsa in cui la notizia è pubblica: lo stesso giorno se esce prima delle 9:30 di New York, altrimenti il
  giorno di borsa dopo.
* **Il verso e i tempi:** all'apertura del giorno **+2** si compra il titolo per il 2% del conto e si vende lo SPY per lo stesso valore; si
  chiude all'apertura del giorno **+21** (si tengono le sedute da +2 a +20).
* Un titolo con una posizione aperta non ne apre un'altra: un secondo speciale nei 60 giorni si salta e si conta. Al massimo 40 eventi
  aperti; oltre, saltati e contati.

## 4. I dati

* Azioni societarie di Alpaca (`dati/alpaca.py`, `azioni_societarie_di_piu`): oggi tiene la data di stacco e l'importo ma **non** i campi
  `special`, `foreign` e `sub_type`, che la risposta di Alpaca contiene (documentazione dell'API letta il 7 dicembre 2026): serve una
  piccola aggiunta al caricatore, non un caricatore nuovo.
* Archivio delle notizie di Alpaca (`dati/notizie.py`, come le prove 28, 46 e 51; licenza: mai un titolo nel repository).
* Prezzi giornalieri rettificati di Alpaca (il dividendo è dentro), membri dell'S&P 500 come le prove 30 e 70.
* Annunci dal 1° gennaio 2016 (inizio dell'archivio delle notizie) al 31 dicembre 2024. Gli speciali nell'S&P 500 sono stimati in circa 15
  l'anno (stima dello scettico, non contati).

## 5. La famiglia

**«dividendi»** (prove 40 e 55), con le idee I80 e I149.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 1): t atteso con i costi **circa 0,6** (da −0,2 a 1,5). Nel suo
scenario con metà dell'effetto tutto nelle grandi: +0,44% netto a evento, t 0,64; con le grandi senza effetto (Chou, Liu e Zantout) −0,16%.
Riscontro sui dati della raccolta per inizi e riprese 2016-2024: t 0,06, e −0,89 a pesi per valore.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Solo gli speciali** (la versione principale della riga): inizi, riprese e aumenti usano gli stessi dati ma sarebbero altre varianti.
* **L'S&P 500 e non tutto il mercato** come lo studio: pochi eventi, ma costi e dati già controllati. Il numero degli eventi e dei salti
  (senza notizia, posizione già aperta, tetto) va nei risultati.
* **La data dalla notizia e non dalla dichiarazione ufficiale:** se la notizia arriva dopo l'annuncio vero si entra più tardi, mai prima.
* **Il campo `special` di Alpaca non è mai stato usato:** prima del calcolo, senza guardare i prezzi, si contano gli speciali per anno; un
  anno senza nessuno speciale si scrive come anno senza eventi (non si corregge a mano).
* **La reazione dei giorni 0 e +1 non si prende** (lo studio parte dal +2): è la lettura che non conta l'effetto dell'annuncio stesso.
