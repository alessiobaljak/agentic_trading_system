# Prova 295 (GF): comprare nella giornata di forte rialzo, quando è già riconoscibile, e tenere fino a sera o al giorno dopo

Regole di strategy-scout del 23 dicembre 2026 (giro delle 08:17), **scritte prima di ogni calcolo**. Idea 303.

## 1. Il perché
* **Studio**: Caporale e Plastun, «Momentum effects in the cryptocurrency market after one-day abnormal returns», Financial Markets and Portfolio Management 34, 2020
  (testo: https://bura.brunel.ac.uk/bitstream/2438/20686/6/FullText.pdf). Nei giorni di rendimento fuori dal normale (media + k deviazioni) il prezzo continua nello stesso verso
  fino a fine giornata, e il giorno si riconosce prima che finisca; dopo il rialzo, su Ether e Litecoin continua anche nella prima parte del giorno dopo, sul Bitcoin torna indietro.
* **Limiti dello studio**: 2015-2019, a pronti, senza costi. La prova 102 (momento dell'ultima ora, tutti i giorni) ha trovato il lordo spento dal 2023.
* **Ragionamento economico**: nei giorni di forte rialzo chi è venduto viene chiuso a forza e chi è rimasto fuori compra in ritardo. Perde chi vende allo scoperto nella giornata.
* **Per le compagne**: compra solo nelle giornate di forte rialzo, cioè nel buco di F5 e di F5 con la tendenza; nel resto del tempo non ha posizioni.
* **Registro**: 58-60 e 102 (in giornata) e 112 (acquisto dopo le cascate al ribasso) sono altre regole; 64 (salite di +30% di monete piccole, giorno dopo) riguarda la moneta singola.
  Questa regola, sul mercato o sulle monete grandi, non è registrata («Caporale», «Plastun»: 0).
* **Stima**: se riesce circa 8 punti l'anno (80 USDT su 1.000), probabilità 0,12; **atteso circa 10 USDT l'anno**.

## 2. Dati e universo
`research/src/vault.py`: `pannello_sviluppo`, `ore_sviluppo` (candele di un'ora dei perpetui), funding vero. Niente dati dal 2025.
Paniere di 20: le 20 monete con il volume medio in dollari più alto nei 30 giorni prima, dall'universo del pannello di quel giorno (stesso universo di F5), scelte ogni giorno.

## 3. Segnale
* Rendimento di un giorno: chiusura delle 23:00-24:00 diviso apertura delle 00:00 UTC, meno 1.
* Soglia del giorno: media + **1,5** deviazioni standard dei 30 rendimenti giornalieri precedenti (ieri compreso, oggi no). k=1,5 è il valore dello studio per Ether e Litecoin, preso per avere abbastanza casi.
* A ogni chiusura oraria h: se il rendimento dall'apertura delle 00:00 alla chiusura di h supera la soglia, è un giorno di forte rialzo. Conta **la prima** ora del giorno che la supera, anche se poi il prezzo scende.
* Per il paniere il rendimento è la media a pesi uguali dei rendimenti delle 20 monete (stessa formula per la soglia).

## 4. Esecuzione e costi
Acquisto all'apertura dell'ora dopo il segnale; se il segnale arriva sulla candela 23:00-24:00 non si entra. Esposizione 100% del conto quando dentro, zero altrimenti.
Costi: 0,05% a mercato in entrata e in uscita, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre, funding vero di ogni pagamento mentre la posizione è aperta (quello delle 00:00 di uscita compreso).

## 5. Varianti (3, nessuna scelta)
* **GF-A**: Bitcoin ed Ether, ognuno sul proprio segnale, metà conto ciascuno; uscita alle 00:00 del giorno dopo (strategia 1 dello studio).
* **GF-B**: segnale e acquisto sul paniere di 20; uscita alle 00:00 del giorno dopo.
* **GF-C**: come GF-B, uscita 24 ore più tardi (fine del giorno dopo). Un segnale mentre si è già dentro non aggiunge niente e sposta l'uscita a quella nuova.

## 6. Controlli (scritti prima)
* **Cancello 0**: nel 2021-2024 almeno 40 giorni di segnale per variante, altrimenti «inconcludente».
* **Giorni a caso**: per ogni evento un giorno dello stesso anno senza segnale, stessa ora d'entrata e stessa durata; 1.000 estrazioni (seme 295). La media netta per evento deve superare il 95-esimo percentile: è il controllo che separa la continuazione dall'essere comprati in un mercato che sale.
* **Spento nel tempo**: media lorda e netta per evento anno per anno.
* **F5 con altro nome**: non serve la quota di monete in comune (solo acquisto); si riportano le correlazioni settimanali con F5, F5 con la tendenza e Bitcoin.

## 7. Esame e lettura
1. **Da sola**: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` con le 3 varianti nel conto, ogni anno positivo, t robusto da 3, controllo dei giorni a caso passato.
2. **Come compagna** (regola del 15 dicembre, criteri della prova 224 senza modifiche): 80% base e 20% variante, riportato ogni lunedì, contro la base da sola e la base + 20% Bitcoin,
   con base F5 (`risultati_duecentocinquantasettesima/base_F5.csv.gz`) e F5 con la tendenza (`risultati_duecentottantanovesima/confronto_T1s_F5.csv.gz`); controllo con le settimane mescolate. Il controllo dei giorni a caso deve passare comunque.
Si riportano: eventi per anno, ora media d'entrata, rendimento medio nelle settimane con il Bitcoin oltre +5% e sotto -5%, senza i 5 eventi migliori, discesa, spese, funding.
Descrittivo, senza verdetto: la stessa serie al 300%.

## 8. Periodo, conto delle prove, consegna
Solo 2021-2024 (`research/VAULT.md`). Famiglia nuova «giornata di forte rialzo», 3 varianti. `duecentonovantacinquesima.py`, `RISULTATI_DUECENTONOVANTACINQUESIMA.md`,
`risultati_duecentonovantacinquesima/`, `research/trials/duecentonovantacinquesima.csv`. A schermo al massimo 20 righe. Prima del calcolo la verifica di strategy-researcher chiude le ambiguità.

## Chiuso prima del calcolo (sessione principale, 23 dicembre 2026, 08:29 UTC; verifica in `verifica_duecentonovantacinquesima.md`)
Le venti scelte della verifica sono accettate tutte, prima di vedere qualunque rendimento. Le principali:
1. **Giorni a caso**: un giorno dello stesso anno senza segnale **fino all'ora del segnale dell'evento** (non «in tutto il giorno», che guarda nel futuro e rende il controllo più facile). Decide questa
   lettura; quella alla lettera si scrive accanto senza peso.
2. Periodo dal 4 gennaio 2021 al 29 dicembre 2024. Paniere: 20 per volume medio fra le 100 di F5 della settimana; almeno 15 monete su 20 con le ore; segnale delle 23 ignorato.
3. Funding: i regolamenti dopo l'entrata fino all'uscita compresa. In GF-C un segnale nuovo sposta l'uscita senza costi e l'evento è la posizione intera; in GF-A lo stesso giorno a caso per Bitcoin ed Ether.
4. Compagne all'80% e 20% ogni lunedì, i criteri della 224 con 200 giri e seme 224, un verdetto per ogni base.
Cancello 0 passato in verifica: 179 giorni di segnale (GF-A), 118 (GF-B e GF-C), soglia 40.
