Scarico dalla SEC (prova 356). Una richiesta ogni 2 secondi, un solo processo alla volta.

1. Depositi 424B5: **finito** il 2 gennaio 2027 alle 06:47 (`SCARICO FINITO letti 10000 falliti 0`). Per riprenderlo, se servisse:

    setsid nohup python3 /home/user/agentic_trading_system/stock/ricerca/prova_356/scarico.py >> /home/user/agentic_trading_system/stock/ricerca/dati/p356/scarico.log 2>&1 &

2. Settori per il segnale rimescolato (in corso dalle 06:47 del 2 gennaio, 3.919 richieste, circa 2 ore e un quarto). Serve solo se si decide di calcolare i rendimenti. Per riprenderlo:

    setsid nohup python3 /home/user/agentic_trading_system/stock/ricerca/prova_356/poi.py >> /home/user/agentic_trading_system/stock/ricerca/dati/p356/settori.log 2>&1 &

   Diario: `stock/ricerca/dati/p356/settori.log`. Finito con `SETTORI FINITI N`.

3. Conteggi e 20 casi: `casi.py`. Rendimenti: `prova.py`, non eseguito (controllo a mano non passato, vedi `RISULTATI.md`).
