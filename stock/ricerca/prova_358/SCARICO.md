# Prova 358. Scarico dalla SEC (riprendibile)

Comando (riparte da dove era: salta i trimestri già fatti):

`setsid nohup python3 /home/user/agentic_trading_system/stock/ricerca/dati/p358/tmp/scarico.py > /home/user/agentic_trading_system/stock/ricerca/dati/p358/tmp/scarico.log 2>&1 &`

* Moduli 3, 4, 5 per trimestre 2016-2024 (36 file): in `dati/p358/j/` restano solo le righe J dei moduli 4, con note e dichiaranti.
* Indici trimestrali 1993-2020: restano solo le righe dei 424B4 (servono al segnale rimescolato).
* Una richiesta ogni 2 secondi, User-Agent generico. Fine quando il registro scrive «INDICI COMPLETI».
