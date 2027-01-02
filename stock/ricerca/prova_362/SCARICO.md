# Prova 362: lo scarico

Comando (da lanciare così com'è; riprende da dove era: salta indici e documenti già presenti):

    setsid nohup python3 -u /home/user/agentic_trading_system/stock/ricerca/dati/p362/tmp/scarico.py > /home/user/agentic_trading_system/stock/ricerca/dati/p362/tmp/scarico.log 2>&1 < /dev/null &

* Diario: `stock/ricerca/dati/p362/tmp/scarico.log`.
* Finito quando l'ultima riga contiene `SCARICO FINITO` (con il numero dei documenti mancanti).
* Una sola richiesta alla SEC alla volta, almeno 2,5 secondi fra due; su 429 aspetta 4 minuti. Non lanciare due copie insieme.
* Scrive: `idx424_AAAA_Q.txt.gz` (sole righe 424B2/B4/B5), `scelte_tutte.parquet` (coppie con prezzo e scambi), `doc/*.json.gz` (primi 40.000 caratteri del documento principale).
* Se `scarico.py` cambia la costruzione delle coppie, si cancella prima `scelte_tutte.parquet`.

## Stato al 2 gennaio 2027, 07:57 (ora universale)
* Avviato alle 07:44. Coppie 7.309, con prezzo e scambi 4.267: tanti secondi prospetti da leggere, poi solo i primi che servono (circa 2.000 stimati).
* Ritmo: 100 documenti in 4,7 minuti. Fine attesa fra le 12:00 e le 13:00 (ora universale).
* Controllo dello stato: `python3 /home/user/agentic_trading_system/stock/ricerca/dati/p362/tmp/stato.py`

## Dopo «SCARICO FINITO»
1. `python3 /home/user/agentic_trading_system/stock/ricerca/dati/p362/tmp/casi.py` (casi per anno contro i minimi; scritto, non ancora eseguito). Se i minimi mancano, ci si ferma senza rendimenti.
2. Solo se i minimi ci sono: scrivere il conto (aste, IWM, SPY, due versioni, esame, rimescolato) come in `AMBIGUITA.md`, punti 13-21.
