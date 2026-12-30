# Prova 257: ferma al secondo controllo a mano, non concluso (30 dicembre 2026)

**Nessun rendimento è stato calcolato.** Né promettente né bocciata, e non ancora «non misurabile». Il periodo dal 2025 non è stato toccato.

## Riepilogo
* Dato corretto come nelle regole; conteggio superato: mediana 23 società col segnale al mese (minimo 10, massimo 45), universo mediano 1.509.
* Controllo dei 20 casi: 19 letti, **2 sbagliati**, 1 non letto (Flex). Soglia: più di 2. `CONTROLLO_MANO_20.md`.
* Il passo su Flex è stato fermato dal controllo delle aree e non è stato rifatto per altra strada (`AMBIGUITA.md`, punto 32).
* Il primo controllo (10 casi, 6 segnali falsi) è in `CONTROLLO_MANO.md`.

## La prova come è scritta
`REGOLE.md`, compresa la sezione «Correzione del dato, prima di ogni rendimento». Ricambio mensile.

## Implementazione
`scarica_cassa.py`, `scarica_prezzi.py`, `dati.py`, `controllo_20.py`, `conto.py` (conto, spese, rimescolato, esame: **scritto, mai lanciato sui dati veri**; prova del codice su prezzi inventati riuscita). Niente salvato in git.

## Come riprendere
1. Qualcuno legge il bilancio di Flex al 31 marzo 2019 (documento principale, non l'allegato): https://www.sec.gov/Archives/edgar/data/866374/000086637419000006/
2. Se cassa più titoli negoziabili è sotto 2.971 milioni, il controllo è superato (2 su 20): scrivere `CONTROLLO_SUPERATO.txt`, poi `python3 -m stock.ricerca.prova_257.dati` e `python3 -m stock.ricerca.prova_257.conto`.
3. Se è da 2.971 in su, gli sbagliati sono 3: la prova resta «non misurabile».

## Società col segnale senza una serie di prezzi (media a fine mese; `senza_prezzi.csv`)
| Anno | Col segnale | Senza prezzi | Società nell'anno | Mai con prezzi |
|---|---|---|---|---|
| 2016 | 886 | 677 | 1.506 | 1.100 |
| 2017 | 829 | 580 | 1.374 | 914 |
| 2018 | 804 | 537 | 1.350 | 848 |
| 2019 | 813 | 526 | 1.335 | 815 |
| 2020 | 746 | 473 | 1.252 | 727 |
| 2021 | 614 | 416 | 1.105 | 631 |
| 2022 | 788 | 413 | 1.374 | 633 |
| 2023 | 820 | 341 | 1.376 | 516 |
| 2024 | 701 | 279 | 1.189 | 428 |

Senza prezzo non si sa se avrebbero passato i filtri (molte sono fuori borsa), né quante siano uscite dalla borsa.

## Varianti
Tre scritte, nessuna calcolata (`varianti.csv`).

## Problemi
* **Bloccante**: controllo dei 20 casi non concluso.
* **Alto**: anche con le voci corrette restano casi sbagliati (voce «Investments» senza altro nome; voce a breve assente dai file della SEC). Due su 19.
* **Alto**: quota grande di società col segnale senza prezzi (tabella sopra).

## Anomalie minori
82 righe con un numero di azioni sbagliato (valore oltre 4.000 miliardi), nessuna col segnale. `correggi()` ha reso neutri 45 giorni.

## Varianti non previste che proporrei
Nessuna: le regole dicono di non aggiungere altre voci.

## Domande aperte
1. Chi legge il bilancio di Flex (caso 9), o si autorizza a ripetere il comando fermato dal controllo delle aree?

## Non verificato
Flex; il conto e l'esame sui dati veri; la storia di git.

## Letture scelte
Tutte in `AMBIGUITA.md`.
