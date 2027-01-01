# Prova 035: dentro la fascia difesa dalla banca centrale (dollaro di Hong Kong e corona danese)

Calcolata il 1° gennaio 2027, solo 2016-2024 (storia dal 2015). Il 2025-2026 non è stato aperto.

## Riepilogo
**Esame intero: no**, in tutte e tre le versioni.

Lettura fissata (V1), ogni condizione:
| Condizione | Numero | Esito |
|---|---|---|
| Netto positivo dopo le spese | conto da 10.000 a 8.073 $, -2,35% l'anno | no |
| Nessun anno 2016-2024 in perdita | in perdita 2016, 2018, 2019, 2020, 2022, 2023; fermi (zero, contati come non in guadagno) 2017, 2021, 2024 | no |
| t robusto da 3 | -5,43 | no |
| Probabilità che non sia fortuna da 0,80 (tre versioni) | 0,00 | no |

Accanto: Sharpe -2,46; discesa più grande -20,95%; mesi in guadagno 3,7 su 100; 13 operazioni in nove anni.

## La prova come è scritta
Vedi `REGOLE.md` (salvata, commit f94787d9). Letture scelte in `AMBIGUITA.md`, scritte prima dei rendimenti.

## Implementazione
- `prova035.py` (nuovo, non ancora salvato in git): usa `dati.minuti`, `spese.differenza`, `spese.scarto`, `spese.notte`, `esame.esame`.
- Uso: `PYTHONPATH=. python3 forex/ricerca/prova_035/prova035.py controllo` e poi `tutto`. Seme 35 (serve solo a scegliere le operazioni del controllo a mano).
- File: `serie_V1/V2/V3.csv`, `serie_coppie_V1.csv.gz`, `per_coppia.csv`, `operazioni_V1/V2/V3.csv.gz`, `esiti.json`, `varianti.csv`.

## Controllo a mano prima del calcolo intero
Tre operazioni di V1 scelte a caso, rifatte con un conto separato (ore di Londra). Le spese sono in punti base.

| Operazione | Entrata / uscita | Spese | Notti, interessi, correzione | Prezzo netto di differenza e scarto | Totale (a mano = motore) |
|---|---|---|---|---|---|
| USDHKD venduta | 14 mar 2018 14:01 / 29 ago 2018 14:05, per tempo | differenza 1,35 (chiusura); scarto 1,0, per 3 all'entrata (sono le 10:01 di New York) | 168; -0,1750%; -1,4000% | -0,1697% | -1,7447% |
| USDHKD comprata | 14 mar 2016 14:01 / 29 ago 2016 14:01, per tempo | differenza 1,75 per 3; scarto 1,0, per 3 all'entrata | 168; -0,5250%; nessuna | -0,1064% | -0,6314% |
| EURDKK venduta | 14 feb 2023 14:01 / 1 ago 2023 14:01, per tempo | differenza 1,46; scarto 1,0 | 168; -0,5228%; nessuna | -0,0451% | -0,5678% |

Notte tripla il mercoledì compresa. Il conto a mano usa gli stessi prezzi caricati dal motore. Nessuna protezione è mai stata toccata, quindi il suo codice è stato provato a parte su 6 livelli finti (uguale al conto diretto 6 su 6).

## Versioni provate
Tre, come dichiarate. Ogni corsa è in `varianti.csv` (21 righe: gruppo, senza correzione, differenza doppia, ogni coppia da sola a 1 e a 2,5 volte). Nessun errore.

## Risultati per versione (gruppo, con la correzione)
| | V1 (fissata) | V2 | V3 |
|---|---|---|---|
| Operazioni | 13 | 11 | 18 |
| Rendimento l'anno | -2,35% | -2,02% | -2,80% |
| Conto finale ($) | 8.073 | 8.325 | 7.751 |
| Discesa più grande | -20,95% | -18,48% | -23,86% |
| Sharpe | -2,46 | -2,22 | -2,54 |
| t robusto | -5,43 | -5,22 | -5,70 |
| Probabilità | 0,00 | 0,00 | 0,00 |
| Mesi in guadagno su 100 | 3,7 | 4,6 | 9,3 |
| Operazioni in guadagno su 100 | 8 | 9 | 17 |
| Perdita peggiore dentro il giorno | -0,69% | -0,58% | -0,69% |
| Leva massima | 5,0 | 5,0 | 5,0 |
| Esame | no | no | no |

