# Prova 340: risultati

## Riepilogo
**Non misurabile con la regola scritta. Nessun rendimento calcolato.** Due controlli delle regole (caso, punto 5) non sono passati:
* casi dal 2016 al 2024 dopo i filtri: **328**, ne servono almeno 500;
* 40 casi a caso letti sul testo: **31 annunci veri** sicuri, 3 dubbi, 6 falsi; ne servono 34 (anche contando buoni i 3 dubbi si arriva a 34 solo al limite).

Esame intero: non eseguito (né «passa» né anni in perdita). Nessuna delle condizioni della lettura ha un numero. Il 2025-2026 non è stato toccato.

## La prova come è scritta
`REGOLE.md`: comprare alla chiusura della seduta dopo l'annuncio di una cedola straordinaria, vendere alla ventesima, coperti con l'IWM (V1), senza copertura (V2), uscita prima dello stacco (V3). Letture in `AMBIGUITA.md`.

## Implementazione (non ancora salvata in git)
* `scarica.py`: ricerca a testo intero della SEC e 2.948 depositi 8-K (2015-09 - 2024-12), in `dati/p340/` (46 MB). Fatto.
* `casi.py`: lettura degli annunci, casi, filtri; esito per ogni deposito in `dati/p340/casi.csv`, i casi tenuti in `casi.csv`, il campione in `campione40.csv`. Fatto.
* `dividendi.py`, `prova.py`: dividendi e conto. Scritti durante lo scarico, **mai eseguiti né verificati**.
* Seme 340. Lo scarico è stato fermato una volta dal limite di due ore e ripreso.

## Versioni provate
Nessuna eseguita. V1, V2, V3 registrate in `varianti.csv` come non eseguite.

## I casi
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Casi | 28 | 26 | 35 | 33 | 40 | 52 | 43 | 41 | 30 |

328 casi di 147 società, circa 36 l'anno contro i 120 attesi dalle regole. Circa 9 hanno un nome da società di investimento in imprese.

Perché i depositi escono (2.948 in tutto): nessun importo per azione 1.153; frase su una cedola passata 333; senza verbo di annuncio 240; già annunciata 227; cedola fuori da 1%-40% 188 (quasi tutte sotto l'1%); società senza serie di prezzi 188; scambi sotto 2 milioni 130; fusione 108; scorporo 19; prezzo sotto 5 $ 18; fondo 10; privilegiate 6.

## È la lettura dei testi che perde casi?
Poco. Due campioni da 40 fra le 450 società-periodo senza un caso tenuto: 1-2 annunci veri persi su 40, cioè circa 10-35 casi in tutto (stima a occhio, non misurata). Anche riammettendo tutte le fusioni e gli scorpori (127) e i persi si resterebbe sotto 500. Un tetto che ignora importo e testo (ogni deposito trovato vale un caso) è 1.102, o 777 senza fusioni e scorpori: quindi il limite non è impossibile per costruzione, ma fra quei depositi la gran parte sono citazioni di cedole vecchie, righe di bilancio o cedole sotto l'1%.

## Risultati per versione e per anno, sensibilità
Non calcolati.

## Anomalie e possibili errori
* La ricerca della SEC ha dato molti rifiuti 500 passeggeri; tutte le pagine mensili sono state poi lette.
* L'ora di accettazione nei depositi coincide con quella di `dati/p184/depositi.parquet` per tutti i 2.865 in comune.
* La lettura dei testi è fatta con schemi di parole: restano falsi (cedole di controllate, citazioni di cedole già pagate).
* La prova del 40 la ha letta la stessa mano che ha scritto il programma.
* Un comando è stato bloccato dal controllo sulle prove indipendenti (conteneva l'elenco dei file di git): tolto, non aggirato.

## Versioni non previste che proporrei (non eseguite)
Per riuscire a misurarla servirebbero regole nuove, scritte prima e salvate: soglia di importo più bassa o nessuna soglia di 500 casi, e lettura degli annunci fatta da un lettore migliore (per togliere cedole di controllate e citazioni). Non cambierebbe i conteggi abbastanza senza toccare anche i filtri.

## Domande aperte
1. La prova si chiude come «non misurabile», o la sessione principale vuole riscrivere le regole (prima di ogni rendimento) con un minimo di casi diverso? Con 36 casi l'anno al 10% del conto ciascuno per 20 sedute, il conto sarebbe investito in media per circa un quarto (stima: 36 x 10% x 19 / 252).

## Letture scelte
Vedi `AMBIGUITA.md`, punti 1-20.
