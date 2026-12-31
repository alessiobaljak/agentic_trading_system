# Prova 339 (vendere le monete di tendenza contro le altre, stop a +25%): revisione del programma prima dell'apertura, 31 dicembre 2026

## Riepilogo e verdetto

**FAIL, da correggere prima di aprire: un punto solo, correzione piccola e già provata.** Non è un giudizio sull'idea. Il resto del programma fa quello che dicono le regole ed è uguale al mio calcolo scritto da zero.
Il primo gruppo non è stato aperto: per quelle entrate ho letto solo nomi, ore, volumi e l'esistenza dei file.

| Cosa regge | Cosa non regge |
|---|---|
| Eventi, filtro, ingressi e panieri del primo gruppo rifatti da zero: 258 entrate, 172 con un perpetuo, **148 ammesse, le stesse 148**; volumi uguali; 148 panieri su 148 con lo stesso numero di monete (minimo 68, mediana 100) | **Bloccante: la moneta tolta dal listino.** Il programma la riconosce quando mancano i prezzi, ma Binance continua a pubblicare il prezzo mark per settimane. Nel primo gruppo succede di sicuro: PNUT, venduta il 15 dicembre alle 22:00, non si scambia più dalle 12 del 16; 58 ore su 72 avrebbero prezzi a cui nessuno può uscire |
| `apri` e `avanti` girano dall'inizio alla fine; netto di ogni caso uguale al mio motore (differenza 3e-17; 2e-5 dove una moneta del paniere sparisce), stop, salto oltre lo stop, stop alla prima e all'ultima ora compresi | Medio: il programma non si accorge che il file del funding di dicembre manca: stima e dà lo stesso il giudizio definitivo (78 casi su 148 toccano dicembre). Effetto misurato piccolo: +0,03 punti a caso |
| L'errore della 255 è chiuso sui prezzi: un caso finito senza prezzi rimanda il giudizio e non mostra i rendimenti; provato con un giorno mancante per la venduta, per Bitcoin e per il paniere, e dal vero con PIEVERSE | Medio: se manca il file dei **volumi**, il caso finisce fra gli «esclusi» e il giudizio va avanti (20 vendute tolte su 97: nessun avviso). Nel primo gruppo non succede (0 su 24 esclusi); può succedere in avanti |
| Le estrazioni a caso: stesso filtro, stesso stop, stesso paniere, giorni tenuti insieme, monete diverse nello stesso giorno; rifatte da zero danno la stessa soglia (+1,75% contro +1,76%) | Medio: 8 entrate con un perpetuo e oltre 5 milioni di volume (EVAA 659 milioni, FIGHT 424, PIPPIN 137, PREDICT 69, PORTAL 44, BILL 34, KERNEL 34, SAPIEN 32) mancano dall'elenco dei nomi e spariscono nel conto «senza perpetuo» |
| La forza del giudizio è buona: a vantaggio zero dice «passa» nell'1-5% delle volte, a +1,9 punti nel 60-82% | A +1 punto passa solo il 28-34% delle volte: un vantaggio piccolo ma vero verrebbe quasi sempre bocciato |

## Cosa regge
1. **Eventi e filtro** (`trecentotrentanovesima.py:90-102, 241-279`). Rifatti senza importare niente (`audits/repro/prova339_2026-12-31.py nomi`): stesse 148 entrate, stesso ingresso, volume uguale a 5e-16.
2. **Nessuno sguardo nel futuro.** Volume: le 24 candele chiuse prima dell'ora dell'evento (`:264-265`). Paniere: volume della stessa ora e lista solo fino al giro dell'evento (`:116-118`). Ingresso da una a due ore dopo l'ora vera.
   L'universo comprende le monete tolte: 29 simboli dell'archivio mancano dall'elenco dei tipi, nessuno con candele fra il 7 novembre e il 17 dicembre (`... vecchi`).
