# Prova 263 (BY): Bitcoin ed Ether in acquisto quando i conti di Bybit sono in maggioranza venditori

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

## BY: Bitcoin ed Ether in acquisto quando i conti di Bybit sono in maggioranza venditori (i rialzi)
Ogni giorno alle 00:00 con il rapporto fino alle 00:00: se la quota di conti in vendita su BTCUSDT (ETHUSDT) è nel terzo più alto dei 365 giorni
prima (rango su finestra mobile), si compra quel perpetuo con il 100% del conto (50% e 50% se tutti e due), altrimenti contanti; a mercato, funding
vero, spese e scarto della prova 185. 2 varianti fisse: A la quota dell'ultimo giorno, B la media di 3 giorni. Giorni dal 1 gennaio 2021 (la finestra
dei 365 giorni parte dal 2020) al 31 dicembre 2024. **Condizione «a mercato fermo»** come per 208-210: parte nuova = rendimento della regola meno la
quota di giorni in mercato × rendimento medio di BTC; t robusto almeno 2. Famiglia con BT (Bitfinex corti, bozza del 16 dicembre): se le due passano
si guarda la correlazione fra le serie prima di contarle come due.

## Esame, periodo chiuso, conto
Esame in vigore (`asticella.esame`), Sharpe corretto da 0,80, nessun anno negativo, t da 3 per BY (che è una strategia di posizione) e per BF
l'esame sulla differenza. Solo sviluppo (VAULT). Famiglia nuova «folla dei conti Bybit» (prove 262 e 263): BY 2 serie in questa prova. Atteso se riesce: BF circa 6
punti l'anno su 300% (probabilità circa 12%, dopo il no della 185), BY circa 4 punti (probabilità circa 15%).

## Nota della sessione principale (19 dicembre 2026)
Regole di strategy-scout (giro delle 08:17 del 18 dicembre), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_folla_dei_conti_bybit_2026-12-18.md`). **I dati di Bybit** sono in `ops/results/bybit/` (scaricati dalla macchina il 18 dicembre, `LEGGIMI.md`): si leggono **solo i file degli anni 2020-2024** (`rapporto_2020.csv.gz` ... `rapporto_2024.csv.gz` e gli altri dati degli stessi anni); i file del 2025 e del 2026 sono il periodo chiuso (`research/VAULT.md`) e non si aprono. La riga di funding di LDOUSDT con l'ora 0 del 1970 (`funding_1970.csv.gz`) si scarta. La quota di conti in acquisto è la colonna `quota_acquisto` del file `rapporto`, una riga al giorno (ora d'inizio del giorno, UTC): per la decisione delle 00:00 del giorno d vale la riga del giorno d−1. Le monete di Bybit si abbinano a quelle di Binance per nome del contratto (stesso simbolo). Riferimento di F5: dal suo motore sugli stessi giorni (mai `risultati_ventiquattresima`, voce P44). Prova 260 (stessa ipotesi con i conti di Binance, da sola fra le monete): no.
