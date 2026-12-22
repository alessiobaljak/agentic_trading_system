# Prova 139: controllo dell'archivio FNSPID (22 dicembre 2026)

**Esito: non passa. Prova «non misurabile», nessuna variante calcolata.** La copertura basta, le date dei risultati trimestrali no: 41 su 100
(ne servivano 90). Nessun prezzo dopo una notizia è stato letto.

Letture fissate prima del conto: `AMBIGUITA.md`. Programmi: `scarica.py`, `profilo.py`, `controllo.py`, `accanto.py`; numeri in `risultati/`.

## Cosa è stato letto
* `All_external.csv`: 13.057.514 righe; `nasdaq_exteral_data.csv`: 15.549.299 righe. Byte letti = byte del file, nessuna riga storta. Tenuti solo
  data, titolo, simbolo, indirizzo, editore e lunghezza del testo (`dati/`, 1,6 GB; i testi degli articoli non sono salvati).
* Il secondo file contiene anche il primo (conti per sito e per anno identici); in più ha le sole righe di nasdaq.com.

## 1. Copertura (le 500 più scambiate di ogni anno, anche uscite)
| Anno | Coppie coperte | Uscite (titoli) | Coperte fra le uscite | Titoli senza nessuna notizia |
|---|---|---|---|---|
| 2016 | 88,0% | 64 | 82,9% | 52 |
| 2017 | 89,0% | 59 | 80,2% | 49 |
| 2018 | 89,0% | 52 | 71,6% | 46 |
| 2019 | 89,5% | 41 | 71,8% | 46 |
| 2020 | 74,9% | 32 | 37,3% | 47 |
| 2021 | 60,4% | 23 | 4,7% | 196 |
| 2022 | 64,4% | 14 | 7,9% | 173 |
| 2023 | 66,2% | 4 | 0,0% | 136 |

Tutti gli 8 anni superano il 60% (il 2021 di poco). Dal 2020 però **mancano quasi del tutto le società poi uscite**: l'archivio è stato
raccolto dopo, dalle pagine dei simboli ancora vivi.

## 2. Data vera: 100 risultati trimestrali a caso (seme 139, fra 13.442 comunicati 8-K voce 2.02)
| Lettura | Su 100 |
|---|---|
| **Fissata prima: la prima notizia di risultato entro un giorno di borsa dal salto di volume** | **41** |
| Accanto: almeno una notizia di risultato entro un giorno | 68 |
| Accanto, la più larga: almeno una notizia qualunque della società entro un giorno | 78 |
| Risultati con almeno una notizia di risultato fra 10 giorni prima e 10 dopo | 72 |

* Fra i 72 con notizia, la prima è entro un giorno nel 57%. Nessuna lettura arriva a 90, quindi l'esito non dipende da come si legge la regola.
* Perché la prima notizia cade prima: titoli di **altre società** messi sotto il simbolo (per esempio «Pentair Beats Q3 Earnings» sotto EMR,
  «Bit Digital Reports Q2 Loss» sotto DOCU) e qualche anteprima. Questo pesa anche sulla regola della prova: «vecchia» e «nuova» si
  misurano confrontando i titoli «della stessa società».
* Limite del filtro fissato prima (non ritoccato dopo aver visto il risultato): lascia passare alcune anteprime («Is a Beat in Store?»).
  Il tetto di 68 e di 78 non dipende da questo.

## 3. Ora, giorno di salvataggio, fonti
* **Senza ora**: fra le notizie delle 500, ha un'ora vera circa lo 0,1% nel 2017-2019 e lo 0% nel 2021-2022 (nel 2020 il 6,6% delle fonti
  diverse da nasdaq.com).
* **Il giorno però torna** dove si può controllare: l'indirizzo di Benzinga ha lo stesso mese della data in 2.806.698 casi su 2.806.972;
  dove l'indirizzo di nasdaq.com porta la data (442.349 righe delle 500) coincide entro un giorno nel 100%. Non ci sono segni di date inventate.
* **Non salvata nel suo giorno**: raccolta finita a dicembre 2023 (le uscite mancano, punto 1).
* **Fonti che spariscono**: Reuters c'è nel 2015-2016 soltanto, Lenta fino al 2019, Seeking Alpha fino al 2019, Benzinga e Zacks fino al
  2020; dal 2021 resta solo nasdaq.com. Le notizie di nasdaq.com sono 181.623 nel 2021 e 954.117 nel 2023 (tutti i simboli).

## Altri controlli
* Regole: il file è nel repository e non risulta modificato; la storia di git non è stata letta (bloccata per l'area).
* Dati riusati: barre mensili e nomi della prova 134 (`prova_134/dati/`, società anche uscite), comunicati della prova 22
  (`dati/p22_sec/`); volume giornaliero di Alpaca solo attorno ai 100 comunicati.
* I comunicati vengono dall'elenco della prova 22, che ha i simboli di oggi: mancano i risultati delle società uscite. Questo favorisce
  l'archivio, che fallisce lo stesso.
* Verifiche: `verifiche_prova139.py`, 5 su 5 passate.
