# Prova 49: la posizione dei grandi speculatori nei futures (CFTC) per decidere lo SPY, risultati (14 dicembre 2026)

## Riepilogo
**Non promettente: nessuna delle 8 varianti passa l'esame** (periodo 10 giugno 2013 - 31 dicembre 2024, 2.911 giorni, 139 mesi, solo periodo di sviluppo).
Migliore per Sharpe: la variante 2 (fondi con leva sull'S&P, contro la folla, solo comprato o fuori): Sharpe 0,58, t robusto 2,01, anni non positivi
2018 e 2022, probabilità di battere lo SPY 0,18 (SPY: Sharpe 0,84 sugli stessi giorni). Le versioni con corto non guadagnano: le varianti 1, 3, 4, 5, 8
hanno Sharpe fra -0,10 e 0,14. Il segnale «contro la folla» dei fondi con leva e «con la folla» (variante 3) sono lo specchio uno dell'altro
(correlazione -1,00 dei rendimenti): nessuno dei due lati ha dentro un segnale distinguibile dal caso (t robusto 0,14 e -0,26).

## La prova come è scritta (citata) e scala di tempo
«Posizione netta di un operatore = (lunghe − corte) / open_interest. Punteggio z = (netta − media delle ultime 156 settimane) / deviazione delle
stesse 156 settimane, solo settimane già note (la settimana del martedì X è nota il venerdì X+3 alle 15:30). Ordine all'asta di chiusura del
lunedì dopo [...]; tenuta fino al lunedì dopo; se il lunedì è festa, il primo giorno aperto. Peso sullo SPY p, mai con leva sopra 1 [...]; costi: 1,5 punti
base per lato all'asta di chiusura (prova 30, fascia 1-25), tassa SEC sulle vendite, prestito 0 per lo SPY.» Esame: «Sharpe netto, t robusto da 3,
probabilità che non sia fortuna almeno 0,80 con sconto N = 8 (famiglia nuova), ogni anno solare positivo, batte lo SPY con probabilità almeno 0,80
oppure, per le varianti con corto, guadagno per unità di rischio sopra lo SPY.» Scala di tempo: decisione settimanale (lunedì), rendimenti giornalieri,
mesi per il controllo del calendario. Regole: `REGOLE.md` (commit 5727c66 dal brief). Letture: `VERIFICA.md` (scritto prima di calcolare i rendimenti).

## Implementazione (file, commit)
`scarica.py` (CFTC, API aperta senza chiave, solo righe fino al 31/12/2024; i file stanno in `stock/ricerca/dati/p49_cftc_*.csv`),
`prova.py` (8 varianti, nessun caso casuale: nessun seme), `test_prova049_calendario.py` (4 test passati: venerdì → lunedì, venerdì di festa → lunedì
dopo, lunedì di festa → martedì, nessuno sguardo nel futuro e finestra non piena), `varianti.csv`, `risultati/` (`varianti.json`, `rendimenti_giornalieri.csv`,
`pesi_per_ordine.csv`, `correlazioni.csv`). Commit del codice: nessuno (non committato, come chiesto). Commit delle regole: 5727c66 dal brief.

## Varianti provate (8, tutte e sole quelle scritte; nessuna interrotta)
1 fondi con leva S&P contro la folla; 2 come la 1 solo comprato; 3 fondi con leva con la folla; 4 gestori contro la folla; 5 gestori con la folla;
6 intermediari con la folla; 7 fondi con leva sui titoli di Stato (5 scadenze) contro la folla, sullo SPY; 8 media dei pesi di 1 e 6.
Registro: `/home/user/agentic_trading_system/stock/ricerca/prova_049/varianti.csv` (8 righe).

## Risultati (costi netti: 1,5 punti base a lato + tassa SEC; SPY sugli stessi giorni: Sharpe 0,84, 14,2% l'anno somma)
| var | Sharpe | annuo somma | t robusto | prob. sconto N=8 | prob. battere SPY | discesa max | anni non positivi | beta | cambi di segno | costo l'anno |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0,04 | 0,4% | 0,14 | 0,11 | 0,00 | -24% | 2013, 2017, 2018, 2021, 2022, 2024 | -0,10 | 74 | 15,2 punti base |
| 2 | 0,58 | 3,9% | 2,01 | 0,79 | 0,18 | -16% | 2018, 2022 | 0,22 | 0 | 7,4 |
| 3 | -0,06 | -0,7% | -0,26 | 0,05 | 0,00 | -26% | 2014, 2015, 2016, 2019, 2020, 2023, 2024 | 0,10 | 74 | 15,1 |
| 4 | 0,07 | 0,8% | 0,28 | 0,16 | 0,00 | -26% | 2015, 2017, 2019, 2021, 2023, 2024 | 0,17 | 59 | 11,2 |
| 5 | -0,10 | -1,0% | -0,35 | 0,05 | 0,00 | -39% | 2013, 2014, 2016, 2018, 2020, 2022 | -0,17 | 59 | 11,4 |
| 6 | 0,20 | 2,2% | 0,68 | 0,31 | 0,01 | -27% | 2013, 2015, 2017, 2019, 2021, 2024 | 0,07 | 30 | 7,8 |
| 7 | 0,43 | 4,4% | 1,60 | 0,62 | 0,06 | -25% | 2013, 2014, 2015, 2018, 2020, 2021 | 0,25 | 25 | 5,9 |
| 8 | 0,14 | 1,3% | 0,53 | 0,23 | 0,01 | -18% | 2013, 2017, 2018, 2019, 2021, 2022, 2024 | -0,01 | 49 | 9,4 |

Accanto: Sharpe mensile uguale al giornaliero entro 0,04; probabilità senza sconto (regola di prima, N=1): 0,56 / 0,98 / 0,40 / 0,61 / 0,36 / 0,75 /
0,94 / 0,70; la 2 e la 7 passerebbero quella soglia ma non battono lo SPY. Nelle 233 settimane in cui lo SPY scende (rendimento medio -1,69% a settimana) la
variante 1 rende +0,01%, la 2 -0,41%, la 7 -0,47%, la 6 +0,02%, la 8 +0,02%: nessuna protegge in modo utile (la 2 e la 7 perdono perché restano lunghe).
Correlazioni: 1 e 3 -1,00 (specchio), 4 e 5 -1,00, 4 e 6 0,80, 8 con 1 e 6 0,82. Per anno della variante 2 (annuo somma): 2013 +0,3%, 2018 -0,5%, 2022 -6,8%, 2020 +12,4%.
La variante 2 ha peso medio 0,24 sullo SPY (beta 0,22): è in sostanza una quota piccola di SPY, che rende meno dello SPY intero.

## Variante migliore e sua sensibilità alle varianti vicine
Migliore: la 2 (Sharpe 0,58). Le varianti vicine: la 1 (stessa informazione con corto) ha Sharpe 0,04: il valore della 2 viene dal solo lato comprato,
cioè dal fatto di essere investita in parte in un mercato che sale, non dal segnale; la 3, lo specchio, è -0,06. La 7 (titoli di Stato) è la seconda (0,43)
con t 1,60 e cambi di segno rari, ma anche lei con beta 0,25 e i 6 anni non positivi. Nessuna conferma incrociata fra operatori diversi: 4 e 5 sono
specchi e non guadagnano. Sensibilità non misurata oltre le 8 varianti (le regole non ne ammettono altre).

## Anomalie e possibili errori di motore o dati
* Nessun errore trovato nei dati: 760 settimane, nessun duplicato, nessun vuoto, nessun buco oltre 8 giorni; 7 rapporti datati lunedì invece che martedì (feste).
* Il «175 mesi» delle regole non regge con la finestra di 156 settimane: i pesi partono il 10 giugno 2013 (139 mesi, tutti presenti; 2010-2012 senza peso e non
  giudicati). Variante 7: stessa partenza delle altre per confronto, anche se la sua storia dei titoli di Stato permetterebbe di partire prima.
* Date di pubblicazione stimate (venerdì, o lunedì dopo se il venerdì è festa federale): le chiusure del governo (ottobre 2013, dicembre 2018 - gennaio 2019)
  ritardarono i rapporti e non si può sapere dai dati: possibile piccolo sguardo avanti in quelle settimane (non cambia l'esito: tutte le varianti sono lontane dalla soglia).
* I valori della CFTC sono quelli scaricati il 14 dicembre 2026 (possibili correzioni successive: non misurabili).
* Il contante non rende nulla (nessun interesse), il corto non paga e non incassa prestito: dichiarato; con l'interesse sul contante le varianti con quota fuori
  guadagnerebbero qualcosa in più (2010-2015 tassi quasi zero, dopo no), ma non abbastanza per battere lo SPY (non calcolato: sarebbe una variante non prevista).
* Test dei mesi 2013: il primo anno vale solo da giugno (7 mesi).

## Varianti non previste che proporrei (non eseguite)
* Nessuna con altri parametri (sarebbe adattare). Se si vuole un'idea vicina: la stessa informazione usata come filtro sul rischio (metà peso quando la
  posizione dei fondi con leva è estrema, in un senso o nell'altro) su un portafoglio già lungo, invece di un segnale direzionale; da scrivere come prova nuova.
* Le stesse otto con l'interesse sul contante, solo per capire il peso del contante fuori mercato (non cambia il verdetto atteso).

## Domande aperte
1. Il «175 mesi» (calendario da giugno 2010) e la finestra di 156 settimane non stanno insieme: ho preso 139 mesi dalla partenza dei pesi (VERIFICA.md punto 3). Va bene?
2. «Battere lo SPY per le varianti con corto»: ho letto «Sharpe sopra quello dello SPY»; nessuna variante lo raggiunge, quindi la lettura non cambia l'esito.
3. Il periodo chiuso (2025-2026) non è stato toccato né scaricato: le regole dicono «già scaricabili, non guardati»; apertura solo per chi passa esame e revisione (nessuna).
4. Ricordo: il registro dei commit di git per questa cartella è bloccato dal controllo dell'area; il commit 5727c66 viene dal brief e non l'ho verificato.
