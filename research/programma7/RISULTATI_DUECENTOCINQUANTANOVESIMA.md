# Prova 259: G1 e G11 che si avvicinano ai pesi di ogni giorno solo in parte: risultati

## Riepilogo
* **Esito secondo l'esame scritto prima: NON promettente, per tutte e 4 le varianti.** Passano solo discesa e anni (punti 2 e 3). Falliscono il punto 1 (guadagno composto e Sharpe sotto la base), il punto 4 (esame in vigore) e il punto 5 (differenza settimana per settimana negativa, t da -1,1 a -1,6).
* Le spese calano come previsto (G1 da 9,6 a 6,9-7,8 punti l'anno, G11 da 14,6 a 8,5-10,3), ma il lordo cala di piu (G1 da 56,6 a 45,6-49,6; G11 da 73,4 a 55,5-61,7): il segnale invecchia e si perde piu di quanto si risparmi. E la ragione che la regola scritta prevedeva come rischio.
* Periodo 4 gennaio 2021 - 29 dicembre 2024 (1456 giorni); periodo chiuso non aperto.

## La prova come e scritta e scala di tempo
Vedi `DUECENTOCINQUANTANOVESIMA.md` (077c5a9). Scala giornaliera con candele a 1 ora, G1 e G11 al 300%.

## Implementazione
`research/programma7/duecentocinquantanovesima.py` (importa il motore della 257 senza cambiarlo; non committato). Il motore riceve i pesi tenuti al posto dei pesi obiettivo: nessuna modifica al motore. **Controllo: con lambda = 1 ridà byte per byte `base_G1` e `base_G11` della 257** (entrambi uguali). Seme 259, nessuna parte casuale.

## Varianti provate
4 varianti (G1_A, G1_B, G11_A, G11_B) piu 2 riferimenti senza regola e il controllo con lambda = 1; registro: `research/trials/duecentocinquantanovesima.csv`.

## Risultati (periodo di sviluppo; Sharpe sui giorni su 365; discesa con le chiusure orarie)
| variante | lambda | composto (base) | Sharpe (base) | discesa (base) | punti 1-2-3-4-5 | esame: prob., t | diff. settimane media, t efficaci | correlazione giorni con la base |
|---|---|---|---|---|---|---|---|---|
| G1_A | 0.5 | +11.88 (+16.10) | 1.76 (1.86) | -45.5% (-45.9%) | 01100 | 0.59, 2.60 | -0.161 punti, -1.55 | 0.978 |
| G1_B | 0.33 | +11.43 (+16.10) | 1.79 (1.86) | -36.4% (-45.9%) | 01100 | 0.62, 2.75 | -0.194 punti, -1.11 | 0.944 |
| G11_A | 0.5 | +21.13 (+30.34) | 2.13 (2.22) | -40.4% (-42.1%) | 01100 | 0.72, 2.94 | -0.202 punti, -1.54 | 0.963 |
| G11_B | 0.33 | +17.55 (+30.34) | 2.08 (2.22) | -35.5% (-42.1%) | 01100 | 0.71, 2.94 | -0.308 punti, -1.61 | 0.932 |

Punti: 1 composto piu alto e Sharpe almeno 0,10 sopra; 2 discesa non piu profonda; 3 nessun anno negativo; 4 esame in vigore con le 4 varianti; 5 differenza settimanale media positiva e t almeno 2.

### Spese, funding, scambio (punti l'anno; variante contro base; senza considerare i giorni fuori per lo stop del conto vero)
| variante | spese | lordo | funding incassato | scambio medio giornaliero (somma dei movimenti di peso) | monete medie in lista |
|---|---|---|---|---|---|
| G1_A | 7.8 (9.6) | 49.6 (56.6) | 32.7 (34.9) | 0.468 (0.577) | 80 (52) |
| G1_B | 6.9 (9.6) | 45.6 (56.6) | 31.1 (34.9) | 0.415 (0.577) | 90 (52) |
| G11_A | 10.3 (14.6) | 61.7 (73.4) | 34.4 (37.2) | 0.625 (0.885) | 88 (51) |
| G11_B | 8.5 (14.6) | 55.5 (73.4) | 32.4 (37.2) | 0.513 (0.885) | 96 (51) |

Lo scambio e misurato al 300% in frazione del conto. Il tetto del 150% per lato e lo scalare dello sbilancio oltre il 10% non sono mai scattati (0 giorni).

## Variante migliore e sensibilita
Nessuna passa. La piu vicina per Sharpe e G1_B (1,79 contro 1,86) e per composto G11_A (+21,1 contro +30,3). Tra lambda 0,5 e 0,33 la perdita di guadagno cresce al calare di lambda: piu inerzia, meno guadagno.

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore. Le spese del motore sono quelle a limite della 257; il funding e il pro rata dei motori. Un solo stop del conto vero per serie, come nella base.

## Varianti non previste che proporrei (non eseguite)
Nessuna: la perdita di lordo e maggiore del risparmio di spese a entrambe le frazioni.

## Letture scelte da me (piu vicine alla 257)
* Il giorno 1 parte da peso di ieri = 0: i pesi tenuti salgono verso l'obiettivo da zero.
* Il peso di ieri e il peso tenuto nominale di ieri (non quello derivato dal prezzo); la sequenza dei pesi tenuti non dipende dal motore e continua anche nei giorni fuori per lo stop del conto vero.
* Pesi tenuti sotto 1e-6 del conto valgono zero (altrimenti ogni moneta usata una volta resterebbe in lista per sempre); non applicato con lambda = 1.
* Sbilancio: se la differenza fra lato comprato e venduto supera il 10% dell'esposizione, il lato piu grande si scala fino a pareggiare l'altro; non scattato mai.
* Tetto: ogni lato non oltre 1,0 al 100% (1,5 a 300%); mai scattato.
* Funding «incassato»: il motore lo conta come segno negativo del costo; il numero e la media dei periodi in cui la strategia e in posizione, anche quando poi e fuori per lo stop.

## Domande aperte
Nessuna.
