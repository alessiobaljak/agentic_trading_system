# Prova 92: il momento fra azioni con il rischio dosato (Barroso e Santa-Clara; Daniel e Moskowitz) (regole scritte prima del calcolo, 17 dicembre 2026)

## Perché
Fonte: libreria del proprietario (non nel repository), LIB-0240 «Momentum Has Its Moments» (Barroso e Santa-Clara, Journal of Financial Economics 2015), LIB-0237 «Momentum Crashes» (Daniel e Moskowitz, JFE 2016), LIB-0258 e LIB-0410 (Jegadeesh e Titman 1993), LIB-0288 (momento sui residui, Blitz, Huij e Martens 2011), LIB-0325 (momento a 6 mesi, Avramov e altri). Idea: il momento (comprare i vincitori degli ultimi 12 mesi, vendere i perdenti) guadagna quasi sempre, ma crolla dopo i ribassi grandi quando la borsa rimbalza (2009, 2020-2021). Il rischio del momento si prevede bene dalla sua stessa volatilità recente: scalando la quota per volatilità costante lo Sharpe sale da circa 0,5 a circa 1,0 (Barroso e Santa-Clara, 1927-2011, dichiarato dagli autori). Chi perde: chi compra a prezzi alti dopo il rimbalzo e chi vende i vincitori per ribilanciare.
**Cercato nel registro** («Barroso», «Daniel», «Moskowitz», «momento», prove 18, 29, 31, 46, 47, 60): il segnale grezzo è già nelle prove 18, 31 e 46 (dato OAP: Mom6m, Mom6mJunk, FirmAgeMom sono i più vicini, Sharpe 0,76-0,81, t robusto 2,6-2,8, ma con anni negativi; nessuno passa lo sconto N = 636). **Nuovo qui**: nessuna prova dosa il rischio del momento con la sua volatilità (la 60 dosa lo SPY, non il momento). **Motivo scritto con onestà**: l'idea nasce dal vedere che gli anni negativi del momento stanno dove il rischio del momento è alto; il dosaggio però è quello pubblicato nel 2015 (finestra 126 giorni, volatilità bersaglio fissa), nessun numero scelto dopo. Famiglia vicina: «momento» (18, 31, 46), contata nello sconto.
**Guadagna anche quando la borsa scende?** Sì: lungo e corto in pari. Stima nostra, non misura: 4-8 punti l'anno sul capitale se regge, probabilità 0,10; **guadagno atteso circa 0,6**.

## Dati (già in casa, nessuno da scaricare)
`dati_comuni.giornalieri_universo(500)` e `universo_mensile(500)` (le 500 azioni più scambiate, aggiustate, 2016-2024); per il segnale servono 12 mesi prima, quindi si comincia il 1° gennaio 2017 e si giudica 2017-2024 (**un anno in meno dell'esame consueto: scritto**; «ogni anno positivo» conta 2017-2024). `dati/SPY.csv`; `contanti_giornalieri(indice)`. Il periodo chiuso non si legge (`VAULT.md`).

## Segnale e tempi
Ogni primo giorno di borsa del mese, con i dati fino alla chiusura del giorno prima: per ogni azione dell'universo del mese, rendimento da 252 a 21 giorni prima («12-1»); decili; lunghi il decimo più alto, corti il più basso, pesi uguali dentro ogni gamba, ogni gamba 50% del capitale prima del dosaggio. Entrata all'apertura del primo giorno di borsa del mese, uscita all'apertura del mese dopo; chi resta dalla stessa parte non si scambia.
**Dosaggio** (varianti 2-5): quota del mese = `σ_bersaglio / σ_stimata`; `σ_stimata` = deviazione standard annua dei rendimenti giornalieri della coppia lungo-corto grezza (senza costi) negli ultimi 126 giorni di borsa fino alla chiusura prima del mese; `σ_bersaglio` = 12% annuo (fisso); quota massima 1,5.

## Costi
Come la 91: 0,01% per lato a mercato all'apertura + 0,02% di scarto sui titoli più la tassa SEC; prestito del corto 2% l'anno (accanto 0%/3%). Si paga solo quando la posizione cambia (anche per il dosaggio: cambiare quota costa).

## Varianti (6, tutte e sole queste)
1. Segno 12-1 **grezzo**, nessun dosaggio (riferimento, dentro lo sconto).
2. 12-1 **dosato** (Barroso e Santa-Clara).
3. 12-1 dosato **e** metà quota quando lo SPY ha reso meno di 0 negli ultimi 24 mesi (stato «ribasso», Daniel e Moskowitz in versione semplice, soglia fissa 0).
4. Momento sui **residui**: rendimento giornaliero meno beta × SPY (beta dai 252 giorni prima), somma dei residui da 252 a 21 giorni diviso la sua deviazione standard (Blitz e altri), dosato come la 2.
5. **6-1** (da 126 a 21 giorni prima) dosato come la 2 (il segnale più vicino nella 46).
6. **Controllo a caso**: come la 2 ma i decili sono pescati a caso ogni mese (1.000 estrazioni, seme 7), stesso dosaggio e costi; la 2 si confronta con la distribuzione.
Perché 6: grezzo (1), dosato (2), stato di ribasso (3), residui (4), orizzonte (5), caso (6). Nessuna soglia scelta dopo.

## L'esame (2017-2024, oltre i contanti, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`. Serie in pari, già oltre i contanti. Sharpe, t robusto da 3, probabilità con sconto N = 10 (6 + le famiglie vicine 18, 29, 31, 46; accanto, senza giudicare, N = 6 e N = tutte fino alla 91) almeno 0,80; **ogni anno solare 2017-2024 positivo**; la migliore fra 2-5 sopra il 95° percentile del controllo (6); batte lo SPY tenuto con probabilità almeno 0,80 (lettura accanto: la base 20/80, la decide la sessione principale).
Accanto, senza giudicare: Sharpe della 1 contro la 2 (il dosaggio aiuta?), quota media e massima, beta e correlazione con lo SPY, anni 2018, 2020, 2022, guadagno lordo contro costi, scambi al mese.

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test: il dosaggio usa solo i 126 giorni prima; il segnale salta il mese più recente; entrata all'apertura del primo giorno; la 6 usa il seme 7; nessun dato dal 2025.
