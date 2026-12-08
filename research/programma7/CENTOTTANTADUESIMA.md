# Prova 182 (WF) — la combinazione di indicatori migliore di ogni moneta, scelta di nuovo ogni mese

Regole scritte l'8 dicembre 2026 dalla sessione principale, **prima di ogni calcolo** (nessun prezzo, nessun segnale, nessun risultato
guardato; guardati solo il registro e i file delle regole). **Idea del proprietario** (8 dicembre: «hai provato a combinare diversi tipi
di indicatori con diverse configurazioni per le varie singole crypto?»). La esegue strategy-researcher (prima in modalità verifica); se
promettente, il giudizio lo dà backtest-auditor.

## In cosa è diversa da quello che c'è già
* **Campagne per moneta di ottobre** (protocolli 3-4, `research/campagne/*USDT`, 20 monete, 1.048 varianti): combinazioni di indicatori
  scelte per ogni moneta **una volta sola** sul passato e provate su un pezzo tenuto da parte; un solo candidato (BTC, V-020), perso sui
  dati mai visti (`research/vault/BTC51_risultati.md`: −0,007 R dopo i costi).
* **Prova 149** (1:1:1, 10 monete, 60 combinazioni) e **prova 46** (17 strategie di TradingView, 34 varianti): **valori fissi**, uguali
  per tutto il periodo; **prova 1** (9 famiglie a 15 minuti, 1 e 4 ore) e **prova 3** (28 indicatori uniti fra le monete): stesso limite.
* **Mai provato** (`--cerca walk`, `riottim`, `ottimizz`, `ogni mese la`: nessuna prova): **ogni mese, per ogni moneta, si sceglie di
  nuovo la combinazione che ha reso di più nei mesi prima e la si usa solo nel mese dopo**. È quello che fa un trader che adatta gli
  indicatori a ogni moneta e li cambia quando smettono di funzionare; ed è il modo onesto di provarlo: ogni mese di risultato è fuori dal
  pezzo usato per scegliere.
* Dubbio dichiarato: tutte le prove sugli indicatori a 1 ora, 4 ore e 1 giorno sono finite sotto i costi; scegliere ogni mese la migliore
  può inseguire il rumore. Probabilità di riuscita detta onestamente: circa 3-5%.

## I dati (tutti già raccolti)
Candele del perpetuo di Binance (`research/programma6/esecuzione.py`, `ore_di`: candele a 1 ora; le 4 ore unendo 4 candele a 1 ora che
iniziano alle 00, 04, 08, 12, 16, 20 UTC; la candela giornaliera inizia alle 00:00 UTC); il pannello giornaliero (`research/programma6/
seconda.py`, `PANNELLO`) per l'universo e il volume; il funding vero (`funding_giorni`, `fonti_funding`). Niente dati nuovi.

## L'universo
Come la prova 171: ogni mese, con i soli dati di prima, **le 30 monete con il volume medio in USDT più alto nei 90 giorni prima del primo
giorno del mese**, esclusi stablecoin e contratti che non sono monete (`tipi_contratto`), e con almeno 60 giorni di candele prima del mese.
Una moneta entra nella scelta del mese solo se ha candele per tutta la finestra di scelta (sotto: 12 o 6 mesi); se no resta ferma quel mese.

## Il catalogo (fisso, 24 combinazioni per intervallo, 3 intervalli: 72 per moneta)
Ogni combinazione dà, alla chiusura di ogni candela, una posizione voluta in {−1, 0, +1}; gli indicatori usano solo le candele chiuse.
Intervalli: **1 ora, 4 ore, 1 giorno**.
1. **Incrocio di medie** (esponenziali, sui prezzi di chiusura): +1 se la veloce sta sopra la lenta, −1 se sotto. Coppie (9, 21), (20, 50),
   (50, 200). → 3
2. **Rottura del canale** (Donchian): +1 alla chiusura sopra il massimo delle N candele prima, −1 sotto il minimo; si tiene finché non
   arriva la rottura opposta. N = 20, 55. → 2
3. **Supertrend** (ATR 10, moltiplicatore 3): +1 sopra la linea, −1 sotto. → 1
4. **MACD** (12, 26, 9): +1 con l'istogramma sopra 0, −1 sotto. → 1
5. **Momento**: segno del rendimento delle ultime N candele. N = 20, 60. → 2
6. **RSI contro gli eccessi**: RSI 14 sotto 30 → +1 fino a RSI sopra 50; sopra 70 → −1 fino a RSI sotto 50. → 1
7. **Bollinger contro gli eccessi** (20, 2): chiusura sotto la banda bassa → +1 fino alla media di 20; sopra la banda alta → −1 fino alla
   media. → 1
