# Controllo dei dati (prova 87)

* Dividendi tagliati all'ex_date <= 31/12/2024: 22369 righe, 828 simboli; speciali 111, estere 1870; regolari usate 20409 (stacchi unici simbolo+giorno 20331); ultima ex_date 2024-12-31.
* Decisioni: 30, dal 2017-06-30 al 2024-09-30; primo ordine 2017-07-03; ultimo trimestre chiuso alla chiusura del 2024-12-31.
* Righe segnale (decisione x simbolo con almeno 2 stacchi in 13 mesi): 16779; senza rate_prima: 394; senza prezzi per i frazionamenti: 40; con d: 16345.
* rate_prima piu' vecchio di 500 giorni: 227 righe; d grezzo diverso dall'aggiustato per piu' di 2 punti: 241 righe.
* Titoli per decisione (candidati: universo del mese, d calcolabile, prezzo di apertura il giorno dell'ordine): min 202, mediana 277, max 330.
* In universo ma senza prezzo di apertura il giorno dell'ordine (scartati): totale 15 su 8506.
* d <= -10% in totale 264; vendibili allo scoperto (oggi) 250; anche facili da prendere in prestito 250.
* Titoli senza prezzi prima della fine della tenuta (chiusi all'ultimo prezzo): V1: 5, V2: 5, V3: 6, V4: 0.
* Test del codice: `test_prova087_regole.py` (nessuno stacco dopo la decisione, rate_prima a 330 giorni, speciali ed estere fuori, ordine all'apertura, gambe uguali, prestito, seme 7, nessun dato dopo il 31/12/2024).

## Titoli per trimestre (tabella intera: `titoli_per_trimestre.csv`)

| decisione | ordine | in universo | candidati | d>0 | d>=+10% | d<=-10% | vendibili |
|---|---|---|---|---|---|---|---|
| 2017-06-30 | 2017-07-03 | 319 | 319 | 231 | 110 | 12 | 9 |
| 2017-09-29 | 2017-10-02 | 309 | 309 | 240 | 115 | 8 | 7 |
| 2017-12-29 | 2018-01-02 | 312 | 312 | 231 | 113 | 7 | 5 |
| 2018-03-29 | 2018-04-02 | 330 | 330 | 242 | 133 | 11 | 9 |
| 2018-06-29 | 2018-07-02 | 315 | 315 | 242 | 143 | 9 | 8 |
| 2018-09-28 | 2018-10-01 | 310 | 308 | 242 | 154 | 6 | 5 |
| 2018-12-31 | 2019-01-02 | 312 | 312 | 238 | 153 | 11 | 10 |
| 2019-03-29 | 2019-04-01 | 316 | 316 | 243 | 136 | 8 | 8 |
| 2019-06-28 | 2019-07-01 | 308 | 307 | 236 | 126 | 8 | 7 |
| 2019-09-30 | 2019-10-01 | 318 | 316 | 243 | 123 | 8 | 8 |
| 2019-12-31 | 2020-01-02 | 312 | 311 | 239 | 112 | 8 | 8 |
| 2020-03-31 | 2020-04-01 | 324 | 323 | 246 | 119 | 8 | 8 |
| 2020-06-30 | 2020-07-01 | 299 | 298 | 203 | 83 | 12 | 11 |
| 2020-09-30 | 2020-10-01 | 270 | 270 | 174 | 70 | 10 | 9 |
| 2020-12-31 | 2021-01-04 | 247 | 245 | 168 | 58 | 17 | 17 |
| 2021-03-31 | 2021-04-01 | 202 | 202 | 133 | 54 | 8 | 8 |
| 2021-06-30 | 2021-07-01 | 235 | 235 | 180 | 78 | 4 | 4 |
| 2021-09-30 | 2021-10-01 | 236 | 235 | 190 | 90 | 3 | 3 |
| 2021-12-31 | 2022-01-03 | 233 | 233 | 181 | 98 | 6 | 6 |
| 2022-03-31 | 2022-04-01 | 262 | 260 | 206 | 108 | 8 | 8 |
| 2022-06-30 | 2022-07-01 | 270 | 269 | 224 | 124 | 11 | 11 |
| 2022-09-30 | 2022-10-03 | 267 | 266 | 226 | 116 | 6 | 6 |
| 2022-12-30 | 2023-01-03 | 269 | 269 | 215 | 105 | 8 | 8 |
| 2023-03-31 | 2023-04-03 | 273 | 273 | 216 | 99 | 9 | 9 |
| 2023-06-30 | 2023-07-03 | 282 | 282 | 225 | 91 | 9 | 9 |
| 2023-09-29 | 2023-10-02 | 274 | 274 | 216 | 84 | 11 | 11 |
| 2023-12-29 | 2024-01-02 | 275 | 275 | 210 | 75 | 12 | 12 |
| 2024-03-28 | 2024-04-01 | 274 | 274 | 204 | 77 | 11 | 11 |
| 2024-06-28 | 2024-07-01 | 279 | 279 | 212 | 88 | 8 | 8 |
| 2024-09-30 | 2024-10-01 | 274 | 274 | 215 | 82 | 7 | 7 |
