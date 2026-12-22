# Prova 130: verifica (22 dicembre 2026)

Comando: `python3 /home/user/agentic_trading_system/stock/ricerca/prova_130/verifiche_prova130.py`. Girato fino in fondo senza errori.
Serve il clone in `dati/earnings` e lo strumento in `dati/strumento` (circa 2 GB, esclusi da git):
`dolt clone post-no-preference/earnings earnings` dentro `dati/` (usato Dolt 2.8.6).

## Quadratura a mano di 3 casi veri
Metodo diverso dal censimento: si conta la tabella com'era subito prima e subito dopo il salvataggio (`AS OF`).

| Fotografia | Salvataggio (ora, messaggio) | Righe prima | Righe dopo | Giorni di ritardo |
|---|---|---|---|---|
| 6/2/2018 | 21/4/2021 01:42, «eps_estimate 2018-12-31 update» | 0 | 2.552 | 1.170 |
| 10/1/2021 | 21/4/2021 02:11, «eps_estimate 2021-12-31 update» | 0 | 15.248 | 101 |
| 5/3/2023 | 6/3/2023 04:29, «eps_estimate 2023-03-05 update» | 0 | 16.636 | 1 |

I tre casi coincidono con il censimento. Il primo salvataggio dell'archivio è del 21/4/2021 («Initialize data repository»): nessuna
fotografia precedente può risultare salvata nel suo giorno.

## Correzione del 18/5/2022 sul voto
Unione riga per riga prima e dopo: 888.080 righe, 0 valori diversi (cambia solo il nome della colonna).

## Cosa non è stato verificato
Valori delle stime, prezzi, frazionamenti, conti di portafoglio: nessun conto è stato scritto perché la prova si è fermata prima. Non ci
sono quindi `scarica.py`, `prova.py`, `risultati/rendimenti_giornalieri.csv` né test sui conti.
