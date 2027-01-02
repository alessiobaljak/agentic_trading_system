# Prova 89: fermata al primo controllo dei dati

## Riepilogo
La prova **non è stata eseguita**. Il controllo 15.1 (l'orologio delle guide) non è superato per la borsa americana, e le regole dicono che in questo caso ci si
ferma. **Nessun rendimento calcolato**, nessuna versione eseguita, esame non fatto (né passa né non passa). Il 2025-2026 non è stato scaricato né letto.

Il controllo non è superato per come la regola è scritta, non perché si veda un orologio sbagliato.

## La prova come è scritta
`forex/ricerca/prova_089/REGOLE.md` (impronta `e081b256`, già salvata). Punto 15.1: il minuto più agitato deve cadere all'apertura della borsa e il legame al
minuto con la coppia vicina deve essere massimo a ritardo zero o uno; "se non passa la borsa americana ci si ferma".

## Il criterio usato (scritto in AMBIGUITA.md alle 17:41, prima di guardare, e non cambiato)
Minuto più agitato = minuto dell'ora locale con la mediana più alta di (massimo meno minimo) / chiusura, su tutta la giornata, un minuto di tolleranza.
Una guida passa in un anno solo se passa in estate, in inverno e nelle settimane fra i due cambi d'ora.

## Che cosa è uscito (`controllo_orologio.csv`)
| Guida | Anni in cui non passa (2013-2024) | Perché |
|---|---|---|
| Borsa americana | 2013, 2014, 2016-2022, 2024 | più agitati i minuti di chiusura (15:50, 15:59, 16:00), a volte le 10:00 o le 9:35; legame a ritardo 0 sempre |
| Australiana | tutti | il più agitato è alle 9:50 (in due casi alle 16:10) invece che alle 10:00 |
| Hong Kong | 2013-2023 | il più agitato è alle 9:15 invece che alle 9:30 (in un caso 21:30) |
| Tedesca | 2015, 2018, 2020, 2021 | solo nelle settimane fra i due cambi d'ora (più agitati 09:15 nel 2015, 09:06 nel 2018, 01:15 nel 2020, 09:05 nel 2021) |
| Giapponese | 2019, 2022 | 2019: settimane fra i cambi d'ora; 2022: legame a ritardo -1 in quelle settimane |
| Inglese | 2017 | legame a ritardo -1 nelle settimane fra i cambi d'ora |
| Petrolio, oro | nessuno | solo il controllo del legame |

## Diagnosi, solo orologio (`diagnosi_orologio.csv`, `diagnosi_proposta.csv`)
* Borsa americana: legame al minuto con australiano-yen massimo a ritardo 0 in ogni anno e parte dell'anno (da 0,27 a 0,56; a un minuto al massimo 0,06).
  Il minuto delle 9:30 salta da 2,6 a 5,2 volte rispetto ai dieci minuti prima, in ogni anno e parte; nella classifica dei minuti è 1° - 12°, in mediana 2°.
* Hong Kong e Sydney: prima delle 9:15 e delle 9:50 non ci sono scambi in quella serie; sono gli orari di apertura dei contratti a termine, non della borsa.
* Criterio più stretto, provato solo come diagnosi e **non usato** (il più agitato fra 20 minuti prima e 20 dopo l'apertura, e per Hong Kong e Sydney anche
  l'apertura del contratto a termine): Australiana e Hong Kong passano sempre, ma la borsa americana non passa ancora nel 2014, 2018, 2020 e 2022.
  Non risolve: non lo propongo così com'è.

## Proposta per chi decide (non eseguita)
Riscrivere il punto 15.1 prima di ogni rendimento, sapendo che è una scelta fatta dopo aver visto il controllo: giudicare l'orologio con il legame al minuto
(massimo a ritardo 0 o 1 in ogni anno e parte) più il salto al minuto di apertura (per esempio almeno 2 volte i dieci minuti prima; per Hong Kong e Sydney
l'apertura del contratto a termine). L'errore che si vuole escludere è uno spostamento d'orologio, e il legame al minuto lo vede direttamente.
Con il solo legame: borsa americana, australiana, di Hong Kong, tedesca, petrolio e oro passano in tutti gli anni e parti (colonna `passa_legame`);
giapponese nel 2022 e inglese nel 2017 no.

## Implementazione (non salvata in git)
* `scarica_guide.py` (eseguito): 8 guide, 2013-2024, nessuna mancante, in `forex/ricerca/dati/p089/` (531 MB).
* `controllo_orologio.py`, `diagnosi_orologio.py` (eseguiti).
* `prepara.py` (eseguito): prezzi delle 48 coppie sugli istanti, senza alcun rendimento, in `dati/p089/griglia/`.
* `comune.py`, `segnali.py`, `motore.py`: `segnali.py` e le funzioni di regola e spese di `motore.py` **non sono mai stati eseguiti**: vanno provati e
  controllati prima di usarli. Mancano ancora i programmi dei controlli 15.3-15.7 e delle versioni.

## Versioni provate
Nessuna. `varianti.csv` registra A, B, C come non eseguite.

## Risultati, sensibilità
Non calcolati: operazioni, rendimenti per anno, mesi in guadagno, pesi, coppie da sole, giorni difficili, ritardo di entrata, differenza doppia.

## Anomalie e possibili errori
Nessun errore trovato negli strumenti comuni. La borsa americana ha pochi giorni quasi pieni nel 2013-2017 (127-161 su 253-259) e nel 2023 (141).

## Non verificato
Controlli 15.3-15.7; il codice di segnali e regola; le guide contro una seconda fonte.

## Fatti per la scheda
1. HistData ha a un minuto SPXUSD, JPXJPY, GRXEUR, UKXGBP, AUXAUD, HKXHKD, BCOUSD e XAUUSD per ogni anno 2013-2024.
2. In quella fonte la serie di Hong Kong comincia alle 9:15 e quella australiana alle 9:50 locali (contratti a termine), non all'apertura della borsa.
3. In SPXUSD i minuti di chiusura di New York (15:50-16:00) sono spesso più ampi di quello di apertura: l'apertura si riconosce dal salto, non dal primato.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (35 punti, con dove sta ogni spesa). Quella che ha deciso la fermata è il punto 6.
