# Prova 332: le sorelle e la marea sul 2018-2020

## Riepilogo
Nessuna delle due compagne è **confermata**. Sorelle: un sì su cinque (con i costi di allora netto -17.8%, positivo solo il 2018). Marea: quattro sì su cinque; manca il quinto (senza le 5 settimane migliori il netto passa da +63.2% a -41.0%). Per la regola scritta prima le due idee si chiudono e il 2025-2026 non si apre; la decisione spetta alla sessione principale e al proprietario. Nessun giudizio di credibilità qui.

## La prova come è scritta e scala di tempo
`TRECENTOTRENTADUESIMA.md` (commit 12022e9 e 3d55542). «Una compagna è «confermata» con tutti e cinque i sì. [...] Se nessuna è confermata, le due idee si chiudono e il 2025-2026 non si apre.» «**Decide il conto con i costi di allora.**» Candele giornaliere a pronti, coppie in Bitcoin, 156 settimane dal 1° gennaio al 28 dicembre 2020.

## Implementazione
- `trecentotrentaduesima.py` (non committato; codice alla 3d55542). Riusa il codice delle due prove; in `conto` della 330 l'unico ritocco è il controllo del numero di settimane (208 diventa 156).
- Impronte dei 283 file controllate. Cancello superato esatto: esplosioni 310 / 242 / 293; entrate delle sorelle e settimane della marea (12 / 12 / 13) come scritto.
- `tests/test_vault.py`: passa.

## Varianti provate
Cinque (330 A, B, C; 329 B, C), registro `research/trials/trecentotrentaduesima.csv`. Il registro ha anche una riga «errore»: il primo giro si è fermato prima di scrivere risultati, perché `asticella.esame` taglia le serie nuove alle settimane dal 2021 e le nostre restavano vuote. Il secondo giro le passa come mazzo già fatto (`base`), senza cambiare l'esame.

## Risultati
Percentuali su 1.000 USDT fissi (somma dei guadagni). Discesa calcolata sulla serie settimanale composta. t robusto e probabilità dall'esame, sulla sola serie.

| Versione | Costi | Netto | 2018 | 2019 | 2020 | Discesa | Sharpe | t | Probabilità | Senza le 5 migliori |
|---|---|---|---|---|---|---|---|---|---|---|
| Sorelle 3 giorni | di partenza | +40.5% | +53.4% | -22.9% | +10.0% | -54.5% | 0.30 | 0.47 | 0.68 | -68.8% |
| Sorelle 3 giorni | di allora | +1.1% | +40.8% | -35.8% | -3.9% | -58.1% | 0.01 | 0.01 | 0.50 | -106.1% |
| Sorelle 1 giorno | di partenza | +76.5% | +38.3% | +8.2% | +30.0% | -26.5% | 1.01 | 1.58 | 0.96 | +18.0% |
| Sorelle 1 giorno | di allora | +30.4% | +23.8% | -6.8% | +13.4% | -31.4% | 0.41 | 0.65 | 0.75 | -24.1% |
| Sorelle 7 giorni | di partenza | -58.2% | +20.8% | -38.1% | -40.9% | -76.5% | -0.36 | -0.57 | 0.29 | -159.5% |
| Sorelle 7 giorni | di allora | -85.0% | +12.5% | -47.0% | -50.5% | -82.0% | -0.52 | -0.83 | 0.21 | -185.4% |
| **Sorelle, media** | di partenza | +19.6% | +37.5% | -17.6% | -0.3% | -50.1% | 0.17 | 0.26 | 0.60 | -68.5% |
| **Sorelle, media** | di allora | -17.8% | +25.7% | -29.9% | -13.7% | -56.4% | -0.15 | -0.23 | 0.41 | -103.6% |
| Marea, 20 più salite | di partenza | +89.0% | +90.3% | -26.0% | +24.6% | -36.5% | 0.65 | 1.10 | 0.94 | -44.1% |
| Marea, 20 più salite | di allora | +76.2% | +86.1% | -30.1% | +20.2% | -39.8% | 0.56 | 0.94 | 0.90 | -54.9% |
| Marea, tutte | di partenza | +62.7% | +72.0% | -18.8% | +9.6% | -26.4% | 0.75 | 1.23 | 0.95 | -16.8% |
| Marea, tutte | di allora | +50.1% | +67.9% | -22.9% | +5.1% | -30.6% | 0.60 | 0.99 | 0.90 | -27.8% |
| **Marea, media** | di partenza | +75.9% | +81.1% | -22.4% | +17.1% | -31.1% | 0.69 | 1.17 | 0.95 | -30.1% |
| **Marea, media** | di allora | +63.2% | +77.0% | -26.5% | +12.7% | -34.6% | 0.58 | 0.97 | 0.90 | -41.0% |

