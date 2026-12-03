# Prova 171 (SR) — i supporti e le resistenze come li usa un trader

Regole scritte il 3 dicembre 2026 da strategy-scout, **prima di ogni calcolo** (nessun prezzo, nessun segnale, nessun risultato guardato;
guardati solo il registro e i file delle regole). **Idea del proprietario** (3 dicembre: «sono sorpreso che non hai mai riprovato con
indicatori, supporti resistenze come un vero trader»): entra nel registro anche se è da manuale. La esegue strategy-researcher (prima in
modalità verifica), il giudizio lo dà backtest-auditor.

## In cosa è diversa da quello che c'è già
* **Prova 149** (1:1:1): 10 monete, tendenza (media a 50), rottura del massimo di 20 barre (un canale fisso, non un livello toccato più
  volte), RSI; sempre a livelli «a finestra». Qui i livelli sono **zone fatte di massimi e minimi locali toccati almeno 3 volte**, con
  stop e uscita sul livello.
* **Prova 46** (le 17 strategie di TradingView, fra cui «pivot» e canali, valori di serie) e **prova 111** (intervallo, engulfing, pin bar,
  a 1 e 5 minuti): quelle erano indicatori su finestre fisse o candele a 1-5 minuti; qui 4 ore e 1 giorno e zone con i tocchi.
* **Prova 108-109** (scalping, griglia) a 1 e 5 minuti; **prova 136** (numeri tondi, BTC ed ETH): un solo tipo di livello, e solo
  passaggio; **programma 5** (rottura del massimo di 60 giorni, rimbalzi dopo i crolli): un solo massimo, nessun tocco ripetuto.
* Mai provato (`--cerca supporto` e `--cerca resistenza`: solo la 111, dove il «ribaltamento supporto-resistenza» fu scartato come
  variante già provata a 1-5 minuti).
* Il perché (non è un'idea nuova nel senso del 21 novembre: è del proprietario). Dubbio dichiarato: la 46 e la 149 dicono che le regole
  di grafico a 4 ore e 1 giorno di norma perdono dopo i costi; probabilità bassa (circa 3%); si prova perché i livelli «toccati più volte»
  non sono mai stati definiti come li disegna un trader.

## I dati (tutti già raccolti)
Candele del perpetuo di Binance (`research/programma6/esecuzione.py`, `ore_di`: candele a 1 ora; le 4 ore si fanno unendo 4 candele a 1
ora che iniziano alle 00, 04, 08, 12, 16, 20 UTC, la candela giornaliera inizia alle 00:00 UTC); il pannello giornaliero
(`research/programma6/seconda.py`, `PANNELLO`) per l'universo e il volume; il funding vero regolato dal perpetuo (`funding_giorni`,
`fonti_funding`). Niente dati nuovi.

## L'universo
Il pannello della ricerca, mese per mese con i soli dati di prima: **le 30 monete con il volume medio in USDT più alto nei 90 giorni
prima del primo giorno del mese**, esclusi stablecoin e contratti che non sono monete (`tipi_contratto`), e con almeno 60 giorni di
storia. Il mese guida solo le **nuove entrate**: una posizione aperta continua fino alla sua uscita anche se la moneta esce dall'elenco.

## I livelli (uguali per i due modi; nessun parametro si cambia dopo aver visto i risultati)
Sull'intervallo scelto (4 ore o 1 giorno), alla chiusura di ogni barra `t`, solo con barre fino a `t`:
1. **Massimo locale** della barra `i`: il suo massimo è il più alto (strettamente) fra le 5 barre prima e le 5 dopo; **minimo locale**
   uguale al contrario. Un punto è noto solo dalla barra `i+5` in poi (nessuno sguardo avanti).
2. **Finestra**: contano i punti con `i` fra `t−250` e `t−5` (250 barre = circa 42 giorni a 4 ore, 250 giorni a 1 giorno).
3. **Misura**: ATR a 14 barre alla barra `t` (media semplice del vero intervallo, chiusure e massimi e minimi).
4. **Zona**: i prezzi dei punti (massimi e minimi insieme: un livello rotto cambia ruolo) si ordinano dal più basso; una zona comincia dal
   punto più basso non ancora preso e prende tutti i punti fino a **1,0 × ATR** sopra di lui; poi si ricomincia dal primo punto fuori.
   La zona va dal prezzo più basso al più alto dei suoi punti. **Valida solo con almeno 3 punti** (3 tocchi); i punti di una zona devono
   essere distanti almeno 5 barre (se due punti sono più vicini, resta il primo).
