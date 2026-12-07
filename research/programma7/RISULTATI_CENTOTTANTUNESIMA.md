# Risultati prova 181 (TX: monete simili per il testo)

### Riepilogo
Esito secondo l'esame in vigore: **NON PROMETTENTE**. A: netto -8,2% l'anno, Sharpe -0,19, t robusto -0,48, probabilità 0,00. Anni: 2021 +5%, 2022 +20%, 2023 +15%, 2024 -15%, 2025 -22%, 2026 -37%.
Il controllo a vicini casuali: A non batte B di metà del suo rendimento (A è negativa); la prova è negativa. Commit del lavoro: non fatto (lo fa la sessione principale); regole 930e8162 più le letture chiuse.

### La prova come è scritta e scala di tempo
Regole in `research/programma7/CENTOTTANTUNESIMA.md`. Scala: settimana, ogni lunedì, tenuta fino al lunedì dopo. 308 settimane (4 gen 2021 - 23 nov 2026), 363 monete con testo.

### Implementazione
`research/programma7/centottantunesima.py` e `centottantunesima_dati.py`; modello all-MiniLM-L6-v2; seme 181 (B: 18100+n). Non committato.

### Varianti provate
22 righe in `research/trials/centottantunesima.csv`: A, 20 estrazioni B (controllo, non famiglia), B_media. Famiglie nuove: 1 (A).

### Risultati
A: rendimento -8,2% l'anno, discesa più grande -61,5%, Sharpe -0,19, spese 5,8% l'anno, funding 1,7%, giro 1,6 a settimana, circa 30 monete in posizione.
Lato lungo +2,9% l'anno, lato corto -5,9% (semplici). Lordo +2,5%.
2021-2023: +13,1% l'anno (Sharpe 0,59; B +2,9%). 2024-2026: -25,9% (Sharpe -1,09; B -29,2%).
B (media delle 20): -14,6% l'anno; Sharpe delle estrazioni da -0,94 a -0,07 (mediana -0,51); A sta sopra 18 estrazioni su 20.
Correlazione con G1 (stesse settimane): Pearson -0,13 (Spearman -0,06); settimane in cui G1 perde -0,10; mercato sopra +5%: -0,27 (98 settimane). Criterio sotto 0,3 soddisfatto, ma senza rendimento non conta.
Dopo G1: Sharpe 0,08, t 0,2. Dopo F5: 0,01, t 0,02 (serve t da 2: no). Miscela 50/50 con G1: Sharpe 1,40 contro 1,97 di G1 da solo.
File: `risultati_centottantunesima/` (esame.json, settimane_A.csv.gz, settimane_B_media.csv.gz, gruppi_esempi.txt, gruppi_tutti.csv, mappa_id.csv).

### Variante migliore e sensibilità
Una sola variante vera (A). Non c'è sensibilità da riportare: il controllo mostra che il segnale a testo ha un po' di contenuto rispetto al caso (A sopra 18 su 20), ma non basta ai costi.

### Anomalie
Nessun errore di motore o dati visto. Nota: i vicini mettono insieme monete per storia più che per funzione (esempi: BTC con TRX ed ETH; FET con UAI, AIN): il testo di CoinGecko è rumoroso. Il testo è di oggi, quindi il 2021-2023 ha un po' di vantaggio di sopravvivenza e il risultato recente (-26%) è il più onesto.

### Varianti non previste che proporrei (non eseguite)
Il segno opposto (comprare chi ha già corso con i vicini): non provata, non prevista. Il peggioramento nel 2024-2026 vale anche per il caso (B), quindi sembra il periodo, non il testo.

### Domande aperte
Nessuna.

### Letture delle regole scelte
Le sei nella sezione «Letture chiuse dalla verifica» delle regole, più: B per ogni estrazione fissa i vicini una volta; criterio placebo con rendimento composto annuo; media di B come media settimanale delle 20 serie; le correlazioni con G1 usano il capitale di inizio giorno senza stop, a 7 giorni; mercato = media delle monete dell'universo.

### Riga proposta per il registro
181: TX, monete simili per il testo CoinGecko (modello di parole in numeri, vicini a caso come controllo): NON PROMETTENTE, -8,2% l'anno, Sharpe -0,19, t -0,48, 2024-2026 negativi, A non batte B di metà del rendimento; correlazione con G1 -0,13 (criterio sotto 0,3 ok ma senza rendimento).
