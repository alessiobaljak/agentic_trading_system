# Prova 215: risultati (3 gennaio 2017 - 31 dicembre 2024)

## Riepilogo
**La versione fissata V1 non passa.** Rende più dello SPY (268% contro 198%, 17,7% contro 14,7% l'anno), ma la discesa peggiore è
più profonda (-34,19% contro -33,79%), la probabilità di battere lo SPY in Sharpe è 0,53 (serve 0,80) e l'esame intero non passa
(anni 2018 e 2022 negativi oltre i contanti, t robusto 2,19). Il periodo 2025-2026 non è stato visto.

## La prova come è scritta
`REGOLE.md` (non modificato). Scala di tempo: giorni di borsa; aste di chiusura E-5 ed E+3. Le scelte di lettura sono in `AMBIGUITA.md`
(17 punti, con l'ora, prima di ogni rendimento).

## Implementazione
`comune.py`, `mensili.py` (vaglio dei simboli), `giornaliere.py`, `sec.py`, `prova.py` (`controlli` e `corri`). Seme 215000.
Commit: nessuno (nessun salvataggio in git per questo incarico). Dati nuovi in `stock/ricerca/dati/p215/` (44 MB).

## Versioni provate
Due: V1 (fissata) e V2, registrate in `varianti.csv`, con accanto le righe informative «con scarto» (0,02% / 0,05% per lato).

## Risultati
| | eventi | rendimento totale | l'anno | discesa peggiore | Sharpe | quota media fuori da SPY |
|---|---|---|---|---|---|---|
| V1 | 4.795 | 268% | 17,7% | -34,2% | 0,853 | 44% |
| V1 con scarto | 4.795 | 227% | 16,0% | -34,3% | 0,785 | 44% |
| V2 | 14.525 | 231% | 16,2% | -33,6% | 0,876 | 42% |
| V2 con scarto | 14.525 | 196% | 14,6% | -33,8% | 0,803 | 42% |
| SPY | | 198% | 14,7% | -33,8% | 0,849 | |

(Sharpe della tabella: senza togliere i contanti, 252 giorni l'anno.) Spese del motore: 0,0043 $ per azione, tassa SEC e FINRA.

### Lettura, condizione per condizione
| Condizione | Numero | Esito |
|---|---|---|
| 1. più rendimento dello SPY e discesa non superiore | 268% contro 198%; -34,19% contro -33,79% | no |
| 2a. probabilità di battere lo SPY in Sharpe | 0,529 | no |
| 2b. probabilità della differenza, sconto per 2 versioni | 0,826 | sì |
| 3. rimescolato: giri che passano il punto 1 | 5 su 100 (al massimo 5) | sì, al limite |

Sul rimescolato: 30 giri su 100 rendono più dello SPY; rendimento totale mediano 186%, da 124% a 272%.

### Esame intero (oltre i contanti)
| | t robusto (65 ritardi) | probabilità con sconto | anni negativi | differenza: t robusto |
|---|---|---|---|---|
| V1 | 2,19 (2,33) | 0,98 | 2018, 2022 | 0,99 |
| V2 | 2,29 (2,57) | 0,98 | 2018, 2022 | 0,88 |

| Anno | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| V1 | 19,3 | -12,5 | 33,6 | 58,3 | 12,5 | -20,6 | 24,7 | 49,6 |
| V2 | 13,7 | -11,5 | 39,7 | 32,7 | 20,5 | -15,1 | 25,5 | 38,1 |
| SPY | 21,7 | -5,0 | 31,1 | 18,5 | 28,6 | -18,2 | 26,2 | 24,9 |

(per cento, con i contanti dentro)

| Eventi | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| V1 | 593 | 619 | 611 | 586 | 582 | 594 | 595 | 615 |
| V2 | 1.825 | 1.845 | 1.819 | 1.751 | 1.730 | 1.831 | 1.854 | 1.870 |

Attesi 15.536; saltati perché già depositati 929, senza barra all'entrata 82. V1: 27 entrate saltate e 786 ridotte perché lo SPY non
bastava; quota fuori da SPY fino al 100%.

## Versione migliore e vicine
Nessuna passa. V2 ha meno discesa e meno rendimento di V1; non è la versione fissata e non cambia la lettura.

## Anomalie, problemi di dati e concentrazione
* **Alto**: `legame.attacca()` non riconosce alcune società grandi (per esempio EQR, AET, CBS/VIAC, SIVB, MON): restano fuori
  dall'universo, circa lo 0,6% dei mesi-società (stima dal conto dei nomi senza legame). Fra queste ci sono società poi uscite.
* **Medio**: le barre già in casa sono state scaricate senza indicare la data del simbolo (`asof`): un simbolo riusato può nascondere
  la società vecchia. Non controllato.
* **Medio**: DD e DOW hanno gli stessi prezzi in 8 mesi (stessa serie contata due volte); simili IQV/Q e LOGC/WISH.
* MSGS senza barre corrette scaricate. 18 uscite senza barra (uscita all'ultimo prezzo).
* Il guadagno è concentrato: guadagno medio per evento sopra lo SPY 0,20% (V2 0,08%); la somma dei 10 titoli migliori (9,72) supera
  la somma di tutti gli eventi (9,40). Per anno: guadagno sensibile solo nel 2020 (+2,44% per evento) e nel 2024 (+1,20%), quasi zero nel
  2019 e 2023, negativo nel 2017, 2018, 2021, 2022.
* Controlli passati: 2.264 sedute; 500 società in ogni mese; Apple 37 moduli 8-K 2.02 grezzi (36 annunci dopo la finestra di 45 giorni);
  3,9 annunci per società l'anno; ora di accettazione in ora universale; senza eventi la simulazione coincide con lo SPY.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito. Non verificato: prezzo d'asta contro chiusura della barra; la correttezza di `legame` sui cambi di numero SEC
(una società con numero nuovo perde gli annunci per un anno); che le regole siano salvate in git prima del calcolo.
