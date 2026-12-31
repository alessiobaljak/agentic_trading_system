# Prova 233: lo scarico degli scambi

Partito il 30 dicembre 2026 alle 22:53 UTC (numero del processo in `stock/ricerca/dati/p233/scarico.pid`, al primo avvio 27361). Ordine: aprile 2016, marzo 2024 (mesi di prova), poi dal 28 marzo 2016 in avanti. 2.207 giorni di borsa.

## Riprenderlo (si riparte dai giorni mancanti; se è già acceso il secondo avvio si ferma da solo)
Dalla cartella `/home/user/agentic_trading_system`:

    setsid nohup python3 -m stock.ricerca.prova_233.scarica --prima 2016-04 2024-03 >> /home/user/agentic_trading_system/stock/ricerca/dati/p233/scarico.log 2>&1 < /dev/null &

## Dove guardare (in `stock/ricerca/dati/p233/`)
* `avanzamento.json`: giorni fatti, richieste, rifiuti, ore stimate alla fine (si aggiorna a ogni giorno completato).
* `scarico.log`: errori e la riga «finito».
* `somme/AAAA-MM.parquet`: mesi completi; `somme/giorni/`: giorni dei mesi ancora a metà. Gli scambi uno a uno non si salvano.
* Colonne: g, sim; n, v (scambi e volume in seduta); nD, vD (fuori borsa); nb, vb (acquisti dei piccoli); ns, vs (vendite); ne (fuori borsa scartati per condizione).

## Limiti
Al massimo 120 richieste al minuto, attesa sui rifiuti, stop a 1.000 MB. Il processo non sopravvive allo spegnimento dell'ambiente della sessione: allora si riprende con il comando sopra
(si perdono solo i 4 giorni che erano a metà). La cartella dei dati non è in git: se l'ambiente viene ricreato, lo scarico riparte da capo (universo compreso: `universo.py`).

## Controlli fatti il 31 dicembre (`controllo.py`)
* 5 giorni-titolo rifatti da capo con richieste a un simbolo solo (3 del 2016, 2 del 2024): tutti uguali.
* Scambi riconosciuti sul totale fuori borsa, in quei 5 casi: KITE 23%, WAT 12%, ABMD 12% (2016); CRL 7%, APP 13% (2024).
* Volume in seduta sul volume della barra del giorno (5.160 giorni-titolo): mediana 0,89; 1° percentile 0,51; 45 sotto 0,5; nessuno sopra 1,1; nessuno senza scambi.
* **Da fare**: quota riconosciuta per anno, settimane-titolo sotto i 100 scambi, richieste «insieme» contro «uno per volta». L'ultima parte di `controllo.py` si ferma per un errore
  (`x.ne` va scritto `x["ne"]`); la correzione è stata fermata dal controllo delle aree e non è stata rifatta per altra via.
