# Prova 357: risultati (2016-2024)

## Riepilogo
**Esame intero: no (anni in perdita: 2020).** La versione fissata (A) rende **13,08% l'anno contro 14,41% dello SPY** degli stessi giorni, con discesa -33,3% contro -33,7%: il criterio del proprietario non passa.

**Da leggere per primo:** solo 11 dei 69 titoli oggi sono vendibili allo scoperto su Alpaca. Con quei soli titoli A rende 1,5% l'anno. L'esito non cambia (resta «no») con prestito zero, prestito 15% o senza i titoli non vendibili.

## La lettura scritta prima, condizione per condizione (versione A)
| Condizione | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 13,08% contro 14,41%; -33,32% contro -33,72% | no |
| 2a. Probabilità di un rapporto rendimento/rischio sopra lo SPY, almeno 0,80 | 0,60 | no |
| 2b. Probabilità sulla serie differenza, con lo sconto per 3 versioni | 0,17 | no |
| 3. Nessun anno in perdita oltre gli interessi | 2020: -26,0% (somma dei giorni), -24,5% composto; un solo anno in tutti e due i modi | no |
| 3. t robusto da 3 | 2,48 (con giorni efficaci non oltre i veri 2,46; con 65 ritardi 2,49) | no |
| 3. Probabilità non fortuna con lo sconto, almeno 0,80 | 0,95 | sì |
| 4. Segnale rimescolato, il criterio passa al massimo in 5 giri su 100 | 0 giri su 1.000 | sì |

## La prova come è scritta
`REGOLE.md`: vendita allo scoperto al giorno 6 di chi passa da fuori borsa a una borsa (modulo 8-A12B), coperta con IWM, 126 sedute (A), 63 (B), 252 (C), 8% a titolo, al massimo 12, conto di 10.000 $.

## Implementazione
* `conto.py` (il conto giorno per giorno), `dati.py`, `esegui.py`, `rimescolato.py`, `AMBIGUITA.md`, `SCARICO.md`.
* Riconteggio, prezzi e controlli: `../dati/p357/tmp/r_conta.py`, `r_prezzi.py`, `r_rileggi.py`, `r_controlla.py`, `r_verifica.py`.
* Dati: `../dati/p357/casi.parquet`, `prezzi.parquet`, `fondi.parquet`, `risultati.json`, `rimescolato.json`.
* Nessun salvataggio in git (lo fa la sessione): nessun numero di salvataggio da citare.

