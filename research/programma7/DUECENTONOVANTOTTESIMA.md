# Prova 298 (SQ): comprare la moneta che sale forte contro chi è venduto e sta pagando

Regole di strategy-scout del 23 dicembre 2026 (giro delle 20:17), **scritte prima di ogni calcolo**. Idea 308.

**Da dichiarare**: scritta **dopo** aver visto i numeri della prova 295 (continuazione nella giornata di forte rialzo: +0,46% e +0,62% netto a evento, t 2,1-2,3).
È una sua derivata: nel conto delle prove le 2 varianti di qui si sommano alle 3 della 295, e il periodo 2021-2024 non è più mai visto per il motivo generale «dentro la giornata il forte rialzo continua».
Non sono mai stati visti: il segnale sulla moneta singola in eccesso sul mercato e l'effetto del funding negativo.

## 1. Il perché
* **Ragionamento economico (idea dello scout)**: chi è venduto su una moneta e paga il funding per restarlo, se nella giornata il prezzo gli va contro forte, deve ricomprare (margine, stop, liquidazione).
  Sono acquisti forzati. Perde chi è venduto. Senza venduti in affollamento il motivo manca: per questo c'è il gruppo di controllo con funding non negativo (punto 6).
* **Perché più eventi della 295**: il segnale è della singola moneta **tolto il movimento del mercato**, quindi scatta in giorni e monete diversi, anche quando il mercato è fermo.
* **Studio vicino**: Caporale e Plastun, Financial Markets and Portfolio Management 34, 2020 (la continuazione nella giornata; non parla di funding).
  Forum e video: la tesi «funding negativo e prezzo che sale = venduti schiacciati» è diffusa, senza nessuna prova (due ricerche di video e una di studi del 23 dicembre: solo commento).
* **Contro (scritto prima)**: la prova 141 (funding che diventa negativo, 7 giorni) dice che in media chi arriva venduto ha ragione (-0,98% a evento); la 104 (comprare le fiammate di +50%) e le 58 e 60
  (in giornata con il funding) sono negative. Qui si compra solo quando il prezzo va già **contro** i venduti, e si tiene meno di un giorno.
* **Registro**: nessuna prova condiziona una salita dentro la giornata al funding negativo (cercati «funding negativo», «schiaccia», «squeeze»). Vicine: 26 (funding al tetto), 75, 104, 112, 141, 295.
* **Stima**: se riesce circa 15 punti l'anno (150 USDT su 1.000), probabilità 0,10; **atteso circa 15 USDT l'anno**.

