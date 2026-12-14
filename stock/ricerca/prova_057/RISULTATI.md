# Prova 57: il contrario delle ultime 24 ore di Bitcoin prima della riapertura della borsa (14 dicembre 2026)

### Riepilogo
**Esito secondo l'esame scritto prima: NON promettente. Nessuna delle 4 varianti passa** (2016-2024, costi 0,01% per lato più tassa SEC).
Migliore: **variante 4 (QQQ, tutte le riaperture)**: Sharpe netto 0,70 (lordo 0,86), t robusto 2,05, probabilità con sconto N=12 0,29, probabilità di battere lo SPY 0,33 (SPY: Sharpe 0,84),
anni negativi 2017 e 2022, discesa -24%. Il lordo di V1 (0,73) è lo specchio esatto di V8 della prova 54 (-0,73), come atteso: il segno è stabile ma il margine per evento
(0,057% netto, errore standard 0,036%) è troppo piccolo per reggere i costi e l'esame. Direzione scelta dopo aver visto il risultato della 54: il t di V1 e V3 non è indipendente da -3,06.

### La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `stock/ricerca/prova_057/REGOLE.md` (commit 98897e3 dato dal brief; il log di git è bloccato dal controllo dell'area, non l'ho verificato). «Ordine all'asta d'apertura di M (`Open`), uscita
all'asta di chiusura di M (`Close`). Posizione `p = −1` se `RD > 0`, `+1` se `RD < 0`, `0` se `RD = 0`.» 4 varianti: 1 SPY lunedì; 2 SPY giorni dopo festa in settimana; 3 SPY tutte le riaperture; 4 QQQ tutte.
Esame: Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto N = 12, ogni anno solare positivo, batte lo SPY. Scala di tempo: eventi (491 riaperture in 9 anni: 421 lunedì + 70 dopo festa), ordini
all'apertura, conto sui giorni di borsa (252). Nessun seme. Letture e ora del prezzo del Bitcoin: `VERIFICA.md` (scritta prima di ogni rendimento).

### Implementazione (file, commit)
`prova.py`, `test_prova057_tempi.py` (6 test, passano), `VERIFICA.md`, `risultati/` (`varianti.csv`, `varianti.json`, `riaperture.csv`, `rendimenti_giornalieri.csv`). Riuso senza modifiche di `prova_054/prova.py`,
`prova_054/scarica.py`, `dati/p54_btc_usd.csv`, `prova_001/esame.py`, `prova_018/conto.py`. Commit: non committato (come da brief).

### Varianti provate (numero totale, elenco, percorso del registro)
4 (tutte e sole le previste, 4 righe, nessuna fallita): V1_SPY_solo_lunedi, V2_SPY_solo_dopo_feste_in_settimana, V3_SPY_tutte_le_riaperture, V4_QQQ_tutte_le_riaperture.
Registro: `/home/user/agentic_trading_system/stock/ricerca/prova_057/risultati/varianti.csv` (la colonna `prob_sconto8`, ereditata dalla 54, contiene qui la probabilità con N=12: scritto nelle note).

### Risultati (2016-2024; SPY tenuto: Sharpe 0,84, +14,4% l'anno composto)
| Variante | Ordini | Rend. annuo composto | Discesa max | Sharpe netto (lordo) | t robusto | Prob. con sconto N=12 | Prob. battere SPY | Anni non positivi | Beta | Costo per ordine |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 SPY lunedì | 421 | +2,6% | -15,5% | 0,53 (0,73) | 1,72 | 0,12 | 0,15 | 2016, 2022 | 0,02 | 0,022% |
| 2 SPY dopo feste | 70 | +0,7% | -4,2% | 0,34 (0,42) | 1,13 | 0,02 | 0,03 | 2017, 2019, 2022 | 0,00 | 0,022% |
| 3 SPY tutte | 491 | +3,3% | -17,4% | 0,62 (0,84) | 2,00 | 0,20 | 0,23 | 2017, 2022 | 0,03 | 0,022% |
| 4 QQQ tutte | 491 | +5,1% | -23,9% | 0,70 (0,86) | 2,05 | 0,29 | 0,33 | 2017, 2022 | 0,02 | 0,022% |

