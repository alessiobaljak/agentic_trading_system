# Prova 232: lo stesso giorno della settimana fra azioni (30 dicembre 2026)

## Riepilogo
**Non promettente. Esame intero: no.** Della lettura scritta prima (sulla V1) passa solo il punto 3. Serie dal 3 gennaio 2017 al 31 dicembre 2024 (2012 giorni), conto di 10.000 $. Niente dal 2025 in poi.

## La prova come è scritta
Vedi `REGOLE.md`: «Conto di 10.000 $. SPY sempre tenuto al 100%, più 40% comprato nelle 25 azioni con il segnale più alto e 40% venduto allo scoperto nelle 25 più basse». Scala: giornaliera, entrata e uscita alle aste di chiusura.

## Implementazione
`scarica.py`, `dati.py`, `conto.py`, `prova.py`, `controllo.py`; risultati in `risultati/`; letture in `AMBIGUITA.md` (con l'elenco dei costi); dati in `stock/ricerca/dati/p232/`. Seme 232. Niente è salvato in git.

## Varianti provate
Tre (V1 fissata, V2, V3), tutte in `varianti.csv`. In più, solo come informazione: scarto 0,02% sulle azioni, 25+25 senza SPY, 100 rimescolamenti.

## Risultati
| | SPY | V1 | V2 | V3 |
|---|---|---|---|---|
| Rendimento annuo composto | 14,72% | 4,69% | 4,25% | 8,84% |
| Discesa più grande | -33,7% | -38,0% | -42,1% | -29,2% |
| Sharpe oltre gli interessi | 0,72 | 0,22 | 0,20 | 0,43 |
| 10.000 $ diventano | 29.934 | 14.419 | 13.942 | 19.662 |
| t robusto | | 0,72 | 0,63 | 1,45 |
| Probabilità con lo sconto per 3 | | 0,63 | 0,60 | 0,815 |
| Probabilità di battere lo SPY (Sharpe) | | 0,053 | 0,051 | 0,161 |
| Probabilità della differenza, scontata | | 0,000 | 0,000 | 0,014 |
| Anni in perdita (esame e composti, uguali) | | 2018, 2020, 2022 | 2018, 2020, 2022 | 2018, 2022 |

Lettura sulla V1: 1) criterio del proprietario **no**; 2) due probabilità **no** (0,053 e 0,000); 3) rimescolato **sì** (0 giri su 100 passano il criterio 1); 4) esame intero **no**.
Il punto 3 non è un merito del segnale: tutti i 100 rimescolamenti rendono più della V1 (mediana 9,09% l'anno, massimo 12,05%, contro 4,69%).

V1 per anno (conto): 2017 +12,5; 2018 -11,8; 2019 +20,6; 2020 -6,6; 2021 +30,6; 2022 -30,8; 2023 +11,5; 2024 +27,9 (%).

Posizioni e costi della V1 (percentuali del conto, medie): aperte 18,9 lunghe e 20,7 corte; non aperte perché il titolo costa più di 160 $ 6,1 e 4,3; lordo vero 25,5% comprato e 28,3% scoperto (non 40%). Scambiato al giorno 94%. Contributi annui: lunghi +4,37, corti -7,02; spese sulle azioni 3,82, debito 1,79, prestito 0,85, SPY 0,02.

Costo medio: circa 6,5 punti l'anno in tutto. Margine massimo richiesto 59% del conto: nessuna chiusura forzata. Giorno peggiore -7,5%.

## Informazioni accanto
| | V1 | V2 | V3 |
|---|---|---|---|
| Con scarto 0,02% per lato: annuo / discesa | -0,14% / -40,6% | -0,83% / -46,3% | 3,96% / -31,6% |
| 25+25 senza SPY: annuo / discesa | -7,50% / -50,6% | -7,55% / -53,8% | -3,79% / -35,2% |
| 25+25 senza SPY: Sharpe / beta sullo SPY | -0,75 / -0,14 | -0,87 / -0,05 | -0,34 / -0,11 |
| 25+25 lordo prima delle spese, annuo | -2,65% | -2,59% | +1,27% |

## Variante migliore e vicine
V3 è la migliore, ma non passa: rende 5,9 punti meno dello SPY, t 1,45, due anni in perdita, e la sua parte 25+25 perde dopo le spese.

## Controlli e anomalie
* Dati: 500 azioni ogni mese, 1020 serie in tutto, nessun giorno senza barre, barra mancante 0,12% dentro l'universo, nessun sospetto di rettifica fuori elenco (`controllo_dati.json`).
* Rifacimento a parte di 5 giorni della V1 (segnale, quote, lordo, guadagno dei due lati): identico. Non rifà le spese né il legame con le società.
* Aste mancanti 32, barre mancanti 13, posizioni senza più prezzi 11, su 79.707.
* Le società estere (senza moduli degli amministratori alla SEC) restano fuori: conseguenza della regola sul legame.
* Il controllo delle aree ha fermato tre comandi per una lettura sbagliata (nome relativo, variabile `$P`, parola `for`). I primi due riscritti con percorsi assoluti interi nello stesso strumento; il terzo (più tentativi nello scarico) lasciato perdere.
* Nella cartella c'erano tre file non miei (`conta_sec.py`, `prova_notizie.py`, `prova_scambi.py`): lette solo le prime righe, non toccati.

## Non verificato
Se ogni titolo si poteva vendere allo scoperto quel giorno; quanto cambia calcolare le quote sul prezzo prima dell'asta; esecuzione vera degli ordini «cls»; che le serie delle società uscite siano tutte presenti; il commit delle regole (git vietato); nessun revisore.

## Varianti non previste che proporrei
Nessuna. Rovesciare il segno o alzare la quota a titolo sarebbe una scelta fatta dopo aver visto il risultato.

## Domande aperte
Nessuna.
