# Prova 88: i titoli di Stato negli ultimi giorni del mese (regole scritte prima del calcolo, 17 dicembre 2026)

## Perché
Hartley e Schwarz 2019, «Predictable End-of-Month Treasury Returns» (Rodney L. White Center, Wharton, working paper, `https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2019/12/17-19.Schwarz.pdf`; riassunto di CXO Advisory, `https://www.cxoadvisory.com/?p=32941`: campione 1990-2018, nel 2015-2018 l'effetto è più debole ma ancora significativo): i titoli di Stato americani rendono di più del normale verso la fine del mese. Spiegazione degli autori: domanda temporanea di chi segue gli indici e di chi aggiusta il portafoglio a fine mese, poi i prezzi tornano. Chi perde dall'altra parte: chi vende titoli di Stato negli stessi giorni per bisogno di rispettare un indice. Non lette per intero: le cifre dello studio e la finestra vanno ricontrollate; **la finestra qui sotto è scelta ora da noi, non presa dallo studio.** Video (solo come traccia, non ascoltato, guadagni dichiarati non contano): «Last Day Of The Month Trading Strategy - Ultimo Effect (Backtested)», `https://www.youtube.com/watch?v=H7asjNMQ0OU` (autore e data da verificare; parla di azioni, non di titoli di Stato).
**Cercato nel registro** («Hartley», «titoli di Stato», «IEF», «TLT», «fine mese», 28, 40, 45): la **28** e la **40** usano IEF e TLT solo come **ripiego** quando lo SPY è fuori; la **45** è il ribilanciamento dei fondi bilanciati (azioni contro obbligazioni); nessuna prova ha messo i titoli di Stato come **la** posizione con un calendario. **Famiglia nuova: «fine mese dei titoli di Stato» (vicine: 45 e 2).**
Stima nostra: 5 giorni su 21 a mercato, +1-2 punti l'anno sul capitale se l'effetto del 1990-2018 esiste ancora, probabilità 0,05; guadagno atteso circa 0,08. **Ordine: terzo.** Perché provarla: ha una ragione economica diversa da tutte le prove di calendario fatte sulle azioni, vive di una borsa che non dipende dai rialzi o dai cali dello SPY (correlazione da misurare accanto), e ha 2002-2015 accanto per vedere se l'effetto c'era prima.

## Dati (verificati, nessun rendimento)
`stock/ricerca/dati/p28_yahoo_IEF.csv` e `p28_yahoo_TLT.csv` (colonne `Date, AdjClose, Close, High, Low, Open`; 2002-07-30 / 2024-12-31, 5.645 righe, 0 buchi; `AdjClose` ha dentro gli interessi pagati: l'ETF stacca ogni inizio mese e il rendimento totale lo conta), `dati/SPY.csv`, `p61_fred_DTB3.csv` (con `contanti_giornalieri(indice)`). Nessun dato nuovo da scaricare. Solo fino al 31 dicembre 2024 (`vault.py`).

## Calendario (giorni di borsa, scritto ora)
`T0` = ultimo giorno di borsa del mese; `T−k` = k giorni di borsa prima. Ordini alla **chiusura** (asta); rendimento `AdjClose` su `AdjClose`; il calendario è noto in anticipo.

## Costi
0,01% per lato più la tassa SEC sulle vendite (0,00206%) come la prova 1 (IEF e TLT hanno scarti molto stretti: il 0,01% è prudente); niente prestito (solo lungo). Si paga solo quando la posizione cambia: 12 entrate l'anno.

## Varianti (6, tutte e sole queste)
1. **IEF (7-10 anni) negli ultimi 5 giorni**: lungo dalla chiusura di `T−5` alla chiusura di `T0` (5 giorni di rendimento), contanti il resto.
2. **TLT (oltre 20 anni)**: come la 1.
3. **IEF negli ultimi 3 giorni**: dalla chiusura di `T−3` a `T0`.
4. **IEF fino al giro**: dalla chiusura di `T−5` alla chiusura del secondo giorno di borsa dopo `T0` (7 giorni; attraversa lo stacco del primo del mese).
5. **Placebo spostato**: come la 1 con tutte le date spostate di 10 giorni di borsa.
6. **Controllo a caso**: 1.000 calendari casuali (seme 7) con 5 giorni consecutivi per mese, gli stessi anni; la 1 si confronta con la distribuzione.
Perché 6: il titolo base (1), la durata lunga (2), la finestra corta (3), la finestra che attraversa il giro (4), il placebo (5), il caso (6). Nessuna finestra scelta dopo.

## L'esame (2016-2024, oltre i contanti, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**. Tipo di serie: **lungo o fuori a zero → contanti tolti ogni giorno (C0)**. Sharpe oltre i contanti, t robusto da 3, probabilità con sconto **N = 8** (6 + le famiglie vicine 45 e 2; accanto, senza giudicare, N = 6 e N = tutte fino alla 85) almeno 0,80; **ogni anno solare positivo** (decide; il 2022 dei titoli di Stato è l'anno da guardare); la 1 sopra il 90° percentile del controllo (6) e sopra il placebo (5); batte lo SPY tenuto con probabilità almeno 0,80 **oppure**, essendo una posizione a metà tempo e non legata alla borsa, vale come compagna della regola del 15 dicembre accanto (letta solo accanto: SPY 80% + la 1 al 20% contro SPY 100%, con la stessa discesa o più bassa).
Accanto, senza giudicare: la colonna 2002-2015 (stesso codice; contanti prima del 2006 mancanti, vale senza interessi); rendimento medio per giorno nei 5 giorni contro gli altri giorni del mese (con il numero di giorni); correlazione con lo SPY nei giorni con SPY sotto −2%; anni 2018, 2020, 2022; lordo per entrata contro i costi; la finestra T−5..T0 senza la distribuzione (guadagno nei giorni dello stacco).
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test: `T−5` conta giorni di borsa; ordine alla chiusura del giorno scritto; l'ultima chiusura dell'anno è `T0` di dicembre; placebo spostato di 10 giorni; controllo a caso con seme 7 e 5 giorni consecutivi per mese; interessi dentro `AdjClose`; nessun dato dopo il 31/12/2024.

## Nota della sessione principale (17 dicembre 2026, prima del calcolo)
Decidono l'esame comune (`prova_001/esame.py` con `contanti=`, «ogni anno positivo») e il confronto con lo SPY con probabilità 0,80. La
«regola delle compagne» (base 20/80) è una decisione dell'area crypto: qui si calcola e si scrive solo accanto, non decide. N come scritto sopra.
Tassi: i file già in `stock/ricerca/dati/` (p61_fred_DFF.csv, p61_fred_DTB3.csv), niente scarichi da FRED.
