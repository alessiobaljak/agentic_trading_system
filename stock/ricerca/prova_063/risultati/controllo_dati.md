# Prova 63: controllo dei dati (prima di ogni rendimento)

* Titoli dell'elenco di Alpaca: 10877 (attivi 8752, usciti 2125).
* Titoli con prezzi giornalieri nei file (500 + nuove): 4381; usciti con prezzi: 651; usciti senza prezzi: 1474.
* Titoli con prezzi senza CIK nell'elenco della SEC di oggi: 658; fra questi usciti dalla borsa: 649 su 651 usciti con prezzi.
* Usciti con prezzi E con CIK (cioe' che possono avere bilanci): 2.

Per anno (decisione 1° maggio): righe con bilanci utilizzabili, poi zombie per definizione dopo i filtri (eta' 10 anni, capitalizzazione 100 milioni-10 miliardi, prezzo >= 2, 1 milione di dollari al giorno, entrata possibile al primo giorno, una sola classe per societa'):

| anno | righe con bilanci | senza prezzo non aggiustato | z1 (variante 1,2,3) | z4 (variante 4) | z5 (variante 5) | z6 (variante 6) | sani (>5) | z1 usciti dalla borsa | z1 non vendibili oggi |
|---|---|---|---|---|---|---|---|---|---|
| 2016 | 952 | 125 | 12 | 4 | 14 | 14 | 206 | 0 | 3 |
| 2017 | 985 | 113 | 14 | 5 | 28 | 17 | 197 | 0 | 3 |
| 2018 | 1038 | 116 | 31 | 7 | 39 | 40 | 173 | 0 | 2 |
| 2019 | 1053 | 95 | 42 | 24 | 54 | 50 | 155 | 0 | 6 |
| 2020 | 1057 | 86 | 45 | 26 | 64 | 54 | 156 | 0 | 3 |
| 2021 | 1135 | 83 | 82 | 47 | 115 | 96 | 109 | 0 | 11 |
| 2022 | 1253 | 96 | 66 | 36 | 98 | 77 | 124 | 0 | 7 |
| 2023 | 1261 | 96 | 87 | 59 | 99 | 99 | 133 | 0 | 8 |
| 2024 | 1307 | 114 | 79 | 47 | 103 | 92 | 144 | 0 | 10 |

Titoli usciti dalla borsa che entrano davvero in almeno una zombie (qualunque variante, qualunque anno): 0 []
