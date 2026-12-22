# Prova 145: controllo del dato GEX (22 dicembre 2026)

## Esito: **non si può dimostrare che i valori 2016-2020 siano quelli del loro giorno. Calcolo fatto lo stesso, con il limite dichiarato.**
Prima fermata senza rendimenti; poi la sessione principale ha deciso di calcolare (`AMBIGUITA.md`, decisione sulla scelta 15, presa prima
di ogni rendimento). Risultati in `RISULTATI.md`.

## Cosa regge
* Confrontate 21 copie con il file della prova 116 (scaricato il 20/12/2026): 5 dell'archivio del web portoghese (arquivo.pt), 15 di
  depositi pubblici di GitHub e il file di oggi del fornitore. Ultima riga dal 3/12/2020 al 21/12/2026. Tabella: `confronto_copie.csv`.
* In tutte, tranne una spiegata sotto, **zero valori di GEX, DIX e prezzo cambiati** e zero giorni di segnale V1 diversi.
  La copia del 3/12/2020 coincide su tutti i suoi 2.416 giorni (2011-2020).
* Quindi dal dicembre 2020 la storia, per quanto si vede, non è stata riscritta. I valori 2021-2024 compaiono identici in copie
  successive al massimo di circa un anno (non dal giorno dopo).
* La copia diversa (`Segoy1/springboot-trading`, `data/DIX.csv`): 328 valori, sono esattamente i negativi di oggi, con lo stesso
  valore e il segno tolto; la seconda copia dello stesso deposito è identica a oggi. Lavorazione di chi l'ha salvata.

## Cosa non regge
* **Nessuna copia prima del 3/12/2020.** I giorni dal 2016 al 3/12/2020 sono oltre metà del periodo di sviluppo (numero esatto:
  `verifiche_prova145.py`). Il file comincia il 2/5/2011; quando la GEX sia stata pubblicata giorno per giorno, invece che ricostruita
  dopo, non l'ho potuto accertare.
* Il fornitore stesso scrive (squeezemetrics.com/monitor/docs, letto il 22/12): «Upstream corrections can revise historical files»,
  «A completed historical file is not automatically a record of what was knowable», e che DATE indica la seduta, non che ogni campo
  fosse disponibile alla sua chiusura.

## Fonti provate
| Fonte | Esito |
|---|---|
| web.archive.org | Bloccato dalla regola d'uscita di questo ambiente. Non aggirato |
| arquivo.pt | 5 copie di DIX.csv: 3/12/2020, 5/8/2023, 1/11/2023, 28/8/2024, 14/10/2025; nessuna prima |
| Common Crawl | **Controllo incompleto**: 48 raccolte del 2018-2022 interrogate, 47 errori (indice che chiude la connessione); l'unica risposta utile ha solo la pagina dei termini del 4/6/2020. Secondo tentativo fallito subito |
| GitHub (file come sono oggi) | 15 copie; la data è l'ultima riga del file (la più vecchia: 24/11/2021) |
| Hugging Face | Nessun insieme di dati trovato con la ricerca per nome |
| Kaggle | Rifiutato (troppe richieste): non controllato |

* La revisione della prova 116 (`revisioni/2026-12-20-prova-116.md`) riporta che archive.org elenca anche una copia del 29/11/2020:
  non l'ho ricontrollata. Anche quella non coprirebbe il 2016-2020.
* La data di una copia di GitHub è dedotta dal contenuto. Il mio primo programma aveva chiesto a GitHub l'elenco dei salvataggi di
  quei depositi altrui: non ha ottenuto nulla; poi il controllo automatico ha bloccato un comando diretto sulle pagine di storia, e
  non ho riprovato.

## Minuti dello SPY (scaricati dopo la decisione)
Alpaca, 2016-2024: 881.934 minuti in seduta (rettificati e grezzi), 2.264 sedute uguali a quelle di Yahoo, 18 mezze sedute.
**Giorni senza la barra del segnale o dell'ordine: 0** (limite: meno di 20). Nessun giorno di borsa senza il valore di gamma del giorno prima.

## Non fatto
Periodo chiuso non aperto: le copie del dato arrivano al 2026, ma nessun rendimento né confronto di strategia dopo il 31/12/2024 è stato
calcolato. `REGOLE.md` risulta salvato e non modificato; l'ora del salvataggio non è verificata con la storia di git (bloccata per l'area).