## Casi
* Riconteggio da zero: 10.145 moduli, 2.238 con bilanci vecchi, 2.090 con simbolo, 1.680 già in borsa, 346 nuove quotazioni, 120 con prezzo e scambi, **69 casi**: gli stessi titoli del primo conteggio. Minimo 60 rispettato.
* Per anno: 2016: 4, 2017: 6, 2018: 7, 2019: 2, 2020: 8, 2021: 31, 2022: 8, 2023: 2, 2024: 1.
* Dati del futuro: contare N-2 e N-54A «mai» o solo fino al giorno 5 dà lo stesso risultato (11 esclusi). Per 10 casi (GLIBA, HNGR, IHRT, UGRO, GBOX, BYRN, BTTR, NTRB, REBN, ABAT) il simbolo viene da moduli depositati dopo il giorno 5: serve solo a riconoscere il titolo. Nessun altro filtro usa dati successivi.
* Dieci casi riletti, diversi da quelli delle regole: ARCH, FENC, HGEN, FUBO, RCRT, AUID, FCUV, OMQS, FBRT, SURG. Otto erano fuori borsa senza dubbio; FBRT è un falso positivo (la frase parla di contratti derivati); ARCH ha azioni nuove dopo il fallimento (fuori borsa c'erano le vecchie). Lette anche le altre 59 frasi.

## Versioni provate: 3
Registro `varianti.csv`: 13 righe. La prima è un giro interrotto da un errore del mio codice (confronto fra posizioni), corretto senza toccare le regole; le altre sono A, B, C e le nove righe di sola informazione.

| Versione | Operazioni | Rendimento l'anno | Discesa più grande | Sharpe 252 | Mesi in guadagno su 100 | Spese: mercato / prestito / debito | Venduto medio / massimo | t | Esito |
|---|---|---|---|---|---|---|---|---|---|
| **A** (126) | 55 | 13,08% | -33,3% | 0,96 | 69 | 168 $ / 943 $ / 0 | 23% / 102% | 2,48 | no |
| B (63) | 61 | 4,94% | -28,3% | 0,49 | 73 | 95 / 401 / 0 | 13% / 98% | 1,03 | no |
| C (252) | 44 | 16,79% | -34,7% | 1,02 | 67 | 242 / 1.725 / 2 | 36% / 114% | 2,70 | no |
| SPY stessi giorni | 1 | 14,41% | -33,7% | 0,84 | 71 | - | - | - | - |

* Condizione 2 (2a / 2b): B 0,09 / 0,02; C 0,69 / 0,31. Non fortuna con lo sconto: B 0,55, C 0,97.
* Anni in perdita: B 2020 e 2024; C 2020.
* A finisce con 30.183 $, di cui 3.602 $ di interessi sui contanti.
* Casi di A non operati: 6 per la regola SEC 201, 5 per posti pieni, 3 per il limite del 200%. Chiusure forzate per margine: 3 (C: 4). Esposizione massima 201% (C: 220%), per il movimento dei prezzi.

### Per anno (conto / oltre gli interessi, composto)
| Anno | A | B | C | SPY | A: venduti ($) | A: IWM ($) |
|---|---|---|---|---|---|---|
| 2016 | +2,3% / +2,0% | +1,4% / +1,0% | +2,3% / +2,0% | +12,0% | -191 | +424 |
| 2017 | +22,9% / +21,7% | +10,5% / +9,5% | +21,8% / +20,7% | +21,7% | +1.911 | +429 |
| 2018 | +9,8% / +7,7% | +8,4% / +6,3% | +16,8% / +14,6% | -4,6% | +1.406 | -302 |
| 2019 | +14,5% / +12,1% | +3,6% / +1,4% | +15,2% / +12,9% | +31,2% | +1.155 | +636 |
| 2020 | **-24,2% / -24,5%** | **-20,7% / -21,0%** | **-25,2% / -25,5%** | +18,3% | -5.017 | +1.226 |
| 2021 | +45,1% / +45,1% | +7,8% / +7,7% | +53,4% / +53,4% | +28,7% | +4.734 | +1.048 |
| 2022 | +37,7% / +34,9% | +25,6% / +23,1% | +47,5% / +44,6% | -18,2% | +8.389 | -1.908 |
| 2023 | +17,8% / +12,0% | +13,9% / +8,3% | +26,3% / +20,1% | +26,2% | +2.424 | +753 |
| 2024 | +7,2% / +2,0% | +0,3% / **-4,5%** | +12,4% / +7,0% | +24,9% | +570 | +6 |

## Sensibilità (solo informazione)
| Versione | Prestito 0 | Prestito 3% (decide) | Prestito 15% | Solo vendibili oggi (11 operazioni) |
|---|---|---|---|---|
| A | 12,46% / -32,5% | 13,08% / -33,3% | 8,09% / -35,6% | 1,52% / -9,4% |
| B | 5,40% / -28,2% | 4,94% / -28,3% | 3,20% / -29,5% | 0,71% / -14,8% |
| C | 18,13% / -33,75% | 16,79% / -34,7% | 11,88% / -37,8% | 1,44% / -17,6% |

* La durata conta molto: dimezzandola il rendimento scende da 13,1% a 4,9%.
* C senza prestito manca il criterio per 0,03 punti di discesa; non è la versione fissata e non passa comunque l'esame.
* Segnale rimescolato: rendimento mediano 1,7% l'anno (fra -3,3% e 6,0% nel 90% dei giri), nessun giro raggiunge quello di A. Almeno 419 titoli fra cui scegliere a ogni operazione.

## Anomalie e possibili errori
* **Alto**: 58 casi su 69 oggi non risultano vendibili allo scoperto (anche perché molti simboli non esistono più). Sul passato non si sa quali fossero prestabili.
* **Alto**: la definizione lascia entrare società che non sono «un passaggio» come lo intende lo studio. Falsi positivi della frase: GLIBA, FBRT, TLS, REBN (TLS e REBN operati). Azioni nuove dopo un fallimento, secondo la mia lettura non controllata documento per documento: ARCH, MPO, UPL, NE, GTX, FYBR, IHRT. Senza i soli quattro falsi positivi restano 65 casi; togliendo anche i sette ne resterebbero 58, sotto il minimo di 60. Con la regola scritta sono 69.
* **Medio**: GLIBA era già al Nasdaq con un altro simbolo (GNCMA): Alpaca non li collega, quindi «nessuna barra prima» non basta.
* **Medio**: controllo del simbolo con i prezzi dei moduli: non tornano GLIBA (0,52) e FBRT (1,62, 3 compravendite); per 14 casi non ci sono compravendite e non è verificato.
* **Basso**: A con prestito zero rende meno che con il 3% (12,46 contro 13,08): posti, limite del 200% e chiusure forzate cambiano quali casi entrano. Il risultato dipende dall'ordine dei casi.
* Prezzi: nessuna serie finisce prima dell'uscita; dieci salti oltre il 60% in un giorno, nessuno nel giorno di un raggruppamento; le 55 operazioni di A tornano con i prezzi grezzi e i raggruppamenti; BRFH e MCVT hanno 14 e 22 sedute senza scambi.

## Versioni non previste che proporrei (non eseguite)
* Escludere le azioni nuove uscite da un fallimento e richiedere che la frase parli delle azioni ordinarie della società. Attenzione: i casi possono scendere sotto 60, e sarebbe una regola scritta dopo aver visto i casi.

## Domande aperte
* Un ritorno in borsa con azioni nuove dopo un fallimento è un «passaggio»? La regola scritta dice di sì.
* Quali di questi titoli erano davvero prestabili, e a che prezzo, il giorno 6? Il dato gratuito non c'è.

## Non verificato
Prestabilità storica; prezzo d'asta vero (si usano apertura e chiusura delle barre giornaliere); disponibilità della vendita in asta per titoli appena quotati; il 2025-2026 non è stato guardato; nessun revisore.

## Letture delle regole che ho dovuto scegliere
Sono i 26 punti di `AMBIGUITA.md`, tutti chiusi prima dei rendimenti.

## Fatti per la scheda
* Nei bilanci le parole «traded in the OTC market» compaiono anche per contratti derivati, e chi non è ancora quotato può scrivere che «chiederà» la quotazione sull'OTCQB: un filtro di parole va letto.
* Alpaca non sempre collega un cambio di simbolo o di classe (GNCMA e GLIBA): «nessuna barra prima» non prova che la società sia nuova in borsa.
* Delle società passate da fuori borsa a una borsa vera nel 2016-2024, la gran parte oggi non risulta vendibile allo scoperto su Alpaca (58 su 69 in un conteggio).