Lo Sharpe è calcolato sui giorni di borsa (252 l'anno), come in tutte le prove delle azioni. Probabilità senza sconto: 0,96 / 0,90 / 0,98 / 0,98; con lo sconto N=12 (12 serie in V, soglia di Sharpe 0,885) scende sotto 0,30.
Controllo con 65 ritardi: t 1,58 / 1,13 / 1,76 / 1,81 (stessa conclusione). Sharpe lordo 2016-2019 contro 2020-2024: V1 0,68 / 0,78; V2 0,58 / 0,24; V3 0,88 / 0,82; V4 1,26 / 0,61. Netto: V1 0,44 / 0,59; V3 0,65 / 0,61; V4 1,08 / 0,46.
Correlazione con la V8 della 54 (netto): V1 -1,00; V3 -0,92; V4 -0,80; V2 0,00 (la V8 opera solo di lunedì). Con la prova 1 e la 36: sotto 0,10 in valore assoluto. Rendimento medio netto per evento della V2: +0,096% con errore
standard 0,093% (70 eventi): indistinguibile da zero (V1: 0,057% ± 0,036%; V3: 0,063% ± 0,033%; V4: 0,096% ± 0,045%). Casi con RD esattamente 0: nessuno.

### Variante migliore e sua sensibilità alle varianti vicine
V4 (QQQ) è la migliore per Sharpe netto (0,70) ma resta sotto lo SPY tenuto (0,84) e sotto ogni soglia (il QQQ tenuto fa 0,91). Vicine: lo SPY con tutte le riaperture (V3) fa 0,62; solo lunedì (V1) 0,53;
solo feste (V2) 0,34: il segno è lo stesso in tutte, la forza scende con meno eventi e con uno strumento meno legato al Bitcoin. Il vantaggio di V4 sta nel 2016-2019 (Sharpe 1,08 contro 0,46 dal 2020), e il 2022 è
negativo in tutte (rendimento annuo semplice -6% V1, -10% V3, -15% V4). Nessuna variante è vicina alla soglia (t massimo 2,05 contro 3, probabilità massima 0,29 contro 0,80).

### Anomalie e possibili errori di motore o dati
Nessun errore trovato. Controlli: le 8 varianti della 54 ricalcolate col suo codice danno V8 Sharpe -0,94, t -3,06, come registrato dalla 54; V1 lordo = -V8 lordo (test); 2.264 giorni SPY; 491 riaperture
(421 lunedì, 70 no) contro «circa 80» scritto nelle regole (stima, non regola). Il venerdì dopo il Ringraziamento (chiusura 13:00) e il giovedì 6/12/2018 (lutto nazionale) sono nella variante 2 per la regola del
calendario. Commit delle regole non verificato da me (log di git bloccato). Il controllo a mano dei lunedì e dei venerdì festa è nel test `test_calendario_riaperture_reale` (date scelte da me, non un elenco esterno).

### Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: il lordo è stabile ma troppo piccolo per i costi; soglie, tenute più lunghe e versioni «comprato o fuori» sono escluse dalle regole. Una prova vera del segno richiederebbe il periodo chiuso, che non si apre per una prova che non ha passato l'esame.

### Domande aperte
1. La probabilità di battere lo SPY per V4 si confronta con lo SPY (regola scritta), non con il QQQ tenuto (Sharpe 0,91): confrontata col QQQ sarebbe ancora più bassa. Va bene la lettura come scritta?
2. «Circa 80 eventi» contro 70 trovati: vanno inclusi i giorni dopo chiusure straordinarie (6/12/2018) e il venerdì dopo il Ringraziamento? Li ho inclusi (regola del calendario).

### Letture delle regole che ho dovuto scegliere
Elenco completo in `VERIFICA.md` (11 voci): calendario dallo SPY; V1 = riaperture di lunedì, V2 = non di lunedì; partenza comune 04/01/2016; prezzi aggiustati come la 54; V con 4+8 serie (8 ricalcolate col codice 54) e N=12;
batte lo SPY = probabilità ≥ 0,80 oppure Sharpe più alto (riportati entrambi); QQQ confrontato con lo SPY; correlazioni sulle serie nette giornaliere.
