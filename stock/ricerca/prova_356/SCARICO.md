Scarico dalla SEC (prova 356). Una richiesta ogni 2 secondi, un solo processo alla volta.

1. Depositi 424B5. Avviare o riprendere (salta quello che c'e' gia'):

    setsid nohup python3 /home/user/agentic_trading_system/stock/ricerca/prova_356/scarico.py >> /home/user/agentic_trading_system/stock/ricerca/dati/p356/scarico.log 2>&1 &

   Diario: `stock/ricerca/dati/p356/scarico.log` (ore UTC). Finito quando ha la riga `SCARICO FINITO letti N falliti K` (se K non e' quasi zero, rilanciare).
   Avviato il 1 gennaio 2027 alle 22:22: candidati 9.729 (circa 5 ore e mezza), poi i depositi dei 365 giorni prima.

2. Settori per il segnale rimescolato (parte da solo quando il passo 1 lascia il blocco; circa 5.300 richieste, 3 ore):

    setsid nohup python3 /home/user/agentic_trading_system/stock/ricerca/prova_356/poi.py >> /home/user/agentic_trading_system/stock/ricerca/dati/p356/settori.log 2>&1 &

   Diario: `stock/ricerca/dati/p356/settori.log`. Finito con `SETTORI FINITI N`.

3. Dopo: `python3 .../prova_356/casi.py` (conteggi e 20 casi in `dati/p356/venti.txt`), lettura a mano, e solo se i minimi ci sono `python3 .../prova_356/prova.py`.
