# Forex 073: ordini in attesa contro i movimenti, a gradini di prezzo, dal programma degli autori

Regole scritte il 2 gennaio 2027, prima di ogni calcolo di rendimento. Di questa idea sono stati contati solo i casi (cambi di direzione del prezzo, 2016-2024).

## 1. Idea, chi paga, fonte
Si tengono ordini in attesa di acquisto sotto il prezzo e di vendita sopra. Chi ha fretta di comprare o vendere sposta il prezzo e paga chi gli sta di fronte ad aspettare; quando il prezzo torna indietro di un gradino, il pezzo si richiude in guadagno. Si perde quando il movimento non torna.

Fonte: Golub, Glattfelder, Olsen, «The Alpha Engine: Designing an Automated Trading Algorithm», 2017, SSRN 2951348, e il programma pubblico degli autori (`Code`, copia in `/home/user/antonvongolub/code/`: `LimitOrders/CoastlineTrader.java`, `Runner.java`, `LocalLiquidity.java`, `LimitOrder.java`, `AlphaEngine.java`; insieme `code.java`). Il programma si legge e non si esegue. **Queste regole vengono dai sorgenti, non da un riassunto.** L'articolo non è stato letto (il blocco ha fermato l'estrazione del testo); la storia dei cambi del deposito degli autori non è stata guardata.

Parente: **forex 66**. Domanda diversa: qui si prova il programma degli autori riportato punto per punto dai sorgenti (soglie, fasce, ordine degli eventi, indicatore di agitazione), sulle candele di un minuto con esecuzione severa degli ordini in attesa.

## 2. Coppie
**Il gruppo che si giudica** è l'elenco di `code.java` (24 nomi: uno attivo, AUDCAD, e 23 nel commento accanto), tutte fra le nostre 48:
AUDCAD AUDJPY AUDNZD AUDUSD CADJPY CHFJPY EURAUD EURCAD EURCHF EURGBP EURJPY EURNZD EURUSD GBPAUD GBPCAD GBPCHF GBPJPY GBPUSD NZDCAD NZDJPY NZDUSD USDCAD USDCHF USDJPY.

Coppie in cui compare ogni valuta: euro 7, yen 7, dollaro 7, australiano 6, canadese 6, sterlina 6, neozelandese 5, franco 4 (somma 48). Non sono 24 scommesse diverse. Si riporta per ogni valuta l'esposizione netta media e massima.

Accanto, **senza decidere**: le 23 del commento (senza AUDCAD), tutte le 48 insieme, ognuna delle 48 da sola. Una coppia da sola passa solo se supera l'esame contando nella probabilità tutte le coppie e versioni provate. Per la lira si riporta anche il conto con 20 punti di interesse in più per chi la vende.

## 3. Il programma, punto per punto

### 3.1 Otto operatori per coppia
Quattro soglie: **0,25%, 0,5%, 1%, 1,5%** (d = 0,0025; 0,005; 0,01; 0,015). Per ogni soglia un operatore che **solo compra** per aprire e uno che **solo vende** per aprire. Sono indipendenti: ognuno ha i suoi pezzi, i suoi ordini, i suoi contatori.

### 3.2 I tre contatori di movimenti di ogni operatore
Un contatore ha quattro numeri: soglia al rialzo (su), soglia al ribasso (giù), scatto al rialzo (s_su), scatto al ribasso (s_giù). Tutti in multipli di d:

| Pezzi in mano (valore assoluto della quantità) | Chi compra: su, giù, s_su, s_giù | Chi vende: su, giù, s_su, s_giù |
|---|---|---|
| meno di 15 | 1; 1; 1; 1 | 1; 1; 1; 1 |
| da 15 a meno di 30 | **0,75; 1,50**; 0,75; 0,75 | **1,50; 0,75**; 0,75; 0,75 |
| 30 o più | **0,50; 2,00**; 0,50; 0,50 | **2,00; 0,50**; 0,50; 0,50 |

Quindi chi compra ed è carico aspetta un calo più ampio per cambiare direzione verso il basso (1,5 d, poi 2 d) e si accontenta di un rimbalzo più piccolo (0,75 d, poi 0,5 d). Chi vende è lo specchio. «Pezzi» è la **quantità** (somma delle grandezze), non il numero delle operazioni.

Tutti e tre i contatori si aggiornano a **ogni** prezzo, anche quando non sono in uso.

Stato di un contatore: verso (+1 salita, −1 discesa), estremo, riferimento. All'inizio verso +1, estremo = riferimento = primo prezzo di mezzo. Livelli:
* verso +1: **cambio** = estremo·exp(−giù) (sotto); **scatto** = riferimento·exp(+s_su) (sopra);
* verso −1: **cambio** = estremo·exp(+su) (sopra); **scatto** = riferimento·exp(−s_giù) (sotto).