### I cinque criteri (costi di allora)
| Criterio | Sorelle | Marea |
|---|---|---|
| 1. Netto positivo | no (-17.8%) | sì (+63.2%) |
| 2. Positivo in due anni su tre | no (solo 2018) | sì (2018, 2020) |
| 3. Meglio del riferimento | sì | sì |
| 4. Un giorno di ritardo | no (-97.4%) | sì (+82.1%) |
| 5. Senza le 5 settimane migliori | no (-103.6%) | no (-41.0%) |

Con i costi di partenza le sorelle hanno netto +19.6% ma falliscono i criteri 2, 4 e 5; la marea fallisce solo il 5.

### Controlli scritti
- **Caso (sorelle)**: il netto vero batte 291 estrazioni su 300 (ne servivano 285). Estrazioni: media -47.5%, 5° centesimo -75.8%, 95° -22.8%, massima -5.9%. Perdono tutte: il criterio 3 dice che scegliere le correlate perde meno che scegliere a caso, non che guadagni.
- **Meno correlate**: -84.2% (per anno -1.2%, -65.4%, -17.6%).
- **Giovedì (marea)**: netto medio per settimana aperta +1.7% in 37 settimane contro -0.3% in 156 giovedì (netto totale del giovedì -53.2%).

### Dettaglio sorelle (costi di allora; vincite, perdite e peggiore in USDT)
| Versione | Anno | Entrate | Lordo | Spese monete | Spese Bitcoin | Netto | Giorni | Vinte | Vincita / perdita media | Operazione peggiore | Settimana peggiore | Uscite |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 330A | totale | 2975 | +71.7% | +44.8% | +25.8% | +1.1% | 3.0 | 45.4% | 4.28 / -3.39 | -26.2 | -16.5% | a tempo 2958, fine periodo 15, ultimo prezzo 2 |
| 330A | 2018 | 920 | +63.3% | +13.9% | +8.7% | +40.8% | 3.0 | 45.7% | 5.17 / -3.36 | -18.9 | -16.5% | a tempo 920 |
| 330A | 2019 | 990 | -12.5% | +15.2% | +8.1% | -35.8% | 3.0 | 44.4% | 3.71 / -3.53 | -14.7 | -16.3% | a tempo 990 |
| 330A | 2020 | 1065 | +21.0% | +15.8% | +9.0% | -3.9% | 3.0 | 46.1% | 4.03 / -3.30 | -26.2 | -13.4% | a tempo 1048, fine periodo 15, ultimo prezzo 2 |
| 330B | totale | 3582 | +113.1% | +54.0% | +28.7% | +30.4% | 1.0 | 45.9% | 2.80 / -2.07 | -19.8 | -12.4% | a tempo 3581, ultimo prezzo 1 |
| 330B | 2018 | 1147 | +49.9% | +17.3% | +8.8% | +23.8% | 1.0 | 47.5% | 3.19 / -2.34 | -13.0 | -9.1% | a tempo 1147 |
| 330B | 2019 | 1135 | +20.1% | +17.4% | +9.5% | -6.8% | 1.0 | 46.1% | 2.47 / -2.06 | -11.9 | -12.4% | a tempo 1135 |
| 330B | 2020 | 1300 | +43.1% | +19.3% | +10.5% | +13.4% | 1.0 | 44.3% | 2.73 / -1.85 | -19.8 | -7.3% | a tempo 1299, ultimo prezzo 1 |
| 330C | totale | 1975 | -37.2% | +29.7% | +18.1% | -85.0% | 7.0 | 42.4% | 6.14 / -5.11 | -30.6 | -26.9% | a tempo 1958, fine periodo 15, ultimo prezzo 2 |
| 330C | 2018 | 615 | +27.4% | +9.2% | +5.7% | +12.5% | 7.0 | 44.2% | 6.94 / -4.97 | -18.8 | -17.3% | a tempo 615 |
| 330C | 2019 | 650 | -31.2% | +9.9% | +5.9% | -47.0% | 7.0 | 42.3% | 5.27 / -5.05 | -22.9 | -26.9% | a tempo 649, ultimo prezzo 1 |
| 330C | 2020 | 710 | -33.4% | +10.6% | +6.5% | -50.5% | 7.0 | 41.0% | 6.21 / -5.28 | -30.6 | -18.7% | a tempo 694, fine periodo 15, ultimo prezzo 1 |

