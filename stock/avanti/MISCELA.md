# La miscela sul conto demo (misura in avanti)

Decisione del proprietario, 11 novembre 2026: «ok, metti la miscela sul demo [...] fai in modo che questi ritardi non si ripetano mai più».
La prova 25 (`stock/prove/P025_miscela.md`) batte il tenere lo SPY sullo Sharpe (1,08 contro 0,89) ma non si distingue dal caso
(Sharpe corretto 0,05) e il periodo chiuso delle sue parti è già usato: la conferma può venire solo da qui, in avanti. Regole scritte
prima della prima operazione; una modifica vuol dire una misura nuova.

## Le regole (quelle delle prove 7, 15 e 16, senza numeri nuovi)

**Lo stesso conto demo della prima candela** (decisione del proprietario, 12 novembre 2026: «usa quello attuale»; dal 24 novembre c'è
anche la prova 45, su VOO, `GAMMA.md`: le strategie nel conto sono tre). Le strategie non si toccano: si dividono per **titolo** (la miscela compra solo SPY e QQQ, mai fra le azioni della prima candela) e ognuna ha il
suo **capitale virtuale** (100'000 dollari fino al 6 dicembre 2026, **10'000 dal 7 dicembre**), su cui calcola quantità e rendimento (`stock/avanti/conto.py`). Il conto vero ha quindi
un'esposizione di più volte il suo valore (di giorno fino a circa 3,8 volte con la leva della miscela, revisione del 5 dicembre 2026):
è solo il contenitore, e usa il margine del conto demo. Sei parti da un sesto
del capitale: tre regole × SPY e QQQ.

* **Prima della banca centrale (prova 7):** il giorno di borsa prima del comunicato si compra alle 14:00 di New York, il giorno del
  comunicato si vende alle 13:59. Date: `stock/dati/fomc.py` (`COMUNICATI_AVANTI`, dal sito della Federal Reserve).
* **Più investiti con il mercato calmo (prova 15):** l'ultimo giorno di borsa di ogni settimana, quota = 16% / volatilità annua delle
  ultime 21 sedute, fra 0 e 1,5; la parte si muove solo se cambia di almeno il 10%.
* **Metà fuori quando la salita la fanno in poche (prova 16):** l'ultimo giorno di borsa di ogni mese, la quota dei membri attuali
  dell'S&P 500 sopra la propria media di 200 sedute; dal 50% in su la parte è investita al 98%, sotto al 49%.
* **La leva (dal 7 dicembre 2026):** ogni parte compra 1,5 volte quello che dicono le regole (`LEVA` in `miscela.py`); il prestito lo
  fa il margine del conto demo. Le decisioni delle regole non cambiano.
* **Gli ordini:** le parti comprano e vendono solo SPY e QQQ: gli ordini si sommano. Le decisioni di fine settimana e di fine mese si
  eseguono **all'apertura** del giorno dopo, come nelle prove. Niente ordini sotto il 10% di una parte.
* **La partenza:** alla prima sera le regole della calma e dell'ampiezza decidono subito con i dati di quel giorno (senza aspettare
  la fine della settimana o del mese); la regola della banca centrale parte dal primo comunicato dopo.

## I ritardi: chi avvia non deve essere puntuale