A ogni prezzo:
* verso −1: se il prezzo di vendita è ≥ cambio: verso +1, estremo = riferimento = prezzo di vendita, si ricalcolano i livelli, **evento di cambio**. Altrimenti, se il prezzo di acquisto è < estremo: estremo = quel prezzo, si ricalcola il cambio; se è anche < scatto: riferimento = estremo, si ricalcola lo scatto, **evento di scatto**.
* verso +1: se il prezzo di acquisto è ≤ cambio: verso −1, estremo = riferimento = prezzo di acquisto, **evento di cambio**. Altrimenti, se il prezzo di vendita è > estremo: estremo = quel prezzo, si ricalcola il cambio; se è anche > scatto: riferimento = estremo, **evento di scatto**.

**Scatti successivi nella stessa direzione**: dopo un cambio, ogni ulteriore tratto di ampiezza s (d, 0,75 d o 0,5 d secondo il contatore) oltre l'ultimo riferimento è un nuovo evento. Il riferimento diventa il prezzo raggiunto, non il livello teorico.

### 3.3 L'indicatore di agitazione (uno per operatore)
È un quarto contatore, con soglia **d** nei due versi e scatto **2,525729·d**. All'inizio verso −1. Verso −1: cambio se ln(vendita/estremo) ≥ d (poi verso +1, estremo = riferimento = vendita); altrimenti estremo = minimo degli acquisti, e se ln(riferimento/estremo) ≥ 2,525729 d: riferimento = estremo, scatto. Verso +1: lo specchio.

A ogni evento (solo allora): `memoria = a·s + (1−a)·memoria`, con **a = exp(−2/51) = 0,96155**, s = 0,08338161 per un cambio e 2,525729 per uno scatto. Il peso quasi tutto sul **nuovo** evento è così nel programma e resta.
`liquidità = 1 − Φ(√50 · (memoria − H1) / √H2)`, con p = exp(−2,525729), H1 = −p·ln p − (1−p)·ln(1−p), H2 = p·(ln p)² **−** (1−p)·(ln(1−p))² − H1² (il segno meno è del programma e resta). Φ è la normale con l'approssimazione di `Tools.CumNorm` (1 oltre 6, 0 sotto −6).
Coefficiente: 1 se liquidità ≥ 0,5; 0,5 se fra 0,1 e 0,5; 0,1 se sotto 0,1. Memoria e liquidità partono da 0 (coefficiente 0,1 fino al primo evento). Con questi numeri il coefficiente vale in pratica 1 se l'ultimo evento è stato un cambio e 0,1 se è stato uno scatto.

### 3.4 Grandezza dei pezzi
Base dalla quantità in mano: **1** sotto 15, **0,5** da 15 a meno di 30, **0,25** da 30. Grandezza di un ordine che apre o aggiunge = base × coefficiente di agitazione, fissata quando l'ordine è messo (non cambia mentre aspetta). Un ordine che richiude ha la somma delle grandezze dei pezzi che richiude.

### 3.5 Quali ordini si mettono (a un evento, o all'inizio, o dopo aver chiuso tutto)
Contatore in uso: quello della fascia della quantità in mano. **Basso** = il minore fra il suo cambio e il suo scatto; **alto** = il maggiore. Ogni ordine ricorda se il suo livello è un «cambio» o uno «scatto».

Chi compra:
* senza pezzi: **solo un acquisto** al livello basso, grandezza di 3.4. Nessuna vendita.
* con pezzi: un acquisto al livello basso (aggiunta), grandezza di 3.4; e una vendita al livello alto dei soli pezzi **richiudibili**, cioè quelli con alto − livello del pezzo ≥ d · livello del pezzo. Se non ce ne sono, nessuna vendita.

Chi vende: specchio (senza pezzi solo una vendita al livello alto; con pezzi un'aggiunta al livello alto e un acquisto al livello basso dei pezzi con livello del pezzo − basso ≥ d · livello del pezzo).

**Quando un pezzo si richiude da solo**: quando viene eseguito l'ordine opposto che lo contiene. La prova usa sempre la **d dell'operatore**, non le soglie del contatore in uso. Vale anche per il primo pezzo (in `code.java` no).

### 3.6 Spostamento degli ordini (solo senza eventi)
Si guarda il livello di cambio **L** del contatore in uso. Si spostano solo gli ordini nati su un «cambio»; quelli nati su uno «scatto» restano fermi.
* Acquisto, si sposta solo **verso l'alto** (L > livello dell'ordine): per chi compra sempre; per chi vende (è la richiusura) solo se ha **più di un** pezzo.
* Vendita, si sposta solo **verso il basso** (L < livello): per chi vende sempre; per chi compra solo se ha più di un pezzo.
* Se l'ordine spostato è una richiusura, l'elenco dei pezzi richiudibili e la grandezza si rifanno al nuovo livello; se non resta nessun pezzo, l'ordine si toglie.

