# Prova 384 — risultati della ricerca nei dati (tutti i dati del giorno insieme)

Calcolato il 2 gennaio 2027 con `research/programma7/trecentottantaquattresima.py` (commit di partenza bf02b746; il programma è nuovo, lo salva la sessione principale). Terreno: `TRECENTOTTANTAQUATTRESIMA.md`.
**Solo anni di ricerca**: i dati passano tutti da `research/src/anni_di_ricerca.py` e finiscono il 31 dicembre 2022. Il 2023-2024 non è stato letto, nemmeno per contare.

## Riepilogo
* Si è trovato qualcosa: ogni giorno alcune monete rendono meno delle altre, e si riconoscono prima. Il segnale più forte è il **premio del perpetuo sul pronti nelle ultime ore**: chi è pagato troppo dai compratori a leva rende meno il giorno dopo.
* Si congelano **tre ricette**, in ordine: A (alberi, modello lineare e formula insieme), B (lineare e formula), C (sola formula di cinque misure).
* Negli anni di ricerca, con spese, funding, minimi e protezioni, sul conto da 1.000 USDT:

| ricetta | 2021 | 2022 | Sharpe | discesa (mezzanotti; a ore) |
|---|---|---|---|---|
| A | +7.078% | +821% | 8,1 | 13%; 15% |
| B | +2.349% | +440% | 6,4 | 17%; 19% |
| C | +856% | +133% | 4,6 | 18%; 19% |

* **Questi numeri sono gonfiati in parte** dalla scelta: la formula, la protezione, la zona di non scambio, la neutralità e i pesi sono stati scelti guardando il 2021-2022. I due modelli imparano solo dal passato, ma anche la loro forma (memoria, grandezza degli alberi) è stata scelta guardando il 2021-2022. Il vantaggio prima delle spese **si è ridotto di molto**: per ogni dollaro di posizioni da circa 290% l'anno nel primo trimestre 2021 a 54-95% nei trimestri del 2022, con spese ferme intorno al 25%. Negli anni di giudizio va aspettato molto meno. Stima: se il vantaggio lordo del 2022 si dimezzasse ancora, con le stesse spese la A farebbe circa +85% l'anno (somma dei giorni) invece di +228%.
* Una ricerca uguale su **segnali mescolati** non trova niente: il migliore di 180 modelli lineari ha Sharpe -0,1; una formula a tre misure scelta guardando i rendimenti arriva in media a 1,5 (massimo 2,3) contro il 5,4 vero.

## La prova come è scritta
Dati giornalieri in casa messi insieme, tenute da un giorno a quattro settimane, ricerca sul 2021-2022 (più il 2020), giudizio sul 2023-2024 fatto da un altro. Nessun tetto ai tentativi; discesa fino al 35%, leva fino a 3 volte il conto.

## Le tre ricette in parole semplici
Uguale per tutte:
1. **Ogni giorno alle 00:00 UTC**, con i dati chiusi in quell'istante. Universo: le 100 monete con la mediana del volume più alta nei 30 giorni chiusi, tutti e 30 presenti. Si opera solo su chi ha il premio (almeno 5 delle ultime 8 ore e 18 delle 24) e 30 rendimenti di fila; le altre si saltano senza sostituti. Se il premio manca a più di metà delle monete, quel giorno non si decide niente e le posizioni restano.
2. Ogni misura diventa un **posto in classifica** fra le monete di quel giorno (da -0,5 a 0,5; zero se manca).
3. Dal punteggio si toglie la parte legata a grandezza (volume), sensibilità al mercato (60 giorni) e volatilità (30 giorni): il conto **non scommette** su quelle tre cose.
4. Chi sta entro mezza deviazione dalla media del punteggio non si tocca. Le altre: peso = punteggio diviso volatilità, metà comprate e metà vendute, nessuna oltre il 5% circa delle posizioni.
5. **Leva**: quella che avrebbe dato al portafoglio di oggi, negli ultimi 60 giorni, una volatilità del 45% l'anno (35% per la C); mai oltre 3 volte il conto.
6. **Zona di non scambio**: una moneta si muove solo fino al bordo di una fascia intorno al peso voluto, larga quanto il costo diviso la varianza (costante 0,03). Quando il mercato si muove poco si scambia meno.
7. **Protezione delle vendute**: ordine a mercato se il prezzo sale del 40% sull'apertura del giorno; si può rivendere il giorno dopo. Nessuna protezione sulle comprate (provata: peggiora).
8. **Freno**: se il conto è oltre il 15% sotto il suo massimo, tutte le posizioni a metà finché non risale.

