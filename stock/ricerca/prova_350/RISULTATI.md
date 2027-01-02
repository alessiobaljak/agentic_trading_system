# Prova 350: la notte con il modello, con più somma quando il VIX è alto. Risultati (1° gennaio 2027)

## Riepilogo
**La V0 non passa**: 5 condizioni su 7; mancano la 3 (meglio della sola leva) e la 7 (esame intero: 2018 in perdita). L'originale resta com'è. Il 2025-2026 non si apre. Solo dati fino al 31/12/2024, conto da 10.000 $. Non rivisto dal revisore.

La V0 rende 34,05% l'anno contro 23,21% dell'originale e 27,73% della stessa somma media messa tutte le notti, con discesa −15,2% contro −9,0% e −11,0%.

## La prova come è scritta e scala di tempo
`REGOLE.md` (non modificata): «Stessi titoli, stesso modello, stessi orari. Cambia solo **quanto** si investe ogni notte: da 100% (come oggi) fino a 190% del conto, di più quando il VIX è alto.» Scala: una decisione al giorno, asta di chiusura → asta d'apertura; VIX del giorno di borsa prima. Letture scelte prima: `AMBIGUITA.md` (12 punti).

## Implementazione
`conto.py` (`parita`, `prova`, `scorri`); usa tavola, misure ed esame di `prova_348/conto.py`. Numero di salvataggio in git: non letto. Seme 350 solo per gli scorrimenti.

## Parità prima dei rendimenti (`parita.json`)
1. `m` = 1 con 0,01% rifà `originale_G1` della 258: differenza massima 1e-16.
2. `m` = 1 senza scarto rifà `originale` della 348: 1e-16.
3. Stesse 88.000 posizioni dell'originale in tutte le versioni e nelle somme fisse.
4. VIX presente in tutte le 1.760 notti, data sempre prima di g (distanza massima 4 giorni).

## Varianti provate
V0, V1, V2, le tre somme fisse e l'originale, ognuna anche con 0,01% in più (`varianti.csv`, 14 righe); 1.000 scorrimenti (`scorrimenti.csv`). Nessuna versione non prevista.

## Risultati 2018-2024 (1.760 giorni)
| | `m` medio | L'anno | Discesa | Mesi in guadagno su 100 | Anni in perdita oltre gli interessi | Con 0,01% in più: l'anno / discesa / mesi / anni in perdita |
|---|---|---|---|---|---|---|
| Originale | 1,00 | 23,21% | −9,0% | 63 | 2018 | 17,83% / −11,9% / 57 / 2018, 2019 |
| **V0** | 1,18 | 34,05% | −15,2% | 67 | 2018 | 27,08% / −16,0% / 58 / 2018, 2019 |
| V0 a somma fissa | 1,18 | 27,73% | −11,0% | 64 | 2018 | 21,11% / −13,6% / 57 / 2018, 2019 |
| V1 | 1,17 | 34,84% | −16,2% | 63 | 2018 | 27,89% / −17,0% / 57 / 2018, 2019 |
| V1 a somma fissa | 1,17 | 27,32% | −10,7% | 64 | 2018 | 20,81% / −13,7% / 58 / 2018, 2019 |
| V2 | 1,25 | 29,38% | −13,8% | 64 | 2018 | 22,23% / −17,5% / 56 / 2018, 2019 |
| V2 a somma fissa | 1,25 | 29,43% | −11,6% | 65 | 2018 | 22,31% / −14,4% / 57 / 2018, 2019 |
| SPY | | 13,64% | −33,7% | 64 | 2018, 2022 | |

Anno per anno (conto, interessi compresi):
| | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| Originale | −2,9 | 5,0 | 87,5 | 47,9 | 11,6 | 14,7 | 18,7 |
| V0 | −2,9 | 5,1 | 171,0 | 71,6 | 15,7 | 17,4 | 20,1 |
| V0 a somma fissa | −3,2 | 6,4 | 111,0 | 59,4 | 13,0 | 16,5 | 21,3 |
| V1 | −3,9 | 5,8 | 178,7 | 73,4 | 19,6 | 15,3 | 19,0 |
| V2 | −5,1 | 4,4 | 134,3 | 56,9 | 15,0 | 16,8 | 23,5 |
| SPY | −5,1 | 32,3 | 15,6 | 31,3 | −19,0 | 26,0 | 25,6 |
| `m` medio di V0 | 1,09 | 1,03 | 1,52 | 1,13 | 1,42 | 1,04 | 1,03 |

