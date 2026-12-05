# Revisione separata: la leva 1,5 sulla miscela del conto demo delle azioni (Alpaca, soldi finti)

Revisore del percorso degli ordini, 5 dicembre 2026. Area azioni (`stock/`), non le crypto. Nessun file del repository toccato oltre a
questo; niente commit. La memoria del revisore (`reviews/INDEX.md`, `reviews/REVIEW_LOG.md`) non è aggiornata: è dell'area crypto e il
blocco delle aree (`AREE.md`) non la lascia scrivere da questa sessione.

## Riepilogo e verdetto

**APPROVE per il commit** (nessun problema Bloccante, nessun Alto). La leva entra solo dove deve (gli ordini della sera e quelli della
banca centrale, attraverso `esposizione`); con gli stati validi il tetto di sicurezza non scatta mai; quando scatta il giro si ferma prima
di mandare ordini nuovi e senza salvare lo stato; la prima sera porta gli ordini attesi (circa +50%). Test: 13 passati in
`stock/tests/test_avanti.py`, 537 passati in tutto `stock/tests`.

Restano un problema **Medio** (AZ1: il margine di giornata del conto condiviso; con il mercato calmo, nei giorni della banca centrale,
l'ingresso della prova 45 può essere rifiutato per mancanza di potere d'acquisto; e il testo di `MISCELA.md` sul margine di giorno non è
esatto) e quattro **Bassi** (AZ2-AZ5). Secondo le regole del repository (4 dicembre) Medi e Bassi non fermano il commit: vanno nel backlog.
Consiglio di correggere nello stesso commit le frasi di `MISCELA.md` di AZ1 e AZ4 (poche righe di testo).

## Oggetto

* Branch `claude/brave-albattani-1b12fv`, modifica **non committata** sopra `09078fff`. Impronte (md5, prime 8 cifre): `miscela.py`
  7aee8e1f, `test_avanti.py` a4c97e94, `MISCELA.md` 13a61fe9, `STATO.md` 1e919d75. Il commit va confrontato con queste.
* File toccati: `stock/avanti/miscela.py` (+`LEVA = 1.5`, +`ESPOSIZIONE_MASSIMA`, `esposizione` per la leva con il controllo, testo della
  Plancia), `stock/tests/test_avanti.py` (leva, massimo, due stati rotti), `stock/avanti/MISCELA.md`, `stock/STATO.md`.
* Rilascio: il lavoro `.github/workflows/azioni_miscela.yml` fa il checkout del branch (riga 37) ogni mezz'ora dal lunedì al venerdì;
  un commit è già il rilascio.
* Invarianti coinvolti: esposizione massima della miscela (era 114% del capitale virtuale, diventa 171,5%); margine del conto demo
  condiviso con la prima candela e la prova 45.

## Cosa ho eseguito davvero

* `python3 -m pytest stock/tests/test_avanti.py -q`: **13 passed in 0,36 s**. `python3 -m pytest stock/tests -q`: **537 passed, 4 avvisi,
  160 s**, nessun fallimento.
* `prove.py` nella cartella di lavoro (funzioni pure, nessuna chiamata ad Alpaca, nessun file scritto):
  P1 tutti gli stati validi (banca centrale 0 o 1; ampiezza 0, 0,49 o 0,98; calma da 0 a 1,5 a passi di 0,01 più 1,5, 0,5065, 0,3342 sui
  due fondi): nessun errore, massimo 1,715 = il tetto. P2 stati rotti che passano (AZ2). P3 la prima sera e la banca centrale con lo stato
  di oggi e tre prezzi ipotetici. P4 `cosa_fare` nelle ore da oggi a mercoledì. P4b «rifai_sera» nel fine settimana. P5 `sera` con il tetto
  che scatta (funzioni del conto sostituite): chiamate prima dell'errore `parti`, `cancella_ordini`, `ordini_aperti`; mai `manda`,
  `scrivi_stato`, `annota`.
