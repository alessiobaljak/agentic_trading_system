# Prova 363: scarichi (riprendibili)

Solo lettura dei dati storici di Alpaca, al massimo 40 richieste al minuto, niente dopo il 31/12/2024.

1. `pannello.py` scrive `dati/p363/tmp/manca.json` (le serie con buchi di massimo e minimo in `p176d_barre.parquet`).
2. Lancio (si può ripetere: i gruppi già fatti si saltano):

   `setsid nohup python3 /home/user/agentic_trading_system/stock/ricerca/prova_363/scarico.py > /home/user/agentic_trading_system/stock/ricerca/dati/p363/tmp/scarico.log 2>&1 &`

3. È finito quando l'ultima riga di `scarico.log` dice `FINITO`. I pezzi stanno in `dati/p363/tmp/alp/`.
4. Poi `serie.py`, `motore.py` (dalla stessa cartella); `minuti.py` per il controllo dei riempimenti al minuto (stessa regola sulle richieste).