3. **Regole di prezzo** (`:401-424`): stop a 1,25 per 1,01, apertura per 1,01 se già oltre, paniere fuori a fine ora, 72ª ora controllata sull'apertura. Archivio inventato con cinque situazioni di stop: 9 stop su 9 uguali (`... finto`).
4. **Spese e funding** (`:459-460`): 0,14% e 0,10%, segni giusti (chi vende incassa il positivo, chi compra lo paga), ogni gamba fino alla propria uscita. Provato con monete a 4 e a 8 ore.
5. **I cinque punti del giudizio** (`:543-564`) uguali alle regole; media, senza i tre migliori e spese doppie rifatti (differenza 0,0). Il conto da 1.000 USDT rifatto a mano è uguale (28 casi presi, 2 saltati, sui casi già visti).
6. **Una volta sola**: il secondo lancio di `apri` e di `avanti` si ferma; senza il consenso `apri` esce prima di leggere qualunque cosa. `avanti` con meno di 100 casi finiti non chiede nessun file di prezzo (0 richieste); con 110 casi prende i primi 100.
7. **I file dei prezzi ci sono tutti**: 7.841 su 7.841 per venduta e paniere, controllata solo l'esistenza (`... presenza`). Il primo gruppo non resterà «rimandato» per un file mancante.
8. **Nessun prezzo del primo gruppo risulta letto prima**: i file mark in archivio cominciano il 17 dicembre (5, per le 24 ore prima delle entrate del 18); il registro ha solo «cancello» e «prova a secco».
9. **Ordine delle date**: regole `15788a91` (06:16:54), punti chiusi e programma `e008870f` (06:41:09), poi solo il punto 12, il sì del proprietario (`9e0f479d`). Programma mai cambiato da allora.

### La forza del giudizio (`... forza`)
Prezzi del 2021-2024, 148 casi alle stesse ore e nei 37 giorni veri, 352 finestre (circa 32 che non si sovrappongono), stop, paniere e spese delle regole, senza funding. «Vantaggio» = quanto la moneta di tendenza rende in più di una venduta a caso.
La colonna centrale imita le monete di tendenza (si muovono 1,24 volte quelle a caso, misurato sui 35 casi già visti); l'ultima usa anche solo i periodi agitati come dicembre 2026.

| Vantaggio | monete qualunque | più agitate | più agitate, periodi agitati |
|---|---|---|---|
| 0 | 1,3% | 5,0% | 5,2% |
| +1,0 punti | 28% | 34% | 30% |
| **+1,9 punti** | **82%** | **74%** | **60%** |
| +3,0 punti | 99% | 96% | 91% |

* Decidono i punti 2 e 4. Il punto 3 (55% di casi giusti) dice sì nel 75-94% delle corse anche a vantaggio zero: non protegge, non fa danni.
* Il punto 4 vale 2,3% sulla carta e 6-9% con monete più agitate di quelle estratte; insieme agli altri quattro si resta al 5%.
* **I +1,9 punti venivano dalla 255 senza stop e senza MAGMA.** Con le regole di questa prova, sui 35 casi già visti (MAGMA compresa) il vantaggio sulle monete a caso è **−0,7 punti (t −0,34)**: con 35 casi l'incertezza è di 2,2 punti,
  quindi non dice né sì né no. È un'informazione, non entra nel giudizio e non è un motivo per ritoccare le regole.

## Oggetto
Programma `research/programma7/trecentotrentanovesima.py` a `e008870f`, regole `TRECENTOTRENTANOVESIMA.md` a `9e0f479d`, prova a secco in `risultati_trecentotrentanovesima/`. Una regola, un verso, nessuna variante. Il brief non conteneva giudizi sul risultato.
Verdetto formato prima di leggere il rapporto della 255.

