# Le leve di profitto: cosa può far guadagnare di più, in ordine

Prima versione dell'8 dicembre 2026, scritta da un agente e controllata dalla sessione principale (fonti controllate a campione: prova 174
riga 31, confronto del 7 dicembre riga 50, allocatore del 7 dicembre righe 6-22; capitale finale dal 2022 ricalcolato). Serve al giro delle 08:17:
ogni giorno si prende da qui la leva con il guadagno atteso più alto che si può muovere, la si fa partire e la si scrive al
proprietario in tre righe (`docs/SESSION_STATE.md`, 8 dicembre).

**Come si legge.** Guadagno atteso = guadagno in un anno se la leva riesce × probabilità che riesca. In USDT l'anno, su un conto da
1.000 e da 10.000 USDT. Ogni numero ha la sua fonte; dove è una stima mia c'è scritto «stima».

**Tre regole dietro tutti i numeri**
1. **«Se riesce» = F5 al 300% con lo stop del conto vero, dal 3 gennaio 2022 al 29 novembre 2026: +79,5% l'anno** (calcolo mio,
   script in fondo, sulle settimane di `research/programma7/risultati_capitale_finale/settimane_F5_A_con_stop.csv.gz`). Lascio fuori
   il 2021 (+416% in un anno, fuori misura: `anno_per_anno_da_1000.csv`); con il 2021 sarebbe +114,7%. È il passato: se il futuro
   rendesse la metà (capita spesso), tutte le leve sul conto si dimezzano insieme e l'ordine non cambia.
2. **Finché il conto vero è spento nessuna leva porta un euro vero**: paper e demo sono soldi finti. Ogni altra leva moltiplica la
   prima.
3. **La leva più grande in assoluto è il capitale** (la colonna da 10.000 vale dieci volte quella da 1.000), ma è una scelta di rischio
   solo del proprietario: la sessione non la propone. A 10.000 la ricerca non conta l'effetto dei nostri ordini sul prezzo
   (`risultati_capitale_finale/PER_IL_PROPRIETARIO.md`, riga 129): lì i numeri sono un po' ottimisti.

**Oggi i dati della ricerca non ci sono** (`research/data` sparito con il cambio di contenitore, ricostruzione in corso:
`docs/SESSION_STATE.md`, riga 10). Ogni leva che chiede un calcolo aspetta quei dati.

## Stato delle leve (aggiornato a ogni giro delle 08:17)
* **8 dicembre**: leva 1 in corso (correzioni C324-C326 approvate e salvate; revisione delle prove di F5 al 300% a 1.000 USDT lanciata;
  aspetta dal proprietario i 20 minuti, l'accettazione scritta del 300% e la scelta sui 28 giorni). Leva 2 **chiusa: no** (prova 183: il
  guadagno viene da un solo episodio, agosto 2026; tolto quello lo stop di oggi fa meglio). Prossima leva: la 3 (interesse sui soldi
  della garanzia).
* **11 dicembre** (la sessione era ferma il 9 e il 10): leva 1 sempre ferma sulle decisioni del proprietario (`docs/da_fare_proprietario.md`).
  **Leva 3 partita**: lette le condizioni di Binance su BFUSD. Cosa dicono (pagine lette oggi):
  - il tasso lo decide Binance ogni giorno, mai sotto zero. La pagina di Binance, letta da un motore di ricerca senza data, dice 7,66% base
    e 9,51% con il bonus a chi ha usato i future il giorno prima; al lancio era 29%. Il rendimento viene da coperture sul funding e dallo
    staking di ETH (https://www.binance.com/en/futures/bfusd; FAQ dei tassi, 18 agosto 2025);
  - vale come garanzia solo con la modalità «multi-assets», al «quasi 100%»; il numero preciso sulla pagina non si legge;
  - si compra con USDT o USDC; il rimborso può essere ritardato fino a 7 giorni; si usa solo come garanzia dei future;
  - non dicono: cosa succede al saldo USDT che va sotto zero in quella modalità, se c'è sul conto demo, i limiti per la Svizzera.
  Al 7,66% su 1.000 USDT sono **circa 75 USDT l'anno** (stima: il tasso cambia ogni giorno e segue il funding, quindi scende proprio quando
  il funding è basso). Serve solo con il conto vero acceso: il paper e il demo non pagano interessi. Prossimi passi:
  1. il proprietario legge nell'app il tasso di oggi (Future → BFUSD) e se a lui, dalla Svizzera, BFUSD è aperto;
  2. la sessione scrive come il conto vero conterebbe il saldo (BFUSD più USDT) e cosa fa con l'USDT sotto zero;
  3. revisore del percorso degli ordini;
  4. ok del proprietario.
* **12 dicembre**: **leva 3 scartata dal proprietario** («il 7% anno non è male se ho 100000 dollari da investire che non è il caso, io sto
  cercando strategie come F5 dove ho punti percentuale ogni giorno»). **Da oggi l'ordine delle proposte**: prima le leve che sono
  strategie e possono rendere decine di punti l'anno sul conto piccolo (6, 5, 8), poi i ritocchi dei costi (4, 7). Prossima proposta:
  la 6 (F5 divisa in sette parti); lo scout riempie la 5 con idee nuove, anche dai video.
* **12 dicembre, 08:17**: **leva 6 partita** (prova 188, F5 al 300% divisa in sette parti: regole `research/programma7/CENTOTTANTOTTESIMA.md`,
  strategy-researcher al lavoro); lo scout cerca idee nuove (da oggi alle 08:17 e alle 20:17). Il tetto per moneta (richiesta del
  proprietario, prova 187): no.
  **Leva 6 chiusa: no** (prova 188): in sette parti gli stop restano 2, il rischio di stop entro un anno scende dal 34% al 28%, ma il
  guadagno scende da +129% a +100% l'anno sullo sviluppo; il lunedì di F5 rende più degli altri giorni (da capire, non è una prova).
  Prossima leva: un'idea nuova (5) dallo scout, poi le voci aperte di G1 e F5 (8), poi i costi (4, 7).
* **13 dicembre, 08:17**: leva 5. Prima, nella notte e al mattino, cinque idee su come usare a fondo i dati di ogni moneta (prove
  212-216, due su richiesta del proprietario: il peso per moneta e «centinaia di combinazioni»): **tutte no**; F5 resta la migliore anche
  fra le 135 combinazioni delle sue impostazioni. Il carry di Bitcoin ed Ether (211) chiuso dal proprietario. **Partito lo scout** con una
  direzione nuova: informazioni diverse dal prezzo e dal funding (eventi programmati, flussi, liquidazioni, notizie, conti grandi di
  Hyperliquid), priorità ai rialzi. Prossima: la migliore delle sue idee; poi le voci di G1 e F5 (8), poi i costi (4, 7).
* **14 dicembre, 08:17**: leva 5 **esaurita per ora**: dal 13 dicembre 15 prove (208-222) tutte no, e lo scout del mattino non trova idee
  con un perché forte sui dati che abbiamo (`research/programma7/bozze/idee_2026-12-14_giro0817.md`); restano le misure in avanti che
  aspettano dati (prova 220 dal 1° marzo 2027, backlog P42). Il punto A19 del confronto di oggi (ordini a limite più cari del tutto a
  mercato) non è un problema: nel totale F5 ha pagato 51 USD contro 80 a mercato, G1 76 contro 158; i giorni più cari sono quelli in cui il
  prezzo scappa. **Proposta**: la leva 1, il conto vero con F5 al 300% (circa 33 USDT al mese su 1.000 per ogni mese di anticipo, stima della
  tabella); il proprietario l'aveva fermata il 13 dicembre per i dubbi, ora chiusi: si aspetta il suo via.
* **15 dicembre, 08:17**: il proprietario: «il conto vero si apre a gennaio; da qui a fine anno devi trovare altre strategie o migliorare
  quelle attuali». Leva 1 **riparte**: il codice del conto vero per gennaio (la settimana mai saltata, il prelievo, la memoria su Firebase, la
  chiave di sola lettura per GitHub, i punti Medi), poi live-path-reviewer. Le prove 223 (F5 neutra) e 224 (le compagne, con 207 A sul periodo
  chiuso) sono no: sul 2025-2026 F5 al 200% +67% l'anno, discesa −17%, nessuno stop (prova 205); al 300% +81%, −39%, uno stop (prova 223).
  Leva 5: lo scout scrive prima le prove sui dati delle iscrizioni del proprietario (Coinalyze, Etherscan).
