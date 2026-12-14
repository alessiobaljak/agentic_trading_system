# Prova 57: il contrario delle ultime 24 ore di Bitcoin prima della riapertura della borsa (regole scritte prima del calcolo, 14 dicembre 2026)

## Cos'è e cosa NON è (da leggere per primo)
Questa idea **nasce dopo aver visto un risultato**: nella prova 54 la variante 8 (`+1` se Bitcoin sale nelle ultime 24 ore prima del lunedì, altrimenti `−1`) ha dato t robusto −3,06
e Sharpe lordo −0,73, con lo stesso segno in 2016-2019 (−0,92) e 2020-2024 (−0,96). Il contrario è stato scelto guardando quei numeri, **non è una scoperta indipendente**: sugli stessi lunedì
dello stesso periodo il lordo del contrario è, per costruzione, lo specchio (cambia solo il caso `RD = 0`, e il segno dei costi). Quindi:
* **Famiglia nuova** («Bitcoin e riapertura»), ma lo sconto conta tutto: **N = 12** = le 8 varianti della prova 54 + le 4 di questa. N non toglie però il difetto di scelta dopo il risultato:
  il verdetto sul 2016-2024 di V1 è «già in parte noto»; la prova vera è solo il periodo chiuso (2025-), che si apre una volta sola se l'esame e il revisore passano (`stock/VAULT.md`).
* Poche varianti, vicine, fissate qui: **4**. Nessuna soglia ritoccata dopo.
* Ragione economica (ipotesi, **non provata**): dalla domenica sera i futures sullo S&P 500 e il Bitcoin si muovono insieme con flussi di piccoli operatori; il prezzo d'apertura del lunedì incorpora
  quel movimento (e lo esagera), poi nella seduta torna indietro. Chi perde: chi compra all'apertura inseguendo il movimento del fine settimana. Se vero, funziona **sia nei rialzi sia nei ribassi** (lungo-corto
  in pari). Studi vicini, **non letti per intero**: Hamao, Masulis e Ng 1990 (RFS 3); Lin, Engle e Ito 1994 (RFS 7, «Do bulls and bears move across borders?», rendimenti di giorno e di notte); Berkman, Koch, Tuttle e Zhang
  2012 (JF 67, «Paying attention: overnight returns and the hidden cost of buying at the open»: i prezzi d'apertura sono gonfiati dall'attenzione dei piccoli operatori e poi tornano indietro).
* Altri giorni dopo le feste (Bitcoin scambia mentre la borsa è chiusa): **sì, ha senso**, e sono le varianti 2 e 3. Il caso è lo stesso (nessun prezzo dello SPY per più di 24 ore; il Bitcoin dice cosa è successo nel frattempo).
  Eventi: circa 6 lunedì festa l'anno (riapre il martedì) e circa 3 altre feste in settimana (giovedì del Ringraziamento, 4 luglio, Natale, Capodanno, 19 giugno dal 2022): ~80 eventi in 9 anni, troppo pochi per t da 3 da soli;
  la variante 2 serve a vedere se il segno regge fuori dai lunedì, non a passare l'esame da sola.

## Dato (già verificato il 14 dicembre 2026 con la prova 54; nessuna richiesta nuova)
Yahoo `BTC-USD`, giornaliero, file `stock/ricerca/dati/p54_btc_usd.csv` (3.288 giorni, 1° gennaio 2016 - 31 dicembre 2024, tutti i giorni). `Close(D)` = prezzo alle 00:00 UTC di D+1 (fine di D, 19:00-20:00 New York). SPY da
`stock/ricerca/dati/SPY.csv` (`Open` aggiustato, `Close`), QQQ da `stock/ricerca/dati/QQQ.csv`. Calendario di borsa = i giorni con una riga dello SPY (nessun elenco di feste esterno). Nessun dato dal 2025 (`vault.taglia`).

## Segnale e tempi
Giorno di riapertura `M` = ogni giorno di borsa il cui giorno di calendario precedente `D−1` non ha seduta (sabato-domenica, o festa). `RD(M) = Close_BTC(D−1) / Close_BTC(D−2) − 1`: le 24 ore di Bitcoin che finiscono
13-14 ore prima dell'asta d'apertura di `M` (lunedì: domenica contro sabato, come la V8 della prova 54; martedì dopo festa del lunedì: lunedì contro domenica; dopo una festa di giovedì: giovedì contro mercoledì). Nessuna informazione dopo l'ordine.
Ordine all'**asta d'apertura di M** (`Open`), uscita all'**asta di chiusura di M** (`Close`). Posizione `p = −1` se `RD > 0`, `+1` se `RD < 0`, `0` se `RD = 0` (esattamente il contrario della V8 della 54).
Costi: 0,01% per lato (SPY e QQQ, come le prove 1 e 54) più tassa SEC sulle vendite (0,00206%); prestito 0; mai leva sopra 1; denaro fuori senza interesse.

## Varianti (4, tutte e sole queste)
1. SPY, solo i **lunedì** (riapertura dopo sabato-domenica), regola sopra.
2. SPY, solo i **giorni dopo una festa in settimana** (martedì dopo lunedì festa; giorno dopo una festa tra martedì e giovedì; i lunedì dopo un venerdì festa restano nella 1).
3. SPY, **tutte le riaperture** (unione di 1 e 2).
4. QQQ, tutte le riaperture (stesso segnale; il Bitcoin è più legato ai titoli tecnologici).
Perché 4: la tesi (1), il campione delle feste da solo (2), la regola intera (3), lo strumento più sensibile (4). Niente varianti con soglie, niente tenuta più lunga, niente versione «comprato o fuori».

## L'esame (2016-2024)
`ricerca/prova_001/esame.py`: Sharpe netto, t robusto da 3, probabilità che non sia fortuna almeno 0,80 con sconto **N = 12** (V = dispersione degli Sharpe delle 4 più le 8 della 54, senza quelle con |t| > 3, come nella 54), ogni anno solare positivo,
batte lo SPY con probabilità almeno 0,80 oppure guadagno per unità di rischio sopra lo SPY. Accanto, senza giudicare: lordo e netto per anno, 2016-2019 contro 2020-2024, beta sullo SPY, **correlazione con la V8 della prova 54 (attesa −1)**,
correlazione con la prova 1 e la 36, rendimento medio per evento della 2 (con errore standard). Controllo dati prima del conto: tutte le riaperture trovate dal calendario SPY elencate in `risultati/riaperture.csv` (lunedì festa e venerdì festa a mano).
Per il revisore: scrivere nel verdetto che la direzione è stata scelta dopo il risultato; il t di V1 e V3 non è indipendente da −3,06.

## Cosa si consegna
`prova.py`, `RISULTATI.md`, `varianti.csv` (4 righe), `risultati/riaperture.csv`, test (Close della domenica prima dell'Open del lunedì; martedì dopo lunedì festa usa lunedì contro domenica; venerdì festa lascia il lunedì nella 1; V1 = −V8 della 54 al lordo).
