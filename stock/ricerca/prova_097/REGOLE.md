# Prova 97: inversione in giornata fra azioni (dalle 15:30 alla chiusura) (regole scritte prima del calcolo, 17 dicembre 2026)

## Perché
Fonte: libreria del proprietario (n. 15 dell'immagine «20 strategie quant»); Heston, Korajczyk e Sadka, «Intraday patterns in the cross-section of stock returns», Journal of Finance 2010; Campbell, Grossman e Wang, «Trading volume and serial correlation in stock returns», Quarterly Journal of Economics 1993 (chi vende per fretta sposta il prezzo, chi dà liquidità lo incassa dopo). **Cercato nel registro**: la 14 usa la *stessa mezz'ora dei giorni prima* (non l'inversione del giorno): lordo Sharpe 3,80 ma i costi la uccidono (circa 9,6 punti base di costo contro 2 di guadagno); la 19 usa SPY, QQQ, IWM e 30 azioni (non 500, non l'inversione fra azioni); la 4 è il rimbalzo **della settimana**; la 18 ha segnali a chiusura. **Nessuna prova fa il rimbalzo dall'apertura alle 15:30 fino alla chiusura fra 500 azioni.** Rischio principale: è la 14 in altra veste: l'effetto lordo può esserci ma restare sotto i costi (due ordini al giorno su molte posizioni). Stima nostra: guadagno atteso circa 0,05 (probabilità 0,03).

## Dati (già in casa: niente da scaricare per V1-V4 e V6)
Le barre da 30 minuti delle 500 azioni dell'universo del mese (2016-2024) sono già in `dati/p14_AAAA-MM.csv.gz` (colonne simbolo, giorno, slot, Open, Close, Volume; slot 0 = 9:30, **slot 12 = 15:30-16:00**). Si usano: Open dello slot 0, Close dello slot 11 (segnale alle 15:30), Open e Close dello slot 12 (entrata e uscita). Per V5 (uscita all'apertura del giorno dopo) le barre giornaliere (`giornalieri_universo(500)`). **Se servissero barre da 1 minuto**: 500 azioni × 2.250 giorni × 390 minuti = circa 440 milioni di barre; Alpaca le dà **gratis** (conto base) ma in volume: circa 44.000 richieste, circa 4 ore di scarico e 15-20 GB (stima nostra); la 19 ne ha già 33,6 milioni (30 azioni). Non servono per queste regole.

## Segnale e tempi
Ogni giorno alle 15:30 (chiusura della barra 11): R = Close slot 11 / Open slot 0 − 1 per ciascuna delle 500 azioni dell'universo del mese; si escludono quelle con apertura oltre il 10% sopra o sotto la chiusura di ieri. **Compra** il quintile con R più basso, **vendi** il quintile con R più alto, pesi uguali, in pari in dollari; il resto del rischio di mercato coperto con lo SPY (beta a 252 giorni). Entrata all'apertura della barra 12; uscita alla chiusura della barra 12 (V1-V4, V6) o all'apertura del giorno dopo (V5).

## Varianti (6, tutte e sole queste)
1. Quintili, uscita alla chiusura, come sopra.
2. Decili invece dei quintili.
3. Solo le azioni con volume della mattina sopra la mediana dei 20 giorni prima.
4. Solo i giorni in cui lo SPY dalle 9:30 alle 15:30 si è mosso meno dell'1%.
5. Come la 1, uscita all'apertura del giorno dopo (barre giornaliere).
6. **Controllo a caso**: come la 1 con i rendimenti R mescolati fra le azioni di ogni giorno (1.000 estrazioni, seme 7); la 1 si confronta con la distribuzione.
Accanto, senza giudicare: correlazione con le serie delle prove 4 e 14; lordo contro costi per anno; 2018, 2020, 2022.

## Costi e esame
Costi confermati dal proprietario: commissione 0,05% a mercato per lato (0,02% con ordine limite accanto) + scarto 0,02% per lato (0,01% sullo SPY); prestito del corto 2% l'anno (accanto 0% e 3%); guadagno lordo scritto accanto, come nella 14. Esame: `stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; 2016-2024 soltanto (periodo chiuso, `stock/VAULT.md`); t robusto da 3; probabilità con sconto (N = 6 + famiglie vicine 4, 14, 18, 19; accanto N = 6 e N = tutte) almeno 0,80; ogni anno solare positivo; batte lo SPY tenuto con probabilità almeno 0,80; la migliore fra 1-5 sopra il 95° percentile del controllo.

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), test: il segnale usa solo barre fino allo slot 11; l'universo del mese usa solo il mese prima; il seme è 7; nessun dato dal 2025.
