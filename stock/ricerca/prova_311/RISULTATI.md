# Prova 311: società che si sciolgono e restituiscono i soldi ai soci

31 dicembre 2026. **La prova è chiusa: non misurabile.** Dopo la seconda e ultima ricerca («Nota della sessione» in `REGOLE.md`) i casi sono 15, meno dei 20 chiesti. Nessun rendimento calcolato.
**Esame intero: no** (non eseguito: troppo pochi casi; nessun anno e nessuna condizione misurati). Il 2025-2026 non è stato guardato.

## La prova come è scritta
`REGOLE.md`: «Attesi 30-60 casi; sotto 20 la prova si ferma come non misurabile»; la nota aggiunge la frase «plan of liquidation» e nient'altro.

## Il conteggio
| Passo | Prima ricerca (due frasi) | Con la terza frase |
|---|---|---|
| Documenti / società trovati, 2016-2024 | 3.557 / 1.229 | 4.952 / 1.650 |
| Tolte: società veicolo / senza codice di settore | 294 / 30 | 309 / 117 |
| Restano / con una serie di prezzi | 905 / 775 | 1.224 / 1.009 |
| Con prezzo e scambi richiesti in almeno una data (documenti letti) | 676 (2.385) | 869 (3.178) |
| Con il piano nei primi 30.000 caratteri | 18 | 24 |
| Che chiedono davvero di approvarlo (`scelte.csv`) | 15 | 18 |
| **Con prezzo e scambi al primo documento (casi di V1 e V2)** | 13 | **15** (14 senza Sohu, che non restituisce contanti) |
| Casi di V3 (dal documento definitivo) | 11 | 13 |

Casi per anno (V1): 2016 1, 2017 0, 2018 1, 2019 2, 2020 1, 2021 1, 2022 1, 2023 1, 2024 7.
La terza frase aggiunge in V1 Equity Commonwealth e New York REIT. Altaba è lasciata fuori perché è registrata come fondo (con lei 16).
Anche accettando tutte le 24 società con un accenno, col filtro di prezzo si arriva al massimo a 19: sotto 20 in ogni lettura.

## Implementazione
`comune.py`, `cerca.py`, `candidati.py`, `leggi.py`, `segna.py`, `conta.py`. Non salvati in git. La prima ricerca resta in `scelte_due_frasi.csv` e nei file `*_due_frasi.parquet`. `motore.py` e `dati.py` sono scritti ma **mai eseguiti né controllati**.
Testi dei documenti in `stock/ricerca/dati/p311/` (65 MB). Si rifà con gli stessi comandi, nell'ordine sopra.

## Versioni
Tre, nessuna eseguita; registrate in `varianti.csv` una volta per ricerca (sei righe, in sola aggiunta).

## Risultati per versione e per anno, sensibilità
Non ci sono.

## Anomalie e possibili errori
* Il tetto di 80 società delle regole contava la presenza della frase ovunque, non la proposta ai soci: quasi sempre è una clausola di cambio di controllo nei compensi.
* La serie di prezzi non c'è per 215 società: non ho controllato se fra loro ci sono scioglimenti veri.
* Serie legate a società e prezzi: nessun errore visto, ma non controllati caso per caso.

## Versioni non previste che proporrei (non eseguite)
Nessuna: la nota dice che questa era l'ultima aggiunta.

## Cosa non è verificato
Il controllo a mano delle somme restituite (10 casi) non è stato fatto. Le operazioni societarie di Alpaca non sono state scaricate. La lettura a mano è di una sola persona e solo sulle società segnate.

## Domande aperte
Nessuna.

## Letture scelte
In `AMBIGUITA.md`.