### 3.7 L'obiettivo che chiude tutto
`guadagno della posizione = guadagni dei pezzi già richiusi in questa posizione + Σ sui pezzi aperti di (prezzo − livello)·verso / livello × grandezza`, col prezzo di vendita per chi compra e di acquisto per chi vende. Se è ≥ obiettivo si chiude **tutto a mercato**, si azzerano pezzi e ordini e si mettono subito gli ordini nuovi.

**Il programma con gli ordini a limite non definisce l'obiettivo**: la variabile che confronta non è mai dichiarata e la funzione che dovrebbe calcolarla è vuota («TODO»), chiamata con il primo ordine della posizione ogni volta che si è senza pezzi. In `code.java` il controllo e il calcolo sono pure vuoti, ma a ogni operatore è passata come obiettivo la sua soglia d. Quindi, **completamento nostro, scritto prima**: obiettivo = **d × grandezza del primo pezzo** della posizione.

### 3.8 Ordine degli eventi a ogni prezzo (per ogni operatore)
1. si aggiorna l'indicatore di agitazione;
2. si aggiornano i tre contatori e si segnano i loro eventi;
3. al primo prezzo in assoluto: si mettono gli ordini (3.5) e basta;
4. si guarda se è eseguito l'acquisto; **solo se no**, la vendita. Se un ordine è eseguito: si aggiorna la quantità, si aggiunge o si toglie il pezzo (un pezzo richiuso rende (livello di vendita − livello di acquisto)/livello del pezzo × grandezza); se non restano pezzi la posizione è chiusa e si azzera; si toglie l'ordine opposto;
5. si sceglie il contatore con la **nuova** quantità; se ha avuto un evento a questo prezzo: si tolgono tutti gli ordini e si rimettono (3.5);
6. altrimenti: obiettivo (3.7); se non è raggiunto, spostamento (3.6).

### 3.9 Dove le due versioni del programma differiscono
Vale quella con gli ordini a limite. `code.java` invece: entra a mercato sugli eventi; richiude ogni pezzo quando il suo guadagno arriva a d, mai il primo; parte col verso −1; dopo un cambio usa l'altro lato del prezzo come estremo; ha una variabile sui pezzi dell'operatore opposto che in pratica non cambia niente. Nessuna di queste si usa.

