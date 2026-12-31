# Prova 266: risultati (2016-2024)

## Riepilogo
**Non promettente. Esame intero: no.** La versione fissata (A) rende 137,2% contro il 235,3% dello SPY, con discesa peggiore -33,9% contro -33,7%.
Nessuna delle quattro condizioni è soddisfatta. Il periodo 2025-2026 non è stato guardato e non va aperto.

## La prova come è scritta, e scala di tempo
Regole: `REGOLE.md`. «Meno Borsa quando i settori si muovono tutti insieme, di più quando si slegano». Scala giornaliera: S noto alla chiusura di t, si opera
all'apertura di t+1, solo quando lo stato cambia. A: S < -1 50% SPY + 50% SSO; in mezzo 100% SPY; S > +1 contanti. B e C come da tabella delle regole. Conto 10.000 $.

## Implementazione
`scarica.py`, `controllo_dati.py`, `controllo_dati2.py`, `segnale.py`, `prova.py`, `verifica.py`; letture in `AMBIGUITA.md`; dati in `stock/ricerca/dati/p266/` (circa 13 MB).
Commit non letto (l'incarico vieta la storia di git e i salvataggi); in `varianti.csv` c'è l'impronta del codice. Seme 266.

## Primo passo (prima di ogni rendimento)
* Tutti i 30 fondi hanno la storia intera dal 4/1/2010, senza buchi: nessuno escluso; 6 autovalori. Primo AR 27/12/2011, primo S 27/12/2012.
* 2.264 giorni nel 2016-2024, 18 cambi di stato.

| Stato | Giorni | Ingressi |
|---|---|---|
| S < -1 | 1.140 (50,4%) | 4 |
| in mezzo | 621 (27,4%) | 9 |
| S > +1 | 503 (22,2%) | 5 |

Per anno: `stati_per_anno.csv`.

## Varianti provate
Tre (A, B, C), tutte registrate in `varianti.csv`. I 1.000 giri rimescolati sono un controllo, non versioni (`risultati/rimescolato.csv`).

## Risultati
| | SPY | A (fissata) | B | C |
|---|---|---|---|---|
| Rendimento totale | 235,3% | 137,2% | 94,1% | 202,5% |
| Annuo composto | 14,4% | 10,1% | 7,7% | 13,1% |
| Conto finale da 10.000 $ | 33.525 | 23.725 | 19.409 | 30.245 |
| Discesa peggiore | -33,7% | -33,9% | -23,0% | -33,9% |
| Sharpe oltre i contanti (252 giorni) | 0,73 | 0,51 | 0,54 | 0,64 |
| Spese totali | 0 | 67 $ | 25 $ | 57 $ |
| Volte il conto scambiato all'anno | 0 | 2,0 | 1,0 | 1,4 |

Rendimento per anno (%):

| Anno | SPY | A | B | C |
|---|---|---|---|---|
| 2016 | 12,0 | 11,4 | 5,5 | 11,3 |
| 2017 | 21,7 | 33,0 | 21,7 | 33,0 |
| 2018 | -4,6 | -6,7 | -2,0 | -6,7 |
| 2019 | 31,2 | 1,4 | 1,7 | 15,7 |
| 2020 | 18,3 | -4,3 | -1,7 | 6,9 |
| 2021 | 28,7 | 42,8 | 27,0 | 42,8 |
| 2022 | -18,2 | -27,8 | -17,3 | -27,8 |
| 2023 | 26,2 | 27,9 | 17,7 | 27,9 |
| 2024 | 24,9 | 34,3 | 24,9 | 34,3 |

## La lettura scritta prima (versione A)
| # | Condizione | Numero | Esito |
|---|---|---|---|
| 1 | Rende più dello SPY con discesa non superiore | 137,2% contro 235,3%; -33,9% contro -33,7% | no |
| 2a | Probabilità di battere lo SPY almeno 0,80 | 0,226 (con i giorni veri 0,256) | no |
| 2b | Probabilità sulla serie differenza con lo sconto per 3 versioni, almeno 0,80 | 0,066 (Sharpe della differenza -0,31) | no |
| 3 | Segnale rimescolato: il criterio 1 passa al massimo in 50 giri su 1.000 | 56 | no |
| 4 | Esame intero | t robusto 1,77 (sotto 3); 4 anni in perdita (2018, 2019, 2020, 2022) | no |

Esame intero, tre versioni:

| | t robusto | t con i giorni veri | t a 65 ritardi | probabilità con sconto | giorni efficaci / veri | anni in perdita oltre i contanti | esito |
|---|---|---|---|---|---|---|---|
| A | 1,77 | 1,54 | 1,85 | 0,911 | 2.980 / 2.264 | 2018, 2019, 2020, 2022 | esame intero: no |
| B | 1,87 | 1,62 | | 0,923 | 3.004 / 2.264 | 2018, 2019, 2020, 2022 | esame intero: no |
| C | 2,18 | 1,93 | | 0,958 | 2.899 / 2.264 | 2018, 2022 | esame intero: no |

* La «probabilità con sconto» sopra 0,80 dice solo che il guadagno oltre i contanti non sembra fortuna, non che batta lo SPY. Con i giorni veri non cambia (il codice dello sconto li limita già).
* Contando gli anni col guadagno composto oltre gli interessi, gli anni in perdita sono gli stessi.
* Rimescolato: 382 giri su 1.000 rendono più dello SPY, 105 hanno discesa non superiore; 846 rendono almeno quanto A; rendimento mediano 209,7%. Il segnale vero fa peggio della maggior parte delle date a caso.

## Variante migliore e sensibilità
C è la migliore per rendimento e Sharpe, ma resta sotto lo SPY (202,5% contro 235,3%, discesa -33,9%) e sotto l'esame. Si discosta da A solo nello stato S > +1 (metà SPY invece di contanti).
Nessuna sensibilità ai parametri del segnale: non era prevista e non è stata eseguita.

## Controlli, anomalie e limiti
* Nessun problema Bloccante o Alto.
* Ricalcolo indipendente: AR e S uguali (scarti sotto 1e-11); conto senza spese A 138,4%, B 94,5%, C 203,6%, coerenti con quelli con spese.
* Yahoo: tutte le serie senza buchi; i salti oltre il 25% (XOP, OIH, XES) sono del 9/3/2020, crollo del petrolio. In alcuni giorni l'apertura di SPY o SSO è ferma alla chiusura prima (11 giorni con scarto oltre l'1% fra SSO e il doppio di SPY); nessuno dei 18 cambi cade in questi giorni con scarto oltre l'1%.
* L'esame conta più giorni efficaci di quelli veri (2.980 contro 2.264 per A): difetto del codice comune, non cambia l'esito.
* Non verificato: il testo dello studio (SSRN ha risposto 403), il commit delle regole (controllato solo che il file non abbia modifiche in sospeso), le aperture di Yahoo contro una seconda fonte.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Elenco completo in `AMBIGUITA.md` (rendimenti semplici; pesi esponenziali; conto già in corso al 4/1/2016; scambi solo al cambio di stato; contanti sul saldo della notte; SPY senza spese; rimescolamento della serie di S del periodo fra 252 e lunghezza meno 252; spese).
