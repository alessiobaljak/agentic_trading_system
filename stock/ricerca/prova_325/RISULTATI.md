# Prova 325: stagione delle vendite. Risultati (1° gennaio 2027)

## Riepilogo
**Esame intero: no.** Nessuna delle tre versioni batte lo SPY. La versione fissata (V1) perde il 15,3% l'anno con una discesa dell'88%, mentre lo SPY degli stessi giorni rende il 14,7% con una discesa del 34%. Anni in perdita di V1: 2019, 2020, 2021, 2022, 2023, 2024. Il periodo chiuso non si apre. Solo dati fino al 31/12/2024.

### Prima di ogni rendimento (controllo delle regole)
Società con l'indice calcolabile nell'universo (ne servono almeno 200): superato.

| Anno | Minimo in un mese | Media | Universo medio |
|---|---|---|---|
| 2016 (da maggio) | 605 | 626 | 818 |
| 2017 | 627 | 646 | 871 |
| 2018 | 683 | 721 | 950 |
| 2019 | 704 | 727 | 920 |
| 2020 | 694 | 838 | 954 |
| 2021 | 914 | 994 | 1127 |
| 2022 | 897 | 955 | 1080 |
| 2023 | 873 | 895 | 982 |
| 2024 | 887 | 944 | 1032 |

Settori dei 25 (codice di settore a due cifre, quota dei posti):
* più bassi: chimica e farmaci (28) 34%, informatica e servizi (73) 9%, svago (79) 6%, petrolio e gas (13) 6%, elettronica (36) 6%;
* più alti: chimica e farmaci (28) 24%, informatica e servizi (73) 9%, petrolio e gas (13) 7%, svago (79) 7%, elettronica (36) 6%.

Per anno: `prima_settori_bassi_anno.csv` e `prima_settori_alti_anno.csv`.

## La prova come è scritta
`REGOLE.md`. Ogni mese si comprano le 25 società con il trimestre in corso di solito più debole nelle vendite e si vendono le 25 con il trimestre più forte (V1, 90% e 90%). V2: le stesse comprate, coperte con lo SPY venduto. V3: solo le comprate, al 100%. Conto di 10.000 $.

## Implementazione
* `segnale.py` (universo e indice), `conto.py` (conto, esame, segnale rimescolato, informazioni), `controlli.py` (controlli di errore).
* Non salvati in git (nessun salvataggio fatto da me). Si rifà con `python3 -m stock.ricerca.prova_325.segnale` e poi `python3 -m stock.ricerca.prova_325.conto`; seme 325.
* Numeri completi in `risultati.json`. Nessuna richiesta ad Alpaca o alla SEC: solo dati già in casa. Spazio usato in `dati/p325/`: 1,6 MB.

## Versioni provate
Tre (V1 fissata, V2, V3), più le informazioni e il segnale rimescolato, tutto in `varianti.csv`. Due diagnosi (senza gennaio 2021; rese limitate a +50%) sono registrate e non sono versioni.

## Risultati per versione (2 maggio 2016 - 31 dicembre 2024, 2.182 giorni)
| | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| Rendimento l'anno | -15,3% | -3,3% | 10,0% | 14,7% |
| Discesa più grande | -88,1% | -49,1% | -48,6% | -33,7% |
| Sharpe su 252 giorni | -0,36 | -0,10 | 0,47 | 0,85 |
| Sharpe oltre i contanti | -0,43 | -0,21 | 0,40 | 0,74 |
| Operazioni | 6.072 | 3.648 | 3.578 | 1 |
| Spese di scambio | 941 $ | 539 $ | 1.096 $ | - |
| Prestito dei titoli | 1.926 $ | 2.474 $ | 0 | - |
| Interessi sul debito | 8 $ | 1 $ | 6 $ | - |
| Interessi sui contanti incassati | 1.005 $ | 1.698 $ | 8 $ | - |
| Conto finale da 10.000 $ | 2.375 $ | 7.477 $ | 22.842 $ | - |

### Le condizioni della lettura
| Condizione | V1 | V2 | V3 |
|---|---|---|---|
| 1. Più dello SPY con discesa non peggiore | no | no | no |
| 2a. Probabilità che lo Sharpe superi quello dello SPY (almeno 0,80) | 0,00 | 0,00 | 0,16 |
| 2b. Probabilità della serie differenza, con lo sconto per 3 | 0,00 | 0,00 | 0,11 |
| 3. Segnale rimescolato: giri su 100 in cui il criterio 1 passa (al massimo 5) | 0 | 0 | 0 |
| 4. Nessun anno in perdita oltre i contanti | 6 anni | 6 anni | 3 anni |
| 4. t robusto (almeno 3) | -1,02 | -0,62 | 1,20 |
| 4. Probabilità dell'esame, con lo sconto (almeno 0,80) | 0,00 | 0,04 | 0,54 |

* Anni in perdita: V1 2019-2024; V2 2018, 2019, 2020, 2022, 2023, 2024; V3 2018, 2022, 2024. Con il guadagno composto oltre gli interessi sono gli stessi.
* La condizione 3 è rispettata alla lettera (0 su 100) ma non dice nulla a favore: neanche il segnale vero passa il criterio 1.
* Con i giorni efficaci mai sopra i giorni veri: t V1 -1,02, V2 -0,62, V3 1,19; probabilità 2a 0,00, 0,00, 0,16. Nessun esito cambia.