* `margine.py` nella cartella di lavoro: stima del margine con le formule pubblicate da Alpaca (notte: 2 volte l'equity; giorno: 4 volte
  l'equity di ieri meno il margine di mantenimento delle posizioni tenute la notte), con mantenimento al 25% e al 30%.
* Cartella di lavoro: `/tmp/claude-0/-home-user-agentic-trading-system/55688ced-bd2e-59dc-8673-d3e30f31b49e/scratchpad/revleva/`.

**Non verificato** (niente chiavi di Alpaca, conto non chiamato): le quantità vere di oggi (32 SPY e 32 QQQ le ho dedotte dal diario:
37 − 5 e 34 + 3 − 5); i prezzi di lunedì; se il demo di Alpaca controlla il potere d'acquisto di giornata all'invio, con quale
mantenimento per SPY e QQQ, e a che ora lo ricalcola; se il demo addebita gli interessi del prestito.

## Checklist A–F (adattata all'area azioni)

### A. Limiti fissi e interruttori
* Limiti fissi delle crypto (`bot/risk/hard_limits.py`): NON APPLICABILE (diff solo in `stock/`).
* La leva e il tetto sono costanti nel codice (`miscela.py:36-37`), non configurazione, variabili d'ambiente o Firebase: **OK**. Il test
  inchioda la leva (`test_avanti.py:93`, `LEVA == 1.5`): è lui la vera guardia contro un cambio della leva, perché il tetto è calcolato
  dalla leva stessa (AZ2).
* Parametri dalla dashboard: NON APPLICABILE (la miscela non legge parametri dalla Plancia).
* Interruttore: togliere `stock/avanti/miscela_accesa` ferma gli avvii (`azioni_miscela.yml:45-52`), non chiude le posizioni; la chiusura
  resta a mano dal sito di Alpaca. Invariato: **OK** per il demo (vedi Decisioni, punto 2).

### B. Ordini
* Quantità intere (`miscela.py:85`), ordini a mercato senza prezzo: **OK**.
* Nome unico riusato nei tentativi: sera `miscela-sera-{giorno}-g-{titolo}`, banca centrale `miscela-fed-{tipo}-{giorno}-{titolo}`
  (`miscela.py:217`, `:230`, `:326`); un doppione si riconosce per nome (`:240-251`); gli ordini di questa sera già mandati non si
  cancellano né si rimandano (`:292-297`): **OK**, nessuna ripetizione con un rifiuto parziale (domanda 4 sotto).
* Niente scoperto: `voluto >= 0` perché un'esposizione negativa ferma il giro (`:76`): **OK**.
* La leva entra **solo** in `esposizione` (`:75`), usata in `sera` (`:297`) e in `fed` (`:325`); nient'altro la legge (cercato in tutto
  `stock/`); il capitale virtuale resta 100'000 (`conto.py:25`): **OK**.
* Margine del conto: assunto, non controllato (`conto.py:174` legge `multiplier` e `buying_power`, nessuno li usa): **PROBLEMA** Medio, AZ1.
* Stop per posizione: NON APPLICABILE (strategia a portafoglio su due fondi; nessuno stop sulle perdite della miscela: Decisioni, punto 2).

### C. Stato e resilienza
* Posizioni e ordini letti da Alpaca a ogni giro (`:185-190`), mai dai file: **OK**.
* Decisioni su chiusure di giornata, con il controllo della data dell'ultima barra (`:268-270`): **OK**, invariato.
* Errori: un ordine rifiutato ferma il giro senza salvare (`:300-302`, `:327-328`); un avvio dopo riprova; finestra della sera fino alle
  9:15 (`:123`), ingresso della banca centrale entro 20 minuti (`:105`): nessun tentativo infinito: **OK**.
* Plancia (Firebase) che non risponde: `pubblica` non lancia mai (`:427-428`): **OK**.
* Il tetto: superato, il giro si ferma con `ValueError` prima di `manda` e di `scrivi_stato` (provato, P5), ma dopo aver cancellato gli
  ordini vecchi della miscela (`:292` prima di `:297`): **OK** nei fatti, testo da precisare (AZ2).

### D. Separazione fra demo e conto vero
* L'indirizzo del conto è fisso sul demo (`avanti.py:28`, `stock/dati/alpaca.py:22`); nessun indirizzo del conto vero nel codice: **OK**.

### E. Segreti
* Nessun segreto nel diff; le chiavi arrivano dai segreti di GitHub (`azioni_miscela.yml:63-69`): **OK**.

