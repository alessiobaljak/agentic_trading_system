# Cosa serve dal proprietario (azioni), con cosa sblocca

Lista corta, aggiornata dalla sessione «trading stock». L'ultima riga fatta si toglie.

| # | Cosa | Dove | Cosa sblocca |
|---|---|---|---|
| 4 | **La cassetta delle richieste per le azioni**: la attiva la sessione crypto; lei e il proprietario copiano sulla macchina la lista dei comandi permessi `servizio/lista_comandi_stock.example` | macchina | la sessione azioni legge lo stato del suo servizio da sola |
| 5 | ~~FATTO (verificato il 20/12: il secondo conto risponde su paper-api)~~ **Le stesse due chiavi del secondo conto demo anche per `paper-api.alpaca.markets`** (impostazioni dell'ambiente cloud → Network secrets: due voci, `APCA-API-KEY-ID` e `APCA-API-SECRET-KEY`) | ambiente cloud | l'elenco di tutte le azioni, anche uscite dalla borsa: le prove sulle azioni singole senza guardare solo le sopravvissute |
| 6 | **Il Senato per la prova sul Congresso**: il sito delle dichiarazioni del Senato chiede di accettare un accordo, che non si può automatizzare; servirebbe un'esportazione fatta da te | efdsearch.senate.gov | la prova sul Congresso anche con il Senato |
| 7 | **La chiave gratuita di FRED** (19/12: «si se serve»; ora serve): registrazione gratuita su fred.stlouisfed.org, poi «API Keys» → nuova chiave; salvarla come variabile d'ambiente `FRED_API_KEY` nelle impostazioni dell'ambiente cloud (mai in chat). Il servizio ufficiale `api.stlouisfed.org` risponde da qui (400 «manca la chiave»), mentre il file `fredgraph.csv` risponde 403 dal 19/12 | impostazioni dell'ambiente cloud → variabili | il dato di FRED torna per la 56 sul secondo demo e per 56, 60, 88 e 96 nel paper (oggi ferme) |
| 8 | **Leva 2 sul secondo demo** (21/12: «Prepara demo leva 2»): pronta e approvata dal revisore (`revisioni/2026-12-21-leva-2.md`); ogni strategia investe fino a 2 volte i suoi 10.000 $, prestito finto al 6,75% tolto dal programma; serve solo il sì per accenderla dal giro dopo | risposta in chat | sul passato 16,9% l'anno contro 14,7% dello SPY (discesa −29,3% contro −33,7%), `ricerca/prova_118/risultati/demo_cinque_leva2.csv` |
| 9 | **Controllare su Alpaca il primo demo**: la vendita delle 42 SPY della regola sul VIX del 18/12 (da qui non si vede) | app di Alpaca | sapere se la regola sul VIX ha eseguito |
