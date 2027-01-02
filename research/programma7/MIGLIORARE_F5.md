# Migliorare quello che già funziona: F5 (al 300%, strategia del conto vero)

Scritto il 15 dicembre 2026, dopo la richiesta del proprietario: «il conto vero si apre a gennaio; da qui a fine anno devi trovare altre
strategie o migliorare quelle attuali». Modello: `MIGLIORARE_G1.md`. F5 = il funding fra le monete deciso ogni lunedì (long il quinto che
paga meno, short il quinto che paga di più, entrata al 20% e uscita al 40%, prova 24); nel paper del bot dal 25 ottobre, al **300%** dal
ribilancio del 14 dicembre (decisione del 7 e del 12 dicembre). Sul conto vero (spento) parte con F5 al 300% e il saldo letto da Binance.

**Regole.** Una variante entra accanto a F5, mai al suo posto (8 novembre); nessuna strategia si spegne. Sviluppo fino al 31 dicembre
2024, periodo chiuso dal 2025 (`research/VAULT.md`); non si cercano parametri migliori sul passato (sarebbe l'errore del primo gate:
le prove 213 e 216 lo hanno appena confermato). Prima la misura, con numero e fonte; una variante nuova ha le regole scritte e
committate prima di ogni calcolo (esame in vigore: `research/programma6/asticella.esame`).

## Dove siamo (numeri e fonti)

* Passato, 4 gen 2021 - 4 ott 2026, con lo stop del conto vero (prova 174, `RISULTATI_CENTOSETTANTAQUATTRESIMA.md`): F5 al 200%
  +70,6% l'anno, discesa −26,7%, 0 stop, probabilità che non sia fortuna 0,78; **al 300% +106% l'anno, discesa a fine settimana −40,5%,
  nell'ora fino a −69%, 3 stop (massimo previsto 2), probabilità 0,67 (soglia 0,80)**; spese 5,1 punti l'anno e funding incassato 36,6.
  Il 300% non passa le regole scritte: è una scelta del proprietario (12 dicembre), non un esame superato.
* Periodo chiuso, aperto il 12 dicembre per la prova 205 (gennaio 2025 - novembre 2026, 100 settimane, F5 al 200%): +66,8% l'anno,
  Sharpe 2,13, discesa −17,3%. Sullo sviluppo 2021-2024 era +81,4% l'anno: **il periodo nuovo rende il 18% in meno**. Nel 2026 il 300% ha
  fatto solo +7% (prova 174, anni).
* Paper del bot, 25 ottobre - 15 dicembre: equity 12.318,90 su 10.000 (+23,19%), 495 ordini limite su 500, costi 51,14 contro 80,32 se
  tutto a mercato (`ops/results/0832-15dic-stato-ribilancio.md`, riga «Paper F5»). Il paper non decide niente (regola del 7 novembre).