8. **Tendenza + richiamo**: sopra la media esponenziale di 200 e RSI 14 sotto 35 → +1 fino a RSI sopra 55; sotto la media di 200 e RSI 14
   sopra 65 → −1 fino a RSI sotto 45. → 1
9. **Tendenza + conferma del MACD**: +1 se sopra la media di 200 **e** istogramma del MACD sopra 0; −1 se sotto la media di 200 **e**
   istogramma sotto 0; 0 negli altri casi. → 1
10. **Rottura con il volume**: rottura del canale di 20 (come il 2) solo se il volume della candela è oltre 1,5 volte la media delle 20
    prima; si tiene fino alla rottura opposta del canale di 20 (che non chiede il volume). → 1
11. **Ognuna delle 12 qui sopra anche «solo lunga»**: le posizioni −1 diventano 0. → 12

Totale: 12 + 12 = 24 combinazioni per intervallo.

## La scelta di ogni mese (il cuore della prova)
Il primo giorno di ogni mese, alle 00:00 UTC, per ogni moneta dell'universo e per ognuna delle 72 combinazioni, si calcola il **rendimento
netto** (dopo spese, scarto e funding, come sotto) che la combinazione avrebbe dato da sola su quella moneta nella **finestra di scelta**
(i mesi interi subito prima). Il punteggio è lo **Sharpe dei rendimenti giornalieri netti** della finestra. Si sceglie la combinazione con
il punteggio più alto; **se il punteggio più alto è 0 o meno, la moneta resta ferma quel mese**. A pari punteggio vince quella che viene
prima nel catalogo (prima l'intervallo più lungo: 1 giorno, poi 4 ore, poi 1 ora).
Il mese dopo si opera la combinazione scelta: la posizione del primo istante del mese è quella che la combinazione vuole alla chiusura
dell'ultima candela del mese prima (lo stato degli indicatori continua, non riparte). L'ultimo giorno del mese la posizione resta aperta e
passa alla scelta nuova: se la combinazione nuova vuole la stessa posizione non si paga niente, se no si paga il cambio.

## Le 2 varianti (fisse)
* **A**: finestra di scelta di **12 mesi**.
* **B**: finestra di scelta di **6 mesi**.

## Il portafoglio
Ogni moneta pesa **1/30 del capitale** (lungo o corto secondo la posizione); il resto è contanti; esposizione lorda al massimo 100%.
Il capitale si ricalcola ogni giorno alle 00:00 UTC (i pesi tornano a 1/30 del capitale di quel momento; il ribilanciamento paga le spese
solo sulla parte che cambia).

## Esecuzione e costi
Il segnale alla chiusura di una candela si esegue all'apertura della candela dopo, a mercato. 0,05% a mercato per lato (0,02% a limite non
provato), scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre, funding vero alle ore in cui si regola per le posizioni aperte (confermati il 7
novembre). Gli stessi costi valgono nel calcolo del punteggio della finestra di scelta.

## Il controllo (non conta nel conto delle prove)
**C**: ogni mese, per ogni moneta, una combinazione **a caso** fra le 72 (senza la regola «ferma se il punteggio è 0 o meno»: la
combinazione a caso si opera sempre), finestra non usata; 20 estrazioni, seme 18200+n. La media delle 20 è il controllo. **Per A (e
per B): rendimento l'anno della variante meno quello di C almeno la metà del rendimento l'anno della variante, con la variante positiva**: se no, la
scelta non aggiunge niente al caso.

## Periodo e conto
Le candele a 1 ora partono quando partono nei dati; il primo mese operato è il primo con 12 mesi di candele per almeno 20 monete
dell'universo (per A e per B lo stesso mese, così si confrontano sugli stessi mesi), fino all'ultimo mese intero nei dati. **1 famiglia
nuova, 2 varianti (A, B): 346 → 348.**

## Esame e criteri
Esame in vigore (`research/programma6/ASTICELLA.md`, sezione 7, `asticella.esame`) sulla serie settimanale netta. **In più:**
* il controllo C qui sopra;
* **correlazione con G1** sugli stessi giorni (`risultati_capitale_finale/giorni_G1_G1.csv.gz`, colonna
  `capitale_inizio_giorno_senza_stop`), Sharpe dopo G1 e dopo F5 (intercetta con t da 2), miscela 50/50 con G1;
* quante volte cambia la combinazione scelta (per moneta e in totale), quali famiglie e quali intervalli vengono scelti più spesso, quanti
  mesi-moneta restano fermi;
* il risultato per anno e il lato lungo e il lato corto separati;
* il confronto 2021-2023 contro 2024-2026.

