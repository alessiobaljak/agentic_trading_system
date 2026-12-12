# Prova 17: prima della riunione della Fed, risultati (periodo di sviluppo 2016-2024)

### Riepilogo
Nessuna variante passa l'esame scritto prima. Migliore: variante 3 (QQQ), t sulle riunioni 2,84 senza leva e 2,78 con peso 2, ma anni negativi 2016 e 2021 e Sharpe sotto quello del QQQ tenuto. Il t più alto resta sotto 3: vale la frase delle regole «effetto non provabile con 71 eventi» solo per il t; gli anni negativi bocciano comunque. Non giudico la credibilità.

### La prova come è scritta e scala di tempo
Regole: `REGOLE.md` (congelate), verifica: `VERIFICA.md`. Lungo SPY (QQQ nella 3) nella finestra di 24 ore prima dell'annuncio delle 14:00; fuori, contanti. Costi 0,02% per lato, finanziamento 5% l'anno sulla leva. Scala: finestra di 24 ore su barre al minuto (8 volte l'anno).

### Implementazione
`prova.py` (commit di partenza 3ff3e06, il file è nuovo e non ancora committato), `date_fomc.csv`, serie e finestre in `risultati/`. Esame: `prova_001/esame.py` importato, non modificato.

### Varianti provate (6 righe, 3 varianti x 2 pesi)
v1 SPY 14:00; v2 SPY 15:59; v3 QQQ 14:00; ciascuna con peso 2 (con leva e finanziamento) e peso 1. Registro: `varianti.csv`. Nessuna fallita.

### Risultati (71 riunioni programmate; media netta per riunione, quota positive, t sulle riunioni, Sharpe su 252 giorni, probabilità, rendimento annuo composto, discesa più grande)
| variante | media | positive | t riunioni | Sharpe | probabilità | annuo | discesa | anni negativi |
|---|---|---|---|---|---|---|---|---|
| v1 peso 2 | 0,41% | 58% | 2,58 | 0,83 | 1,00 | 3,2% | -5,9% | 2019, 2021 |
| v1 peso 1 | 0,21% | 59% | 2,66 | 0,85 | 1,00 | 1,7% | -3,0% | 2019, 2021 |
| v2 peso 2 | 0,36% | 54% | 2,25 | 0,73 | 1,00 | 2,8% | -5,8% | 2016, 2017, 2019, 2021 |
| v2 peso 1 | 0,19% | 55% | 2,34 | 0,76 | 1,00 | 1,5% | -2,9% | 2016, 2017, 2019, 2021 |
| v3 peso 2 | 0,65% | 63% | 2,78 | 0,89 | 1,00 | 5,1% | -7,5% | 2016, 2021 |
| v3 peso 1 | 0,33% | 63% | 2,84 | 0,90 | 1,00 | 2,6% | -3,8% | 2016, 2021 |

Costo medio per riunione: 0,08% (peso 2) più finanziamento circa 0,01-0,03%; 0,04% (peso 1). Sharpe dello SPY tenuto 0,86 e del QQQ tenuto 0,92 sugli stessi giorni: nessuna variante lo supera. Peggiore riunione in tutte: 27 gennaio 2021 (-3,8% peso 2 su SPY). Altri peggiori: 1 maggio 2024, 31 gennaio 2024, 17 marzo 2021.
Media per riunione per anno (v1 peso 2): 2016 0,12%, 2017 0,03%, 2018 0,54%, 2019 -0,19%, 2020 0,96%, 2021 -0,39%, 2022 1,79%, 2023 0,38%, 2024 0,53%.
2020-2024 a parte (v1 peso 2): 0,65% per riunione, t 2,42. Rendimento lordo medio SPY per finestra (peso 1) 0,25% (v1) contro 0,06% per giorno fuori finestra (v1); dati completi in `risultati/risultati.json`.
Il t robusto sulla serie giornaliera (esame «in vigore») è praticamente uguale al t sulle riunioni (2,55 per la v1 peso 2).

### Variante migliore e sensibilità
v3 (QQQ) è la migliore per t e Sharpe; v1 e v3 si assomigliano (stessa finestra), v2 (entrata alle 15:59, perde le 2 ore pomeridiane) è peggiore: l'effetto sta nel pomeriggio prima. Il segno resta positivo in tutte e sei, ma i t restano fra 2,25 e 2,84.

### Anomalie e possibili errori
- Le riunioni sono 71, non 72 (VERIFICA punto 1). Nessuna barra mancante. Controllo del volume delle 14:00 (almeno il doppio della mediana) fallito in 5 date SPY (2017-05-03, 2017-06-14, 2018-01-31, 2020-11-05, 2021-01-27) e 8 su QQQ: tenute, come da regole.
- Nessun errore del motore o dei dati visto.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
1. Le regole dicono 72 riunioni, l'elenco ne ha 71 (marzo 2020): confermare 71.
2. Il tasso del 5% sul denaro preso a prestito è ancora un'ipotesi da ricontrollare con Alpaca.
3. Il periodo chiuso non si apre: nessuna variante ha passato.
