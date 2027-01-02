# Prova 364: scarichi (riprendibili)

Dati in `stock/ricerca/dati/p364/`. Alpaca: solo lettura dei dati storici, al massimo una richiesta ogni 1,6 secondi. Nessun dato dopo il 31/12/2024.

1. Barre e indicatori, un file `anno_AAAA.parquet` per anno (gli anni già scritti si saltano; per rifarne uno si cancella il suo file):
   `setsid nohup python3 /home/user/agentic_trading_system/stock/ricerca/prova_364/prepara.py > /home/user/agentic_trading_system/stock/ricerca/dati/p364/prepara.log 2>&1 &`
   Finito quando il registro del lavoro scrive `FINITO`.
2. Dopo `conta.py` (che scrive i casi in `tmp/`): barre al minuto dei riempimenti, aste d'apertura delle ricompre, frazionamenti attorno ai salti. Riprendibile (le righe già scritte si saltano):
   `setsid nohup python3 /home/user/agentic_trading_system/stock/ricerca/prova_364/minuti.py > /home/user/agentic_trading_system/stock/ricerca/dati/p364/minuti.log 2>&1 &`
   Finito quando il registro del lavoro scrive `FINITO`.
