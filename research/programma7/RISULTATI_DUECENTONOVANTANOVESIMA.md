# Prova 299: dopo i riacquisti forzati di chi era venduto (CQ-V vende, CQ-C compra). Risultati

### Riepilogo
**Verdetto secondo le regole: nessuna delle due varianti passa, né da sola né come compagna.** Il cancello 0 è passato. CQ-V perde (−4,5% composto, −0,20% a
operazione), CQ-C è piatta (+0,7% composto, +0,11% a operazione). Il motivo economico non regge per nessuna delle due (intervalli che toccano lo zero) e
nessuna supera il 95° percentile delle ore a caso. 2 varianti provate. La credibilità non è giudicata qui.

### La prova come è scritta e scala di tempo
Regole in `DUECENTONOVANTANOVESIMA.md` (7181fd7), chiuse prima del calcolo in fd4640a; le 19 scelte in `verifica_duecentonovantanovesima.md`.
«(a) chiusura dell'ora t almeno il **5% sopra** quella dell'ora prima; (b) posizioni aperte in monete dell'ultima rilevazione dell'ora t almeno il **5% sotto**
quella dell'ultima rilevazione dell'ora prima. Entrata all'apertura del minuto 5 dell'ora dopo; uscita dopo **4 ore**; protezione al **15%** contro [...] Ogni
posizione vale il **5%** del conto, al massimo 20 aperte.» Segnale a 1 ora, esecuzione a 1 minuto. Dal 1° dicembre 2021, ultima uscita il 29 dicembre 2024.

### Implementazione
`research/programma7/duecentonovantanovesima.py` (non ancora committato; nelle righe del registro il commit è fd4640a). Uso: `--scarica` poi senza argomenti.
Seme 299. Candele a 1 minuto: 16.008 file necessari, 3 mancanti (LUNA, 14-16 maggio 2022). Calcolo circa 6 minuti, scarico circa 11.

### Varianti provate
2 (CQ-V, CQ-C), registro `research/trials/duecentonovantanovesima.csv`. Nessuna variante in più.

### Risultati
Conteggi: 8.596 ore con +5%, 38 senza posizioni, 374 segnali, 5.825 segnali di controllo.

| | CQ-V (vende) | CQ-C (compra) |
|---|---|---|
| operazioni / giorni / monete | 354 / 151 / 140 | 345 / 151 / 140 |
| saltate: 20 aperte / moneta già aperta | 14 / 6 | 14 / 15 |
| uscite per protezione | 32 | 20 |
| media lorda / funding (costo) / netta | +0,01% / +0,08% / **−0,20%** | +0,16% / −0,09% / **+0,11%** |
| vinte | 50% | 46% |
| conto composto / Sharpe a 52 settimane (365 giorni) | −4,5% / −0,17 (−0,13) | +0,7% / 0,07 (0,08) |
| discesa oraria / giornaliera | −15,5% / −14,8% | −22,8% / −13,0% |
| netto medio con scarto 0,10% per lato / composto | −0,36% / −7,2% | −0,06% / −2,1% |
| senza i 5 giorni migliori: netto medio / composto | −1,67% / −22,0% | −1,09% / −16,4% |
| probabilità che non sia fortuna / t robusto | 0,00 / −0,32 | 0,00 / 0,13 |
| regola di prima (non ufficiale) | non promettente | non promettente |
| Bitcoin opposto (solo riportato): netto / composto | −0,72% / −12,3% | +0,29% / +4,4% |
| settimane Bitcoin oltre +5% (36) / sotto −5% (27), composto | −1,1% / +4,7% | −0,1% / −4,3% |
| correlazione settimanale con F5 / F5 con tendenza / Bitcoin | −0,02 / −0,09 / −0,07 | 0,04 / 0,14 / 0,03 |

**Anno per anno** (operazioni, giorni; media lorda, netta; conto composto):

| anno | CQ-V | CQ-C |
|---|---|---|
| dicembre 2021 | 6, 4; −1,51%, −1,65%; −0,5% | 6, 4; +1,51%, +1,37%; +0,5% |
| 2022 | 179, 63; +0,89%, +0,63%; +4,9% | 174, 63; −0,39%, −0,39%; −4,3% |
| 2023 | 78, 41; −0,80%, −1,02%; −4,0% | 75, 41; +0,74%, +0,68%; +2,5% |
| 2024 | 91, 43; −0,90%, −1,03%; −4,7% | 90, 43; +0,64%, +0,50%; +2,2% |

Una operazione del conto è prima del 6 dicembre 2021 (conta nelle medie, non nella serie).

**Motivo economico** (variazione pura del prezzo a 4 ore, prova meno controllo; il segno atteso è negativo per CQ-V, positivo per CQ-C):