5. Una zona è **supporto** se la chiusura di `t` è sopra il suo bordo alto, **resistenza** se è sotto il suo bordo basso; con la
   chiusura dentro la zona, né l'una né l'altra.
6. Se una barra mette la chiusura a più di 8 × ATR da ogni zona, nessun segnale (non si fa niente lontano dai livelli).

## I due modi d'uso (si prova tutto, lunghi e corti)
**RB, rimbalzo sul livello.**
* Lungo: sulla barra `t`: la zona è un supporto alla chiusura di `t−1`; il minimo di `t` arriva al bordo alto della zona o dentro; la
  chiusura di `t` è almeno il bordo alto e **sopra l'apertura di `t`** (la barra respinge verso l'alto). Corto: lo specchio sulla
  resistenza (massimo di `t` fino al bordo basso o dentro, chiusura sotto il bordo basso e sotto l'apertura).
* Ordine: a mercato all'apertura della barra dopo il segnale.
* **Stop**: lungo a **bordo basso della zona − 0,5 × ATR** (ATR della barra del segnale); corto a bordo alto + 0,5 × ATR. Se l'apertura
  salta oltre lo stop, si esce all'apertura. A mercato, con lo scarto.
* **Obiettivo**: il bordo vicino della zona opposta più vicina (la prima resistenza sopra per un lungo, il primo supporto sotto per un
  corto), a ordine limite; se non c'è nessuna zona, obiettivo a 2 × la distanza dello stop. **Si salta il segnale** se la distanza
  dell'obiettivo è meno di 1 × la distanza dello stop.
* **Uscita a tempo**: dopo 20 barre dall'entrata si esce all'apertura della barra dopo. Se nella stessa barra si toccano stop e obiettivo,
  vale lo stop.

**RT, rottura confermata.**
* Lungo: alla chiusura di `t`: la zona è una resistenza alla chiusura di `t−1` (e la chiusura di `t−1` non era sopra il suo bordo alto);
  la chiusura di `t` è **sopra il bordo alto di almeno 0,25 × ATR** (la rottura). **Conferma, scritta prima**: la barra `t+1` chiude ancora
  sopra il bordo alto e il suo minimo non scende sotto il bordo basso. Corto: lo specchio sul supporto.
* Ordine: a mercato all'apertura della barra `t+2` (dopo la conferma).
* **Stop**: lungo a **bordo basso della zona − 0,25 × ATR**; corto a bordo alto + 0,25 × ATR (il livello rotto deve reggere, altrimenti
  la rottura era falsa). Stesse regole sul salto e sulla barra con stop e obiettivo.
* **Obiettivo**: 2 × la distanza dello stop, a ordine limite.
* **Uscite**: la chiusura che torna dentro o dall'altra parte della zona (lungo: chiusura sotto il bordo alto) esce all'apertura della
  barra dopo; a tempo dopo 20 barre.
* Si salta il segnale se la distanza dello stop è più di 4 × ATR.

Per tutti e due: una moneta ha **una sola posizione alla volta**; un segnale mentre la posizione è aperta si ignora; dopo l'uscita si
aspetta almeno una barra.

## Il conto
* Ogni posizione vale **il 10% del capitale** (leva totale massima 1, perché al massimo 10 posizioni insieme). Se i segnali sono più di
  quelli che entrano, si prendono prima le zone con più punti, poi la moneta con più volume nei 90 giorni prima; quelli che non entrano si
  contano nel risultato («segnali saltati per mancanza di posto»).
* Il rendimento si somma barra per barra, poi per giorno e per settimana (come le altre prove del programma 7; l'esame è sulle settimane).

## Esecuzione e costi (confermati dal proprietario il 7 novembre)
Segnale alla chiusura, ordine all'apertura della barra dopo (come scritto per ogni modo). Entrata e stop a mercato: 0,05% per lato più
lo scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre. Obiettivo a ordine limite: 0,02%, senza scarto, e si considera preso solo se il
prezzo **supera** l'obiettivo di un tick (massimo > obiettivo per il lungo, minimo < obiettivo per il corto). Uscite a tempo e per
chiusura: a mercato con lo scarto. **Funding vero** del perpetuo per ogni regolamento (00, 08, 16 UTC) che cade durante la posizione.

## Il periodo
Dal 1° gennaio 2021 al 31 ottobre 2026 (o dalla prima candela utile della moneta), le barre di prima servono solo per i livelli; il
risultato di **ogni anno** separato (2021, 2022, 2023, 2024, 2025, 2026).

## Le varianti e il conto delle prove
**4 varianti**: RB e RT × 4 ore e 1 giorno. Nessun parametro si cerca (5, 250, 14, 1,0, 3 punti, 0,5, 0,25, 2, 20 sono fissi e scritti
qui). Le 4 contano nel conto (la sessione principale dice quante famiglie: sono segnali di breve durata, la correlazione con le prove
della 149 e della 46 dirà il gruppo). Lunghi e corti si riportano **separati** come descrizione, non sono varianti e non decidono.

## L'esame
Come `research/programma7/METODO.md` e `research/programma6/ASTICELLA.md` sezione 7: netto dopo i costi positivo, **ogni anno
positivo**, **t robusto** (Newey e West, 4 settimane) da 3, **probabilità che non sia fortuna da 0,80** con le settimane efficaci,
N = le famiglie di oggi e V simmetrica senza le bocciate; verdetto con `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`
e, accanto, non ufficiale, la regola fino al 27 novembre. Si riporta sempre: operazioni al giorno, durata media, quota vinte, vincita e
perdita medie, costi, segnali saltati. Chi passa va a backtest-auditor; nessuna variante si aggiusta dopo il risultato.

## Il controllo (non è una variante, non decide, non conta)
Per ogni variante: **entrate a caso**. Stesso numero di operazioni per moneta e per mese, barre scelte a caso (seme fisso 20261203, 20
estrazioni), con lo stesso stop e lo stesso obiettivo espressi in ATR delle operazioni vere e le stesse uscite. Serve a dire se il
livello aggiunge qualcosa oltre alla forma dello stop e dell'obiettivo (come il controllo della prova 136).

## Cosa si consegna
`RISULTATI_<NOME>.md` con le 4 varianti (rendimento l'anno, Sharpe, anni positivi, t robusto, probabilità, operazioni, segnali saltati, lunghi
e corti separati, il controllo a caso, il verdetto in vigore e le regole non ufficiali), il codice, ogni variante in `research/trials/`.
Prima di calcolare, la verifica chiude i dubbi qui sotto e ricommitta le regole.

## Dubbi che la verifica deve chiudere
1. Le candele a 4 ore vanno unite dalle candele a 1 ora (esiste `ore_di`, ma le 1 ora partono da quando per ogni moneta? se mancano ore,
   la barra a 4 ore con meno di 4 ore si scarta e la moneta salta quel segnale).
2. «Strettamente più alto fra 5 prima e 5 dopo»: con i prezzi uguali non c'è punto; confermare che non toglie troppi punti a 1 giorno.
3. Il volume a 90 giorni: dal pannello (colonna di volume in USDT) o dalle candele giornaliere; scrivere quale prima del calcolo.
4. Il funding a 4 ore si prende dai regolamenti veri (`fonti_funding`), non dalla media giornaliera: dire se il pannello giornaliero
   basta per le posizioni a 1 giorno.
5. Con 30 monete e 4 ore le posizioni insieme possono toccare spesso il tetto di 10: contare i segnali saltati; se sono più di un terzo,
   dirlo nel risultato (non cambiare il tetto dopo).

## Chiusura delle ambiguità (sessione principale, 3 dicembre 2026, dopo la verifica e prima di ogni calcolo)
Fonte: `VERIFICA_CENTONONA.md` (strategy-researcher in modalità verifica: nessun segnale e nessun rendimento calcolati). Valgono **tutte le
proposte 1-21 della verifica, così come sono scritte lì**, con queste precisazioni:
* **Universo** (problema trovato dalla verifica): `seconda.universo` non si riusa (mediana a 30 giorni, 365 giorni di storia, minimo di 2
  milioni). Si scrive una funzione nuova nel codice della prova che fa quello che dicono queste regole: il primo di ogni mese le 30 monete
  con la **media** di `quote_volume` del pannello più alta nelle 90 giornate prima, con almeno 60 giorni di storia, nessun minimo di volume,
  senza i contratti che non sono monete. Se in un mese le monete ammesse sono meno di 30, si prendono tutte e si scrive quante.
* Fra due punti dello stesso tipo a meno di 5 barre «resta il primo» **in ordine di tempo**.
* Le zone si ricalcolano a ogni barra, ma **stop e obiettivo restano quelli fissati al segnale** per tutta la durata della posizione.
* Uscita a tempo: all'**apertura della 21ª barra** contata dall'apertura dell'entrata.
* Il **tetto di 10 posizioni** vale anche nel controllo a caso.
* Rendimento: PnL di ogni posizione sul **capitale iniziale fisso** (10% di 1 a posizione, non composto), sommato giorno per giorno; la serie
  settimanale per l'esame si fa da quella.
* Funding: i regolamenti veri (00, 08, 16 UTC) per tutte le varianti, come propone la verifica al punto 4.