* Il demo non ha F5 (il demo esegue G1); il conto vero è spento (manca l'interruttore). I 28 giorni interi al 300% finiscono circa l'11
  gennaio 2027 (`allocazione/reports/2026-12-14.md`).

## Stima onesta del guadagno su 1.000 USDT al 300% (è una stima, non una misura)

* Punto di partenza: periodo chiuso a 200% +66,8% l'anno; ×1,5 sull'esposizione dà circa +100%, meno 1,8 punti di spese in più
  (5,1 contro 3,3, prova 174) = circa +98% **se il 2025-2026 si ripete**. Ma il 2026 al 300% è +7% e il periodo chiuso rende già il 18%
  in meno dello sviluppo: tenere conto di questo porta il centro a **circa +60% l'anno (600 USDT)**, con un intervallo largo da 0 a
  +100% (da 0 a 1.000 USDT).
* Il prezzo del rischio: probabilità che non sia fortuna 0,67; a fine settimana si può vedere −40% (400 USDT), nell'ora fino a −69%
  (prova 174); lo stop del conto scatta a −35% dal massimo (3 volte in 5,75 anni): dopo uno stop si riparte il lunedì dopo.
* Minimi di Binance a 1.000 USDT: per G1 regge fino a circa 220 USDT (prova 148); per F5 al 300% manca la revisione (allocatore, 14 dic).
* Il paper (+23% in 7 settimane, a 200%) non va letto come rendimento atteso: sono 7 settimane.

## Le voci, in ordine per guadagno atteso

1. **Il paper di F5 contro la ricerca: spese e parità (A19 e A25 di gate2, 14 dicembre).** Perché in testa: è l'unico buco con una cifra
   possibile grande. Allocatore: F5 il 14 dicembre ha pagato 29,76 USD a limite contro 18,18 a mercato (0,24% del conto contro circa
   0,07-0,08% assunto); se si ripetesse ogni lunedì sarebbe 5-10 punti l'anno (stima dell'allocatore, 0,1-0,2 a lunedì). *Prima lettura il 15
   dicembre (diario): nelle 5 settimane confrontabili le spese del paper sono sotto quelle della ricerca (0,084 contro 0,208 punti); la
   differenza è nel prezzo (−1,8 punti in 5 settimane); il 14 dicembre non è ancora confrontabile.* Resta: rifare il confronto con la
   settimana del 14 e del 21 dicembre (primo lunedì al 300% senza il salto 200%→300%), e la lista completa dei pesi del paper F5 per A25
   (29 long contro 28, lato lungo −4,4% il 7 dicembre): serve la lista da Firebase (`/paper_f5`) tramite una richiesta alla macchina.
2. **Le monete che il demo e forse il conto vero non hanno (A24).** LITUSDT è −9,7% del lato venduto di F5 il 14 dicembre e sul demo non
   esiste (errore −4140); sul demo mancano 22,1% del lordo. Se manca anche sul conto vero, F5 reale ha un corto in meno e si scosta fino a
   circa 1 punto al giorno quando LIT si muove (allocatore). Misura: (a) chiedere alla macchina quali monete del paniere di F5 sono
   scambiabili sul conto vero; (b) sul passato di sviluppo, F5 ricalcolata senza le monete mancanti (quanto rende in meno o in più). Nessuna
   variante: è una misura.
3. **Proteggere il 300% dai tre stop (la ragione per cui non passa).** Gli stop vengono da tutto il paniere, non da una moneta (prova 187),
   il freno dinamico non aiuta (178), lo stop a fine settimana vale per un solo episodio (183), dividere in sette giorni costa 25-29 punti
   (188). Resta una sola strada mai provata a 300%: **F5 neutra al mercato** (prova 86, a 200%: discesa −23,3% contro −26,9%, 3 punti l'anno
   in meno; per G1 l'audit ha trovato che il vantaggio viene da un solo episodio). Prima una misura sul passato di sviluppo: le settimane
   peggiori di F5 al 300% (quelle degli stop) sono settimane di mercato in discesa? Se sì, una variante F5N al 300% con le regole scritte
   prima; se no, la voce si chiude. Gain atteso: meno stop, non più rendimento.
4. **La folla che paga (prova 185, mai calcolata).** È l'unica variante di F5 scritta e non eseguita: funding incrociato con l'interesse
   aperto (Schmeling, Schrimpf e Todorov, BIS 2023); interrotta l'11 dicembre allo scarico dati. Probabilità bassa: la prova 197 (stessa
   famiglia, il funding che dura) sceglie il 70-72% delle monete di F5, e la 218 (interesse aperto) non trova niente. Si riprende solo se i
   dati dell'interesse aperto ci sono già (la 218 li ha usati): prima il controllo della sovrapposizione con F5, cancello 0 già scritto.
5. **Eseguire meglio (spese a limite).** Spese 5,1 punti l'anno al 300% contro funding 36,6: anche dimezzarle vale 2-3 punti l'anno al
   massimo. Dopo la voce 1: se le spese vere sono sopra quelle assunte, proviamo l'ordine a limite più vicino al prezzo o la finestra
   di un'ora più corta (voce 5 di G1, prova F9 già fatta: non validata).
6. **Il lato venduto concentrato: sei monete valgono il 60% (allocatore, 14 dicembre).** Il tetto 40% per moneta non toglie stop né discesa
   e costa 1 punto l'anno (prova 187); il massimo per moneta in settimana è 44,9% (misura del 25 novembre, `misure_g1/f5_peso_massimo.md`).
   Misura in avanti, senza variante: da dove vengono le perdite del lato venduto nelle settimane perse del paper (voce 12 di G1).
