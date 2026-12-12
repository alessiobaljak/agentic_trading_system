# Prova 8: risultati (12 dicembre 2026)

## Riepilogo
Nessuna delle 3 varianti passa, con nessuna delle due uscite. Prima della tassa e dei costi il guadagno è già leggermente negativo (da −1,3% a −2,2% l'anno): non c'è
l'effetto della letteratura su SPY nel 2016-2024; i costi (0,03206% per operazione) lo peggiorano di circa 8 punti l'anno. Anni positivi: nessuno nelle varianti 1 e 2.
Le due uscite (chiusura barra 15:59, chiusura ufficiale) danno lo stesso esito. Non giudico la credibilità.

## La prova come è scritta e scala di tempo
Regole: `prova_008/REGOLE.md` (committate prima del calcolo; la sessione ha vietato a me di aprire la storia di git, ho solo verificato che il file esiste e non è modificato nel
repo). Scala di tempo: mezz'ora (entrata all'apertura della barra delle 15:30, uscita alla chiusura della barra delle 15:59), un giorno di borsa alla volta; esame su giorni di borsa, 252 l'anno.
Varianti: 1 S=r1; 2 S=r1+r12; 3 S=r1 solo se |r1| sopra la mediana dei 252 giorni prima. Costo 0,02% + 0,01% + 0,00206% per operazione. Esame come prova 1.

## Implementazione
`prova_008/prova.py` (comandi `scarica` e `calcola`; usa `dati_comuni.barre_alpaca`, `vault`, `prova_001/esame.py` senza modificarli). Scelte in `VERIFICA.md` (scritto prima del calcolo).
Commit: file non ancora committati (nessun commit fatto da me). Seme: nessuna parte casuale.
Dati: 881.934 barre al minuto di SPY 09:30-15:59 + 2.264 barre giornaliere (2016-01-04 / 2024-12-31). Giorni con barre 2.264, validi 2.238 (22 saltati per barre mancanti
nelle finestre, comprese le mezze sedute; 4 per chiusura di ieri assente). Validi per anno 246-251. Un solo salto di r1 oltre il 5% (24/3/2020, +5,8%, vero). Differenza fra chiusura 15:59 e chiusura ufficiale: mediana 0, media −0,001%, 2 giorni oltre 0,5% (minimo −2,2%); 6 giorni dove la 15:59 di ieri differisce dall'ufficiale oltre 0,5% (ci sono sulla r1).