## 4. Dal prezzo continuo alle candele di un minuto (scelte nostre, scritte prima)
* **Prezzi**: HistData a un minuto (`dati.minuti`). Ogni minuto diventa una fila di prezzi: per chi compra apertura, **massimo, minimo**, chiusura; per chi vende apertura, **minimo, massimo**, chiusura (l'ordine sfavorevole, senza usare la chiusura per sceglierlo). Dentro il minuto ogni tratto si percorre a passi uguali di al massimo 0,005%; fra un minuto e l'altro è un salto solo. Si possono saltare i passi che non toccano nessun livello, solo se il risultato è identico.
* **I segnali non usano la differenza fra i prezzi** (`forex/README.md`, «Le scelte fisse»): contatori, indicatore, obiettivo e livelli vedono prezzo di vendita = prezzo di acquisto = prezzo di HistData. La differenza entra solo nell'esecuzione. È uno scostamento dal programma, che usa i due lati.
* **Ordine in attesa eseguito solo se il prezzo passa oltre**. Con diff = `spese.differenza(coppia, istante, forti)` e m = diff − 0,007%: un acquisto al livello L è eseguito se prezzo·(1+m) ≤ L·(1−diff); una vendita se prezzo ≥ L·(1+diff). Si paga o si riceve L, mai meglio, anche dopo un salto. Il tocco non basta mai.
* **Ordine toccato e non ancora passato** (il prezzo arriva a L ma non oltre di diff): i contatori e l'indicatore continuano; l'operatore non toglie, non mette, non sposta ordini e non controlla l'obiettivo. Finisce in due modi: (a) il prezzo passa oltre: eseguito, poi passi 4-6 contando anche gli eventi avvenuti nell'attesa; (b) il prezzo torna dal lato di partenza di diff (acquisto: prezzo ≥ L·(1+diff); vendita: prezzo ≤ L·(1−diff)): non eseguito; se nell'attesa il contatore in uso ha avuto un evento, ordini tolti e rimessi al prezzo di adesso; altrimenti si riprende da 6. Con diff = 0 si torna esattamente al programma (con ≤ al posto di <). Senza questa regola l'evento toglierebbe l'ordine un attimo prima che il prezzo lo passi.
* **16:55-18:00 di New York**: nessun ordine di acquisto in attesa è eseguito (né apertura né richiusura).
* **Notizie forti** (`forti`): entro 5 minuti dalle ore fisse di `forex/README.md` e dalle riunioni di `ricerca/banche_centrali.csv`.
* **Chiusura a mercato dell'obiettivo**: chi compra riceve prezzo·(1−`spese.scarto`); chi vende paga prezzo·(1+m)·(1+scarto), con m dell'istante.
* **Commissione**: 0,0035% del valore a **ogni** ordine, in attesa o a mercato (0,007% a giro), tolta dal guadagno. Sugli ordini in attesa è la scelta prudente.
* **Interessi**: `spese.notte(coppia, giorno, verso)` su ogni pezzo aperto alle 17:00 di New York, notte tripla compresa, sui due versi separatamente anche se sulla stessa coppia si compensano.
* **Dollari**: guadagni e valore dei pezzi convertiti col cambio (`dati.in_dollari`) del giorno in cui si contano.
* **Prezzo mancante**: non succede niente; gli ordini restano, le posizioni si valutano all'ultimo prezzo, le notti si contano lo stesso. Al ritorno un ordine saltato è eseguito al suo livello. Si contano i minuti mancanti nel 2023 e i giorni senza nessun prezzo.
* **Storia**: contatori e indicatori girano dal primo prezzo del **2015** senza ordini; il primo ordine è del 1° gennaio 2016. Non si parte da zero come il programma.
* **Fine periodo**: nessuna chiusura forzata; i pezzi aperti restano valutati.

## 5. Quote, leva, serie
* **Unità** (un pezzo di grandezza 1) nel gruppo di 24: **0,2% del conto** (20 $ su 10.000). Il pezzo più piccolo è 0,025 unità (0,50 $): serve un intermediario che accetti 1 unità di valuta.
* **Tetto** (il programma non ne ha): valore aperto di una coppia, somma degli otto operatori ai valori d'ingresso, al massimo 5/24 del conto, cioè 104 unità. Così il conto intero non supera **5 volte**. Un ordine che apre o aggiunge e lo supererebbe non si esegue (si toglie, l'operatore aspetta il prossimo evento); le richiusure passano sempre. Si scrive quante volte succede, la leva media e massima.
* Nello stesso minuto gli operatori si elaborano in ordine fisso: comprano 0,25, 0,5, 1, 1,5, poi vendono 0,25, 0,5, 1, 1,5.
* **Un calcolo per coppia** con unità 4,8% e tetto 5 volte (coppia da sola). **Gruppo = media delle 24 serie**; le 48 = media delle 48. Grandezze in frazione fissa del conto (non si ridimensionano i pezzi già aperti).
* **Serie**: un numero per ogni giorno di `dati.calendario()`, conto valutato alle 17:00 di New York con i pezzi aperti: richiusi più variazione degli aperti (comprati al prezzo, venduti al prezzo·(1+m), meno la commissione di uscita), meno interessi.

## 6. Versioni (tre, la prima è fissata)
1. **V1, fissata**: il programma degli autori come sopra, obiettivo = d × grandezza del primo pezzo.
2. **V2**: obiettivo = d × 1 unità, qualunque sia il primo pezzo.
3. **V3**: nessuna chiusura totale; si richiude solo con gli ordini in attesa.

Nessun'altra variante. Ogni versione in `varianti.csv`.

