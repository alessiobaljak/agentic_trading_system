# Prova 57: verifica delle regole (14 dicembre 2026, PRIMA di calcolare i rendimenti)

Letti: `REGOLE.md`, `prova_054/prova.py` e `scarica.py` e `VERIFICA.md` (riuso, senza modifiche), `prova_001/esame.py`, `prova_018/conto.py`, `vault.py`. Il commit delle regole (98897e3 dato dal
brief) non l'ho potuto controllare io: il log di git è bloccato dal controllo dell'area. Prima di questo file ho guardato solo il calendario dello SPY (date, conteggi), mai un rendimento.

Fatti sul dato: SPY dal 04/01/2016 al 31/12/2024, 2.264 giorni di borsa (252, 251, 251, 252, 253, 252, 251, 250, 252 per anno: coerente con le feste e con la chiusura del 5/12/2018), nessun duplicato,
nessun vuoto in Open e Close. Bitcoin: lo stesso file della prova 54 (3.288 giorni, nessun buco).

## Ora del prezzo del Bitcoin rispetto all'ordine (punto chiave)
`Close_BTC(D)` = prezzo alle 00:00 UTC di D+1 (verificato nella 54: coincide con l'Open di D+1). Per un giorno di riapertura `M`: `RD = Close(M−1) / Close(M−2) − 1`.
`Close(M−1)` = 00:00 UTC di `M` = 19:00-20:00 New York del giorno prima, cioè 13,5-14,5 ore **prima** dell'asta d'apertura di `M` (13:30 o 14:30 UTC). Si usano solo le righe `M−1` e `M−2`;
la riga `M` (che contiene prezzi di dopo l'ordine) non entra mai nel segnale. Testato (cambiare la riga `M` o dopo non cambia `RD`). Vale per ogni tipo di riapertura (lunedì, martedì dopo festa, ecc.): la
riga `M−1` finisce sempre a mezzanotte UTC all'inizio del giorno di calendario `M`.

## Le letture che ho scelto
1. **Calendario**: giorni con una riga dello SPY dal 04/01/2016. Riapertura = giorno di borsa il cui giorno di calendario precedente non ha riga. Il 4/1/2016 è un lunedì dopo il venerdì festa 1/1: è un evento (V1).
2. **Quali sono**: 491 riaperture dal 4/1/2016 al 31/12/2024: 421 lunedì (compresi quelli dopo un venerdì festa: Venerdì Santo, 3 luglio 2020, 24/12/2021 ecc.) e 70 non-lunedì. I 70 sono i martedì dopo un lunedì
   festa, i giorni dopo le feste in settimana (Capodanno, 4 luglio, Natale, 19 giugno dal 2022), il venerdì dopo il Ringraziamento (festa di giovedì: sta nella 2, «feste tra martedì e giovedì»; la chiusura anticipata
   delle 13:00 è già nel `Close` dello SPY) e il giovedì 6/12/2018 (chiusura per il lutto nazionale del 5/12: anche questo è «giorno dopo un giorno senza seduta», lo prende la regola del calendario e lo tengo).
   Le regole dicevano «circa 80 eventi»: sono 70, è una stima loro, non una differenza di regola. L'elenco intero è in `risultati/riaperture.csv`; i lunedì festa (Martin Luther King, Presidenti, Memorial Day,
   Festa del lavoro, 4 luglio e Natale e Capodanno di lunedì, 19 giugno 2022-2023) e i venerdì festa sono confrontati a mano nel controllo (test `test_calendario_riaperture`).
3. **Variante 1 = riaperture di lunedì** (giorno della settimana 0), **variante 2 = riaperture non di lunedì**, **3 = tutte**, **4 = tutte su QQQ**.
4. **Inizio comune**: tutte e 4 le varianti partono dal 04/01/2016 e finiscono il 31/12/2024 (serie giornaliere con peso 0 fuori dagli eventi, come nella 54), così lo SPY di confronto, il t e le
   correlazioni sono sugli stessi giorni. (La 2 avrebbe potuto cominciare al primo evento, il 19/1/2016: non cambia nessun rendimento, solo la lunghezza della serie.)
5. **Prezzi**: `AdjOpen = Open × AdjClose/Close` come la 54 (QQQ uguale, da `QQQ.csv`); rendimento dell'evento = `AdjClose(M) / AdjOpen(M) − 1`. Costi come la 54: `|p| × (2×0,0001 + 0,0000206)` solo nei giorni con `p ≠ 0`.
6. **`RD = 0`** esatto: peso 0 (nessun costo). Se esiste lo conto e lo scrivo.
7. **Sconto N = 12 e V**: V = dispersione degli Sharpe netti delle 4 varianti più le 8 della prova 54 **ricalcolate con il codice della 54 senza modificarlo** (`serie_variante`), senza quelle con |t semplice| > 3
   (`conto.v_simmetrica`, come nella 54); N = 12 sempre. Il confronto con le cifre registrate dalla 54 è fatto prima di usarle (controllo di coerenza, non un giudizio).
8. **Confronto con lo SPY**: come la 54: probabilità di battere lo SPY ≥ 0,80 **oppure** Sharpe più alto (tutte le varianti sono «con corto o fuori»; `esame.py` richiede già nel suo
   `passa_esame_e_confronto` entrambe: riporto tutti e due i criteri). Per la 4 (QQQ) il confronto resta con lo SPY (regola: «batte lo SPY»); aggiungo accanto, senza giudicare, lo Sharpe del QQQ tenuto.
9. **Correlazioni**: con la V8 della 54 (serie netta ricalcolata, attesa vicina a −1; non esattamente −1 per i costi e per i giorni con `RD = 0`), con la prova 1 (notte dello SPY ricalcolata come nella 54) e con la 36
   (`prova_036/risultati/serie_nette.csv.gz`, come nella 54). Beta sullo SPY. Rendimento medio per evento della 2 con errore standard (sui soli giorni con ordine).
10. **Test del lordo**: V1 lordo = −V8 lordo della 54 sugli stessi giorni (esatta tranne `RD = 0`).
11. **Nessun seme** (nessun caso casuale). Il periodo chiuso: `vault.taglia` e `controlla_serie` su ogni serie prima di salvare.

Nessuna ambiguità resta aperta che cambi un rendimento; le letture 2 (venerdì dopo il Ringraziamento e 6/12/2018 dentro la 2) e 4 sono le uniche su cui un altro lettore potrebbe scegliere diversamente, e le dichiaro anche nel rapporto.
