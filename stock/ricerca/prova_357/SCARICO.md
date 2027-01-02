# Prova 357: gli scarichi lunghi

Tutti riprendibili: ciò che è già scritto in `stock/ricerca/dati/p357/tmp/` non si richiede.

## Riconteggio dei casi (indici SEC, moduli 3/4/5, barre grezze, frasi dei bilanci)
```
setsid nohup python3 /home/user/agentic_trading_system/stock/ricerca/dati/p357/tmp/r_conta.py >> /home/user/agentic_trading_system/stock/ricerca/dati/p357/tmp/r_conta.log 2>&1 &
```
Finito quando il file `r_conta.log` termina con `FINITO`. SEC: 1 richiesta ogni 2 secondi; Alpaca: al massimo 27 al minuto.
