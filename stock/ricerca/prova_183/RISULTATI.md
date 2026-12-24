# Prova 183: presa di profitto di notte con ordine limite (176 V2)
**Dopo la revisione (`stock/revisioni/2026-12-24-prova-183.md`): FAIL, il 2025-2026 non si apre.** 1.237 uscite su 11.475 erano accreditate su scambi fuori borsa (codice `D`, registrati alle 8:00 con prezzi vecchi): con i soli scambi di borsa 22,0% l'anno contro 30,4% senza presa, giorni buoni 62,5 contro 58,0, discesa −7,1% contro −8,6%. I numeri qui sotto sono quelli di prima.

## Esito 2018-2024, scritto il 24/12/2026 (calcolo delle 20:55:45 UTC), prima di qualunque apertura: PASSA tutte le voci
**Il 2025-2026 non è stato scaricato né aperto**: manca la registrazione dell'apertura (sotto). La soglia 3% era stata scelta dopo aver visto la 182: il 2018-2024 non conferma niente da solo.

| versione, 2018-2024 | guadagno annuo % | discesa % | notte peggiore % | giorni buoni % | mesi buoni % | uscite |
|---|---|---|---|---|---|---|
| senza presa | 30,4 | -8,6 | -4,9 | 58,0 | 78,6 | - |
| **presa 3% (fissata)** | **31,6** | **-6,3** | **-5,2** | **65,7** | **90,5** | 11.473 |
| presa 2% | 29,2 | -5,4 | -5,4 | 67,4 | 89,3 | 19.145 |
| presa 4% | 31,7 | -6,5 | -5,2 | 64,7 | 88,1 | 7.308 |
| SPY tenuto | 13,6 | -33,8 | -10,8 | 54,9 | 64,3 | - |
| 2025-2026, con e senza presa | non aperto | | | | | |

| anno | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| guadagno % presa 3% (senza) | 8,3 (0,6) | 13,2 (10,3) | 51,4 (98,5) | 53,2 (56,3) | 39,6 (19,8) | 25,9 (22,4) | 36,4 (26,5) |
| discesa % presa 3% (senza) | -2,2 (-3,4) | -2,5 (-2,3) | -5,2 (-4,9) | -4,0 (-5,6) | -6,3 (-8,6) | -2,1 (-3,3) | -3,3 (-4,1) |
| giorni buoni % presa 3% (senza) | 62,2 (52,6) | 65,5 (57,9) | 73,5 (67,2) | 68,3 (63,5) | 61,4 (52,2) | 62,4 (53,2) | 66,7 (59,1) |

**Lettura voce per voce (3%)**: giorni buoni +7,7 punti, serve +2: sì; sopra 60: sì (65,7); mesi buoni non più bassi: sì; discesa non peggiore: sì; guadagno non più basso di oltre 1 punto: sì (+1,2); 2% e 4% con giorni buoni più alti: sì; 2% e 4% con guadagno non più basso di oltre 3 punti: sì (-1,2 e +1,3).
La notte peggiore invece **peggiora** (-5,2 contro -4,9; non è una voce). Nel 2020 la presa rende quasi la metà (51,4 contro 98,5).

**Uscite**: 11.473 (13,0% delle posizioni, 6,5 per notte; 7.927 sui comprati). Uscita a +3,00%; aspettando l'apertura +2,98%: rinunciato -0,02 punti per uscita (cioè niente; circa -72 dollari l'anno). Meglio uscire nel 59% dei casi.

**Controllo a caso** (200 volte, al prezzo di chiusura della barra): **la presa vera sta sotto il 95% dei casi sul guadagno** (31,6 contro mediana 33,2, dal 5% al 95%: 31,6 / 34,7; solo il 4,5% dei casi fa peggio). Per la regola scritta, il vantaggio è solo «meno rischio»: discesa -6,3 contro -7,4 mediana del caso, giorni buoni 65,7 contro 61,8, mesi 90,5 contro 85,7; notte peggiore -5,2 contro -3,0. In 3 occasioni su tutti i giri non c'era una posizione da scegliere.

## Apertura del 2025-2026: ferma, serve la sessione principale
`vault.segna_apertura(183, ...)` chiede il PASS del revisore (non esiste) oppure le parole del proprietario (`decisione`). Le regole della prova citano il suo via libera del 24/12, ma quelle parole non le ho ricevute, e `aperture.json` è fuori dalle mie cartelle: non l'ho registrata.
Se la sessione principale la registra, si lancia una volta `python3 -m stock.ricerca.prova_183.prova chiuso` (scarica e calcola; codice scritto prima dell'apertura, mai eseguito oltre il blocco iniziale: può avere errori di programma).

**Limiti**: eseguito basta una barra con almeno 100 azioni oltre il limite di 0,05%, senza sapere il posto in coda; escluse dalla presa 428 posizioni (stacchi, prezzo lontano). `giorni` vuoto del 31/12/2024 messo a 1 solo qui.
**Versioni**: 3 nuove, 9 con le sei della 182; registro `risultati/varianti.csv`. Letture scelte: `AMBIGUITA.md`. Seme 183. Niente commit.
