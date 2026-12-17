# Prova 94: i grandi del settore guidano i piccoli (ritardo fra azioni dello stesso settore) (regole scritte prima del calcolo, 17 dicembre 2026)

## Perché
Fonte: libreria del proprietario (non nel repository), LIB-0324 «Industry return of big firms (IndRetBig)» (Hou, «Industry information diffusion and the lead-lag effect in stock returns», Review of Financial Studies 2007), LIB-0594 «Stock Market Prices Do Not Follow Random Walks» (Lo e MacKinlay, Review of Financial Studies 1988), LIB-0366 «Price delay r square» (Hou e Moskowitz 2005). Idea: la notizia di un settore entra prima nel prezzo delle grandi società e arriva con ritardo (da 1 a 4 settimane) in quelle piccole dello stesso settore. Chi perde: chi detiene le piccole e non aggiorna. Dichiarato da Hou: il segnale è concentrato nelle piccole e poco seguite.
**Cercato nel registro** («Hou», «Lo e MacKinlay», «ritardo», prove 11, 18, 46, 82, 91): la 46 contiene IndRetBig solo come dato mensile del pacchetto OAP (3 versioni, nessuna passa); la 91 usa i **conti** di un'azienda per i colleghi; la 11 e la 82 settori contro settori (fondi). **Nessuna prova usa il rendimento dei grandi di ogni settore SIC a 3 cifre, giornaliero e settimanale, per le piccole dello stesso settore.** Famiglia nuova: «ritardo grandi-piccoli». Vicine: 11, 46, 82, 91.
Costi: le piccole costano di più; per questo l'universo si ferma alle 1.000 più scambiate. Stima nostra, non misura: 4-8 punti l'anno in pari se regge, probabilità 0,04; **guadagno atteso circa 0,25**.

## Dati (già in casa; i file ci sono)
Le 500 più scambiate: `giornalieri_universo(500)`; dalla 501ª alla 1.000ª: `dati/p21_giornalieri_nuove.csv.gz` (prova 21; le 500 seguenti per dollari scambiati del mese prima, prezzo almeno 5 $); settore: `dati/sec_sic.csv` (SIC a **tre** cifre; i settori con meno di 6 azioni dell'universo nel mese non entrano; il codice è quello di oggi, non storico: limite scritto, come la 91). «Grandi» = le 500 più scambiate; «piccole» = la 501ª-1.000ª (variante 6: dentro ogni settore, il terzo con più dollari scambiati contro il resto). `dati/SPY.csv`, contanti. Periodo 2016-2024. Il periodo chiuso non si legge.

## Segnale e tempi
Alla chiusura di venerdì (ultimo giorno di borsa della settimana) o del giorno t (variante giornaliera): `G(s)` = rendimento medio a pesi uguali delle azioni **grandi** del settore s nella finestra (1 settimana, 1 giorno o 4 settimane secondo la variante), meno il rendimento medio di tutte le grandi. Settori ordinati per `G`: **lunghe le piccole** dei 3 settori con `G` più alto, **corte le piccole** dei 3 con `G` più basso (pesi uguali dentro la gamba; 50% lungo e 50% corto). Le grandi **non** si negoziano. Entrata all'apertura del giorno di borsa dopo; tenuta 1 settimana (1 giorno per la variante giornaliera, 4 settimane per la 3).

## Costi
Come la 91 (0,01% per lato a mercato all'apertura + 0,02% di scarto; prestito del corto 2% l'anno, accanto 0%/3%); si paga solo quando la posizione cambia.

## Varianti (6, tutte e sole queste)
1. Finestra **1 settimana**, tenuta 1 settimana (Hou).
2. Finestra **1 giorno**, tenuta 1 giorno (ritardo breve di Lo e MacKinlay).
3. Finestra **4 settimane**, tenuta 4 settimane.
4. Come la 1 ma solo dove `|G|` supera il 75° percentile dei 252 giorni prima (notizia grande).
5. Come la 1 con le piccole **più lente**: la metà delle piccole con il beta più basso verso il proprio settore nei 252 giorni prima.
6. **Controllo a caso**: come la 1 ma i settori dei grandi sono assegnati a caso ai gruppi di piccole (1.000 estrazioni, seme 7); la 1 si confronta con la distribuzione.
Perché 6: settimana (1), giorno (2), mese (3), solo notizie grandi (4), piccole lente (5), caso (6). Nessuna soglia scelta dopo.

## L'esame (2016-2024, oltre i contanti, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`. Serie in pari, già oltre i contanti. Sharpe, t robusto da 3, probabilità con sconto N = 10 (6 + le famiglie vicine 11, 46, 82, 91; accanto N = 6 e N = tutte fino alla 91) almeno 0,80; ogni anno solare 2016-2024 positivo; la migliore fra 1-5 sopra il 95° percentile del controllo (6); batte lo SPY tenuto con probabilità almeno 0,80.
Accanto, senza giudicare: correlazione con il rimbalzo settimanale della 4 (è la stessa cosa?); settori e piccole per settimana; beta; anni 2018, 2020, 2022; guadagno lordo contro costi.

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md` (quota di azioni con SIC, settori per settimana), test: le grandi non entrano nella gamba negoziata; il segnale usa solo la chiusura prima dell'entrata; l'universo del mese usa solo il mese prima; la 6 usa il seme 7; nessun dato dal 2025.
