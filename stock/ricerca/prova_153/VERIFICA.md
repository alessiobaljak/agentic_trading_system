# Prova 153: controllo dei dati e della 88 (23 dicembre 2026, prima dei rendimenti delle varianti)

Programmi: `scarica.py`, `controllo_dati.py`; tabella completa in `risultati/controllo_dati.md`. Regole committate (indicato dalla sessione
principale; la storia di git non è stata aperta, come chiesto). Nessun dato dopo il 31/12/2024.

## La 88 con il calendario importato: torna
V3 (T−3..T0) e V1 (T−5..T0) ricalcolate con le sue funzioni: scarto massimo con la serie salvata 1e-16 su 5.644 giorni; V3 2016-2024
4,38% l'anno sul conto, Sharpe oltre i contanti 1,00 (come il suo rapporto).

## Due fonti (Yahoo contro Alpaca, 2016-2024)
| Fondo | scarto annuo massimo | scarto medio nei giorni d'ordine | nota |
|---|---|---|---|
| IEF | 0,13 punti | 0,004 punti | pulito |
| TLT | 0,19 punti | 0,005 punti | pulito |
| SPY | 0,58 punti (2016) | 0,017 punti | dividendo di marzo 2016 mancante ad Alpaca (trappola 48); marzo 2020 fino a 2,7 punti in un giorno (trappola 43) |
| TYD | 0,02 punti | 0,084 punti (max 2,34) | totale uguale, ma il singolo giorno differisce: pochi scambi |

Yahoo è la fonte principale. Nessun giorno mancante, nessun valore vuoto, nessuna data doppia.

## TYD: limite serio per V3 e V4
Volume mediano 500-1.100 quote al giorno nel 2012-2018 (circa 20-50 mila dollari). Nei giorni d'ordine: 12 senza nessuno scambio nel
2016-2024 (49 su 216 sotto 1.000 quote) e 12 nel 2009-2015. In quei giorni il prezzo di Yahoo è vecchio e il costo dello 0,05% è ottimista.
Non tocca la V1 (versione fissata).

## Contanti
DTB3 1996-2024 (file già scaricato dalla prova 135) identico a `contanti.py` sul 2016-2024.