La perdita peggiore dentro il giorno è il 22 maggio 2023 in tutte e tre.

## Per anno (%)
| Anno | V1 | V2 | V3 | V1 senza correzione |
|---|---|---|---|---|
| 2016 | -0,47 | -0,38 | -1,14 | -0,47 |
| 2017 | 0 | 0 | 0 | 0 |
| 2018 | -6,03 | -4,29 | -6,87 | -2,61 |
| 2019 | -1,58 | -2,52 | -1,56 | +1,12 |
| 2020 | -3,40 | -3,07 | -3,57 | -3,40 |
| 2021 | 0 | 0 | 0 | 0 |
| 2022 | -4,27 | -4,17 | -5,54 | -0,77 |
| 2023 | -5,16 | -3,57 | -5,70 | +0,13 |
| 2024 | 0 | 0 | -0,43 | 0 |

## Guadagno medio per operazione (% del valore della posizione)
| | V1 | V2 | V3 |
|---|---|---|---|
| Prima delle spese | +0,144 | +0,198 | +0,094 |
| Differenza e scarto | -0,049 | -0,047 | -0,037 |
| Interessi pagati | -0,280 | -0,267 | -0,261 |
| Interessi incassati | 0 | 0 | 0 |
| Correzione di Hong Kong (media su tutte) | -0,463 | -0,539 | -0,353 |
| Dopo tutte le spese | -0,648 | -0,656 | -0,557 |
| Notti medie | 139 | 142 | 125 |

Somma sulle 13 operazioni di V1, in % del valore di una posizione (a 2,5 volte pesano 2,5 volte sul conto): prima delle spese +1,87; differenza e scarto -0,64; interessi pagati -3,64; incassati 0; correzione -6,02; netto -8,43.

## Senza la correzione di Hong Kong
| | V1 | V2 | V3 |
|---|---|---|---|
| Rendimento l'anno | -0,68% | -0,36% | -1,03% |
| Discesa più grande | -8,67% | -6,66% | -11,79% |
| Sharpe | -0,73 | -0,40 | -0,95 |
| t robusto | -2,03 | -1,17 | -2,60 |
| Probabilità | 0,005 | 0,036 | 0,001 |
| Mesi in guadagno su 100 | 9,3 | 12,0 | 16,7 |
| Anni non in guadagno | 7 | 7 | 7 |

La correzione non cambia l'esito.

## Differenza fra i prezzi doppia
V1 -2,44% l'anno, Sharpe -2,52; V2 -2,08%, -2,26; V3 -2,88%, -2,60.

## Per coppia e per valuta
Dentro il gruppo (somma dei rendimenti giornalieri del conto): EURDKK (euro e corona) V1 -5,0, V2 -3,0, V3 -7,5 punti; USDHKD (dollaro americano e di Hong Kong) V1 -16,3, V2 -15,3, V3 -17,9. Non c'è guadagno da attribuire a una valuta; in V1 il 76% della perdita viene da USDHKD.

Ogni coppia da sola a 1 volta il conto (a 2,5 volte in `varianti.csv`: stessi Sharpe, rendimenti circa 2,5 volte). Probabilità con sei Sharpe.

| Coppia, versione | Operazioni | Rendimento l'anno | Discesa | Sharpe | t | Probabilità | Mesi su 100 |
|---|---|---|---|---|---|---|---|
| EURDKK V1 | 5 | -0,22% | -2,00% | -1,36 | -4,06 | 0,00 | 2,8 |
| EURDKK V2 | 3 | -0,13% | -1,20% | -0,96 | -2,89 | 0,00 | 0,9 |
| EURDKK V3 | 8 | -0,33% | -2,96% | -1,72 | -5,17 | 0,00 | 4,6 |
| USDHKD V1 | 8 | -0,72% | -7,05% | -2,11 | -4,58 | 0,00 | 4,6 |
| USDHKD V2 | 8 | -0,67% | -6,67% | -1,99 | -4,44 | 0,00 | 4,6 |
| USDHKD V3 | 10 | -0,78% | -7,49% | -2,01 | -4,61 | 0,00 | 8,3 |

