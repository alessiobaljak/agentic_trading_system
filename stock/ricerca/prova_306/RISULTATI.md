# Prova 306: banche che prestano in fretta contro banche prudenti. Risultati 2016-2024

## Riepilogo
**La lettura non passa. Esame intero: no** (V1: guadagno netto negativo, t -2,70, 7 anni in perdita: 2016, 2017, 2019, 2020, 2021, 2023, 2024). Da 10.000 $ a 5.460 $ dal 1° aprile 2016 al 31 dicembre 2024, mentre lo SPY fa +229%. Il 2025-2026 non è stato guardato.

| Condizione (V1) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -6,7% l'anno contro 14,6%; discesa 47,5% contro 33,7% | no |
| 2. Due probabilità di battere lo SPY almeno 0,80 | 0,000 e 0,001 | no |
| 3. Rimescolato: criterio 1 in al massimo 5 giri su 100 | 0 su 100 (non dice niente: il segnale vero perde) | sì |
| 4. Esame intero | t -2,70 (con i giorni veri -2,58); probabilità con lo sconto 0,002; 7 anni in perdita, contati anche col guadagno composto | no |

## La prova come è scritta
`REGOLE.md` (con la nota della sessione). Ogni aprile: comprate le 30 banche con i prestiti cresciuti meno in tre anni, vendute allo scoperto le 30 con la crescita più alta. Ambiguità chiuse prima dei rendimenti: `AMBIGUITA.md`.

## Implementazione
`conteggio.py`, `scarica.py`, `segnale.py`, `aste.py`, `prova.py`; uscite in `conteggio_banche.csv`, `segnale.csv`, `posizioni.csv`, `serie.csv`, `risultati.json`; dati in `dati/p306/` (1,5 MB). Nessun salvataggio in git fatto da me. Seme 306. Si rifà nell'ordine dei file.

Banche nell'universo per formazione 2016-2024: 139, 152, 156, 153, 147, 148, 141, 133, 129 (180 società). Con la crescita a tre anni: 113-132. La riserva dell'autorità di vigilanza bancaria non è servita (voce mancante al massimo al 18,7%). Prezzi d'asta: 1.290 dall'asta, 17 dalla barra.

## Versioni provate
3 versioni (V1, V2, V3), più, solo come informazione, ognuna con prestito zero, corti a frazioni e debito compensato, e il rimescolato: 13 righe in `varianti.csv`.

## Risultati per versione (2016-04-01 / 2024-12-31, stessi giorni)
| | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| Rendimento l'anno | -6,7% | -3,7% | -3,6% | 14,6% |
| In tutto | -45,4% | -27,8% | -27,6% | +228,6% |
| Discesa più grande | -47,5% | -36,0% | -29,5% | -33,7% |
| Sharpe oltre i contanti (252) | -0,87 | -0,63 | -0,77 | 0,74 |
| t robusto | -2,70 | -1,92 | -2,26 | |
| Probabilità con lo sconto | 0,002 | 0,015 | 0,006 | |
| Probabilità di battere lo SPY / sulla differenza | 0,000 / 0,001 | 0,000 / 0,003 | 0,000 / 0,003 | |
| Operazioni (ordini) | 2.106 | 2.380 | 1.116 | |
| Spese di scambio | 29 $ | 44 $ | 21 $ | |
| Prestito dei corti | 2.242 $ | 2.426 $ | 2.575 $ | |
| Interessi sul debito | 626 $ | 589 $ | 622 $ | |
| Chiusure o riduzioni per margine (giorni) | 24 | 27 | 25 | |
| Corti non aperti (prezzo sopra la quota) | 4 di 270 | 4 di 270 | 0 di 9 | |
| Uscite dalla borsa | 19 | 19 | 10 | |

V1 non aperte: SIVB (2021, 2022), FCNCA (2023, 2024). L'esame conta più giorni efficaci di quelli veri in V1 (2.414 su 2.203) e V2 (2.358): coi giorni veri niente cambia.

## Risultati per anno (guadagno del conto)
| Anno | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| 2016 (da aprile) | -7,4% | -4,8% | -4,3% | 9,8% |
| 2017 | 0,4% | 4,5% | -3,4% | 21,7% |
| 2018 | 6,0% | 5,1% | 5,7% | -4,6% |
| 2019 | -5,5% | -4,4% | -2,7% | 31,2% |
| 2020 | -20,0% | -15,5% | -10,2% | 18,3% |
| 2021 | -16,3% | -16,5% | -13,1% | 28,7% |
| 2022 | 4,8% | 7,5% | 5,0% | -18,2% |
| 2023 | -12,1% | -2,8% | 0,6% | 26,2% |
| 2024 | -5,0% | -2,1% | -7,7% | 24,9% |

Oltre gli interessi (somma dei giorni) V1: -10,1, -0,2, 4,2, -7,5, -21,2, -17,0, 2,9, -17,7, -9,8 per cento. Il 2017 è in perdita solo oltre gli interessi.

## Sensibilità alle versioni vicine
Tutte negative. Senza il costo del prestito: V1 -3,8%, V2 -0,6%, V3 -0,3% l'anno. Corti a frazioni: -7,7%, -4,6%, -3,7%. Debito compensato dal ricavato: -5,7%, -2,9%, -2,8%. V1 fa peggio del 94% dei 100 giri a caso (mediana -3,2%).

## Anomalie e possibili errori
* **Alto (dati comuni)**: `barre_complete.parquet` non ha una parte delle banche piccole (per esempio BUSE, SRCE, TMP). Stima grezza sul 2019, sulle banche ancora quotate: circa 29 passerebbero i filtri e mancano, contro 105 presenti. Chi entra nel file può dipendere da quanto è stato scambiato in anni successivi (sguardo nel futuro): non verificato. Non corretto né aggirato.
* **Medio**: le banche che depositano solo presso l'autorità bancaria e non alla SEC (per esempio Signature, First Republic) non ci sono.
* **Medio**: la voce `NotesReceivableNet` in pochi casi è una parte piccola dei prestiti (4 variazioni annue su 140 fuori da 0,7-1,6; per esempio Northern Trust 2020 -83%, First Bancorp 2017 45 volte). 91 posizioni di V1 su 536 usano almeno una variazione con quella voce, quasi sempre plausibile.
* **Medio**: comprati e venduti al 100% per lato salgono molto oltre il 200% durante l'anno (circa 365% del conto a fine 2020 in V3) e il margine obbliga a ridurre in 24-27 giorni. Il limite del 200% vale solo all'apertura.
* Banche vendute con un'acquisizione segnata nei bilanci nei tre anni: 20-26 su 30 ogni anno (in media 78%, contro 34% delle comprate). Conto fatto sulle voci di acquisizione, che comprendono anche acquisti di filiali o di società non bancarie: è un limite alto.

## Versioni non previste che proporrei (non eseguite)
Nessuna sul segnale. Solo: aggiungere ai dati comuni le banche che mancano, prima di altre prove sulle banche.

## Domande aperte
1. La sessione vuole che si controlli (e si completi) `barre_complete.parquet` sulle società piccole? Vale anche per altre prove, non solo per questa.

## Non verificato
Copertura delle banche mancanti (stima grezza); prestabilità storica; prezzi d'asta e margine contro un conto vero; nessuna revisione indipendente del codice; 2025-2026 mai guardato.

## Letture delle regole scelte
Vedi `AMBIGUITA.md`, punti 1-18. Le principali: variazioni annue concatenate, ognuna dal proprio bilancio; nessun interesse ricevuto sui contanti; nessuno scartato come difficile da prestare; quote sul 99,9% del conto.
