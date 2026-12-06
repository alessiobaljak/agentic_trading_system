# Prova 176 — Le regole dei trader, non le loro posizioni (idea 173, del proprietario del 6 dicembre 2026)

Regole scritte il 6 dicembre 2026 dal cercatore di idee, **prima di ogni calcolo**. Il proprietario: «guardando cosa fanno questi trader non
riesci a replicare le loro strategie? Senza fare copy trading sulla piattaforma».

## Il perché forte
* Idea del proprietario, e dato mai usato: le **operazioni passate** dei conti di Hyperliquid (ogni entrata e ogni uscita con ora e prezzo).
  Controllato con `--cerca fills` e `--cerca "regole ricavate"`: nessuna prova le usa. Noi abbiamo usato solo le **posizioni** ogni 4 ore
  (copia, 132; contrario, 135; giudice, 152; mappa, 151; bravura o direzione, 175). Le regole vere (quando entrano, su che monete) non sono
  mai state ricavate.
* Cosa è già fatto sui trader mandati dal proprietario (non si ripete): n. 2 (fiammate delle monete piccole: prove 75, 76, 104, tutte
  negative sul passato non toccato), n. 3 (Bitcoin contro il piccolo movimento: prova 77 e idea 43, barrate), n. 1 (livelli tondi e
  direzione a mano: prova 136, idea 37). Sono 3 conti, 178 + 118 + ~100 operazioni, scelti perché vanno bene: poco per ricavare una regola.
* È un lavoro da intelligenza artificiale: cercare in automatico la regola in migliaia di entrate e provarla su dati che la ricerca non ha
  visto. Nessuno studio classico lo fa su questi dati.
* **Onestà prima di cominciare** (probabilità di riuscita bassa, circa 3%): i conti grandi fanno spesso una scommessa di direzione (175);
  una regola ricavata può essere solo «vendere» o solo «comprare i cali» (momento o ritorno, fattori già noti). Per questo il progetto ha
  un cancello prima del conto e una costruzione che toglie la direzione.

