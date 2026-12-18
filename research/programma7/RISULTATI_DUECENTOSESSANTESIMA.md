# Risultati prova 260: la folla dei conti di Binance (count_long_short_ratio) fra le monete

Esito secondo l'esame scritto prima: **non promettente** (entrambe le varianti). Questo non e' un giudizio di credibilita' (spetta a backtest-auditor).

### Riepilogo
* Cancello 0 superato: 157 settimane giudicate (6 dicembre 2021 - 23 dicembre 2024, 3,07 anni), 3 lunedi' saltati (3, 10, 17 gennaio 2022: colonna vuota per tutte le monete), monete con il segnale in media 99,5 su 100.
* Stesso lato di F5: A 29,5%, B 27,2% (a caso circa 25%, soglia 45%). Correlazione per rango di c con il segnale di F5 (meno il funding a 7 giorni): -0,058 (soglia 0,6). A non e' F5 con un altro nome.
* A: Sharpe 0,68, t robusto 1,33, probabilita' che non sia fortuna 0,01. B: Sharpe 0,52, t robusto 1,01, 2024 negativo. Nessuna passa l'esame in vigore.

### La prova come e' scritta e scala di tempo
Regole: `research/programma7/DUECENTOSESSANTESIMA.md` (commit 2e1e3e6). Scala: settimanale, lunedi' a lunedi', ordini limite con candele a 1 ora, esposizione 200% (riportato anche 300%), banda 20%/40%, inverso della volatilita' a 30 giorni, costi e scarto del motore ufficiale (prova 174). Solo sviluppo (fino al 31 dicembre 2024).

### Implementazione
`research/programma7/duecentosessantesima.py` (motore e confronti come la 218), commit di base c1c3777 piu' file nuovi non committati dalla sessione di ricerca. Risultati in `research/programma7/risultati_duecentosessantesima/` (cancello0.json, esame.json, risultati.json, settimane_F5.csv.gz, settimane_A.csv.gz, settimane_B.csv.gz con la colonna netto).

### Varianti provate
3 righe di calcolo (F5 di riferimento, A, B) piu' la riga di cancello; registro `research/trials/duecentosessantesima.csv`. Nessuna variante fuori dalle due previste.

### Risultati (157 settimane uguali per tutte, 200%)
| | rendimento composto | annuo | discesa max | Sharpe 52 | spese/anno | funding/anno | senza settimana migliore |
|---|---|---|---|---|---|---|---|
| F5 | +182,8% | +41,3% | -26,7% | 1,47 | 3,2% | -17,8% | +151,2% |
| A | +61,7% | +17,3% | -29,2% | 0,68 | 2,5% | -4,4% | +48,0% |
| B | +38,9% | +11,5% | -26,2% | 0,52 | 2,5% | -3,5% | +26,7% |

Per anno (2021 solo 4 settimane di dicembre, 2022, 2023, 2024): F5 -9,8 / +25,2 / +33,5 / +87,6; A +3,1 / +28,5 / +2,3 / +19,3; B +0,3 / +46,1 / +2,7 / -7,7.
Al 300%: F5 +340,0% (discesa -38,5%), A +83,6% (-42,4%), B +45,5% (-40,9%); Sharpe invariato.
Costo medio per unita' di giro: circa 0,1% (A e B), vedi risultati.json.
Esame in vigore: A "non promettente, t robusto 1,33 sotto 3, probabilita' 0,01 sotto 0,80", ogni anno positivo; B "non promettente, 2024 non positivo, t robusto 1,01, probabilita' 0,00". F5 sullo stesso periodo ha t robusto 2,13 e probabilita' 0,25 (2021 negativo).
Contro F5 sugli stessi lunedi': correlazione A 0,39, B 0,30 (sotto 0,5). Miscela 75% F5 + 25% variante: con A Sharpe 1,44, composto +152,6%, discesa -25,4%; con B Sharpe 1,42, composto +144,4%, discesa -25,0%; F5 da sola Sharpe 1,47, +182,8%, -26,7%. Le miscele non migliorano F5 nel rendimento ne' nello Sharpe, riducono solo un po' la discesa.

### Variante migliore e sensibilita'
A e' la migliore, ma non supera l'esame. Il segno e' fissato dalle regole, il segno opposto non e' stato provato. Nessuna variante vicina da confrontare (2 varianti fisse).

### Anomalie e possibili errori
* Il segnale di A ha un lieve allineamento positivo con F5 (rango +0,058), poca cosa.
* 2021: solo le ultime 4 settimane di dicembre; segnale a 92-97 monete.
* Gennaio 2022: 3 lunedi' senza dato per tutte le monete (colonne vuote nell'archivio), saltati per tutte le serie, F5 compresa.
* Nessun errore di motore o di caricatore trovato. Non sono stati eseguiti i controlli con ranghi mescolati (non previsti dalle regole).

### Varianti non previste che proporrei (non eseguite)
Nessuna con un perche' forte. Se si volesse rifare il conto esatto dei valori per giorno (cancello dei 100 su 864), servono i file grezzi (circa 48.000), vedi domande.

### Domande aperte e letture scelte
1. **Lettura del dato (da confermare)**: le regole chiedono «almeno 100 valori su 864 dei 3 giorni». I file riassunti di metrics (`research/data/p6m`, quelli di 185 e 218) tengono solo la media giornaliera dei valori non vuoti, non il conto dei valori. Ho usato: c = media dei valori giornalieri non vuoti di venerdi', sabato e domenica, segnale valido se almeno 1 dei 3 giorni ha il valore. Non ho riscaricato i file grezzi. Quindi il filtro dei 100 valori e' piu' largo di quello scritto; con un filtro piu' stretto il periodo comincerebbe forse una o due settimane dopo (dicembre 2021) e per 2023-2024 non cambierebbe niente (copertura 100%).
2. Il periodo parte dal primo lunedi' con almeno 70 monete (6 dicembre 2021, 92 monete). Le settimane con meno di 60 monete (3) si saltano per tutte le serie, come la 218 (le posizioni di quelle settimane sono a zero).
3. Il confronto «stesso lato di G1» non e' calcolato: G1 e' una strategia giornaliera senza pesi settimanali nel motore; calcolato solo contro F5 (che nel cancello e' quello che decide).
4. Per B il cancello 0 e' stato applicato ad A (rango di c); per B ho riportato gli stessi numeri e 27,2% / -0,006 sul residuo.
5. «Regge senza la settimana migliore» letto come: composto senza la migliore settimana positivo (A +48,0%, B +26,7%). «Sharpe dopo F5» letto come lo Sharpe della miscela 75/25 come nella 218.
6. B: regressione per rango sul rango del funding a 7 giorni (S7 del motore), con intercetta, sulle monete con c, S7 e volatilita' disponibili quel lunedi'.