Come per la prima candela, ogni avvio lancia il comando `auto` (`stock/avanti/miscela.py`, funzione `cosa_fare`), che guarda l'orologio
di New York. **La sera** si può decidere a qualunque ora fra le 19:00 (da quando Alpaca accetta gli ordini «all'apertura») e un quarto
d'ora prima dell'apertura dopo: un ritardo di ore non cambia niente. **La banca centrale** (16 giorni l'anno) è l'unica con un'ora
precisa: il giro resta acceso e aspetta le 14:00 o le 13:59, fino a 5 ore e 20 minuti prima; l'ingresso in ritardo di più di 20 minuti
si salta, **l'uscita non si salta mai** (in ritardo si vende subito, o all'apertura dopo). Avvii: GitHub ogni mezz'ora, le routine
della sessione «trading stock», e dal 6 dicembre 2026 il server (cinque avvii al giorno agli orari di New York, `stock/avanti/vps/`). Niente doppioni: ordini con nome unico e stato
in `miscela_stato.json`.

## I numeri

Ogni decisione in `miscela_diario.csv`, i valori di fine giornata delle due strategie in `valori.csv`, e sulla Plancia (`/azioni/strategie/miscela`); ogni lunedì nel riepilogo al
proprietario, accanto al tenere lo SPY e alla prova 25 sugli stessi giorni.

## Cosa il demo può dire e cosa no (audit del 27 novembre 2026)

Sul passato (2'054 giorni in comune con lo SPY di Yahoo) la miscela ha Sharpe 1,08 contro 0,87 dello SPY, con una correlazione
giornaliera di 0,89. L'errore della differenza fra i due Sharpe (Jobson e Korkie con la correzione di Memmel) è 0,47 dopo un anno di
giorni, 0,27 dopo tre; già sugli 8,2 anni del passato la differenza vale z 1,29, e arriva a 2 solo dopo circa 20 anni. Quindi **il
demo non può dire, in mesi o in pochi anni, se la miscela batte lo SPY**: qualche mese buono o cattivo è caso. Può dire se il programma
fa quello che il passato prevede (ordini eseguiti, costi, quote decise, perdite nei giorni agitati). Va detto anche che la miscela
**guadagna meno dello SPY** (+139% contro +217% sugli stessi giorni; 11,3% l'anno contro 15,8%): vince sul rischio (volatilità 10,4%
contro 18,2%, beta 0,51, alfa 3,2% l'anno), non sul guadagno. Calcolo rifatto dalla sessione il 27 novembre con la serie
`prove/serie/P025_miscela.csv`.

## Le deviazioni (scritte quando succedono)

* **12 novembre 2026 — i primi ordini non sono stati eseguiti.** La miscela è partita la mattina del 12 (l'avvio delle 9:10 di New
  York ha fatto la «sera» dell'11, come previsto dalle regole sui ritardi): SPY +37 e QQQ +34, ordini a mercato «all'apertura»
  (`opg`) mandati alle 9:11. Sul conto demo sono **scaduti alle 9:31 senza esecuzione** (letto da Alpaca con il comando di sola
  lettura `ordini`). La miscela quindi il 12 novembre non era investita: valore 100'000, nessuna perdita e nessun guadagno.
  Da qui gli ordini della sera sono **ordini a mercato «day» mandati a borsa chiusa**, che Alpaca tiene in coda fino all'apertura
  (nome nuovo `miscela-sera-{giorno}-g-{titolo}`); gli ordini vecchi della miscela si cancellano, e un ordine con lo stesso nome già
  scaduto o cancellato non conta più come mandato. La sera del 12 si rifà a mano (`rifai_sera`). Le regole della strategia non
  cambiano: si compra all'apertura come nelle prove.
* **27 novembre 2026 — le correzioni del programma** dopo l'audit (`stock/AUDIT_2026-11-27.md`, sezione 3), con l'ok del proprietario del 27 novembre («sì, fai le 19 correzioni») e la revisione separata del codice (`avanti/REVISIONE_AUDIT.md`). Le regole non cambiano. La calma e l'ampiezza si ricalcolano quando la
  settimana (o il mese) della prossima seduta è diversa da quella dell'ultima decisione salvata nello stato: prima, se saltava la sera
  dell'ultimo giorno della settimana o del mese, la decisione saltava per tutta la settimana o tutto il mese; ora si prende la sera
  dopo e il diario scrive «decisa in ritardo». Una posizione della prima candela o della prova 45 rimasta da un altro giorno non
  sposta più il valore della miscela («tutto il resto» del conto): conta con il suo guadagno non realizzato dentro la sua strategia,
  e le sue uscite hanno un nome «rim» che il conto riconosce dai nomi degli ordini su Alpaca (`REGOLE.md`). Per questo la sera e la
  banca centrale non si fermano più quando c'è una posizione rimasta (la prima versione di queste correzioni le fermava: con i file del
  repository vecchi di qualche minuto avrebbe saltato la vigilia della banca centrale senza motivo). Un ordine ritrovato per nome ma
  rifiutato o cancellato conta come non mandato; se la ricerca per nome fallisce si scrive «DA VERIFICARE» e si passa al fondo dopo. I valori di fine
  giornata alla chiusura ufficiale e le tasse sulle vendite come scritto in `REGOLE.md`. Un gruppo di titoli che fallisce nell'ampiezza
  si riprova un titolo alla volta. La riserva della sera parte anche dalla routine delle 8:15.
* **5 dicembre 2026 — la leva 1,5.** Il proprietario, dopo la misura 85 (`prove/M085_risultati.md`): «Sì procedi miscela 1.5». Ogni
  parte compra 1,5 volte quello che dicono le regole: l'esposizione di oggi (circa il 46% del capitale virtuale, con la calma bassa)
  diventa circa il 70%; il massimo delle regole (tutte e tre al massimo) passa da circa 114% a circa 172% del capitale virtuale.
  Un **tetto di sicurezza** (`ESPOSIZIONE_MASSIMA`) ferma il giro con un errore, prima di mandare ordini nuovi e senza salvare lo
  stato, se l'esposizione totale calcolata supera quel massimo o un fondo è negativo (gli ordini vecchi della miscela della stessa sera
  possono essere già stati cancellati; il tetto guarda la somma, non ogni fondo: revisione, punto AZ2). La soglia dei piccoli ordini resta il 10% di un sesto del capitale. Il prestito lo fa il margine
  del conto demo: con l'equity di circa 96'000 dollari il margine della notte è di circa 192'000, sopra il massimo della miscela (circa
  168'000) se la prima candela e la prova 45 non hanno posizioni rimaste la notte. **Il margine di giornata è 4 × (equity − il
  mantenimento delle posizioni tenute la notte)**, non quattro volte l'equity: con il mercato calmo (la calma a 1,5) nei giorni della banca
  centrale può mancare qualche migliaio di dollari (stima del revisore: circa 1'300 alla vigilia, circa 10'900 il giorno del comunicato,
  con il mantenimento al 30%), e la prova 45, che entra per ultima, verrebbe rifiutata (`REVISIONE_LEVA.md`, punto AZ1). Si controlla
  con `controlla` martedì 8 e mercoledì 9 dicembre (vigilia e giorno del comunicato). **Da verificare**: se il demo
  di Alpaca addebita gli interessi del prestito (nella misura 85 costavano il tasso dei buoni del Tesoro più l'1,5%); se li addebita,
  entrano nel valore della miscela, perché il conto li toglie dall'equity. In vigore dalla prima sera dopo il commit (lunedì 7
  dicembre, ordini all'apertura di martedì 8), con la revisione separata del percorso degli ordini prima del commit. **Da qui la misura
  in avanti è nuova**: il confronto è con 1,5 volte la miscela della prova 25, con gli interessi letti dal conto (il demo ritocca solo sopra la soglia e
  paga gli interessi, se li paga, solo sul debito vero; la misura 85 li faceva pagare ogni giorno su metà del capitale), non con la
  miscela senza leva. Sopra il 100% di esposizione i ritocchi della sera comprano dopo le salite e vendono dopo le discese: è la leva
  costante della misura 85 (punto AZ5). Revisione separata: `REVISIONE_LEVA.md`, **APPROVE**.

* **6 dicembre 2026 — la ripartenza pulita su un conto demo nuovo.** Il proprietario: «puliamo del tutto i dati del paper per le 3
  strategie e ricominciamo puliti da lunedì, voglio vedere i trade ogni gg»; ha azzerato lui il conto demo di Alpaca («fatto ma ho messo
  30k per essere più reali») e, visti i numeri (con 1'000 a strategia la prima candela e la miscela non comprerebbero nemmeno un'azione
  intera), ha scelto **10'000 dollari virtuali per strategia** (un terzo del conto; risposta alla domanda della sessione del 6 dicembre).
  I dati del periodo vecchio sono in `archivio/2026-12-04/` (non si cancella niente). La fotografia della partenza è scritta a mano
  (`conto_condiviso.json`: conto 30'000, partenza il 6 dicembre). Il capitale di ogni strategia sta in `conto.py`
  (`CAPITALE_STRATEGIA`); prima di ogni ordine il valore virtuale si controlla (fermo se è zero, negativo o sopra tre volte il capitale).
  I lavori di GitHub salvano un file alla volta (prima un file mancante faceva saltare tutto il salvataggio). Revisione separata:
  `REVISIONE_RIPARTENZA.md`. Da qui la misura in avanti è nuova. Con 10'000 le quantità sono piccole (azioni intere): la miscela con la leva 1,5 tiene da 0 a 17'150 dollari di SPY e QQQ (poche quote, e la soglia del 10% di un sesto vale circa 167 dollari, cioè ogni quota di differenza). La prima sera è quella del primo avvio dopo il commit (domenica 6 dicembre, dopo le 19:00 di New York): gli ordini partono all'apertura di **lunedì 7**. Con il conto da 30'000 il margine non manca (potere d'acquisto 60'000; il punto AZ1 di `REVISIONE_LEVA.md` non vale più).
