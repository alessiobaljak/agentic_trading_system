# Prova 262 (BF): G11 e F5 con la folla dei conti di Bybit

**Servono i dati di Bybit** (`research/bybit/scarica_bybit.py`: «rapporto», giorno per giorno, dal 2020, anche monete tolte; arrivati il 18 dicembre alle 23:58 UTC,
`ops/results/bybit/LEGGIMI.md`). Controllo del dato prima di ogni calcolo: copertura per moneta e per anno, giorni
mancanti; sotto il 60% delle monete dell'universo di G11 in un anno, quell'anno non si calcola e si scrive.

## Da dove viene
* Il rapporto dei conti dei perpetui di Binance si scarica solo per gli ultimi 30 giorni: per questo la prova 185 (FF) ha usato l'interesse aperto
  su dollari scambiati (misura di dimensione, t 0,41 contro F5, bocciata). Il rapporto di Bybit è un'altra misura: **quanti conti, non quanti
  dollari**, quindi la folla piccola. Fonte: Schmeling, Schrimpf e Todorov (BIS WP 1087, 2023: posizioni affollate e rendimenti dei perpetui);
  Barber, Odean e Zhu (RFS 2009: i piccoli investitori sbagliano insieme, e il prezzo si muove poi contro di loro). Chi perde: la folla di
  conti piccoli dalla parte che già paga il funding.
* Valore del dato per l'altra priorità: un dato mai usato nella ricerca (`--cerca "rapporto dei conti"`: 0 risultati; 11 e 185 usano altre misure).

## BF: G11 e F5 con la folla dei conti (monete scelte dal funding come oggi)
Per ogni moneta e giorno: q = quota di conti in acquisto di Bybit, in rango fra le monete del giorno. **A**: tengono il posto solo le monete del lato
venduto con q sopra la mediana e quelle del lato comprato con q sotto la mediana (la folla dalla parte che paga); le altre escono dalla lista e il
peso va alle rimaste. **B**: pesi come oggi moltiplicati per (1 + rango centrato di q, da −0,5 a +0,5) nel verso giusto, poi riportati al 150%
per lato. Su G11 e F5 (300%, motore della 257 e della 174): 4 varianti. Monete senza dato Bybit quel giorno: restano con il peso di prima.
**Cancello 0 (regola del 12 dicembre)**: le liste di A sono sottoinsiemi di quelle di G11/F5, quindi la quota in comune è alta per costruzione e
non conta; si scrive la correlazione per rango fra q e il segnale della base fra le monete del giorno (soglia: oltre 0,6 in valore assoluto = la
folla è solo il funding con un altro nome, la prova non va avanti) e la quota delle monete **sullo stesso lato** fra A e la base. Il verdetto si dà
sulla **differenza con la base** nello stesso motore, settimana per settimana (t con le settimane efficaci almeno 2).

## Esame, periodo chiuso, conto
Esame in vigore (`asticella.esame`), Sharpe corretto da 0,80, nessun anno negativo, t da 3 per BY (che è una strategia di posizione) e per BF
l'esame sulla differenza. Solo sviluppo (VAULT). Famiglia nuova «folla dei conti Bybit» (prove 262 e 263): BF 4 serie in questa prova. Atteso se riesce: BF circa 6
punti l'anno su 300% (probabilità circa 12%, dopo il no della 185), BY circa 4 punti (probabilità circa 15%).

## Nota della sessione principale (19 dicembre 2026)
Regole di strategy-scout (giro delle 08:17 del 18 dicembre), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_folla_dei_conti_bybit_2026-12-18.md`). **I dati di Bybit** sono in `ops/results/bybit/` (scaricati dalla macchina il 18 dicembre, `LEGGIMI.md`): si leggono **solo i file degli anni 2020-2024** (`rapporto_2020.csv.gz` ... `rapporto_2024.csv.gz` e gli altri dati degli stessi anni); i file del 2025 e del 2026 sono il periodo chiuso (`research/VAULT.md`) e non si aprono. La riga di funding di LDOUSDT con l'ora 0 del 1970 (`funding_1970.csv.gz`) si scarta. La quota di conti in acquisto è la colonna `quota_acquisto` del file `rapporto`, una riga al giorno (ora d'inizio del giorno, UTC): per la decisione delle 00:00 del giorno d vale la riga del giorno d−1. Le monete di Bybit si abbinano a quelle di Binance per nome del contratto (stesso simbolo). Riferimento di F5: dal suo motore sugli stessi giorni (mai `risultati_ventiquattresima`, voce P44). Prova 260 (stessa ipotesi con i conti di Binance, da sola fra le monete): no.
