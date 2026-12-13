# Prova 37: la skill da trader così com'è, anche con il trader che decide (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
Il proprietario: «per le prove usa quelle della skill voglio capire se funziona, così come il trader che decide a mano». Si rifà sul passato
**la catena delle skill installate** (`.claude/skills/trader-entry`, `trader-exit`, `trader-budget`, `trader-risk`, `trader-timemachine`)
con i loro **valori di serie**, senza ritocchi, e la si giudica con il metodo di sempre. Il «trader che decide a mano» si simula come la
skill gli dice di decidere: prende il trade solo se la «macchina del tempo» (`trader-timemachine`) dà un verdetto a favore.

## Dati
Barre al minuto di Alpaca (feed SIP, prezzi aggiustati per i frazionamenti) dal 4 gennaio 2016 al 31 dicembre 2024 (`vault.py`), riunite in
barre da 5 minuti della seduta 09:30-16:00 di New York. **Titoli**: ogni giorno, i 100 titoli più scambiati in dollari del mese prima
dall'universo di `dati_comuni.universo_mensile(500)` (lo scanner della skill guarda circa 6.000 titoli; scaricare i minuti di tutti non è
possibile qui: si dichiara il limite). Se il peso dello scarico supera 8 ore, i 50 più scambiati.

## La catena, con i valori di serie delle skill
1. **Entrata (`trader-entry`)**: intervallo d'apertura = massimo e minimo dei primi 15 minuti (09:30-09:44). Entrata al **primo** prezzo
   di chiusura di una barra da 5 minuti completa che chiude **sopra** il massimo dell'intervallo, fra le 09:45 e le 15:30 (`no_entries_before`
   e `no_entries_after`); prezzo d'entrata = apertura della barra da 1 minuto dopo (il trader vede la chiusura e ordina). Solo comprati.
2. **Uscita (`trader-exit`)**: stop = metà dell'intervallo d'apertura arrotondata per difetto al centesimo; obiettivo = entrata + 2 × (entrata
   − stop); se nessuno dei due, chiusura alle 15:55 (`flat_by`). Stop e obiettivo controllati sulle barre da 1 minuto (se nella stessa barra
   si toccano entrambi, vale lo stop: prudente).
3. **Grandezza (`trader-budget`, `config.example.json`)**: conto 5.000 $, rischio massimo 50 $ a trade, ordine massimo 4.000 $, posizione
   massima 75%, riserva 10%, azioni intere. Se lo stop è troppo lontano per 50 $, niente trade (come la skill: rifiuto, non ordine più piccolo).
4. **Rischio (`trader-risk`)**: al massimo 3 trade al giorno (i primi 3 segnali in ordine di tempo), perdita massima del giorno 150 $
   (dopo, niente entrate), rapporto guadagno/rischio almeno 1.
5. **Costi**: commissione 0; scarto 0,02% per lato sulle 100 più scambiate (stima di `stock/README.md`; la seconda lettura con i costi
   misurati della prova 30, se esistono); tasse SEC e FINRA sulle vendite.

## Le varianti (tutte e sole queste, 4)
1. **La skill di serie**, come sopra.
2. **Con il volume**: in più il controllo della skill `--min-volume-x 1.5` (volume della barra d'entrata almeno 1,5 volte la media delle barre
   dell'intervallo).
3. **Obiettivo 1R** (l'altra scelta documentata in `trader-exit`).
4. **Il trader che decide con la macchina del tempo**: la variante 1, ma un trade si prende solo se la «storia» di `trader-timemachine`
   sugli ultimi 60 giorni di borsa **dello stesso titolo, prima del giorno** (la stessa regola rifatta su ognuna di quelle sedute) dà
   «obiettivo prima» in una quota almeno 5 punti sopra il pareggio (1/(1+R) = 33,3% delle sedute che toccano un lato, cioè almeno 38,3%):
   il verdetto «Leans toward the target» o più forte. La parte simulata a 10.000 percorsi della skill non si rifà (costosa e casuale): si
   usa la sua parte «history», che è quella reale. Si dichiara.

## L'esame
Serie giornaliera del conto da 5.000 $ (contanti fuori dai trade a zero). `ricerca/prova_001/esame.py` (con il confronto con lo SPY a 0,80) e
sconto N = 4 (accanto N = 4 + 48, la famiglia «rottura dell'apertura» della prova 19). Accanto: numero di trade, quota vinti, R medio, quota
che tocca l'obiettivo, lo stop, nessuno dei due; la quota di giorni in guadagno (lo chiede il proprietario).

## Il periodo chiuso
Regola di base di `stock/VAULT.md`.
