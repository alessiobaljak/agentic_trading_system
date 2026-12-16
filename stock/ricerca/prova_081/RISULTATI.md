# Prova 81: il carry delle valute con i fondi CurrencyShares, risultati (16 dicembre 2026)
**Cosa può sbagliare (in cima):** (1) tassi interbancari di oggi (possono essere stati corretti) e ritardo scelto di 2 mesi; (2) i soldi della vendita allo scoperto non fruttano (lettura prudente, approvata): la base porta un costo fisso di circa mezzo tasso dei contanti e anche il placebo (Sharpe mediano -0,57) lo porta; (3) prestito 1% ipotizzato (senza prestito V1 ha Sharpe -0,08, con 3% -0,39); (4) periodo corto, 2007-2024; (5) codice non committato, log di git bloccato (commit regole 0ec221d dal brief); (6) i file dei tassi li ha messi la sessione principale (FRED non rispondeva da qui).
### Riepilogo
**Nessuna variante passa: non promettente.** 6 varianti registrate (5 giudicate + placebo). Migliore per Sharpe: la 5 (carry grande, solo con 2 punti di differenza di tasso): Sharpe oltre i contanti 0,06, +0,2% l'anno, t robusto 0,30, probabilità con sconto N=8 0,23, 7 anni negativi su 16; batte il paniere (0,93) e il placebo (rango 0,999) ma non lo SPY (0,00; Sharpe SPY 0,79). Base (V1): Sharpe -0,18, -0,9% l'anno, t -0,80, 9 anni negativi, discesa -27%; rango nel placebo 0,96 (sopra il 90° percentile) ma paniere solo 0,64.
### La prova come è scritta e scala di tempo
`REGOLE.md` (commit 0ec221d): classifica per tasso all'ultimo giorno di borsa del mese, ordine all'apertura del primo giorno dopo, ribilancio mensile, 6 fondi, giudizio 2009-2024 oltre i contanti, N=8; scala mensile, conto su 252 giorni. 13 letture in `VERIFICA.md`.
### Implementazione
`scarica.py`, `prova.py` (motore a più corse insieme), `test_prova081_regole.py` (7 test passano). Non committato.
### Varianti provate
6 (V1 base, V2 solo lunghe, V3 tre contro tre, V4 filtro VIX, V5 carry grande, V6 placebo 1.000 corse seme 7), tutte in `risultati/varianti.csv`; dettagli `varianti.json`, serie `rendimenti_giornalieri.csv`, `placebo_sharpe.csv`.
### Risultati (2009-2024 oltre i contanti: Sharpe | annuo | discesa | t | anni negativi | costo per cambio)
V1 -0,18 | -0,9% | -27,2% | -0,80 | 9 | 0,034% ; V2 -0,20 | -1,0% | -29,4% | -0,85 | 8 | 0,034% ; V3 -0,19 | -0,8% | -19,1% | -0,80 | 11 | 0,023% ; V4 -0,37 | -1,1% | -21,0% | -1,59 | 12 | 0,034% ; V5 0,06 | +0,2% | -10,6% | 0,30 | 7 | 0,034%. Paniere Sharpe -0,26; SPY 0,79. Placebo: mediana -0,57, 90° percentile -0,28, massimo 0,12, 0,5% con Sharpe positivo.
V1 accanto: 2016-2024 Sharpe -0,40 (5 anni negativi); 2008 -15,4% (Sharpe -1,34, discesa -18%); 2018 -5,1%; 2020 -2,2%; 2021 +2,0%; 2022 -5,5%. V5: 2008 -15,4%, 2018 -1,4%, 2020 0,0%, 2022 -5,2%. V4 (filtro): 2008 -3,5%.
Origine del rendimento (V1, % del capitale l'anno): interessi dei fondi +0,67, cambio -0,41, lordo +0,26, costi -0,05, prestito -0,51, interessi sui contanti +0,54. Lordo per cambio 0,176% contro costo 0,034% (5,1 volte): il lordo è troppo piccolo, non i costi; 24 cambi in 16 anni. Per valuta (V1, % l'anno): AUD +0,31, JPY +0,33, EUR +0,15, GBP -0,10, CAD -0,40, CHF -0,02.
Probabilità di battere il placebo (mediana): V1 0,96, V5 1,00; di battere lo SPY: 0,00 per tutte. Sconto N=6, N=79, N=righe: V1 0,04/0,01/0,00; V5 0,27/0,08/0,01.
### Variante migliore e sensibilità
V5, ma +0,2% l'anno e t 0,30; le vicine (V1, V3) -0,18/-0,19: il numero di valute non cambia il segno; il filtro VIX (V4) peggiora (-0,37, 130 cambi). Nessun prestito (0%, 3%) dà uno Sharpe positivo alla base.
### Anomalie
Nessun errore di motore o dati. Notato: FXY parte il 13/2/2007 (regole: 3/2007); 3 mesi di classifica con pari merito; salti di prezzo oltre il 5% in un giorno (FXA 6, FXB 2, FXF 2) non corretti.
### Varianti non previste che proporrei (non eseguite)
Lettura B dei contanti (la vendita frutta il tasso): toglierebbe circa 0,5 punti di costo ma il lordo resta 0,26%; non credo cambi l'esito.
### Domande aperte
Il revisore decide se contare anche il 2008 (V1 e V5 -15%).
### Letture scelte
Le 13 di `VERIFICA.md` e in più: la serie comincia all'ordine del 2/4/2007; lo sconto di ogni periodo usa V dai gruppi delle varianti 1-5 dello stesso periodo; N delle righe = righe dei varianti.csv delle prove fino alla 79.
