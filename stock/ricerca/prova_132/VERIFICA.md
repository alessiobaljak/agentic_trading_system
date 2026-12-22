# Prova 132: verifica (22 dicembre 2026)

Comando: `python3 /home/user/agentic_trading_system/stock/ricerca/prova_132/verifiche_prova132.py`. L'ultimo giro è arrivato in fondo senza errori.
Serve il clone in `dati/options` (8,6 GB, escluso da git; `dolt clone post-no-preference/options`, Dolt 2.8.6, circa 90 secondi).
Il censimento è salvato in `dati/storia_option_chain.csv`: se lo si cancella, lo script lo rifà dai salvataggi.

Il primo giro si era fermato nella quadratura: per la primissima data la tabella non esiste prima del salvataggio. Cambiata la data di prova.

## Quadratura a mano di 3 casi veri
Metodo diverso dal censimento: righe della data nella tabella com'era subito prima e subito dopo il salvataggio (`as of`).

| Data | Salvataggio (ora, messaggio) | Righe prima | Righe dopo | Giorni di ritardo |
|---|---|---|---|---|
| 16/3/2019 | 20/4/2021 23:20, «option_chain 2019-04-01 update» | 0 | 25.586 | 766 |
| 26/3/2021 | 21/4/2021 00:01, «option_chain 2021-04-20 update» | 0 | 90.748 | 26 |
| 31/3/2023 | 1/4/2023 06:45, «option_chain 2023-03-31 update» | 0 | 87.888 | 1 |

## Totali
Righe aggiunte meno righe tolte nei 1.124 salvataggi (nessuno fallito), data per data, contro la tabella di oggi: 125.736.424 righe in
tutti e due i modi, nessuna data diversa.

## Cosa non è stato verificato
Valori delle opzioni (giustezza di prezzi, volatilità, delta), copertura per simbolo, tabella `volatility_history` (il segnale non la
usa), prezzi Alpaca, frazionamenti, simboli riusati, conti di portafoglio. Non ci sono `scarica.py`, `prova.py`, rendimenti né test sui conti.
