# Prova 302: la finestra in cui le società possono ricomprare le proprie azioni

## Riepilogo
**Esame intero: no.** La versione fissata (V1) in otto anni e nove mesi (7 aprile 2016 - 31 dicembre 2024) rende -0,7% in tutto contro +233,4% dello SPY. Discesa più grande -15,4% contro -33,7%. Anni in perdita oltre gli interessi: 2016, 2018, 2019, 2020, 2023, 2024.

| Condizione sulla V1 | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -0,08% l'anno contro 14,80%; discesa -15,4% contro -33,7% | no |
| 2a. Probabilità di battere lo SPY (Sharpe sopra lo SPY) | 0,002 | no |
| 2b. Serie differenza con lo sconto per 3 versioni | 0,008 | no |
| 3. Segnale rimescolato: il criterio 1 passa al massimo 5 volte su 100 | 0 | sì (ma non passa nemmeno la V1) |
| 4a. Nessun anno in perdita | 6 anni in perdita | no |
| 4b. t robusto almeno 3 | -0,62 | no |
| 4c. Probabilità con lo sconto almeno 0,80 | 0,09 | no |

Con i giorni efficaci mai sopra i veri (2.199): t -0,61, probabilità 0,27 senza sconto, di battere lo SPY 0,002. Contando gli anni col guadagno composto, oppure col guadagno del conto meno gli interessi composti, gli anni in perdita sono gli stessi sei.

