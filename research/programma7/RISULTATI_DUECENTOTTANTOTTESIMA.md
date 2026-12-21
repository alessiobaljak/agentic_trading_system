# Risultati prova 288 (F5T con la gamba lunga su BTCDOMUSDT)

### Riepilogo
Esito secondo l'esame scritto prima: **non promettente** per tutte e tre le varianti. Il numero che le ferma è il punto 6: nei 55 giorni peggiori di F5T (2022-2024) la correlazione fra F5T e la dominanza è **+0,195** (dalla partenza della gamba, 65 giorni: +0,109), non negativa. La gamba non copre: nei giorni peggiori la dominanza scende insieme a F5T. I giorni sotto -4,5% salgono (A 27, B 29, rif 26 nel 2022-2024), la deviazione di un giorno peggiora. La variante C quasi non entra mai (4 giorni con quota positiva su 1.456, quota media 1,4%): è praticamente il riferimento. Esito scritto già nelle regole: «la copertura costa quanto risparmia», qui anzi non risparmia. L'esame in vigore (parte `in_vigore`) dice PROMETTENTE per A, B e C (t 3,8-3,9), ma è il valore di F5T stessa (la differenza con il riferimento ha t 1,0-1,6): è un numero accanto, non la condizione. Credibilità: non giudicata.

### La prova come è scritta e scala di tempo
Regole `research/programma7/DUECENTOTTANTOTTESIMA.md` con «Chiuso prima del calcolo» (commit 70951ff). Riferimento F5T = 278 (T1_s) con tetto 30% (282 C), motore orario con stop; gamba: long BTCDOMUSDT, quota h del conto rivista ogni giorno alla chiusura dell'ora 23. A h=10%, B h=25%, C h=-beta (90 giorni, tra 0 e 0,40). Scala: settimanale con candele a 1 ora. Periodo 2021-01-04 .. 2024-12-29 (solo sviluppo; dati della gamba e funding tagliati al 31 dicembre 2024 prima dell'uso).

### Implementazione (file, commit)
`research/programma7/duecentottantottesima.py` (importa periodi e misure della 287). Commit di partenza 7a19c5a (il file non è ancora committato). Risultati: `research/programma7/risultati_duecentottantottesima/` (tabella.json, esame.json, cancello_zero.json, giorni_F5T_sotto_4_5.csv, serie). Tempo 213 s.

### Varianti provate
3 varianti (288_A_10, 288_B_25, 288_C_beta) più il riferimento 288_rif e le quattro righe con scarto triplo; registro `research/trials/duecentottantottesima.csv` (12 righe: 3 cancelli zero, 4 serie, 4 scarto triplo, 1 nota sulle quote di C). Nessun errore.

### Risultati (2021-2024 / 2022-2024; stop 2 nel riferimento)
| serie | composto | giorni <-4,5% | giorni <-3% | Sharpe | discesa | rapporto composto (triplo) | t robusto sett. |
|---|---|---|---|---|---|---|---|
| rif | +84,01 / +25,50 | 47 / 26 | 125 / 78 | 2,29 / 2,43 | -0,379 / -0,342 | - | - |
| A 10% | +89,58 / +26,59 | 51 / 27 | 133 / 86 | 2,31 / 2,43 | -0,375 / -0,358 | 1,065 (1,063) / 1,041 (1,040) | 1,07 / 1,00 |
| B 25% | +101,89 / +29,90 | 55 / 29 | 137 / 87 | 2,34 / 2,46 | -0,375 / -0,359 | 1,210 (1,208) / 1,166 (1,165) | 1,45 / 1,56 |
| C beta | +83,98 / +25,49 | 47 / 26 | 125 / 78 | 2,29 / 2,43 | -0,379 / -0,342 | 1,000 / 1,000 | -1,01 / -1,01 |

(composti in moltiplicatori meno 1, come la 287.) Anni positivi: tutti, per riferimento e varianti (2021-2024 compreso il 2021 intero). Punti falliti: A e B falliscono il punto 2 (giorni sotto -4,5%, deviazione; nel 2022-2024 anche la discesa) e il punto 6; C fallisce punto 2, punto 5 (Sharpe uguale ma di poco sotto) e punto 6. Punti 1, 3 e 4 reggono per tutte.
Gamba (A / B): da sola +8,1% / +20,7% nel 2022-2024; spese 0,1 punti l'anno; funding pagato 1,6 / 4,0 punti l'anno (in quota del conto); correlazione per rango della gamba con F5T +0,17 (2022-2024) e con G1 +0,18: non è un «contro», va nella stessa direzione. Correlazione del conto col riferimento 0,997 (A), 0,987 (B). Peggior giorno: A -0,1064, B -0,1098, rif -0,1041 (2022-2024). Elenco dei 26 giorni di F5T sotto -4,5% con il rendimento della gamba: `giorni_F5T_sotto_4_5.csv`: la gamba è negativa nei giorni peggiori del 21 marzo, 1 maggio e 29 ottobre 2022 (la dominanza scende insieme).
Limite 1% del volume a 10.000 USDT: nessun giorno fuori limite (volume medio 7,8 milioni, minimo 405.670; quota massima A 10%, B 25%, C 1,9%).
Esame in vigore (numero in più): A PROMETTENTE (prob. 0,850, t 3,83, 169 settimane efficaci), B PROMETTENTE (0,863, t 3,92, 172), C PROMETTENTE (0,842, t 3,80, 167); le tre varianti nel conto delle famiglie.

### Cancelli zero (tutti e tre passano)
278 T1_s: differenza finale 0 e uguale alla simula 257; 282 C_ora: differenza 0 e uguale alla 257; gamba a quota zero: serie giornaliera e oraria identiche al riferimento (differenza massima 0).

### Variante migliore e sensibilità
Nessuna passa. La B ha il composto più alto (+21% sul riferimento nel 2021-2024) ma solo perché la dominanza è salita in media (gamba da sola +14% dalla partenza): non è copertura. Le varianti vicine (A, B) danno lo stesso segno nei giorni peggiori.

### Anomalie e possibili errori di motore o dati
Nessun errore. Il 2022-2024 ha 1.094 giorni (non 1.096 come scritto nella verifica: la serie finisce il 29 dicembre 2024), i 5% peggiori sono 55. La gamba parte il 22 giugno 2021 (A, B); C ha quota positiva solo in 4 giorni (primo il 6 settembre 2022): il beta di F5T sulla dominanza è quasi sempre positivo (da -0,02 a +0,71).

### Varianti non previste che proporrei (non eseguite)
Nessuna: la dominanza si muove nello stesso senso di F5T nei giorni brutti, quindi la quota della gamba non cambia la conclusione. Una gamba corta (vendere la dominanza) sarebbe un'altra idea e andrebbe scritta prima.

### Domande aperte
1. Il conto «giorni sotto -4,5%» del riferimento (47/26) conta giorni UTC del motore a costi normali, come la 287: confermato.
2. Il «5% dei giorni peggiori» è arrotondato per eccesso (55 su 1.094; 65 su 1.287): lettura mia.
3. Letture scelte: correlazione della gamba con F5T e G1 per rango (Spearman) solo nei giorni con la gamba attiva; punto 6 con Pearson fra F5T e rendimento giornaliero della dominanza; funding della gamba al tasso vero all'ora di regolamento sul valore al prezzo orario; stop sul conto intero, gamba chiusa allo stop (costo 0,07%).
