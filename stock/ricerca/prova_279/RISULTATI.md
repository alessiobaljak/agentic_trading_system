# Prova 279: notizie di tutto il mondo per lo SPY (GDELT). Risultati, 31 dicembre 2026

## Riepilogo
**Non passa.** La versione fissata B manca tutte e quattro le condizioni. Con i giorni efficaci mai sopra i giorni veri non cambia l'esito.
Esame intero di B: **no** (t robusto 1,58 sotto 3; probabilita' con lo sconto 0,799 sotto 0,80; anni in perdita 2018 e 2022, al massimo 1). Il 2025-2026 non si apre.

| Lettura (B, 2016-2024, 2.263 rendimenti) | Numero | Esito |
|---|---|---|
| 1. Piu' dello SPY con discesa non peggiore | 8,42% l'anno contro 14,72%; discesa -27,9% contro -32,1% | no |
| 2a. Probabilita' di Sharpe sopra lo SPY (0,45 contro 0,78) | 0,13 (0,16 coi giorni veri) | no |
| 2b. Serie differenza con lo sconto per 3 | 0,03 | no |
| 3. Segnale rimescolato: giri su 100 che passano il criterio 1 (al massimo 5) | 8 | no |
| 4. Esame intero | vedi sopra | no |

## La prova come e' scritta e scala di tempo
`REGOLE.md` (versione B fissata: tutti i 14 paesi, comprati 100% se la previsione e' positiva, venduti 100% se negativa). Scala giornaliera: ordine all'asta di apertura, solo quando la posizione cambia.

## Implementazione
`scarica.py` (lettura dei file in memoria), `calcolo.py` (stima, conto, lettura), `controllo_futuro.py` (passa), `orari.py`. Somme giornaliere in `../dati/p279/giornaliero.csv` (2 MB). Commit: non letto (vietato leggere la storia di git).
Controlli dei dati (`controlli_dati.json`): 4.292 file attesi, 6 mancanti (4 nel 2014, 1 nel 2022, 1 nel 2023; al massimo 1,1% in un anno); 149,8 GB, 395 milioni di righe, nessuna scartata; SPY senza buchi ne' prezzi incoerenti, 4 dividendi l'anno.
File pubblicati oltre le 9:00 di New York del giorno dopo: 275 nel 2013, 60 nel 2014, 26 nel 2015, **nessuno dal 2016**.

## Varianti provate
Tre: A, B, C (`varianti.csv`). Nessun'altra.

## Risultati (conto da 10.000 $, tutti i costi; Sharpe oltre i contanti, 252 giorni)
| 2016-2024 | Annuo | Finale | Discesa | Sharpe | t robusto (giorni veri) | Probabilita' con sconto (esame) | Anni in perdita | Prestito 0 (informazione) | Scarto 0,02% (informazione) |
|---|---|---|---|---|---|---|---|---|---|
| A (solo Stati Uniti) | 15,87% | 37.524 $ | -22,0% | 0,85 | 2,92 (2,55) | 0,98 | nessuno | 16,56% | 12,46% |
| **B (fissata)** | 8,42% | 20.659 $ | -27,9% | 0,45 | 1,58 (1,36) | 0,80 (0,799) | 2018, 2022 | 8,90% | 6,38% |
| C (contanti se negativa) | 12,11% | 27.920 $ | -26,2% | 0,70 | 2,30 (2,10) | 0,94 | 2018, 2022 | 12,11% | 11,07% |
| SPY comprato e tenuto | 14,72% | 34.312 $ | -32,1% | 0,78 | | | | | |

Gli anni in perdita contati col guadagno composto oltre i contanti sono gli stessi (nessuno in piu').

A, solo informazione: supera lo SPY con discesa minore, ma la probabilita' di Sharpe sopra lo SPY e' 0,59, la differenza con lo sconto 0,32, e l'esame e' no (t 2,92 sotto 3). Con scarto 0,02% per lato rende meno dello SPY (12,46%).

| Annuo / discesa | 2016-2019 | 2020-2024 | Solo 2024 |
|---|---|---|---|
| A | 18,2% / -15,9% | 14,1% / -22,0% | 19,1% / -11,7% |
| B | 4,2% / -12,5% | 11,9% / -27,9% | 26,9% / -6,2% |
| C | 10,0% / -12,8% | 13,8% / -26,2% | 27,8% / -5,4% |
| SPY | 15,0% / -19,0% | 14,5% / -32,1% | 26,7% / -9,1% |

| Anno (%) | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | 19,2 | 11,9 | 10,6 | 32,1 | 14,6 | 16,0 | 6,6 | 14,3 | 19,0 |
| B | 1,3 | 5,5 | -0,2 | 10,4 | 18,1 | 26,6 | -15,7 | 9,8 | 26,8 |
| C | 8,4 | 13,5 | -2,7 | 22,3 | 18,9 | 27,7 | -16,3 | 17,4 | 27,7 |
| SPY | 14,7 | 21,3 | -6,4 | 34,0 | 18,1 | 28,6 | -18,0 | 24,7 | 26,5 |
| Cambi di posizione A | 94 | 82 | 82 | 66 | 64 | 58 | 75 | 81 | 72 |
| Cambi di posizione B e C | 76 | 62 | 54 | 56 | 48 | 22 | 40 | 36 | 39 |

B meno A: -7,45 punti l'anno, Sharpe della serie differenza -0,40, t -1,19. Le notizie degli altri paesi non aggiungono niente.
B: comprati 85% delle sedute, venduti 15%; correlazione previsione-rendimento 0,02; segno giusto 53%; 2 sedute senza segnale. Spese 0,22 punti l'anno, prestito 486 $; margine mai sotto il minimo, nessuna chiusura forzata. 114 stime (658 righe la prima, ultima data usata 30/12/2015; 2.916 l'ultima).

## Variante migliore e sensibilita'
A e' la migliore, ma non e' la versione fissata: sceglierla adesso sarebbe scegliere dopo aver visto. Le vicine (B, C) sono nettamente peggiori.

## Anomalie e cose non verificate
Problemi Bloccanti o Alti trovati: nessuno (non c'e' stata revisione).
Non verificato: che `Last-Modified` sia la prima pubblicazione; che l'`Open` di Yahoo sia il prezzo d'asta; il riempimento vero degli ordini «opg» e la prestabilita' di SPY al passato; che le regole siano salvate in git; che GDELT non abbia cambiato metodo negli anni; una seconda esecuzione identica (i semi sono fissi). Il testo dello studio non e' stato letto.
`stock/README.md` e' cambiato durante la prova: le voci di costo riviste sono le stesse.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture scelte
In `AMBIGUITA.md` (25 punti, scritti alle 04:15 ora universale, prima di ogni rendimento).