### F. Test
* La modifica è coperta per `esposizione` (leva, massimo, due stati rotti). Manca un test che `sera` e `fed` si fermino senza ordini e
  senza salvare quando il tetto scatta (l'ho provato a mano, P5): Basso, in AZ2.

## Le sette domande della richiesta

1. **Dove entra la leva**: solo in `esposizione` (`miscela.py:75`), quindi negli ordini della sera (`:297`) e della banca centrale
   (`:325`), in nessun altro posto. Confermato.
2. **Il tetto**: il valore è giusto (1,5 × 2 × 3,43 / 6 = 1,715). Con gli stati validi non scatta mai (P1: massimo esatto 1,715; la
   tolleranza di 1e-9 basta). Dove scatta, nessun ordine nuovo e nessuno stato salvato (P5); prima però si cancellano gli ordini vecchi della
   miscela (innocuo: nessuna esposizione nuova). Controlla solo la somma: uno stato rotto su un fondo solo passa (AZ2).
3. **Soglie dopo la leva**: la regola della calma (`:277`, |q − vecchia| × 0,98 > 0,10) resta sulla quota della regola, come prima: giusto
   («le regole non cambiano»); una calma che passa la regola dà ora un ordine di almeno 0,15 di un sesto, sempre sopra la soglia degli
   ordini. La soglia degli ordini (`:87`) resta il 10% di un sesto senza leva, cioè il 6,7% di una parte con la leva: un po' più di
   ritocchi. Sopra il 100% di esposizione i ritocchi della sera comprano dopo le salite e vendono dopo le discese (AZ5). Comportamento
   sensato.
4. **Margine**: la notte sta dentro (massimo 167'715 contro 192'380 di margine della notte, 1,74 volte l'equity), se la prima candela e la
   prova 45 non hanno posizioni rimaste. Di giorno il margine non è «quattro volte l'equity»: è quattro volte l'equity meno il mantenimento
   della miscela tenuta la notte; con il mercato calmo, nei giorni della banca centrale, non basta per la prova 45 (AZ1). Un rifiuto per
   margine: `manda` scrive «RIFIUTATO», il giro finisce in errore, lo stato non si salva, il giro dopo manda solo il titolo che manca
   (`:296-297`; nella banca centrale il titolo già eseguito ha la differenza a zero o sotto soglia). Nessuna ripetizione. Il caso parziale
   (SPY sì, QQQ no) lascia un fondo con la leva e l'altro senza fino al giro che riesce, o fino alla sera dopo. Se Alpaca aveva accettato
   l'ordine e poi l'ha rifiutato, quel nome resta occupato e la sera si chiude solo il giorno dopo con un nome nuovo (invariato da prima).
   Nella banca centrale, se l'ingresso resta a metà oltre i 20 minuti, la parte comprata si rivende all'apertura del giorno del comunicato
   invece che alle 13:59 (invariato da prima, più probabile con la leva).
5. **Valore virtuale e interessi**: la miscela prende «tutto il resto» dell'equity (`conto.py:143-144`): gli interessi, se il demo li
   addebita, finiscono nella miscela, ed è giusto perché solo lei tiene posizioni la notte. Il prestito vero però c'è solo quando le
   posizioni della notte superano l'equity del conto (oggi con la leva circa 68'000 contro 96'000: nessun prestito); la misura 85 lo fa
   pagare sempre su metà del capitale. **La prima candela non viene bloccata**: entra per prima (9:45) e anche nel caso peggiore il margine
   di giornata (circa 183'500) copre i suoi 96'400. Chi può restare fuori è la prova 45, che entra per ultima (30 minuti prima della
   chiusura, `gamma.py:35`).
6. **La prima sera** (P3, P4): fino a lunedì sera il giro dice «la sera è già fatta». Lunedì 7 dopo le 19:01 di New York: nessuna
   decisione nuova (stessa settimana e stesso mese dello stato), solo la leva: SPY da 32 a circa 48 e QQQ da 32 a circa 48 (+14..+19 a
   seconda dei prezzi, cioè +44..+59%), circa 67'000 dollari, all'apertura di martedì 8. **Da sapere**: martedì 8 è la vigilia del
   comunicato del 9 dicembre (`stock/dati/fomc.py`): alle 14:00 la banca centrale compra con la leva circa +32 SPY e +37 QQQ, fino a circa
   115'000 dollari tenuti la notte (1,2 volte l'equity del conto); mercoledì alle 13:59 rivende fino a circa 48 e 48. Stime sul margine di
   quei giorni: tutto dentro (martedì 331'000 di margine di giornata contro 266'000 usati; mercoledì 246'000 contro 194'000, mantenimento
   al 30%).
7. **I testi**: Plancia, `MISCELA.md` e `STATO.md` sono giusti sui numeri (46% → 70%, 114% → 172%, 168'000, +208%, −21,7%, Sharpe 0,82
   contro 0,87). Non sono esatti: il margine di giorno «quattro volte l'equity» (`MISCELA.md:82`, AZ1); «fino a circa il doppio» (`:13`),
   «anche con la prima candela vuota la notte» (`:81-82`), «prima di qualsiasi ordine» (`:79`), il confronto in avanti (`:86`) (AZ2, AZ4);
   la data «dalla sera del 7 dicembre» è vera solo se il commit arriva prima delle 19:01 di New York di lunedì e nessuno lancia
   «rifai_sera» prima (AZ3).

## Problemi

**AZ1 — Medio. Il margine di giornata del conto condiviso non basta per la prova 45 nei giorni della banca centrale con il mercato calmo;
il codice non controlla il margine e il testo lo sopravvaluta.**
`miscela.py:75` (esposizione fino a 1,715 del valore virtuale), `conto.py:174` (margine letto e non usato), `gamma.py:290-296` (ingresso
al 98% di 100'000, per ultimo), `MISCELA.md:82`.
Scenario (stime, `margine.py`; equity 96'190, valore della miscela 97'793, mantenimento al 30%): con la calma a 1,5 su tutti e due i fondi
(volatilità sotto il 10,7% l'anno, frequente negli anni calmi) la miscela tiene la notte circa 119'800; il margine di giornata della vigilia
è 4 × (96'190 − 30% × 119'800) = circa 241'000, contro prima candela 96'400 + banca centrale 47'900 + prova 45 98'000 = 242'300: manca
circa 1'300. Il giorno del comunicato la miscela tiene la notte 167'700 e il margine di giornata scende a circa 183'500 contro 194'400:
mancano circa 10'900. La prova 45 entra per ultima: Alpaca la rifiuta, `gamma.entra` scrive «saltato: ordine d'ingresso non partito» e la
sua misura perde proprio i giorni della banca centrale (campione storto). Con mantenimento al 25% si sta dentro (+22'600); con la calma a
1,25 dentro di 3'400. In più: se una posizione della prima candela o della prova 45 resta aperta la notte (i casi «rimasta» esistono), con
la miscela al massimo si supera il margine della notte (167'700 + 98'000 contro 192'400).
Correzione suggerita alla sessione principale: (a) subito, nel testo: «di giorno il margine è quattro volte l'equity meno il mantenimento
delle posizioni tenute la notte; nei giorni della banca centrale con il mercato calmo può non bastare per la prova 45»; (b) martedì 8 e
mercoledì 9 leggere con il comando `controlla` il potere d'acquisto e quello di giornata, e guardare nel diario della prova 45 se c'è un
«rifiutato»; (c) nel backlog: prima degli acquisti, leggere il conto e fermarsi con un allarme se le posizioni della miscela dopo gli ordini
superano una frazione fissa dell'equity del conto (per esempio 1,8 volte) o se il potere d'acquisto non copre l'ordine più le altre due
strategie; oppure una scelta di Alessio (Decisioni, punto 1).

**AZ2 — Basso. Il tetto controlla solo la somma ed è calcolato dalla leva; gli ordini vecchi si cancellano prima del controllo.**
`miscela.py:37`, `:76`, `:292` contro `:297`. Provato (P2): calma SPY 3,0 e QQQ 0 con banca centrale 1 passa (SPY 1,225 contro un
massimo valido di 0,8575 per fondo); banca centrale 2 con la calma bassa passa (somma 1,666). Il valore mancante (NaN) invece ferma.
Un cambio della leva sposta anche il tetto: la guardia vera è il test `LEVA == 1.5`. Lo stato lo scrive solo il programma, quindi il
rischio è basso. Correzione: controllare i campi dello stato (banca centrale 0 o 1, calma fra 0 e 1,5, ampiezza 0, 0,49 o 0,98) e ogni
fondo sotto 1,5 × 3,43 / 6; calcolare l'esposizione prima di `cancella_ordini`; un test che `sera` e `fed` con uno stato rotto non chiamino
`manda` né `scrivi_stato`; in `MISCELA.md:79` «prima di qualsiasi ordine nuovo».

**AZ3 — Basso. «Rifai_sera» prima di lunedì sera farebbe partire la leva lunedì all'apertura; la data è scritta a mano.**
`miscela.py:337-345`, `:410-411`, `MISCELA.md:84-85`, `STATO.md:37-38`. Provato (P4b): con «rifai_sera» sabato il giro rifà la sera del 4
dicembre con la leva, ordini all'apertura di lunedì 7. Lo stesso se il commit arriva dopo le 19:01 di New York di lunedì: la data nei testi
e nella Plancia diventa falsa. Correzione: non lanciare «rifai_sera» fino a lunedì sera; se il commit slitta, cambiare la data.

**AZ4 — Basso. Testi non esatti in `MISCELA.md`.**
`:13` «fino a circa il doppio dell'esposizione del suo valore»: di giorno il conto arriva a circa 3,8 volte l'equity (96'400 + 98'000 +
167'700 su 96'190). `:81-82` «anche con la prima candela vuota la notte»: vale solo se la prima candela **e** la prova 45 non hanno
posizioni rimaste. `:86` «il confronto giusto è con 1,5 volte la miscela della prova 25 meno il prestito»: il demo ritocca solo sopra la
soglia, non ogni giorno, e paga gli interessi (se li paga) solo sul debito vero, sopra l'equity del conto; la misura 85 li fa pagare ogni
giorno su metà del capitale. Il confronto va fatto con gli interessi letti dal conto. Correzione: tre frasi.

**AZ5 — Basso (da sapere, non un errore). Sopra il 100% di esposizione i ritocchi della sera inseguono il prezzo.**
`miscela.py:85-88`, chiamata ogni sera (`:297`). Conto: al massimo (1,715) un movimento del 3% di tutti e due i fondi supera la soglia
(ordine di circa 1'840 contro 1'750) e la sera compra dopo una salita o vende dopo una discesa; oggi (0,70) serve circa il 15% e il
ritocco va nel verso opposto. È la leva costante che la misura 85 assume (costo stimato 0,02% l'anno), quindi coerente; va saputo
leggendo il diario.

## Invarianti modificati

* Esposizione massima della miscela: da 2 × 3,43 / 6 = 1,143 a 1,715 del capitale virtuale (`miscela.py:36-37`, `:75`), con il motivo nel
  codice e la decisione del proprietario del 5 dicembre registrata in `MISCELA.md` e `STATO.md`. Nuovo invariante: il tetto
  `ESPOSIZIONE_MASSIMA` (sulla somma, `:76`) e il test `LEVA == 1.5`.
* Nessun invariante delle crypto toccato (`bot/`, `firebase/` invariati).

## Decisioni per Alessio

1. Nei giorni della banca centrale con il mercato calmo la prova 45 può restare fuori per mancanza di margine (AZ1). Va bene così, o si
   mette un limite alla miscela rispetto al conto vero (per esempio le sue posizioni non oltre 1,8 volte l'equity del conto), o la prova 45
   passa a un conto demo suo?
2. La miscela con la leva non ha uno stop sulle perdite (la peggiore del passato con 1,5 è −21,7%, il mese peggiore −9,3%). Per il demo non
   serve; prima dei soldi veri sì: deciderne il livello.
3. Confermare sul sito di Alpaca (attività del conto, voce degli interessi) se il demo addebita gli interessi del prestito: se non li
   addebita, il demo mostra la leva più bella di come sarebbe con i soldi veri.

## Domande aperte

1. Il demo di Alpaca rifiuta gli ordini oltre il potere d'acquisto di giornata, e con quale mantenimento conta SPY e QQQ (25% o 30%)? Si
   legge con `controlla` martedì 8 e mercoledì 9 dicembre (stampa potere d'acquisto e potere di giornata).
2. A che ora Alpaca ricalcola il potere d'acquisto di giornata? Se una sera viene rifiutata alle 19:01 per margine già usato in giornata,
   un giro della notte riesce prima delle 9:15?
3. Il demo addebita gli interessi del prestito (le posizioni della notte oltre l'equity, per esempio la notte fra l'8 e il 9 dicembre)?
4. Il commit arriva prima delle 19:01 di New York di lunedì 7 dicembre? Se no, la data «dalla sera del 7 dicembre» nei testi e nella
   Plancia va cambiata.
5. Le quantità di adesso sono davvero 32 SPY e 32 QQQ (dedotte dal diario, non lette dal conto)? Il comando `ordini` le stampa.
