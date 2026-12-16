# Prova 83: il ciclo della Fed in settimane, lo SPY solo nelle settimane pari dopo la riunione (regole scritte prima del calcolo, 16 dicembre 2026)

## Perché
Cieslak, Morse e Vissing-Jorgensen 2019, «Stock Returns over the FOMC Cycle», *Journal of Finance* 74(5), 2201-2248 (SSRN 2687614): nel 1994-2016 il premio delle azioni sui buoni del Tesoro è stato guadagnato **tutto** nelle settimane 0, 2, 4 e 6 contate dalla riunione programmata della Fed (la settimana 0 comincia il giorno prima dell'annuncio); nelle settimane dispari il premio è circa zero. Una strategia dentro solo nelle settimane pari ha Sharpe 0,92 contro 0,45 dello SPY tenuto (riassunto CFA Institute 2020; da ricontrollare, non letto per intero). Motivo economico dato dagli autori: la Fed alza o abbassa il rischio con comunicazioni fuori dalle riunioni («put della Fed»); chi perde dall'altra parte è chi vende azioni nelle settimane pari senza accorgersi del ciclo. Lo studio finisce nel 2016: il **2016-2024 è quasi tutto fuori dal suo periodo** (si ricorda che i fattori pubblicati spesso si indeboliscono dopo la pubblicazione, 2019).
**Cercato nel registro** («ciclo», «Cieslak», «settimane pari», «FOMC cycle»): nessuna riga. La 17 usa la Fed solo per le 24 ore **prima dell'annuncio** (Lucca e Moench), non il ciclo di 6-8 settimane. **Famiglia nuova: «ciclo della Fed in settimane» (vicina: 17).**
Stima nostra: se regge, +3-5 punti l'anno oltre i contanti con metà del tempo a mercato (meno discese: nelle settimane dispari non si è dentro), probabilità 0,10; guadagno atteso circa 0,4. **Ordine: primo.** Il lungo-corto (variante 2) guadagna nei cali solo se le settimane dispari perdono davvero: è una domanda della prova, non una promessa.

## Dati (verificati, nessun rendimento)
* Date delle riunioni programmate: `stock/ricerca/prova_017/date_fomc.csv` (71 riunioni dal 27 gennaio 2016 al 18 dicembre 2024, fonte federalreserve.gov, già verificata nella prova 17: `FONTE_RIUNIONI_FED.md`). Le riunioni fuori programma non contano (tolte come nella 17). Il periodo comincia dal **28 gennaio 2016** (la riunione di dicembre 2015 non è nel file: nessun dato nuovo da scaricare).
* SPY, QQQ, IWM giornalieri (apertura e chiusura aggiustate) da Alpaca: file già scaricati in `stock/ricerca/dati/` (prove 8, 14, 17, 19); contanti `contanti_giornalieri(indice)`; solo fino al 31 dicembre 2024 (`vault.py`).

## Segnale e tempi
Per ogni riunione con annuncio nel giorno `A` (giorno di calendario): la **settimana `k`** (k = 0, 1, 2, ...) copre i giorni di calendario da `A + 7k − 1` a `A + 7k + 5`; la settimana 0 comincia il giorno prima dell'annuncio, come nello studio. Si continua fino alla riunione dopo (le settimane dopo la 7 si contano ancora: k pari o dispari secondo la regola). Un giorno di borsa appartiene alla settimana del suo giorno di calendario. **Il calendario è noto in anticipo** (le date della Fed si pubblicano un anno prima): nessun dato futuro.
Posizione nella settimana pari: l'ordine è alla **chiusura** (asta) dell'ultimo giorno di borsa prima del primo giorno della settimana; l'uscita è alla chiusura dell'ultimo giorno di borsa della settimana (il rendimento dei giorni è chiusura su chiusura). Settimane pari consecutive non esistono (la dispari le separa); se un giorno di festa unisce due confini, si tiene la posizione.

## Costi
0,01% per lato all'asta più la tassa SEC sulle vendite (0,00206%), come la prova 1; prestito del corto 1% l'anno (accanto 0% e 3%). Si paga solo quando la posizione cambia.

## Varianti (6, tutte e sole queste)
1. **Base**: SPY comprato nelle settimane pari, contanti nelle dispari.
2. **Lungo e corto**: SPY comprato nelle settimane pari e **venduto allo scoperto** nelle dispari (guadagna nei cali solo se le dispari perdono).
3. **QQQ** come la 1.
4. **IWM** come la 1.
5. **Contrario** (controllo): SPY comprato solo nelle settimane dispari. Se la 5 guadagna quanto la 1, il ciclo non c'è.
6. **Controllo a caso**: 1.000 calendari della variante 1 con il ciclo **spostato** di 1-13 giorni (seme 7, uguale per tutti gli anni, stessa regola pari/dispari); la 1 si confronta con la distribuzione.
Perché 6: base (1), lato corto (2), due fondi diversi (3, 4), il contrario (5), il caso (6). Nessuna finestra o settimana scelta dopo.

## L'esame (28 gennaio 2016 - 31 dicembre 2024, oltre i contanti, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**: Sharpe oltre i contanti, t robusto da 3, probabilità con sconto **N = 7** (6 + la famiglia vicina 17; accanto, senza giudicare, N = 6 e N = tutte fino alla 82) almeno 0,80; **ogni anno solare positivo** (decide; letture più larghe solo accanto); batte lo SPY tenuto con probabilità almeno 0,80; la variante 1 sopra il **90° percentile** dei 1.000 calendari spostati e sopra la variante 5.
Accanto, senza giudicare: rendimento medio per settimana pari e dispari (con il numero di settimane); anni 2018, 2020, 2022; quota di tempo a mercato; Sharpe dello SPY nelle sole pari contro le sole dispari anno per anno; lettura «Sharpe sopra lo SPY con discesa massima più bassa di almeno 8 punti»; controllo spostando di 7 giorni.
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test: la settimana 0 comincia il giorno prima dell'annuncio; riunioni fuori programma assenti; ordine alla chiusura prima della settimana; il corto paga il prestito; spostamento del placebo con seme 7; nessun dato dopo il 31/12/2024.