7. **Strategie accanto a F5 che guadagnano quando il mercato sale** (richiesta del 12 dicembre; non migliorano F5 ma la completano): la
   quota di Bitcoin (205) è bocciata nel periodo chiuso (A +41,2% contro F5 +66,8%); la 204 non si porta avanti; la 207 (monete forti,
   miscela 75/25, esame 0,66-0,69) è in attesa e della stessa famiglia della 205. Niente di nuovo da misurare finché non c'è un'idea con un
   perché diverso.

## Già provato su F5 e come è finita (registro, `python3 -m research.src.registro --cerca F5`)

| prova | cosa | esito |
|---|---|---|
| 24 | F5 (banda 20/40) | quasi: corretto 0,81 con 48 prove; nel paper |
| 42 | esposizione secondo l'agitazione (F6) | no: toglie le settimane migliori |
| 48 | regista fra F5, M7, K2 (R1) | no |
| 50, 51, 56 | F5 sulle monete 101-150; con gli ordini limite (F7, F9) | no / non validata (0,94) |
| 57 | F5 decisa ogni giorno (G1) | non validata per un soffio; nel paper accanto a F5 |
| 61 | tetto 10% per moneta (F5T) | no: aumenta la discesa |
| 86 | F5 neutra al mercato | no come strategia nuova; tiene presente la versione difensiva |
| 89 | F5 con il carry atteso (F5C) | no: Sharpe 1,66 contro 1,87 |
| 92 | clima del mercato | no |
| 97 | funding coperto a pronti | no: il netto è zero |
| 168 | G1, G11, G1N e F5 insieme | no: correlazione 0,97-0,98 |
| 169 | G1 o F5 secondo il mercato | no |
| 174 | leva 300% e 400% | no per l'esame (0,67 e 0,63; 3 e 6 stop); 300% scelto dal proprietario |
| 178 | esposizione 200/300/400% che cambia | no: il segnale non sceglie la leva meglio del caso |
| 179 | correzioni sulle perdite | no: le perdite sono il prezzo normale |
| 183 | stop guardato a fine settimana | no: un solo episodio |
| 186 | funding diviso il rischio | no: Sharpe 1,42-1,59 contro 2,10 |
| 187 | tetto 40% per moneta al 300% | no: −1 punto l'anno, stessi stop |
| 188 | F5 divisa in sette giorni | no: −25/−29 punti l'anno |
| 197 | funding che dura | fermata: è F5 al 70% |
| 204, 205, 207 | F5 più tendenza, Bitcoin, monete forti | 205 bocciata nel periodo chiuso; 204 e 207 non si portano avanti |
| 206 | lato venduto ridotto con Bitcoin sopra la media | no: Sharpe 1,08-1,82 |
| 212 | più peso dove il segnale è forte | no: 0 condizioni su 4 |
| 213, 216 | misura imparata dai dati / 135 combinazioni ogni lunedì | no: peggiora |
| 185 | folla che paga | **da fare** (mai calcolata) |

Conclusione onesta: sul passato di sviluppo F5 non ha ritocchi che passino l'esame; il margine che resta sta nell'esecuzione, nella
parità con la ricerca e nella protezione del 300%, non in un segnale migliore.

## Le misure in avanti che si possono fare sul paper (senza codice nuovo)

* Ogni lunedì: rendimento netto, spese e funding del paper F5 contro la ricerca (script `research/miglioramenti/misure_f5/f5_paper_contro_ricerca.py`,
  dalle risposte `ops/results/*stato*.md`). La ricerca in avanti arriva al 30 novembre (`risultati_centosettantaquattresima/avanti_settimane.csv`):
  per le settimane dopo serve rifare il calcolo con il motore della prova 174 (non mio).
