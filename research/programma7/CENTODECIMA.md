# Prova 172 (GH) — G1 su Hyperliquid (e metà e metà con Binance)

Bozza del 4 dicembre 2026 (giro delle 08:17, strategy-scout), **scritta prima di ogni calcolo**: nessun rendimento, nessuna media, nessun
grafico guardato. Progetto approvato dal proprietario il 4 dicembre («Sì, parti da queste»): far girare G1 anche su un'altra borsa, per
avere più guadagno dalla stessa strategia. Il numero della prova lo assegna la sessione principale; la esegue strategy-researcher (prima in
modalità verifica), il giudizio lo dà backtest-auditor. Non spegne e non sostituisce niente.

## 1. Il perché
* **Fatto in avanti**: G1 oggi ha un solo posto dove lavorare (Binance). Il funding è un premio pagato da chi tiene la posizione affollata:
  su un'altra borsa, con altri clienti, la stessa regola può trovare lo stesso premio, e le due borse non muoiono insieme.
* **Dato mai usato così**: il funding e i prezzi di Hyperliquid finora sono serviti solo come **segnale per operare su Binance** (prove 135 e 137),
  come arbitraggio fra le due borse (prova 163, bocciata) o come conti da copiare (132, 163-164 del registro). **Mai come mercato dove operare con
  il motore di G1.** `python3 -m research.src.registro --cerca "altra borsa"` e `--cerca hyperliquid` (13 voci, nessuna è questa) lo confermano.
* **Dubbi scritti prima**: (1) su Hyperliquid il funding si paga ogni ora e lo storico parte dal 13 maggio 2023: il periodo è corto (circa 2 anni e
  9 mesi di esame, contro i 5 anni e mezzo di G1); (2) la lista dei perpetui è più corta e più giovane (25 monete abbinate a giugno 2023, 68 a
  fine 2023, 111 a fine 2024, 133 a metà 2025: `risultati_centounesima/universo.csv`); (3) i libri degli ordini sono più sottili sulle monete piccole:
  lo scarto vero può essere più alto di quello fissato per Binance; (4) il rischio della borsa (sulla catena, con i suoi blocchi e le sue
  liquidazioni forzate come quella del 10 ottobre 2025) non si misura qui e si scrive.

