# Prova 54: il Bitcoin del fine settimana annuncia il lunedì dello SPY (14 dicembre 2026)

## Riepilogo
**Nessuna variante è promettente secondo l'esame scritto prima.** 8 varianti provate, 0 fallite, tutte registrate. La migliore per Sharpe (variante 3, solo i fine settimana forti) fa
Sharpe netto 0,13 contro 0,84 dello SPY, t robusto 0,41, probabilità con sconto N=8 0,08, probabilità di battere lo SPY 0,01, anni negativi 2020 e 2021. Le altre vanno da 0,07 a −0,94;
la 8 (solo le ultime 24 ore) ha t −3,06, cioè il segno è contrario alla regola; la variante opposta non era prevista e non è stata eseguita.
Non è un giudizio di credibilità (lo dà il revisore): con 0 su 8 non c'è nulla da mandare al revisore né da aprire sul periodo chiuso.

## La prova come è scritta (citata) e scala di tempo
Regole: `REGOLE.md` (commit d18befc dato dal brief; il log di git è bloccato dal controllo dell'area, non verificato da me). Letture: `VERIFICA.md` (scritto prima di ogni rendimento).
«`R(M) = Close_BTC(domenica prima di M) / Close_BTC(venerdì prima di M) − 1`»; «`RD(M) = Close_BTC(domenica) / Close_BTC(sabato) − 1`»; «`z(M) = R(M) / deviazione standard degli ultimi 52 valori di R`»;
«Ordine all'asta d'apertura del lunedì (prezzo `Open`), uscita all'asta di chiusura del lunedì (varianti 1-5, 7-8) oppure all'apertura del martedì (variante 6)»; «costi 0,01% per lato più tassa SEC sulle vendite;
prestito 0; mai leva sopra 1». Esame: Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto N = 8, ogni anno positivo, battere lo SPY con probabilità almeno 0,80 oppure Sharpe sopra lo SPY.
Scala di tempo: settimane (un ordine ogni lunedì di borsa aperto: 421 dal 04/01/2016 al 30/12/2024; 375 per le varianti con z, che aspettano i primi 52 fine settimana), conto sui giorni di borsa
(252 l'anno; 2.264 giorni, 2.008 per le varianti con z). Nessun seme (nessun caso casuale).
Ora del Bitcoin: il Close del giorno D è il prezzo delle 00:00 UTC del giorno D+1; il Close della domenica è quello di domenica 19:00-20:00 New York, 13,5-14,5 ore prima dell'asta d'apertura del lunedì; nessun prezzo
posteriore all'ordine (`VERIFICA.md` 1, testato).

## Implementazione (file, commit)
`stock/ricerca/prova_054/`: `scarica.py` (Yahoo BTC-USD, dati in `stock/ricerca/dati/p54_btc_usd.csv`, 3.288 giorni fino al 31/12/2024), `prova.py`, `test_prova054_tempi.py` (5 test passati: base del venerdì e domenica,
Close della domenica prima dell'Open del lunedì, z senza sguardo avanti e servono 52 valori, lunedì festa e venerdì festa, pesi e uguaglianze), `VERIFICA.md`, `risultati/` (`varianti.csv`, `varianti.json`,
`rendimenti_giornalieri.csv`, `pesi_per_ordine.csv`, `segnali_lunedi.csv`). Codice non committato (come da brief); il registro riporta il commit corrente e `d18befc` per le regole. Lancio: `python3 -m stock.ricerca.prova_054.prova`.

## Varianti provate
8 (tutte e sole quelle scritte), 0 fallite, nessuna nuova. Registro: `stock/ricerca/prova_054/risultati/varianti.csv` (8 righe + intestazione, solo aggiunta).
Esame: `prova_001/esame.py` (t robusto, giorni efficaci); sconto `prova_018/conto.py` con N = 8 e V = dispersione degli Sharpe delle 8 varianti senza quelle con |t| > 3 (`v_simmetrica`; la 8, t −3,06, ne resta fuori).
La probabilità senza sconto è accanto in `varianti.json`, non ufficiale.

## Risultati (2016-01-04 → 2024-12-31, netto di costi; SPY: Sharpe 0,84, +14,4% annuo composto, discesa −34%)
| var | regola | ordini | Sharpe | annuo comp. | discesa | t robusto | p sconto N=8 | p batte SPY | anni non positivi | beta | costo/ordine | costo/anno | Sharpe lordo | Sharpe 16-19 | Sharpe 20-24 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | p=+1 se R>0 altrimenti 0, apertura->chiusura lunedi' | 421 | 0,07 | 0.2% | -11% | 0,20 | 0,08 | 0,01 | 2016,2018,2021 | 0,04 | 2.2 pb | 0.56% | 0,24 | -0,77 | 0,74 |
| 2 | p=+1 se R>0 altrimenti -1, apertura->chiusura lunedi' | 421 | -0,43 | -2.3% | -21% | -1,42 | 0,00 | 0,00 | 2016,2018,2021,2023,2024 | -0,01 | 2.2 pb | 1.03% | -0,23 | -0,71 | -0,27 |
| 3 | p=+1 se z>+1, -1 se z<-1, altrimenti 0 | 375 | 0,13 | 0.3% | -8% | 0,41 | 0,08 | 0,01 | 2020,2021 | -0,01 | 2.2 pb | 0.26% | 0,23 | 0,29 | 0,05 |
| 4 | p=-1 se R>0 altrimenti +1 | 421 | 0,03 | -0.0% | -13% | 0,08 | 0,04 | 0,00 | 2017,2019,2020,2022,2023,2024 | 0,01 | 2.2 pb | 1.03% | 0,23 | 0,23 | -0,10 |
| 5 | p=clip(z/2,-1,+1) | 375 | -0,14 | -0.3% | -9% | -0,44 | 0,01 | 0,00 | 2018,2020,2021,2024 | -0,01 | 0.7 pb | 0.34% | 0,02 | -0,09 | -0,16 |
| 6 | come la 2, apertura lunedi' -> apertura giorno dopo | 421 | -0,43 | -3.1% | -27% | -1,27 | 0,00 | 0,00 | 2016,2017,2018,2021,2022,2023,2024 | 0,02 | 2.2 pb | 1.03% | -0,28 | -0,11 | -0,61 |
| 7 | p=+1 se R>0 e RD>0, -1 se R<0 e RD<0, altrimenti 0 | 421 | -0,73 | -3.2% | -25% | -2,44 | 0,00 | 0,00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0,01 | 2.2 pb | 0.75% | -0,56 | -0,82 | -0,68 |
| 8 | p=+1 se RD>0 altrimenti -1 | 421 | -0,94 | -4.7% | -35% | -3,06 | 0,00 | 0,00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0,02 | 2.2 pb | 1.03% | -0,73 | -0,92 | -0,96 |

Costo: circa 2,2 punti base per ordine con posizione (0,01% per due lati più la tassa); 0,7 per la variante 5 (pesi piccoli). I Sharpe sono sui giorni di borsa con zero dove non c'è posizione (quattro giorni su cinque
sono a zero): per questo il beta è vicino a zero (da −0,02 a 0,04) e la discesa è piccola.
Lordo contro netto per anno (guadagno annualizzato in %, `varianti.json`, campi `lordo_annuo_per_anno` e `netto_annuo_per_anno`): variante 1 lordo 2016…2024 = −0,4 / 1,8 / −10,2 / 1,2 / 9,6 / −5,0 / 3,6 / 5,9 / 0,7,
netto −0,9 / 1,1 / −10,8 / 0,6 / 8,9 / −5,5 / 3,2 / 5,4 / 0,1; le altre nel file.
Lunedì dopo un fine settimana di Bitcoin in calo di oltre il 5% (27 lunedì di borsa aperta, 28 fine settimana in tutto): SPY apertura→chiusura media −0,14%; guadagno medio netto della variante 2 (corto) +0,12%, della 8 +0,20%, della 4 (contrario) −0,16%.
Troppo pochi casi: un lunedì dello SPY ha deviazione circa 0,8%, errore standard circa 0,15%.
Correlazione con la prova 1 (la notte, ricalcolata dallo SPY, lordo): da −0,04 a 0,12 (la 6, che tiene la notte, 0,12); con le due serie della prova 36: da −0,06 a 0,20 (la variante 1, 0,20).

## Variante migliore e sua sensibilità alle varianti vicine
Migliore per Sharpe: variante 3 (0,13); non passa l'esame (anni 2020 e 2021 negativi, t 0,41, probabilità con sconto 0,08, probabilità di battere lo SPY 0,01). Vicine: la 5 (stessa z, peso continuo) fa −0,14; la 1 (stesso segno di R, senza corto) 0,07 e la 2 (con corto) −0,43; la 4
(segno opposto della 2) 0,03. **Il risultato non è stabile fra varianti vicine**: la 2 e la 4 sono una lo specchio dell'altra (lordo −0,23 e +0,23), ma i costi di 2,2 punti base su 421 ordini consumano tutto il +0,23 della 4.
Lo Sharpe lordo migliore è 0,24 (variante 1): troppo piccolo per i costi. Prima e dopo il 2020: la 1 va da −0,77 a +0,74, la 2 resta negativa in tutti e due (−0,71, −0,27), la 3 da 0,29 a 0,05: nessun cambio coerente dopo il 2020.

## Anomalie e possibili errori di motore o dati
Nessun errore di dati o di motore trovato. Note: (1) le regole parlano di 3.289 giorni di Bitcoin, lo scarico del periodo di sviluppo ne ha 3.288 (la riga in più è del 1° gennaio 2025, tagliata dal periodo chiuso). (2) Il Close di Yahoo coincide con l'Open del giorno dopo
(scarto mediano 0,02%): conferma l'ora della mezzanotte UTC. (3) Il log di git della cartella è bloccato dal controllo dell'area: i commit delle regole non sono verificati da me.

## Varianti non previste che proporrei (non eseguite)
- Il contrario della variante 8 (`p = +1` se `RD < 0`, `−1` se `RD > 0`: chi ha guadagnato nell'ultimo giorno del fine settimana perde il lunedì): la 8 ha t −3,06, Sharpe lordo −0,73, e lo stesso segno in 2016-2019 (−0,92) e 2020-2024 (−0,96). Ma è scelta dopo aver visto il risultato (rischio di adattamento): da provare solo come prova nuova, con regole scritte prima e con N contato, non come variante di questa.

## Domande aperte
1. Il Close di Yahoo per BTC-USD è il prezzo delle 00:00 UTC: confermato solo dallo scarto con l'Open del giorno dopo (mediano 0,02%), non da una fonte con le ore. Basta così o serve un controllo con barre orarie?
2. Il contrario della variante 8 si apre come prova nuova (famiglia nuova, N proprio) oppure si lascia?
3. Un lunedì festa si salta senza spostare l'ordine al martedì (letto dalle regole: «lunedì festa: si salta»). Corretto?

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md`. In breve: (1) ora del Close del Bitcoin = 00:00 UTC del giorno dopo; (2) venerdì di calendario come base, lunedì festa saltato ma il suo R resta nella storia dello z; (3) z con i 52 valori che finiscono in M, M compreso, ddof 1; (4) R = 0 va nel ramo «altrimenti»;
(5) rendimento del lunedì = chiusura/apertura aggiustate; variante 6 apertura aggiustata del giorno di borsa dopo, assegnata alla data del lunedì; (6) costi 0,01% per lato più tassa sul lato che vende, scalati con |p|; (7) serie dal primo lunedì con segnale, zero senza posizione, anni senza posizione a parte;
(8) «batte lo SPY» come nella prova 53 (probabilità almeno 0,80 oppure Sharpe più alto, valido per tutte perché tutte con corto o fuori); (9) prova 1 (la notte) ricalcolata dallo SPY perché non c'è una serie salvata.
