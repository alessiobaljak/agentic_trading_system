# Il confronto per il conto vero di gennaio: risultati

Regole: `allocazione/CONFRONTO_GENNAIO.md` (0c25f22). Codice: `allocazione/confronto_gennaio.py`. Serie dei giorni in `allocazione/confronto_gennaio/` (`strategia_*.csv.gz`, `miscela_*.csv.gz`: sviluppo e chiuso in fila). Nessun giudizio: i numeri vanno al portfolio-allocator.

## Come si e calcolato
* Tutte al 300%, motore orario delle prove 257 e 258 con lo stop del conto vero (-35% dal massimo, ripartenza giusta). Periodi: sviluppo 4 gennaio 2021 - 29 dicembre 2024 (1456 giorni); periodo chiuso 30 dicembre 2024 - 6 dicembre 2026 (707 giorni, aperto dalla prova 258, ultimo giorno con le candele per tutte le monete); totale = le due serie in fila (il conto del periodo chiuso riparte vuoto il 30 dicembre 2024 e paga le spese di apertura; lo stop non porta stato da un periodo all'altro).
* Le quattro da sole: `simula2` (le basi salvate). **Controllo: ridanno le basi 257/258 sviluppo e `giorni_chiuso_*_senza_regola` con differenza relativa massima di 1,7e-15** (G1 neutra sviluppo: confronto sul 2022-2024 con `giorni_avanti_G1N_senza_regola`). Le miscele: un solo conto diviso in parti, quote riportate ogni lunedi con 0,07% sulla somma dei |cambi| di quota, stop sul valore del conto intero alle chiusure orarie che chiude tutte le parti, ripartenza dal lunedi con le parti riaperte (spese di apertura piene). **Il motore dei conti a parte sola ridà `simula2` a 2e-15 in tutti gli 8 casi** (stessi stop).
* Letture scelte (la piu semplice): massimo dello stop aggiornato ogni giorno (anche per F5; `simula2` lo aggiorna ogni settimana per F5: nei conti a parte sola uso `simula2`); il periodo chiuso riparte da conto vuoto; il conto piccolo usa 1.000 USDT fissi di partenza (non il saldo che cresce).

## Tabella: composto l'anno, Sharpe, discesa oraria, stop, saldo finale da 1.000 USDT
| conto | periodo | composto l'anno | Sharpe | discesa oraria | discesa fine giorno | stop | saldo finale | mese peggiore |
|---|---|---|---|---|---|---|---|---|
| F5 | sviluppo 2021-24 | +133% | 2.15 | -43.0% | -41.9% | 2 | 29.213 | 2024-03 -26% |
| F5 | chiuso 2025-26 | +90% | 1.78 | -44.7% | -41.7% | 1 | 3.460 | 2026-08 -21% |
| F5 | totale | +118% | 2.03 | -44.7% | -41.9% | 3 | 101.083 | 2024-03 -26% |
| G1 | sviluppo 2021-24 | +104% | 1.86 | -45.9% | -45.3% | 1 | 17.096 | 2023-12 -18% |
| G1 | chiuso 2025-26 | +117% | 2.29 | -32.4% | -30.0% | 0 | 4.472 | 2026-04 -11% |
| G1 | totale | +108% | 1.98 | -45.9% | -45.3% | 1 | 76.447 | 2023-12 -18% |
| G11 | sviluppo 2021-24 | +137% | 2.22 | -42.1% | -41.9% | 1 | 31.344 | 2023-12 -16% |
| G11 | chiuso 2025-26 | +114% | 2.18 | -31.9% | -29.4% | 0 | 4.350 | 2026-06 -16% |
| G11 | totale | +129% | 2.21 | -42.1% | -41.9% | 1 | 136.337 | 2023-12 -16% |
| G1 neutra | sviluppo 2021-24 | +110% | 2.03 | -36.9% | -35.8% | 1 | 19.415 | 2024-03 -18% |
| G1 neutra | chiuso 2025-26 | +87% | 1.99 | -34.8% | -32.2% | 0 | 3.348 | 2026-06 -15% |
| G1 neutra | totale | +102% | 2.01 | -36.9% | -35.8% | 1 | 64.998 | 2024-03 -18% |
| F5+G11 meta e meta | sviluppo 2021-24 | +136% | 2.33 | -44.0% | -43.6% | 1 | 30.811 | 2023-12 -21% |
| F5+G11 meta e meta | chiuso 2025-26 | +114% | 2.36 | -29.0% | -27.7% | 0 | 4.377 | 2026-06 -14% |
| F5+G11 meta e meta | totale | +129% | 2.33 | -44.0% | -43.6% | 1 | 134.863 | 2023-12 -21% |
| le quattro un quarto | sviluppo 2021-24 | +128% | 2.28 | -36.2% | -35.3% | 1 | 26.736 | 2023-12 -18% |
| le quattro un quarto | chiuso 2025-26 | +108% | 2.35 | -30.3% | -28.2% | 0 | 4.149 | 2026-06 -14% |
| le quattro un quarto | totale | +121% | 2.30 | -36.2% | -35.3% | 1 | 110.933 | 2023-12 -18% |

## Ogni anno solare (guadagno composto del conto nell'anno; 2021 dal 4 gennaio, 2024 comprende i due periodi, 2026 fino al 6 dicembre)
| conto | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| F5 | +415% | +58% | +50% | +142% | +96% | +75% |
| G1 | +336% | +50% | +7% | +147% | +164% | +68% |
| G11 | +696% | +86% | +8% | +98% | +164% | +64% |
| G1 neutra | +448% | +23% | +15% | +153% | +117% | +52% |
| F5+G11 meta e meta | +562% | +72% | +28% | +112% | +130% | +89% |
| le quattro un quarto | +477% | +54% | +20% | +154% | +136% | +74% |

## Gli stop del conto vero (giorno dall'epoca, ora UTC)
* F5: sviluppo [(18671, 3), (19734, 14)], chiuso [(20671, 6)]
* G1: sviluppo [(19738, 3)], chiuso []
* G11: sviluppo [(19734, 14)], chiuso []
* G1 neutra: sviluppo [(19809, 7)], chiuso []
* F5+G11 meta e meta: sviluppo [(19739, 10)], chiuso []
* le quattro un quarto: sviluppo [(19802, 20)], chiuso []

## Il conto piccolo: 1.000 USDT (500 o 250 USDT per parte nelle miscele); minimo di Binance 5 USDT di valore
| conto | peso perso (media) | peso perso nel giorno peggiore | posizioni sotto 5 USDT al giorno | posizioni al giorno |
|---|---|---|---|---|
| F5 | 0.01% | 0.27% | 0.1 | 51.3 |
| G1 | 0.01% | 0.32% | 0.1 | 53.4 |
| G11 | 0.01% | 0.30% | 0.1 | 52.2 |
| G1 neutra | 0.01% | 0.32% | 0.1 | 53.4 |
| F5+G11 meta e meta | 0.08% | 1.91% | 1.0 | 103.5 |
| le quattro un quarto | 0.97% | 6.70% | 10.7 | 210.3 |

Il peso perso e la parte del peso voluto che sta in posizioni piu piccole di 5 USDT (a 300% con 1.000 USDT, peso x capitale della parte); posizioni contate sui pesi del motore di ogni giorno (F5 ogni settimana). Non e simulato lo spostamento del peso su altre monete.

## F5+G11 come il bot (file di pesi unico) contro la miscela a parti separate

Regola (sessione principale, 18 dicembre): ogni giorno alle 00:05 pesi voluti = 0,5 x pesi di F5 della sua settimana (300%) + 0,5 x pesi di G11 del giorno (300%), posizione netta per moneta; il bot riporta ogni giorno tutto il conto a quei pesi (anche la parte di F5 torna ogni giorno ai pesi del lunedi). Stesso motore, stesse spese (ordini limite sulle variazioni nette per moneta), stesso stop sul conto intero, stessi giorni. **Le sei strategie gia calcolate restano identiche** (metriche di tutti e tre i periodi uguali a prima).

| conto | periodo | composto l'anno | Sharpe | discesa oraria | stop | saldo da 1.000 |
|---|---|---|---|---|---|---|
| miscela a parti separate (quote il lunedi) | sviluppo | +136% | 2.33 | -44.0% | 1 | 30.811 |
| miscela a parti separate (quote il lunedi) | chiuso | +114% | 2.36 | -29.0% | 0 | 4.377 |
| miscela a parti separate (quote il lunedi) | totale | +129% | 2.33 | -44.0% | 1 | 134.863 |
| come il bot (pesi netti ogni giorno) | sviluppo | +132% | 2.31 | -42.0% | 1 | 28.873 |
| come il bot (pesi netti ogni giorno) | chiuso | +107% | 2.21 | -30.3% | 0 | 4.080 |
| come il bot (pesi netti ogni giorno) | totale | +124% | 2.28 | -42.0% | 1 | 117.801 |

Ogni anno solare (2021 dal 4 gennaio, 2024 i due periodi, 2026 al 6 dicembre):
| conto | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| parti separate | +562% | +72% | +28% | +112% | +130% | +89% |
| come il bot | +546% | +65% | +26% | +118% | +119% | +85% |

Spese (punti l'anno, ordini limite) e scambio medio giornaliero (somma dei |cambi| di peso al giorno, in frazione del conto al 300%; senza deriva dei prezzi):
| periodo | spese bot | spese parti separate (+ riporto quote) | scambio bot | scambio parti separate |
|---|---|---|---|---|
| sviluppo | 9.9 | 9.7 (+0.06) | 0.547 | 0.563 |
| chiuso | 11.4 | 11.1 (+0.06) | 0.549 | 0.564 |

Letture: i pesi netti sono costruiti dai pesi di F5 e G11 gia nel motore; i prezzi di ogni moneta sono le candele del giorno del motore di G11 (o di F5 se G11 non la tiene); serie dei giorni in `allocazione/confronto_gennaio/miscela_F5_G11_come_il_bot.csv.gz`; programma `allocazione/confronto_gennaio.py` (non committato).