## 2. Dati e universo
`research/src/vault.py`: `pannello_sviluppo`, `ore_sviluppo` (candele di un'ora), funding vero di ogni pagamento. Niente dati dal 2025.
Universo: le 100 monete di F5 della settimana (come la prova 295, anche quelle poi tolte dal listino). Dal 4 gennaio 2021 al 29 dicembre 2024.

## 3. Segnale
* **Venduti affollati** (noto alle 00:00 del giorno d): somma dei pagamenti di funding della moneta con orario dopo le 00:00 di d-1 e fino alle 00:00 di d compresa **≤ -0,03%**
  (i venduti pagano almeno quanto di norma pagano i compratori: 0,01% ogni 8 ore).
* **Eccesso nella giornata**: a ogni chiusura oraria h, rendimento della moneta dall'apertura delle 00:00 meno la **mediana** dello stesso rendimento delle monete dell'universo (almeno 70 con le ore).
* **Soglia**: media + **1,5** deviazioni standard degli eccessi **giornalieri** (giornata intera) dei 30 giorni prima, ieri compreso (almeno 25 valori). L'1,5 è quello della 295, preso senza cambiarlo.
* Evento: **la prima** ora del giorno in cui l'eccesso supera la soglia **ed** il rendimento della moneta dall'apertura è positivo. Al massimo uno per moneta al giorno.

## 4. Esecuzione, portafoglio e costi
* Acquisto all'apertura dell'ora dopo; se il segnale è sulla candela 23:00-24:00 non si entra. Uscita alle 00:00 del giorno dopo. Nessuno stop.
* Ogni posizione vale il **10%** del conto; al massimo 10 aperte; in ordine di ora del segnale, a parità il funding più negativo; le altre si saltano (si conta quante).
* Costi: 0,05% a mercato per lato, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre, funding vero di ogni pagamento dopo l'entrata fino all'uscita compresa (incassato se negativo).
  Sensibilità senza verdetto: scarto 0,10% per lato.

## 5. Varianti (2, nessuna scelta)
* **SQ-A**: solo l'acquisto della moneta.
* **SQ-B**: con la vendita di Bitcoin per lo stesso valore, stessa entrata e uscita, con i suoi costi e il suo funding (toglie il verso del mercato).

## 6. Controlli (scritti prima)
* **Cancello 0**: almeno 300 eventi in almeno 150 giorni diversi e almeno 30 eventi in ogni anno, altrimenti «inconcludente» (si conta prima di guardare i rendimenti).
* **Il motivo economico** (decide): stesso segnale sulle monete con funding delle 24 ore **≥ 0** (gruppo di controllo, mai scambiato). Netto per evento di SQ meno netto del controllo, **senza il funding incassato o pagato**
  (il confronto è sul prezzo), maggiore di zero con il limite inferiore dell'intervallo al 95% (ricampionamento a blocchi di settimane, 1.000 giri, seme 298) sopra zero. Se non passa, la regola non è «venduti chiusi a forza» e il verdetto è no.
* **Giorni a caso**: per ogni evento, stessa moneta, stesso anno, un giorno anch'esso con i venduti affollati ma senza segnale fino all'ora h dell'evento, stessa ora d'entrata e uscita; 1.000 estrazioni (seme 298).
  La media netta vera deve superare il 95° percentile. Gli eventi senza un giorno candidato si contano e si escludono dalle due parti.
* **Non è F5**: F5 compra già le monete a funding basso, a settimana. Si riportano la quota di eventi su monete che F5 ha in acquisto quella settimana e le correlazioni settimanali con F5, F5 con la tendenza e Bitcoin.

## 7. Esame e lettura
1. **Da sola**: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, ogni anno positivo, t robusto da 3, più i due controlli che decidono del punto 6.
2. **Come compagna** (15 dicembre, criteri della prova 224 senza modifiche): 80% base e 20% variante, riportato ogni lunedì, contro la base da sola e la base + 20% Bitcoin, con base F5 e F5 con la tendenza
   (stessi file della prova 295); rimescolamento delle settimane. I controlli del punto 6 devono passare comunque.

Si riportano: eventi e giorni per anno, monete diverse, ora media d'entrata, media lorda e netta per anno, funding per evento, posizioni saltate, senza i 5 eventi migliori e senza le 5 giornate migliori, discesa ora per ora,
rendimento nelle settimane con il Bitcoin oltre +5% e sotto -5%. Descrittivo, senza verdetto: le serie al 300%.

## 8. Consegna
`duecentonovantottesima.py`, `RISULTATI_DUECENTONOVANTOTTESIMA.md`, `risultati_duecentonovantottesima/`, `research/trials/duecentonovantottesima.csv`. A schermo al massimo 20 righe.
Prima del calcolo la verifica di strategy-researcher chiude le ambiguità (in particolare la convenzione oraria del funding).

## Chiuso prima del calcolo (sessione principale, 23 dicembre 2026, 20:30 UTC; verifica in `verifica_duecentonovantottesima.md`)
Tutte le scelte della verifica sono accettate prima di vedere qualunque rendimento. Le principali:
1. Con almeno 70 monete il segnale parte il **18 giugno 2021**: la regola resta, il primo semestre del 2021 non ha eventi e si scrive.
2. I contratti rilanciati si leggono solo dalle ore del contratto nuovo (taglio nel programma della prova); le 17 monete senza ore restano fuori.
3. Funding: tutti i pagamenti dopo le 00:00 di d-1 fino alle 00:00 di d compresa, qualunque sia l'intervallo; soglia fissa -0,03%. Ogni posizione vale il 10% del conto alle 00:00.
4. **Il motivo economico**: tutti i segnali senza il tetto delle 10 posizioni, da entrambe le parti, solo la moneta. Gli eventi con i venduti affollati stanno per metà nel 2022, quelli di controllo no: accanto
   alla differenza semplice (che decide, con il suo intervallo) si calcola la differenza **anno per anno, mediata con i pesi degli eventi di SQ**; se questa è negativa o zero il motivo non passa.
5. Giorni a caso: moneta nell'universo quella settimana; gli eventi senza candidati si escludono dalle due medie.
Cancello 0 passato in verifica: 1.508 eventi (188, 794, 355, 171) in 639 giorni.