Nessuna passa. Guadagno medio per operazione di V1 prima e dopo le spese: EURDKK -0,029% e -0,403%; USDHKD +0,252% e -0,802%.

## Uscite
| V1 | Ritorno al centro | Dopo 120 giorni | Protezione |
|---|---|---|---|
| EURDKK | 1 | 4 | 0 |
| USDHKD | 3 | 5 | 0 |

V2: ritorno 3, tempo 8, protezione 0. V3: ritorno 7, tempo 10, fine periodo 1, protezione 0.
Con V1 c'è una posizione su EURDKK 22 giorni su 100, su USDHKD 33, su nessuna 61, su tutte e due 17.

## Giorni da guardare
| Giorno | V1 | V2 (chiusura / dentro) | V3 (chiusura / dentro) |
|---|---|---|---|
| 7 ottobre 2016 | 0 (ferma) | 0 | -0,08% / -0,17% |
| 3 gennaio 2019 | 0 (ferma) | -0,01% / -0,18% | 0 |
| 5 agosto 2024 | 0 (ferma) | 0 | 0 |

## Rotture simulate della fascia (conto aritmetico, posizione piena, contro la posizione, senza protezione)
| Rottura | Una coppia (2,5 volte) | Tutte e due | Sul conto finale di V1, una / due |
|---|---|---|---|
| 5% | -12,5% | -25% | 7.064 $ / 6.055 $ |
| 20% | -50% | -100% (conto azzerato) | 4.037 $ / 0 $ |

## Sensibilità alle versioni vicine
Le tre versioni danno lo stesso segno e numeri vicini. Soglie più larghe (V2) perdono un poco meno, più strette (V3) un poco di più.

## Anomalie e possibili errori
- I casi contati non coincidono con le regole: ingressi nella zona 2016-2024 con V1 sono 35 per USDHKD e 31 per EURDKK, contro 40 e 29. Con le 14:00 in ora di Greenwich (senza ora legale) vengono 38 e 30, con massimi annui 14 e 11 come nelle regole: forse il conteggio fu fatto così. Ho seguito il testo (`Europe/London`). Nessuna definizione provata dà esattamente 40 e 29.
- Le protezioni non sono mai toccate: nel 2015-2024 nessun minuto arriva a 7,8700 d'acquisto o a 7,7300 di vendita.
- Lo strumento comune dà lo scarto di 0,01% anche a EURDKK e USDHKD (corona e dollaro di Hong Kong fuori dalle valute principali): lasciato così, è prudente.
- Giorni senza il prezzo delle 14:00: EURDKK 58, USDHKD 66 su 2.336. Entrate perse per prezzo mancante: V1 0, V2 3, V3 1.
- Durante il mio lavoro `forex/README.md` e `forex/ricerca/dati.py` sono stati cambiati da altri (alle 15:15, dopo il calcolo): una nota sul lato del prezzo prima del 2009, che qui non conta.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Che cosa non è verificato
- La correzione del 3% per Hong Kong è un'ipotesi delle regole, non una misura; il tasso di mercato di Hong Kong e di Danimarca non è stato confrontato.
- Il controllo a mano non rilegge i prezzi da una seconda fonte.
- Le rotture della fascia sono solo aritmetica: in un salto vero la spesa sarebbe molto più larga.
- Nessuna revisione indipendente; 2025-2026 non visto.

## Fatti per la scheda
- EURDKK e USDHKD: la differenza misurata fra i prezzi (ore 9, 16 e 19 di New York, 2016-2024) ha mediane annue fra 1,4 e 2,9 punti base, massimo 3,4.
- Dal 2015 al 2024 i due cambi sono rimasti sempre dentro o a un passo dalle fasce scritte nelle regole (numeri tolti: repository pubblico).
- Dal 2016 al 2024 i tassi ufficiali di euro e Danimarca differiscono al più di 0,65 punti: con il margine di 0,75% l'interesse è pagato in tutti e due i versi.

## Letture delle regole scelte
Le 15 letture stanno in `AMBIGUITA.md`, con la tabella di dove è ogni spesa.
