# Prova 155: controllo dei dati (23 dicembre 2026), prima di ogni rendimento di strategia

Esito: **i controlli passano**. Codice: `controllo_dati.py` (uscita `risultati/controllo_dati.txt`) e `controllo_fonti.py`
(uscita `risultati/controllo_fonti.txt`, `risultati/controllo_bilanci_sec.csv`).

| Controllo | Esito |
|---|---|
| Fonte delle quote | ProShares, sei file `historical_nav.csv`, scaricati il 23/12/2026 (intestazione `Last-Modified` in `dati/intestazioni.txt`); tagliati al 31/12/2024 prima di salvare |
| Nessuna riga dal 2025 | verificato su tutti i file di `dati/` |
| Giorni | dal 6-7/2006 al 31/12/2024: nessun giorno di borsa mancante, nessuno in più, nessun doppione; ogni `P(m)` presente per i sei fondi |
| Frazionamenti (date di `yfinance .splits`, 2011-2024) | nessun salto di quote né di prezzo in nessuna data: già rettificati |
| Salti grandi delle quote in un giorno | presenti in date senza frazionamento (creazioni e riscatti di fondi piccoli, DDM, DXD, SSO): è il segnale, non un errore |
| Patrimonio = quote × prezzo | torna ovunque; unica eccezione QID e SDS nel 2006 (quote scritte con due decimali di migliaia, errore fino a 1% sulla variazione): pesa solo sulle prime righe della stima |
| Prezzo ProShares contro Yahoo | scarto mediano 0; oltre il 2% solo in pochi giorni del 2008 e del 16/3/2020 (DDM, premio di mercato) |
| Trappola 44 (file riscritto dopo) 1 | quote al 31 maggio 2018-2023 contro i bilanci ProShares depositati allora alla SEC (N-CSR 2019, 2021, 2023): **36 su 36 uguali** (dopo il fattore tondo dei frazionamenti successivi; scarto massimo 0,04%) |
| Trappola 44 2 | stima AR(1) dello studio (ott. 2006 - dic. 2016, 122 mesi): studio costante −0,04 e coefficiente 0,28; noi, a fine mese, −0,037 e 0,290. Con il penultimo giorno (le regole) −0,042 e 0,249 |
| Yahoo SPY, SSO, VIX | nessun buco; SPY 4 dividendi l'anno; SSO 1-4 l'anno |

Cosa resta non dimostrato: il 2024 non è confrontato con un bilancio (il deposito del 2024 non è stato scaricato); le copie vecchie del file
(web.archive.org) sono bloccate dalla rete della sessione, quindi non è provato che cosa si vedesse il giorno stesso. La coincidenza con i
bilanci dice che i valori non sono stati riscritti a distanza di anni.

Nota: nel provare che il file fosse raggiungibile ho visto a schermo le prime righe (dicembre 2026) di SSO e SDS; non salvate, non usate.