* **16 dicembre**: il proprietario chiede perché non si sceglie di volta in volta fra le strategie in corso (G11 meglio di G1 e F5 in 4
  giorni). Prova 228: ogni lunedì quella andata meglio nelle 4, 13 o 26 settimane prima: **no** (Sharpe 1,61 / 1,86 / 1,68 contro F5 2,09 e
  le quattro a quote fisse 2,11; la migliore di prima è la migliore dopo il 27-32% delle volte, il caso 25%). Il revisore dice con lo stesso
  peso cosa regge e cosa no (decisione del proprietario).
  Dopo le 08:17: prove 229 (il selettore ogni giorno, anche sul periodo chiuso: al meglio +133,6% contro F5 +160,9%) e 230 (il gestore di 267
  strategie: al meglio Sharpe 0,99 contro 1,77) **no**; le quattro in corso a quote fisse sono più regolari di F5 sola. Leva 5 (idee nuove):
  il funding di Gate contro Binance (231, 232 ferme al primo controllo: era F5 con un altro nome; 233 a parità di Binance, Sharpe al meglio
  0,24): **famiglia chiusa**. Leva 1: le correzioni del conto vero (C360 e i Medi) dal revisore degli ordini.
  Pomeriggio: prova 185 (F5 con la folla che paga) **no** all'esame, ma B batte F5 sugli stessi lunedì (+247% contro +208%, discesa −22%
  contro −27%; sugli stessi 3 anni F5 ha probabilità 0,50 e B 0,60): revisore e periodo chiuso per decisione del proprietario. Dati nuovi
  di Bitfinex (corti a margine e prestito in dollari): prove 234, 235, 236 **no**, famiglia chiusa.
* **17 dicembre**: prove 237 e 238 (ritocchi di F5) no; 185 B sul periodo chiuso quasi uguale a F5 (misurata ogni lunedì); **239: F5 e
  G11 metà e metà passa l'esame in vigore (0,84; F5 da sola 0,78), revisione PASS tecnico**, vantaggio concentrato nel 2021, nel paper dal 15
  dicembre senza toccare il bot; 240 e 243 (4,4 milioni di combinazioni, per Sharpe e per guadagno) no: la migliore è caso (0,51 e 0,78);
  241 no. Leva del giorno (08:17): **anticipare le grandi mosse delle monete** (prova 242, idea del proprietario, in calcolo) e lo scout sugli
  eventi annunciati prima.
* **18 dicembre**: il proprietario chiede di chiudere al guadagno del giorno («G1 era quasi al 7% [...] la giornata si è chiusa al 2») e
  poi di trovare da soli le soglie giuste di stop e di presa di guadagno. **Leva 8 chiusa per le uscite dentro la giornata**: prova 257
  (+3, +5, +7%, «al picco»: tutte peggio della strategia senza regola) e prova 258 (7.028 soglie cercate, scelte sugli anni prima e provate
  sull'anno dopo: nessuna migliora davvero; F5 con stop circa 7% e presa 8,75% la sola sopra, ×5,88 contro ×5,67, discesa −36,5% contro
  −41,9%, ma peggio nel 2023). Dei giorni che toccano +5% due su tre continuano; giornate come il 17 dicembre (da +6-7% a +2% o meno) sono
  2-3 per strategia in quattro anni. Bybit: scaricatore pronto e approvato, aspetta tre righe del proprietario sulla macchina; il funding
  contro Binance come famiglia è già chiuso (prove 231-233 con Gate), i dati servono per altre idee. 08:17: lo scout cerca idee (leva 5)
  con un'informazione diversa dal guadagno del conto e con i dati di Bybit. Prova 259 (G1 e G11 con meno scambi): no, il segnale
  invecchia in un giorno. Restano due idee dello scout che aspettano i dati di Bybit (la folla dei conti di Bybit su G11 e F5; Bitcoin ed
  Ether quando i conti di Bybit vendono) e una sull'ora del ribilancio.

* **18 dicembre, sera**: confronto per il conto vero (`allocazione/CONFRONTO_GENNAIO_RISULTATI.md`): il proprietario sceglie F5 per gennaio e fa preparare la miscela F5 e G11 (codice pronto e spento, approvato). Scout delle 20:17: prove 260 e 261 (i rapporti dei conti di Binance) no. Il pozzo delle idee sui dati che abbiamo è quasi vuoto: le prossime aspettano i dati di Bybit (idee 256 e 257).
* **19 dicembre, 08:17**: con i dati di Bybit dieci prove (262-270 e la 264 sul periodo chiuso): **tutte no**; F5, G1, G11 e G1 neutra su Bybit rendono molto meno che su Binance (poche monete fino al 2022). Lo scout delle 08:17 non trova idee con un perché forte sui dati che abbiamo. **Leve 4 e 7 misurate sul demo** (`ops/results/0845`, 14-19 dicembre): commissione media 0,0241% del valore contro 0,0200% di un ordine sempre nel libro (79% già nel libro), cioè al massimo circa 6 USDT l'anno su 1.000 per gli ordini «solo nel libro» (e meno, se più ordini restano non eseguiti e vanno a mercato), circa 3 USDT l'anno per lo sconto in BNB: **non valgono un cambio del codice degli ordini adesso**. La leva più grande resta la 1 (il conto vero a gennaio).

* **20 dicembre, 08:17**: la leva più forte di oggi è **F5 con la tendenza** (prove 275, 278, 282): dal 2021 al 2024 con lo stop al minuto ×86-90 contro
  ×28 di F5; sul periodo chiuso 2025-2026 +3.414% contro +243% (circa +2.440% con lo stop al minuto, stima della revisione); i minimi di Binance non tolgono
  quasi niente già da 1.000 USDT (prova 283). Nel paper G1T e G1TM dal 20 dicembre, F5T dal 21, F5 con la tendenza e il tetto del 30% (prova 282, PASS tecnico)
  in preparazione per il paper e per il secondo conto demo (chiavi messe dal proprietario il 20 dicembre). **Proposta al proprietario**: se il secondo demo e il
  paper confermano nelle prime settimane, valutare per il conto vero di gennaio F5 con la tendenza e il tetto al posto di F5 (allocatore e revisione del conto
  vero prima, poi la sua decisione).