## Checklist A-F
* **A. Dati.** Volumi interi: OK (0 casi con candele mancanti). Buco della raccolta: 60 ore dall'8 al 10 dicembre, dichiarato qui (un'entrata avvenuta nella pausa prende l'ora del giro dopo): OK. Funding: PROBLEMA (Medio 1). Moneta tolta: PROBLEMA (Bloccante 1).
  Periodi: OK, uguali alle regole (`:49-53`); il testo in `LETTURE` dice ancora «dal 7 novembre 00:00» (Basso).
* **B. Futuro e tempi.** OK (punti 2 e 3 sopra). Stop e uscita nella stessa candela: prima lo stop. Solo candele chiuse.
* **C. Esecuzione e costi.** Spese come da regole: OK; il paniere paga 0,10% senza scarto di prezzo, con lo scarto di sempre sarebbero 0,04 punti in più (Basso). Leva e liquidazione: non applicabile (misura per caso; perdita del caso limitata dallo stop, salvo salti dentro l'ora:
  lo scarto del 5% è riportato a parte). Minimi degli ordini: dichiarati non rispettati, conto descrittivo.
* **D. Misure.** Per settimana, rango, salita, stop, caso peggiore: presenti. Anno e clima di mercato: non applicabili (37 giorni).
* **E. Conto delle prove.** Una variante. Sensibilità ai parametri: non applicabile al programma, da chiedere alla revisione del risultato. Regola di pietra: le regole citano solo la prova madre, stessa idea; il 2021-2024 non esiste per questo dato; il sì del proprietario c'è (`domande/risposte.json`, 06:59:27).
* **F. Riproducibilità.** Prova a secco rifatta con cartelle dirottate: OK (35 completi, 1 in attesa del file del 30 dicembre). Parità con la 255: dichiarata a 3e-17 su 34 casi, non rifatta da me; ho rifatto il netto con un motore mio.

