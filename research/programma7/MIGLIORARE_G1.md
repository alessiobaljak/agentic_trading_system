# Migliorare quello che già funziona: G1

Scritto il 5 novembre 2026 alle 20:30 UTC, dopo la decisione del proprietario dello stesso giorno: «si cambia, e sono d'accordo
miglioriamo quello che già funziona». Da oggi il giro delle 4 ore raccoglie i dati sempre e poi lavora qui, una voce alla volta; un'idea
nuova di strategia solo con un perché forte (`research/REGISTRO.md`).

**Perché G1.** È la strategia migliore che abbiamo (F5 decisa ogni giorno: funding fra le monete, long chi paga meno, short chi paga di
più): Sharpe 1,96 sul passato di Binance 2021-2026, ogni anno positivo, Sharpe corretto **0,86** dopo tutte le prove (sotto lo 0,90
della regola del proprietario: lo deve accettare lui, `docs/backlog.md` P26). Gira nel paper del bot dal 23 ottobre e sul conto demo
di Binance con ordini veri dal 24 ottobre. **Migliorarla non vuol dire cercarle parametri migliori sul passato** (sarebbe l'errore del
primo gate): vuol dire misurare quanto il demo si allontana dal paper e dal passato, capire perché, e togliere le cause.

**Regola per ogni voce**: prima la misura, con il numero e la fonte; una modifica al bot passa dai test e, se tocca il demo, si dice al
proprietario prima del riavvio; una modifica alle regole di G1 provata sul passato è una prova nel conto (regole scritte prima, revisore
separato prima del paper).

## Le voci, in ordine

1. **Il demo contro il paper, giorno per giorno** — *prima lettura il 5 novembre: il demo segue il paper (vedi il diario qui sotto).* Il paper ipotizza che gli ordini limite al mark si
   riempiano quando il prezzo li tocca e che le spese siano quelle del modello; il demo le paga davvero. La differenza giorno per giorno
   fra i due rendimenti è il costo vero dell'esecuzione (più gli eventi al 5%, sul demo dal 31 ottobre). Misura: sezione «G1: il demo
   contro il paper, giorno per giorno» del rapporto di stato (`scripts/state_snapshot.py`, richiesta «stato» del canale ops). Si guarda
   la media e l'oscillazione della differenza; se la media è sotto zero di più di qualche centesimo al giorno, si passa alla voce 2.
2. **Il prezzo vero degli ordini** (*meno urgente dopo la prima lettura della voce 1: in 12 giorni non si vede un costo nascosto*). Per ogni ribilancio del demo, il prezzo medio a cui gli ordini sono stati eseguiti contro il mark
   al momento della decisione (con il segno: comprare sopra o vendere sotto è un costo), e quanti ordini finiscono a mercato dopo
   l'ora. Oggi il demo scrive solo quanti sono a limite e quanti a mercato (336 eseguiti a limite su 347 al 2 novembre; il paper 488 su
   489). Serve leggere le esecuzioni del conto demo e scriverle per ribilancio.
3. **Il funding incassato davvero.** Il funding è circa metà del guadagno di G1 sul passato (+27% l'anno su 51,5%, revisione di G1N):
   confrontare il funding che Binance accredita al conto demo con quello che il paper si aspetta sulle stesse posizioni.
4. **Le monete che il demo non ha.** Ogni giorno un ordine rifiutato (龙虾USDT, «Invalid symbol» sul demo, che sul conto vero
   esiste): quanto pesa nello scarto fra posizioni vere e volute (2,4% del conto il 2 novembre) e se va tolta anche dal paper per un
   confronto pulito (solo per il confronto, non per i soldi veri).
5. **Meno scambi, se le spese vere sono più alte.** Solo se le voci 1-2 dicono che l'esecuzione costa più del modello: una banda più
   larga o un ribilancio solo dei pesi che cambiano molto, provati sul passato come prova nel conto, con le regole scritte prima.
6. **L'ora della decisione.** G11 (il funding più fresco) gira nel paper accanto a G1 dal 23 ottobre: si guarda in avanti se decide
   meglio; nessuna prova nuova sul passato (il vantaggio di G11 sul passato stava nel 2021).

7. **Da dove viene il guadagno di prezzo** (aggiunta del 6 novembre, dopo le voci 1-4: l'esecuzione è a posto, quindi resta da capire
   la strategia stessa): nei 13 giorni del demo circa due terzi del guadagno vengono dal prezzo. Quanto dal lato comprato e quanto dal
   venduto, e per fascia di moneta (1-10, 11-50, 51-100): dal paper (pesi del giorno e prezzi), senza prove nuove sul passato.
   *Prima lettura il 6 novembre: i due lati e le tre fasce contribuiscono tutti; il lato venduto è quello che nel 2026 perde (diario).*
8. **G1 con poco capitale** (aggiunta del 6 novembre): con meno di circa 10.000 USDT molti ordini sono sotto il minimo di Binance (con
   1.000 USDT il 76%, revisione di G1N). Se il proprietario vorrà partire con una cifra piccola, serve sapere quanto perde G1 tenendo
   solo le monete con il peso più grande: è una prova sul passato, nel conto delle prove, con le regole scritte prima; si fa solo
   quando il proprietario dice con che cifra vuole partire. *Fatta il 6 novembre, prova 148: G1 regge con 280 USDT così com'è (diario).*

9. **Lo scarto con il conto piccolo** (aggiunta del 12 novembre, dal controllo degli agenti): sul demo a 1.000 USDT lo scarto fra
   posizioni vere e volute è stato 8,9% → 13,9% → 15,8% → 12,2% del conto in quattro giorni. Misura: da dove viene (variazioni sotto
   il minimo, monete che il demo non ha, ordini non eseguiti) e quanto costa in rendimento, confrontando il demo con G1 ricalcolato
   con i minimi a 1.000 USDT (motore della prova 148). Una regola nuova, se serve, è una prova nel conto con le regole scritte prima.
10. **Il giorno non spiegato del 30 ottobre** (dal primo confronto settimanale, `gate2/reports/2026-11-09-G1.md`): paper +3,41% contro
   ricerca +1,46% e demo +1,87%: trovare le monete e i prezzi che fanno la differenza.
11. **Perché il demo fa meglio del paper dall'8 novembre** (−0,99% contro −2,08% al 12 novembre): monete mancanti sul demo, ora
   d'ingresso, minimi. Serve a sapere se il paper sopravvaluta o sottovaluta il conto vero.
12. **Il lato venduto che perde nel 2026** (dalla voce 7): è il mercato del 2026 o un difetto del segnale sul lato venduto (monete
   piccole, fiammate)? Prima la misura; una variante è una prova nel conto.
13. **Il numero minimo di monete per lato** (idea 97 della coda; «almeno 10 monete per lato» della revisione con le skill, mai
   applicato): nei giorni di funding uguale lo short è sceso a 5 monete e una ha pesato il 47,8% (5 febbraio 2024). Prova con le
   regole scritte prima; da decidere prima dei soldi veri.

14. **Le notizie delle monete vendute, lette ogni mattina prima dei prezzi** (aggiunta del 21 novembre, prova gratuita approvata dal
   proprietario: «Si quella che leggi va bene»; dalla voce 12, le fiammate delle monete piccole vendute): la sessione principale legge
   ogni mattina le notizie delle monete del lato venduto e scrive quali rischiano di salire, prima dei prezzi; si misura dopo almeno 20
   mattine. È una misura, non cambia G1. Regole: `misure_g1/VOCE14_REGOLE.md`; foglio di ogni mattina: `misure_g1/voce14_lettura.py`.

*Dal 12 novembre le voci 9-13 le porta avanti strategy-improver, una per giro, quando c'è un passo vero da fare.*

*12 novembre, dopo la revisione di G1 con backtest-auditor (`audits/reports/2026-11-12-G1_CONTO_VERO.md`: PASS tecnico con 4 problemi
Alti) diventano urgenti: la **voce 2** (la commissione vera degli ordini limite: l'ordine al prezzo mark può eseguirsi subito come
ordine a mercato; a 280 USDT lo Sharpe corretto è 0,81 con l'ipotesi della ricerca e 0,77 tutto a mercato), la **voce 3** (il funding
incassato dal demo è circa il 40% sotto quello del paper il 10 e l'11 novembre) e la **voce 13** (la concentrazione: una moneta
venduta fino al 43,7% del capitale, 67 giorni con meno di 10 monete vendute; regole della prova 152 in scrittura).*

## Già fatte (dalla revisione con le skill del 1° novembre, `REVISIONE_SKILL_G1.md`)

* Margine unico impostato e controllato dal codice; stop sulla perdita del conto a −35% dal massimo; il pulsante che chiude tutto;
  il confronto ogni giorno fra posizioni vere e volute (`bot/portafoglio/demo_binance.py`).
* Un minimo di monete per lato (prova 124, G1M): toglie il giorno peggiore ma non la discesa, Sharpe 1,95 contro 1,97: non si mette.
* Un tetto del 10% per moneta (prova 61): peggiora Sharpe e discesa: non si mette.

## Diario delle voci

* **5 novembre 2026, voce 1**: aggiunta la sezione del confronto al rapporto di stato, con due test; prima lettura con la richiesta
  «stato» del canale ops.
* **5 novembre 2026, 21:15 UTC, voce 1, prima lettura** (`ops/results/0698-5nov-stato-demo-contro-paper.md`): dal 25 ottobre al
  5 novembre, 12 giorni, **demo +6,80%, paper +6,92%**; differenza media al giorno −0,011%, oscillazione 0,62% al giorno. Con 12 giorni
  l'incertezza sulla media è circa ±0,18% al giorno (0,62 diviso la radice di 12): **nessun costo nascosto misurabile**, il demo esegue
  come il paper. Quasi tutta l'oscillazione sta in due giorni che si compensano (29 ottobre +1,21%, 30 ottobre −1,54%): probabilmente
  l'ora diversa dell'ultimo valore scritto nel giorno, non l'esecuzione; senza quei due giorni la differenza giornaliera sta fra −0,31% e
  +0,39%. Ordini limite eseguiti sul demo 435 su 453 (96%); scarto fra posizioni vere e volute 2,0% del conto. Equity del demo
  5.277,11 USDT dal capitale di 4.992,87 (+5,69% dal 24 ottobre). **Conseguenza**: la voce 5 (meno scambi) non ha motivo per ora;
  le voci 2 e 3 servono a scomporre il guadagno (spese e funding veri), non a correggere un buco.
* **5 novembre 2026, sera, voci 2-3 (sì del proprietario: «ok procedi pure con le due letture e il riavvio»)**: il demo legge ogni ora
  dal conto le entrate vere (`/fapi/v1/income`: funding incassato e commissioni pagate) e le scrive in `/demo_binance/diario/{giorno}/entrate`,
  con i giorni chiusi recuperati dal 24 ottobre (`bot/portafoglio/demo_binance.py`, `entrate_del_conto`; solo lettura, un errore non
  tocca gli ordini); il paper scrive nel diario del giorno i totali di spese e funding (`bot/portafoglio/f5.py`); il rapporto di stato
  ha una seconda tabella, funding e spese del demo contro il paper in % dell'equity (`scripts/state_snapshot.py`). Quattro test
  nuovi, 2.496 test passano. Riavvio del bot chiesto alla macchina (ops 0699).
* **5 novembre 2026, 22:56 UTC, voci 2-3, prima lettura** (`ops/results/0703-6nov-stato-entrate-dal-24-ottobre.md`): dal 24 ottobre al
  5 novembre (13 giorni) il demo ha **incassato 72,54 USDT di funding** e **pagato 8,42 USDT di commissioni**, su un guadagno totale di
  239,92 USDT (equity 5.232,79 da 4.992,87). Quindi, sul capitale iniziale: funding +1,45%, commissioni −0,17%, prezzo circa +3,5%
  (il resto, per differenza). In proporzione all'anno (13 giorni sono pochi): funding circa +41%, commissioni circa −4,7%. Il funding
  del giorno è salito da 0,02-0,07% a fine ottobre a 0,16-0,23% dal 30 ottobre. Le commissioni pesano più nei giorni dei ribilanci
  grandi (0,043% il 24 ottobre, il primo giorno). **Capito**: la parte del funding di G1 sul conto vero c'è (circa un terzo del guadagno
  di questi giorni), e le commissioni sono piccole. Il confronto con il funding atteso dal paper parte dal 6 novembre.
* **6 novembre 2026, 00:30 UTC, voce 4**: la ricerca sul passato non ha mai avuto 龙虾USDT (l'archivio usato per G1 non ha simboli con
  caratteri non latini: nel pannello di `seconda.pannello()` nessun simbolo non ASCII), mentre il bot la mette in G1 perché la legge dal
  listino vivo; sul demo è rifiutata ogni giorno («Invalid symbol»). Quindi il paper del bot e la ricerca differiscono di questa moneta,
  e il demo ne è privo. Il rapporto di stato ora scrive il peso che il paper G1 le dà (`scripts/state_snapshot.py`, un test); prima
  lettura alla prossima richiesta «stato». Confronto con il passato: le spese di G1 con gli ordini limite erano il 6,5% l'anno
  (`RISULTATI_PRIMA.md`, spread compreso), le commissioni vere del demo in proporzione all'anno circa il 4,7% (solo commissioni).