Controllo a finestra chiusa: -12,5% in tutto (-1,5% l'anno, discesa -30,9%), sotto la finestra aperta. In singoli anni però rende di più (2016, 2018, 2019, 2023, 2024).

## La prova come è scritta
`REGOLE.md` con la nota della sessione. Letture scelte prima di ogni rendimento: `AMBIGUITA.md` (15:04 UTC del 31 dicembre 2026).

## Implementazione
`prepara.py` (eventi, universo, intensità), `scarica.py` (moduli SEC mancanti), `aste.py` (aste di chiusura, IWM), `conto.py` (motore), `prova.py` (versioni, controlli, esame), `controlli.py` (rifacimento a campione, tabella per anno). Dati in `stock/ricerca/dati/p302/` (circa 35 MB). Serie giornaliere in `serie.csv`, giri rimescolati in `rimescolato.csv`. Niente è salvato in git (commit non letto).

Rifare: `python3 -m stock.ricerca.prova_302.prepara mancanti`, `.scarica`, `.prepara eventi`, `.aste`, `.prova`, `.controlli`. Seme 302.

Eventi: 32.408 comunicati nell'universo, 5.415 di ricompratrici, 15.939 di società a riacquisti zero, 1.629 non giudicabili. Aste vere nelle entrate e uscite di V1: 99,4%.

## Versioni provate
Tre (V1, V2, V3), registrate in `varianti.csv` con le misure accanto (prestito zero, debito compensato, frazioni), il controllo a finestra chiusa e il segnale rimescolato. Nessuna esecuzione interrotta.

## Risultati per versione

| | Operazioni | L'anno | In tutto | Discesa | Sharpe (252) | Sharpe oltre interessi | t | Probabilità con sconto | Di battere lo SPY / differenza |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 1.616 | -0,08% | -0,7% | -15,4% | 0,03 | -0,21 | -0,62 | 0,09 | 0,002 / 0,008 |
| V2 | 5.084 | -3,20% | -24,7% | -30,1% | -0,26 | -0,45 | -1,52 | 0,02 | 0,000 / 0,003 |
| V3 | 1.616 lunghe, 1.197 corte | 2,74% | 26,6% | -16,7% | 0,34 | 0,12 | 0,36 | 0,36 | 0,028 / 0,009 |
| SPY | - | 14,80% | 233,4% | -33,7% | 0,86 | 0,75 | | | |

| Dollari sul conto da 10.000 $ | V1 | V2 | V3 |
|---|---|---|---|
| Guadagno delle lunghe | +7.429 | +14.109 | +8.370 |
| Copertura IWM o corte | -6.314 | -14.243 | -4.988 |
| Commissioni e tasse | -104 | -591 | -160 |
| Interesse sul debito | -65 | -599 | -51 |
| Prestito dei corti al 3% | -1.640 | -1.663 | -1.257 |
| Interessi sui contanti | +625 | +517 | +751 |
| Valore finale | 9.930 | 7.530 | 12.664 |

Accanto, solo informazione (in tutto): prestito zero V1 +16,6%, V2 -9,7%, V3 +38,9%; debito compensato V1 -0,4%, V2 -20,4%, V3 +27,4%; frazioni anche sui corti V1 -2,5%, V2 -25,5%, V3 +3,7%. Nessuna si avvicina allo SPY.

## Risultati per anno (%, il 2016 dal 7 aprile)

| Anno | SPY | V1 | V2 | V3 | Finestra chiusa | V1 oltre interessi | V2 | V3 |
|---|---|---|---|---|---|---|---|---|
| 2016 | 11,4 | -5,9 | -9,5 | 1,7 | 0,6 | -6,2 | -9,8 | 1,4 |
| 2017 | 21,7 | 5,4 | -7,2 | 9,6 | -3,3 | 4,5 | -8,2 | 8,6 |
| 2018 | -4,6 | -4,6 | 2,0 | -0,1 | 0,2 | -6,5 | 0,0 | -2,0 |
| 2019 | 31,2 | 1,1 | 5,3 | 11,0 | 1,5 | -1,0 | 3,2 | 8,9 |
| 2020 | 18,3 | -2,4 | -2,1 | -10,3 | -22,0 | -2,7 | -2,4 | -10,7 |
| 2021 | 28,7 | 7,8 | -10,8 | 9,3 | 0,5 | 7,8 | -10,9 | 9,3 |
| 2022 | -18,2 | 2,1 | -1,4 | -3,2 | 1,3 | 0,1 | -3,5 | -5,3 |
| 2023 | 26,2 | -4,7 | -6,4 | 3,5 | 6,3 | -9,9 | -11,6 | -1,7 |
| 2024 | 24,9 | 1,4 | 3,7 | 4,4 | 4,9 | -3,7 | -1,4 | -0,7 |

## Sensibilità alle versioni vicine e controlli
* Operazioni di V1 oltre IWM negli stessi giorni (spese di prestito e interessi esclusi): media +0,33%, mediana -0,13%, in media 34,8 sedute. Il margine è molto piccolo.
* Segnale rimescolato: totale mediano -10,5% (fra -22,5% e +8,5% nel 90% dei giri); 14 giri su 100 rendono almeno quanto V1. L'etichetta «ricompratrice» non si distingue bene dal caso.
* V3 con quote intere rende molto più che con frazioni: l'arrotondamento per difetto rende le corte più piccole e ne salta 123, quindi il conto resta più comprato. Con 299 lunghe (296 con quote intere) non c'era una corta da abbinare.
* 284 operazioni di V1 rifatte dai file di Alpaca per simbolo: scarto mediano 0,015%, nessuna oltre l'1%. Il conto torna al dollaro dalla somma delle voci.

## Anomalie e possibili errori
* **Alto**: V2 non si può fare su Alpaca. 200% di lunghi più 200% di IWM supera il margine: 119 chiusure forzate di tutto, esposizione fino a 4,25 volte, 761 sedute sopra le 2 volte. I suoi numeri (e le 5.084 operazioni) dipendono da questo.
* Medio: anche V1 supera le 2 volte in 586 sedute (massimo 2,47) per la deriva delle posizioni; Alpaca in quei giorni rifiuterebbe nuovi ordini.
* Medio: con più classi di azioni il numero usato può essere di una sola classe e gonfiare l'intensità (RKT 87%); 7 eventi sopra il 25%. L'intensità alta ha la precedenza, quindi questi entrano per primi.
* Medio: «riacquisti zero» comprende chi scrive i riacquisti con un'altra voce; vale per V3.
* Medio: fra i comunicati con voce 2.02 ci sono anticipazioni e dati di produzione (per esempio Tesla), presi tutti.
* Basso: i 40 posti sono pieni in 960 sedute e 3.645 candidati restano fuori.
* Basso: l'esame conta più giorni efficaci di quelli veri (V2 2.801 su 2.199); l'esito non cambia.
* Delle 205 società dell'universo assenti dal file in casa, chieste alla SEC, solo 3 hanno comunicati con voce 2.02 (le altre probabilmente estere, non verificato).

## Versioni non previste che proporrei
Nessuna: il guadagno per operazione oltre la copertura è troppo piccolo, e ritoccare ora la copertura o le quote sarebbe farlo dopo aver visto il risultato.

## Domande aperte
* Nelle prossime regole, una versione che a pieno carico supera il margine di Alpaca (V2) va esclusa prima del calcolo?

## Non verificato
Nessuna revisione indipendente. Fondi esclusi solo per nome (oltre a quelli già assenti dal file di barre). Prezzi e dividendi di IWM presi da Yahoo senza secondo confronto. Regole di margine prese da `stock/README.md`. Il periodo dal 2025 non è stato guardato.

## Letture delle regole
Vedi `AMBIGUITA.md`, punti 1-17.
