# Prova 136: controllo dei dati e dei conti (22 dicembre 2026)

## Come si ripete
Dalla radice: `python3 -m stock.ricerca.prova_136.scarica` (barre), `... .universo` (correzioni, controllo con Yahoo, selezione),
`... .prova` (varianti), `... .chiuso_2025_2026`; verifiche: `python3 -m pytest stock/ricerca/prova_136/verifiche_prova136.py -q`.

## Primo passo delle regole: le società uscite
Ci sono. Quota dell'universo di dicembre che oggi non è più quotata con lo stesso simbolo (`risultati/societa_uscite.csv`):
2016 43% (664 su 1.538), 2017 43%, 2018 39%, 2019 36%, 2020 35%, 2021 31%, 2022 25%, 2023 21%. Fra i 30 scelti: da 4 a 24 per finestra.
Nessuno dei 240 titoli di V1 sparisce dentro la finestra di gennaio.

Limiti: l'elenco dei simboli unisce Alpaca, DoltHub e le operazioni societarie; non esiste una fonte indipendente con cui contare
quante società mancano. I fondi chiusi (Yahoo) sono quasi solo i vivi: 69 con dati.

## Errori trovati nei dati e come sono trattati
Ogni caso, uno per uno, è in `risultati/errori_dati.csv` (sviluppo, 698 righe senza doppioni di finestra) e
`risultati/chiuso_2025_2026_errori_dati.csv`. Tutte le correzioni sono state decise guardando nomi e perdite dell'anno, **prima** di
calcolare qualunque rendimento in finestra.

| Caso | Regola applicata | Esempi |
|---|---|---|
| Rettifica di Alpaca senza salto nel prezzo (scorporo registrato come raggruppamento) | si usa il movimento non rettificato | LILA 21/6/2016 (-88% rettificato, -2% vero), BIP 31/3/2020 (-90% contro -9%), BEP 30/7/2020 |
| Rettifica con la data sbagliata | spostata sul giorno del salto | HK 9/9/2016 -> 12/9/2016 |
| Frazionamento non in elenco ma rettificato | si tiene la rettifica | MR 1/3/2019 |
| Differenza con Yahoo oltre il 10% sullo stesso titolo | si usa Yahoo | STNG e CXW marzo 2020, LILA gennaio 2018 |
| Due società sullo stesso simbolo (titolo «quando emesso» nell'anno) | escluso | ARNC 2020 e altri |
| Oltre 60 giorni senza scambi nell'anno | escluso | 5 casi |
| Rettifica non risolvibile | escluso | 2 casi |
| Fondi chiusi non riconosciuti dal nome generico (Tortoise, Kayne Anderson, Nuveen...) | esclusi dall'universo | TYG 2020 |
| Scorpori in elenco | si aggiunge il valore delle azioni ricevute | vari |
| Movimento oltre -45% o +80% senza operazione | tenuto e scritto | 622 righe: quasi tutte notizie vere |

Gli scorpori **non** in elenco (MTW 2016, NC 2017) sono presi solo se Yahoo ha la serie.

## Controllo indipendente dei titoli scelti
* Sviluppo, finestre di dicembre: per 115 dei 240 titoli Yahoo ha la stessa serie, e il rendimento in finestra coincide entro 2 punti
  in tutti e 115. Gli altri 125 sono quasi tutti società uscite: **non verificabili** con una seconda fonte. Solo 3 dei 125 hanno il
  simbolo attivo oggi (AAC, RUBI, NINE: simbolo riusato).
* Movimenti grandi non verificati fra i titoli scelti: guardati per nome, sono notizie di studi clinici, risultati e crollo del petrolio
  del 2020. Il giudizio è mio, non di una seconda fonte.
* Periodo chiuso: 27 dei 30 confrontati con Yahoo (perdita dell'anno e rendimento in finestra), nessuna differenza; SMLR, ETHZ e GAMB
  non ci sono. Durante lo scarico del periodo chiuso Yahoo ha limitato le richieste: CCRN, GAMB, WEAV, SMLR, ETHZ sono rimasti senza
  controllo nel programma.

## Quadratura a mano (nel file delle verifiche, con richieste nuove ad Alpaca)
| Caso | Cosa si rifà |
|---|---|
| TREE 2022 (vivo), WPG 2020 (uscito), EAR 2021, CEMP 2016 | perdita dell'anno e rendimento in finestra entro 0,5 punti |
| Ogni finestra di V1 | conto = SPY + 50% titoli - debito - costi, entro 0,25 punti |
| Fuori dalle finestre | V1 uguale allo SPY |
| Selezione di dicembre 2018 e 2022 | stessi 30 titoli tagliando i dati al sesto ultimo giorno (nessuno sguardo avanti) |

## Errore mio trovato e corretto
Nel primo giro lo SPY, dopo ogni ribilancio, restava al 100% del conto **più** il costo del ribilancio (un debito di pochi milionesimi).
La discesa di V1 risultava peggiore di quella dello SPY di 0,00009 punti e il criterio diceva «no». Le due discese sono lo stesso
episodio (19/2-23/3/2020, nessun titolo in portafoglio). Corretto: le discese coincidono fino alla settima cifra. Le righe del primo giro
restano in `varianti.csv` e in `risultati/riepilogo_primo_giro_contabilita_errata.csv`. Ho aggiunto anche il confronto delle discese al
centesimo di punto, che dopo la correzione non cambia nessun esito.
