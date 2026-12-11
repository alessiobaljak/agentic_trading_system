# Cosa serve dal proprietario (azioni), con cosa sblocca

Lista corta, aggiornata dalla sessione «trading stock». L'ultima riga fatta si toglie.

| # | Cosa | Dove | Cosa sblocca |
|---|---|---|---|
| 1 | **Chiavi nuove del conto demo Alpaca** (paper): «API Key ID» e «Secret Key» | solo sulla macchina, nel file `/etc/trading-stock/alpaca.env` (passi in `servizio/INSTALLARE.md`); mai in chat né nel repository | il servizio vede il conto demo; i dati di Alpaca dal 2016 |
| 2 | **Una chiave Firebase solo per le azioni** (un nuovo account di servizio nella console di Firebase, file JSON) | solo sulla macchina, fuori dal repository: lo script lo copia in `/etc/trading-stock/` | il servizio scrive i numeri del demo in dashboard sotto `/azioni` |
| 3 | **Installare il servizio** (copiare 2 file e lanciare 4 comandi) e dare l'ok all'accensione | macchina Hetzner, passi in `servizio/INSTALLARE.md` | il demo azioni gira da solo, giorno e notte, senza dipendere da una sessione |
| 4 | **La cassetta delle richieste per le azioni**: la attiva la sessione crypto; lei e il proprietario copiano sulla macchina la lista dei comandi permessi `servizio/lista_comandi_stock.example` | macchina | la sessione azioni legge lo stato del suo servizio da sola |
