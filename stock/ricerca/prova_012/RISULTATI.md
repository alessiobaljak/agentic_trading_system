# Prova 12: la notte fra azioni con pochi cambi, risultati (periodo di sviluppo, fino al 31 dicembre 2024)

Codice `prova.py` (dalla radice: `python3 -m stock.ricerca.prova_012.prova`; importa `prepara`, `carica`, `regressione` dalla prova 6 senza modificarla), scelte in `VERIFICA.md` (scritto prima del calcolo, nessuna cambiata dopo), registro `varianti.csv` (9 righe: 3 varianti x 3 modi di costo, tutte riuscite), serie e numeri in `risultati/`. Nessun seme (calcolo deterministico). Non giudico la credibilità. Sharpe su 252 giorni, senza tasso senza rischio. Il «costo medio al giorno» = senza costi meno netto (comprende tassa SEC e prestito).

## Esito secondo l'esame scritto prima: NESSUNA variante passa (con metà costi, il verdetto).

## La prova come è scritta
Segnale della prova 6 con finestra 252 giorni (almeno 200 notti valide). Tre varianti: (1) ribilancio mensile, 10% comprati e 10% venduti, posizioni tenute giorno e notte, 0,01% per cambio; (2) solo la notte, solo le prime 100 per scambi, 10 per lato, 0,01% per lato; (3) solo la notte, elenco fisso per il mese, costi della prova 6 a metà. Esame: probabilità non fortuna ≥ 0,80, ogni anno positivo, t robusto ≥ 3, beta fra −0,3 e +0,3, Sharpe più alto dello SPY.

## Risultati

| Variante | Costi | Giorni | Rend. annuo | Sharpe | Discesa max | t robusto | Prob. non fortuna | Costo medio/giorno | Giorni in guadagno | Anni non positivi | Sharpe SPY | Beta giorno/notte | Alfa annuo (t) | Sharpe 2020-24 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 mensile, giorno e notte | metà costi (verdetto) | 2055 | -0,7% | 0,01 | -38,6% | 0,04 | 0,52 | 0,0064% | 50,7% | 2017,2018,2019,2023 | 0,88 | 0,01/-0,05 | -0,0% (-0,0) | 0,24 |
| 1 | costi pieni | 2055 | -0,8% | 0,01 | -38,8% | 0,02 | 0,51 | 0,0067% | 50,6% | 2017,2018,2019,2023 | 0,88 | 0,01/-0,05 | -0,1% (-0,0) | 0,24 |
| 1 | senza costi | 2055 | 0,9% | 0,13 | -35,0% | 0,40 | 0,65 | 0 | 51,0% | 2017,2018,2019,2023 | 0,88 | 0,01/-0,05 | 1,6% (0,3) | 0,34 |
| 2 notte, prime 100 | metà costi (verdetto) | 2063 | 1,7% | 0,22 | -25,8% | 0,65 | 0,74 | 0,0280% | 51,7% | 2018,2019,2023 | 0,87 | 0,02/0,07 | 1,9% (0,5) | 0,30 |
| 2 | costi pieni | 2063 | -3,3% | -0,28 | -37,2% | -0,81 | 0,21 | 0,0480% | 49,5% | 2018,2019,2022,2023 | 0,87 | 0,02/0,07 | -3,1% (-0,9) | -0,12 |
| 2 | senza costi | 2063 | 9,2% | 0,92 | -16,0% | 2,69 | 1,00 | 0 | 54,9% | 2019,2023 | 0,87 | 0,02/0,07 | 9,0% (2,5) | 0,88 |
| 3 notte, lista mensile | metà costi (verdetto) | 2054 | -1,4% | -0,17 | -24,5% | -0,48 | 0,31 | 0,0521% | 49,7% | 2017,2018,2019,2023 | 0,88 | 0,01/0,03 | -1,3% (-0,5) | 0,27 |
| 3 | costi pieni | 2054 | -11,7% | -1,78 | -65,9% | -5,13 | 0,00 | 0,0961% | 42,6% | tutti i 9 anni | 0,88 | 0,01/0,03 | -12,4% (-5,1) | -1,03 |
| 3 | senza costi | 2054 | 12,4% | 1,74 | -8,7% | 5,02 | 1,00 | 0 | 58,2% | 2023 | 0,88 | 0,01/0,03 | 11,8% (4,8) | 1,82 |

Tutte e tre le varianti: beta dentro ±0,3; Sharpe non più alto dello SPY; probabilità di battere lo SPY non raggiunta.

