# Prova 353: poche proposte cancellate per ogni scambio, risultati sul 2016-2024

## Riepilogo
**esame intero: no.** La versione fissata A perde il 9,8% l'anno, contro il 14,8% dello SPY degli stessi giorni (2/5/2016 - 31/12/2024), con una discesa del 62,7% contro il 33,7%. Anni in perdita oltre gli interessi: 8 su 9 (2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024); contati col guadagno composto sono 9 su 9 (si aggiunge il 2020). Il 2025 e il 2026 non sono stati toccati.

## La prova come è scritta
`REGOLE.md`; letture in `AMBIGUITA.md` (chiuse prima di ogni rendimento).

## Implementazione
* `stock/ricerca/prova_353/prova.py` (aste, versioni, giri rimescolati). Nessun salvataggio in git (non fatto da me).
* `stock/ricerca/dati/p353/tmp/scarica.py` (SEC, un trimestre alla volta, 37 file, compressi cancellati) e `universo.py` (idonei, legame, segnale). `prova.py` importa `universo.py` da lì: quella cartella non va cancellata.
* Dati in `stock/ricerca/dati/p353/` (87 MB): somme per trimestre, `universo.parquet`, `aste.parquet`, `serie.csv`, `risultati.json`, `rimescolato.json`, `conteggi.json`.

## Controlli prima dei rendimenti
* Idonei e trovati a ogni cambio: da 1.467 a 2.009. Sotto 1.000 solo i due cambi del 2015 (mancano i prezzi), su un massimo ammesso di 4.
* Per anno, media per trimestre:

| anno | con società | trovati in MIDAS | fuori | di cui trovati per volumi | saltati per quota di volume |
|---|---|---|---|---|---|
| 2016 | 2032 | 1501 | 530 | 31 | 6 |
| 2017 | 2121 | 1546 | 575 | 22 | 8 |
| 2018 | 2208 | 1616 | 592 | 19 | 9 |
| 2019 | 2149 | 1584 | 566 | 16 | 8 |
| 2020 | 2220 | 1656 | 564 | 24 | 6 |
| 2021 | 2655 | 1978 | 678 | 28 | 4 |
| 2022 | 2412 | 1814 | 598 | 11 | 2 |
| 2023 | 2260 | 1705 | 555 | 11 | 2 |
| 2024 | 2308 | 1741 | 568 | 10 | 2 |

* Date scritte dentro i file compressi (la più recente fra i tre mesi): da 21 a 50 giorni dopo la fine del trimestre. **In 8 dei 35 cambi eseguiti la data del file non è prima dell'entrata** (file del 20/5/2016 rifatto `-v2`, 3/8/2016, 5/8/2019, 17/11/2020, 3/8/2021, 2/5/2022 lo stesso giorno, 8/8/2023, 5/8/2024), più i 2 cambi del 2015 non eseguiti. Se la data del file è quella di uscita, in quei cambi il segnale è stato usato prima di essere pubblico.
* Dieci casi letti (2016, 2019, 2023): comprati NVR 24,7, TLN 10,4, SIRI 7,9, WH 11,8, VSTS 10,3; venduti HNI 48,6, UFS 53,5, EXEL 28,0, ASB 38,5, PFS 56,8 (cancellazioni per scambio). Sigle e quote di volume (36%-60%) tornano.

## Versioni provate
Tre, quelle scritte (A, B, C); registro `varianti.csv`.

## Risultati per versione

| | operazioni | l'anno | discesa | Sharpe | Sharpe oltre interessi | mesi in guadagno su 100 | spese | prestito |
|---|---|---|---|---|---|---|---|---|
| SPY stessi giorni | 1 | 14,8% | -33,7% | 0,86 | 0,75 | 72 | - | - |
| A (fissata) | 3151 | -9,8% | -62,7% | -0,61 | -0,74 | 45 | 132 $ | 1.235 $ |
| B | 3293 | -9,8% | -76,9% | -0,39 | -0,49 | 45 | 184 $ | 1.223 $ |
| C | 1833 | 10,1% | -31,6% | 0,69 | 0,56 | 62 | 110 $ | 0 |

Anni (guadagno composto del conto; fra parentesi oltre gli interessi, composto):

| anno | SPY | A | B | C |
|---|---|---|---|---|
| 2016 (da maggio) | 10,1 (9,9) | -8,4 (-8,6) | -1,3 (-1,6) | 12,7 (12,5) |
| 2017 | 21,7 (20,8) | -9,4 (-10,3) | -12,4 (-13,3) | 13,2 (12,3) |
| 2018 | -4,6 (-6,5) | -4,5 (-6,5) | -7,9 (-9,8) | -7,2 (-9,1) |
| 2019 | 31,2 (29,1) | 0,9 (-1,1) | 18,7 (16,6) | 27,9 (25,9) |
| 2020 | 18,3 (18,0) | -1,3 (-1,7) | 47,0 (46,7) | 25,5 (25,1) |
| 2021 | 28,7 (28,7) | -34,2 (-34,3) | -53,0 (-53,1) | 5,1 (5,0) |
| 2022 | -18,2 (-20,2) | -10,1 (-12,1) | -34,9 (-36,9) | -13,0 (-15,0) |
| 2023 | 26,2 (21,0) | -5,9 (-11,0) | 7,2 (2,1) | 16,6 (11,4) |
| 2024 | 24,9 (19,8) | -7,0 (-12,1) | -9,8 (-14,9) | 13,2 (8,1) |

