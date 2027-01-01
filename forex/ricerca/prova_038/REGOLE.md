# Prova 038: dopo una scossa di petrolio o oro, la valuta legata che è rimasta ferma la si segue fino a sera

Scritta il 1° gennaio 2027 (giro delle 17:40 UTC), prima di ogni calcolo e senza guardare nessun rendimento. I dati sono stati usati solo per contare i casi (2017, 2019, 2022).

## Perché dovrebbe funzionare
* Chi esporta petrolio (Canada, Norvegia) e metalli (Australia, Nuova Zelanda per le materie prime in genere) incassa in valuta estera e la converte nella propria: se la materia prima sale, la valuta del paese dovrebbe salire.
* Le notizie sulle materie prime le guardano prima quelli che scambiano le materie prime; importatori, esportatori e fondi lenti aggiustano dopo. Se dopo una scossa forte la coppia non si è ancora mossa, l'ipotesi è che si muova nelle ore successive. Paga chi deve convertire in quelle ore e non ha guardato la materia prima.
* **Dato mai usato nella ricerca del forex**: i prezzi a un minuto di petrolio (WTIUSD) e oro (XAUUSD) di HistData.
* Fonti: Chen e Rogoff, «Commodity currencies», Journal of International Economics, 2003; Ferraro, Rogoff, Rossi, «Can oil prices forecast exchange rates?», Journal of International Money and Finance, 2015 (https://www.nber.org/papers/w17998).
* **Onestà sulle fonti**: gli studi trovano un legame forte nello stesso giorno e debole o assente in ritardo; nessuno dà un guadagno in giornata. La probabilità che passi è bassa (stima 0,08). Si prova perché il dato è nuovo e la domanda è netta.
* Parenti (domanda diversa): forex 2 (valute gemelle che si allontanano e tornano) e forex 31 (le borse e la valuta il giorno dopo). Qui la guida è il prezzo di una materia prima, dentro la giornata.

## Dati
* Coppie: i minuti di HistData già scaricati (`forex.ricerca.dati.minuti`), 2016-2024. Spese `spese.py`, serie ed esame `esame.py`.
* Materie prime: HistData, archivio a un minuto, simboli `WTIUSD` e `XAUUSD`, 2016-2024. Controllato il 1° gennaio 2027: le pagine del 2016 e del 2024 ci sono; nel 2017 e 2022 circa 303-310 giorni, e l'unica ora vuota è le 17 di New York (la pausa vera), con l'ora corretta da `scarica.ora_vera`.
* Chi calcola scrive in `prova_038` una funzione di scaricamento che riusa `scarica._prendi`, `scarica._csv`, `scarica.ora_vera`, salva in `forex/ricerca/dati/p038/` e rifiuta ogni anno dopo il 2024 (salvo prova aperta).
* **Controllo prima del calcolo, per ogni anno e simbolo**: la pausa giornaliera deve cadere fra le 17 e le 18 di New York, d'estate e d'inverno. Se non cade lì, ci si ferma.
* Una candela della materia prima con prezzo sotto 1 dollaro o mancante non vale, e non valgono segnali per il resto di quel giorno.

## Coppie, decise prima
* **Gruppo principale (17), su cui si giudica**:
  * guida petrolio: USDCAD, EURCAD, GBPCAD, CADCHF, CADJPY, USDNOK, EURNOK;
  * guida oro: AUDUSD, EURAUD, GBPAUD, AUDCHF, AUDJPY, NZDUSD, EURNZD, GBPNZD, NZDCHF, NZDJPY.
* **Accanto, senza decidere**: USDMXN (petrolio), USDZAR e ZARJPY (oro); ognuna delle 20 da sola (1 volta il conto).
* Le altre 28 coppie non hanno una valuta legata a una di queste due materie prime (o ne hanno due, come AUDCAD): la regola non si può scrivere.
* Esposizione: le 7 coppie del petrolio sono in gran parte la stessa scommessa, e così le 10 dell'oro. Si scrive ogni giorno il netto per valuta e si riporta il massimo. Le scommesse indipendenti sono circa 2 al giorno di segnale, non 17.

## Segnale
* Candele di 1 ora, agli orari interi di New York (ora legale compresa). Valgono con almeno 15 minuti presenti.
* `r` = logaritmo fra la chiusura della candela e quella di 1 ora prima (se la candela di prima non vale, nessun segnale). `sigma` = deviazione standard di `r` della stessa ora di New York nei 60 giorni di scambio precedenti (almeno 40 validi), senza la candela di oggi. Si calcola così per la materia prima e per la coppia.
* **Scossa**: `|r / sigma|` della materia prima almeno 2, per le candele che finiscono dalle 3:00 alle 12:00 di New York.
* **Verso atteso** `d` = segno di `r` della materia prima, per +1 se la valuta legata è la prima della coppia e per -1 se è la seconda (USDCAD col petrolio su: si vende).
* **Coppia rimasta ferma**: `|r / sigma|` della coppia nella stessa ora sotto 1.
* L'ora del segnale è la fine della candela. Una sola operazione per coppia e per giorno: la prima scossa che soddisfa la regola.

## Entrata, uscita, quote
* Entrata a mercato al primo prezzo dal minuto :06 dopo la fine della candela (così si sta fuori dai 5 minuti con la spesa per 3); se non c'è un prezzo entro il :30, niente operazione.
* Uscita a mercato 4 ore dopo l'entrata, e comunque non oltre le 15:50 di New York. Se manca il prezzo si esce al primo dopo; se nel frattempo passano le 17:00 si conta la notte.
* **Protezione** (ordine a stop): 3 `sigma` orarie della coppia (quella dell'ora del segnale) dal prezzo di entrata, contro l'operazione. Nessun obiettivo.
* Quota di ogni posizione nel gruppo: **0,25 volte il conto** (17 × 0,25 = 4,25: la leva non supera 5). Conto di partenza 10.000 $.

## Le tre versioni (non se ne aggiungono)
* **A (fissata)**: come sopra.
* **B**: candele di 4 ore della griglia dalle 17:00 di New York, quelle che finiscono alle 5:00, 9:00 e 13:00; soglia della scossa 1,5; coppia ferma sotto 1; uscita alle 15:50 dello stesso giorno; protezione 3 `sigma` di 4 ore.
* **C**: come A senza il filtro della coppia ferma (si segue la materia prima in ogni caso). Serve a capire se conta il ritardo.

## Spese
* Differenza fra i prezzi: `spese.differenza` all'ora in cui si compra (media misurata nelle ore 8-15: da 0,019% di USDCAD a 0,040% di NZDCHF ed EURNOK), con le finestre per 3 e le scelte fisse di `forex/README.md`.
* Scarto: `spese.scarto` su ogni ordine a mercato e a stop.
* Interessi: di norma nessuno (si chiude in giornata); `spese.notte` se un buco obbliga a tenere oltre le 17:00.

## Conto a mente
* Casi contati: circa 90 giorni l'anno con una scossa per materia prima; con la coppia ferma circa 55 per coppia (da 29 a 69). Su 17 coppie circa **900 operazioni l'anno**.
* Nessuno studio dà il guadagno in giornata. Se il ritardo valesse 0,05% per operazione (un quinto di una candela di 4 ore), meno circa 0,03% di spese: 0,02% × 0,25 × 900 = **circa 4,5% l'anno**.
* Per chiudere in guadagno ogni anno: compra e vende, non paga interessi e ha circa 150 giorni di segnali; serve che il ritardo esista tutti gli anni, non solo nei crolli del petrolio.

## Esame (2016-2024, versione A, gruppo principale)
* Guadagno netto dopo tutte le spese positivo; **nessun anno del 2016-2024 in perdita**; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 sulla sola serie della strategia, contando solo le tre versioni (`esame.esame`). Una coppia da sola passa solo contando tutte le 20 coppie provate.
* Accanto: mesi in guadagno su 100; guadagno medio per operazione prima e dopo le spese; petrolio e oro separati; conto con differenza doppia; conto senza il 2020; quota del guadagno da una sola valuta; 15 gennaio 2015 (fuori dal periodo: si scrive «non calcolato»), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; perdita peggiore dentro il giorno.
* **Controllo contro il caso**: la versione A con le scosse spostate al giorno di scambio successivo, stessa ora. Informa, non decide.
* **Controllo a mano** prima del calcolo intero: un acquisto, una vendita e una protezione, con la candela della materia prima, la coppia, le ore e le spese.

## 2025-2026 (solo se passa e il revisore dà PASS)
Stesso codice, versione A, dal 1° gennaio 2025 al 30 ottobre 2026: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte. I prezzi di petrolio e oro del periodo chiuso si scaricano solo allora.

## Cosa la farebbe fallire
Guadagno medio prima delle spese non oltre la spesa; un anno in perdita; C uguale o meglio di A (il ritardo non conta); guadagno solo nel 2020 o nel 2022, o solo su una delle due materie prime; il controllo contro il caso che rende quanto la versione A.

## Aggiunta del 1° gennaio 2027, prima di ogni calcolo: il petrolio è il Brent
Chi calcola si è fermato perché il petrolio americano (WTIUSD) di HistData finisce il 1° dicembre 2023 e il 2024 non si scarica. Nessun rendimento era stato calcolato. La domanda non cambia: la guida è il prezzo del petrolio.
* **Guida petrolio: `BCOUSD`** (Brent, stessa fonte), per **tutto** il 2016-2024, senza mescolare i due. Dove sopra c'è scritto WTIUSD si legge BCOUSD.
* Controllato dalla sessione principale (`controllo_brent.py`, `controllo_brent.csv`): 308-313 giorni con prezzi ogni anno; il mercoledì mattina il minuto più agitato è quello delle 10:30 di New York (10:31 a marzo 2017), l'ora delle scorte americane, ogni anno, d'inverno, d'estate e a marzo; si muove insieme al WTI allo stesso momento dove ci sono tutti e due. L'ora è giusta.
* La pausa del Brent cade fra le 17 e le 20 di New York (fino alle 21 a marzo 2019), non solo fra le 17 e le 18: il controllo della pausa per BCOUSD si legge così. Le candele del segnale finiscono fra le 3:00 e le 12:00, quindi la pausa non le tocca. Per l'oro il controllo resta com'è.
* Tutto il resto resta parola per parola.
