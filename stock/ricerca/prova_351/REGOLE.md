# Prova 351. Comprare chi crolla dopo la chiusura senza che la società abbia scritto niente, vendere all'asta del mattino dopo

Regole scritte il 1° gennaio 2027, prima di ogni rendimento. Sono stati solo contati i casi del 2019.

## Perché dovrebbe funzionare
Dopo le 16:00 si scambia pochissimo e chi deve vendere in fretta non trova compratori: accetta un prezzo troppo basso. La mattina dopo
tornano i compratori e una parte del calo rientra. Chi paga: il venditore impaziente o costretto della sera.

Fonti:
* Brian Walkup, «The Cost of Illiquidity: Evidence from After-Hours Trading», 2009, letto nel riassunto di CXO Advisory
  (https://www.cxoadvisory.com/calendar-effects/abnormal-returns-from-providing-liquidity-after-hours/). Scambi del 2006: all'apertura
  rientra il 40-65% della mossa serale, di più nei cali; con scambi serali molto alti la mossa invece continua. L'articolo originale non
  è stato letto.
* Barclay e Hendershott, «Liquidity Externalities and Adverse Selection: Evidence from Trading after Hours», 2004: dopo la chiusura gli
  scambi sono pochi, lo scarto è largo e chi scambia con chi sa di più perde.

Il rischio contrario è scritto fin da ora: molti cali serali hanno una notizia vera (giudizio di un'agenzia, vendita di un grosso
pacchetto, notizie di un concorrente) e non rientrano.

Parenti (solo nomi; domanda diversa, qui il prezzo è quello della seduta serale): 169 (liquidità all'asta di chiusura), 168 (ordini sotto
il prezzo all'asta d'apertura), 97 (inversione in giornata), 90 (balzi con e senza notizia).

## Dati (gratuiti, provati)
* Barre al minuto di Alpaca, `feed=sip`, `adjustment=raw`, 16:05-19:59 di New York, dal 2016. Provate sul 2019 intero.
* Universo e chiusura ufficiale: `ricerca/dati/barre_tutte.parquet` (`c_r`, `dollari`) e `ricerca/dati/legame_tutte.parquet`.
* Comunicati: elenco pubblico `data.sec.gov/submissions/CIK##########.json` (ora di accettazione, modulo, voci).
* SPY: barre al minuto e chiusura ufficiale grezza.

## Universo
Ogni primo giorno del mese le 300 società (con legame a una società, quindi niente fondi) con più dollari scambiati in media nei 60 giorni
prima (almeno 40 giorni), chiusura del giorno prima almeno 5 $. Fuori le società estere che depositano moduli 6-K: i loro conti non hanno
il comunicato 8-K. I titoli di prova della borsa si tolgono (`stock/README.md`).

## Segnale e ora in cui è noto
Primo minuto fra le 16:05 e le 19:59 in cui, tutte insieme:
1. il prezzo di chiusura del minuto è almeno il 3% sotto la chiusura ufficiale;
2. lo è anche tolta la mossa dello SPY nello stesso tempo (mossa del titolo meno mossa dello SPY al massimo -3%);
3. i dollari scambiati dalle 16:05 sono almeno 100.000 e al massimo il 5% della media giornaliera dei 60 giorni (scambi non anomali);
4. la società non pubblica i conti quella sera: nessun 8-K con voce 2.02 fra le 9:30 del giorno e le 9:30 del giorno dopo (la sera dei
   conti è annunciata con settimane di anticipo, quindi si sa);
5. nessun 8-K, 424B2, 424B4 o 424B5 accettato fra le 9:30 e l'ora dell'ordine.

Un solo segnale per titolo per sera. I dati gratuiti completi arrivano con 15 minuti di ritardo: **il segnale del minuto t si conosce e
si usa dal minuto t+16**.

## Entrata, uscita, quote, spese
* Al minuto t+16 ordine limite di acquisto con `extended_hours`, validità il giorno, al prezzo di chiusura del minuto t.
* Eseguito solo se una barra da t+16 in poi (fino alle 19:59) ha il minimo **sotto** il limite di almeno 0,01 $, con almeno tre volte i
  dollari del nostro ordine scambiati nelle barre che vanno sotto. Se non è eseguito, niente operazione. Segnali con t+16 oltre le
  19:58: saltati.
* Uscita: asta d'apertura della seduta dopo (`opg`). Se il titolo è sospeso, la prima asta disponibile.
* Solo quote intere. Posizione: 40% del valore del conto, al massimo 5 insieme (200%), prese nell'ordine in cui arrivano i segnali.
* Spese: 0,10% sull'entrata (fuori seduta, anche se è un ordine limite), 0 scarto all'asta più 0,0043 $ per azione per lato, tasse sulle
  vendite di `stock/README.md`, 6,75% l'anno sul debito oltre il 100% per le notti prese. Dividendi se c'è lo stacco.
* Conto di partenza 10.000 $. Contanti remunerati come fa l'esame.

## Versioni (tre)
* **A, fissata**: come sopra.
* B: A più il lato opposto (vendita allo scoperto di chi sale del 3% oltre lo SPY, stesse condizioni rovesciate, solo titoli facili da
  prestare, quote intere; comprati più venduti al massimo 200%).
* C: A con universo delle 1.000 società più scambiate (Walkup: rientra di più nei titoli piccoli).

## Casi contati (2019, versione A)
Conteggio con i filtri 1-4, il filtro 5 e l'esecuzione (senza la condizione dei tre volumi): 325 segnali; 181 eseguibili con scambi sotto
il 5% della media (nel primo conteggio il limite del 5% è applicato all'ora del segnale); di questi 113 erano sere dei conti, 11 avevano
un altro comunicato, 1 senza società, **restano 33 casi in 28 sere**, al massimo 3 nella stessa sera, 18 con segnale fra le 16 e le 17.
Il filtro delle società estere e quello dei tre volumi non erano nel conteggio: i casi veri saranno un poco meno. B e C non contate.

Dieci casi letti (PCG 10/1, AVGO 2/7, F 9/9, CRWD 10/9, KHC 16/9, AMAT 26/9, WDAY 15/10, NXPI 22/10, WORK 7/11, NTES 20/11): mosse fra
-3,0% e -4,9%; in sei o sette casi è probabile una notizia (a memoria, **non verificato**); NTES è una società estera la sera dei conti,
da qui il filtro sulle estere. Alcuni casi hanno uno o due soli minuti di scambi sotto il limite: da qui la condizione dei tre volumi.

## Conto a mente
33 operazioni l'anno per 40% del conto per 1,5% netto (metà di una mossa di circa 3,5%, meno le spese) fa circa **20% l'anno**. Ci arriva
solo se lo studio vale ancora e le notizie vere non mangiano il rientro: con 0,5% netto fa 7% e non batte la borsa. **I casi sono pochi**:
la prova va in fondo alla fila.

Anno di borsa in forte discesa: il conto è in contanti quasi sempre, compra solo cali più forti di quelli dello SPY e li tiene una notte;
può chiudere in guadagno.

## Lettura scritta prima (versione A, 2016-2024)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni con una discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato, 100 giri: per ogni caso si compra un titolo a caso dello stesso universo e della stessa sera, senza conti quella
   sera, all'ultimo prezzo dell'ora del segnale, stessa uscita. Il criterio 1 passa al massimo in 5 giri.
4. Esame intero (`ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti, t robusto da 3,
   probabilità da 0,80.
5. Almeno 150 operazioni nel 2016-2024 e almeno 10 in ogni anno; se no la prova si dice non misurabile.

Da riportare accanto: quante società del campione non hanno il legame, esito con entrata allo 0,30%, quanti ordini non eseguiti, esito
dei soli segnali fra le 16:05 e le 16:59.

## Periodo chiuso (2025-2026)
Stesso codice, una volta sola, solo dopo tutto il resto e il PASS del revisore. Passa se rende più dello SPY degli stessi giorni con una
discesa non peggiore e chiude in guadagno oltre gli interessi sui contanti.

## Cosa la fa fallire
Il rientro mediano fra il prezzo d'entrata e l'asta è sotto le spese; il guadagno viene da meno di 10 casi; un anno in perdita; il
rimescolato passa più di 5 volte su 100.

## Non verificato
* Che nelle barre serali di Alpaca non ci siano scambi stampati in ritardo o fuori prezzo: il ricercatore controlla 20 esecuzioni sugli
  scambi singoli (`/v2/stocks/trades`) prima dei rendimenti.
* Che un ordine limite serale al minimo segnato sarebbe stato davvero eseguito sul conto.
