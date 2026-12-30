# Prova 257: controllo a mano di 10 casi contro il bilancio originale (30 dicembre 2026)

10 moduli col segnale presi a caso dal paniere scritto della V1 (seme 257). Fonte: il documento depositato su EDGAR, righe in `controllo_mano_righe.txt`, indirizzi in testa a ogni caso.
Importi in milioni di dollari; «vera» = autonomia con gli investimenti a breve scritti in bilancio e lo stesso flusso.

| Società | Periodo | Cassa | Investimenti a breve nel bilancio | Presi dal calcolo | Autonomia calcolata | Autonomia vera | Esito |
|---|---|---|---|---|---|---|---|
| Sears (SHLD) | 4/2016 | 286 | nessuno | 0 | 1,5 | 1,5 | giusto |
| Aclaris (ACRS) | 12/2016 | 30,2 | 107,1 | 0 | 10,5 | 47,6 | **segnale falso** |
| Heron (HRTX) | 6/2017 | 30,3 | 79,0 | 79,0 | 8,3 | 8,3 | giusto |
| BioCryst (BCRX) | 12/2018 | 26,7 | 77,7 | 0 | 3,5 | 13,5 | **segnale falso** |
| Tricida (TCDA) | 3/2019 | 21,9 | 197,0 | 0 | 2,5 | 25,4 | **segnale falso** |
| Tricida (TCDA) | 12/2019 | 18,6 | 289,4 | 0 | 1,7 | 28,5 | **segnale falso** |
| ChemoCentryx (CCXI) | 9/2020 | 56,2 | 415,2 | 0 | 8,2 | 68,9 | **segnale falso** |
| Zentalis (ZNTL) | 12/2021 | 59,7 | 280,2 (titoli negoziabili, senza divisione a breve) | 0 | 4,7 | 26,5 | **segnale falso** |
| Madrigal (MDGL) | 9/2022 | 59,3 | 93,9 | 0 | 3,3 | 8,6 | segnale giusto, numero sbagliato |
| Ares Capital (ARCC) | | | fondo chiuso di credito, senza `sic` | | | | **non doveva esserci** (corretto) |

Il flusso dei 12 mesi controllato torna con il bilancio (Sears, Aclaris, Heron, BioCryst, Tricida due volte). Cassa giusta in tutti i casi.

## Perché
Le tre voci scritte nelle regole (`ShortTermInvestments`, `MarketableSecuritiesCurrent`, `AvailableForSaleSecuritiesCurrent`) non sono quelle che molte società usano dopo il cambio delle regole contabili del 2018.
Nei documenti originali di Aclaris, BioCryst, Tricida, ChemoCentryx e Madrigal la voce è `AvailableForSaleSecuritiesDebtSecuritiesCurrent` (Zentalis: `AvailableForSaleSecuritiesDebtSecurities`).
Il calcolo le contava zero: una società piena di soldi sembrava senza cassa.

## Quanto pesa (conteggio, nessun rendimento; `diagnosi.py`, `diagnosi.csv`)
| Voci | Società col segnale al mese (mediana / minimo) | Del paniere scritto, quota con autonomia vera da 12 mesi in su |
|---|---|---|
| come scritte | 39,5 / 14 | 0% |
| più le tre voci nuove a breve | 24 / 10 | 35% |
| più tutte le voci viste (anche quelle senza divisione a breve) | 21,5 / 10 | 41% |
