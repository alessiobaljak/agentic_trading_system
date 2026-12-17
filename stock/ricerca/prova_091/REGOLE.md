# Prova 91: i conti del primo del settore parlano per gli altri (colleghi non ancora usciti coi conti trimestrali) (regole scritte prima del calcolo, 17 dicembre 2026)

## Perché
Foster 1981, «Intra-industry information transfers associated with earnings releases» (Journal of Accounting and Economics 3): i conti di una società muovono i prezzi dei colleghi dello stesso settore che non hanno ancora parlato. Hou 2007, «Industry information diffusion and the lead-lag effect in stock returns» (Review of Financial Studies 20, 1113-1138): la notizia di settore si diffonde lentamente, le grandi guidano le piccole **dentro lo stesso settore**. Thomas e Zhang 2008, «Overreaction to intra-industry information transfers?» (Journal of Accounting Research 46, 909-940): il prezzo dei colleghi sembra anche **reagire troppo**, e il troppo rientra quando escono i loro conti. Quindi il verso (continuare o tornare) **non è noto prima**: la prova li ha tutti e due. Chi perde: chi non aggiorna le stime dei colleghi appena esce il primo conto.
**Cercato nel registro** («Foster», «Hou», «Thomas», «colleghi», «settore», 3, 5, 11, 22, 26, 33): la 3 e la 22 guardano le azioni **dopo i propri** conti; la 5 la settimana dei conti; la 11 i settori contro i settori; la 33 le coppie dello stesso settore per distanza di prezzo. **Nessuna ha usato il conto di un'azienda per prevedere i colleghi non ancora usciti.** Famiglia nuova: «conti dei colleghi».
**Guadagna anche quando la borsa scende?** Sì: lungo e corto dentro lo stesso settore, coperto con lo SPY, fino all'uscita dei conti dei colleghi; in pari.
Stima nostra, non misura: 3-6 punti l'anno in pari se regge sulle 500 azioni più scambiate (studi su dati del 1980-2005, effetto che gli algoritmi di oggi riducono), probabilità 0,06; **guadagno atteso circa 0,3, secondo in ordine**.

## Dati (verificati, nessun rendimento)
Date e ore dei comunicati dei conti: `stock/ricerca/dati/p22_sec/sub_*.json.gz` (8-K con voce 2.02, ora di accettazione in UTC, come la 26); settore: `dati/sec_sic.csv` (SIC a **tre** cifre; se un settore ha meno di 4 azioni dell'universo nel mese, non entra); simboli `dati/p22_sec/simboli_cik.json`; prezzi `dati_comuni.giornalieri_universo(500)` e `universo_mensile(500)`; SPY `dati/SPY.csv`; contanti `contanti_giornalieri(indice)`. Nessun dato nuovo da scaricare. **Limite scritto (come la 22)**: solo società quotate oggi; il codice SIC è quello di oggi (non storico): i cambi di settore sono un errore, dichiarato; la quota di azioni-giorno con CIK e SIC va in cima al rapporto.
Giorno di reazione `R` di un conto: se accettato fra le 16:00 di `D−1` e le 16:00 di `D` (ora di New York) → `R = D` (se uscito durante la seduta si legge la chiusura di `D`); se accettato dopo le 16:00 di `D` → `R` = il giorno di borsa dopo. Periodo 2016-2024 (le date dal 2015 servono solo per sapere chi è già uscito).

## Segnale e tempi
- Reazione del conto: `A` = rendimento chiusura(`R`) / chiusura(`R−1`) − 1, meno lo SPY, per la società che ha dato il conto (la «prima»).
- Colleghi: le altre azioni dell'universo con lo stesso SIC a 3 cifre che **non hanno ancora dato i conti del trimestre**: alla chiusura di `R` il loro ultimo comunicato 2.02 è di oltre 40 giorni di calendario prima. (Si guarda solo il passato: la data dei loro conti futuri non serve per scegliere.)
- Se `|A| ≥ T` (soglia della variante): si entra **all'apertura di `R+1`** su tutti i colleghi in pari fra loro, lunghi se `A > 0` e corti se `A < 0` (verso «con»), al contrario nel verso «contro». Peso totale del cesto di un evento: 5% del capitale; stessa somma opposta in SPY all'apertura (copertura); cesti di più eventi si sommano per collega solo se dello stesso verso, altrimenti il collega non entra quel giorno; somma delle gambe lunghe al massimo 100%, corte al massimo 100% (si riducono tutte in proporzione).
- **Uscita**: alla chiusura del giorno **prima** della reazione del collega ai propri conti (il suo 2.02 vero, letto a posteriori nei dati; **limite scritto**: la data dei conti di un collega di solito si sa con qualche giorno di anticipo, non sempre: per questo la variante 5 usa una tenuta fissa); tenuta massima 25 giorni di borsa.

## Costi
Come la 90: 0,01% per lato a mercato all'apertura + 0,02% di scarto sui titoli (0,01% su SPY) più la tassa SEC; prestito del corto 2% l'anno sui titoli e 1% sullo SPY (accanto 0%/3%). Si paga solo quando la posizione cambia.

## Varianti (6, tutte e sole queste)
1. **Con**, `T = 5%`, SIC a 3 cifre, uscita prima dei conti del collega (max 25 giorni).
2. **Contro** (il troppo che rientra, Thomas e Zhang), `T = 5%`, come la 1.
3. **Con**, `T = 3%`.
4. **Con**, `T = 5%`, colleghi = le 5 azioni dell'universo con la **correlazione più alta** dei residui giornalieri contro lo SPY dei 252 giorni prima (non il SIC), non ancora uscite.
5. **Con**, `T = 5%`, tenuta fissa 5 giorni (apertura `R+1` - chiusura `R+5`), indipendente dalla data dei conti del collega.
6. **Controllo a caso**: come la 1 ma i colleghi sono pescati a caso da un altro settore SIC (1.000 estrazioni, seme 7); la 1 si confronta con la distribuzione.
Perché 6: verso «con» (1), verso «contro» (2), soglia più bassa (3), colleghi senza SIC (4), tenuta fissa (5), caso (6). Nessuna soglia scelta dopo.

## L'esame (2016-2024, oltre i contanti, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**. Tipo di serie: **in pari, già oltre i contanti, tipo E** (come la 87). Sharpe, t robusto da 3, probabilità con sconto **N = 11** (6 + le famiglie vicine 3, 5, 22, 26 e 33; accanto, senza giudicare, N = 6 e N = tutte fino alla 88) almeno 0,80; **ogni anno solare positivo**; la migliore fra 1 e 2 sopra il 95° percentile del controllo (6) (tutte e due contano nello sconto); batte lo SPY tenuto con probabilità almeno 0,80 **oppure** la base 20/80 accanto (lettura accanto, la decide la sessione principale).
Accanto, senza giudicare: eventi per anno e per settore; colleghi per evento; guadagno lordo per evento contro i costi; beta e correlazione con lo SPY; anni 2018, 2020, 2022; la parte dei guadagni nei primi 3 giorni contro il resto; 2016-2019 contro 2020-2024.
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md` (quota con CIK e SIC, eventi per anno, colleghi per evento), test: `R` calcolato con l'ora di accettazione in ora di New York; un collega con un 2.02 nei 40 giorni prima non entra; entrata all'apertura di `R+1`; copertura con SPY pari al cesto; la 2 è davvero l'opposto della 1; la 4 usa solo i 252 giorni prima di `R`; controllo a caso con seme 7; nessun dato dal 2025.
