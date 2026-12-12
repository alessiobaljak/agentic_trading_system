# Prova 191 — la stagionalità oraria di Bitcoin ed Ether: risultati

### Riepilogo
Né A (Bitcoin) né B (Ether) è promettente. Il lordo c'è (A +0,064% al giorno, B +0,076%), ma le spese di due ordini (circa 0,06% a giro) lo mangiano quasi tutto: netto A +0,004% al giorno, B +0,014%.
Il 2022 è negativo per entrambe; B è negativo anche nel 2023. t robusto 0,16 (A) e 0,47 (B), probabilità che non sia fortuna 0,00. Con un'ora di ritardo nell'entrata il netto totale va a -38% (A) e -45% (B).

### La prova come è scritta (citata) e scala di tempo
Regole `research/programma7/CENTONOVANTUNESIMA.md` (commit 0b19e49): «long al 100% del conto del perpetuo dall'apertura della candela delle 21:00 UTC all'apertura di quella delle 23:00; niente altro, mai short»; funding zero (nessun regolamento fra le 21 e le 23);
costi «ordini limite in entrata e in uscita come la 56 (0,02% ciascuno) con ritorno a mercato (0,05%) se non eseguito entro la candela; scarto 0,01% su BTC e ETH». Varianti: A Bitcoin, B Ether. Sviluppo 2021-2024, nessun dato dopo il 31 dicembre 2024.
Scala di tempo: giornaliera; serie sommata per settimana lunedì-domenica per l'esame.

### Implementazione (file, commit)
`research/programma7/centonovantunesima.py` (comandi `cancello`, `prova`); dati solo da `vault.ore_sviluppo`. Commit di partenza 0b19e49 (nessun commit nuovo: non committato, come richiesto). Seme 191 (la prova non è casuale).
Uscite: `risultati_centonovantunesima/` (`VERIFICA.md`, `cancello0.json`, `esame.json`, `risultati.json`, `settimane_A.csv.gz`, `settimane_B.csv.gz` colonna `netto`, indice = lunedì in giorni; `giorni_A/B.csv.gz`).
Cancello 0: 1.456 giorni (208 settimane intere, 4 gennaio 2021 - 29 dicembre 2024), nessun giorno saltato, nessun regolamento nell'intervallo; limite eseguito in entrata 98,4% (A) e 98,7% (B), in uscita 98,5% e 98,1%.

### Varianti provate
2 (A, B), più il controllo con ritardo di un'ora calcolato dentro ciascuna (non è una variante dell'esame). Registro: `research/trials/centonovantunesima.csv` (2 righe).

### Risultati
| | giorni | lordo/giorno | netto/giorno | spesa a giro | composto totale | composto l'anno | Sharpe 365 | discesa max |
|---|---|---|---|---|---|---|---|---|
| A BTC | 1.456 | +0,064% | +0,004% | 0,061% | -1,1% | -0,3% | 0,07 | -37,0% |
| B ETH | 1.456 | +0,076% | +0,014% | 0,062% | +11,4% | +2,7% | 0,23 | -51,6% |

Per anno (composto netto; somma lordo / somma spese in punti di conto):
* A: 2021 +17,9% (0,424 / 0,233), 2022 -29,2% (-0,130 / 0,197), 2023 +2,1% (0,231 / 0,202), 2024 +16,0% (0,410 / 0,251).
* B: 2021 +43,9% (0,636 / 0,228), 2022 -42,7% (-0,293 / 0,230), 2023 -3,1% (0,209 / 0,230), 2024 +39,2% (0,554 / 0,207).
Spesa media a giro per anno: A 0,064 / 0,054 / 0,055 / 0,069%; B 0,063 / 0,063 / 0,063 / 0,057%.
Solo 2023-2024 (729 giorni; riportato come chiesto): A composto +18,4%, Sharpe 0,69, t semplice 0,97; B +34,9%, Sharpe 1,02, t semplice 1,44. Senza 2021-2022 il lordo resta positivo ma il t non arriva a 2.
Con ritardo di un'ora nell'entrata (22:00-23:00): A lordo +0,030%, netto -0,030% al giorno, composto -37,6%; B lordo +0,030%, netto -0,040%, composto -44,7%. Il vantaggio sta quasi tutto nella prima ora (21-22).
Beta giornaliero verso Bitcoin: A 0,08 (correlazione 0,27), B 0,09 (0,25): bassa, perché si sta dentro solo 2 ore. Correlazione settimanale con F5: A -0,03, B +0,02; con G1: A +0,04, B +0,05.
Esame in vigore (`asticella.esame`, famiglie nuove: A e B stanno nello stesso gruppo): A «NON PROMETTENTE: netto non positivo; anni non positivi 2022; t robusto 0,16; probabilità 0,00»; B «NON PROMETTENTE: anni non positivi 2022 e 2023; t robusto 0,47; probabilità 0,00». Settimane efficaci A 188, B 160.
Con la regola di prima del 27 novembre: stesso esito per entrambe.

### Variante migliore e sensibilità alle vicine
B è la migliore per numeri (netto +0,014%/giorno, +2,7% l'anno), ma non supera nessuna soglia. Non ci sono varianti vicine previste (nessuna altra ora o coppia di ore, per regola). Il ritardo di un'ora la peggiora molto (da +11% a -45%).

### Anomalie e possibili errori di motore o dati
Nessuna sui dati. Nota di costruzione: in 22 giorni (A) e 27 (B) l'uscita ricade sul mercato dell'ora 23:00-24:00, cioè chiude alle 00:00, sull'istante del regolamento; il funding resta zero come scritto (effetto al massimo di un regolamento su circa il 2% dei giorni).
Il lordo del 2021-2022 coincide in parte con il campione dello studio (fino a febbraio 2022): il 2022 intero è negativo comunque.

### Varianti non previste che proporrei (non eseguite)
Nessuna. (Solo come osservazione: il lordo vive quasi tutto nell'ora 21-22; non lo provo perché le regole vietano altre finestre.)

### Domande aperte
1. «Promettente» richiede anche netto 2023-2024 positivo e ritardo non annullante: lette come composto totale positivo; ininfluente qui perché l'esame in vigore già boccia.
2. Il 1-3 gennaio 2021 e il 30-31 dicembre 2024 non entrano (settimane intere); va bene?
3. L'uscita di ripiego alle 00:00 senza funding: accettata come scritto.

### Letture delle regole scelte
Elencate in `risultati_centonovantunesima/VERIFICA.md` (punti 1-7): settimane intere; modello del limite della 56 per entrata e uscita; lordo da aperture nominali; ritardo = solo entrata alle 22:00; «netto positivo 2023-2024» = composto positivo; Sharpe e composto dalla serie giornaliera; mazzo tagliato come nella 189.