## Dati e limiti (la documentazione ufficiale di Hyperliquid, verificata il 6 dicembre)
* `userFillsByTime` (conto, ora d'inizio): **al massimo 2.000 operazioni per risposta e solo le 10.000 più recenti di ogni conto**; si
  continua con l'ora dell'ultima come nuovo inizio. Gratis, senza chiave. `userFills`: solo le 2.000 più recenti. I pesi dei limiti di
  richieste non sono nella pagina letta: lo script legge `userRateLimit`, aspetta e riprende, e scrive su file ogni conto finito.
* Campi attesi (da confermare alla prima risposta, lo script si ferma se mancano): moneta, prezzo, quantità, lato, ora, direzione
  («Open Long», «Close Short»...), posizione di partenza, guadagno chiuso.
* **Conseguenza**: la storia arriva a ritroso solo fino alle ultime 10.000 operazioni. Un conto lento copre mesi; un conto veloce (bot,
  creatore di mercato) copre ore. Si tengono solo i conti con le 10.000 operazioni che coprono **almeno 30 giorni** e almeno 40 entrate
  (aperture di posizione) con durata di almeno 1 ora (le entrate e uscite entro 10 minuti sono mercato, non una regola da replicare).
* Chi: i circa 600 conti della mappa delle liquidazioni (`hyperliquid/liquidazioni_conti_*.json`) più i conti di `scelti_*.json`. **Non si
  sceglie per guadagno**: ma i conti con posizioni grandi sono già sopravvissuti, quindi il difetto dei sopravvissuti resta nei dati e
  si controlla fuori campione (sotto).
* Prezzi e funding delle monete: candele giornaliere e funding di Binance (`research/data/`, come le prove di G1); per i giorni da novembre
  gli stessi dati scaricati con lo script delle prove. Monete di Hyperliquid senza perpetuo di Binance: escluse dalla prova.

## Come si ricava la regola (automatico, una volta)
1. **Giorni di ricavo**: solo le operazioni dal **1° settembre 2026** in poi (la finestra comune a quasi tutti i conti; se un conto parte
   dopo, vale da lì). Nessun giorno della prova sui dati di Binance è in questa finestra.
2. **Le entrate**: ogni apertura (o aumento di oltre il 50% del valore) con durata della posizione di almeno 1 ora. Ogni entrata ha un
   lato (comprato o venduto), una moneta e un'ora.
3. **I controlli contro «vendere e basta»**: per ogni entrata si estraggono 5 momenti a caso **sulla stessa moneta, nello stesso conto,
   nelle stesse 4 settimane**, con lo stesso lato. Se il conto è sempre venduto, anche i controlli sono venduti: la direzione del conto
   si cancella e resta «perché proprio questa moneta in questo momento».
4. **Le caratteristiche** (solo da candele giornaliere chiuse **prima** dell'ora d'entrata, uguali nella prova su Binance): rendimento a
   1, 3, 7, 30 giorni; distanza dal massimo e dal minimo dei 30 giorni; volume degli ultimi 7 giorni sul volume dei 30; volatilità a 14
   giorni; funding medio dei 7 giorni; posizione della moneta nella classifica per volume (rango). Nessun'altra caratteristica.
5. **Il modello**: due regressioni logistiche semplici con penalità (una per le entrate comprate contro i loro controlli, una per le
   vendute), caratteristiche standardizzate. **Punteggio di una moneta in un giorno = logit(comprato) − logit(venduto)**: più alto =
   «un trader qui compra», più basso = «un trader qui vende». Niente alberi, niente profondità da scegliere.
6. **Cancello 1 (la regola esiste?)**: la metà casuale dei conti (seme fisso 176) serve a ricavare, l'altra metà è tenuta nascosta alla
   ricerca. Sui conti nascosti si misura se il punteggio separa le entrate dai controlli (area sotto la curva, AUC, intervallo con 1.000
   ricampionamenti per conto). **Se l'AUC nascosta non è sopra 0,55 con l'estremo basso sopra 0,50, la prova si ferma qui**: non c'è una
   regola comune da replicare (esito valido, resta nel registro come «no»). Se passa, il modello si rifà su tutti i conti e si congela
   (pesi scritti in `research/trader_copiati/regole_ricavate.json` **prima** di guardare un solo prezzo di Binance del test).

## La prova su Binance (solo se il cancello 1 passa)
* **Periodo**: dal 1° gennaio 2021 al 31 agosto 2026 (ricavo dal 1° settembre in poi: nessun giorno in comune). Dalle monete con perpetuo e
  almeno 90 giorni di storia, come F5 (`programma7/PRIMA.md`, stesso universo e stessi filtri di liquidità).
* **Segnale**: ogni giorno, alla chiusura UTC, punteggio di ogni moneta con i soli dati dei giorni chiusi; ordine all'apertura del giorno
  dopo.
* **Costruzione senza direzione**: comprato il quinto con il punteggio più alto, venduto il quinto più basso, pesi uguali, **somma dei pesi
  zero** (un dollaro comprato per ogni dollaro venduto). Quindi «vendere e basta» non può guadagnare.
* **Varianti (4, scelte prima)**: tenuta giornaliera o settimanale (1 o 7 giorni, ribilanciando ogni 7) × conti di ricavo: tutti, oppure
  solo quelli con guadagno chiuso positivo nelle 10.000 operazioni (i «bravi»; qui il difetto dei sopravvissuti c'è: serve a vedere se
  vale la bravura, non a promuovere la variante da sola). Nessun parametro si ritocca dopo.
* **Costi** (confermati dal proprietario): 0,05% a mercato per lato; scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre; funding vero. I
  cambi di posizione si pagano solo sulla parte che cambia.
* **Controlli (descrittivi, non contano nel conto)**: (a) stesso schema con un punteggio mescolato a caso 200 volte (la distribuzione dello
  Sharpe); (b) correlazione con F5 e G1 e quanto resta dopo F5 (regressione, intercetta con t); (c) i pesi del modello letti in parole
  (è solo il momento o il ritorno alla media? se sì, la prova è un fattore già noto e il verdetto lo dice).

## Il conto delle prove e l'esame
* **1 famiglia nuova, 4 varianti** (+4 al conto delle prove, 340 → 344 se il cancello 1 passa; se si ferma al cancello, +1). Probabilità
  di riuscita: circa 3%.
* Esame in vigore (`research/programma6/ASTICELLA.md`, sezione 7): Sharpe corretto da 0,80 con le famiglie, ogni anno positivo (2021-2026
  fino ad agosto), t da 3; in più t robusto, settimane efficaci e V simmetrica senza le bocciate, verdetto con
  `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` di `research/programma6/asticella.py`. In più, per questa prova: lo
  Sharpe dopo F5 (intercetta) positivo.
* Chi passa va da backtest-auditor, con la domanda scritta: «il guadagno è di un fattore già noto (momento, ritorno, funding)?».

## Il tempo che passa (in avanti, senza costo)
Dal cancello 1 in poi lo script `regole_trader.py` si riesegue ogni lunedì sulle operazioni nuove **senza rifare i pesi**: serve a vedere se
la regola congelata separa ancora le entrate nuove dai controlli (AUC in avanti). È informazione, non una prova nel conto.

## Cosa si consegna
`research/trader_copiati/regole_trader.py` (scarico delle operazioni, cancello 1, congelamento) e `programma7/centosettantaseiesima.py`
(prova su Binance); `RISULTATI_CENTOSETTANTASEIESIMA.md` con: conti tenuti e scartati e perché, entrate per conto, AUC nascosta e
intervallo, pesi in parole, tabella delle 4 varianti (rendimento l'anno, Sharpe, anni positivi, t, Sharpe corretto, correlazione con F5);
ogni variante in `research/trials/`. A schermo al massimo 20 righe.

## Correzione del 6 dicembre, dopo la verifica (sessione principale; nessun calcolo fatto, nessun dato scaricato)
La verifica di strategy-researcher ha trovato punti aperti. Valgono le scelte qui sotto, al posto del testo sopra dove diverso.
1. **Lo scarico e i filtri.** Il limite delle 10.000 operazioni non è vero (lo scarico per ora arriva a oltre 30.000 operazioni e 1.200
   giorni). Si scaricano solo le operazioni **dal 1° settembre 2026 00:00 UTC** allo scarico, continuando con l'ora dell'ultima; i doppioni
   si tolgono per `tid`. Un conto con più di 100.000 operazioni nella finestra si ferma e si esclude come «troppo veloce» (bot o creatore di
   mercato). Filtri e «bravi» si calcolano **solo sulle operazioni della finestra**: un conto si tiene con almeno 30 giorni fra la prima e
   l'ultima operazione della finestra e almeno 40 entrate (punto 2); «bravo» = somma di `closedPnl` meno `fee` della finestra sopra zero.
2. **L'entrata.** Le operazioni dello stesso ordine (`oid`) si uniscono. La posizione per conto e moneta si ricostruisce in ordine di tempo
   da `startPosition` e dalle quantità con il segno. Entrata = un ordine che porta la posizione da zero a non zero, o che ne aumenta il
   valore assoluto di oltre il 50% di quello di prima; un ordine che gira da comprato a venduto (o al contrario) è un'entrata sul lato nuovo.
   Durata = dal primo pezzo dell'ordine a quando la posizione torna a zero o gira; se è ancora aperta allo scarico, conta il tempo fino allo
   scarico. Si tengono le entrate con durata di almeno 1 ora. Le monete spot («@...») e quelle senza perpetuo di Binance (`XYZUSDT` o
   `1000XYZUSDT`, come la sezione 2 di `HYPERLIQUID.md`) si tolgono **prima** di contare le 40 entrate.
3. **I controlli.** Il giorno dell'entrata è il giorno UTC del primo pezzo; le caratteristiche vengono dalle candele chiuse fino al giorno
   prima. Per ogni entrata, 5 giorni interi a caso (senza ripetizione, seme 176) sulla stessa moneta, stesso conto e stesso lato, fra i 14
   giorni prima e i 13 dopo il giorno dell'entrata, tagliati alla finestra di ricavo e all'ultimo giorno dei dati, **esclusi i giorni in cui
   quel conto ha un'entrata su quella moneta** (di qualunque lato). Se i giorni possibili sono meno di 5 si prendono tutti; se sono zero
   l'entrata si toglie.
4. **L'area sotto la curva.** Punteggio s = logit(comprato) − logit(venduto); per le entrate vendute (e i loro controlli) si usa −s. Area
   unica su tutte le entrate e i controlli dei conti nascosti; l'intervallo con 1.000 ricampionamenti **dei conti** (seme 176), percentili
   2,5 e 97,5. Il cancello resta: area sopra 0,55 con l'estremo basso sopra 0,50.
5. **Le varianti.** Giornaliera: ribilancio ogni giorno con il punteggio della chiusura del giorno prima. Settimanale: ribilancio ogni lunedì
   con il punteggio della domenica, posizioni ferme fino al lunedì dopo. Le 4 varianti: {giornaliera, settimanale} × {tutti i conti, i bravi}.
6. **Regressioni e dati mancanti.** Regressione logistica con penalità L2, C = 1,0, risolutore lbfgs, al massimo 1.000 passi; medie e
   deviazioni per standardizzare dai soli dati di ricavo. Nel ricavo un'entrata o un controllo con una caratteristica mancante si toglie;
   nella prova una moneta-giorno con una caratteristica mancante non ha punteggio quel giorno. Una moneta con meno di 30 giorni di storia
   non entra (le caratteristiche dei 30 giorni lo richiedono). Seme 176 per tutto (divisione a metà, controlli, ricampionamenti, il punteggio
   mescolato del controllo a).
7. **L'universo della prova.** Quello di F5 e G1 di `programma7/PRIMA.md` (le 100 monete più scambiate della settimana, con i suoi filtri);
   la frase «almeno 90 giorni di storia» sopra non vale.
8. **Il verso del tempo, da scrivere nel testo per il proprietario e per il revisore.** I pesi si ricavano da settembre-dicembre 2026 e si
   provano su gennaio 2021-agosto 2026, cioè su anni **prima** del ricavo: nessun giorno in comune, ma è una prova «all'indietro». Dice se la
   regola dei trader di oggi avrebbe funzionato negli anni passati; la conferma in avanti è il controllo di ogni lunedì sopra.