* Il peso delle prime sei monete corte e il loro contributo (voce 6), dalla riga «pesi maggiori» di ogni stato.
* I 28 giorni al 300% (fino all'11 gennaio): nessun peso nella scelta finché non ci sono (regola dell'allocatore).
* **La folla che paga (prova 185 B) accanto a F5, ogni lunedì** (decisione del proprietario del 17 dicembre 2026: «Misura B ogni lunedì»;
  regole scritte prima della prima misura): ogni lunedì, per ogni settimana finita (da lunedì a domenica) **dal 21 dicembre 2026** in poi,
  B e F5 con lo **stesso codice** della prova 185 (`centottantacinquesima.py` e il caricamento del periodo chiuso di
  `centottantacinquesima_chiuso.py`, senza cambiarli), F5 al 200% come nella prova, gli stessi costi; si scrivono rendimento della
  settimana, differenza B − F5, composto e discesa dal 21 dicembre, e la copertura dell'interesse aperto sul peso di F5. Le settimane dal
  30 novembre al 14 dicembre (dopo il periodo chiuso, prima della decisione) si scrivono a parte, come ponte, e non contano. Nessun ritocco,
  nessuna attesa fissa (decisione del 1° novembre): i numeri vanno al proprietario nel riepilogo del lunedì; si torna a parlare del paper
  solo se B resta sopra F5. Script: `research/miglioramenti/misure_f5/folla_avanti.py`; uscite `folla_avanti.md` e `folla_avanti.csv`.

* **F5 senza le monete segnate contro nei fatti gravi, a tavolino** (idea 320; regole della sessione principale del 25 dicembre 2026, scritte prima del primo lunedì che conta, il **28 dicembre**). Spunto, dichiarato: INIT,
  segnata «giù» il 17 dicembre, comprata da F5 il 21 e scesa del 32% in cinque giorni; è un caso visto a cose fatte e **non conta**.
  - **Perché**: il funding basso, che fa comprare F5, a volte viene da chi vende per una notizia grave i cui effetti durano giorni. Contro: i fatti gravi in avanti finora non mostrano niente (35 casi, +0,60%, t 0,22), e nel 2021-2024 le
    comprate con un attacco, un monitoraggio o una rimozione nei 28 giorni prima sono solo 28 su 5.123 (idea 319), quindi sul passato non si può provare.
  - **Casi**: ogni lunedì, le comprate di F5 (pesi della ricerca, `paper.json`) segnate «giù» e le vendute segnate «su» in almeno un foglio di `research/notizie/fatti_gravi/` dei 7 giorni prima (dal lunedì prima alla domenica); con due letture
    diverse vale l'ultima. Una moneta conta una volta a settimana.
  - **Misura**: il prezzo della moneta dall'apertura del lunedì alla chiusura della domenica (tolta da Binance prima: l'ultimo prezzo), meno la media semplice delle altre monete dello stesso lato non segnate contro. Il vantaggio è quanto era meglio non
    averla (segno girato per le comprate). Solo prezzi: niente funding né spese.
  - **Giudizio**: a 40 casi serve un vantaggio medio di almeno +1% a caso, t almeno 2 e almeno il 55% dei casi dalla parte giusta; dai 15 casi si può passare prima con la soglia più alta dei fatti gravi (`soglia_t_anticipata`); a 80 casi senza esito la
    misura si ferma. Se serve, diventa una prova con regole nuove e il revisore: non cambia F5, né il paper, né i demo.
  - Script: `research/miglioramenti/misure_f5/ombra_fatti_gravi.py` (lo chiama anche `folla_avanti.py` il lunedì); uscite `ombra_fatti_gravi.md` e `ombra_fatti_gravi_pesi.json`.

## Domande aperte che non sono mie

* A25: lista completa dei pesi del paper F5 e script di parità di F5 (gate2, domanda 2); A19: prezzi di esecuzione per ordine (gate2,
  domanda 3); A24: LITUSDT e le altre monete sul conto vero (gate2, domanda 4). Servono richieste alla macchina e uno script del revisore.
* Revisione di F5 sulla configurazione finale (allocatore, punto 3): manca.

## Diario delle voci