## Problemi
### Bloccante 1. La moneta tolta dal listino si valuta a prezzi inesistenti (`:329-333`, `:408-415`, `:335-340`, `:359`)
Regola 4 e punto chiuso 5: «moneta tolta dal listino: ultimo prezzo, anche per la venduta». `Mercato.tolta` chiede che manchino i prezzi, ma dopo la cancellazione l'archivio di Binance continua a pubblicare candele a volume zero e prezzo mark **che si muove**.
Verificato su cinque monete tolte a ottobre (`... dopo_tolta`): 206-639 ore di mark dopo l'ultimo scambio, quasi tutti prezzi diversi; dopo 60 ore −13%, −5,5%, −6,5%, −37%, −50%. Quindi la regola non scatta mai.
* **Nel primo gruppo**: PNUTUSDT venduta (ingresso 15 dicembre 22:00, ultimo scambio 16 dicembre 11-12), e nel paniere HEI, MOVR, LYN, GUA e la stessa PNUT negli eventi di prima (56 presenze in 28 eventi; 12 volte già tolte al momento dell'ingresso).
* **Anche il funding**: il file vero di PNUT finirà il 16 dicembre, `:359` lo giudica incompleto e lo sostituisce con la stima dal premio, che continua anche dopo la cancellazione.
* **Quanto cambia** (stima): il prezzo dopo la cancellazione scende quasi sempre, cioè a favore di chi vende; con −22% di media, +0,15 punti sulla media dei 148 casi (al massimo circa +0,35), su una soglia di +1. Poco, ma il gruppo si apre una volta sola.
* **Come riprodurlo**: `... finto`, punto 4: il programma dà +44,3% al caso, la regola −0,8%; `... correzione`: +33,3% di differenza.
* **Correzione** (provata nel mio archivio inventato, differenza dalla regola 0,000%): in `Mercato.__init__` leggere anche i volumi degli stessi giorni, trovare l'ultima ora con volume sopra zero, e se da lì alla fine dei file il volume resta zero per almeno tre ore mettere a «vuoto» apertura, massimo e chiusura
  dalle ore dopo, prima di calcolare `ultimo` e `fine_file`. Così scatta la strada `tolta` che c'è già. In `_registro_funding` fermare la fine dell'intervallo a quella stessa ora. Il codice è in `audits/repro/prova339_2026-12-31.py`, funzione `correzione`, classe `Corretto`.
  Per una moneta che sparisce nelle ultime ore della finestra servono i volumi di uno o due giorni in più.

### Medio 1. Il file del funding di dicembre: il programma non controlla (`:352-369`, `:808-815`)
Oggi il file non c'è (404 su BTCUSDT; quello di novembre sì) e da qui il registro di `fapi.binance.com` risponde 451. Il programma allora stima dal premio, conta i casi stimati solo in «a parte» e scrive il giudizio **definitivo**: il punto chiuso 11 («si apre quando è uscito») sta solo nel testo. Il file di ogni moneta si richiede a ogni lancio,
quindi quando esce viene usato da solo; se fosse uscito solo per una parte delle monete, le altre resterebbero stimate senza fermarsi. Effetto: sui 30 casi già visti la stima sbaglia di +0,03 punti in media, 0,16 in valore assoluto, 1,9 nel peggiore (DIA: −25,5% contro −27,4% vero).
**Correzione**: in `apri`, prima di leggere un prezzo, fermarsi se per una venduta o una del paniere il mese non c'è, scrivendo quante mancano. In alternativa `www.binance.com/fapi/v1/fundingRate`, che da qui risponde ed è già usato da `programma6/funding_api.py`: dà il funding vero anche oggi (la fonte va scritta nelle regole prima).

### Medio 2. Volume mancante = caso escluso in silenzio (`:266-270`, `:285`)
«Sotto volume» e «file mancante» finiscono nello stesso numero e il giudizio va avanti. Primo gruppo: 0 casi. In avanti un caso finisce tre giorni dopo l'evento, quindi serve un file in ritardo di oltre tre giorni o un giorno assente dall'archivio (è già successo il 28 ottobre 2026).
**Correzione**: se il volume è vuoto ma la moneta ha candele in altri giorni, elencarla e rimandare come per i prezzi.

### Medio 3. Otto entrate con il perpetuo perse per l'elenco dei nomi vecchio
`nomi_2026-11.json` è del 1° novembre, `nomi_2026-12.json` del 1° dicembre. È lo stesso codice della 255, come scritto nelle regole, e la scelta viene prima dei prezzi: non gonfia. Ma sono 8 casi su 156, monete piccole con volumi enormi, il tipo di MAGMA.
**Correzione**: elencarle per nome nel risultato, fuori dal giudizio; se la sessione le vuole dentro, lo scriva nelle regole prima dell'apertura.

### Bassi
Regole: 176 con un perpetuo, il cancello ne conta 172. `_committato` guarda solo il file della prova, non `tendenza_coingecko_*`. `avanti` può dare un giudizio anche dopo quello del primo gruppo, quando per le regole è solo informazione. Nessun test in `tests/` per questo programma.

## Problemi tornati da audit precedenti
Il caso finito senza file (255, voce 92) è chiuso sui prezzi e aperto sui volumi (Medio 2). Il paragone con Bitcoin (voce 91) è corretto: ora si confronta con le altre monete. L'elenco dei nomi vecchio era già stato visto nella 255 (TRUST, CLO).

## Segnalazioni per live-path-reviewer
Nessuna modifica agli ordini. Se un giorno questa idea andasse nel paper: una moneta tolta dal listino va chiusa all'ora della cancellazione, non al prezzo mark che continua.

## Decisioni per Alessio
Nessuna nuova: il sì all'apertura c'è già. Dopo la correzione e un controllo breve si può aprire.

## Domande aperte
1. Funding di dicembre: aspettare il file, o usare subito quello vero da `www.binance.com` scrivendolo nelle regole prima?
2. Le otto entrate perse per l'elenco dei nomi: solo elencate, o dentro il giudizio (da scrivere prima)?

---

## Ricontrollo del programma corretto (`254e4611`, 31 dicembre 2026, 08:53-09:02 UTC)

**PASS. Il primo gruppo si può aprire oggi.** Il Bloccante è chiuso, i tre Medi pure per `apri`. Resta un Medio nuovo che riguarda solo `avanti`. Primo gruppo non aperto nemmeno questa volta: solo nomi, ore, volumi ed esistenza dei file.

### Cosa regge
1. **Moneta tolta dal listino.** Sull'archivio inventato (113 casi: una venduta tolta dopo 14 ore, una dopo 70, una fermata dallo stop prima della cancellazione, due del paniere di cui una già tolta all'ingresso, una con due ore senza scambi) la versione nuova e la mia correzione
   sulla versione vecchia danno **gli stessi numeri: differenza 0,0** su netto, lordo, funding e ore. Contro il motore da zero 3e-17. Rispetto alla versione vecchia cambiano 23 casi, il più grande di 58 punti (`... ricontrollo`).
