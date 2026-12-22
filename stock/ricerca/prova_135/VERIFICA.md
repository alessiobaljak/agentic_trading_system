# Prova 135: verifica

Comando: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider stock/ricerca/prova_135/verifiche_prova135.py`.
Esito del 22 dicembre 2026: **7 superate, 0 fallite** (solo avvisi di libreria).

## Controllo dei dati
Vedi `AMBIGUITA.md` (fonti, limite delle date effettive, filtro a una data al mese, confronto con la regola dell'ufficio del lavoro e con
le riunioni della prova 17). Nessuna serie oltre il 31/12/2024; l'elenco ALFRED è tagliato al 2024; il periodo chiuso non è aperto.

## Quadratura a mano (dai file Yahoo grezzi, aritmetica per esteso)
| Giorno | Caso | Controllato |
|---|---|---|
| 12 e 13/6/2018 | prezzi e banca centrale in giorni consecutivi | V2: un solo acquisto, una sola vendita, due notti di interesse |
| 10/11/2022 | prezzi al consumo | V1, V2 e V6 |
| 13/2/2024 | prezzi, giorno negativo | V2 |
| 18/3/2020 | riunione cancellata | V2 = SPY, V1 = contanti |
| tutti i giorni d dopo una festa | più notti di interesse | V2 |

In più V2 è rifatta per intero con un ciclo separato (2.264 giorni): stessi rendimenti, stesso annuo e stessa discesa del riepilogo.

## Cosa non è verificato
Il calendario pubblicato in anticipo dall'ufficio del lavoro (non leggibile); i costi veri delle aste sul conto demo; la revisione
indipendente (non richiesta, la prova non passa).