### Per anno (conto / SPY)
| Anno | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| 2016 (8 mesi) | +25,7% | +13,5% | +27,3% | +9,2% |
| 2017 | +15,5% | +2,7% | +27,4% | +21,7% |
| 2018 | +22,1% | +0,1% | -3,9% | -4,6% |
| 2019 | -5,2% | -1,4% | +28,3% | +31,2% |
| 2020 | -16,9% | -4,3% | +12,3% | +18,3% |
| 2021 | -71,9% | +1,6% | +33,7% | +28,7% |
| 2022 | -20,6% | -12,6% | -30,3% | -18,2% |
| 2023 | -13,7% | -2,8% | +17,7% | +26,2% |
| 2024 | -11,8% | -21,3% | -7,4% | +24,9% |

## Sensibilità (solo informazione, non cambia l'esito)
Rendimento l'anno.

| | V1 | V2 | V3 |
|---|---|---|---|
| Prestito zero | -13,2% | -0,6% | 10,0% |
| Prestito cinque volte (15%) | -20,3% | -13,1% | 10,0% |
| Senza i corti oggi non facili da prestare | -14,0% | -3,3% (non ha corti su società) | 10,0% |
| Interessi prudenti (niente sul ricavato dei corti) | -15,4% | -5,0% | 10,0% |

Segnale rimescolato, rendimento l'anno (mediana; 95° valore su 100; giri sopra il vero): V1 -0,8%; 3,4%; 100. V2 -3,4%; 0,4%; 48. V3 10,2%; 15,0%; 54.
Cioè: nelle sole comprate il segnale non si distingue dal caso; nella differenza fra comprate e vendute (V1) ha fatto peggio di tutti i 100 giri.

## Anomalie e possibili errori
* **Alto (rischio di V1)**: GameStop era fra i 25 venduti a gennaio 2021 (il suo trimestre forte è quello delle feste) ed è salita di circa dodici volte nel mese. V1 è scesa del 66% il 27 gennaio, l'esposizione è arrivata a 11,5 volte il conto e il conto ha chiuso tutto per margine (una volta in tutto il periodo). Fino a quel giorno si resta ben oltre il 200%. Il controllo del margine è solo alla chiusura e con i minimi di legge: nella realtà Alpaca poteva chiudere prima.
* Senza gennaio 2021 V1 farebbe -0,1% l'anno: l'esito non dipende da quel mese.
* Rendimenti mensili dei titoli, senza spese e limitati a +50% (diagnosi): bassi 10,6% l'anno, alti 9,4%. Senza limite: bassi 15,6%, alti 19,0%, tutto l'universo 14,6% (medie semplici per 12). La differenza dello studio (8,4 punti) non si vede; per anno, bassi meno alti: +27, +20, +27 punti nel 2016-2018, poi -4, -21, -32, -13, -27, -7.
* **Medio**: chimica e farmaci pesano 34% fra i bassi e 24% fra gli alti: molte società di ricerca con ricavi a salti, dove la «stagione» probabilmente è un caso. Le regole non le escludono.
* **Medio**: la gamba venduta di V1 dopo ogni ribilanciamento è in media al 70% invece del 90%: 335 corti su 2.600 non si aprono perché un'azione costa più della quota (anche perché il conto si è ridotto); 13 saltati o non aumentati per la regola del calo del 10%. V1 resta quindi in parte comprata sulla borsa. In V2 lo SPY venduto è in media all'88%.
* V2 fra un mese e l'altro è arrivata al 210% di esposizione (limite di notte 200%); V3 al 100%.
* Correzione degli scorpori sbagliati di Alpaca: 21 giorni resi neutri. Titoli spariti e chiusi all'ultimo prezzo: V1 21, V2 e V3 12.
* Comando negato: una lettura dei nomi delle colonne che avevo lanciato con `/usr/bin/env python3` è stata negata (con ogni probabilità per la regola che vieta `env`). Ho rifatto la stessa lettura con `python3` diretto, da un file. La sessione lo valuti.

## Versioni non previste che proporrei (non eseguite)
Nessuna: il segnale non mostra vantaggio nemmeno prima delle spese.

## Domande aperte
Nessuna che cambi l'esito.

## Cosa non è verificato
* Il conto non è stato rifatto da un secondo programma indipendente (controllata solo la direzione con i rendimenti mensili delle liste).
* Società che scrivono i ricavi con voci non presenti nelle basi comuni (per esempio SalesRevenueGoodsNet) sono fuori: quante non è contato.
* Scambi alla chiusura della barra, non all'asta. Facilità di prestito solo di oggi. Legame fra titoli e società preso così com'è.
* L'esclusione di finanza e servizi usa il codice di settore dei bilanci; i fondi si escludono dal nome.

## Letture scelte
Tutte in `AMBIGUITA.md`, chiuse alle 03:37 UTC prima dei rendimenti, con il posto di ogni costo. La principale: per V1 e V2 gli interessi si contano su tutto il conto (come il conto a mente delle regole), accanto la lettura prudente.