2. **Nel primo gruppo la regola trova le cinque monete giuste e nessun'altra** su 415, dai soli volumi: PNUT (16 dicembre 12:00), HEI (14, 09:00), MOVR (14, 10:00), LYN e GUA (17, 09:00) (`... tolte_nel_gruppo`).
3. **Funding vero.** Il registro pubblico è identico al file mensile di ottobre su 10 monete su 10, comprese cinque tolte dal listino e quelle che pagano ogni quattro ore (`... registro`). Sui 36 casi già visti coincide con la mia lettura diretta, DIA compresa (−27,38%); nessun caso stimato (`... funding`).
4. **Si ferma quando deve**, senza scrivere né mostrare rendimenti: registro muto per tutte o per una sola moneta, volume mancante per una venduta. Prezzi mancanti: rimandato, come prima.
5. **`apri` sui casi già visti**: 36 completi su 36. Sui 30 in comune con la corsa di prima il lordo è identico e il netto cambia solo per il funding vero.
6. **Niente altro è cambiato**: letto tutto il diff da `e008870f`; evento, filtro, stop, spese, estrazioni e cinque punti sono intatti. Regole: solo i punti 13-17, committati prima dell'apertura. 15 test passati.
7. **I dati per aprire ci sono**: 7.841 file dei prezzi su 7.841, volumi interi fino al 23 dicembre (il 9 dicembre non è ancora nella copia locale, ma i 415 file su Binance ci sono: li scarica il programma).

### Problemi
* **Medio, solo `avanti` (`:823-824`).** Il controllo dei volumi guarda anche le entrate di ieri e di oggi, i cui file Binance non ha ancora pubblicato: `avanti` si ferma quasi sempre. Successo davvero sui casi già visti (ACU, POPCAT e MINA del 31 dicembre). Non falsa niente e non tocca `apri`, dove tutte le entrate sono finite.
  Correzione: nominare solo le entrate con le 72 ore già finite, cioè aggiungere alla condizione `mis.ingresso(e["ora_vera"]) + timedelta(hours=ORE + 1) <= adesso`.
* **Basso.** Un volume mancante per una delle primissime entrate del gruppo (nessuna candela prima nella tabella) resta escluso senza avviso. Nel primo gruppo non succede: 0 volumi mancanti su 172.
* **Basso.** Il punto 16 dice che le otto entrate perse «si nominano nel risultato»: il programma ne scrive solo il numero, va aggiunto a mano.

### Per chi apre
Il registro del funding chiede circa 415 monete, una ogni 0,7 secondi: circa cinque minuti, sotto il limite di Binance di poco. Se una richiesta viene rifiutata il programma si ferma senza calcolare; quelle già lette restano salvate e basta rilanciarlo. Dopo l'apertura il risultato torna al revisore, qualunque sia.