## 7. Prova sul prezzo a caso, prima dei dati veri
* 500 serie finte di un anno (260 giorni di 1.440 minuti), prezzo iniziale 1, senza tendenza: ogni 5 secondi p ← p·(1 + σz), z normale, σ = 0,10/√(260·1440·12) (10% l'anno). Semi da 1 a 500. Le candele di un minuto si fanno da questi prezzi e passano per lo **stesso programma** con V1; differenza, scarto, commissione, interessi, notizie e fascia serale **a zero o spente**; unità e tetto come per la coppia da sola; pezzi aperti valutati alla fine.
* **Metro**: M = somma di tutti i guadagni netti (chiusi e aperti) / somma dei valori di tutti i pezzi aperti nel tempo; t = media del guadagno annuo delle serie / (deviazione / √500).
* **Soglia**: passa se |M| ≤ 0,01% **e** |t| ≤ 3. Altrimenti ci si ferma, si cerca l'errore e non si guarda nessun rendimento vero. Le regole non si toccano per farla passare.
* In più: su 20 serie, confronto fra il calcolo sulle candele e lo stesso sui prezzi ogni 5 secondi (informa).
* Controllo a mano prima del calcolo intero: un acquisto, una vendita, una richiusura, una chiusura per obiettivo, una notte di interessi.

## 8. Esame (2016-2024) e accanto
Con `esame.esame(serie, sharpe_versioni)` sulla serie del gruppo: guadagno netto positivo dopo tutte le spese, **nessun anno in perdita**, t robusto da 3, probabilità che non sia fortuna da 0,80 contando le tre versioni. Si giudica V1.
Accanto, senza decidere: mesi in guadagno su 100; 15 gennaio 2015 (calcolo a parte: storia dal 2014; i tassi del 2015 non ci sono, interessi a zero e detto), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; discesa massima e perdita peggiore dentro il giorno, minuto per minuto; differenza doppia; guadagno lordo diviso in pezzi richiusi, chiusure per obiettivo e pezzi ancora aperti; pezzi richiusi l'anno e guadagno medio per pezzo prima e dopo le spese; quota di guadagno per valuta.

## 9. Il 2025-2026
Solo con «esame intero: passa» e PASS del revisore. Stesso codice, stato dei contatori e pezzi aperti portati avanti dal 31 dicembre 2024 (si conta il guadagno dal 1° gennaio 2025). **Passa** se: netto positivo, 2025 e 2026 (fino al 30 ottobre) ciascuno in guadagno, Sharpe almeno la metà di quello 2016-2024, discesa non oltre 1,5 volte.

## 10. Cosa la fa fallire
Un solo anno del 2016-2024 in perdita (il pericolo vero: un movimento lungo in un verso lascia pezzi aperti in perdita, non c'è uscita di sicurezza); netto non positivo dopo interessi e commissione; t sotto 3 o probabilità sotto 0,80; la prova sul prezzo a caso non superata (allora non c'è risultato); il tetto di leva toccato così spesso che il programma provato non è più quello (si scrive in cima se oltre 5 ordini di apertura su 100 sono rifiutati).

## 11. Il conto a mente
Contati sulle chiusure di minuto 2016-2024, 24 coppie (solo movimenti, nessun guadagno): cambi di direzione l'anno per coppia, in media, **999** alla soglia 0,25%, **273** allo 0,5%, **75** all'1%, **34** all'1,5%.
* Pezzi richiusi: dell'ordine di 1.400 l'anno per coppia, **33.000 sul gruppo** (stima). Ognuno rende lordo almeno d (media pesata circa 0,37%).
* Con grandezza media 0,55 (ipotesi) e unità 0,2%: le richiusure danno circa **13% lordo l'anno**, ma **non è il guadagno**: i pezzi ancora aperti perdono, e su un prezzo a caso le due cose si annullano. Resta positivo solo quanto i prezzi tornano indietro più del caso.
* Studio: circa 21% lordo su 23 coppie nel 2006-2013 (riassunto di terzi, CXO Advisory, che scrive «all'anno»; la nostra lettura, **non verificata**, è che sia il totale di 8 anni, coerente con una discesa massima dichiarata di 0,71%: circa 2,4% l'anno).
* Spese: commissione circa 36 volte il conto scambiato × 0,007% = **0,25% l'anno**; interessi **0,75% l'anno per ogni volta il conto tenuta aperta** (da 0,75% a 3,75%); la differenza fra i prezzi si paga solo nelle chiusure a mercato e rende più rare le esecuzioni.
* Quindi, se lo studio ha ragione e la nostra lettura è giusta: circa 2,4 − 0,25 − 0,75 = **1,4% l'anno** con esposizione media di una volta il conto. È poco; la probabilità che l'esame passi è bassa.

**Come può chiudere in guadagno ogni anno**: decine di migliaia di piccole richiusure su 24 coppie e nei due versi, se in nessun anno i movimenti a senso unico lasciano in pezzi aperti più di quanto le richiusure hanno incassato.

## 12. File di uscita
`serie_V1.csv`, `serie_V2.csv`, `serie_V3.csv`, `serie_coppie_V1.csv.gz`, `per_coppia.csv`, `operazioni_V*.csv.gz` (solo ore, coppia, verso, soglia, grandezza, guadagni in frazione: niente prezzi), `varianti.csv`, `prova_a_caso.csv`. Dati di passaggio in `forex/ricerca/dati/p073/`.