## 2. Dati (usare i caricatori, non leggere a mano `research/data/`)
**Già scaricati dalla prova 163** (`research/programma7/centounesima_dati.py`, cartella `research/data/centounesima/`, caricatori
`centounesima.carica_moneta` e `centounesima_dati.carica_ab`; `risultati_centounesima/impronte_dati.json` ha le impronte):
* funding orario di Hyperliquid, da 13 maggio 2023 al 1° novembre 2026, 213 monete abbinate a Binance (`hl_funding/<moneta>.json`, righe tempo-tasso);
* candele giornaliere di Hyperliquid (tempo, apertura, massimo, minimo, chiusura, **volume in unità della moneta**; `hl_candele/<moneta>_1d.json`),
  apertura delle 00:00 UTC come Binance: **volume in dollari = volume × chiusura** (da fissare: è un'approssimazione);
* candele orarie di Hyperliquid solo dal 26 aprile 2026 (la borsa ne conserva 5.000): servono solo per un controllo, vedi sezione 6;
* la serie settimanale di G1 su Binance con gli ordini limite e a mercato: `research/programma7/risultati_prima/settimane_G1.csv.gz` e
  `settimane_G1_mercato.csv.gz` (fino alla settimana del 28 settembre 2026).

**Mancano**:
1. i perpetui di Hyperliquid **senza** un abbinato su Binance (per esempio HYPE e le quotazioni solo sue) e quelli già ritirati: i 213 scaricati
   sono tutti e soli quelli abbinati. Da scaricare (stesso script, solo funding e candele giornaliere, circa 6 ore con la pausa di 1,8 secondi; l'elenco
   viene dalla chiamata `meta` con `isDelisted` quando c'è lo storico). Se lo scarico non riesce, **la prova si fa sulle 213 abbinate** e lo si scrive come
   limite (meno monete solo sue, le più interessanti per un'altra clientela).
2. nessun dato di Binance serve per A (G1 su Hyperliquid usa solo prezzi, volumi e funding di Hyperliquid); per B serve solo la serie settimanale già pronta.

## 3. Il motore (uguale a G1, `PRIMA.md` e `programma6`: F5 decisa ogni giorno)
Stessi pezzi di codice di G1 (`ventiquattresima.pesi_banda`, `ottava.sigma_30`, `sesta.funding_7`, `terza.conto`), applicati a un pannello
(`open`, `close`, `quote_volume`, `funding`, `simboli`, `t0`) costruito con i dati di Hyperliquid. **Un solo cambio di moneta/dati; nessun cambio di regola.**
* **Decisione ogni giorno alle 00:00 UTC** (apertura della candela giornaliera di Hyperliquid), segnale = **meno il funding dei 7 giorni prima**:
  somma dei pagamenti orari di Hyperliquid con orario fino alle 00:00 del giorno compreso (convenzione di `centounesima.carica_moneta`: orario meno
  un minuto, giorno di tenuta = (minuto − 1) // 1440). Sono pagamenti di un'ora: la somma dei 7 giorni è **già sulla stessa scala** della somma di
  Binance (che paga ogni 8 ore): una frazione del valore della posizione in 7 giorni, nessun fattore da applicare. Un'ora senza pagamento vale zero.
* **Universo del giorno**: le **100** monete con più volume (mediana dei 30 giorni prima, in dollari), con almeno **200 giorni** di candele (come G1: il
  filtro tiene fuori le quotazioni nuove) e mediana di volume di almeno **1 milione di dollari** (G1 su Binance usa 2 milioni; i volumi di Hyperliquid
  sono più piccoli: valore fissato qui e non più toccato), prezzo presente e volume della sera prima sopra zero. Come G1, l'universo si ricalcola
  il lunedì e vale per la settimana.
* **Segnale e pesi**: banda 20% / 40% (entra nel 20% estremo, resta fino al 40%), long le monete con meno funding e short quelle con più, volatilità
  dei 30 giorni prima, pesi con l'inverso della volatilità, ogni lato al 100% del capitale. Almeno 20 monete valide nel giorno, altrimenti nessuna
  posizione (come `te.MIN_MONETE`); in più il **primo giorno di decisione** è quando le monete valide sono almeno **40** (fissato qui perché con 20
  monete la banda sarebbe di 4 monete per lato: rumore, non G1). Il giorno si riporta nel rapporto **prima dei risultati**.
* **Rendimento**: apertura a apertura del giorno dopo, con i pesi che derivano con il prezzo; moneta ritirata dal listino: chiusura all'ultimo prezzo
  disponibile, con le spese, e il caso si scrive. Funding vero di Hyperliquid (orari dopo l'apertura di D fino all'apertura di D+1 compresa).
* **Periodo**: i conti partono dal primo giorno con 200 giorni di storia e 40 monete (si stima fine 2023); **l'esame conta dal lunedì 1° gennaio 2024**
  (le settimane prima servono solo a scaldare la banda e non si contano: un «anno 2023» di 4 settimane romperebbe la regola «ogni anno positivo» per
  rumore); fine: l'ultima settimana intera prima del 5 ottobre 2026 (come G1: così A, B e G1 sono sulle stesse settimane). Le 4 settimane di ottobre
  **non si toccano** e restano per il paper in avanti. Gli anni dell'esame: 2024, 2025, 2026 (a settembre). Circa 143 settimane.
* **Regola di arresto** (come 167 e 170): se i giorni validi dell'esame sono meno di **250**, la prova si ferma, resta «campione piccolo, si segue in avanti»
  e non entra nel conto. Con circa 1.000 giorni attesi non dovrebbe succedere. Un campione di meno di 3 anni vale come **giudizio più debole di G1** (G1 ha 5 anni e
  mezzo con il 2021 e il 2022 dei ribassi): si scrive nel rapporto e il revisore ne tiene conto; non cambia la soglia.

## 4. Le spese vere di Hyperliquid
Fonte: documentazione ufficiale di Hyperliquid, pagina «Fees» (https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees), letta il 4 dicembre 2026,
tabella dei perpetui, **livello 0** (volume a 14 giorni sotto 5 milioni di dollari, quello di un conto piccolo):
* **a mercato (taker): 0,045%**; **con ordine limite (maker): 0,015%** (il rimborso del maker arriva solo con più dello 0,5% del volume della borsa:
  non ci si conta). Sconti per chi tiene HYPE in staking (fino al 40%) e per i codici di invito: **non usati**, come in 163.
* **Scarto di prezzo**: nessuna tabella ufficiale; l'unica cifra pubblica trovata è la media sul sito CoinGecko (0,087% fra acquisto e vendita, mercati non
  specificati) e un blog di un portafoglio (su coppie grandi sotto 0,01%, su quelle illiquide 0,5% e più): sono stime, **non una fonte**. Quindi si fissano
  qui: **0,01% su BTC, ETH e SOL e 0,02% sulle altre**, uguale a Binance (valori confermati dal proprietario) — è la prova principale; il «controllo
  severo» sotto mette **0,05%** sulle monete fuori dalle 30 col volume più alto. Il controllo misura quanto pesa un libro più sottile; non è una variante.
* Costo di un giro di peso in A: commissione a mercato + scarto della moneta (come `seconda.costi_moneta`, con 0,045% al posto di 0,05%).
* **Esecuzione**: **tutto a mercato** (conservativo: le candele orarie di Hyperliquid per la regola dell'ordine limite di un'ora mancano prima del 26 aprile
  2026). Per B, la parte di Binance usa la sua serie con ordini limite già calcolata (quella che G1 ha nel paper); la serie di Binance tutta a mercato si
  riporta accanto. Ordini limite su Hyperliquid: controllo descrittivo (sezione 6).

## 5. Le due varianti (solo queste, nessuna ricerca di parametri)
* **A**: G1 **solo su Hyperliquid**, capitale tutto lì, come sezione 3.
* **B**: **metà Binance, metà Hyperliquid**: ogni settimana il netto è 0,5 × (G1 su Binance, serie `settimane_G1.csv.gz`) + 0,5 × (A), riportando a metà
  il capitale una volta alla settimana (il lunedì, con il trasferimento di margine; costo fisso 1 USDT, trascurabile su 1.000 USDT, si scrive). Non è una
  nuova strategia ma la somma: serve a vedere se la strada del conto migliora.
Conta **2 prove** (A e B), con il conto per famiglie di `asticella.gruppi`: la famiglia la decide la correlazione, non il nome.

## 6. L'esame
* **Per A** (e per B come serie): le regole del proprietario del 9 e dell'11 novembre e del 27 novembre, `research/programma6/ASTICELLA.md`, sezione 7:
  `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, con A e B in `nuove`. Passa se: netto positivo; **ogni anno positivo** (2024, 2025,
  2026); t robusto da 3; Sharpe corretto da 0,80 sulle settimane efficaci, con le famiglie del mazzo di oggi e la V simmetrica senza le bocciate;
  serie settimanale lunedì-domenica. Si riporta anche la regola in vigore fino al 27 novembre (accanto, non ufficiale). Con meno anni di G1, gli stessi
  numeri sono più difficili (t da 3 con 143 settimane vuole uno Sharpe annuo vicino a 1,8): lo si scrive e non si abbassa nessuna soglia.
* **Per B: «migliora la strada del conto rispetto a G1 solo su Binance»** si misura sulle **stesse settimane** (da gennaio 2024): B **migliora** se **tutte
  e tre** valgono: Sharpe di B sopra quello di G1; discesa massima di B sotto quella di G1; e nessun anno di B sotto quello di G1 di più di 5 punti. Si riporta
  anche: guadagno l'anno di G1, A e B; la correlazione settimanale fra G1 e A (se è sopra 0,8 non c'è vera diversificazione); la peggiore settimana e il peggiore mese;
  la differenza di Sharpe con l'intervallo del campionamento a blocchi di 4 settimane (`seconda.bootstrap_blocchi`, seme 2026, solo descrittivo).
* **Chi passa** va a backtest-auditor. Nessuna variante si aggiusta dopo aver visto i numeri.

**Controlli descrittivi (non sono varianti, non entrano nel conto)**: (1) il «controllo severo» degli scarti (sezione 4); (2) solo le 213 monete abbinate a Binance
contro tutte; (3) A con le spese del maker (0,015%) sulla quota di ordini che G1 su Binance esegue con il limite (`risultati_prima/esame.json`, `ordini`),
per dire quanto si guadagnerebbe; (4) per le monete in comune, la correlazione di rango fra il segnale di Hyperliquid e quello di Binance (le due borse
classificano le monete allo stesso modo?); (5) il peggior giorno di A e il peggior giorno dei massimi e minimi giornalieri contro il capitale (rischio di
liquidazione, nessuna liquidazione simulata: ogni lato è 1 volta il capitale); (6) numero di monete valide per giorno, scambi, spese e giro l'anno; (7) G1 su
Binance a mercato sulle stesse settimane (il confronto giusto con A, tutto a mercato).

## 7. Dubbi per la verifica (da chiudere prima di ogni calcolo)
1. Il volume in dollari: `volume della candela × chiusura` va bene o serve la media del giorno? (Scelta più semplice: chiusura.)
2. Il tipo dei pagamenti: i due insiemi (213 e tutte) hanno lo stesso modo di segnare l'orario del funding? (Convenzione di 163 vale per le 213.)
3. Le monete ritirate da Hyperliquid (31 fra le 213): lo storico arriva all'ultimo giorno? Se manca la candela dell'ultimo giorno, valgono le regole di 163 (punto 7).
4. 200 giorni di storia e 1 milione di volume: se i giorni validi con 40 monete partono troppo tardi (dopo marzo 2024), la sessione principale decide **prima di
   calcolare** se abbassare i 200 giorni a 100 (cambia G1; da dire al proprietario).
5. Il funding di Hyperliquid ha un tetto di 4% l'ora e una parte fissa (0,01% ogni 8 ore); non cambia l'ordine fra le monete, ma cambia il livello: B somma
   due serie che incassano premi di livello diverso.
6. Lo scarto di prezzo è la parte più incerta (sezione 4): il proprietario può volerlo diverso; il controllo severo ne misura il peso.

## 8. Cosa si consegna
`research/programma7/RISULTATI_<numero>.md` (monete usate e giorni validi per anno **prima** dei risultati; A, B e G1 sulle stesse settimane: guadagno l'anno, Sharpe, t,
t robusto, settimane efficaci, Sharpe corretto, discesa, anni; il giudizio «migliora la strada» sì o no; i controlli della sezione 6), codice
`research/programma7/<nome>.py` (più uno per i dati mancanti, sul modello di `centounesima_dati.py`), serie in `research/programma7/risultati_<nome>/`
(giornaliere e settimanali nette, leggibili da `asticella.py`), varianti in `research/trials/<nome>.csv`; dati in `research/data/` (non committati); a schermo
al massimo 20 righe. Nessuna chiamata a servizi a pagamento.

## Chiusura delle ambiguità (sessione principale, 4 dicembre 2026, dopo la verifica e prima di ogni calcolo)
Fonte: `VERIFICA_CENTODECIMA.md` (strategy-researcher in modalità verifica: nessun segnale e nessun rendimento calcolati). Valgono le
proposte della verifica, con queste scelte:
1. **Volume**: volume in monete × chiusura (rapporto mediano 0,998 con il prezzo medio; universo uguale al 99,5%).
2. **Storia**: restano i 200 giorni; il primo giorno di decisione è il 27 dicembre 2023, l'esame parte dal 1° gennaio 2024. Nei giorni
   del 2024 con 20-39 monete valide si opera (soglia 20) e quei giorni si riportano; accanto, un controllo che non conta con la
   strategia ferma in quei giorni. Le 100 monete non si raggiungono mai (massimo 78): vale la soglia di 1 milione di dollari di volume.
3. **Monete mancanti**: si scaricano le 22 monete di Hyperliquid non abbinate a Binance (stima 30-50 minuti) con uno script nuovo della
   prova; le monete già tolte da Hyperliquid che non si possono scaricare si scrivono come limite. HYPE è già fra le 213.
4. **Monete ritirate**: l'ultimo giorno si esce alla chiusura e il peso va a zero il giorno dopo, con le spese; il funding dopo la fine
   delle candele (zero) non conta.
5. **Spese**: 0,045% a mercato per lato più lo scarto (0,01% su BTC, ETH e SOL, 0,02% sulle altre, 0,02% anche sulle 22 senza simbolo
   di Binance), passate come vettore a `terza.conto`; l'universo con una copia della funzione nel file della prova (1 milione, 200
   giorni). Il controllo severo (non conta): 0,05% di scarto fuori dalle 30 monete con la mediana del volume a 30 giorni più alta
   nell'universo del lunedì.
6. **Variante B**: le due serie sulle stesse 144 settimane (dal 1° gennaio 2024 al 28 settembre 2026); una settimana senza posizioni di A
   vale zero. Il costo di 1 USDT per spostare il margine fra le due borse si paga ogni lunedì (valore principale di B); accanto, B senza
   quel costo, che non conta.
