# Prova 285: controllo dei dati, fatto prima di ogni rendimento (31 dicembre 2026)

Codice: `passo1_sec.py` (SEC), `passo2_prezzi.py` (simboli e barre), `passo3_aste.py`, `passo3b_split.py`, `passo4_filtro.py`, `passo5_controlli.py`.
Dati in `stock/ricerca/dati/p285/`.

| Anno | Eventi 5.06 | Con «trust account» | Senza prezzi | Passano prezzo e scambi |
|---|---|---|---|---|
| 2016 | 69 | 6 | 3 | 1 |
| 2017 | 76 | 10 | 2 | 6 |
| 2018 | 68 | 13 | 1 | 2 |
| 2019 | 50 | 18 | 1 | 6 |
| 2020 | 71 | 37 | 1 | 28 |
| 2021 | 178 | 129 | 2 | 112 |
| 2022 | 96 | 71 | 0 | 37 |
| 2023 | 102 | 59 | 1 | 10 |
| 2024 | 60 | 44 | 2 | 8 |
| Totale | 770 | 387 | 13 (3,4%, soglia di fermata 25%) | 210 |

* Scartati: 86 per prezzo sotto 5 $, 78 per scambi sotto 1 milione, 13 senza prezzi.
* Dei 210: 59 hanno una serie che finisce prima del 31/12/2024, 6 entro le 252 sedute di tenuta (3 fallimenti, 2 regole di quotazione, 1 comprata con azioni).
  Motivi di tutte le 59: 18 comprate in contanti, 7 comprate con azioni, 4 cambi di controllo, 9 fallimenti, 10 regole di quotazione, 11 finiscono a un cambio di simbolo
  (serie forse troncata, mai dentro la tenuta: non cambia i conti).
* Entrate senza il prezzo dell'asta: 0.
* Raggruppamenti: confrontato ogni titolo con l'elenco delle operazioni di Alpaca, nessuna serie corretta aveva un salto da togliere. Restano 15 giorni oltre +100% o -60%
  dentro le tenute, con prezzo vero e corretto uguali (nessun rapporto da raggruppamento): mosse vere, non verificate una per una sulle notizie.

## 20 casi a caso
* Primo giro (seme 285): società, simbolo dopo la fusione, data e raggruppamenti giusti in 20 su 20.
* Dopo un controllo in più sui nomi: 2 società sbagliate fuori dal campione, corrette con una regola generale (`AMBIGUITA.md`, punto 15). Gli eventi che passano scendono da 212 a 210.
* Secondo giro (seme 286, casi non visti): 20 su 20 giusti.
* Il controllo è fatto sul testo del modulo, sul nome di Alpaca (dove c'è) e sulle barre; non sul prospetto della fusione né su una seconda fonte dei prezzi.