| | CQ-V | CQ-C |
|---|---|---|
| prova / controllo (operazioni) | −0,41% (354) / +0,03% (5.342) | −0,20% (345) / +0,06% (5.216) |
| differenza pesata anno per anno, intervallo 95% | −0,36% [−1,62%; +1,24%] | −0,18% [−1,58%; +1,71%] |
| differenza semplice, intervallo 95% | −0,44% [−1,76%; +1,20%] | −0,26% [−1,69%; +1,68%] |
| per anno 2021 / 2022 / 2023 / 2024 | +1,63 / −1,09 / +0,36 / +0,35 | +1,56 / −0,83 / +0,57 / +0,34 |
| passa | no | no (segno contrario) |

**Ore a caso**: CQ-V vera −0,20%, caso −0,12%, 95° percentile +0,24%, percentile del vero 36,3: non passa. CQ-C vera +0,11%, caso −0,19%, 95° percentile
+0,18%, percentile 91,1: non passa. Ore ammesse mediane 720.

**Compagna** (80% base + 20% variante, 156 settimane 2022-2024):

| base | variante | Sharpe base → miscela (base+Bitcoin) | discesa base → miscela | composto base → miscela | criteri non passati |
|---|---|---|---|---|---|
| F5 | CQ-V | 1,71 → 1,70 (1,86) | −40,5% → −33,8% | +466% → +313% | 1, 4, 5 |
| F5 | CQ-C | 1,71 → 1,70 (1,86) | −40,5% → −32,8% | +466% → +316% | 1, 4, 5 |
| F5 con tendenza | CQ-V | 2,28 → 2,28 (2,39) | −26,6% → −21,9% | +2439% → +1314% | 1, 4, 5 |
| F5 con tendenza | CQ-C | 2,28 → 2,27 (2,39) | −26,6% → −21,6% | +2439% → +1321% | 1, 4, 5 |

**Descrittivo, senza verdetto** (stesse operazioni): uscita dopo 1 ora, netto CQ-V −0,53%, CQ-C +0,70%; dopo 24 ore, CQ-V −0,54%, CQ-C +0,81% (di cui funding
incassato +0,34%). Non sono varianti.

### Variante migliore e sua sensibilità
CQ-C, e non è positiva in modo utile: con lo scarto 0,10% diventa negativa, senza i 5 giorni migliori perde il 16%. Non ci sono varianti vicine di parametri.

### Anomalie e possibili errori di motore o dati
1. **CQ-C dipende da una operazione**: UNFI, 7 giugno 2022, +153% in 4 ore. La somma dei netti delle 345 operazioni è +0,37; senza UNFI −1,15. Le candele a 1 ora
   confermano il movimento (da 3,7 a oltre 30), non è un errore di lettura.
2. **Le due varianti non hanno le stesse operazioni** (345 comuni, 9 solo in CQ-V): la moneta si libera all'uscita vera e la protezione scatta in momenti
   diversi. Per questo il motivo economico dà due numeri (−0,36% e −0,18%), mentre la scelta 14 ne prevedeva uno. Il codice li calcola per variante ed è
   stato scritto così prima di vedere i risultati. La conclusione non cambia: tutti e due gli intervalli toccano lo zero.
3. **Uscita per protezione ottimista nei salti**: il prezzo d'uscita è il livello più l'1% anche se il minuto salta molto oltre (scelta 9, come la 112).
4. Conto composto e somma non dicono la stessa grandezza: CQ-C ha media positiva a operazione ma conto quasi fermo, con discesa oraria del 23%.
5. Dati: 3 file a 1 minuto mancanti (LUNA dopo il ritiro); nessuna operazione saltata per il minuto d'entrata; `tests/test_vault.py` passa (4 test).

### Varianti non previste che proporrei
Nessuna. L'uscita a 1 ora o a 24 ore è stata guardata solo come descrizione e non va trasformata in una variante dopo averne visto i numeri.

### Domande aperte
Nessuna.

### Letture delle regole scelte
Le 19 scelte di `verifica_duecentonovantanovesima.md` e le tre risposte in «Chiuso prima del calcolo». In più, scritte nel codice prima dei numeri:
1. Motivo economico calcolato sulle operazioni di ciascuna variante (anomalia 2).
2. Estrazioni delle ore a caso fissate per operazione (seme 299, ora del segnale, moneta): uguali nelle due varianti per le operazioni comuni.
3. Bitcoin opposto: se l'operazione esce prima delle 4 ore, il Bitcoin chiude all'apertura di quel minuto (almeno un minuto di tenuta).
4. Gli anni richiesti positivi (2022-2024) usano la definizione di `asticella.per_anno` (anno del lunedì).
5. «Senza i 5 giorni migliori»: i 5 giorni d'entrata con la somma dei netti più alta, diversi per le due varianti.
