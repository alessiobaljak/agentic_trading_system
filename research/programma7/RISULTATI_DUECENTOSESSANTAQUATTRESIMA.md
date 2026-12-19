# Risultati prova 264: il funding fra Binance e Bybit senza rischio di prezzo

### Riepilogo
Esito secondo l'esame scritto prima: **non promettente** per A e per B. Il motivo e' uno solo: nel 2023 il conto perde (A -3,2%, B -1,4%); l'esame in vigore da' probabilita' 0,968 (A) e 0,984 (B), t 3,84 e 3,61 (sopra le soglie), ma "ogni anno positivo" non e' rispettato. Discesa piccola (A -7,8%, B -4,3%, sotto il 15%). Sharpe 3,7 e 3,8. Il guadagno pero' e' piccolo: circa 12% (A) e 8% (B) l'anno composto, contro il 57% annuo di F5. Correlazione con F5 settimana per settimana: 0,10 (A) e 0,08 (B).

### La prova come e' scritta e scala di tempo
Citata da `research/programma7/DUECENTOSESSANTAQUATTRESIMA.md` (commit 68ffaa0): ogni lunedi' alle 00:00 d7 = media dei 7 giorni prima di (funding Bybit - funding Binance); A le 10 monete con |d7| piu' grande (gamba 15%), B le 20 (gamba 7,5%); dove il funding e' piu' alto si vende, dove e' piu' basso si compra; tenuta fino al lunedi' dopo, la coppia che resta si tiene; spese a limite. Scala: settimanale (decisione del lunedi'), conto seguito giorno per giorno. Periodo: lunedi' 4 gennaio 2021 (come F5) - domenica 29 dicembre 2024, 208 settimane, 1456 giorni.

### Implementazione
`research/programma7/duecentosessantaquattresima.py` (commit di partenza 374e500; il file e' ancora non committato). Pannello di sviluppo (`vault.pannello_sviluppo`), universo di F5 del lunedi', file Bybit solo 2020-2024. Controllo del periodo chiuso sulle serie salvate: passato.

### Varianti provate
2 (A e B). Registro: `research/trials/duecentosessantaquattresima.csv`. Il file contiene anche due righe A e B della prima esecuzione, con conto NaN per un errore di codice mio (NaN dei prezzi Bybit moltiplicati per pesi zero), non risultati; corretto senza cambiare nessun parametro, rilanciato, e una riga di nota lo spiega. Valgono le righe dopo la nota.

### Risultati
| | A (10 coppie) | B (20 coppie) |
|---|---|---|
| coppie per settimana (media, min-max) | 9,6 (5-10) | 18,1 (5-20) |
| settimane | 208 | 208 |
| rendimento composto 4 anni | +57,2% | +37,7% |
| guadagno l'anno composto | 12,0% | 8,4% |
| Sharpe su 365 giorni | 3,71 | 3,78 |
| discesa piu' grande (giornaliera) | -7,8% | -4,3% |
| 2021 / 2022 / 2023 / 2024 | +30,2 / +11,9 / **-3,2** / +11,5 | +20,2 / +9,1 / **-1,4** / +6,6 |
| funding incassato l'anno (punti) | 18,4% | 13,8% |
| differenza di prezzo l'anno (punti) | +0,5% | +0,7% |
| spese l'anno (punti, a limite + scarto) | 7,5% | 6,4% |
| esame in vigore: probabilita, t | 0,968; 3,84 | 0,984; 3,61 |
| correlazione con F5 (208 settimane) | 0,10 | 0,08 |
Il prezzo si annulla: peggiore settimana per differenza di prezzo 3,7% (A), 1,9% (B). Serie: `risultati_duecentosessantaquattresima/settimane_A.csv.gz`, `settimane_B.csv.gz` (colonna `netto`, piu' F5 accanto), `giorni_*.csv.gz`, `esame.json`, `soglia_d7.json`, `riepilogo.json`. Le spese a mercato sono nella colonna `spese_mercato`.

Quanto deve essere grande la differenza dei funding: per una coppia tenuta una sola settimana le spese sono 4 x (0,02% + 0,02% di scarto) = 0,16% della gamba, cioe' d7 almeno 0,023% al giorno (circa 8,3% l'anno). Con scarto 0,01% e' 0,017% al giorno; a mercato 0,041% al giorno. Il d7 medio scelto e' 0,076% (A) e 0,058% (B) al giorno; nel 36% (A) e nel 67% (B) delle settimane la coppia meno buona sta sotto la soglia di una settimana (si salva quando la coppia resta piu' settimane).

### Variante migliore e sensibilita'
Nessuna e' promettente. A guadagna di piu' (12% contro 8%) ma ha una discesa piu' grande; B ha Sharpe uguale (3,78 contro 3,71), meno discesa. Le due sono molto vicine tra loro, stesso anno negativo (2023).

### Anomalie e possibili errori di motore o dati
* Il 2021 ha poche monete su Bybit: in alcune settimane solo 5 coppie (minimo), non 10 o 20; i pesi non sono riscalati (la gamba resta 15% o 7,5%), quindi l'esposizione in quelle settimane e' sotto il 300%.
* Le monete rilanciate del pannello (`<SIMBOLO>_prima_del_<giorno>`) non si abbinano per nome a Bybit e restano fuori.
* La liquidazione del motore ufficiale non e' applicata: il conto e' giornaliero con pesi fissi; gambe al 15% su due borse con prezzi non cadono mai a rischio nei dati (discesa max 7,8%), ma un salto intragiornaliero non e' visto.
* Il rendimento giornaliero di Bybit usa apertura-apertura sulle candele giornaliere di Bybit, come il pannello fa per Binance.

### Varianti non previste che proporrei (non eseguite)
Soglia minima di |d7| sotto la quale non si apre la coppia (le coppie con differenza sotto 0,023% al giorno non pagano le spese); riscalare le gamba quando le coppie sono meno di 10 o 20.

### Domande aperte
Letture scelte per i punti ambigui:
1. Spese: 0,02% a limite su ogni gamba e ogni ordine (entrata e uscita), piu' scarto pieno (0,01% su BTC, ETH, SOL, 0,02% altre) anche sul limite, uguale su Bybit; la lettura piu' cara e semplice. Niente mercato.
2. La coppia che resta si tiene senza ribilanciare i pesi (niente costo); se cambia verso paga uscita e entrata.
3. Guadagno con pesi fissi per la settimana (sulla frazione del conto del lunedi'), conto composto ogni giorno; spese a inizio settimana.
4. d7 solo con tutti e 7 i giorni di funding su Bybit e su Binance; coppia ammessa solo con le candele di Bybit di tutta la settimana e nell'universo di F5 del lunedi'. Meno di N coppie disponibili: si apre quel che c'e'.
5. Il funding di Bybit si somma per giorno UTC (eventi da 8, 4 o 1 ora); riga del 1970 mai letta.
6. Prezzo = chiusure dei due perpetui, letto come rendimento giornaliero apertura-apertura (come il motore) e non come chiusura-chiusura.
7. Esame "ogni anno positivo" sul composto di ogni anno solare; anno 2021 intero (parte da gennaio, A 2021 +30,2%: guadagna molto con poche monete).
8. Domanda: la soglia di discesa e' valutata sul conto giornaliero (senza candele a 1 ora).