* **6 novembre 2026, 00:27 UTC, voce 4, lettura** (`ops/results/0704-6nov-stato-peso-moneta-rifiutata.md`): 龙虾USDT pesa **−1,41%**
  nel paper G1 (venduta); il demo ne è privo. È poco (meno di un cinquantesimo dell'esposizione di 2): **si lascia così**, il confronto
  fra demo e paper la porta dentro la sua oscillazione; con i soldi veri il conto vero la può scambiare. Nella decisione del 6 novembre
  il demo segnala anche **ICPUSDT** come moneta che sul demo non c'è: il rapporto ora scrive il peso anche delle monete mancanti, non
  solo di quelle rifiutate. Il primo dato del funding del paper (6 novembre, dopo il regolamento delle 00:00): +0,016% dell'equity,
  spese +0,007%; il confronto giorno per giorno con il demo parte da qui.
* **6 novembre 2026, 04:30 UTC, voce 3, confronto sui totali** (`ops/results/0704-6nov-stato-peso-moneta-rifiutata.md`, sezioni del
  paper): il paper G1 dal 23 ottobre ha incassato **155,21 USDT di funding su 10.000 (1,55%)** e pagato **16,34 USDT di spese (0,16%)**; il
  demo dal 24 ottobre **72,54 su 4.992,87 (1,45%)** e **8,42 di commissioni (0,17%)**. Il paper ha un giorno in più (il 23 ottobre).
  **Funding e spese del demo combaciano con quelli del paper**: la voce 3 è chiusa per ora; il confronto giorno per giorno resta nel
  rapporto di stato. Con le voci 1-4 la conclusione è che **G1 sul conto vero fa quello che il paper calcola**: niente da correggere
  nell'esecuzione.
* **6 novembre 2026, voce 6, prima lettura**: nel paper dal 23 ottobre **G1 +4,14%, G11 +6,81%** (G11 decide con il funding più fresco);
  G1N +7,08% dal 25 ottobre. G11 è avanti di 2,7 punti in 14 giorni, ma G1 e G11 tengono quasi le stesse monete e 14 giorni sono pochi:
  non si conclude niente; si guarda ogni settimana. Sul passato il vantaggio di G11 stava nel 2021 (revisione di G11).
* **6 novembre 2026, 06:10 UTC, voce 8** (il proprietario: «voglio partire con 250 euro»; prova 148, regole in `OTTANTASEIESIMA.md`
  spinte prima del calcolo, risultati in `RISULTATI_OTTANTASEIESIMA.md`): 250 euro sono 280 USDT (cambio 1,1209). Con i minimi veri di
  Binance di oggi (5 USDT per quasi tutti i perpetui, 20 per ETH, BCH, LTC, ETC e LINK, 50 per il Bitcoin con il passo di 0,001), sul
  passato 2021-2026 a capitale fisso: **G1 come lo esegue il bot oggi fa Sharpe 1,90 contro 1,98 senza minimi**, +57,8% l'anno contro
  +54,5%, discesa −26,8% contro −28,7%, ogni anno positivo; fa 6,6 ordini al giorno invece di 55,7, perché il minimo fa da banda.
  Permettere le chiusure sotto il minimo peggiora (1,83: le posizioni scendono e non risalgono); 10 monete per lato peggiora (1,72,
  discesa −39,5%). **Il bot non va toccato.** Il limite: sotto i 220 USDT circa G1 rende chiaramente meno (200 USDT 1,66, 150 USDT 1,49),
  e una discesa come la peggiore del passato porterebbe 280 USDT a circa 205. Prossimo passo, se il proprietario dice di sì: il demo
  con un capitale di 280 USDT, per vedere gli ordini veri a quella cifra prima dei soldi veri.
* **6 novembre 2026, 07:00 UTC, voce 8, il demo da 280 USDT** (il proprietario: «spegni eventi»; prima aveva chiesto se il bot si
  adatta al valore del conto: sì, a ogni ribilancio le posizioni si calcolano sul valore del conto letto in quel momento): il demo
  lavora come un conto di 280 USDT (`ops/demo_binance_capitale`; `bot/portafoglio/demo_binance.py`, `conto_ridotto`): il valore usato
  per le posizioni, lo stop a −35% e i rapporti è 280 più il guadagno da quando è partito; i filtri degli ordini severi almeno come
  quelli del conto vero (`filtri_conto_vero.json`: il Bitcoin con il passo di 0,001 e il minimo di 50, BCH, LTC, ETC e LINK con 20);
  la fase a 5.000 passa in `/demo_binance/fasi/` su RTDB; eventi spenti sul demo (il paper degli eventi resta). Tre test nuovi.
  Si misura da qui: la differenza giornaliera con il paper G1 (a 10.000, senza minimi) attesa intorno allo 0,7% (prova 148).

* **6 novembre 2026, voce 6, la domanda del proprietario** («perchè non G1N che è quella che sta facendo meglio o G11?»): nel paper,
  dal 23 ottobre, G1 +6,22% e G11 +8,22%; G1N +9,31% dal 25 ottobre (`ops/results/0707-6nov-stato-demo-280.md`). Sul passato (2021 – 4 ottobre
  2026, `revisione_g1n/nucleo.py`, ricalcolo di oggi): G1 Sharpe 1,98, G1N 1,93; nelle 2.087 finestre di 14 giorni **G1N è avanti di 3
  punti o più nel 5,8% dei casi e indietro di 3 o più nel 7,3%**, e la differenza di due settimane oscilla di 2,4 punti. Per anno, G1 contro
  G1N: 2021 +110,3% e +124,4%, 2022 +31,4% e +17,5%, 2023 +8,2% e +11,6%, 2024 +69,5% e +67,9%, 2025 +67,6% e +54,1%, 2026 +26,8% e +22,4%.
  G11: il vantaggio sul passato sta nel 2021 (`REVISIONE_G11.md`). **Capito**: tre punti in due settimane sono il rumore normale fra
  versioni così simili; il paper delle tre continua e i numeri vanno al proprietario ogni lunedì.
* **6 novembre 2026, 09:00 UTC, voce 7, prima lettura** (`g1_guadagno_prezzo.py`, numeri in `risultati_g1_guadagno_prezzo.json`; i pesi
  di G1 di `revisione_g1n/nucleo.py`, il rendimento da un'apertura all'altra). **Sul passato** (4 gennaio 2021 – 4 ottobre 2026) il
  guadagno di prezzo di G1 è **+32,9% l'anno** (il resto del netto di +54,5% è funding meno spese). Rispetto alla media dell'universo
  del giorno: le comprate fanno **+14,2% l'anno** meglio della media, le vendute **18,7%** peggio (cioè guadagno per chi vende): 43% e
  57%. Per fascia (posto per volume nell'universo del lunedì), rispetto alla media: monete 1-10 +7,3%, 11-50 +14,5%, 51-100 +11,1%.
  In media il lato venduto ha il 54% del peso nelle monete 51-100 (il comprato il 43%): G1 è venduta di circa l'11% del capitale sulle
  monete piccole, e lo è di più nei giorni in cui il mercato poi scende (la parte «di mercato» della fascia 51-100 vale +17,1% l'anno).
  **Anno per anno** (comprate sopra la media; vendute sotto la media): 2021 +28,4 e +56,3; 2022 +8,3 e +2,1; 2023 −15,8 e +12,1; 2024
  +26,1 e +35,0; 2025 +24,9 e +17,7; **2026 +13,1 e −20,2** (fino al 4 ottobre: le vendute fanno meglio della media, il prezzo totale
  −7,1%, e G1 guadagna solo con il funding). **Nei giorni del paper** (24 ottobre – 4 novembre, ricostruiti con la ricerca: combaciano con
  il paper nella maggior parte dei giorni ma non il 30 ottobre, 1,31% contro 3,41%): prezzo +1,3%, comprate +3,7% sopra la media,
  vendute −2,4% (come nel 2026). **Capito**: i due lati e le tre fasce lavorano tutti, e si danno il cambio negli anni (2023 il comprato
  perde, 2026 il venduto); togliere un lato o una fascia non ha un perché. Il punto debole di adesso è il lato venduto del 2026: da
  guardare in avanti, senza una prova nuova.
* **6 novembre 2026, il buco del 28 ottobre** (trovato con la voce 7): nell'archivio pubblico di Binance il 28 ottobre 2026 manca per
  tutte le monete (il file del giorno risponde 404; il file mensile di ottobre del Bitcoin ha 30 righe). Il pannello della ricerca aveva
  quel giorno vuoto. Riempito dall'interfaccia pubblica di Binance per le candele giornaliere (`research/programma6/buchi_archivio.py`,
  878 monete, `buchi_archivio.json`) e per quelle da 1 minuto delle 100 monete del programma 5
  (`research/programma5/strumenti/buchi_archivio_minuti.py`); l'archivio vince sempre dove c'è (due test). Il bot non ne risente (legge i
  prezzi in diretta). Il conto a tavolino del programma 6 è cambiato nella settimana dal 26 ottobre (per esempio M1 da −2,40% a −0,35%,
  M6 da +1,84% a +3,53%, F3 da +0,33% a −0,43%); la prova in avanti del programma 5 è stata rifatta.

* **6 novembre 2026, 12:30 UTC, voce 8, il demo da 280 dopo cinque ore** (`ops/results/0708-6nov-stato-demo-280-dopo-5-ore.md`; le copie
  di `docs/state.md` delle 07:48 e delle 08:46): 28 long e 25 short, margine unico, scarto fra posizioni vere e volute **14,3% del conto**
  (la prova 148 si aspettava circa il 14%: il 93% dell'esposizione di 2); il Bitcoin non si compra (G1 ne vuole il 7%, 20 USDT; il passo
  vero è 0,001, circa 78 USDT), ICPUSDT manca sul demo (4,2%). Il valore è sceso da 278,17 (07:04) a **267,08** (alle 08:00 circa)
  **nell'ora del passaggio** da 5.000 a 280 (ordini alle 06:57, chiusi alle 07:57): il movimento e le spese delle posizioni vecchie,
  circa 10.000 USDT, sono finiti sul conto ridotto. Dopo il passaggio, dalle 08:00 a mezzogiorno, demo +0,34% e paper +0,19%. **La fase
  da 280 si misura dal valore delle 08:00 (267,08)**; il confronto giorno per giorno con il paper parte dal 7 novembre ed è pulito. Con i
  soldi veri non succede (il conto parte senza posizioni). Lo stop resta a 182 USDT (−32% da 267).
* **6 novembre 2026, 12:50 UTC, voce 7, il lato venduto nel 2026** (`g1_venduto_2026.py`, `risultati_g1_venduto_2026.json`; dal 1°
  gennaio al 4 ottobre 2026, somme non in proporzione all'anno): le vendute fanno **13,8% meglio della media** (perdita per G1), le comprate
  11,3% meglio della media (guadagno). La perdita sta in tre mesi: **giugno −9,9%, luglio −8,5%, agosto −10,4%**; settembre +15,3% ne
  riprende metà. È concentrata: le 12 vendute che costano di più fanno insieme **−50,6%** (HUSDT −7,6%, DEXEUSDT −5,2%, VVVUSDT, LITUSDT,
  BASUSDT −5,2% ciascuna, HYPEUSDT −4,3%, XMRUSDT −4,2%, ...), tutte le altre vendute insieme **+36,8%**. Sono monete con il funding alto
  (molti comprano a leva) che hanno continuato a salire. Il funding nel 2026 arriva soprattutto dal lato comprato (+27,9%) e meno dal
  venduto (+9,4%). **Capito**: il lato venduto funziona sulla maggior parte delle monete e perde su poche che salgono molto; un tetto per
  moneta era già stato provato e peggiorava (prova 61). Nessuna prova nuova: si guarda in avanti se le perdite del venduto restano
  concentrate su poche monete.
* **6 novembre 2026, 16:40 UTC, voce 8, la misura dei minimi sul demo**: a ogni ribilancio il demo scrive quante variazioni volute
  restano sotto la quantità o il valore minimo e quanto valgono (`bot/portafoglio/demo_binance.py`, `sotto_il_minimo`;
  `/demo_binance/ribilanciamenti/{giorno}/sotto_il_minimo`; nel rapporto di stato accanto all'ultima decisione). Solo lettura: gli ordini
  non cambiano. Un test, 2.509 test passano. La prova 148 si aspetta con 280 USDT circa 9 variazioni su 10 sotto il minimo e 6-7 ordini
  al giorno dopo il primo; prima lettura dopo il ribilancio del 7 novembre.
* **7 novembre 2026, 00:30 UTC, voce 8, il primo ribilancio vero da 280** (`ops/results/0711-7nov-log-primo-ribilancio-280.md` e
  `0712-7nov-stato-primo-ribilancio-280.md`): la decisione di G1 del 7 novembre sul demo ha dato **5 ordini** (0 rifiutati); **50
  variazioni sono rimaste sotto il minimo** di Binance, per il 19,2% del conto: **il 91% saltate, la prova 148 se ne aspettava il 90%**
  (6,6 ordini al giorno). Scarto fra posizioni vere e volute 14,1% (Bitcoin −7,0%, ICPUSDT +4,2%). Prime ore del 7 novembre: demo −0,12%,
  paper −0,13%. **Capito**: sul conto vero, con 280 USDT, G1 si comporta come la prova sul passato aveva detto.
* **7 novembre 2026, voce 8, quanto capitale per aprire tutto** (domanda del proprietario: «se volessi garantire che monete come BTC [...]
  non si aprano quanto devo avere su binance?»; calcolo con i pesi di G1 dell'ultimo anno, 5 novembre 2025 – 4 novembre 2026, e i minimi veri
  di oggi, `risultati_ottantaseiesima/filtri_binance_2026-11-06.json`; il minimo del Bitcoin è il passo di 0,001 al prezzo del giorno,
  in mediana 85 USDT). Il Bitcoin è in G1 121 giorni su 365, con peso mediano 8,6%: per aprirlo servono in mediana **1.009 USDT**, nel
  90% dei giorni 1.237. Per aprire **tutte** le posizioni del giorno: mediana 1.180 USDT, 90% dei giorni **1.984**, al massimo 3.652.
  Posizioni che si aprono: con 280 USDT il 76% (l'89% del peso), con 500 il 92%, con 1.000 il 98% (il Bitcoin la metà dei giorni), con
  2.000 il 100%. Variazioni di ogni giorno eseguibili: 280 il 9% (55% del giro), 1.000 il 23% (77%), 2.000 il 42% (89%), 5.000 il 69%
  (97%), 10.000 l'83% (99%). Con la prova 148: Sharpe 1,90 a 280, 1,91 a 1.000, **1,98 a 2.000, come G1 senza minimi**.
* **7 novembre 2026, 06:00 UTC, voce 8, il demo a 1.000 dalla mezzanotte** (il proprietario: «ok cancella i 280 in demo e riparti a
  mezzanotte con il demo a 1000 da mezzanotte (evita errore di apertura dei 280)»): un capitale nuovo nel file `ops/demo_binance_capitale`
  ora resta in attesa fino alla decisione di G1 dopo; lì il demo annulla gli ordini, chiude tutte le posizioni a mercato (le spese vanno
  alla fase che finisce), archivia la fase in `/demo_binance/fasi/`, fissa il conto vuoto e apre tutto da zero con il ribilancio della
  notte (`parti_da_zero` in `bot/portafoglio/demo_binance.py`). È la partenza che farà il conto vero (backlog P26). Un test, 2.510 test
  passano. La fase da 280 (6-7 novembre) finisce in archivio alla mezzanotte dell'8 novembre.
* **8 novembre 2026, 00:20 UTC, voce 8, il demo a 1.000 da zero** (`ops/results/0719-8nov-log-passaggio-1000.md` e
  `0720-8nov-stato-passaggio-1000.md`): alle 00:18:20 chiuse le 52 posizioni della fase da 280 (0 errori), alle 00:19:09 la decisione di G1
  con 48 ordini limite e 1 rifiutato (龙虾USDT). Equity 999,59 su 1.000; sotto il minimo 2 variazioni (0,8% del conto) contro le 50 (19,2%)
  della prima notte a 280. Il primo giorno apre tutto da zero, quindi non misura i minimi delle variazioni di ogni giorno: la misura è il
  ribilancio del 9 novembre (atteso dalla prova 148: eseguibile il 23% delle variazioni, il 77% del giro).
* **8 novembre 2026, 04:20 UTC, voce 8, il demo a 1.000 dopo quattro ore** (`ops/results/0721-8nov-stato-demo-1000-dopo-4-ore.md`): 45
  ordini su 48 eseguiti a limite, 3 a mercato, nessuno in attesa; 24 posizioni per lato; equity 1.001,80. Lo scarto dalle posizioni volute
  (7,5% del conto) viene quasi tutto dalle monete che il demo non ha (ICPUSDT 4,3%, 龙虾USDT 1,9%: voce 4), non dal conto piccolo.
* **9 novembre 2026, 00:25 UTC, voce 8, il primo ribilancio normale a 1.000 USDT** (`ops/results/0727-9nov-log-ribilancio-1000.md`,
  `0728-9nov-stato-ribilancio-1000.md`): 19 ordini limite, 38 variazioni sotto il minimo di Binance (6,7% del conto), 1 rifiutato
  (龙虾USDT); quindi il 33% delle variazioni del giorno è eseguibile (19 su 57), contro il 23% atteso dalla prova 148 per 1.000 USDT e
  il 9% della prima notte a 280 (5 ordini, 50 sotto il minimo, 19,2% del conto). Un giorno solo: si continua a misurare. Moneta nuova
  che sul demo non c'è: IRYSUSDT (+0,41% nel paper), accanto a ICPUSDT (−4,57%).
* **10 novembre 2026, 00:25 UTC, voce 8, il secondo ribilancio a 1.000 USDT** (`ops/results/0730-10nov-log-ribilancio-1000.md`,
  `0731-10nov-stato-ribilancio-1000.md`): 8 ordini, 46 variazioni sotto il minimo (9,1% del conto), 1 rifiutato; eseguibile il 15% delle
  variazioni (8 su 55). Sui due giorni: 27 ordini su 112 variazioni, il **24%**, come il 23% atteso dalla prova 148. Lo scarto fra
  posizioni vere e volute sale al 13,9% del conto (8,9% il giorno prima; ICPUSDT 4,7%, 龙虾USDT 2,0%): le variazioni piccole saltate si
  accumulano finché una variazione grande le riassorbe. Equity del demo 1.003,99 (+0,40% dall'8 novembre); G1 nel paper nello stesso
  tempo −0,97% (10.619,33 → 10.516,37).
* **11 novembre 2026, 00:25 UTC, voce 8, il terzo ribilancio a 1.000 USDT** (`ops/results/0732-11nov-log-ribilancio-1000.md`,
  `0733-11nov-stato-ribilancio-1000.md`): 7 ordini, 47 variazioni sotto il minimo (10,0% del conto), 1 rifiutato: eseguibile il 13%.
  Sui tre giorni 34 ordini su 167 variazioni, il **20%** (atteso dalla prova 148: 23%). Lo scarto fra posizioni vere e volute sale
  ancora: 8,9% → 13,9% → 15,8% del conto (ICPUSDT 4,8%, che sul demo non c'è; il resto in tante variazioni piccole). La prova 148
  simulava già i minimi (Sharpe 1,90 a 280 USDT contro 1,98 senza): lo scarto che cresce è quello previsto, ma va guardato se arriva
  oltre il 20% del conto. Equity del demo 1.002,66 (+0,27% dall'8 novembre); G1 nel paper nello stesso tempo −0,87% (10.619,33 →
  10.526,45).
* **12 novembre 2026, 00:25 UTC, voce 8, il quarto ribilancio a 1.000 USDT** (`ops/results/0734-12nov-log-ribilancio-1000.md`,
  `0735-12nov-stato-ribilancio-1000.md`): 10 ordini, 43 variazioni sotto il minimo (10,4% del conto), 1 rifiutato: eseguibile il 19%.
  Sui quattro giorni 44 ordini su 221 variazioni, il **20%** (atteso 23%). Lo scarto dalle posizioni volute scende al 12,2% (ICPUSDT
  non è più fra le volute oltre il 2%). Equity del demo 990,11 (−0,99% dall'8 novembre); G1 nel paper −2,08% nello stesso tempo
  (10.619,33 → 10.398,55): il demo resta circa un punto sopra.
* **12 novembre 2026, voce 13, la prova 152 sulla concentrazione** (`RISULTATI_NOVANTESIMA.md`; regole scritte da strategy-improver,
  verificate e corrette due volte prima del calcolo): il tetto del 20% per moneta (V1) porta il peso massimo della venduta dal 43,7% al
  20,0% con Sharpe 1,95 contro 1,98 e discesa −31,3% contro −28,8%, ogni anno positivo; a 280 USDT 1,87 contro 1,90. Secondo l'esame
  scritto non passa nessuna variante: V1 cade solo sul criterio degli ordini saltati (+8 su circa 123.000). Con la deriva dei prezzi il
  peso arriva al 27,1%. Decisione al proprietario.
* **12 novembre 2026, voci 2 e 3, funding e commissioni del demo** (`gate2/reports/2026-11-12-G1-funding-commissioni.md`): funding del
  demo +0,828% in 4 giorni contro +1,181% del paper (70%); giorni e base allineati; le monete mancanti spiegano solo in parte.
  Commissione dell'8 novembre circa 0,038% del valore scambiato (stima: circa il 60% del valore a commissione piena, contro 3 ordini su
  48 «a mercato»): l'ordine limite al prezzo mark non è «solo nel libro». Per la misura esatta servono dalla macchina le esecuzioni
  (`userTrades` con chi ha tolto liquidità), gli incassi di funding per moneta e la commissione del conto (backlog P33).

* **12 novembre 2026, voce 12, il lato venduto nel 2026 diviso** (`misure_g1/voce12_venduto_2026.py`, `voce12_rapporto.md`; 1 gen-4 ott di ogni anno, somme non composte): lato venduto 2026 **-13,4** = prezzo -20,4 + funding +9,4 - spese 2,5 (funding normale; 2024 +13,6, 2025 +5,9). Per grandezza: piccole **-14,5**, medie +1,8, grandi -0,7; per età: meno di 1 anno -10,0, 1-2 anni -4,6, oltre 2 anni +1,2; 176 giornate con oltre +20% (altri anni 22-85); le 10 giornate-moneta peggiori -19,7 (senza: +6,3); mesi peggiori agosto -21,4 e aprile -14,1. **Capito**: difetto concentrato (piccole, giovani, fiammate), non il mercato intero; ma anche 2021 e 2023 furono negativi, quindi non solo del 2026. Nessuna variante provata; idea (tetto o uscita sulle fiammate) da scrivere come prova insieme alla voce 13.
* **12 novembre 2026, sera, voci 2 e 3 con i dati veri del demo** (`ops/results/0736-12nov-stato-esecuzioni-demo.md`, letti da
  Binance; analisi `gate2/reports/2026-11-12-G1-funding-commissioni.md`, aggiornamento della sera): commissione del conto demo 0,02%
  maker e 0,04% taker. Ribilancio da vuoto dell'8 novembre: 2.289 USDT scambiati, 0,032% medio, circa metà del valore a commissione da
  mercato (l'ordine limite al prezzo mark attraversa il libro). A regime (9-12 novembre): 684 USDT, 0,0254%, 73% del valore maker:
  uguale al paper (circa 0,024%). Lettura del revisore (interpolazione): l'esame a 280 USDT a regime vale circa 0,80, sulla soglia;
  servono circa 13 giorni di regime per conoscere la quota a mercato a ±5 punti. Funding: il demo incassa il 70% del paper l'8-11
  novembre; le monete mancanti ne spiegano al più un terzo; alle 00:00 il demo incassa più del paper, negli altri regolamenti meno.
  Da capire nel conto del funding del paper (`bot/portafoglio/f5.py`, `_funding_regolati` e il ribilancio che rimette
  `funding_fino_ms` all'ora del ribilancio).
* **13 novembre 2026, 04:30 UTC, voce 8, il quinto ribilancio a 1.000 USDT** (`ops/results/0737-13nov-log-ribilancio-1000.md`,
  `0738-13nov-stato-ribilancio-1000.md`): 16 ordini (12 a limite, 4 a mercato), 38 variazioni sotto il minimo (8,2% del conto), 1
  rifiutato (龙虾USDT): eseguibile il 29%. Sui cinque giorni 60 ordini su 276 variazioni, il **22%** (atteso 23%). Scarto dalle
  posizioni volute 10,2% del conto (scende: 15,8% → 12,2% → 10,2%). Valore scambiato del giorno 294,91 USDT, commissione 0,0291%, 63%
  del valore a commissione bassa. Equity del demo 991,94 (−0,81% dall'8 novembre); G1 nel paper 10.453,86 (−1,56% dall'8 novembre,
  10.619,33): il demo resta circa 0,75 punti sopra. Funding dal 7 novembre sul demo +11,30 USDT, commissioni 1,00 USDT.

* **13 novembre 2026, voce 9, lo scarto con il conto piccolo** (`misure_g1/voce9_scarto_conto_piccolo.py`, `voce9_rapporto.md`; fonti `ops/results/0721-0738`): lo scarto dopo ogni decisione si spiega con **variazioni sotto il minimo + monete che il demo non ha** (9-13 nov: somma entro 0,9 punti dal misurato; 8 nov resta non spiegato +1,9). Sotto il minimo 0,8 → 6,7 → 9,1 → 10,0 → 10,4 → 8,2% del conto; monete mancanti 6,2-6,9% fino al 10 nov (ICP 4,4-4,6 + 龙虾 1,9 + IRYS 0,4) e 2,2-2,3% dopo. Costo: demo meno paper nei giorni 9-13 nov **-0,23 punti, tutto funding** (incassato 0,942 contro 1,172; spese +0,011; prezzo ≈ 0); G1 ricalcolato 8-11 nov (motore prova 148, 1.000 USDT): **la prima versione era sbagliata** perché nel pannello il funding di novembre non esiste (Bitcoin 1,59 punti base ogni giorno dal 1 all'11 nov, file mensile non uscito); rifatto con `applica_stima` (`programma6/paper/aggiorna.py`): ICP torna nei pesi, lunghi/corti 27/28-29/27, 6-7 nov +2,07 e +0,18 (paper +2,08 e +0,30); 8-11 nov **-4,28% senza minimi, -3,25% con i minimi**, contro paper -2,08% e demo -0,99%: ricerca ancora 2,2 punti sotto il paper, confronto assoluto non valido, costo dei minimi non misurabile così. Nessuna variante; nessuna regola nuova.

* **13 novembre 2026, voce 11, perché il demo fa meglio del paper** (`misure_g1/voce11_demo_contro_paper.py`, `voce11_rapporto.md`; fonti `ops/results/0720-0738`, pannello con `applica_stima`): demo meno paper **+0,84 l'8 nov** (prezzo +0,92, funding -0,02, spese -0,06) e **-0,22 nei giorni 9-13** (funding -0,23, spese +0,01, prezzo 0,00). Il vantaggio dell'8 nov è un caso: JCTUSDT è salita del 303% in giornata, il paper la vendeva con peso 0,39%, il demo no (3,9 USDT, sotto il minimo): nel modello +1,17 punti da JCT sola; esposizione lorda tenuta 197% contro 200% voluto, ICP e 龙虾 mancanti non spiegano nulla (ICP mancata è costata). Dentro l'8 nov il divario arriva a +2,3 alle 20:23 e scende a +0,84 a mezzanotte (recupero del paper +1,6 non spiegato: servono letture a un'ora). **Risposta: a regime il paper sopravvaluta il conto vero di circa 0,045 punti al giorno (-20% del funding incassato); alla partenza lo sottovaluta di 0,84, ma per un caso, non per struttura.** Mancano: equity e prezzo di JCT ora per ora l'8 nov, posizioni per moneta del demo l'8 nov, rendimento di 龙虾.
* **13 novembre 2026, pomeriggio, il freno dell'indice di paura delle opzioni (prova 155, `RISULTATI_NOVANTATREESIMA.md`)**: G1 a metà
  esposizione nei giorni con il DVOL nel 20% più alto dei 180 giorni prima: discesa massima da −30,1% a −21,6%, Sharpe da 1,70 a 1,77,
  ma −2,0 punti l'anno e differenza con G1 non distinguibile dal caso (t −0,79); Sharpe corretto 0,51: **non passa**, G1 resta com'è.
  Il numero serve se il proprietario vorrà meno discesa con il capitale piccolo. Nel controllo di parità: le spese di G1 della prova
  120 contavano a mercato 6.105 ordini senza candele a 1 ora (oggi 137): sul passato G1 costa circa 0,19 punti l'anno meno di quanto
  scritto (2021-2023; 2024 e 2025 identici).
* **13 novembre 2026, voce 10 (il giorno del 30 ottobre)**: misurato in `research/programma7/misure_g1/voce10_rapporto.md`. Il «30 ott» è
  un'etichetta della tabella a fine giorno: da ribilancio a ribilancio (equity di `ops/results/0674-0679`) il paper combacia con la ricerca
  entro 0,14 punti il 26, 27, 28 e 30 ottobre; la finestra del **29** fa paper +4,40% contro ricerca +2,75% (+1,65), con TRX al 34,7% di peso
  (+2,50 punti della ricerca da sola). Pesi e numero di monete uguali; prezzo d'ingresso (paper al mark delle 00:05, ricerca all'apertura 00:00)
  non verificabile: le candele da 1 minuto del periodo A sono chiuse al guardiano, e i prezzi per moneta del paper e del demo non sono nelle
  risposte della macchina. Difetto o orario: da stabilire. Serve alla macchina una lettura del diario entrate/uscite di `/portafoglio/f5g1`
  per 29-31 ottobre e delle esecuzioni per moneta del demo. Nessuna variante.
* **13 novembre 2026, 20:20 UTC, voce 6, seconda lettura** (`ops/results/0738-13nov-stato-ribilancio-1000.md`, equity delle 04:05-04:15):
  nel paper dal 23 ottobre **G1 +4,54%, G11 +5,84%**, G1N +7,19% dal 25 ottobre. Dalla prima lettura del 6 novembre: G1 +0,38%,
  G11 −0,90%, G1N +0,10%. Il vantaggio di G11 su G1 scende da 2,7 a 1,3 punti in una settimana: in 21 giorni non si distingue
  dal caso (le due tengono quasi le stesse monete). Nessuna decisione; si riguarda ogni settimana.
* **14 novembre 2026, 04:40 UTC, voce 8, il sesto ribilancio a 1.000 USDT** (`ops/results/0739-14nov-log-ribilancio-1000.md`,
  `0740-14nov-stato-ribilancio-1000.md`): 6 ordini (tutti a limite), 45 variazioni sotto il minimo (8,6% del conto), 1 rifiutato
  (龙虾USDT): eseguibile il 12%; sui sei giorni 66 ordini su 328 variazioni, il 20% (atteso 23%). Scarto dalle posizioni volute 11,6%
  del conto. Valore scambiato del giorno 68 USDT, 74% a commissione piena (i 6 ordini limite al prezzo mark hanno attraversato il
  libro); sui sei giorni 0,0292%, 64% a commissione bassa. Equity del demo 1.007,27 (+0,73% dall'8 novembre); G1 nel paper 10.733,10
  (+1,07% dall'8 novembre, 10.619,33): **il demo ora è 0,34 punti sotto il paper** (ieri 0,75 sopra). Dal 9 novembre (6 giorni) demo
  +1,21%, paper +2,56%: −0,23 punti al giorno, cinque volte la stima della voce 11 (−0,045), quasi tutto in un giorno: la riga del 13
  novembre, demo +1,69% contro paper +2,84% (−1,15). Il funding quel giorno va a favore del demo (+0,255% contro +0,162%); 龙虾USDT,
  venduto nel paper al 3,2% e assente sul demo, quel giorno −7,3% (candela giornaliera pubblica di Binance): spiega circa 0,23
  punti. Il resto (circa 1 punto) si chiarisce solo con i pesi per moneta del paper (backlog P33, stessa lettura delle voci 10 e
  11). Funding dal 7 novembre sul demo +13,62 USDT, commissioni 1,03 USDT. Da guardare nel confronto settimanale di lunedì.
* **14 novembre 2026, voce 12, regole scritte, non calcolate** (`research/programma7/NOVANTAQUATTRESIMA.md`, prova 156): una moneta del lato venduto con più di +20% in un giorno (soglia dalla misura `misure_g1/voce12_rapporto.md`: 176 giornate-moneta nel 2026) esce dal lato venduto per 3 (A) o 7 (B) ribilanci, peso in contanti; esame approvato più il paletto «almeno 4 anni su 5 del 2021-2025 meglio di G1» e t della differenza almeno 2. Avviso: la perdita del giorno della fiammata (-119,3) non si recupera, si guadagna solo se la moneta continua a salire. Casi in avanti: JCTUSDT +303% (voce 11), TRXUSDT (voce 10, causa non chiusa). Da committare e far verificare prima del calcolo.
* **14 novembre 2026, mattina, voce 12, la prova 156: le monete vendute dopo una fiammata** (`RISULTATI_NOVANTAQUATTRESIMA.md`):
  togliere dal lato venduto per 3 (A) o 7 giorni (B) una moneta salita più del 20% in un giorno: Sharpe 2,03 e 2,07 contro 1,99 di
  G1, discesa −28,3% e −25,8% contro −30,1%, ma la differenza con G1 non si distingue dal caso (t 0,32 e 0,60), viene quasi tutta dal
  2021 e negli anni 2021-2025 è positiva solo 2 volte su 5; Sharpe corretto 0,73 e 0,79: **non passa**, G1 resta com'è. Nella
  mediana le monete tolte non continuano a salire: la perdita delle fiammate sta nel giorno stesso, e nessuna regola che agisce
  dopo la recupera. JCTUSDT sarebbe stata tolta dal 9 novembre. Il conto delle fiammate del 2021 e del 2024 è più alto di quello
  della misura del 12 novembre (114 contro 85, 98 contro 75) perché la misura contava solo dal 1° gennaio al 4 ottobre di ogni anno.
* **14 novembre 2026, 16:41 UTC, voci 9 e 11, i pesi di oggi moneta per moneta** (sezione nuova dello stato, commit 96c6094, revisione
  `reviews/reports/2026-11-14-stato-pesi-g1-oggi.md`; prima lettura `ops/results/0742-14nov-stato-pesi-di-oggi.md`): paper 53
  monete, demo 50; **esposizione lorda paper 200,0%, demo 179,3%**; somma delle differenze 21,7% del conto. Le monete che il demo non
  ha (龙虾USDT −3,21%, QUSDT −0,36%, JCTUSDT −0,27%) valgono 3,8 punti; il resto è un demo più piccolo quasi su ogni moneta, comprate e
  vendute (per esempio BCHUSDT +6,51/+5,72, MUBARAKUSDT −4,95/−4,03). Una parte è il movimento dei prezzi dal ribilancio (il paper è ai
  prezzi di allora), una parte i resti sotto il minimo. **Da verificare con le letture dei prossimi giorni**: se il demo tiene davvero
  circa un decimo di esposizione in meno, incassa un decimo di funding in meno e prende un decimo in meno di ogni giornata, e questo
  spiega una parte del funding più basso (−20%) e del giorno del 13 novembre. Da oggi la lettura delle 04:20 dello stato si usa per
  spiegare lo scarto moneta per moneta con i prezzi pubblici.
* **14 novembre 2026, 20:30 UTC, voce 11, l'esposizione corretta per i prezzi** (`misure_g1/voce11_esposizione_14nov.py`, prezzi mark
  pubblici di Binance alle 00:05 e alle 16:41): portando i pesi del paper dai prezzi del ribilancio a quelli della lettura, **il paper è
  al 186,8%, non al 200%**: 13,2 dei 20,7 punti di differenza sono solo movimento dei prezzi, uguale per paper e demo. Restano 7,5
  punti (il demo al 179,3%): circa 3,5 sono le monete che il demo non ha (龙虾USDT 2,87, QUSDT 0,33, JCTUSDT), il resto resti sotto il
  minimo sparsi su molte monete (nessuna oltre 0,41). La somma delle differenze per moneta scende da 21,7% a 10,8% del conto. **Correzione
  della lettura delle 16:41**: il demo non tiene un decimo in meno ma circa il 4% in meno, metà per le monete mancanti; questo non
  basta a spiegare il 20% di funding in meno né il giorno del 13 novembre.
* **14 novembre 2026, sera, G1 e il mercato** (domanda del proprietario: «i giorni in cui andiamo meglio sono quelli in cui il mercato
  scende, coincidenza?»; `misure_g1/g1_e_il_mercato.py`, giorni della prova 120, 4 gennaio 2021 - 4 ottobre 2026, mercato = indice a
  pesi uguali delle 100 monete dell'universo): **non è una coincidenza**. Nei 975 giorni con il mercato giù G1 fa in media +0,41% al
  giorno, nei 1.125 con il mercato su −0,08%; nel 20% dei giorni peggiori del mercato +0,65%, nel 20% migliore −0,18%. Somma non
  composta: +402 punti nei giorni giù, −90 nei giorni su. Il funding si incassa uguale in tutti e due (+0,077% al giorno); la differenza
  è tutta nel prezzo (+0,35% contro −0,14%). Ogni anno ha lo stesso segno (il 2021 è l'unico anno positivo anche nei giorni su). Il beta
  sul mercato è piccolo (−0,06, correlazione −0,19): non è una scommessa sul ribasso ma una risposta asimmetrica, perché G1 vende le
  monete dove i compratori a leva pagano di più, e nei giorni di ribasso sono quelle che cadono di più. In avanti (9-14 novembre) i
  giorni con il Bitcoin giù di oltre il 3% sono stati +0,37%, +2,84% e +0,34% (14 in corso) nel paper; 6 giorni non bastano.
* **14 novembre 2026, sera, G1 nei mercati che salgono e G1 neutra** (domanda del proprietario: «su un mercato che continua a salire,
  magari vicino all'halving, la strategia è meno favorevole? G1 neutra non può essere candidata alla demo?»; `misure_g1/g1_nei_rialzi.py`,
  stessi giorni della prova 120). Per mese G1 non segue il mercato (correlazione +0,02): nei 16 mesi con il mercato oltre +20% G1 fa in
  media +6,2% al mese (12 positivi), nei 29 sotto −5% +5,7%; dopo 90 giorni di forte rialzo +74% l'anno, dopo 90 di forte ribasso +31%
  (nei rialzi il funding è alto e G1 lo incassa). Il rischio vero è un altro: i mesi in cui salgono soprattutto le monete piccole e
  affollate, come prima dell'halving del 20 aprile 2024 (dicembre 2023 −13% con il mercato +28%, marzo 2024 −12% con +28%; da
  novembre 2023 ad aprile 2024 G1 −21,3%, G1 neutra −15,3%). Un solo halving nei dati: non è una regola. G1 neutra: correlazione
  settimanale con G1 0,91; Sharpe corretto per famiglie con il mazzo completo 0,70 contro 0,75 di G1 (misure dalla serie del mazzo);
  dal 2025 +74,6% contro +93,9%; la revisione del 29 ottobre (`REVISIONE_G1N.md`) la tiene come confronto, non come sostituta.
* **15 novembre 2026, 04:40 UTC, voce 8, il settimo ribilancio a 1.000 USDT** (`ops/results/0743-15nov-log-ribilancio-1000.md`,
  `0744-15nov-stato-ribilancio-1000.md`): 40 ordini (38 a limite, 2 a mercato), 13 variazioni sotto il minimo (5,5% del conto), 1
  rifiutato (龙虾USDT); scarto dalle posizioni volute 9,4%. Equity del demo 1.027,58 (+2,76% dall'8 novembre); G1 nel paper 11.039,17
  (+3,95% dall'8 novembre): il demo è 1,2 punti sotto. Il 14 novembre di nuovo demo +2,26% contro paper +3,51% (−1,25); dal 9 novembre
  (7 giorni) demo +3,25%, paper +5,49%, −0,32 punti al giorno. Pesi dopo il ribilancio (comparabili): paper 200,0%, demo 194,9%.
* **15 novembre 2026, voce 11, il 14 novembre moneta per moneta** (`misure_g1/voce11_attribuzione_14nov.py`: pesi delle 16:41 del 14,
  quelli del demo riportati ai prezzi delle 00:05; prezzi mark pubblici dalle 00:05 del 14 alle 00:05 del 15): con i pesi il paper fa
  +3,34% e il demo +2,38%, **−0,96 dei −1,25 punti spiegati dalle posizioni**. **龙虾USDT da sola −0,59** (venduta nel paper al 3,2%,
  quel giorno −18,5%, il demo non ce l'ha); il resto (−0,37) è il lato venduto del demo un po' più piccolo quasi su ogni moneta
  (MUBARAKUSDT −5,0/−4,6, JTOUSDT −4,4/−4,0: forse l'arrotondamento delle quantità verso lo zero), che pesa nei giorni in cui le
  monete vendute crollano (−13/−30%). **Capito**: nei giorni forti di G1 il demo perde soprattutto per la moneta che sul demo non
  esiste ma sul conto vero sì: il conto vero dovrebbe stare più vicino al paper del demo. L'arrotondamento resta anche sul conto vero:
  da misurare con le prossime letture (il segno, quanto vale per moneta).
* **15 novembre 2026, voce nuova (richiesta del proprietario: la leva più alta), regole scritte, non calcolate**: scritta la prova 158
  (`research/programma7/NOVANTASEIESIMA.md`): G1 con pesi ×1,5 e ×2 (esposizione lorda 300% e 400%), stop del conto vero applicato
  (fuori fino al primo lunedì almeno 3 giorni dopo, poi riparte), liquidazione e discesa dentro la giornata con le candele a 1 ora
  (margine di mantenimento 1%), esame approvato più «nessuna liquidazione e stop al massimo 2 volte in 5,75 anni». Fonti dei punti di
  partenza: discesa −30,1% e giorno peggiore −8,5% (prova 120), limiti del conto vero (`docs/conto_vero.md`, punto 4b). Alzare sopra il
  200% cambia i limiti fissi: lo decide solo il proprietario. Da committare e far verificare prima del calcolo; nessuna strategia
  spenta o sostituita.
* **15 novembre 2026, la prova 158: G1 con la leva più alta** (richiesta del proprietario; `RISULTATI_NOVANTASEIESIMA.md`): esposizione
  300% (A) e 400% (B) con lo stop del conto vero e l'equity composta. Sharpe quasi uguale a G1 (1,96 e 1,98 contro 1,97), discesa a
  fine giorno −42,1% e −46,8% (G1 −30,1%), dentro la giornata nel caso peggiore dell'ora −71% e −91%; lo stop scatta 1 e 2 volte;
  nessuna liquidazione con il margine unico; peso per moneta oltre il 60% in 5 e 21 giorni. Sharpe corretto 0,741 e 0,762 (G1 0,747):
  **non passa**, come G1 stessa con il mazzo completo. La leva non migliora la strategia: moltiplica guadagni e discese, e sopra il
  200% cambia i limiti fissi del conto vero (decisione solo del proprietario).
* **15 novembre 2026, 12:30 UTC, voce 11, le posizioni più piccole del demo non sono l'arrotondamento** (`misure_g1/voce11_arrotondamento_15nov.py`:
  pesi dopo il ribilancio del 15 novembre, `ops/results/0744`, passi delle quantità pubblici di Binance): sulle 48 monete che hanno
  tutti e due, il demo è più piccolo del paper solo in 14 (non è sistematico); l'arrotondamento delle quantità verso lo zero vale in
  tutto 0,38 punti del conto contro 1,11 di differenza osservata. Le differenze grandi sono variazioni del giorno rimaste sotto il
  minimo di Binance (BCHUSDT 6,67/5,53, GTCUSDT 2,09/1,61, BRUSDT 1,78/1,33): **la correzione alla lettura del 14 novembre** è che il
  lato venduto più piccolo veniva dai resti sotto il minimo (voce 9), non dai passi delle quantità. Sul conto vero con 1.000 USDT i resti
  sotto il minimo restano; le monete mancanti no.
* **16 novembre 2026, 04:40 UTC, voce 8, il nono ribilancio a 1.000 USDT** (`ops/results/0745-16nov-log-ribilancio-1000.md`,
  `0746-16nov-stato-ribilancio-1000.md`; il lunedì cambia l'universo): 33 ordini (31 a limite, 2 a mercato), 26 variazioni sotto il minimo
  (6,6% del conto), 2 rifiutati: **EVAAUSDT e UAIUSDT**, entrate nell'universo oggi e assenti sul demo («Invalid symbol» al margine unico;
  peso nel paper −0,90% e −1,36%), mentre 龙虾USDT non è più fra i rifiutati. Scarto dalle posizioni volute 9,0%, nessuna moneta oltre il
  2%; esposizione lorda paper 200,0%, demo 192,8%. Equity del demo 1.031,22 (+3,12% dall'8 novembre); G1 nel paper 11.107,06 (+4,59%
  dall'8 novembre): il demo 1,5 punti sotto. Dal 9 novembre (8 giorni) demo +3,62%, paper +6,14%, −0,31 punti al giorno. Funding dal
  7 novembre +16,90 USDT, commissioni 1,32 USDT.
* **17 novembre 2026, 04:40 UTC, voce 8, il decimo ribilancio a 1.000 USDT, il primo intero con la fase 2** (`ops/results/0755-17nov-log-ribilancio-1000.md`,
  `0756-17nov-stato-ribilancio-1000.md`): 14 ordini (12 a limite, 2 a mercato), 41 variazioni sotto il minimo (7,6% del conto), 3 rifiutati:
  EVAAUSDT e UAIUSDT (assenti sul demo) e **LITUSDT** («Invalid symbol status for opening» sul demo; sul mercato vero è in TRADING,
  exchangeInfo pubblico di oggi): un'altra moneta che manca solo al demo, −3,3% di scarto. Scarto totale 13,2%; esposizione lorda paper
  200,0%, demo 196,3%. Equity del demo 1.049,56 (+4,96% dall'8 novembre); G1 nel paper 11.267,75 (+6,11% dall'8 novembre): il demo 1,15
  punti sotto; negli ultimi due giorni quasi uguali (−0,12 e +0,04). Dal 9 novembre (9 giorni) demo +5,46%, paper +7,67%, −0,24 punti al
  giorno. Funding dal 7 novembre +18,54 USDT, commissioni 1,40 USDT. Il funding del paper per regolamento (fase 2) si confronta dal
  prossimo confronto settimanale.
* **17 novembre 2026, 09:00 UTC, voce 3, perché il demo incassa meno funding del paper** (sezione nuova dello stato, commit d5c6708,
  revisione `reviews/reports/2026-11-17-stato-funding-demo-paper.md`; prima lettura `ops/results/0757-17nov-stato-funding-demo-paper.md`):
  regolamento per regolamento, alle 00, 08 e 16 UTC il demo incassa **più** del paper (per esempio il 17 novembre alle 00 +0,068% contro
  +0,026% del conto), ma nelle altre ore il paper registra molti più pagamenti (16 novembre: 156 contro 45) e incassa molto di più
  (+0,141% contro +0,040%); nel giorno intero del 16 novembre paper +0,22%, demo +0,13%. La causa: **sul mercato vero di Binance 49 delle
  67 monete di G1 di oggi pagano il funding più spesso che ogni 8 ore** (`/fapi/v1/fundingInfo` pubblico, 17 novembre), e il paper conta
  quei regolamenti veri (`/fapi/v1/fundingRate` del mercato vero); il conto demo ha un suo funding, con molte meno monete a 4 ore e tassi
  suoi (il pubblico del demo non si legge da qui, errore 451: da confermare dalla macchina). **Capito**: il funding più basso del demo
  (circa −20%, la parte più grande dello scarto «a regime») è del conto demo, non un costo del conto vero, che incasserebbe il funding
  del mercato vero come il paper. Il confronto del funding si fa quindi fra il paper e il mercato vero (l'archivio di Binance, quando
  esce il file di novembre), non fra demo e paper.
* **17 novembre 2026, 12:30 UTC, voci 3 e 2 con le esecuzioni e i pagamenti del demo** (`ops/results/0757-17nov-stato-funding-demo-paper.md`,
  sezioni «il funding per regolamento» ed «esecuzioni, commissioni e funding»). **Voce 3, la conferma dagli incassi del demo stesso**:
  ai regolamenti delle 00, 08 e 16 il demo riceve il funding su quasi tutte le monete del paper (da 48/51 a 52/56 pagamenti demo/paper),
  agli altri orari su molte meno (15 novembre, 12 e 20: 39/104; 16 novembre, 04, 12 e 20: 45/156; 17 novembre, 04: 17/54), cioè circa
  15-20 monete per regolamento contro 52-54 del paper. Sul demo quindi solo circa un terzo delle monete di G1 paga ogni 4 ore, contro 49
  su 67 del mercato vero: la lettura dell'elenco degli intervalli del demo dalla macchina darebbe solo i nomi, non cambia la conclusione,
  e non si fa. Il funding del demo non si usa per giudicare il conto vero. **Voce 2**: dal 12 al 17 novembre (6 giorni) il demo ha
  scambiato 1.879 USDT con 0,5121 USDT di commissioni, **0,0273% del valore**; il 66% del valore è rimasto nel libro (commissione bassa)
  e il 34% ha pagato la commissione piena, contro il 73% e 0,0254% dei primi giorni a regime (9-12 novembre); da un giorno all'altro la
  quota nel libro va dal 26% (14 novembre, solo 68 USDT) all'80%. I 13 giorni a regime chiesti dal revisore per conoscere la quota a ±5
  punti si raggiungono il 21 novembre: il conto sull'esame a 280 USDT con il mazzo completo si rifà nel confronto settimanale del 23.
* **17 novembre 2026, 16:30 UTC, voce 2, quanto vale al massimo l'ordine «solo nel libro»** (stima dai numeri di
  `ops/results/0757-17nov-stato-funding-demo-paper.md`, dal 12 novembre 00:00 al 17 novembre 08:32, 5,36 giorni): il demo ha pagato
  0,5121 USDT di commissioni su 1.879 USDT scambiati; se tutto fosse rimasto nel libro (0,02%) avrebbe pagato 0,3758: **0,136 USDT in
  meno, lo 0,0025% del conto al giorno, circa 0,9 punti l'anno** (somma semplice, conto di 1.039 USDT; G1 scambia ogni giorno circa un
  terzo del conto). È il massimo: un ordine «solo nel libro» che il prezzo non tocca resta da fare dopo, a un prezzo peggiore o a mercato
  (0,04%), e lo scarto dai pesi voluti cresce. **Capito**: il guadagno possibile è piccolo rispetto al rischio di eseguire meno ordini;
  il cambio non si fa ora (tocca il percorso degli ordini: live-path-reviewer e riavvio con l'ok del proprietario) e si riguarda solo se
  la quota a commissione piena dei 13 giorni a regime (21 novembre) resta sopra un terzo, o sul conto vero.
* **18 novembre 2026, 04:50 UTC, voce 8, l'undicesimo ribilancio a 1.000 USDT** (`ops/results/0758-18nov-log-ribilancio-1000.md`,
  `0759-18nov-stato-ribilancio-1000.md`): 8 ordini (7 a limite, 1 a mercato), 45 variazioni sotto il minimo (8,3% del conto), gli stessi
  3 rifiutati (EVAAUSDT e UAIUSDT assenti sul demo, LITUSDT non apribile); nessun errore nuovo nel registro; paper G1, G11 e G1 neutra
  ribilanciati alle 00:09-00:17, ordini limite del paper 56 eseguiti su 56. Scarto fra posizioni vere e volute 13,8%; esposizione lorda
  paper 200,0%, demo 198,0%. Equity del demo 1.033,31 (+3,33% dall'8 novembre), G1 nel paper 11.140,93 (+4,92%, base di ieri): il demo
  1,59 punti sotto (ieri 1,15). Fra le due letture delle 04:20 il demo −1,55%, il paper −1,13%. Dal 9 novembre (10 giorni) demo +3,83%,
  paper +6,46%, −0,26 punti al giorno. **Il 17 novembre moneta per moneta** (`misure_g1/voce11_attribuzione_17nov.py`, pesi delle 04:20
  del 17, prezzi mark del mercato vero dalle 00:05 alle 00:05): paper −0,74%, demo con i suoi pesi −0,87%, **le posizioni diverse spiegano
  −0,13 punti** (BULLAUSDT −0,11 e MAGMAUSDT −0,08: il demo vendeva meno di due monete scese del 30% e del 16%, resti sotto il minimo;
  LITUSDT, che manca, +0,07); funding (+0,140% contro +0,139%) e spese uguali. Il paper da ribilancio a ribilancio fa −0,51% (11.200,92 →
  11.143,37), vicino al calcolo. Il resto dello scarto del giorno (circa 0,3 punti) **non si spiega con i prezzi del mercato vero**: le
  cause possibili sono i prezzi propri del conto demo (ha libri e prezzi suoi, come il funding) e le ore diverse delle letture (il paper
  scrive l'equity verso le :06 di ogni ora, il demo verso le :35); la riga del 18 restituisce già +0,23. Non è un costo dell'esecuzione.
* **19 novembre 2026, 04:40 UTC, voce 8, il dodicesimo ribilancio a 1.000 USDT** (`ops/results/0760-19nov-log-ribilancio-1000.md`,
  `0761-19nov-stato-ribilancio-1000.md`): 13 ordini, **tutti a limite**; 41 variazioni sotto il minimo (8,4% del conto); gli stessi 3
  rifiutati (EVAAUSDT, UAIUSDT, LITUSDT) e una moneta nuova che sul demo non c'è, **IRYSUSDT** (+0,37% nel paper); nessun errore nuovo nel
  registro; paper G1, G11 e G1 neutra ribilanciati alle 00:09-00:18, ordini limite del paper 58 eseguiti su 58. Scarto fra posizioni vere e
  volute 14,0%; esposizione lorda paper 200,0%, demo 198,3%. Equity del demo 1.023,90 (+2,39% dall'8 novembre), G1 nel paper 11.000,82
  (+3,60%): il demo 1,21 punti sotto (ieri 1,59). **Il 18 novembre il demo fa +0,51 punti sul paper** (−0,99% contro −1,50%): restituisce
  quasi tutto lo scarto del 17 (−0,62), che quindi veniva in gran parte dalle ore diverse delle letture o dai prezzi propri del demo, come
  scritto ieri; sui due giorni −0,11 punti. Dal 9 novembre (11 giorni) demo +2,88%, paper +5,12%, −0,20 punti al giorno.
* **20 novembre 2026, 04:40 UTC, voce 8, il tredicesimo ribilancio a 1.000 USDT** (`ops/results/0762-20nov-log-ribilancio-1000.md`,
  `0763-20nov-stato-ribilancio-1000.md`): 7 ordini (6 a limite, 1 a mercato); 47 variazioni sotto il minimo (8,7% del conto, il valore più
  alto da quando si misura); gli stessi 3 rifiutati e IRYSUSDT assente; nessun errore nuovo; paper G1, G11 e G1 neutra ribilanciati alle
  00:09-00:18, ordini limite del paper 58 su 58. Scarto fra posizioni vere e volute 13,9%; **esposizione lorda del demo 189,6% contro 200,0%
  del paper** (ieri 198,3%): con le variazioni sotto il minimo che si accumulano il demo resta più scarico. Equity del demo 1.013,88 (+1,39%
  dall'8 novembre), G1 nel paper 10.887,14 (+2,53%): il demo 1,14 punti sotto (ieri 1,21). Il 19 novembre demo −1,11%, paper −1,13%. Dal 9
  novembre (12 giorni) demo +1,88%, paper +4,04%, −0,18 punti al giorno.
* **20 novembre 2026, 16:40 UTC, voce 12, perché G1 non guadagna nel ribasso del 18-19 novembre** (domanda del proprietario;
  `misure_g1/voce12_ribasso_18_19nov.py`, pesi del paper delle letture 0759 e 0761, prezzi mark del mercato vero dalle 00:05 alle 00:05,
  senza funding e spese). **18 novembre** (Bitcoin −3,0%): il lato comprato scende in media del 2,41%, quello venduto solo dell'1,10%:
  −1,31 punti (le monete comprate, più grandi, scendono più di quelle vendute). **19 novembre** (Bitcoin −1,3%): il lato comprato è quasi
  fermo (−0,16%), quello venduto **sale** dell'1,20% mentre il mercato scende: −1,36 punti. Il peso maggiore è di due monete piccole vendute
  che salgono di colpo: **ICNTUSDT** +20,7% e +28,0% (peso −2,5%: −0,51 e −0,69 punti, −1,2 in due giorni da sola) ed EVAAUSDT +22,5% e
  +30,5% (−0,20 e −0,28; sul demo non c'è). **Capito**: G1 guadagna nei ribassi solo se le monete vendute scendono più di quelle comprate;
  questa volta le piccole vendute hanno avuto fiammate al rialzo nonostante il mercato in calo: è lo stesso fatto della voce 12 (nel 2026 il
  lato venduto perde sulle monete piccole) e della prova 156 (uscire dopo la fiammata non recupera). Nessuna prova nuova.
* **21 novembre 2026, 04:40 UTC, voce 8 (quattordicesimo ribilancio a 1.000 USDT) e voce 2 sui 13 giorni a regime**
  (`ops/results/0764-21nov-log-ribilancio-1000.md`, `0765-21nov-stato-ribilancio-1000.md`). Ribilancio: 18 ordini, **tutti a limite**; 35
  variazioni sotto il minimo (9,2% del conto); gli stessi rifiuti e IRYSUSDT assente; nessun errore nuovo; paper ordini limite 57 su 57.
  Equity del demo 1.030,92 (+3,09% dall'8 novembre), G1 nel paper 10.966,34 (+3,27%): **il demo è 0,18 punti sotto** (ieri 1,14): il 20
  novembre, con il Bitcoin −5,1%, il demo fa +1,88% e il paper +1,16%. Dal 9 novembre (13 giorni) demo +3,59%, paper +4,79%, −0,09 punti al
  giorno. Esposizione lorda del demo nella lettura delle 04:20: 177,1% contro 200%: non è un problema dell'esecuzione: circa 6 punti sono
  le monete che mancano al demo (LIT, UAI, EVAA, IRYS), circa 5,5% è il prezzo sceso fra il ribilancio e la lettura (Bitcoin −5,1% fra le
  00:05 e le 04:20; il demo è letto ai prezzi di adesso, il paper a quelli del ribilancio), il resto i resti sotto il minimo; tutti e due i
  lati sono all'88,5%. **Voce 2, 13 giorni a regime (9-21 novembre)**, unendo le letture 0736, 0757 e 0765 senza contare due volte gli
  stessi giorni: circa 3.038 USDT scambiati, **68,5% del valore nel libro (commissione bassa), 31,5% a commissione piena, 0,0272% medio:
  1,36 volte lo 0,02% assunto** (gli ultimi due giorni 85-89% nel libro). Limite della misura: le esecuzioni sono lette solo per le monete
  tenute al momento della lettura (il 16 novembre la lettura 0757 dà 689 USDT, la 0765 615 con la stessa commissione), quindi per i giorni
  più vecchi la quota in % è un po' gonfiata; per ogni giorno vale la lettura più vicina. Il numero va nel confronto settimanale di lunedì.
* **22 novembre 2026, 04:25 UTC, voce 8 (quindicesimo ribilancio a 1.000 USDT)** (`ops/results/0766-22nov-log-ribilancio-1000.md`,
  `0767-22nov-stato-ribilancio-1000.md`). Ribilancio: solo **4 ordini, tutti a limite** (i pesi cambiano poco: 49 variazioni sotto il
  minimo, 9,2% del conto); gli stessi 3 rifiuti (EVAA e UAI per il margine, LIT chiusa all'apertura sul demo) e IRYSUSDT assente; nessun
  errore nuovo; paper ordini limite 57 su 57. Il 21 novembre G1 perde: demo −3,13%, paper −3,07%. Equity del demo 1.008,08 (+0,81%
  dall'8 novembre), G1 nel paper 10.748,97 (+1,22% dalla stessa base di ieri, 10.619): **il demo è 0,41 punti sotto** (ieri 0,18). Dal 9
  novembre (14 giorni, tabella dello stato) demo +1,29%, paper +2,72%, −0,10 punti al giorno. Esposizione lorda del demo 193,3% contro
  200%, scarto fra posizioni vere e volute 14,4% del conto (LIT −3,4%). Stop del conto a 688,73 USDT, oggi −4,86% dal massimo.
* **22 novembre 2026, 04:23 UTC, voce 14, prima lettura** (`misure_g1/voce14_letture/2026-11-22.md`, commit 5dc34bd, prima dei prezzi):
  31 monete vendute; nell'archivio articoli solo per Monero (in realtà su XMR1, un altro gettone) e Hyperliquid (il ribasso generale);
  21 ricerche sul web (una per moneta con peso di almeno il 2%): nessuna notizia valida nelle 48 ore. **Nessuna moneta «sì».** Limite
  scritto: la ricerca sul web dà riassunti di pagine automatiche, spesso senza data; le notizie delle ultime 48 ore possono mancare.
* **23 novembre 2026, 04:25 UTC, voce 8 (sedicesimo ribilancio a 1.000 USDT)** (`ops/results/0768-23nov-log-ribilancio-1000.md`,
  `0769-23nov-stato-ribilancio-1000.md`). Ribilancio: 27 ordini, **tutti a limite**; 31 variazioni sotto il minimo (7,0% del conto);
  rifiutati EVAA, LIT, UAI e, nuova, PIEVERSE (non c'è sul demo, lo stesso errore di EVAA); IRYSUSDT assente; nessun errore nuovo nel
  registro (solo le richieste dell'interesse aperto per contratti chiusi). Il 22 novembre demo −2,09%, paper −1,33% (il demo 0,76 punti
  sotto); oggi fino alle 04:18 demo −0,26%, paper −0,78%. Equity del demo 975,30 (−2,47% dall'8 novembre), G1 nel paper 10.442,08. **Dal 9
  novembre (15 giorni) demo −2,00%, paper −0,22%**: −0,12 punti al giorno, oscillazione 0,59. Esposizione del demo 190,6% contro 200%,
  scarto fra posizioni vere e volute 16,5% del conto. Stop del conto a 688,73 USDT, oggi −7,95% dal massimo.
* **23 novembre 2026, 04:22 UTC, voce 14, seconda lettura** (`misure_g1/voce14_letture/2026-11-23.md`, commit 470afc4, prima dei prezzi):
  29 vendute; articoli solo per XMR, HYPE, VVV e PIEVERSE, tutti sul rimbalzo dopo il crollo di sabato (movimenti di prezzo, non fatti);
  18 ricerche sul web senza notizie datate. **Nessuna moneta «sì».**
* **23 novembre 2026, voce 12, G1 dopo un crollo del Bitcoin** (`misure_g1/voce12_rimbalzi.py`, `voce12_rimbalzi.md`; crollo = Bitcoin -10% in 3 giorni, 14 giorni fra eventi, 26 eventi 2021-4 ott 2026): lato venduto **+1,0 / +2,0 / +2,6** a 1, 3, 7 giorni (normale +0,05 a 7), piccole 51-100 positive; lato comprato -2,8 a 7 giorni (normale +0,95); G1 -0,16 contro +1,01. Errori grandi quanto le medie: nessun effetto netto. **Capito**: sul passato le piccole vendute non perdono dopo i crolli; la settimana del 21-22 e' un caso solo. Nessuna regola provata; da guardare semmai il lato comprato (idea senza perche' forte).
* **24 novembre 2026, 04:25 UTC, voce 8 (diciassettesimo ribilancio a 1.000 USDT)** (`ops/results/0771`, `0772`): 9 ordini (8 a limite,
  1 a mercato), 45 variazioni sotto il minimo (7,0% del conto), gli stessi 4 rifiuti e IRYSUSDT assente; nessun errore nuovo. Il 23
  novembre demo +1,71%, paper +0,96%. Equity del demo 993,05 (−0,69% dall'8 novembre), G1 nel paper 10.664,47; **dal 9 novembre (16 giorni)
  demo −0,22%, paper +1,91%** (−0,13 punti al giorno). Lettura delle monete vendute (voce 14, terza): nessuna «sì»; da oggi niente
  ricerche sul web senza un articolo che faccia pensare a un fatto (due mattine su due senza risultati).
* **25 novembre 2026, 04:25 UTC, voce 8 (diciottesimo ribilancio a 1.000 USDT)** (`ops/results/0773`, `0774`): 4 ordini a limite, 51
  variazioni sotto il minimo (7,4% del conto), gli stessi 4 rifiuti e IRYSUSDT assente; nessun errore nuovo. Il 24 novembre demo −0,59%,
  paper +0,23% (il demo 0,82 sotto). Equity del demo 991,51 (−0,85% dall'8 novembre), G1 nel paper 10.672,34, F5 nel paper 10.876,97
  (F5 +1,16% e G1 +0,07% fra le letture delle 04:18 del 24 e del 25). **Dal 9 novembre (17 giorni) demo −0,37%, paper +1,98%** (−0,14 punti
  al giorno). Voce 14, quarta lettura: nessuna «sì».
* **26 novembre 2026, 04:30 UTC, voce 8 (diciannovesimo ribilancio a 1.000 USDT)** (`ops/results/0775`, `0776`): 6 ordini (5 a limite, 1 a
  mercato), 48 variazioni sotto il minimo (8,8% del conto), gli stessi 4 rifiuti e IRYSUSDT assente. Errori: un tempo scaduto nelle
  protezioni alle 17:36 del 25 (riprovato dopo un minuto, nessun effetto) e tre messaggi a Telegram non partiti fra l'01:24 e l'01:25 del 26.
  Il 25 novembre demo −1,39%, paper −2,07% (il demo 0,68 sopra). Equity del demo 987,27 (−1,27% dall'8 novembre), G1 nel paper
  10.555,59, F5 nel paper 10.698,10 (fra le letture delle 04:18 del 25 e delle 04:19 del 26: G1 −1,09%, F5 −1,64%). **Dal 9 novembre
  (18 giorni) demo −0,80%, paper +0,87%** (−0,095 punti al giorno). Monete oggi: paper 58, demo 52; esposizione lorda 200,0% contro 189,9%;
  posizioni vere contro volute: scarto 16,0% del conto, oltre il 2% solo LITUSDT (−3,2%). Voce 14, quinta lettura: due «sì» (HYPE −6,46%,
  VVV −3,57%).
* **27 novembre 2026, 04:28 UTC, voce 8 (ventesimo ribilancio a 1.000 USDT)** (`ops/results/0777`, `0778`): 10 ordini, tutti a limite;
  43 variazioni sotto il minimo (7,2% del conto), gli stessi 4 rifiuti (EVAA, LIT, PIEVERSE, UAI) e IRYSUSDT assente. Nessun errore nuovo
  (nel log solo i rifiuti di Binance sull'interesse aperto di MITO e PTB, del vecchio sistema). Il 26 novembre demo +2,87%, paper +3,01%
  (il demo 0,14 sotto). Equity del demo 1.000,05 (+0,01% dall'8 novembre), G1 nel paper 10.700,73, F5 nel paper 10.777,72 (fra le letture
  delle 04:19 del 26 e del 27: G1 +1,38%, F5 +0,74%). **Dal 9 novembre (19 giorni) demo +0,49%, paper +2,25%** (−0,094 punti al giorno).
  Monete oggi: paper 58, demo 52; esposizione lorda 200,0% contro 193,0%; posizioni vere contro volute: scarto 14,7% del conto, oltre il
  2% solo LITUSDT (−3,4%). Voce 14, sesta lettura: due «sì» (HYPE −6,36%, NEAR −4,90%). Dall'audit del 26 novembre: la differenza fra
  demo e paper sta nelle monete che hanno tutti e due (circa −0,15 punti al giorno), non in quelle che mancano al demo; il bot non chiude
  le posizioni rimaste sotto il minimo (revisione di F5 del 27 novembre, `audits/reports/2026-11-27-F5_CONTO_VERO.md`): sul demo quanto
  pesa è da misurare (backlog P36).
* **27 novembre 2026, l'esame delle varianti** (audit del 26 novembre, `research/programma6/ESAME_NUMERI_2026-11-27.md`): una variante
  di G1 si giudica con l'N di oggi (23 novembre). Oggi le serve uno Sharpe di 2,27 su 300 settimane per arrivare a 0,80 (2,09 senza le serie
  a incasso quasi fisso, 1,96 con la V simmetrica: regole non ufficiali, decide il proprietario); G1 ha 1,97 (`asticella.sharpe_minimo`).
  **Dal 27 novembre, con l'esame deciso dal proprietario** (V simmetrica e settimane efficaci): 1,96 su 300 settimane con settimane non
  legate, circa 2,06 per una variante con le settimane legate come G1 (`research/programma6/ESAME_NUMERI_2026-11-27_REGOLA_NUOVA.md`).
* **28 novembre 2026, 04:25 UTC, voce 8 (ventunesimo ribilancio a 1.000 USDT, il primo dopo il riavvio con le correzioni dell'audit)**
  (`ops/results/0787`, `0788`): il demo decide alle 00:09:51, 15 secondi dopo il paper G1 (prima 9-14 minuti dopo); 10 ordini, 0 rifiutati,
  4 saltati perché non disponibili sul demo (EVAA, LIT, PIEVERSE, UAI: le aperture si saltano, le chiusure no) e IRYS assente; eseguiti a
  limite 7, a mercato 2; 42 variazioni sotto il minimo (8,6% del conto). Posizioni vere contro volute: scarto 8,6% del conto (ieri 14,7%),
  nessuna moneta oltre il 2% (ieri LIT −3,4%). Il 27 novembre demo +2,69%, paper +3,17% (−0,48). Equity del demo 1.037,09, G1 nel paper
  11.152,23, F5 nel paper 11.277,04. **Dal 9 novembre (20 giorni) demo +4,21%, paper +6,57%** (−0,115 punti al giorno). Il paper con la
  finestra degli ordini limite più severa: G1 56 eseguiti su 59, costo 2,05 contro 1,71 tutto a mercato (G11 4,75 contro 3,04, G1N 3,21
  contro 1,78): oggi l'attesa del limite è costata più del mercato. Voce 14, settima lettura: un «sì» (HYPE −6,51%).
* **29 novembre 2026, 04:30 UTC, voce 8 (ventiduesimo ribilancio a 1.000 USDT)** (`ops/results/0789`, `0790`): il demo decide alle
  00:09:59, 26 secondi dopo il paper G1; 25 ordini, 0 rifiutati, 3 saltati perché non disponibili (EVAA, PIEVERSE, UAI; LIT di nuovo
  disponibile), IRYS assente; eseguiti a limite 24, a mercato 1; 28 variazioni sotto il minimo (7,2% del conto); posizioni vere contro
  volute: scarto 7,2%, nessuna moneta oltre il 2%. Il 28 novembre demo +3,65%, paper +2,47% (+1,18). Equity del demo 1.073,24, G1 nel
  paper 11.437,47, F5 nel paper 11.790,90. **Dal 9 novembre (21 giorni) demo +7,84%, paper +9,29%** (−0,065 punti al giorno, ieri −0,115).
  Paper con la finestra severa: G1 52 su 58, costo 3,01 contro 2,33 tutto a mercato (G11 1,91 contro 2,61, G1N 1,40 contro 2,44): un giorno
  peggio del mercato, due giorni meglio. Voce 14, ottava lettura: nessun «sì». Il bot è stato riavviato il 28 novembre alle 06:33 UTC da
  fuori da questa sessione (codice `a107ac29`, nessun file del bot diverso da quello avviato il 27): da capire chi l'ha fatto.
* **30 novembre 2026, 04:30 UTC, voce 8 (ventitreesimo ribilancio a 1.000 USDT)** (`ops/results/0792`, `0793`): il demo decide alle
  00:14:11, 34 secondi dopo il paper G1 (di lunedì F5 decide prima, alle 00:09); 31 ordini, 0 rifiutati, 3 saltati perché non
  disponibili, IRYS assente; eseguiti a limite 30, a mercato 1; 24 variazioni sotto il minimo (6,0% del conto); scarto delle posizioni 6,2%.
  Il 29 novembre demo −0,81%, paper −2,72% (+1,91); il 30 (fino alle 03:24) demo −1,30%, paper −2,10%. **Dal 9 novembre (22 giorni) demo
  +5,01%, paper +3,36%: il demo è passato davanti** (+0,069 punti al giorno; una settimana fa −0,115). Equity: demo 1.045,03, G1 nel paper
  10.816,11, F5 11.322,61, G11 10.829,97, G1N 11.107,64, eventi 10.313,71. Paper con la finestra severa: G1 56 su 59, costo 1,41 contro 4,07
  tutto a mercato. Voce 14, nona lettura: un «sì» (HYPE −8,45%). Da capire nel confronto di oggi perché il demo fa meglio del paper negli
  ultimi tre giorni (+3,89 punti).
* **1° dicembre 2026, 04:30 UTC, voce 8 (ventiquattresimo ribilancio a 1.000 USDT)** (`ops/results/0794`, `0795`): il demo decide alle
  00:10:07, 23 secondi dopo il paper G1; 21 ordini, 0 rifiutati, 3 saltati perché non disponibili, IRYS assente; tutti a limite; 30
  variazioni sotto il minimo (7,0% del conto); scarto delle posizioni 7,3%. Il 30 novembre (giorno intero) demo −0,06%, paper −0,67%
  (+0,61). **Dal 9 novembre (23 giorni) demo +5,45%, paper +4,17%** (+0,051 al giorno). Equity: demo 1.049,44, G1 nel paper 10.900,88, F5
  11.446,97. Paper con la finestra severa: G1 48 su 54, costo 2,65 contro 3,32 tutto a mercato; G1N 6,64 contro 3,18 (il caso più caro dal
  riavvio). Voce 14, decima lettura: un «sì» (HYPE −8,64%, il fondo di Franklin da oggi).
* **2 dicembre 2026, 04:30 UTC, voce 8 (venticinquesimo ribilancio a 1.000 USDT)** (`ops/results/0796`, `0797`): il demo decide alle
  00:09:41, 16 secondi dopo il paper G1; 12 ordini, 0 rifiutati, 3 saltati perché non disponibili, IRYS assente; 11 a limite e 1 a
  mercato; 40 variazioni sotto il minimo (9,5% del conto); scarto delle posizioni 9,6%, nessuna moneta oltre il 2%. Il 1° dicembre
  (giorno intero) demo −0,51%, paper −0,45% (−0,06). **Dal 9 novembre (24 giorni) demo +5,61%, paper +4,23%** (+0,052 al giorno).
  Equity: demo 1.050,99, G1 nel paper 10.907,63, F5 11.497,47. Funding del 1° dicembre: demo +0,160%, paper +0,105%. Registro del bot
  dal 29 novembre senza errori né avvisi. Voce 14, undicesima lettura: un «sì» (HYPE −8,32%, Fidelity registra un fondo su Hyperliquid).
* **3 dicembre 2026, 04:30 UTC, voce 8 (ventiseiesimo ribilancio a 1.000 USDT)** (`ops/results/0798`, `0799`): il demo decide alle
  00:09:33, 11 secondi dopo il paper G1; 6 ordini, 0 rifiutati, 3 saltati perché non disponibili (IRYS non più fra le mancanti); tutti e 6 a
  limite; 46 variazioni sotto il minimo (9,6% del conto); scarto delle posizioni 9,7%, nessuna moneta oltre il 2%. Il 2 dicembre (giorno
  intero) demo −0,94%, paper −1,17% (+0,23). **Dal 9 novembre (25 giorni) demo +5,28%, paper +4,06%** (+0,044 al giorno). Equity: demo
  1.047,79, G1 nel paper 10.890,17, F5 11.464,20. Registro del bot senza errori né avvisi. Voce 14, dodicesima lettura: nessun «sì» (HYPE
  −8,02%: lo stesso fatto di ieri).
* **4 dicembre 2026, 04:30 UTC, voce 8 (ventisettesimo ribilancio a 1.000 USDT)** (`ops/results/0806`, `0807`): il demo decide alle
  00:09:48, 18 secondi dopo il paper G1; 11 ordini, 0 rifiutati, 2 saltati perché non disponibili; tutti a limite; 44 variazioni sotto
  il minimo (9,2% del conto); scarto delle posizioni 9,0%, nessuna moneta oltre il 2%. Il 3 dicembre (Bitcoin −10,3%) demo +2,11%, paper
  +3,28% (−1,17). **Dal 9 novembre (26 giorni) demo +6,92%, paper +6,07%** (+0,027 al giorno). Equity: demo 1.064,06, G1 nel paper
  11.099,52, F5 11.845,77. Registro senza errori (dopo il riavvio delle 01:16). Voce 14: nessun «sì».
* **5 dicembre 2026, 04:30 UTC, voce 8 (ventottesimo ribilancio a 1.000 USDT)** (`ops/results/0810`, `0811`): il demo decide alle
  00:10:28, 36 secondi dopo il paper G1; 35 ordini, 0 rifiutati, 2 saltati perché non disponibili; tutti a limite; 22 variazioni sotto il
  minimo (6,7% del conto); scarto delle posizioni 6,8%, nessuna moneta oltre il 2%. Il 4 dicembre demo +0,16%, paper +0,22%. **Dal 9
  novembre (27 giorni) demo +8,00%, paper +7,53%**. Equity: demo 1.074,80, G1 nel paper 11.252,44, F5 11.940,93. Registro senza errori.
  Voce 14: un «sì» (HYPE −8,76%, Fidelity deposita la domanda per un fondo quotato).
* **6 dicembre 2026, 04:30 UTC, voce 8 (ventinovesimo ribilancio a 1.000 USDT)** (`ops/results/0813`): 22 ordini, 0 rifiutati,
  2 saltati perché non disponibili (PIEVERSE, UAI: −1,99% e −1,98% nel paper); tutti a limite; 36 variazioni sotto il minimo (7,2% del
  conto); scarto delle posizioni 7,3%, nessuna moneta oltre il 2%. Il 5 dicembre demo +3,53%, paper +2,85%. **Dal 9 novembre (28 giorni)
  demo +9,89%, paper +8,64%**. Equity: demo 1.093,59, G1 nel paper 11.368,53, F5 12.143,40. Ultimo errore del demo il 25 novembre. Voce
  14: nessun «sì».
* **7 dicembre 2026, 04:30 UTC, voce 8 (trentesimo ribilancio a 1.000 USDT)** (`ops/results/0814`): 32 ordini, 0 rifiutati, tutti a
  limite; 4 monete non disponibili sul demo (ELSA, MMT, PIEVERSE, UAI); 30 variazioni sotto il minimo (5,9% del conto); scarto delle
  posizioni 5,7%, nessuna moneta oltre il 2%. Il 6 dicembre demo −0,93%, paper −1,36%. **Dal 9 novembre (29 giorni) demo +10,51%, paper
  +8,33%**. Equity: demo 1.099,80, G1 nel paper 11.337,05, F5 12.306,71 (ancora al 200%: il 300% entra con il riavvio). Voce 14: un «sì»
  (XMR −5,74%, piano contro i computer quantistici).
* **8 dicembre 2026, 04:30 UTC, voce 8 (trentunesimo ribilancio a 1.000 USDT, il primo al 300%)** (`ops/results/0818`, `0819`): 51
  ordini, 0 rifiutati, 48 a limite e 3 a mercato; 5 monete non disponibili sul demo (ELSA, EVAA, MMT, PIEVERSE, UAI); 3 variazioni sotto il
  minimo (1,3% del conto); scarto delle posizioni 1,9%, nessuna moneta oltre il 2%. Esposizione lorda: paper 300,0%, demo 283,2% (la
  differenza sono le 5 monete che il demo non ha). Il 7 dicembre demo −0,45%, paper −1,69%. **Dal 9 novembre (30 giorni) demo +9,08%, paper
  +5,83%**. Equity: demo 1.085,57, G1 nel paper 11.074,46, F5 12.069,69 (al 300% dal 14 dicembre). Voce 14: un «sì» (HYPE, la richiesta
  di Fidelity per fondi quotati con lo staking).
* **11 dicembre 2026, 04:40 UTC, voce 8** (`ops/results/0822`, `0823`; le note del 9 e del 10 dicembre mancano: sessione ferma): 9 ordini,
  0 rifiutati, tutti a limite; 5 monete non disponibili sul demo; **41 variazioni sotto il minimo (10,0% del conto)**; scarto delle posizioni
  10,0%, nessuna moneta oltre il 2%. Il 10 dicembre demo +0,50%, paper −0,11%. **Dal 9 novembre (33 giorni) demo +7,23%, paper +4,20%**.
  Equity: demo 1.067,13, G1 nel paper 10.904,21, F5 12.116,12. Il bot è ripartito da solo il 10 dicembre alle 06:16 UTC (commit 8ca9ad2e,
  con le correzioni C320 e C324-C326): nessuna richiesta dal repository. Voce 14: un «sì» (VVV, emissione dimezzata).
* **12 dicembre 2026, 04:25 UTC, voce 8** (`ops/results/0826`, `0827`): 11 ordini, 0 rifiutati, tutti a limite; 5 monete non disponibili
  sul demo; 40 variazioni sotto il minimo (7,8% del conto); scarto delle posizioni 7,8%, nessuna moneta oltre il 2%; nessun errore nuovo
  nel registro. L'11 dicembre demo +2,25%, paper +2,69%. **Dal 9 novembre (34 giorni) demo +9,66%, paper +5,78%**. Equity: demo 1.091,30,
  G1 nel paper 11.069,37, F5 12.416,00. Voce 14: nessun «sì» (HYPE, solo analisi del grafico).
* **13 dicembre 2026, 04:25 UTC, voce 8** (`ops/results/0828`, `0829`; la nota del 12 nel diario): 17 ordini, 15 a limite e 2 a mercato,
  0 rifiutati; 5 monete non disponibili sul demo; 34 variazioni sotto il minimo (5,6% del conto); scarto delle posizioni 5,8%, nessuna moneta
  oltre il 2%; nessun errore nel registro. Il 12 dicembre demo −2,67%, paper −2,74% (giornata di rimbalzo di Bitcoin). **Dal 9 novembre (35
  giorni) demo +6,37%, paper +2,82%**. Equity: demo 1.058,61, G1 nel paper 10.760,15, F5 12.312,69. Voce 14: un «sì» (HYPE).
* **14 dicembre 2026, 04:30 UTC, voce 8** (`ops/results/0830`, `0831`): 43 ordini, 37 a limite e 6 a mercato, 0 rifiutati; 5 monete non
  disponibili sul demo (fra cui LIT, −10% nel paper); 18 variazioni sotto il minimo (4,6% del conto); scarto delle posizioni 4,8%, nessuna
  moneta oltre il 2%; nessun errore nel registro. Esposizione lorda paper 300%, demo 272,7%. **Dal 9 novembre (36 giorni) demo +10,00%, paper
  +6,44%**. Equity: demo 1.094,73, G1 nel paper 11.138,31, F5 12.551,68 (oggi il primo lunedì al 300%: 60 ordini a limite su 64). Il bot è
  ripartito il 13 dicembre alle 06:27 UTC (systemd, codice 27c2dcc, DRY_RUN vero; non chiesto da questa sessione). Voce 14: nessun «sì».
* **15 dicembre 2026, 04:30 UTC, voce 8** (`ops/results/0832`, `0833`): 21 ordini, 20 a limite e 1 a mercato, 0 rifiutati; 5 monete non
  disponibili sul demo; 34 variazioni sotto il minimo (8,3% del conto); scarto delle posizioni 8,5%, nessuna moneta oltre il 2%; nessun
  errore nel registro. Esposizione lorda paper 300%, demo 269,8%. **Dal 9 novembre (37 giorni) demo +7,32%, paper +5,06%**. Equity: demo
  1.068,03 (−2,4% in un giorno), G1 nel paper 10.994,17, F5 12.318,90 (−1,9%). Voce 14: nessun «sì».
* **16 dicembre 2026, 04:27 UTC, voce 8** (`ops/results/0835`, `0836`): 9 ordini, tutti a limite, 0 rifiutati; 5 monete non disponibili
  sul demo (ELSA, EVAA, LIT, MMT, PIEVERSE: 20,8% del peso del paper); 44 variazioni sotto il minimo (10,5% del conto); scarto delle
  posizioni 10,6%, nessuna moneta oltre il 2%. Un errore di collegamento con il demo il 15 dicembre dalle 16:46 alle 16:52 UTC (protezioni,
  tempo scaduto verso demo-fapi.binance.com), poi passato da solo. Esposizione lorda paper 300%, demo 275,2%. **Dal 9 novembre (38 giorni)
  demo +8,22%, paper +5,16%**. Equity: demo 1.077,02 (+1,04% nel giorno), G1 nel paper 11.004,85, F5 12.242,05 (−0,6%). Voce 14: HYPE «sì»
  (Bitwise chiede un prodotto quotato in Italia).
* **17 dicembre 2026, 04:26 UTC, voce 8** (`ops/results/0837`, `0838`): 15 ordini, 14 a limite e 1 a mercato, 0 rifiutati; 5 monete non
  disponibili sul demo (ELSA, EVAA, LIT, MMT, PIEVERSE); 38 variazioni sotto il minimo (7,3% del conto); scarto delle posizioni 7,4%,
  nessuna moneta oltre il 2%; nessun errore nuovo nel registro. Esposizione lorda paper 300%, demo 283,5%. **Dal 9 novembre (39 giorni)
  demo +6,46%, paper +2,92%**. Equity: demo 1.059,50 (−1,6% in un giorno), G1 nel paper 10.770,60 (−2,1%), G11 11.397,10 (−0,8%), F5
  11.821,75 (−3,4%). Voce 14: ZRO «sì» (aggiornamento della rete Zero il 18 dicembre).
* **18 dicembre 2026, 04:25 UTC, voce 8** (`ops/results/0839`, `0840`): 20 ordini, 19 a limite e 1 a mercato, 0 rifiutati; 5 monete non
  disponibili sul demo (ELSA, EVAA, LIT, MMT, PIEVERSE); 32 variazioni sotto il minimo (6,7% del conto); scarto delle posizioni 6,8%,
  nessuna moneta oltre il 2%; nessun errore nuovo nel registro. Esposizione lorda paper 300%, demo 275,5%. **Dal 9 novembre (40 giorni)
  demo +8,51%, paper +5,60%**. Equity: demo 1.079,85, G1 nel paper 11.050,72, G11 11.827,38, F5 12.306,40. Voce 14: nessun «sì».
* **19 dicembre 2026, 04:25 UTC, voce 8** (`ops/results/0845`, `0846`): 17 ordini, 17 a limite e 0 a mercato, 0 rifiutati; 4 monete non
  disponibili sul demo (ELSA, EVAA, LIT, PIEVERSE); 34 variazioni sotto il minimo (6,9% del conto); scarto delle posizioni 7,1%, nessuna
  moneta oltre il 2%; nessun errore nuovo nel registro. Esposizione lorda paper 300%, demo 281,3%. **Dal 9 novembre (41 giorni) demo
  +10,29%, paper +6,77%**. Equity: demo 1.097,64, G1 nel paper 11.172,93, G11 11.666,18, F5 12.408,24. Voce 14: nessun «sì».
  **Il bot è stato riavviato il 18 dicembre alle 06:10:48 UTC** (systemd: fermato e ripartito pulito; nessuna richiesta di riavvio nel
  canale della macchina): gira il commit 0db259e del 18 alle 05:34, con le correzioni del conto vero del 16 dicembre (spento, `DRY_RUN`
  vero); la miscela F5 e G11 (sera del 18) non è caricata. Causa da chiedere al proprietario (forse lui, o un aggiornamento automatico
  del sistema che riavvia i servizi).
* **20 dicembre 2026, 04:35 UTC, voce 8** (`ops/results/0852`, `0853`): 12 ordini, 11 a limite e 1 a mercato, 0 rifiutati; 4 monete non
  disponibili sul demo (ELSA, EVAA, LIT, PIEVERSE: 19% del lato venduto del paper); 40 variazioni sotto il minimo (7,9% del conto); esposizione
  lorda paper 300%, demo 285,2%; nessun errore nel registro. **Dal 9 novembre (42 giorni) demo +7,54%, paper +4,69%**. Equity: demo 1.070,26,
  G1 nel paper 10.955,76, G11 11.529,99, F5 12.202,50. Il bot riavviato il 19 alle 18:40 e alle 20:48 UTC (ok del proprietario) ha ribilanciato
  a mezzanotte come sempre: G1 alle 00:09:11, il demo alle 00:09:26; **G1T e G1TM (il filtro della tendenza) hanno comprato per la prima volta alle
  00:09:32**, dalla decisione di G1, costo d'apertura 6,00 su 10.000 ciascuna, ordini limite 29 su 31 e 53 su 55. Voce 14: nessun «sì».
* **21 dicembre 2026, 04:35 UTC, voce 8** (`ops/results/0864`, `0865`): G1 sul demo 42 ordini, 40 a limite e 2 a mercato, 0 rifiutati; 7 monete non
  disponibili sul demo (BTW, ELSA, EVAA, FF, LIT, MMT, PIEVERSE); 17 variazioni sotto il minimo (5,7% del conto); nessun errore nel registro. Equity: demo
  1.091,78, G1 nel paper 11.138,55, G11 11.883,69, F5 12.028,33. **Primo acquisto del secondo demo** (F5 con la tendenza e il tetto al 50%) alle 00:15:55 UTC,
  dieci minuti dopo la decisione: conto ridotto da zero a 1.000 USDT (valore vero 5.000), 21 ordini limite, 0 rifiutati, 4 monete non disponibili sul
  demo (EVAA, FF, MMT, PIEVERSE); alle 04:16 equity 1.013,32, 12 comprate e 9 vendute, nessun allarme. I tre paper di F5 con la tendenza hanno comprato
  le stesse 25 monete (il tetto non tocca): alle 04:06 +1,46% / +1,47% / +1,52%. Voce 14: nessun «sì».
* **22 dicembre 2026, 04:35 UTC, voce 8** (`ops/results/0866`, `0867`): G1 sul demo 8 ordini, 7 a limite e 1 a mercato, 0 rifiutati; 6 monete non
  disponibili sul demo (ELSA, EVAA, FF, LIT, MMT e altre); 46 variazioni sotto il minimo (9,6% del conto); nessun errore nel registro. Equity: demo 1.064,61,
  G1 nel paper 10.939,51, G11 11.708,61, F5 11.726,52; il secondo demo 951,77 (−4,82% dal primo acquisto, nessun allarme); G1 con la tendenza 9.916,24,
  a metà 9.863,28; le tre F5 con la tendenza circa 9.554 (−4,45%). Lunedì 21 è stata una giornata brutta per tutte (le monete piccole giù insieme). Voce 14: nessun «sì».
* **23 dicembre 2026, 04:35 UTC, voce 8** (`ops/results/0868`, `0869`): G1 sul demo 20 ordini, tutti a limite, 0 rifiutati; 7 monete non disponibili sul demo (BTW, ELSA, EVAA, FF,
  LIT, MMT, PIEVERSE); 35 variazioni sotto il minimo (8,6% del conto); nessun errore nel registro. Equity: demo 1.069,41, G1 nel paper 11.040,11, G11 11.842,83, F5 11.852,89; secondo demo
  962,13 (−3,79%); G1 con la tendenza 10.143,29, le tre F5 con la tendenza circa 9.679. Voce 14: nessun «sì».
* **24 dicembre 2026, 04:35 UTC, voce 8** (`ops/results/0873`, `0874`): G1 sul demo 23 ordini, 21 a limite e 2 a mercato, 0 rifiutati; le stesse 7 monete non disponibili sul demo; 30
  variazioni sotto il minimo (6,9% del conto); nessun errore nel registro, primo ribilancio dopo il riavvio del 23 dicembre. Equity: demo 1.061,10, G1 nel paper 10.904,72, G11 11.642,57,
  F5 11.771,36; secondo demo 973,57 (−2,64%); G1 con la tendenza 10.270,29, le tre F5 con la tendenza circa 9.769. Voce 14: due «sì», ASTER (voto per bruciare monete) e VVV (Hayes compra).
* **25 dicembre 2026, 04:35 UTC, voce 8** (`ops/results/0875`, `0876`): G1 sul demo 15 ordini, tutti a limite, 0 rifiutati; 7 monete non disponibili sul demo; 38 variazioni sotto il minimo (9,0% del conto);
  scarto fra posizioni vere e volute 9,4%, nessuna moneta oltre il 2%; nessun errore nel registro. Valore: demo 1.066,34, G1 nel paper 10.864,46, G11 11.639,65, F5 11.667,70; secondo demo 948,95 (−5,11%);
  G1 con la tendenza 10.293,69, le tre F5 con la tendenza circa 9.513 (−4,9%). Voce 14: un «sì», VVV (l'acquisto di Hayes).
* **26 dicembre 2026, 04:35 UTC, voce 8** (`ops/results/0883`, `0884`): G1 sul demo 18 ordini, tutti a limite, 0 rifiutati; le stesse 7 monete non disponibili sul demo; 36 variazioni sotto il minimo (7,4% del conto);
  scarto fra posizioni vere e volute 7,4%, nessuna moneta oltre il 2%; primo ribilancio con il codice del 25 dicembre, nessun errore nel registro. Valore: demo 1.055,49, G1 nel paper 10.658,94, G11 11.270,56, F5 11.687,29;
  secondo demo 968,29 (−3,17%); G1 con la tendenza 9.970,61, le tre F5 con la tendenza circa 9.523 (−4,8%). Voce 14: un «sì», VVV (Hayes compra ancora).
* **27 dicembre 2026, 04:35 UTC, voce 8** (`ops/results/0885`, `0886`): G1 sul demo 6 ordini, tutti a limite, 0 rifiutati; le stesse 7 monete non disponibili sul demo; 48 variazioni sotto il minimo (9,3% del conto);
  scarto fra posizioni vere e volute 9,3%, nessuna moneta oltre il 2%; nessun errore nel registro. Valore: demo 1.068,57, G1 nel paper 10.733,69, G11 11.344,89, F5 11.507,40; secondo demo 987,95 (−1,20%);
  G1 con la tendenza 9.925,21, le tre F5 con la tendenza circa 9.597 (−4,0%). Voce 14: nessun «sì».
* **28 dicembre 2026, 04:35 UTC, voce 8** (`ops/results/0893`, `0894`): G1 sul demo 27 ordini, 26 a limite e 1 a mercato, 0 rifiutati; 31 variazioni sotto il minimo (5,7% del conto); scarto fra posizioni vere e volute 5,9%,
  nessuna moneta oltre il 2%; nessun errore nel registro. Valore: demo 1.040,82, G1 nel paper 10.607,18, G11 11.081,68, F5 11.328,05; secondo demo 969,38 (−3,06%, 26 ordini al ribilancio del lunedì). **Primo giorno dei conti paper come il demo**:
  50 ordini per G1, 45 eseguiti a limite; 992,84 alle 04:17. Voce 14: nessun «sì».
* **29 dicembre 2026, 04:35 UTC, voce 8** (`ops/results/0898`, `0899`): G1 sul demo 7 ordini, 6 a limite e 1 a mercato, 0 rifiutati; 45 variazioni sotto il minimo (7,1% del conto); scarto fra posizioni vere e volute 7,1%, nessuna moneta
  oltre il 2%. Dalle 02:58 alle 03:02 circa il server del demo di Binance non ha risposto (codice 408): allarme sui due demo, chiuso da solo, nessun ordine toccato. Valore: demo 1.059,21, G1 nel paper 10.899,37, G11 11.298,67, F5 11.569,65;
  secondo demo 997,85. G1 sui dati del mercato vero 1.029,62 (8 ordini), il gemello sui dati del demo 1.013,86. Voce 14: nessun «sì».
* **30 dicembre 2026, 04:35 UTC, voce 8** (`ops/results/0901`, `0902`): G1 sul demo 24 ordini, tutti a limite, 0 rifiutati; 27 variazioni sotto il minimo (7,2% del conto); scarto fra posizioni vere e volute 7,7%, nessuna moneta
  oltre il 2%; 8 monete su 57 mancano dal demo (39,5 punti di conto su 300, le più pesanti LIT −9,1% ed ELSA −8,3%).
* **31 dicembre 2026, 04:35 UTC, voce 8** (`ops/results/0903`, `0904`): G1 sul demo 22 ordini, 21 a limite e 1 a mercato, 0 rifiutati; 32 variazioni sotto il minimo (6,9% del conto); scarto fra posizioni vere e volute 6,9%, nessuna moneta oltre il 2%; 7 monete mancano dal demo (28,8 punti di conto su 300, le più pesanti LIT −7,4% ed ELSA −7,1%).
* **1° gennaio 2027, 04:25 UTC, voce 8** (`ops/results/0915`, `0916`): G1 sul demo 12 ordini, 10 a limite e 2 a mercato, 0 rifiutati; 40 variazioni sotto il minimo (9,1% del conto); scarto fra posizioni vere e volute 9,2%, nessuna moneta oltre il 2%; 7 monete mancano dal demo (29,8 punti di conto su 300, le più pesanti ELSA −7,5% e LIT −7,4%).
* **2 gennaio 2027, 04:35 UTC, voce 8** (`ops/results/0922`, `0923`): G1 sul demo 6 ordini, tutti a limite, 0 rifiutati; 48 variazioni sotto il minimo (8,8% del conto); scarto fra posizioni vere e volute 8,7%, nessuna moneta oltre il 2%; 7 monete mancano dal demo (29,9 punti di conto su 300, le più pesanti ELSA −7,7% e LIT −7,4%).

### Misura F5, pesi (25 novembre 2026, P36/180)
Peso massimo per moneta al lunedì 43,7% (BLZ, 5 feb 2024), in settimana 44,9%: mai sopra il 60%. Somma dei pesi in settimana: massimo 397% (8 feb 2021), sopra 300% una volta,
sempre sopra 200%. Peggior moneta venduta: XRP, 25 gen 2021, +81% in settimana, -14,5% sul conto. Idea non provata: controllare la somma sul peso vero, con un tetto separato.
Fonte: `research/programma7/misure_g1/f5_peso_massimo.md`.

- **5 dicembre 2026, prova 173 (volatilità a bersaglio di G1)**: regole `G1_VOL_BERSAGLIO.md`, risultati `RISULTATI_G1_VOL_BERSAGLIO.md`. Fattore m = bersaglio / volatilità dei 20 giorni prima di G1, tetto 1 (somma pesi 2,0), passi 0,1, minimo 0,3; A 25%, B 20%. Dal 24 gen 2021: G1 +52,8% l'anno, Sharpe 1,98, discesa −30,1%, peggior anno +7,6% (2023); A +42,2%, 1,88, −27,8%, +7,3%; B +37,6%, 1,86, −25,7%, +8,2%. Probabilità che non sia fortuna 0,68 e 0,65 (soglia 0,80); differenza con G1 t −3,1 e −3,6. Non superano l'esame e non battono G1: G1 rende di più nei giorni che la variante taglia (+87% l'anno contro +37%). Come prove 42 e 155. Fonte: `research/programma7/risultati_g1_vol_bersaglio/esame.json`.

### Voce 6, G11 e G1 neutra contro G1 in avanti (1° gennaio 2027)
Script `research/miglioramenti/misure_g1/g1_g11_g1n_avanti.py` (serie in `g1_g11_g1n_avanti.csv`), dalle risposte «stato»; paper del bot su 10.000.
* **Dalla partenza (23 ottobre) al 1° gennaio 04:13 UTC** (`ops/results/0915-1gen-stato-0417.md`): G1 +13,78%, G11 +13,95%. G11 ha pagato più costi (210,66 contro 135,79, +55%: 0,75 punti) e incassato
  più funding (1.466,22 contro 1.394,66: 0,72 punti); il prezzo fa il resto (+0,20). I 2,7 punti di vantaggio di G11 del 6 novembre non ci sono più.
* **Confronto giorno per giorno, 31 ottobre - 1° gennaio** (57 intervalli; dal 25 al 30 ottobre mancano le letture): G1 +8,63%, G11 +7,82%, G1 neutra +5,62%; discesa −7,3%, −7,5%, −10,5%.
  G11 meno G1: −0,52 punti (prezzo −0,32, funding +0,43, costi −0,64), t −0,08, 5 settimane su 10 a favore, correlazione 0,915.
  G1 neutra meno G1: −2,76 punti (quasi tutto prezzo: −2,40), t −0,76, 5 settimane su 10, correlazione 0,970.
* **Capito:** il funding più fresco in avanti non si vede; costa di sicuro di più (circa 4 punti l'anno di costi in più, stima da 70 giorni) e incassa circa altrettanto. La differenza giornaliera fra G11 e G1 oscilla dello
  0,86%: per vedere 5 punti l'anno con t 2 servirebbero circa 40 anni (stima), quindi il paper non può scegliere fra i due: conta solo il conto dei costi. G1 neutra finora non ha ridotto la discesa.
* **Esito:** voce 6 chiusa come misura («non distinguibile»); nessuna variante; G11 e G1 neutra restano accese come sono. Limite: letture a ore diverse (uguali per i tre conti), al 200% fino all'8 dicembre e al 300% dopo.