## Le sette condizioni (V0, senza scarto in più)
| | Condizione | Numeri | Esito |
|---|---|---|---|
| 1 | più dello SPY, discesa non peggiore | 34,05 contro 13,64%; −15,2 contro −33,7% | sì |
| 2 | più dell'originale, Sharpe non più basso | 34,05 contro 23,21%; 2,08 contro 2,03 | sì |
| 3 | meglio della somma fissa | 34,05 contro 27,73%; discesa −15,2 contro −11,0% (ammesso 1 punto); probabilità 0,52 e 0,90 | **no** |
| 4 | battere lo SPY, due probabilità 0,80 | 0,996 e 0,91 | sì |
| 5 | senza 2020 e 2021, più della somma fissa | 10,78 contro 10,48% | sì |
| 6 | scorrimenti, al massimo 50 su 1.000 | 0 (mediana 27,58%, massimo 33,40%) | sì |
| 7 | nessun anno in perdita, t 3, probabilità 0,80 | 2018 in perdita; t 3,63; probabilità 1,00 | **no** |

Giorni efficaci 770 su 1.760: limitarli ai veri non cambia niente.

### Altro
* Senza 2020 e 2021: V0 10,78%, originale 9,19%, somma fissa 10,48%. Quasi tutto il vantaggio del momento viene da quei due anni.
* Notte peggiore: originale −4,9%, V0 −7,8%, somma fissa −5,5%.
* Notti con `m` sopra 1: 52%. Lordo medio 106%, massimo 183%; comprato massimo 93%: **nessun debito, interessi 0 $**; nessuna notte tagliata.
* Commissioni e FINRA l'anno: originale 992 $, V0 1.186 $, somma fissa 1.181 $.

## Variante migliore e sensibilità
La V1 rende di più (34,84%) con discesa −16,2%; ha lo stesso 2018 in perdita e non decide. La V2 rende quanto la sua somma fissa: la soglia sull'ultimo anno non sceglie il momento.

## Anomalie e possibili errori di motore o dati
* **Bloccanti e Alti**: nessuno trovato nei controlli fatti (non è una revisione).
* Medio, ereditato: l'elenco dei titoli vendibili allo scoperto è quello del 24 dicembre 2026. Non misurato.
* Medio: zero scarto nelle aste è un'ipotesi; con la somma più alta pesa di più (con 0,01% in più V0 27,08%).
* Basso: il conto investe ogni notte rispetto a 10.000 $ fissi, come l'originale; i rendimenti si compongono come quota di quella base.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi il risultato. Non verificato: che il conto con le aste si apra con 10.000 $; il margine che Alpaca chiede sui singoli titoli in quelle notti; le aste con la somma vera; il 2025-2026 (non aperto).

## Fatti per la scheda
Nessun fatto nuovo sul mercato: la prova usa dati già descritti.

## Apertura del 2025-2026 (2 gennaio 2027, una volta sola, solo V0)
**Passa il criterio scritto nelle note di `REGOLE.md`: 4 condizioni su 4.** Autorizzata in `../aperture.json` (voce 350, revisione `../../revisioni/2027-01-02-prova-350.md`). Codice: `apertura.py`, che usa il conto di `conto.py`. 482 notti, dal 10 gennaio 2025 al 10 dicembre 2026, 10.000 $.