### Voce 1, prima lettura (15 dicembre 2026)
Paper F5 contro ricerca F5 al 200% a limite, 5 settimane complete (lunedì 26 ottobre - 30 novembre), dalle 82 istantanee del bot in
`ops/results/*stato*.md` e da `avanti_settimane.csv` (m = 1). Dettaglio: `research/miglioramenti/misure_f5/f5_paper_contro_ricerca.csv`.
* Composto: **paper +15,63%, ricerca +17,41%** (−1,8 punti in 5 settimane). Per settimana, paper meno ricerca (punti): +0,08, −0,16, +1,01,
  −1,23, −1,25.
* **Spese**: paper 0,084 punti contro 0,208 della ricerca (il paper paga meno: nessuna prova di A19 in queste settimane). Il ritardo sulle
  candele a 1 ora segnalato dalla prova 174 (anomalia 1) fa ripiegare a mercato le spese della ricerca nelle settimane del 16 e 23 novembre:
  la ricerca può essere troppo cara.
* **Funding pagato** (negativo = incassato): paper −5,56 punti, ricerca −4,95: il paper incassa di più (+0,6).
* Quindi la differenza di −1,8 punti viene dal prezzo (settimane del 16 e del 23 novembre), non da spese né funding. Coerente con una
  moneta in più nel lato lungo del paper (A25), non provato.
* **Non risolto**: A19 il 14 dicembre (29,76 contro 18,18, 0,24% del conto) cade nel primo lunedì al 300%, con il salto 200%→300% e senza
  una ricerca di confronto; si rilegge dopo il lunedì 21 dicembre. Il passo dopo: rifare la ricerca di F5 al 300% per le settimane dal 30
  novembre (motore della prova 174) e confrontare spese e prezzo per moneta.

### Voce 3, misura sul periodo di sviluppo (15 dicembre 2026)
Script `research/miglioramenti/misure_f5/voce3_settimane_stop.py`, serie in `voce3_serie_sviluppo.csv`; 209 settimane, 4 gen 2021 - 30 dic 2024, solo
chiusure di fine settimana (non le ore). F5 al 300% da `risultati_centosettantaquattresima/settimane_A_senza_stop.csv.gz`; F5 neutra da
`risultati_ventiquattresima/settimane_F5N.csv.gz` (prova 86) moltiplicata per 1,5 (approssimazione: le spese non sono riscalate).
* Nello sviluppo F5 al 300% ha 2 stop (8 feb 2021, 8 gen 2024). Settimane che li hanno causati: 8 feb 2021 F5 −19,6% contro neutra +0,1%;
  dicembre 2023 (settimane 4, 11, 18 dic) F5 −7,8/−5,4/−15,7% contro neutra −5,8/−7,1/−10,0%. Peggior settimana: 26 feb 2024 F5 −22,0%
  contro neutra −15,0%.
* Discesa a fine settimana: F5 300% −38,5%, neutra 300% **−27,1%**; settimane sotto −10%: 4 contro 1; sotto −35% (stop): F5 1 (con le sole
  chiusure), neutra 0. Nelle 10 settimane peggiori di F5: media −12,0% contro −8,0% della neutra.
* Costo: composto 3.008% contro 2.770% (−8%); correlazione settimanale 0,91.
* Limiti: la neutra è F5N della prova 86 (dal 24 ottobre non cambia), il vantaggio può venire da pochi episodi (come per G1N, audit del 29
  ottobre): dentro lo sviluppo i due stop sono due soli episodi; periodo chiuso non toccato.
* Esito: la misura **non chiude la voce**: la neutra evita entrambi gli stop e taglia la discesa di 11 punti per 8% di composto, ma su soli
  due episodi. Se la sessione principale vuole la variante, servono le regole scritte in un file nuovo (non scritte: aspetto il via).

* 30 dicembre 2026 (prova 338, regole scritte, **non calcolate**: `TRECENTOTRENTOTTESIMA.md`): nel 2021-2024, in 59 lunedì su 208 meno di 5 vendute sono in discesa, il filtro sulle vendute di F5 con la tendenza si spegne e il 91% del peso venduto è su monete che salgono (conteggio, `miglioramenti/misure_f5/conta_338.json`). Tre varianti: quel peso va su Bitcoin ed Ether venduti; accanto alle originali.
* 30 dicembre 2026 (prova 338 calcolata, 2021-2024): **non migliora**. Spostare su Bitcoin ed Ether le vendute che salgono rende le settimane brutte molto meno brutte (media da -8,6% a -4,4/-2,4% su F5TB), ma peggiora Sharpe e discesa in tutte e tre le versioni e fa peggio di monete scelte a caso (B e C). Numeri: `RISULTATI_TRECENTOTRENTOTTESIMA.md`.