## La lettura scritta prima, su A
| condizione | numero | passa |
|---|---|---|
| rende più dello SPY | -9,8% contro 14,8% | no |
| discesa non peggiore | -62,7% contro -33,7% | no |
| probabilità che lo Sharpe batta quello dello SPY (almeno 0,80) | 0,000 | no |
| probabilità della serie differenza, con lo sconto per 3 versioni | 0,0005 | no |
| netto positivo oltre gli interessi | negativo | no |
| anni in perdita | 8 (composto: 9) | no |
| t robusto (almeno 3) | -2,18 con giorni non sopra i veri (-2,21 dall'esame) | no |
| probabilità con lo sconto (almeno 0,80) | 0,00004 | no |
| segnale rimescolato: il criterio passa al massimo 5 volte su 100 | 0 su 200 | sì |

B: anni in perdita 6, t -1,21, differenza con lo SPY 0,0009. C: anni in perdita 2 (2018, 2022), t 1,64 (giorni veri), probabilità con lo sconto 0,47, di battere lo SPY 0,29, differenza 0,008.

Segnale rimescolato (chiusure delle barre, seme 353): mediana dei giri -2,4% l'anno, massimo 10,3%; la A vera (-9,8%) sta sotto il 99,5% dei giri.

## Sensibilità (solo informazione, nessuna cambia l'esito)
A, rendimento l'anno e anni in perdita: prestito zero -8,6% (7); prestito 15% -16,3% (9); senza i difficili da prestare oggi -8,0% (6); interessi su tutto il conto -8,9% (7); senza i 97 abbinamenti dubbi -9,9% (7); chiusure delle barre al posto delle aste -9,8% (8). B e C nel registro.

## Quanto è davvero il conto
Con quote intere e 10.000 $: A è comprata in media per il 71% e venduta per il 68% (B 79% e 57%, C 90%), non 90% e 90%. Ordini finiti a zero quote (A): 169; posizioni con la serie finita durante il trimestre: 109, di cui gran parte società comprate da altre (fra i comprati il 10% delle posizioni, fra i venduti il 4%). Vendite saltate per la regola SEC 201: 13. Chiusure forzate per margine: nessuna.

## Anomalie e possibili errori
1. **Oltre il 200%**: fra un riporto mensile e l'altro comprato più venduto arriva a 2,05 (A) e 2,27 (B) volte il conto. Il riporto mensile scritto non basta a tenere il limite della scheda del mercato.
2. **Legame per volumi**: la correlazione ordinaria sui volumi accetta titoli diversi quando c'è un giorno di volume enorme (97 abbinamenti su 674 con correlazione di graduatoria sotto 0,80; 54 posizioni su 1.400 in A). Toglierli non cambia l'esito.
3. **Alto, per chi riusasse questi dati: il segnale a volte non era ancora pubblico.** La regola «primo giorno del secondo mese» è in anticipo sulla data del file in 8 cambi su 35. Non cambia l'esito di questa prova (negativo), ma un esito positivo non sarebbe stato valido.
4. Nei file del 3° e 4° trimestre 2022 manca la nota sulle borse; Amex è fuori come negli altri.
5. Nelle prove accanto «senza difficili» e «senza abbinamenti dubbi» i titoli scelti in più non hanno il prezzo d'asta scaricato: usano la chiusura della barra con lo scarto.
6. La lettura del primo file delle regole è stata fermata una volta dal blocco delle prove indipendenti (un comando con più parti e percorsi corti); il file è stato poi aperto con lo strumento di lettura e percorso intero, il modo normale, e non è stato aperto nient'altro di altre prove.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
* La regola del riporto mensile va bene per il limite del 200%, o le prove a due gambe devono ridurre anche fra un mese e l'altro?

## Non verificato
La definizione dello studio (testo non letto); la data vera di pubblicazione di ogni file SEC; quali titoli erano davvero prestabili allora; l'universo senza le società estere e le sigle non trovate (circa un quarto degli idonei con società); nessuna revisione indipendente.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (18 punti).

## Fatti per la scheda
* Statistiche per titolo e borsa della SEC (MIDAS): la NYSE viene dai flussi diretti da maggio 2017, Amex mai fino al 2024; i file pesano 85-190 MB l'uno e non contengono molte società estere.
* In quelle statistiche NYSE più Amex fanno meno del 2% del volume per i titoli Nasdaq e più del 10% per i titoli quotati lì: serve a ricavare la borsa principale di allora.
* Confrontare i volumi giornalieri di due serie con la correlazione ordinaria non basta a riconoscere lo stesso titolo: un solo giorno enorme dà 0,95 fra società diverse.