## Dettagli
* Variante 1: 98 ribilanci fatti, 9 saltati (meno di 100 eleggibili con segnale: all'inizio); cambio medio per ribilancio 0,71 del capitale. Il costo è minimo (0,006% al giorno, in gran parte prestito) ma **anche senza costi il segnale tenuto un mese non rende** (Sharpe 0,13): l'effetto della notte non sopravvive alla tenuta di giorno e notte per un mese.
* Variante 2: 200 giorni saltati (meno di 50 eleggibili nelle prime 100 con segnale valido, soprattutto il 2016), 10 uscite senza apertura. Senza costi Sharpe 0,92 (t 2,69); con metà costi 0,22; la più vicina, ma niente t da 3, 3 anni negativi (2018, 2019, 2023).
* Variante 3: 98 elenchi, 9 saltati, 313 casi di notte mancante con elenco fisso (titolo senza barra o uscito) contati come notte 0. Costo come prova 6 (0,052%): il lordo (1,74) è il più alto ma il costo lo azzera.
* La serie parte a fine 2016 (200 notti): il 2016 è un anno parziale e conta come ogni altro (nessuna variante ha il 2016 fra i non positivi tranne la 3 a costi pieni).

## Il conto delle prove 6 e 12 insieme (non ufficiale, la famiglia «notte fra azioni» resta una)
V = varianza degli Sharpe giornalieri a metà costi delle 6 varianti (prova 6: −1,27, −0,92, −0,32; prova 12: 0,01, 0,22, −0,17). Soglia dello Sharpe annuo con N = 10 famiglie: 0,90; probabilità non fortuna delle tre varianti di questa prova: 0,004 / 0,023 / 0,001. Con N = 12 (prove una per una): soglia 0,96; 0,002 / 0,016 / 0,001. Con una famiglia sola (ufficiale, soglia 0): 0,52 / 0,74 / 0,31. Nessuna arriva a 0,80 in nessun modo di contare.

## Variante migliore e vicine
Con costi dell'esame la migliore è la 2 (Sharpe 0,22, rend. +1,7%); le altre sono sotto (0,01 e −0,17). Raddoppiando i costi la 2 scende a −0,28: sta su un filo, non una zona stabile. Senza costi la 3 è la più alta (1,74) e la 1 la più bassa (0,13): meno cambi non hanno salvato il segnale.

## Anomalie e possibili errori
* Nessun errore di motore o dati visto. Verificato che le prime 100 righe di `universo_mensile` siano ordinate per dollari scambiati del mese prima (ricontrollo ogni 12 mesi con `mensili_tutti()`, nessun errore).
* Notti mancanti con elenco fisso (variante 3): 313, contate come 0; un'uscita vera con perdita è sottostimata.
* La variante 1 non rimette i pesi uguali fra un ribilancio e l'altro (scelta 3 di VERIFICA.md); la discesa di −38% dipende anche da questo (i pesi scorrono: un titolo che sale pesa di più). Non misurato con pesi rimessi.
* Il costo del ribilancio è calcolato sui pesi prima della sottrazione del costo stesso (effetto di secondo ordine).

## Varianti non previste che proporrei (non eseguite)
* Variante 2 con 20 per lato o con le prime 200 (più giorni validi, meno rumore).
* Variante 1 con ribilancio dei pesi ogni settimana o pesi sempre uguali.
* Segnale più lungo di 252 giorni (il lordo sale con la finestra, prova 6).

## Domande aperte
* Il costo a metà alle aste è ancora solo un'ipotesi: nella variante 2 decide il segno del risultato (0,01% contro 0,02%: Sharpe 0,22 contro −0,28). Va confermato col demo prima di giudicare l'idea.
* Il 2016 parziale (da fine 2016) con soglia di 200 notti: è la lettura voluta dalle regole?

## Famiglia «notte fra azioni»: prove 6 e 12 insieme
6 varianti provate (3 + 3), nessuna passa; la migliore a metà costi è la 12-2 (Sharpe 0,22). Senza costi 4 delle 6 hanno Sharpe sopra 0,9 (6-2: 1,08; 6-3: 1,59; 12-2: 0,92; 12-3: 1,74); con i costi nessuna regge.

## Letture delle regole che ho dovuto scegliere
Vedi `VERIFICA.md`, punti 1-9 (tutte scritte prima del calcolo). In più: `git log` non leggibile (blocco dell'area), verificato solo `git status` pulito per `REGOLE.md`.
