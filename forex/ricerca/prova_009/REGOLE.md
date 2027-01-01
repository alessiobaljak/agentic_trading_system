# Prova 009 — La sterlina contro il dollaro da sola: «aspettare il colpo vero» all'apertura di Londra

Scritta il 1° gennaio 2027 (giro delle 12:05 UTC), prima di ogni calcolo. Idea del proprietario, con le sue parole: «Hai provato a fare trading di singole pair esempio GPB/ USD ? Ma anche di tutti i pair possibile tra le varie valute a fare proprio trading candele, proprio pure day trading?». La coppia (GBPUSD) l'ha scelta il proprietario prima di ogni calcolo. Regola di pietra: strategia indipendente, si vede prima il 2016-2024.

## Perché dovrebbe funzionare
* Kathy Lien, «Day Trading the Currency Market» (Wiley; edizioni successive «Day Trading and Swing Trading the Currency Market»), capitolo «Waiting for the Real Deal», scritto proprio per la sterlina contro il dollaro. Estratto letto il 1° gennaio 2027: https://c.mql5.com/forextsd/forum/9/real_deal_london_breakout_web.htm (trascrizione di terzi, non il libro).
* Meccanismo: all'inizio dell'Europa gli scambi sono pochi; gli operatori che vedono gli ordini dei clienti spingono il prezzo dove stanno gli ordini di protezione, poi arriva il movimento vero dei flussi (imprese, fondi, dati britannici) nel verso opposto. Gli ordini di protezione ammucchiati sono documentati da Osler, «Stop-loss orders and price cascades in currency markets» (Federal Reserve di New York, rapporto 150).
* Chi paga: chi compra la prima rottura, e chi ha l'ordine di protezione appena oltre la fascia.
* Limite onesto: la fonte non pubblica nessun guadagno medio misurato; è una regola da libro, probabilmente consumata.

## Dati
GBPUSD a un minuto, 2016-2024 (`forex/ricerca/dati.py`, già sul disco). Nient'altro. Il 2025-2026 è chiuso.

## La candela e la fascia
Candele a un minuto, orario di **New York** con la sua ora legale; ogni candela si conosce solo alla sua fine.
* **Fascia**: dalle 01:00 alle 02:00 di New York (l'ora fra l'apertura di Francoforte e quella di Londra, quando le ore legali coincidono). Alto = massimo, basso = minimo.
* **Finta**: dopo le 02:00 il prezzo va oltre l'alto (o il basso) di più di 25 pip (1 pip = 0,0001).
* **Colpo vero**: poi il prezzo torna e passa l'altro lato della fascia.

## Entrata e uscita (versione A)
* Dopo una finta in alto: ordine di vendita a stop 10 pip sotto il basso della fascia. Dopo una finta in basso: ordine d'acquisto a stop 10 pip sopra l'alto. L'ordine si piazza alla fine del minuto in cui la finta è nota ed è valido fino alle 11:00 di New York. Una sola operazione al giorno (la prima che scatta).
* **Protezione**: 20 pip dall'entrata (chiamati R).
* **Obiettivo**: a +40 pip (2R) si chiude metà. Sul resto una protezione che segue a 20 pip dal prezzo migliore raggiunto, aggiornata alla fine di ogni candela di 15 minuti, mai peggiore di quella di partenza.
* **Fine giornata**: tutto chiuso alle 12:00 di New York (le 17:00 di Londra, con le ore legali allineate). Mai la notte: nessun interesse.
* Stesso minuto con protezione e obiettivo: vale la protezione. Nel minuto di entrata conta la protezione, non l'obiettivo.
* Ordini d'acquisto: scattano quando `prezzo × (1 + differenza)` arriva al livello (il file ha il prezzo di vendita); ordini di vendita: quando il prezzo arriva al livello. Eseguiti al livello più lo scarto, o all'apertura del minuto se il prezzo ha saltato.
* **Prezzo mancante**: fascia con meno di 45 minuti, o meno di 300 minuti fra le 02:00 e le 11:00, il giorno si salta (e si conta). Manca il prezzo dell'uscita: primo prezzo dopo.

## Quote e leva
Valore della posizione = quello con cui la protezione vale **0,5% del conto** (circa 3,2 volte il conto con il cambio a 1,30), tetto 4 volte. Una posizione sola. Esposizione: tutta sterlina contro dollaro.

## Spese
`spese.differenza("GBPUSD", istanti)` (circa 0,022%, ricarico compreso) intera per ogni giro, metà all'entrata e metà all'uscita (metà valore per la metà chiusa a parte); `spese.scarto` (0,002%) su ogni ordine a stop o a mercato; l'obiettivo è un ordine a limite: senza scarto, eseguito solo se il prezzo passa oltre di almeno una differenza. **Per 3** differenza e scarto per gli ordini eseguiti nei primi 5 minuti dopo le 07:00 e le 09:30 di Londra e le 08:30 e le 10:00 di New York (tutti i giorni: prudenza, senza calendario).

## Versioni (al massimo tre; fissata la A)
* **A (fissata)**: come sopra.
* **B**: obiettivo unico a 40 pip sull'intera posizione, senza protezione che segue.
* **C**: come A con le soglie in proporzione all'ampiezza media dei 14 giorni prima (dalle 01:00 alle 12:00 di New York, noti il giorno prima): finta 0,35, distanza dell'ordine 0,14, protezione 0,28, obiettivo 0,56 di quell'ampiezza, chiuso metà.