## Varianti provate
6 righe (3 varianti × 2 uscite; l'uscita ufficiale è una seconda lettura, non una variante nuova) in `prova_008/varianti.csv`. Nessuna fallita.

## Risultati (netto dei costi; giorni = giorni della serie; sh = Sharpe su 252 giorni)
| variante, uscita | giorni | operaz. (lunghi/corti) | lordo annuo | netto composto annuo | discesa max | sh | t robusto | prob. | beta | alfa annuo (t) | giorni in guadagno | anni positivi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1, 15:59 | 2238 | 2232 (1247/985) | −1,48% | −9,21% | −57,9% | −1,89 | −5,55 | 0,00 | 0,030 | −10,1% (−6,4) | 40,0% | 0 su 9 |
| 2, 15:59 | 2238 | 2237 (1278/959) | −1,88% | −9,59% | −59,6% | −1,97 | −6,64 | 0,00 | 0,034 | −10,6% (−7,1) | 40,4% | 0 su 9 |
| 3, 15:59 | 1986 | 977 (586/391) | −2,15% | −6,04% | −39,2% | −1,35 | −4,20 | 0,00 | 0,027 | −6,6% (−4,7) | 20,7% (42,1% fra le operazioni) | 0 su 8 |
| 1, ufficiale | 2238 | 2232 | −1,32% | −9,06% | −57,3% | −1,94 | −5,36 | 0,00 | 0,020 | −9,7% (−5,9) | 40,3% | 0 su 9 |
| 2, ufficiale | 2238 | 2237 | −1,66% | −9,38% | −58,8% | −2,01 | −6,43 | 0,00 | 0,023 | −10,2% (−7,0) | 40,5% | 0 su 9 |
| 3, ufficiale | 1986 | 977 | −1,99% | −5,88% | −38,2% | −1,39 | −4,05 | 0,00 | 0,016 | −6,3% (−4,5) | 20,8% | 0 su 8 |

Costo medio per operazione 0,03206% (fisso). SPY tenuto da chiusura a chiusura negli stessi giorni: Sharpe 1,08, rendimento annuo 18,2% (18,8% per i giorni della variante 3), discesa −24,5%.
Probabilità di battere lo SPY 0,00 per tutte; beta fra −0,3 e +0,3 in tutte (soddisfatta, ma non basta). Controllo a 65 ritardi: t da −4,4 a −7,3, stessa conclusione.
Probabilità non ufficiale «con tutte le 10 famiglie» (V = varianza degli Sharpe delle 3 varianti, vedi VERIFICA punto 12): 0,00 per tutte.
Ultimi 5 anni (2020-2024): Sharpe 15:59: −1,56 / −1,66 / −1,38; netto annuo −9,2% / −9,8% / −7,0%. I 5 anni peggiori (rendimento composto): v1 15:59: 2021 −15,5%, 2022 −12,2%, 2017 −9,9%, 2018 −9,5%, 2016 −8,9%;
v2: 2021 −14,9%, 2016 −9,8%, 2018 −9,4%, 2022 −9,3%, 2017 −9,3%; v3: 2021 −10,2%, 2022 −9,8%, 2020 −6,6%, 2024 −6,2%, 2018 −5,8%. Tutti gli anni negativi (v3: 2016 è fuori, i 252 giorni).
Dettagli e tutte le cifre per anno: `risultati/risultati.json`; serie giornaliere nette: `risultati/rendimenti_*.csv`.
Nota di lettura: i giorni in guadagno della variante 3 (20,7%) contano anche i giorni a zero senza operazione; fra le operazioni il 42,1%.

## Variante migliore e sensibilità
La meno peggio è la 3 (netto −6,0% l'anno, Sharpe −1,35), perché fa meno operazioni (977) e quindi paga meno costi. Non è «migliore» in senso positivo. Le tre varianti e le due uscite hanno lo stesso segno e la stessa conclusione.

## Anomalie e possibili errori di motore o dati
Nessun errore trovato. Il segno lordo negativo è piccolo (−1,3/−2,2% l'anno) e dà un controllo di coerenza: con segno invertito si avrebbe circa +1,5% lordo, non abbastanza per i costi (+8 punti); non l'ho provato come variante.
Le barre al minuto di Alpaca includono ore fuori seduta (filtrate). Le barre 1Day hanno l'indice a mezzanotte ora di New York.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte. (Il segno invertito non è proposto: il lordo è troppo vicino a zero perché copra i costi.)

## Domande aperte
1. Uscita: ho seguito le regole (chiusura della barra delle 15:59) come principale e riportato accanto l'ufficiale, anziché il contrario indicato dal brief; l'esito non cambia.
2. «Barre mancanti nella finestra»: letto come una sola barra mancante nelle 90 barre (09:30-09:59 e 15:00-15:59) scarta il giorno; non provata una lettura più morbida (26 giorni su 2.264 saltati, l'effetto sarebbe minimo).
3. Il giorno dopo una mezza seduta è saltato (manca la 15:59 di ieri), come da lettera delle regole.
4. La probabilità con 10 famiglie usa una V mia (VERIFICA punto 12): se serve la V ufficiale, la deve dare la sessione principale; non cambia nulla qui (probabilità già 0,00).
5. I file di prova 8 non sono ancora committati: lo fa la sessione principale.

## Elenco delle letture delle regole che ho dovuto scegliere
Vedi `VERIFICA.md` punti 1-14 (uscita, barre mancanti, giorno dopo mezza seduta, calendario, segno zero, mediana, serie dell'esame, costi, confronto con lo SPY, probabilità di battere lo SPY, regola per «passa», probabilità a 10 famiglie, dati, seme).
