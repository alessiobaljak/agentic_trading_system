# Prova 198 (FE) — il funding estremo come evento: risultati

### Riepilogo
Cancello 0 superato (eventi non E4: A 612, B 131, minimo 60). **Non promettente**: in tutte e due le varianti la media a evento è negativa dopo i costi
(A -2,31%, B -4,77%), p 0,89 e 0,98. Le monete con funding estremo continuano a salire, non a scendere: la gamba short perde sul prezzo.
Il controllo con giorni a caso della stessa moneta dà +0,14% (A) e -0,24% (B): l'evento è peggio del caso (tutte le 500 estrazioni sopra). Correlazione con G1 sotto 0,3 (-0,13), ma le altre condizioni falliscono.
Periodo: dal 1° gennaio 2020 al 31 dicembre 2024; niente dopo.

### La prova come è scritta e scala di tempo
Regole in `research/programma7/CENTONOVANTOTTESIMA.md` (commit 69d453c): evento = secondo regolamento di fila con funding equivalente a 8 ore >= S (A 0,15%, B 0,30%),
uno per moneta ogni 14 giorni, fuori Bitcoin ed Ether, perpetuo da 30 giorni; short la moneta e long il Bitcoin dall'apertura del giorno dopo; uscita a +30% (massimo orario) o a 7 giorni.
Scala di tempo: eventi, tenuta massima 7 giorni (uscita media dopo 143 ore in A, 133 in B), serie settimanale per correlazioni e Sharpe.

### Implementazione
`research/programma7/centonovantottesima.py` (non committato; commit di partenza 453a971). Pannello e ore con `vault.pannello_sviluppo` e `vault.ore_sviluppo`; i file mensili del funding dal 2025 non si aprono.
Risultati in `research/programma7/risultati_centonovantottesima/` (eventi_A.csv, eventi_B.csv, settimane_A.csv.gz, settimane_B.csv.gz con colonna `netto`, esame.json, VERIFICA.md).
Le settimane sono solo gli eventi non E4, 5% del conto per gamba, nella settimana dell'ingresso.

### Varianti provate
2 (A e B), registro `research/trials/centonovantottesima.csv`: 4 righe, perché dopo la prima esecuzione ho corretto solo il contatore delle operazioni con ripiego giornaliero e rieseguito; i numeri principali sono identici.

### Risultati (eventi non E4; sviluppo 2020-2024)
| | A (0,15%) | B (0,30%) |
|---|---|---|
| Eventi (settimane) | 612 (48) | 131 (16) |
| Per anno (eventi, media) | 2020: 58, +2,96%; 2021: 448, -2,96%; 2022: 0; 2023: 4, -2,89%; 2024: 102, -2,42% | 2020: 1; 2021: 122, -5,26%; 2022: 0; 2023: 1; 2024: 7, +1,70% |
| Media a evento | -2,31% (intervallo 95%: -5,53%; +1,55%) | -4,77% (-9,56%; -0,45%) |
| Vinte | 49,5% (mediana -0,24%) | 39,7% (mediana -4,13%) |
| Prezzo / funding / costo medio | -2,79% / +0,75% / 0,26% | -5,27% / +0,76% / 0,26% |
| Uscite a +30% | 190 su 612 | 54 su 131 |
| p (bootstrap sulle settimane) | 0,887 | 0,983 |
| Prima metà / seconda metà | -1,55% / -3,06% | -11,42% / +1,77% |
| Senza i 5 migliori | -2,65% | -6,35% |
| Peggiore / migliore evento | -44,2% / +46,4% | -47,2% / +38,2% |
| Eventi l'anno; guadagno l'anno su 1.000 USDT (5% a gamba) | 122; -141 USDT | 26; -62 USDT |
| Serie settimanale: Sharpe su 52, discesa | -0,53; -65,6% | -0,87; -29,7% |
| Correlazione con G1 (208 settimane) / con E4 | -0,13 / 0,00 | -0,14 / 0,02 |
| Controllo giorni a caso (media, 5%-95%) | +0,14% (-0,62%; +0,96%) | -0,24% (-2,07%; +1,52%) |
Eventi anche E4: 1 in A (media -29,4%), 0 in B. Eventi E4 del periodo di sviluppo (prova 26 sul pannello): 41.
Condizioni «promettente»: p 0,01 no, due metà no (A) / no (B), senza i 5 migliori no, intervallo no, peso massimo non applicabile (totale negativo), correlazione G1 sì, almeno 60 eventi sì.

### Variante migliore e sensibilità
Nessuna passa; la meno negativa è A, ma la differenza con B è nella soglia: più il funding è estremo, peggiore il risultato (-2,3% contro -4,8%), il contrario dell'ipotesi.

### Anomalie
* Nessun evento nel 2022 (solo 5 regolamenti in tutto sopra 0,15% in tutto l'anno) e solo 4-5 nel 2023: quasi tutto sta nel 2021 (73%) e 2024. Il «per anno» non ha quindi 3 anni con almeno 5 eventi; 2021 pesa quasi tutto.
* Premessa delle regole contraddetta dai dati: nei 41 eventi E4 il funding a 8 ore vicino al cambio è mediano 0,01% (mai estremo): il passaggio all'intervallo corto non segue il funding estremo. Solo 1 evento FE coincide con E4.
* Gli eventi si raggruppano nelle stesse settimane (A: 612 eventi in 48 settimane, soprattutto febbraio-maggio 2021): la media a evento conta meno di quella per settimana.
* Il funding preso dai regolamenti veri differisce da quello del pannello giornaliero in media di 0,08 punti (massimo 0,31) sulle operazioni a 7 giorni; non cambia il segno.
* Ripiego sul massimo giornaliero per le ore mancanti: 35 operazioni in A, 5 in B.
* La discesa -65,6% della serie A è con 122 eventi l'anno al 5% a gamba, molto sovrapposti: non è una cifra da conto reale.

### Varianti non previste che proporrei (non eseguite)
Il lato long con funding molto negativo (E3 è già fallita nella prova 26); e il segno opposto qui (long la moneta con funding estremo, cioè il momento): il risultato (-2,8% di prezzo a evento sullo short) suggerisce che il momento continui, ma è una prova nuova da scrivere prima, da non ricavare da questi numeri.

### Domande aperte
1. Il numero di prove a eventi per dividere la soglia 0,01 non è scritto: non cambia l'esito (p 0,89 e 0,98).
2. L'«anche E4» e la regola dei 14 giorni sono letture mie (VERIFICA.md): non cambiano i numeri (letture alternative: A 612-620, B 131-132 eventi).
3. Il dimensionamento al 5% per gamba è quello della stima delle regole; non è una regola di esame.