## Conto a mente
Casi contati (senza guardare rendimenti) con le regole A: 2016: 88, 2017: 57, 2018: 77, 2019: 62, 2020: 94, 2021: 52, 2022: 74, 2023: 55, 2024: 42; **circa 67 l'anno**. Spesa di un giro circa 3,4 pip = 0,17 R; all'anno 67 × 0,5% × 0,17 = **circa 5,7% del conto di spese**. La fonte non dà un guadagno medio: **ipotesi** nostra, se il guadagno medio prima delle spese fosse 0,30 R, netto 0,13 R × 0,5% × 67 = circa **+4% l'anno**. Sotto 0,17 R si perde.
Come può chiudere ogni anno in guadagno: solo se la finta seguita dal colpo vero paga più di un sesto di R in modo stabile; con 42-94 casi l'anno un anno in perdita è probabile anche se la regola è buona.

## L'esame (2016-2024)
Guadagno netto positivo dopo tutte le spese; **nessun anno del 2016-2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80 sulla sola serie della strategia, contando le tre versioni di questa prova (`forex/ricerca/esame.py`). La serie è il guadagno netto del conto, un numero per ogni giorno di `calendario()`, 0 nei giorni fermi. Accanto, senza decidere: conto con differenza doppia; il 7 ottobre 2016 (sterlina), il 15 gennaio 2015 e il 3 gennaio 2019 (informativi; il 2015 è fuori dai dati); conto degli acquisti e delle vendite separati.

## 2025-2026 (solo se passa esame e revisore)
Stesso codice, versione A: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa massima non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita; t sotto 3; guadagno che sparisce con la differenza doppia si segnala; guadagno concentrato in pochi giorni di salti (7 ottobre 2016, referendum del 2016) si segnala; in un minuto con prezzo saltato riempimenti migliori del livello (errore del programma).

## Parenti
Prova 3 del forex (dollaro attorno ai cambi di riferimento): lì si entra a ore fisse, qui su un segnale di prezzo. Azioni 19, 126 e crypto 310, 327 (rotture in giornata): lì si segue la rottura, qui si entra contro la prima rottura, per gli ordini ammucchiati del mercato dei cambi.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* **La differenza si paga una volta sola per giro, dentro i prezzi** (i prezzi del file sono di vendita). Chi compra a mercato paga `prezzo × (1 + differenza)`, chi vende riceve `prezzo`; chi compra con un ordine a un livello paga il livello quando il prezzo d'acquisto, `prezzo × (1 + differenza)`, ci arriva. Quando la spesa va per 3, si aggiungono altre due differenze e due scarti a quell'ordine.
* Lo stop di chi ha comprato scatta sul prezzo di vendita; quello di chi ha venduto sul prezzo d'acquisto. Se il minuto apre già oltre, si esce all'apertura.
* Il guadagno si riporta in dollari con il cambio del giorno prima.
* L'obiettivo e la protezione si misurano dal prezzo d'entrata davvero pagato o ricevuto.

## Tutte le 48 coppie (il proprietario, 1° gennaio 2027, prima di ogni calcolo: «Sterlina dollaro era un esempio ti ho detto di usare tutti i tipi di pair e monete»)
Il calcolo del gruppo di prima era appena partito ed è stato fermato: nessun file, nessun risultato. Si calcolano **tutte le 48 coppie** di `coppie.TUTTE`, con la versione A e le sue spese vere, e si fanno tre letture, tutte decise adesso:
1. **Gruppo delle 28** (principali e incroci): decide la prova, con le tre versioni, come scritto sopra.
2. **Gruppo delle altre 20** (scandinave, emergenti, Singapore, Hong Kong, corona danese, rand-yen): esame suo, versione A, stesse quote per coppia.
3. **Ogni coppia da sola**, versione A, con il suo conto e il rischio dello 0,5% per operazione: esame intero per ognuna delle 48, ma nella probabilità si contano **tutte le 48** (`sharpe_versioni` = gli Sharpe delle 48 coppie), perché provandone tante qualcuna va bene per caso. Una coppia che passa così va dal revisore come le altre; una che va bene ma non passa resta un numero nella tabella.
Una coppia senza operazioni si scrive lo stesso. In `per_coppia.csv`, per tutte e 48: operazioni, guadagno medio prima e dopo le spese, rendimento l'anno, discesa, anni in perdita, t, probabilità, passa o no.
Per questa prova cambia anche la regola di base, sempre prima di ogni calcolo: 25 pip non hanno senso su coppie diverse dalla sterlina. Quindi:
* **A (fissata) è la regola in proporzione all'ampiezza** (quella che sopra si chiama C): finta 0,35, distanza dell'ordine 0,14, protezione 0,28, obiettivo 0,56 dell'ampiezza media dei 14 giorni prima.
* **B**: come A ma con obiettivo unico sull'intera posizione, senza protezione che segue.
* **C**: la regola del libro in pip, com'è scritta sopra, solo su sterlina-dollaro.
* Un gruppo è il conto diviso in parti uguali fra le sue coppie: la serie del gruppo è la media delle serie delle coppie. Ogni coppia tiene il tetto di 4 volte la sua parte.