Saltate per il tetto di 20 posizioni: 686, 76, 1.679. Esplosioni senza sorelle: 111, 111, 113 (quasi tutte di monete con meno di 60 giorni di storia).

### Dettaglio marea (costi di allora)
| Versione | Anno | Settimane / monete | Lordo | Spese | Netto | Giorni | Vinte | Vincita / perdita media | Settimana peggiore | Uscite (righe, Bitcoin compreso) |
|---|---|---|---|---|---|---|---|---|---|---|
| 329B | totale | 37 / 740 | +98.7% | +22.5% | +76.2% | 4.2 | 43.2% | +10.3% / -4.2% | -16.8% | a tempo 777 |
| 329B | 2018 | 12 / 240 | +93.5% | +7.4% | +86.1% | 4.3 | 58.3% | +14.4% / -3.0% | -5.2% | a tempo 252 |
| 329B | 2019 | 12 / 240 | -22.8% | +7.2% | -30.1% | 4.0 | 25.0% | +3.2% / -4.4% | -16.8% | a tempo 252 |
| 329B | 2020 | 13 / 260 | +28.0% | +7.8% | +20.2% | 4.4 | 46.2% | +9.1% / -4.9% | -10.8% | a tempo 273 |
| 329C | totale | 37 / 3675 | +72.4% | +22.3% | +50.1% | 4.2 | 51.4% | +6.0% / -3.5% | -12.9% | a tempo 3711, ultima chiusura 1 |
| 329C | 2018 | 12 / 1177 | +75.1% | +7.3% | +67.9% | 4.3 | 66.7% | +9.4% / -1.9% | -3.8% | a tempo 1189 |
| 329C | 2019 | 12 / 1199 | -15.7% | +7.2% | -22.9% | 4.0 | 41.7% | +1.7% / -4.5% | -12.9% | a tempo 1210, ultima chiusura 1 |
| 329C | 2020 | 13 / 1299 | +12.9% | +7.8% | +5.1% | 4.4 | 46.2% | +5.0% / -3.5% | -5.5% | a tempo 1312 |

Giorno del segnale: martedì 20, mercoledì 9, giovedì 5, venerdì 3. Funding zero. Conto ai prezzi peggiori: non calcolabile (massimi e minimi non usati).

## Variante migliore e varianti vicine
Sorelle: la tenuta di 1 giorno (+30.4%); 3 giorni +1.1%, 7 giorni -85.0%: il risultato peggiora allungando la tenuta. Marea: le 20 più salite (+76.2%) e tutte (+50.1%) hanno lo stesso andamento per anno.

## Anomalie e possibili errori di motore o dati
- **Una settimana pesa moltissimo**: quella del 1° gennaio 2018 vale +50.6% per la marea (il netto totale è +63.2%) e +29.6% per le sorelle. A quella data l'universo è di circa 77 monete, con poca storia.
- `asticella.esame` non accetta direttamente serie prima del 2021 (le svuota e si ferma con un errore poco chiaro). Non è stato modificato.
- 2 entrate della marea «tutte» saltate per candela mancante, 1 uscita all'ultima chiusura; sorelle: 3 uscite all'ultimo prezzo in tutto, nessuna alla «prima apertura dopo». La riga isolata del 19 ottobre 2018 non ha quindi toccato le sorelle.
- Limiti dichiarati nelle regole: mercato a pronti, nessun interesse sul Bitcoin venduto.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
- La regola dice che il 2025-2026 non si apre: la sessione principale conferma la chiusura delle due idee?
- Il risultato va al backtest-auditor anche se nessuna compagna è confermata?

## Letture delle regole scelte
1. Gli undici punti di «Chiuso prima del calcolo».
2. Primo segnale il 1° gennaio 2018: il segnale della vigilia, che il codice della 330 includerebbe, è tolto.
3. Estrazioni a caso: correlazioni sostituite da numeri casuali con seme [332, estrazione], stessa matrice per le tre tenute; «stesso numero» = al massimo 5 per esplosione, fra le disponibili in quel percorso.
4. Controlli del caso e criterio 3 solo con i costi di allora.
5. Settimana aperta della marea: almeno una delle due versioni ha una posizione.
6. Esame: solo le sette serie di questa prova, con le settimane ferme iniziali tolte come fa l'esame.
7. Registro: l'esito di ogni riga è quello della compagna (media delle versioni).

## File
`research/programma7/risultati_trecentotrentaduesima/`: `risultati.json`, `cancello.json`, `controllo_caso.csv`, `controllo_settimane_*.csv.gz` (costi di allora; con `_costi_di_partenza` gli altri), `controllo_operazioni_<versione>.csv.gz`.
