# Prova 52: risultati (14 dicembre 2026)

## Riepilogo
**Prova non eseguita: dati non ottenuti.** L'API delle visite di Wikimedia risponde 429 («troppe richieste») quasi sempre, anche con una richiesta ogni 15 secondi e le attese di 30, 60, 120, 240, 480 secondi
scritte nelle regole. In circa 50 minuti sono arrivati 3 anni su 100 (Recession 2015, 2016, 2018); Recession 2017 e 2019 sono falliti dopo 6 tentativi. Nessuna pagina ha dati completi, quindi
nessun rendimento è stato calcolato. Esito secondo l'esame scritto prima: **non giudicabile** (servono almeno 8 pagine su 10). Nessun numero da riportare: nessuna variante è «promettente» o «non promettente».

## La prova come è scritta e scala di tempo
Regole in `REGOLE.md` (commit 879d1dc indicato dal brief; non verificabile con `git log`, il blocco dell'area lo vieta). 8 varianti sullo SPY, decisione ogni lunedì, ordine all'asta di chiusura, tenuta una settimana; luglio 2016 - 31 dicembre 2024.
Letture scelte e ambiguità chiuse prima del calcolo: `VERIFICA.md` (13 punti, nessuna rende la prova ineseguibile).

## Implementazione (file, commit)
`scarica.py` (scarico piano, riprende da dove era: i file già presi restano in `stock/ricerca/dati/p52_wikipedia/`), `prova.py`, `test_prova052_motore.py` (7 test passati: settimane lunedì-domenica, ordine il lunedì dopo e martedì se festa,
nessun uso della settimana dopo, pesi, pagine tolte, nessun dato dopo il 2024). Non committato (come da brief).

## Varianti provate
8 su 8 registrate come FALLITA (motivo: «solo 0 pagine buone su 10») in `risultati/varianti.csv`, ora UTC 2026-12-14 11:44. Il registro è in sola aggiunta: quando i dati ci saranno, `python3 -m stock.ricerca.prova_052.prova` aggiunge le 8 righe vere sotto.

## Risultati
Nessuno: nessuna variante calcolata (niente Sharpe, t robusto, anni negativi, probabilità di battere lo SPY).

## Variante migliore e sensibilità
Non applicabile.

## Anomalie e possibili errori di motore o dati
* Limite di richieste di Wikimedia (intestazione `x-envoy-ratelimited`, `retry-after: 6`) molto più stretto di quanto previsto dalle regole: probabilmente un limite per indirizzo condiviso con altri programmi dello stesso ambiente. Una mia richiesta di prova a mano ha avuto un 200 ogni tre.
* Piano B raggiungibile (`dumps.wikimedia.org` risponde 200) ma i file mensili degli utenti pesano 2,3 GB (luglio 2016) e 3,5 GB (luglio 2024): 114 mesi sono circa 330 GB da scaricare e leggere riga per riga, molte ore. Non l'ho avviato.

## Varianti non previste che proporrei (non eseguite)
Nessuna variante di strategia. Solo un cambio di scarico (da decidere alla sessione principale, cambia le regole di scarico, non le varianti): una richiesta per pagina sull'intero periodo 2015-2024 (10 richieste invece di 100); o ripetere lo scarico in un'ora o da un ambiente con un indirizzo non condiviso.

## Domande aperte
1. Si può cambiare lo scarico a una richiesta per pagina sull'intero periodo (10 richieste invece di 100)? Le regole dicono «un anno solare alla volta» perché l'intervallo lungo non era stato ottenuto il 14 dicembre, per il 429.
2. Si accetta il piano B (circa 330 GB, molte ore) o si riprova `scarica.py` più tardi, anche da un altro ambiente?
3. Il controllo che le regole siano committate non l'ho potuto fare (blocco su `git log`): conferma del commit 879d1dc a carico della sessione principale.

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md`: settimane lunedì-domenica con ultima settimana al 29 dicembre 2024; ordine il primo giorno di borsa >= lunedì; z con deviazione n-1 e finestra che esclude t; pagine tolte con più del 5% di giorni senza riga;
«battere lo SPY» = Sharpe netto sopra lo SPY per tutte le 8 (hanno tutte corto o fuori); sconto N = 8 con dispersione V delle 8 varianti (come la 49), famiglie e V completa accanto; costi come la 49.

## Decisioni della sessione principale (14 dicembre 2026)

1. Sì a una richiesta per pagina sull'intero periodo luglio 2015-dicembre 2024: cambia solo il modo di scaricare, non il dato né le regole della strategia.
2. Il piano B (circa 330 GB) no: troppo grande per questa macchina. Si riprova più tardi; se il blocco resta, lo scarico si chiede al server.
3. Le regole sono al commit 879d1dc (confermato dalla sessione principale, che le ha committate).
Una richiesta di controllo alle 11:27 UTC (intero periodo, pagina Recession) ha avuto ancora 429.