| Condizione | V0 | Confronto | Esito |
|---|---|---|---|
| Più dello SPY degli stessi giorni (l'anno) | 18,05% | 11,85% | sì |
| Discesa non peggiore | −9,5% | −18,8% | sì |
| 2025 in guadagno | +28,2% | SPY +19,1% | sì |
| 2026 in guadagno (all'10/12) | +7,15% | SPY +4,0% | sì |

Accanto, senza decidere:
| Riga | L'anno | Discesa | 2025 | 2026 | 2025 / 2026 oltre gli interessi | Mesi in guadagno su 100 (23 mesi) | Con 0,01% in più per lato: l'anno / discesa / 2026 oltre gli interessi |
|---|---|---|---|---|---|---|---|
| **V0** | 18,05% | −9,5% | 28,2 | 7,15 | 23,2 / 3,4 | 61 | 12,37% / −10,4% / **−1,2** |
| Originale | 14,50% | −8,2% | 21,2 | 6,95 | 16,5 / 3,2 | 70 | 9,54% / −8,9% / −0,9 |
| Somma fissa 1,10 | 15,08% | −9,1% | 23,1 | 6,2 | 18,4 / 2,6 | 74 | 9,55% / −9,9% / −2,0 |
| SPY | 11,85% | −18,8% | 19,1 | 4,0 | 14,5 / 0,4 | 61 | |

Con 0,01% in più per lato la V0 resta sopra lo SPY di poco (12,37% contro 11,85%) e nel 2026 rende meno dei buoni del Tesoro (il conto resta in guadagno: +2,4%).
Somma della notte: `m` medio 1,11 nel 2025 e 1,10 nel 2026; sopra 1 nel 44% delle notti; lordo massimo 181%; nessuna notte ridotta, nessun debito; commissioni circa 1.060 $ l'anno.
Ottobre 2025 fa +13,1% (originale +12,5%); aprile 2025 +6,5% (originale +2,4%, SPY −0,45%).

Mese per mese (%, V0 / originale / somma fissa / SPY):
| Mese | 2025 | 2026 |
|---|---|---|
| gennaio (dal 10 nel 2025) | 1,81 / 1,69 / 1,80 / 2,98 | 4,81 / 4,65 / 5,27 / 1,79 |
| febbraio | 3,62 / 3,38 / 3,98 / −2,34 | −1,62 / −1,29 / −1,77 / −1,30 |
| marzo | −1,03 / −1,37 / −1,81 / −3,62 | −1,17 / −1,37 / −1,54 / −4,28 |
| aprile | 6,54 / 2,38 / 2,78 / −0,45 | −0,37 / 0,26 / 0,10 / 9,98 |
| maggio | −0,24 / 0,23 / 0,41 / 6,13 | 3,15 / 3,13 / 3,57 / 5,26 |
| giugno | 1,05 / 0,83 / 0,96 / 4,52 | 1,16 / 0,87 / 1,21 / −1,43 |
| luglio | 0,99 / 0,99 / 0,98 / 0,66 | 1,79 / 1,21 / 1,10 / 1,60 |
| agosto | −0,54 / −0,54 / −0,69 / 2,98 | 3,74 / 3,74 / 3,11 / 0,54 |
| settembre | 0,30 / 0,30 / 0,33 / 4,69 | −0,10 / −0,10 / 0,05 / 0,54 |
| ottobre | 13,10 / 12,52 / 13,99 / 2,23 | −4,84 / −4,82 / −5,46 / −1,56 |
| novembre | −0,40 / −1,11 / −1,22 / −0,45 | 2,78 / 2,87 / 3,31 / −1,74 |
| dicembre (2026 fino al 10) | 0,73 / 0,73 / 0,34 / 0,72 | −1,97 / −2,01 / −2,38 / −4,57 |

**Parità prima dell'apertura** (`parita_apertura.json`), con `m` = 1: rifà l'originale con commissione salvato dalla prova 194 (a 30.000 $, come quella) e l'originale senza commissione della prova 176 (10.000 $, senza e con 0,01%), differenza massima 1e-16 in ogni notte.
**Letture e limiti**: la tavola del periodo chiuso comincia il 10/1/2025 (mancano 5 notti di inizio gennaio); la notte dell'11/12/2026 non ha l'apertura successiva ed è tolta; contanti al buono del Tesoro vero del 2025-2026 (`chiuso_fred_DTB3.csv`; con il tasso fermo a fine 2024, come nelle aperture della 176, 18,22%: stesso esito); VIX di sviluppo più `chiuso_g1_yahoo_VIX.csv` (uguali sui 4.427 giorni comuni), sempre quello della seduta prima; 3 posizioni senza prezzo d'apertura contate a rendimento zero. Il 2025-2026 di questa famiglia era già stato guardato molte volte: non è una conferma pulita.