## Cosa si consegna
`research/programma7/centottantaduesima.py`, `RISULTATI_CENTOTTANTADUESIMA.md` (tabella A, B e C con rendimento l'anno, discesa più grande,
Sharpe, anni positivi, t robusto, probabilità che non sia fortuna, correlazioni; le scelte più frequenti), `risultati_centottantaduesima/`
con `settimane_A.csv.gz` e `settimane_B.csv.gz` (colonna `netto`, indice in giorni come le altre prove) e le scelte mese per mese;
ogni variante e ogni estrazione di C in `research/trials/`. A schermo al massimo 20 righe.

## Riga del registro proposta
`182: WF: la combinazione di indicatori migliore di ogni moneta scelta di nuovo ogni mese (idea del proprietario dell'8 dicembre): 24
combinazioni a 1 ora, 4 ore e 1 giorno (medie, canali, Supertrend, MACD, momento, RSI, Bollinger, tendenza con richiamo o conferma,
rottura con il volume; anche solo lunghe), le 30 monete più scambiate, ogni mese la migliore dei 12 (A) o 6 (B) mesi prima dopo i costi,
operata nel mese dopo; controllo con la combinazione a caso.`

## Letture chiuse dalla verifica (8 dicembre 2026, prima di ogni calcolo)
La verifica di strategy-researcher trova le regole eseguibili; le letture qui sotto si fissano prima del calcolo e non si cambiano dopo.
1. **Il volume della combinazione 10**: si legge dai file di Binance (colonna `volume`) con la stessa unione di `ore_di` (barre del programma
   6 più file mensili), copiata nel file della prova senza toccare i caricatori. La combinazione resta nel catalogo.
2. **Funding e confine delle ore**: come la prova 171: il regolamento delle `ts` va alla posizione tenuta nell'ora che finisce a `ts`; chi
   entra esattamente a `ts` non paga, chi esce esattamente a `ts` paga; regolamenti veri (`seconda._regolamenti`), in frazione del nominale.
3. **Segnale e posizione**: il segnale alla chiusura della candela k vale dall'apertura della candela k+1 per tutta quella candela (4 ore e
   1 giorno si espandono in ore); rendimento da apertura ad apertura; costo di un cambio `|Δposizione| × (0,05% + scarto)`, quindi da +1 a
   −1 costa il doppio.
4. **Il ribilanciamento delle 00:00**: dentro il giorno il nominale resta 1/30 del capitale di inizio giorno; alla mezzanotte si pagano le
   spese sulla parte che cambia per via del capitale (`|rendimento del giorno del portafoglio| × peso × costo`) solo sulle posizioni che
   restano; i cambi di segnale pagano già il loro costo intero.
5. **Il punteggio della finestra**: Sharpe dei rendimenti giornalieri netti della combinazione fatta correre da sola e senza interruzioni
   su tutta la storia, preso sui giorni della finestra (costi dei cambi, funding e scarto dentro; il costo del primo ingresso solo se cade
   nella finestra). A pari punteggio vince la combinazione prima nel catalogo (prima 1 giorno, poi 4 ore, poi 1 ora).
6. **La finestra**: 12 (o 6) mesi interi di calendario prima del primo del mese; nessuna finestra più corta: una moneta con meno storia
   resta ferma.
7. **Primo e ultimo mese**: il primo è il primo con 12 mesi di candele per almeno 20 monete dell'universo; l'ultimo è l'ultimo mese intero
   con le candele dell'archivio mensile di Binance per tutti i giorni (si fissa dai dati e si scrive nel rapporto).
8. **La serie settimanale `netto`**: dai giorni con il capitale composto ogni giorno; la settimana (da lunedì 00:00) è il composto dei suoi
   giorni e conta solo se ha tutti i 7 giorni dentro il periodo.
9. **Il controllo C**: per ogni moneta e mese una delle 72 combinazioni estratta in un ordine fisso (mese, poi moneta in ordine di colonna),
   seme 18200+n con n da 1 a 20; si opera sempre.

## Nota dopo il calcolo (8 dicembre 2026, sessione principale)
I totali scritti nel catalogo erano sbagliati: la lista ha **14** indicatori per intervallo (3 medie, 2 canali, Supertrend, MACD, 2 momenti,
RSI, Bollinger, richiamo, conferma, volume), quindi 28 per intervallo e **84** per moneta, non 24 e 72. strategy-researcher ha eseguito la
lista com'è scritta (84). La lista non è stata cambiata dopo il calcolo; si corregge solo il conto. Le 32 monete dell'universo senza
candele a 1 ora nei dati ricostruiti (58 mesi-moneta su 1.860) restano ferme, come scritto nel rapporto.
