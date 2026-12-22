# Verifica della prova 137 (22 dicembre 2026)
Controlli: `python3 -m stock.ricerca.prova_137.verifiche_prova137` (27 su 27). Letture: `AMBIGUITA.md` (nessuna fermava la prova).

## Dati
* GLD 18/11/2004 - 31/12/2024, 5.063 giorni; IAU dal 28/1/2005; nessun valore mancante, nessun prezzo nullo, aperture e chiusure dentro minimo e massimo.
* Distribuzioni nulle (prezzo rettificato = prezzo). GLD senza frazionamenti; IAU ha il raggruppamento del 2021, corretto da Yahoo (contro Alpaca non rettificata differisce prima di quella data; contro Alpaca rettificata 2 aperture e 1 chiusura oltre 0,2%).
* GLD, Yahoo contro Alpaca 2016-2024 (2.264 giorni, nessuno mancante): 5 aperture oltre 0,2% (2016-08-12 -1,12%; 2016-10-10 -0,35%; 2017-10-30 -0,45%; 2017-12-05 -0,28%; 2020-01-23 +0,24%), 2 chiusure (2020-03-12 -1,76%; 2020-03-16 +2,97%). Notte lorda annua: Yahoo 10,84%, Alpaca 11,17%.

## Quadratura a mano su 3 giorni veri (costo 0,02%, tassa SEC 0,00206%, debito 6,75%/360 per 3 notti)
Notte g = apertura / chiusura precedente - 1. V1 = g - 0,0002 - (1+g) x 0,0002206 - 0,0002 x 0,0675/360 x 3.

| Giorno | GLD chiusura prima, apertura | SPY chiusura prima, apertura, chiusura | V1 | V4 |
|---|---|---|---|---|
| 18/6/2018 | 121,34 / 121,35 | 244,757 / 243,309 / 244,254 | -0,0338% | -0,2960% |
| 16/3/2020 | 143,28 / 137,56 | 244,882 / 219,296 / 218,086 | -4,0334% | -15,0322% |
| 15/4/2024 | 216,89 / 217,94 | 496,199 / 500,356 / 489,983 | +0,4419% | -0,8673% |

Esempio 15/4/2024, V1: g = 217,94/216,89 - 1 = 0,4841%; meno 0,0200% di acquisto, meno 0,0222% di vendita: 0,4419%. I conti rifatti coincidono con la serie entro 1e-9. Per la V4 solo il peso dello SPY prima del ribilancio si ricava dal rendimento del giorno precedente della serie.

## Altri controlli
Nessun giorno dopo il 31/12/2024; serie identiche tagliando i dati al 30/6/2020 (nessuno sguardo avanti); segnale della V5 da t-2; V1 senza costi = notte di GLD; notte più giorno = GLD tenuto; costi della V1 10,6% l'anno; contanti tolti una volta sola; V6 rifatta a parte con le quote; registro completo (le 7 righe in errore del primo giro sono rifatte nel secondo).