Il punteggio:
* **Formula** (A, B, C): somma, a pesi uguali, di cinque posti in classifica. Meno: premio medio delle ultime 8 ore; premio dell'ultima ora; quota del volume di tutto l'universo fatta oggi; funding medio di 3 giorni meno quello di 30. Più: acquisti a mercato meno vendite a mercato su 7 giorni, divisi il volume.
* **Lineare** (A, B): 188 misure (prezzo, volume, chi compra a mercato, funding, premio, ore del giorno, monete simili); obiettivo il rendimento del giorno dopo con il funding, tolta la media del giorno, diviso la volatilità; vincolo 0,3; i giorni pesano la metà dopo 180 giorni; si rifà ogni 30 giorni (quando il giorno dall'epoca è multiplo di 30), sempre solo con i rendimenti già chiusi.
* **Alberi** (A): stesse misure e obiettivo, più sette misure sullo stato del mercato; 300 alberi piccoli da 20 foglie, metà peso dopo un anno, rifatti negli stessi giorni; media di due modelli con semi 384 e 1384.
* Le fonti si sommano a pesi uguali, ognuna portata a media zero e deviazione uno fra le monete del giorno.

Servono solo dati del perpetuo che Binance dà a tutti: candele con gli acquisti a mercato, funding, premio orario.

## Chi paga
(Conti fatti sulla A con volatilità 35% e un seme solo, prima dell'ultima rifinitura, tranne dove si dice «del conto».)
* **Chi compra a leva la moneta del momento.** Nel 2021 le monete vendute dalla A avevano un premio medio di 6,8 punti base nelle ultime 8 ore e un funding di 12,8 al giorno; quelle comprate 0 e 3,1. Nel 2022 il premio era negativo quasi ovunque, ma la differenza resta (vendute -2,8, comprate -6,8).
* Il guadagno è **quasi tutto nel prezzo**: il funding incassato è il 36% del conto nel 2021 e il 23% nel 2022, contro un guadagno lordo del 484% e del 283% (somma dei giorni).
* Dura poco: i pesi di oggi rendono, per ogni dollaro di posizioni, 59 punti base il primo giorno nel 2021 e 26 nel 2022, poi 30 e 7 il secondo; dopo una settimana quasi niente.
* Viene in parti simili dalle monete più scambiate e da quelle meno (quattro gruppi da 25: da 0,65 a 0,72 nel 2022), non dipende dal mercato (legame -0,03) e guadagna in tutti e cinque i quinti dei giorni di mercato.
* Che cosa **non si capisce**: perché gli alberi aggiungano tanto nel secondo semestre 2021. Usano molte misure insieme e nessuna da sola lo spiega.

## Risultati per ricetta e per anno (anni di ricerca)

### Ricetta A

| | 2021 | 2022 |
|---|---|---|
| conto composto, netto | +7078% | +821% |
| somma dei giorni, netto | +441% | +228% |
| Sharpe (365 giorni) | 9.5 | 6.7 |
| spese | +42% | +55% |
| funding | +36% | +23% |
| guadagno delle comprate, prima delle spese | +472% | -68% |
| guadagno delle vendute, prima delle spese | +12% | +351% |
| scambiato (volte il conto) | 599 | 788 |
| posizioni aperte in media (volte il conto) | 2.34 | 2.89 |
| operazioni | 3491 | 4411 |
| vinte | +54% | +54% |
| vincita media | +11.2% | +6.9% |
| perdita media | -9.4% | -6.7% |
| durata media, giorni | 9.5 | 11.1 |
| giorno peggiore | -7.2% | -5.5% |

Semestri: 2021 primo semestre +1397%, 2021 secondo semestre +380%, 2022 primo semestre +279%, 2022 secondo semestre +143%. Mesi in guadagno 24 su 24, il peggiore +2.2%; settimane in guadagno 85%. Discesa 13% alle mezzanotti, 15% a ore, 39% se ogni moneta toccasse insieme il suo prezzo peggiore dell'ora. Ordini saltati per i minimi 31911 su 101607; protezioni scattate 168.

| controllo | Sharpe | 2021 | 2022 | discesa |
|---|---|---|---|---|
| principale | 8.12 | +7078% | +821% | 13% |
| 10.000 USDT | 8.13 | +7258% | +821% | 13% |
| un'ora dopo | 6.62 | +4405% | +350% | 17% |
| scarto 0,10% | 6.66 | +4225% | +354% | 17% |
| senza protezione | 8.24 | +7493% | +838% | 13% |
| senza freno | 8.12 | +7078% | +821% | 13% |
| protezione che scivola 5% | 7.85 | +6203% | +773% | 13% |

### Ricetta B

| | 2021 | 2022 |
|---|---|---|
| conto composto, netto | +2349% | +440% |
| somma dei giorni, netto | +331% | +174% |
| Sharpe (365 giorni) | 7.4 | 5.4 |
| spese | +39% | +52% |
| funding | +39% | +30% |
| guadagno delle comprate, prima delle spese | +437% | -88% |
| guadagno delle vendute, prima delle spese | -66% | +314% |
| scambiato (volte il conto) | 563 | 746 |
| posizioni aperte in media (volte il conto) | 2.35 | 2.87 |
| operazioni | 3397 | 4346 |
| vinte | +51% | +54% |
| vincita media | +11.3% | +6.8% |
| perdita media | -9.4% | -6.9% |
| durata media, giorni | 9.8 | 10.9 |
| giorno peggiore | -6.3% | -7.2% |

Semestri: 2021 primo semestre +983%, 2021 secondo semestre +126%, 2022 primo semestre +159%, 2022 secondo semestre +109%. Mesi in guadagno 22 su 24, il peggiore -7.8%; settimane in guadagno 81%. Discesa 17% alle mezzanotti, 19% a ore, 38% se ogni moneta toccasse insieme il suo prezzo peggiore dell'ora. Ordini saltati per i minimi 33958 su 100993; protezioni scattate 165.

| controllo | Sharpe | 2021 | 2022 | discesa |
|---|---|---|---|---|
| principale | 6.40 | +2349% | +440% | 17% |
| 10.000 USDT | 6.40 | +2419% | +439% | 17% |
| un'ora dopo | 5.45 | +1531% | +249% | 19% |
| scarto 0,10% | 5.10 | +1464% | +199% | 18% |
| senza protezione | 6.54 | +2528% | +454% | 16% |
| senza freno | 6.48 | +2455% | +458% | 17% |
| protezione che scivola 5% | 6.12 | +2027% | +414% | 17% |

### Ricetta C

| | 2021 | 2022 |
|---|---|---|
| conto composto, netto | +856% | +133% |
| somma dei giorni, netto | +233% | +90% |
| Sharpe (365 giorni) | 6.2 | 2.8 |
| spese | +31% | +46% |
| funding | +36% | +35% |
| guadagno delle comprate, prima delle spese | +344% | -122% |
| guadagno delle vendute, prima delle spese | -79% | +258% |
| scambiato (volte il conto) | 447 | 654 |
| posizioni aperte in media (volte il conto) | 1.93 | 2.76 |
| operazioni | 3694 | 4079 |
| vinte | +52% | +50% |
| vincita media | +11.1% | +7.2% |
| perdita media | -9.8% | -7.0% |
| durata media, giorni | 8.8 | 11.6 |
| giorno peggiore | -6.1% | -7.2% |

Semestri: 2021 primo semestre +533%, 2021 secondo semestre +51%, 2022 primo semestre +77%, 2022 secondo semestre +32%. Mesi in guadagno 18 su 24, il peggiore -14.5%; settimane in guadagno 70%. Discesa 18% alle mezzanotti, 19% a ore, 29% se ogni moneta toccasse insieme il suo prezzo peggiore dell'ora. Ordini saltati per i minimi 44609 su 102130; protezioni scattate 175.

| controllo | Sharpe | 2021 | 2022 | discesa |
|---|---|---|---|---|
| principale | 4.63 | +856% | +133% | 18% |
| 10.000 USDT | 4.64 | +877% | +133% | 17% |
| un'ora dopo | 4.45 | +821% | +111% | 17% |
| scarto 0,10% | 3.14 | +469% | +27% | 19% |
| senza protezione | 4.61 | +851% | +132% | 17% |
| senza freno | 4.67 | +894% | +133% | 18% |
| protezione che scivola 5% | 4.32 | +723% | +122% | 17% |

| esame sulle 103 settimane di ricerca (informa, non vale) | t robusto | probabilità | 2021 | 2022 |
|---|---|---|---|---|
| A | 7.7 | 1.0000 | +454% | +238% |
| B | 6.0 | 1.0000 | +338% | +181% |
| C | 4.1 | 1.0000 | +241% | +90% |

## Una regola trovata su un pezzo, riprovata sugli altri
Fatto con 150 monete e prima delle ultime scelte (volatilità 35%, un seme): le righe servono a confrontare i pezzi, non a misurare la ricetta.

| imparato su | provato su | lineare | alberi | i due con la formula |
|---|---|---|---|---|
| fino a dicembre 2021, poi fermo | 2022 | Sharpe 5,4 (+349%) | 4,3 (+481%) | 5,9 (+624%) |
| solo 2022 | 2021 | 3,8 (+285%) | 3,1 (+226%) | 5,2 (+621%) |
| solo 2022 | secondo semestre 2020 | -0,3 (-9%) | -0,2 (-5%) | 3,1 (+68%) |
| fino a giugno 2021, poi fermo | secondo semestre 2022 | 2,8 (+43%) | 3,8 (+90%) | 4,0 (+81%) |
| la sola formula | secondo semestre 2020 | | | 6,5 (+215%) |

La formula è stata scelta sul 2021-2022: nella tabella è onesta solo la riga del 2020. Formule cercate una misura alla volta: scelta sul 2021 e provata sul 2022 Sharpe 2,4; scelta sul 2022 e provata sul 2021 1,8; scelta sul 2021-2022 e provata sul secondo semestre 2020 5,2. Le prime tre misure scelte sono sempre la stessa idea (premio o funding, quota di volume, chi compra a mercato), le successive no.

## Implementazione
* Programma: `research/programma7/trecentottantaquattresima.py`. File in `research/programma7/risultati_trecentottantaquattresima/`, tutti con il nome che comincia per `ricerca_`: settimane, giorni, operazioni, riassunti e famiglie di tentativi.
* **Per chi giudica**: `python3 -m research.programma7.trecentottantaquattresima --ricetta tutte --fonte sviluppo --al 2024-12-31 --controlli --appoggio <cartella temporanea>`. Scrive `settimane_A.csv`, `_B`, `_C` con 208 settimane. B e C: pochi minuti. A: 106 modelli, circa un'ora con due processori (stima da 58 modelli in 25 minuti con un processore solo); se si interrompe riparte da dove era.
* **Niente sguardo nel futuro**: rifatte le tre ricette da capo, modelli compresi, con i dati tagliati al 15 marzo 2022: i 438 giorni prima del taglio sono identici (differenza massima 0e+00).
* Seme 384. Registro: `research/trials/trecentottantaquattresima.csv`, una riga per famiglia e una per ricetta.

## Versioni provate
| famiglia | quante | che cosa si è visto |
|---|---|---|
| misure da sole | 2.130 | premio e funding i più forti; quasi tutte svaniscono nel secondo semestre 2022 se prese da sole |
| lineare | circa 120 | positive in tutti i semestri dal 2021 con obiettivo da 1 a 7 giorni; meglio memoria di 90-180 giorni |
| alberi | 24 | più grandi è meglio; il seme da solo sposta lo Sharpe da 6,6 a 7,5 |
| formula a mano | circa 20.000 combinazioni guardate dal programma, 43 a mano | vedi sopra |
| gruppi di dati | 34 | volume a pronti, interesse aperto, posizioni dei conti, saldi su Ethereum e valore al costo non aggiungono niente |
| miscele | circa 85 | pianura larga: pesi uguali |
| pesi, neutralità, numero di monete | circa 150 | la neutralità non costa; le correlazioni peggiorano; 50 monete rendono meno di 100 |
| spese e zona di non scambio | circa 40 | fino al 40% di scambi in meno con lo stesso Sharpe |
| leva, protezioni, freno | circa 50 | vedi sotto |
| direzione del mercato | circa 390 | tendenza, rimbalzo, tassi, contratti a tre mesi, flussi: deboli e instabili, aggiungerli alla B non aiuta |
| annunci | 2 | fino al 2022 solo due annunci riguardano monete con il perpetuo già vivo: non calcolabile |
| segnali mescolati | 180 modelli e 30 formule | niente |

I numeri con «circa» sono contati a mano sui programmi temporanei, che non sono nel repository; il programma salvato rifà le famiglie misure, lineare, alberi, formula e segnali mescolati (`--ricerca`). Nella riga «alberi» del registro il valore più basso giusto è 5,0, non 4,3.

## Sensibilità alle versioni vicine (ricetta A con volatilità 35% e un seme: Sharpe 8,0, 2021 +2.655%, 2022 +686%)
| cambiata una cosa | Sharpe | 2022 |
|---|---|---|
| volatilità 25%, 45%, 55%, 70% | 8,1 - 8,0 - 7,9 - 7,8 | +382%, +871%, +859%, +869% |
| zona vicino alla media 0, 0,25, 0,75 | 7,7 - 8,0 - 7,9 | +375%, +560%, +694% |
| zona di non scambio 0,015, 0,06, 0,2 | 7,7 - 8,1 - 8,2 | +538%, +768%, +825% |
| tetto per moneta 3%, 8% | 7,6 - 7,9 | +460%, +747% |
| leva massima 2 | 7,9 | +373% |
| protezione a 25%, 60% | 7,6 - 7,9 | +613%, +668% |
| solo alberi, solo lineare, solo formula | 6,5 - 6,2 - 4,7 | +387%, +453%, +142% |

## La discesa dentro il giorno
I dieci giorni peggiori della A (scelti con i prezzi peggiori di ogni ora) riletti al minuto, con volatilità 35% e un seme solo: il minuto peggiore è stato -6,1% (11 maggio 2022) e la discesa più grande dal massimo 12,9%. In quei giorni mancano i minuti per una parte delle posizioni, fra 0 e 0,25 volte il conto.
Il caso da ricordare è UNFI, 7 giugno 2022: da 3,4 a 43,9 dollari in un giorno, salita in ore e non in un istante. Senza protezione una delle versioni provate, che la vendeva, avrebbe perso oltre il 18% per ogni volta il conto di posizioni.

## Anomalie e possibili errori
1. **L'ora conta.** Entrando all'1:00 invece che a mezzanotte la A scende da +821% a +350% nel 2022. Misurato al minuto su quasi tutti gli ordini del 2021-2022: entrare 1 minuto dopo costa 0,7-1,4 punti base per dollaro scambiato, 5 minuti 1-5, 15 minuti 4-7.
2. **Il vantaggio cala nel tempo**, come scritto sopra, e cala anche il movimento del mercato. Con poco movimento la leva arriva a 3 e la volatilità voluta non si raggiunge.
3. **L'interesse aperto in casa** ha un elenco di monete fatto dopo: fra le monete dal posto 101 al 150 nel 2022 manca a più di metà, e chi manca è chi non è mai salito. Anche i saldi su Ethereum usano un elenco di portafogli di oggi. Per questo sono fuori dalle ricette e l'universo è di 100 monete, non 150.
4. Il premio manca quasi a tutte il 1° e il 24-27 luglio 2021 e il 2 ottobre 2022: le posizioni sono rimaste ferme. Nell'universo si opera sul 96% delle monete nel 2021 e sul 98% nel 2022. **Chi giudica guardi questa quota nel 2023-2024**: il programma la stampa nella prima riga, e una quota bassa indebolisce la ricetta per colpa dei dati, non del mercato.
5. Un terzo degli ordini è saltato per i minimi, quasi tutti ritocchi: con 10.000 USDT il risultato è lo stesso.
6. I minimi e i passi sono quelli di oggi. La liquidazione non è simulata: la discesa al minuto più grande è lontana da quel limite.

## Versioni non previste che proporrei (non eseguite)
1. La stessa ricetta in tre parti uguali, decise alle 00:00, 08:00 e 16:00, ognuna tenuta un giorno: meno peso a un solo istante.
2. Ordini limite nel primo minuto al posto di quelli a mercato: le spese sono circa un quinto del guadagno lordo del 2022.

## Domande aperte
Nessuna che fermi il giudizio.

## Che cosa non è verificato
* Il programma **non è mai stato lanciato con `--fonte sviluppo`**: chi cerca non può. È stato lanciato solo con gli stessi lettori fermati al 2022.
* Gli anni 2018-2020 a pronti non si possono fare: a tutte le ricette serve il premio o il funding. Il secondo semestre 2020 dei perpetui c'è solo per il controllo qui sopra.
* L'effetto dei nostri ordini sul prezzo non è simulato. Con 1.000-10.000 USDT è trascurabile; con cifre molto più grandi no.

## Letture delle regole
* «Leva fino a 3 volte»: somma di comprate e vendute al massimo 3 volte il conto quando si decide; fra una decisione e l'altra può superarla di poco.
* «Discesa fino al 35%»: misurata alle mezzanotti e a ore; la volatilità voluta è stata scelta più bassa di quella che nel 2021-2022 avrebbe reso di più, pensando a un vantaggio futuro più piccolo. In una simulazione con Sharpe 2,5, volatilità 40% e freno, la discesa supera il 35% nel 3% dei casi in due anni; con Sharpe 1,5 nel 19%.
* «Spese come da metodo»: 0,05% più scarto a ogni ordine; la protezione esce 0,10% oltre il livello.

## Fatti per la scheda
* Il premio medio del giorno del perpetuo è sopra lo zero in due giorni-moneta su tre nel 2021 e in uno su venti nel 2022 (100 monete più scambiate).
* UNFIUSDT il 7 giugno 2022 andò da 3,4 a 43,9 dollari in meno di 24 ore, salendo per ore: un ordine di protezione avrebbe trovato prezzi vicini al livello.
* L'interesse aperto in casa manca a più di metà delle monete dal posto 101 in giù nel 2022.