### Dati freschi (31 dicembre 2026, backlog P74): quante volte si è deciso in ritardo o con dati vecchi
Script `research/miglioramenti/misure_f5/dati_freschi.py` (elenco in `dati_freschi.csv`), sulle risposte della macchina in `ops/results/`, 24 ottobre - 31 dicembre.
* **302 decisioni viste nei registri (12 conti): 300 eseguite entro 25 minuti dalle 00:00.** Le 2 tardi sono prime accensioni (demo il 24 ottobre, F5 con la
  tendenza solo sulle comprate il 28 dicembre). F5: 10 lunedì su 10, al massimo al minuto 23. G1: 65 giorni su 69 nei registri (25 ottobre e 13-15 novembre non coperti).
* 430 letture dello stato: nessuna con l'ultimo ribilancio indietro. Nessun «regolamento delle 00:00 non pubblicato», nessun ribilancio rimandato, nessuno scarico
  fallito dei paper. **Costo misurato del ritardo: zero** (non c'è stato nessun caso).
* Dal codice (`bot/portafoglio/f5.py`): una moneta senza la candela di domenica esce dall'universo, quindi il caso della prova 338 (tutti i dati di un giorno prima)
  non può succedere sui prezzi. Un bot fermo il lunedì comprerebbe tardi, con i dati giusti: è un ritardo diverso da quello della prova 338, che non lo misura.
* **Un buco silenzioso, mai visto finora:** se la richiesta del funding di una moneta fallisce tre volte, `_funding_giorni` dà un elenco vuoto e `funding_7` dà **0**
  (un segnale che sembra vero), non «manca». Il giro si ferma solo se le monete così sono più del 10%. Vale anche per i conti che eseguono la decisione del paper
  (secondo demo, conto vero). Correzione proposta (percorso degli ordini: sessione principale e live-path-reviewer): richiesta fallita = segnale mancante e moneta
  contata fra le «mancanti» (o ribilancio rimandato se è una moneta già in portafoglio).
* Limite: si vede solo quello che è finito nei registri richiesti; le prime settimane al 300% e un guasto lungo della macchina non ci sono mai stati.

### La leva che cresce da sola dentro la settimana: prova 381, regole scritte (2 gennaio 2027, giro delle 08:20)
Fatto di partenza: F5 al 300% arriva a posizioni per 7,19 volte il conto, 53 ore oltre 5 volte (`audits/repro/lordo_soglie_2027-01-01.txt`). Regole in `research/programma7/TRECENTOTTANTUNESIMA.md`
(A limite a 4/3 del nominale tutto in proporzione, B prima il lato più grosso, C ogni giorno solo in giù; basi F5 e F5TB, 300% e 200%). Nessun calcolo. Prova non vergine (357, 287): scritto nel file.
Da committare e far verificare prima del calcolo.

### Prova 381 calcolata sul 2021-2024 (2 gennaio 2027, prima di ogni revisione)
Cancello zero esatto. Punti di «Quando passa»: A e B tutti sì su F5 e F5TB; C tutti sì su F5, no su F5TB (punti 4 e 6). Secondo le regole vale A. Al 300%: F5 125,5% contro 127,8% l'anno con A, discesa −46,4% contro −45,0%,
stop 2 contro 1, lordo massimo 6,44 contro 4,12; F5TB 208,3% contro 215,5%, discesa −42,0% contro −37,2%, stop 3 contro 2. Quasi tutto nella settimana dell'8 febbraio 2021. Minuti del prezzo scambiato, non del mark.
File: `research/programma7/risultati_trecentottantunesima/` (`tabella.txt`, `punti.json`, `episodi.json`, `letture.txt`). Serve il revisore; il 2025-2026 è chiuso.