* **21 dicembre, 08:17**: prova 285 (F5 con la tendenza fuori dalle prime 100 monete) **no**. Le tendenze nel paper e il secondo demo hanno comprato
  stanotte (il secondo demo a 1.013 USDT alle 04:16); l'allocatore tiene F5 per il conto vero e mette F5 con la tendenza e il tetto al 50% come sola
  sfidante per il 4 gennaio (`allocazione/reports/2026-12-21.md`). **Leva del giorno** (5, un'idea della coda, la più alta per guadagno atteso): **prova 286,
  funding e tendenza in un solo punteggio** (Asness, Moskowitz e Pedersen 2013; circa 10 USDT l'anno su 1.000, stima dello scout), regole committate,
  verifica in corso; lo scout cerca idee anche per ridurre le giornate che girano da positive a −4% (domenica 20 dicembre).
  **Esito**: prova 286 **no** (F5 con il punteggio unico +675% contro +9.056% di F5 con il filtro sul 2021-2024); prova 287 (i pesi riportati a metà
  settimana, idea dello scout delle 08:17) **no** (46 giorni sotto −4,5% contro 47, guadagno ×78 contro ×84). F5 con la tendenza resta la migliore.

* **22 dicembre, 08:17**: **leva del giorno: comprare più vicino alla mezzanotte** (prova 292, idea 298). Il bot compra 9-15 minuti dopo le 00:00 perché scarica i dati dopo; dall'8 al 20
  dicembre G1 nel paper sta 1,7 punti sotto la ricerca, quasi tutti nei giorni con molti cambi; la prova 277 dice che un'ora di ritardo fa perdere molto alla tendenza (G1 con la
  tendenza ×36,2 → ×21,7 in quattro anni). Se il costo sta già nei primi minuti: 2-10 punti l'anno su F5 con la tendenza, probabilità 0,4 (stima della sessione): **circa 20-25 USDT l'anno su
  1.000**, la più alta fra quelle aperte. Insieme: prova 290 (smettere di aspettare il prezzo quando scappa, circa 3) e prova 289 (tendenza relativa, circa 10).
  **Esito: tutte e tre no.** I minuti del bot non costano niente a F5 e 0,6 punti l'anno a F5 con la tendenza (nel rumore); aspettare il prezzo un'ora resta il modo più economico; il vantaggio della
  tendenza su F5 viene dal clima del mercato, non dalla singola moneta.
  **Corretto la sera**: «viene dal clima» non vuol dire che F5 con la tendenza segue il mercato. Sul 2021-2024 (serie della prova 278) la correlazione settimanale con Bitcoin è −0,14, e il
  guadagno medio per settimana è +5,5% quando Bitcoin perde più del 5% e +0,65% quando ne guadagna più del 5% (F5: +4,4% e +1,3%). Vuol dire solo che la tendenza va misurata sul prezzo della
  moneta com'è: togliendo il movimento del mercato il filtro smette di funzionare.

## La tabella, in ordine di guadagno atteso

| # | Leva | Se riesce, l'anno (1.000 / 10.000) | Probabilità | Atteso l'anno (1.000 / 10.000) | Già provata? | Cosa serve | Tempo |
|---|---|---|---|---|---|---|---|
| 1 | **Accendere il conto vero (F5 al 300%) il prima possibile** | 795 / 7.950 | 0,67 | **532 / 5.320**; ogni mese di attesa ne costa **33 / 335** | sì: prove 174 e capitale finale; revisione del 27 novembre | proprietario (20 minuti + 3 scelte + «accendi»), correzioni del codice, revisioni | sessione 3-5 giorni (stima) + i dati; 11 gennaio 2027 se si aspettano i 28 giorni |
| 2 | **Lo stop del conto guardato a fine settimana** (non dentro la settimana) per F5 al 300% | 85 / 850 | 0,25 (stima) | **21 / 213** | **sì: prova 183, no** (il guadagno viene da un solo episodio; lo stop resta com'è) | regole scritte prima, prova, revisore, codice degli ordini, ok del proprietario | 2-3 giorni dopo i dati, poi revisione |
| 3 | ~~**Un interesse sui soldi della garanzia**~~ **scartata dal proprietario il 12 dicembre** (una moneta stabile di Binance che rende e vale come garanzia) | 30-50 / 300-500 (stima) | 0,35 (stima) | **14 / 140** | no (`--cerca BFUSD`: 0) | leggere le condizioni di Binance, codice + revisione, il proprietario cambia la modalità del conto | 2-4 giorni |
| 4 | **Ordini «solo nel libro»** (mai eseguiti subito a commissione piena) | fino a 12 / 117 | 0,4 (stima) | **5 / 47** | solo la stima massima, su G1 (backlog P33) | codice + revisione + riavvio con l'ok; misura sul demo | 1 giorno + 2 settimane di misura |
| 5 | **Un'idea nuova della coda** (ognuna) | 100-200 / 1.000-2.000 (stima) | 0,03 | **3-6 / 30-60** | — | il flusso di sempre | giorni, dopo i dati |
| 6 | **F5 divisa in sette parti**, ognuna ribilanciata in un giorno diverso | 40 / 400 (stima) | 0,10 (stima) | **4 / 40** | **sì: prova 188, no** | regole scritte prima e prova | 1-2 giorni dopo i dati |
| 7 | **Commissioni pagate in BNB** (sconto del 10%) | 3 / 33 | 0,8 | **3 / 26** | no | il proprietario accende lo sconto e compra poco BNB; codice che conti le commissioni in BNB + revisione | 1 giorno |
| 8 | **Le voci aperte di G1 e F5** (notizie del mattino; uscita in giornata per F5) | 40-75 / 400-750 (stima) | 0,02-0,05 | **1-2 / 10-20** | in parte: prova 179 (no) | misura in corso; una prova | settimane |
| 9 | **G1 e F5 insieme** sullo stesso conto | circa 0 | — | **circa 0** | sì: prova 168 + calcolo mio | — | — |
| 10 | **Livelli di commissione più bassi** (VIP di Binance) | 0 | 0 | **0** | — | un volume 170 volte più alto | — |

**Idee del 19 dicembre (20:17), tutte sul filtro di tendenza di G1 e F5** (stime mie, atteso l'anno su 1.000 USDT; regole in `research/programma7/bozze/`, `idee_2026-12-19_giro2017.md`): MV filtro con cinque finestre fisse **circa 25** (la prima da provare: la finestra dei 20 giorni è la più alta dell'intorno); MF F5 con il filtro riguardato ogni giorno **circa 22**; DS punteggio unico funding e tendenza **circa 10**; RT tendenza contro Bitcoin e contro il mercato **circa 10**; CB prezzo contro il costo medio dei compratori **circa 4**. Il periodo chiuso del filtro è già stato aperto una volta: una nuova apertura la decide il proprietario.

Già chiuse o già decise (non sono leve): la leva al 400% e la leva che cambia nel tempo (prove 174 e 178: più stop, nessun guadagno
sicuro), G1 su Hyperliquid (172: no), il funding coperto senza rischio di prezzo (97 e 161: +3-6% l'anno, meno di F5), le correzioni
delle perdite (179: no), la volatilità a bersaglio (173: no), il tetto per moneta (61 e 152: no).

---

## 1. Il tempo: accendere il conto vero prima

**Cos'è.** Il conto vero è pronto nel codice (spento) e farà F5 al 300% con tutto il saldo dei future (decisione del 7 dicembre,
«Conto vero 300 F5»: `docs/decisioni_del_proprietario.md`, righe 272-287). Ogni settimana spenta è guadagno atteso che non torna.

**Quanto vale.**
* Se riesce (F5 in avanti come dal 2022): +79,5% l'anno → **795 USDT l'anno su 1.000**, circa **50 USDT al mese** (calcolo mio, regola 1).
* Probabilità: **0,67**, la «probabilità che non sia fortuna» di F5 al 300% (`research/programma7/RISULTATI_CENTOSETTANTAQUATTRESIMA.md`,
  riga 31). Il 300% è una variante di F5, quindi lo sconto per le prove si conta con le prove di oggi (decisione del 23 novembre).
* Atteso: **532 USDT l'anno su 1.000 (5.320 su 10.000)**; **ogni mese di attesa costa circa 33 USDT attesi su 1.000 (335 su 10.000)**,
  circa 7,6 a settimana.
* Se va male: lo stop a −35% dal massimo chiude tutto, circa −350 USDT su 1.000; nel caso peggiore di un'ora veloce la discesa può
  arrivare oltre (−69% come limite alto al 300%: stessa fonte, riga 29). Atteso con la perdita: 0,67 × 795 − 0,33 × 350 ≈ **417 USDT
  l'anno** (stima).
* Accanto, in avanti: il paper di F5 dal 26 ottobre al 5 dicembre +19,41% contro +17,41% della ricerca a 200%
  (`risultati_capitale_finale/PER_IL_PROPRIETARIO.md`, riga 99). Cinque settimane: dice che finora regge, non che reggerà.
* Al 200% sarebbe +55,1% l'anno (calcolo mio, stesso periodo), probabilità 0,78 (riga 31), atteso **430 USDT l'anno su 1.000**: meno
  guadagno atteso, molto meno rischio (0 stop sul passato, discesa −26,7%). Il proprietario ha già scelto il 300%.

**Cosa lo blocca davvero oggi.**
* **Il proprietario** (`docs/da_fare_proprietario.md`, righe 7-34; circa 20 minuti): l'identificativo di Firebase e le regole da
  incollare; la chiave di Binance senza prelievi e legata all'indirizzo della macchina; le impostazioni del conto dei future; i soldi
  nel portafoglio dei future; «approva questa versione» in dashboard; «accendi il conto vero». Più tre scelte (capitale minimo 500,
  versamenti in proporzione, che fare se Binance rifiuta una chiusura) e, per il 300%, **l'accettazione per iscritto** di ciò che
  sfora le regole scritte: probabilità 0,67 contro 0,80, discesa −40% contro −32%, stop 3 volte contro 2 (`allocazione/reports/2026-12-07.md`,
  righe 6-12 e 21-22).
* **La sessione** (`docs/backlog.md`, voce P36 dalla riga 874; controllato l'8 dicembre dalla sessione principale: il prelievo che
  spostava lo stop, C287, è già chiuso dal terzo giro della revisione): gli ordini rifiutati per margine (C324-C327, corretti l'8
  dicembre, in revisione), il minimo che guarda il capitale della fase (C311) e le letture dei redditi (C312), Medi; la prova della
  chiusura «solo riduzione» sul demo; la revisione delle prove di F5 a 1.000 USDT e 300% (a 1.000 e 200% c'è già un PASS tecnico:
  `audits/reports/2026-11-27-F5_CONTO_VERO.md`, riga 33); una revisione del percorso degli ordini alla fine.
* **I dati della ricerca** da ricostruire: senza, né il confronto settimanale né la revisione delle prove possono rifare i conti.
* **L'attesa di 28 giorni**: il confronto di F5 al 300% con la ricerca non prima dell'11 gennaio 2027 (allocatore, riga 23). È una
  proposta dell'allocatore, non una decisione del proprietario: costa circa 33 USDT attesi su 1.000 per mese. Attenzione: F5 non è mai
  passata da un conto con ordini veri; il confronto di 28 giorni guarda il paper, non gli ordini veri.

**Quanto tempo.** Lavoro della sessione 3-5 giorni (stima), più la ricostruzione dei dati; poi i 20 minuti del proprietario.

## 2. I costi: quanto si paga e quanto si può risparmiare

**Quanto pagano oggi sul passato** (spese = commissioni e scarto di prezzo; funding + = incassato):

| | Spese l'anno | Funding l'anno | Su 1.000 USDT | Fonte |
|---|---|---|---|---|
| F5 al 300% | 5,1 punti | +36,6 punti | spese 51, funding +366 | `RISULTATI_CENTOSETTANTAQUATTRESIMA.md`, riga 32 |
| F5 al 200% | 3,3 punti | +24,7 punti | 33 e +247 | stessa riga |
| G1 al 300% | 9,7 punti | +42,1 punti | 97 e +421 | `RISULTATI_NOVANTASEIESIMA.md`, righe 56-57 |
| G1 al 200% | 6,4 punti | +28,1 punti | 64 e +281 | stesse righe |

**Le prove li contano già, e non in modo ottimista.** Il modello della ricerca paga 0,02% se il prezzo passa il limite entro l'ora,
altrimenti la commissione piena più lo scarto più il movimento contro (`research/programma6/cinquantaseiesima.py`, righe 28-34): in
media **0,049% per unità scambiata** su F5 (a mercato sarebbe 0,070%: `research/programma6/RISULTATI_CINQUANTASEIESIMA.md`, riga 6).
Il demo paga davvero **0,0287%** di commissione (63% del valore a commissione bassa, 37% piena: `gate2/reports/2026-12-07-G1.md`,
riga 50); sul conto vero la commissione piena è 0,05% invece dello 0,04% del demo, quindi circa 0,031% (stima). Lo scarto di prezzo
del demo non è misurato (stessa fonte, domanda A14).

**Gli ordini limite sono già usati**: il demo (e il conto vero, stesso codice) manda ogni variazione come ordine limite al prezzo mark,
valido un'ora (`bot/portafoglio/demo_binance.py`, righe 15 e 108); il 94,9% viene eseguito (`gate2/reports/2026-12-07-G1.md`, riga 51).
Il risparmio dei limiti rispetto al tutto a mercato, circa 1,7 punti l'anno su F5 al 200% (esame della prova 56: 3,43% contro 4,90%),
è già preso.

**Leva 4, gli ordini «solo nel libro».** L'ordine limite al prezzo mark oggi può eseguirsi subito e pagare la commissione piena
(37% del valore sul demo). F5 al 300% scambia circa 106 volte il conto l'anno (stima: 3,43% di spese a limite / 0,049% per unità × 1,5);
se quel 37% passasse da 0,05% a 0,02%: **al massimo 1,2 punti l'anno, 12 USDT su 1.000**. È un massimo: un ordine che resta nel libro e
non viene preso si fa dopo a un prezzo peggiore. La stima fatta su G1 dice lo stesso (al massimo 0,9 punti l'anno:
`research/programma7/MIGLIORARE_G1.md`, righe 416-423; backlog P33, riga 788). Probabilità 0,4 (stima). Tocca il percorso degli ordini.

**Leva 7, commissioni in BNB.** Lo sconto è il 10% (`docs/backlog.md`, riga 500). Le commissioni di F5 al 300% sono circa 3,3 punti
l'anno (stima: 106 × 0,031%) → **0,33 punti, 3 USDT su 1.000, 33 su 10.000**. Oggi il piano lo vieta, perché il bot non conterebbe le
commissioni pagate in BNB e lo stop vedrebbe un conto più ricco del vero (`docs/conto_vero.md`, riga 56; `reviews/reports/2026-11-28-conto-vero-G1.md`,
righe 159-164). In più si tiene un po' di BNB, che sale e scende. Vale poco.

**Leva 10, livelli di commissione più bassi.** F5 al 300% scambia circa 8.800 USDT al mese su 1.000 e 88.000 su 10.000 (stima). Il primo
livello sconto di Binance chiede circa 15 milioni di USDT nei future in 30 giorni (stima mia dalla tabella pubblica di Binance, non letta
oggi): irraggiungibile. Zero.

## 3. L'uso del capitale

**Leva 9, G1 e F5 insieme.** Già misurato: prova 168 (le quattro strategie insieme: stesso rendimento di G1, Sharpe 2,11 contro 1,97,
discesa −25,7% contro −28,8%; correlazione G1-F5 0,80). Calcolo mio a 300% (metà e metà riportate ogni lunedì, senza stop, a fine
settimana): dal 2022 **+85,6% l'anno contro +88,3% di F5 da sola**, Sharpe 2,14 contro 2,08, discesa **−38,7% contro −38,5%**. Le
discese vengono dal mercato che muove i due panieri insieme (`research/programma7/misure_g1/PERDITE_G1_F5.md`, righe 205-208): mescolare
non le taglia. In più su 1.000 USDT ognuna avrebbe 500 e più ordini sotto il minimo di Binance. Guadagno atteso circa zero.

**Leva 3, i soldi della garanzia.** Al 300% F5 usa circa il 60% del conto come garanzia (prova 174), il resto fa da cuscino per le
settimane cattive (la peggiore −27,4%: riga 37). Sul portafoglio dei future gli USDT non rendono niente. Binance ha una moneta stabile
che paga un interesse e vale come garanzia nei future (BFUSD, con la modalità «multi-assets»): se rendesse il 3-5% l'anno (stima mia, da
verificare sulla pagina di Binance, non letta oggi), sarebbero **30-50 USDT l'anno su 1.000**, quasi senza toccare la strategia. Contro:
il piano oggi vuole solo USDT (`docs/da_fare_proprietario.md`, riga 15), il codice legge solo la riga USDT (revisione del 28 novembre,
righe 159-164), è un prodotto di Binance (rischio che perda il cambio proprio in un crollo). Probabilità 0,35 (stima: che esista alle
condizioni dette e che proprietario e revisore lo accettino). **Togliere soldi dal portafoglio dei future per metterli a interesse
altrove no**: il cuscino serve.

**La leva vera e propria** (200%, 300%, 400%, la leva che cambia) è già provata e decisa: 300% (prove 158, 174, 178; decisione del 7
dicembre). Il passato dice che dal 200% al 300% il guadagno se riesce sale di 24 punti l'anno, quello atteso di circa 100 USDT l'anno su
1.000 (532 contro 430), con stop e discese più grandi.

## 4. Lo stop del conto vero (leva 2)

**Cos'è.** Oggi lo stop chiude tutto quando il conto scende del 35% dal massimo, guardato **dentro la settimana**, e resta fuori fino
al primo lunedì almeno 3 giorni dopo. Al 300% sul passato è scattato 3 volte (8 febbraio 2021, 8 gennaio 2024, 3 agosto 2026), ogni
volta su un minimo dentro la settimana a cui è seguito un rimbalzo.

**Quanto vale.** Calcolo mio sulle settimane già calcolate (script in fondo): dal 2022 F5 al 300% fa **+79,5% l'anno con lo stop di
oggi, +88,0% con lo stesso stop guardato solo a fine settimana** (scatta 1 volta, il 18 marzo 2024), +88,3% senza stop; la discesa a
fine settimana è −38,5% invece di −40,5%. Sono **8,5 punti l'anno, 85 USDT su 1.000**. Lo conferma la sensibilità della prova 174: il
composto dipende molto dalla regola di ripartenza (riga 40). Per G1 al 300% non cambia niente (+80,1% contro +80,6%). Al 200% F5 non ha
mai toccato lo stop: vale solo per il 300%.

**Perché la probabilità è bassa (0,25, stima).** Il guadagno viene da 3 episodi; senza lo stop dentro la settimana un crollo veloce non
si ferma (caso peggiore di un'ora −69% come limite alto, garanzia oltre il 100% per 9 ore al 300%: righe 29 e 35). È un limite di
sicurezza: lo decide il proprietario. Prima una prova con le regole scritte prima (candele a 1 ora, uscite forzate trattate come
liquidazione), poi il revisore.

## 5. I miglioramenti di G1 e F5 ancora aperti (leva 8)

* Il piano di G1 (`research/programma7/MIGLIORARE_G1.md`, righe 17-72; voce 14 alla riga 61) è quasi tutto fatto. Restano: la **lettura delle notizie delle
  monete vendute ogni mattina** (voce 14, misura in corso: se funzionasse e togliesse metà delle perdite da una moneta venduta che corre
  da sola, l'8-10% delle perdite, sarebbero circa 4 punti l'anno al 300%, stima; probabilità 0,05) e **G11 contro G1** in avanti (riguarda
  il demo, non il conto vero).
* Dalle perdite (`PERDITE_G1_F5.md`, righe 274-277): **l'uscita in giornata per F5** quando una moneta venduta sale del 15% in un giorno.
  La stessa uscita su G1 e quella settimanale su F5 sono già state bocciate (prova 179: nessuna correzione migliora, le perdite si
  spostano); probabilità 0,02-0,03 (stima).
* Il tetto alla concentrazione (prova 152, V1) toglie rischio ma non porta guadagno: è una scelta di rischio del proprietario.

## 6. Le idee ancora in coda (leva 5)

Base: su 181 prove guadagnano solo G1, F5 e le loro varianti (`python3 -m research.src.registro --riepilogo`): un'idea nuova riesce
circa 3 volte su 100. Se riuscisse, una seconda strategia poco legata a F5 farebbe guadagnare 10-20 punti in più l'anno a parità di
rischio (stima): 100-200 USDT su 1.000, atteso **3-6 USDT l'anno ciascuna**.

| Idea | Stato | Probabilità (stima) | Note |
|---|---|---|---|
| 178 → prova 182: la combinazione di indicatori migliore di ogni moneta, scelta ogni mese | regole scritte, ferma per i dati | 0,02 | gli indicatori hanno già perso nelle prove 1, 3, 36, 46, 149 (0 su 60), 171 |
| 175: la folla di Polymarket sui mercati settimanali | aperta | 0,02 | storia solo da luglio 2025 |
| 168 → prova 170: il prezzo sulla catena contro il perpetuo | in raccolta (servono 250 giorni, il servizio gratuito ne dà 180) | 0,10 (detta dallo scout) | si fa quando i dati raccolti bastano |
| 133: le liquidazioni vere per moneta (Coinalyze) | aspetta una chiave gratuita del proprietario | 0,03 | la prova 112 sulla stima non aveva segnale |
| 28: il canale Telegram del proprietario | aspetta i messaggi dal proprietario | 0,03 | si verifica sui prezzi veri |
| 29, 37, 41, 71, 92, 143, 146, 149, 150, 154 | in attesa di dati, date o del proprietario | 0,02-0,05 | ognuna con il suo perché nel registro |
| 45, 116, 126, 129, 132, 135, 151, 152, 158 | misure in avanti partite | — | si guardano quando hanno abbastanza dati |

Attenzione: `--riepilogo` conta 9 idee «aperte», ma 6 hanno già la prova fatta con esito «no» (170, 171, 173, 174, 176, 177 → prove 171,
172, 176, 177, 180, 181): il conteggio del riepilogo non legge il formato «→ prova N: no». Aperte davvero: 175, 168 (in raccolta) e 178
(prova 182, ferma per i dati).

## 7. Cose da trader esperto mai provate

Controllate con `python3 -m research.src.registro --cerca` prima di scriverle (0 risultati per «solo nel libro», «BNB per le
commissioni», «BFUSD», «sfalsat», «tranche» fuori dalle monete nuove, «chiusura del lunedì»):
* lo stop guardato a fine settimana (leva 2);
* l'interesse sulla garanzia (leva 3);
* gli ordini «solo nel libro» (leva 4);
* **F5 in sette parti** (leva 6): un settimo del conto ribilanciato ogni giorno della settimana, come fanno i fondi per non dipendere dal
  giorno scelto. Il rendimento medio non cambia (stessa strategia); serve solo se toglie qualche stop al 300%. Ma le discese vengono dal
  mercato che si muove per giorni (sezione 3), quindi probabilità bassa (0,10, stima);
* le commissioni in BNB (leva 7).

## Dubbi per la sessione principale

1. **La probabilità di F5 al 200% secondo la regola del 23 novembre.** L'allocatore scrive 0,78 per F5 al 200% con lo stop, contando le
   prove di oggi. La regola del 23 novembre dice che una strategia si giudica una volta sola, con le prove fatte fino a quando è stata
   scelta: per F5 la revisione del 27 novembre dà **0,96 (0,89-0,96 a 1.000 USDT)** contando fino alla prova 24
   (`audits/reports/2026-11-27-F5_CONTO_VERO.md`, righe 196-198). Se vale, F5 al 200% passa l'esame; il 300% resta 0,67 perché è una
   variante. Va chiarito (anche se il metodo del 27 novembre cambia quel numero).
2. Il «se riesce» usa il passato senza sconto per il futuro; la regola 1 dice come leggerlo.
3. Le stime mie (leve 2, 3, 6, 8 e le probabilità segnate «stima») sono ordini di grandezza, non prove.
4. L'interesse sulla garanzia e il primo livello di commissione di Binance vanno verificati sulle pagine di Binance: non le ho lette.

## Appendice: lo script dei numeri miei

Legge solo i risultati già calcolati (`research/programma7/risultati_capitale_finale/`), non `research/data/`.

```python
import pandas as pd
D = "research/programma7/risultati_capitale_finale/"
def s(n):  # rendimenti netti settimanali, indice = giorni dal 1970
    x = pd.read_csv(D + f"settimane_{n}.csv.gz", index_col=0)["netto"]; x.index = pd.to_datetime(x.index, unit="D"); return x
def annuo(eq, inizio):  # annuo composto da `inizio` alla fine
    q, prima = eq[eq.index >= inizio], eq[eq.index < inizio]
    return (q.iloc[-1] / (prima.iloc[-1] if len(prima) else 1.0)) ** (52.18 / len(q)) - 1
def stop_fine_settimana(x, soglia=-0.35):  # stop guardato solo a fine settimana, fuori una settimana, massimo rifatto
    e, picco, fuori, eq = 1.0, 1.0, 0, []
    for r in x:
        if fuori: fuori -= 1
        else:
            e *= 1 + r; picco = max(picco, e)
            if e / picco - 1 < soglia: fuori, picco = 1, e
        eq.append(e)
    return pd.Series(eq, index=x.index)
F5c, F5s, G1s = s("F5_A_con_stop"), s("F5_A_senza_stop"), s("G1_A_senza_stop")
print(annuo((1 + F5c).cumprod(), "2022-01-03"))            # 0,795: F5 300% con lo stop di oggi
print(annuo(stop_fine_settimana(F5s), "2022-01-03"))        # 0,880: stop a fine settimana
print(annuo((1 + F5s).cumprod(), "2022-01-03"))             # 0,883: senza stop
mix = (1 + 0.5 * G1s + 0.5 * F5s).cumprod()
print(annuo(mix, "2022-01-03"), (mix / mix.cummax() - 1).min())  # 0,856 e -0,387: G1 e F5 metà e metà
print(s("G1_A_senza_stop").corr(F5s))                       # 0,795
```
Al 200% (`F5_F5_con_stop`): +55,1% l'anno dal 2022. Mese = (1 + annuo)^(1/12) − 1.

## Idee nuove del 20 dicembre 2026 (08:17, scout; bozze in `research/programma7/bozze/idee_2026-12-20_giro0817.md`)
Stime mie (USDT l'anno su 1.000 = guadagno se riesce × probabilità), in ordine: **284 MX** miscela di F5, G1 e G11 con la tendenza (circa 8; toglie la dipendenza dalle 5 settimane, nessun motore nuovo); **285 PA** funding × interesse aperto su volume, indipendente dalla tendenza (circa 6; 3 anni di dato); **286 SQ** filtro di tendenza separato sul lato venduto e comprato (circa 5); **287 VC** tendenza confermata dal volume (circa 5); **288 SD** divario del funding come interruttore (circa 4). Da provare per prima: 284.

## Idee nuove del 20 dicembre 2026 (20:17, scout; rapporto `research/scout/idee_2026-12-20_giro2017.md`)
* **F5 con la tendenza fuori dalle prime 100 monete** (idea 289 → prova 285, **no**: sulle 101-200 perde, sulle prime 150 resta sotto F5T delle prime 100): su universo allargato o come compagna su monete diverse, circa 8 USDT l'anno su 1.000 (probabilità 0,25 × circa 30 se riesce; stima dello scout). Rischio: spese e scarto più alti nelle monete piccole (prova di stress con lo scarto triplo nelle regole).

## Idee nuove del 21 dicembre 2026 (08:17, scout; rapporto `research/scout/idee_2026-12-21_giro0817.md`)
Stime dello scout (USDT l'anno su 1.000): **RW** i pesi di F5 con la tendenza riportati agli obiettivi a metà settimana, circa 5 (0,3 × circa 17; prova 287); **YG** nel lato venduto solo monete con abbastanza giorni di vita, circa 4 (0,2 × circa 20; verso incerto); **WK** metà esposizione nel fine settimana, circa 2; **ST** F5 con la tendenza a due scaglioni, circa 2.

## Idee nuove del 21 dicembre 2026 (20:17, scout; rapporto `research/scout/idee_2026-12-21_giro2017.md`)
Stime dello scout (USDT l'anno su 1.000): **BD** F5 con la tendenza e la copertura del contratto sulla dominanza del Bitcoin, circa 4 (0,3 × circa 13; riduce i giorni brutti più che alzare il rendimento; prova 288: **no**, nei giorni brutti di F5 la dominanza scende anche lei, la gamba non copre); **YG** (dalle 08:17) circa 4; **BT** la tendenza della dominanza come filtro dei lati, circa 2.

## Idee nuove del 22 dicembre 2026 (08:17, scout e sessione; rapporto `research/scout/idee_2026-12-22_giro0817.md`)
Stime (USDT l'anno su 1.000): **MI** i minuti fra la mezzanotte e l'acquisto, circa 20-25 (prova 292: **no**, i minuti non costano); **FT** F5 sui perpetui su azioni, fondi e materie prime, circa 30 (0,15-0,20 × 200; prova 291, solo in avanti dal 28 dicembre, i dati ci sono solo dal 2026); **RT** tendenza relativa, circa 10 (prova 289: **no**); **SC** smettere di aspettare il prezzo, circa 3 (prova 290: **no**); **CR** i tagli della garanzia, circa 4; **EC** la catena e i suoi gettoni e **UW** gli avvisi di Upbit, circa 3.

## Idea nuova del 22 dicembre 2026 (20:17, scout; rapporto `research/scout/idee_2026-12-22_giro2017.md`)
**IL** spostare i soldi fra il lato comprato e quello venduto di F5 con il clima del mercato, a esposizione fissa: circa 15 USDT l'anno su 1.000 (0,12 × 100-200; prova 293: **no**, la migliore guadagna di più ma con il doppio dei giorni brutti).

## Idee nuove del 23 dicembre 2026 (08:17, scout; rapporto `research/scout/idee_2026-12-23_giro0817.md`)
Stime dello scout (USDT l'anno su 1.000), tutte per le settimane di forte rialzo: **GF** comprare nella giornata di forte rialzo, circa 10 (0,12 × 80; prova 295: **no**, l'effetto c'è ma è piccolo: +0,5-0,6% a evento, una trentina di eventi l'anno); **CF** fuori dalle vendite di F5 le monete con la febbre coreana, circa 5; **ZW** la spinta di ampiezza di Zweig, circa 3 (pochi casi). Dalla coda è partita anche **PA**, la pressione degli affollati, circa 6 (0,06 × 100; prova 294: **no**, non aggiunge niente al funding).

## Idee nuove del 23 dicembre 2026 (20:17, scout; rapporto `research/scout/idee_2026-12-23_giro2017.md`)
Stime dello scout (USDT l'anno su 1.000): **SQ** comprare la moneta che sale forte contro chi è venduto e sta pagando, circa 15 (0,10 × 150; prova 298: **no**, contro il Bitcoin il guadagno sparisce); lo specchio della prova 112 (rialzo in un'ora con posizioni chiuse), circa 5 (0,07 × 70; prova 299: **no**, dopo la salita il prezzo non va da nessuna parte).

## Idee nuove del 24 dicembre 2026 (08:17, scout; rapporto `research/scout/idee_2026-12-24_giro0817.md`)
Stime dello scout (USDT l'anno su 1.000): **FP** il flusso degli ordini a pronti fra le monete, chi compra davvero e senza leva, circa **35** (0,12 × 300; prova 300: **no**, chi compra a pronti non sa più degli altri); **F5 che non vende le monete molto comprate a pronti**, non si fa (la 300 non regge); la febbre coreana, circa 5 (il dato c'è); le visite a Wikipedia per Bitcoin ed Ether, circa 3.

## Idee nuove del 24 dicembre 2026 (20:17, scout; rapporto `research/scout/idee_2026-12-24_giro2017.md`)
Stime dello scout (USDT l'anno su 1.000), tutte basse: l'intervallo del funding accorciato da Binance, circa 6 (**già provata**: è la prova 26, E4 gira negli Eventi); opzioni d'acquisto sul Bitcoin in tendenza, circa 5; il ribilanciamento di fine mese fra Bitcoin e azioni, circa 2; il Bitcoin prima delle feste, circa 2. **Nessuna prova oggi**: restano in coda (idee 313-316). Proposta dello scout, condivisa: fino al 4 gennaio il tempo rende di più sulla scelta e sull'esecuzione di F5 per il conto vero.
**25 dicembre, mattina**: dalla coda parte **CF**, fuori dalle vendite di F5 le monete con la febbre coreana, circa 5 (0,08 × 60; prova 301: **inconcludente**, solo 63 casi in quattro anni).
**25 dicembre, 08:17**: lo scout non trova idee sopra circa 8 USDT l'anno su 1.000 (317 e 318 in coda), nessuna prova. **Leva del giorno: la 1, il conto vero pronto per il 4 gennaio**: **codice pronto**, tre revisioni approvate in giornata; ora mancano solo i passi del proprietario (`docs/da_fare_proprietario.md`).
**25 dicembre, 20:17**: lo scout parte dal dubbio del proprietario sui rialzi; nessuna idea sopra circa 4 USDT l'anno su 1.000. 319 (F5 senza le monete con una notizia grave) ha troppo pochi casi sul passato; 320, la stessa cosa **in avanti e a tavolino**, parte lunedì 28 dicembre.
**26 dicembre, mattina**: prova 302, il filtro della tendenza di F5 solo sulle monete comprate: **passa esame e revisione**, meglio di F5 (+11.060% contro +2.819% nel 2021-2024, Sharpe 2,50 contro 2,14) e pari alla tendenza sui due lati, con un sesto di scambi in meno. Sul lato venduto il filtro vale quanto il caso. A tavolino dal 28 dicembre.
**26 dicembre, 08:17**: lo scout trova quasi vuoto il pozzo del lato venduto di F5 (321, 322, 323: circa 3, 2 e 2 USDT l'anno su 1.000). **Leva del giorno**: si prova lo stesso, **prova 303**, un lato venduto fatto di monete grandi o per metà di Bitcoin, contro il dubbio sui rialzi.
**26 dicembre, esito della leva del giorno**: prova 303 **no**: vendute solo grandi +1.614%, metà Bitcoin +1.307%, contro +2.819% di F5 nel 2021-2024.
**26 dicembre, 20:17**: lo scout cerca una compagna di F5 per i rialzi; nessuna idea con un perché forte e nuovo. Si prova la migliore, **prova 304**: comprare i crolli di tutto il mercato mentre il Bitcoin è in rialzo (circa 5 USDT l'anno su 1.000, 78 casi in quattro anni).
**26 dicembre, sera, esito**: prova 304 **no** come compagna di F5 (Sharpe della miscela 2,15 contro 2,20 di F5 + 20% Bitcoin), ma il rimbalzo è vero: +1,52% netto a evento sulle 20 più scambiate, 77 eventi.
**27 dicembre, 08:17**: **leva del giorno, prova 305**: ordini d'acquisto già pronti molto sotto il prezzo su 100 monete, per comprare da chi viene chiuso a forza. Stima dello scout 18 USDT l'anno su 1.000, abbassata a circa 9 (0,06 × 150): il programma 5 aveva già provato la rete a operazione (I-016, J-010: quasi sempre positiva, mai abbastanza; male nel secondo semestre 2025). In coda 327 (circa 6) e 328 (circa 5).
**27 dicembre, esito della leva del giorno**: prova 305, **PASS tecnico** per due varianti: ordini d'acquisto 8 scarti sotto il prezzo e uscita dopo 4 ore, da sola +677-748% in quattro anni (Sharpe da sola oltre la soglia, probabilità 0,92-0,95), e 5 scarti con uscita dopo 24 ore accanto a F5 all'80/20 (Sharpe 2,43 contro 2,04). In ombra dal 28 dicembre; il passo dopo sono ordini veri sul demo (backlog P66).
**27 dicembre, 20:17**: lo scout non trova idee sopra circa 10 USDT l'anno su 1.000. Si prova la migliore, **prova 306**, perché guarda ai rialzi improvvisi: ordini d'acquisto che scattano durante l'impennata (circa 10 = 0,07 × 150). In coda 330 (circa 3) e 331 (circa 2); 327 abbassata a circa 2.
**27 dicembre, sera, esito**: prova 306 **no**: entrare durante l'impennata perde (−0,3%, −0,6% e zero a operazione), peggio di un'ora a caso.
**28 dicembre, 08:17**: lo scout non trova idee sopra circa 8 USDT l'anno su 1.000. **Leva del giorno, prova 307**: seguire il Bitcoin nell'ultima ora della borsa americana, quando i fondi a leva devono comprare o vendere per forza (circa 8 = 0,05 × 160). In coda 333 (vendere dopo un fatto brutto, circa 6: manca un archivio pulito) e 334 (circa 2).
**28 dicembre, esito della leva del giorno**: prova 307 **no**: il Bitcoin segue davvero la giornata nell'ultima ora americana (+0,09% lordo), ma le spese sono 0,12%.
**28 dicembre, 20:17**: lo scout ha riguardato gli effetti veri al lordo ma caduti sulle spese (67, 102, 191, 307): con ordini in attesa non si recuperano, gli ordini mancati costano più di quello che si risparmia. Si prova la migliore idea nuova, **prova 308**: vendere con un ordine già pronto sulle fiammate delle monete appena quotate (circa 10 = 0,10 × 100). In coda 336 (circa 1).
**28 dicembre, sera, esito**: prova 308 **no**: vendere le fiammate delle monete appena quotate finisce in pari (+0,06% e −0,12% a operazione): tante piccole vincite, poche perdite grandi.
**29 dicembre, 08:17** (primo giro con la regola di pietra: chi cerca idee non vede i risultati delle altre): **leva del giorno, prova 309**, i compagni di notizia (circa 20 = 0,10 × 200, stima dello scout). In coda 338 (circa 12) e 339 (circa 6).
**29 dicembre, esito della leva del giorno**: prova 309 **no**: vendere le monete citate insieme a quella appena salita perde il 7% l'anno (2021 −65%).
**29 dicembre, 20:17**: nessuna idea forte; si prova la **310**, la rottura dell'escursione di ieri in giornata, perché guadagna nei rialzi (circa 15 = 0,05 × 300). In coda 341 (circa 8) e 342 (circa 5).
**29 dicembre, esito della 310: no.** Comprare in giornata la rottura dell'escursione di ieri: da −3% a +22% in quattro anni, con il 2022 fra −25% e −47%.
**29 dicembre, 21:45, ordini in attesa** (richiesta del proprietario «cercane altre così»; stime dello scout, guadagno × probabilità su 1.000 USDT l'anno): 343 il contratto che si stacca dal prezzo a pronti (circa 40, prova 311), 344 dove scattano le liquidazioni (circa 22, prova 312), 345 la moneta che si stacca dalle simili (circa 15), 346 monete appena quotate (circa 12), 347 leva massima abbassata (circa 8), 348 e 349 (4 e 3).
**29 dicembre, esito della 312: no.** L'ordine in attesa dove scattano le liquidazioni: +7% e +9% l'anno sul 2022-2024, troppo irregolare, e la leva nuova non aggiunge niente rispetto a un ordine lontano qualunque.
**29 dicembre, esito della 311: no.** L'ordine agganciato al prezzo a pronti perde in tutti e quattro gli anni: quando il contratto si stacca è il prezzo a pronti a seguirlo, non il contrario.
**30 dicembre, 02:00, ordini in attesa, seguito**: prove **313** (monete quotate da 3 a 30 giorni) e **314** (la moneta che si stacca da sola dalle simili). Stima dello scout, non misurata: 5-20% l'anno con riuscita 1 su 5, e 5-25% con riuscita 1 su 7.
**30 dicembre, esito della 313: no.** Ordini molto bassi sulle monete appena quotate: +14% e +26% in quattro anni, troppo irregolari, e non meglio che sulle monete vecchie.
**30 dicembre, la 314 passa il primo esame** (variante B: ordine 10% sotto dove la moneta dovrebbe stare seguendo le altre): +53% in quattro anni, ogni anno positivo, discesa 7%. In revisione; il 2025-2026 si apre solo dopo.
**30 dicembre, esito finale della 314: no.** Sul 2025-2026 mai visto: −0,6% in due anni (−5,8% e +5,5%). In un giorno solo, il 10 ottobre 2025, ha perso l'11%: si sono riempiti 80 ordini insieme.
**30 dicembre, 06:55, ordini in attesa, seguito**: prova **315** (nell'ora prima o dopo il pagamento del funding, quando è estremo). Stima dello scout, non misurata: 5-20 punti l'anno se riesce, probabilità circa 8%. L'idea della leva massima abbassata non si calcola: casi troppo pochi per un verdetto.
**30 dicembre, esito della 315: no.** Gli ordini attorno al pagamento di un funding molto alto perdono in tutte e tre le versioni (−13%, −16%, −45% in quattro anni).
**30 dicembre, 07:30, idee nuove** (stime dello scout, punti l'anno se riesce × probabilità): 351 tendenza di un giorno pesata per il volume (30 × 6%, prova 316), 352 salienza (20 × 7%, prova 317), 353 compratori turchi (15 × 7%), 354 venditori di opzioni (15 × 5%), 355 monete sorelle (10 × 7%), 356 massimo di sempre (30 × 2%, solo come compagna).
**30 dicembre, esito della 316: no da sola.** Seguire i soldi un giorno alla volta perde ogni anno; a sette giorni fa +175% in quattro anni ma perde il 10% nel 2024. La versione a sette giorni si prova accanto a F5 e G1 (prova 318).
**30 dicembre, esito della 318: no.** Accanto a F5 e a G1 la tendenza a sette giorni aiuta meno di un 20% di Bitcoin.
**30 dicembre, esito della 317: no.** Comprare le monete con i giorni vistosi in giù e vendere quelle con i giorni vistosi in su: da −29% a +4% in quattro anni, guadagna solo nel 2022.
**30 dicembre, esito della 319: no.** Comprare quando una moneta supera il suo massimo di sempre: da −7% a +69% in quattro anni, quasi tutto nel 2021; accanto a F5 e G1 non aiuta.
**30 dicembre, 08:25, la proposta del giorno**: prova **320** (idea 353, la febbre dei compratori turchi: dato mai usato, 15 punti l'anno se riesce × 7%, circa 1 punto atteso) e prova **321** (idea 341, la rottura dell'area di rumore in giornata su Bitcoin ed Ether). Regole in scrittura. Prima leva in assoluto resta l'accensione del conto vero, che aspetta il proprietario per sua scelta (25 dicembre).
**30 dicembre, esito della 320: no.** Vendere le monete su cui si buttano i compratori turchi: −31%, +11% e −32% in quattro anni.
**30 dicembre, esito della 321: no da sola.** La rottura in giornata su Bitcoin ed Ether guadagna il 25-30% l'anno prima delle spese, ma le spese sono fra il 19% e il 75%; con l'orario di New York resta +6% l'anno. Si prova accanto a F5 e G1 (prova 322).
**30 dicembre, esito della 322: no.** Neanche accanto a F5 e G1 la rottura con l'orario di New York aiuta.
**30 dicembre, 11:30, richiesta del proprietario: le strategie del paper insieme** (prova 323, il regista). Misura prima del calcolo: nelle 67 settimane del 2021-2024 in cui F5 e G1 perdono insieme guadagnano in media solo gli eventi (+0,5%); le altre si somigliano da 0,5 in su (`research/insieme/misure_323.json`).
**30 dicembre, esito della 323: no.** Tutte le strategie del paper in un conto solo: 163% l'anno con discesa −24%, contro 226% e −34% della migliore da sola. Più tranquillo, meno guadagno. Prossima (324): solo le versioni con la tendenza, una per famiglia.
**30 dicembre, esito della 324: no.** F5 e G1 con la tendenza metà e metà: 201% l'anno con discesa −27%, contro 226% e −34% della migliore da sola. Per ora la scelta che rende di più sul passato resta una sola strategia, F5 con la tendenza solo sulle comprate, già nel paper.
**30 dicembre, compagne di F5** (richiesta del proprietario; stime degli scout, punti l'anno accanto a F5 × probabilità): 369 la rete sopra le vendute (5-20 × 15%, prova 328), 359 la rottura nelle affollate (2-5 × 15%, prova 325), 370 la marea (3-15 × 10%, prova 329), 371 le sorelle (3-20 × 8%, prova 330), 361 il letargo (1-3 × 10%, prova 327).
**30 dicembre, esito della 329 (la marea): no come quota fissa, ma il motivo regge.** Guadagna il 3-4,5% in media nelle settimane in cui F5 perde oltre il 5%; è ferma tre settimane su quattro.
**30 dicembre, esito della 328 (la rete sopra le vendute): no.** Perde ogni anno in tutte e tre le versioni, anche nelle settimane in cui F5 perde.
**30 dicembre, esito della 330 (le sorelle di chi esplode): non passa l'esame, ma è la più promettente.** Da +145% a +248% di guadagno in quattro anni su un capitale fisso, ogni anno positivo, e +1,6/+5,0% in media nelle settimane in cui F5 perde oltre il 5%.
**30 dicembre, esito della 325 (la rottura nelle affollate): no.** Guadagna il 5-7% nelle settimane in cui F5 perde, ma in quelle normali perde di più: da −33% al conto azzerato.
**30 dicembre, esito della 327 (il letargo che si rompe): no.** −32%, −19% e conto azzerato in quattro anni.
**30 dicembre, la 331: la prima miscela che guadagna di più E scende di meno.** F5 con le sorelle e la marea usate solo quando scattano: 152% l'anno e discesa −32% contro 133% e −41% di F5 da sola; con F5 con la tendenza 235% e −25% contro 209% e −34%. Mancano due criteri su sette; in revisione, poi il 2025-2026 se il proprietario vuole.
**30 dicembre, la revisione della 331**: numeri veri, ma il guadagno in più viene per il 60% da una settimana sola (8 febbraio 2021); dal 2022 aggiunge circa 7 punti l'anno a F5 e niente a F5 con la tendenza. Stima del revisore per il futuro: +2/+7 punti l'anno con F5. Prima di aprire il 2025-2026, le stesse regole sul 2018-2020 mai visto (prova 332).
**30 dicembre, esito della 332: le sorelle e la marea non sono confermate.** Con le stesse regole, sul 2018-2020 mai visto le sorelle perdono il 18% e la marea guadagna il 63%, ma quasi tutto in una settimana. Le due idee si chiudono, il 2025-2026 resta intatto.
**30 dicembre, 14:15, compagne di F5, seconda tornata** (stime dello scout, punti l'anno con un quinto del conto × probabilità): 378 Ether contro Bitcoin (2-4 × 20%, prova 333), 379 marea del volume (2-6 × 12%, prova 334), 380 flusso degli acquisti (1-4 × 10%, prova 335).
**30 dicembre, esito della 333 (Ether contro Bitcoin): no.** Bene nel 2018-2022, in perdita dal 2023, e perde nelle stesse settimane di F5.
**30 dicembre, esito della 334 (la marea del volume): no.** Fra −1% e +19% in quattro anni, con discese del 40-54%; non aiuta quando F5 perde.
**30 dicembre, esito della 335 (il flusso degli acquisti): no.** Da −37% a +43% in quattro anni con discese fino al 68%.
**30 dicembre, giro delle 20:17** (stime dello scout, punti l'anno × probabilità): 385 il giorno nero (10-25 × 12%, prova 336), 386 le monete adolescenti (10-25 × 10%, prova 337), 387 le monete che salgono a salti (5-20 × 4%, in coda).
**30 dicembre, esito della 337 (le monete adolescenti contro le veterane): no.** −17%, −11%, −47% in quattro anni; il 2021 mangia tutto.
**30 dicembre, esito della 336 (il giorno nero): no.** Da −17% a +37% in quattro anni, con 2022 e 2024 in perdita; il guadagno è nel 2021.
**30 dicembre, 21:00, il miglioratore al lavoro**: 388 F5 con la tendenza senza vendere le monete che salgono (prova 338): in 59 lunedì su 208 il filtro sul lato venduto si spegne e il 91% di quel lato va su monete in salita. Guadagno non stimato; tocca le settimane brutte della candidata al conto vero.
**30 dicembre, esito della 338 (F5 con la tendenza senza vendere le monete che salgono): no.** Dimezza la perdita nelle settimane brutte, ma nel 2022, 2023 e 2024 rende meno dell'originale e scende di più.
**30 dicembre, aperto il 2025-2026 per F5 con le sorelle e la marea (331): no.** +43,9% l'anno contro +80,6% di F5 da sola, stessa discesa; le compagne da sole perdono il 26,8%. Si chiude.
**31 dicembre, le monete di tendenza (prova 339)**: vendere chi entra nella lista di CoinGecko contro le altre monete, con uno stop a +25%. Stima 5-15 punti l'anno se riesce, probabilità 10% (il di più sulle monete a caso oggi è 1,9 punti a caso, t 1,2). Regole scritte, i dati mai guardati aspettano il sì.
**31 dicembre, giro delle 08:17** (stime dello scout, punti l'anno su 1.000 USDT × probabilità): **390 ordine lontano sul contratto gemello sottile (5-25 × 25%, prova 341)**, **391 sul contratto garantito in moneta (5-25 × 20%, prova 342)**, 392 pronti delle monete piccole (3-15 × 20%), 393 coppie in Bitcoin o Ether (3-15 × 15%), 394 dati americani (1-8 × 10%), 395 spillo del giorno prima (0-10 × 8%), 396 taglio della garanzia (0-5 × 10%).
**31 dicembre, la 339 passa ed è confermata dal revisore**: vendere le monete di tendenza con lo stop, +1,70% a caso su 148 casi nuovi (+1,1% con i casi già visti), circa 26 casi a settimana. È la prima idea nuova che passa da quando vale la regola di pietra. Aspetta il sì al paper.
**31 dicembre, prove 341 e 342 (ordini lontani sul contratto sottile, coperti su quello grande): no**, sei versioni su sei in perdita sul 2021-2024, già prima delle spese.
**31 dicembre, giro delle 20:17** (stime dello scout, punti l'anno × probabilità): 397 ordine sotto il minimo di 20 giorni (8-18 × 10%, prova 343), 398 teoria del prospetto su un anno (8-20 × 9%, prova 344), 399 ordine sotto il numero tondo (3-8 × 5%), 400 monete in entrata nelle borse (3-8 × 4%), 401 tasso dei prestiti in dollari (3-6 × 3%).
**31 dicembre, prove 343 (ordine sotto il minimo di 20 giorni) e 344 (teoria del prospetto su un anno): no**, sei versioni su sei sul 2021-2024; la 343 A rende +14% l'anno ma perde nel 2022 e vive di dieci giorni.
**1° gennaio, 06:55**: dalla coda le due con la stima più alta: 392 ordine lontano sul pronti delle monete piccole (prova 345, 5-15 × 20%), 393 ordine lontano sulle coppie in Bitcoin o Ether (prova 346, 10-30 × 17%). Regole pronte, in verifica.
**1° gennaio, prove 345 e 346 (ordini lontani sul pronti delle monete piccole e sulle coppie in Bitcoin o Ether): no**, sei versioni su sei in perdita: gli scarti ci sono, ma le spese a pronti (0,10% a passaggio) costano di più.
**1° gennaio, giro delle 08:17** (stime dello scout, punti l'anno × probabilità): **402 contanti contro leva (10-25 × 10%, prova 347)**, **403 ordine lontano che segue il Bitcoin (5-20 × 12%, prova 348)**, 404 possessori in perdita (5-15 × 7%), 405 quota di Coinbase (5-15 × 7%), 406 coppie a margine tolte (2-6 × 5%), 407 funding instabile (bassa, 4%), 408 passo di prezzo (1-4 × 3%), 409 Robinhood (1-2 × 3%), 410 senza dato. **La proposta del giorno è la 402.**
**1° gennaio, prova 347 (contanti contro leva): no**, tre versioni su tre in perdita. **Prova 348 (ordine lontano che segue il Bitcoin): passa l'esame**, in revisione.
**1° gennaio, 11:22: la prova 348 passa anche il 2025-2026** (+30,9% e +58,1%, Sharpe 1,43, 637 casi). È la prima idea con gli ordini in attesa che supera tutti i passi. Limiti: −54% dentro la giornata del 10 ottobre 2025; con il riempimento più severo il 2026 va a −1,2%; gli altri ordini vanno tolti in pochi secondi.
**1° gennaio, giro delle 20:20**, dalla coda con i dati nuovi e dallo scout: **349 gettoni nei portafogli di Binance: no** (+79% in quattro anni ma 2024 in perdita e voto 1,3), nemmeno come compagna (**356: no**); **350 possessori in guadagno: no**; **352 ordine sul contratto a tre mesi: no**, alla versione principale manca solo il voto ma rende l'1,8% l'anno (domanda in dashboard); **355 prima giornata in calo dopo la salita: no**. **354 falsa rottura di 20 giorni: no**. **353 tasso dei prestiti: no**. **351 differenza a tre mesi: no**. Otto prove su otto: no.
**2 gennaio, mattina**, dalla coda: **368 mercato forte a mezzogiorno: no** (dopo una mattina larga il pomeriggio torna indietro), **369 funding instabile: no**, **370 volume che si sveglia: no** (+246% in quattro anni ma 2023 in perdita e voto 2,0), nemmeno come compagna (**374**), **371 rendimenti delle altre: no** (le spese mangiano nove volte il lordo), **372 contagio dal Bitcoin: no**, **373 rimaste indietro: no** (peggio del caso). La sera del 1° gennaio: **362 quota di Coinbase**, voto 2,75 su 3, aspetta il proprietario; **357** F5 con «Comprare i crolli», un criterio su otto, aspetta il proprietario.
**2 gennaio, giro delle 08:20** (stime dello scout, punti l'anno × probabilità): 418 vicinanza al massimo dell'anno fra le monete (15-30 × 7%, prova 375), 419 altalena fra grandi e piccole (15-30 × 4%, prova 376), 420 ordine dei rendimenti (8-15 × 5%, prova 377), 421 rischio di liquidità (10-20 × 3%, prova 378), 422 incertezza finanziaria (15-30 × 4%, dato da controllare). **Proposta del giorno: il freno alla leva di F5** (prova 381): stesso guadagno con meno rischio dentro la settimana.
**2 gennaio, 09:55**: 375, 376, 377 e 378 **no** tutte e quattro, anche con 10.000 USDT. **381 freno alla leva di F5: passa i criteri scritti prima**, in revisione: stesso guadagno, e nell'ora peggiore la distanza dalla chiusura forzata da 13% a 22% al 300% (da 22% a 34% al 200%).
