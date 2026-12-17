# Risultati prova 254 (NF): cancello 0 FERMA B, nessun rendimento calcolato

### Riepilogo
Il cancello 0 (sezione 4 delle regole) ferma la variante B (Ether): in acquisto nel 98,2% delle settimane operative (soglia: più del 90%). La variante A (Bitcoin) passa: in acquisto 80,6%.
Le regole dicono «se si ferma, nessun rendimento: si scrive e basta» ma non dicono se la fermata di B ferma anche A. Il calcolo si è fermato prima di ogni rendimento (modalità del brief). Nessun dato dopo il 31 dicembre 2024 letto.

### La prova come è scritta e scala di tempo
`research/programma7/DUECENTOCINQUANTAQUATTRESIMA.md` (commit 9cf56e9). Settimanale, lunedì 00:00 UTC.

### Implementazione
`research/programma7/duecentocinquantaquattresima.py` (non committato). Il giro si rilancia col commit di oggi; con `--vai-comunque` calcola anche il resto (fase non eseguita).

### Varianti provate
Nessun rendimento. Registrate 2 righe del cancello in `research/trials/duecentocinquantaquattresima.csv` (cancello0_A passato, cancello0_B fermata).

### Risultati (solo cancello 0, `risultati_duecentocinquantaquattresima/cancello0.json`)
Date: pannello dal 2020-01-01; primo lunedì con i 14 indicatori 2020-03-30; primo lunedì operativo (78 settimane) 2021-09-27; ultimo 2024-12-23; 170 settimane operative.
| | A Bitcoin | B Ether |
|---|---|---|
| quota in acquisto | 80,6% | 98,2% (FERMA) |
| correlazione con F5 / G1 | -0,18 / -0,15 | -0,14 / -0,21 |
| coincide con "chiusura k-1 sopra media 100" / "chiusura k-7 sopra media 100" | 74% / 69% | 56% / 58% |
| coincide con il solo prezzo (8 indicatori) | 70% | 98% |

### Variante migliore e sensibilità
Non applicabile.

### Anomalie
Nessuna sul motore o sui dati. Nota: B coincide al 98% con il solo prezzo, cioè quasi sempre in acquisto.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Vedi il rapporto alla sessione principale.

### Letture delle regole scelte
1. «Validi dal giorno 84»: primo lunedì con indice di giorno >= 85 (il momento a 84 giorni usa close[k-1-84]); coincide con il primo lunedì con indice >= 84 (2020-03-30).
2. Addestramento: tutte le settimane dal 2020-03-30 fino alla settimana finita prima del lunedì k; 78 settimane minime.
3. Cancello 3, «chiusura del 7 giorno prima sopra la media dei 100 giorni»: calcolate due letture (close[k-1] e close[k-7] contro la media dei 100 giorni precedenti); nessuna arriva a 85%.
4. Cancello 1 e 2 calcolati sulle sole settimane operative, con costi e funding come la prova 205 (Bitcoin) estesi a Ether (0,05% + scarto 0,01%).
5. F5 da `programma6/risultati_controllo_parita/settimane_F5.csv.gz`, G1 da `ast.serie_nuove()["57 G1"]`.

## Aggiunta: calcolo di A (opzione 2 della sessione principale)
B ferma al cancello, calcolata solo A (conto +1). Esito: NON promettente. Numeri in `risultati_duecentocinquantaquattresima/risultati.json`; variante C (solo prezzo) calcolata a parte e registrata.
