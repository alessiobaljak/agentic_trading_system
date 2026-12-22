# Prova 138: controllo dei dati (22 dicembre 2026)

## Fonte
Alpaca, barre giornaliere «sip» 2016-2024, non rettificate (filtri) e `adjustment=all` (rendimenti). Sono prezzi di borsa del loro giorno; la
rettifica è fatta oggi. Elenchi dei simboli: Alpaca (attivi e non), DoltHub, operazioni societarie (scaricati dalla prova 131), più la ricerca di
tutti i simboli di 1-4 lettere. Yahoo solo per controllo. Nessuna serie dal 2025 salvata (`ricerca/vault.py`, verifica nel file delle verifiche).
La data di debutto è la prima barra: non è un archivio caricato dopo, ma **non** è la data del collocamento dichiarata; il segno di prestabilità è
quello di oggi e non è usato come filtro. SEC e calendario di Nasdaq non raggiungibili.

## Universo
| Voce | Serie |
|---|---|
| Pezzi di serie (divisi ai buchi di oltre 60 sedute) | 4.479 |
| Doppioni tolti | 500 |
| Già presenti al 1/7/2016 | 141 |
| Cambio di nome / scissione / fusione riconosciuti | 279 / 7 / 18 |
| Società veicolo riconosciute dai prezzi | 620 |
| Primo giorno poco scambiato (altri mercati) | 803 |
| Meno di 20 sedute | 162 |
| **Quotazioni nuove** | **1.949**, di cui 448 uscite dalla borsa prima di dicembre 2024 |

## Eventi di V1
512 con i filtri (2017: 63, 2018: 69, 2019: 62, 2020: 51, 2021: 167, 2022: 62, 2023: 10, 2024: 28). Scartati: 860 per scambi sotto 5 milioni,
449 per prezzo sotto 5 $, 86 perché finiscono dopo il 2024, 42 senza scambi quel giorno. Entrati nel conto 505 (posti e tetto).

## I 50 casi a caso (seme 138), guardati a mano
`risultati/controllo_50.csv` (nome, prime chiusure, volume del primo giorno sulla mediana, prima data di scambio di Yahoo quando c'è).
* **Non sono quotazioni nuove (10)**: APY (scissione), BPR (nata da un'acquisizione), DO (ritorno dal fallimento), FYBR (ritorno dal fallimento),
  LEV (fusione con società veicolo), LIN (nuova capogruppo dopo fusione), LKSD (scissione), MFGP (già quotata a Londra), NVEI (già quotata in
  Canada), PRSP (scissione).
* **Quotazioni vere: 40 su 50 = 80%.** La soglia è «almeno 80%»: passa esattamente al limite. Il giudizio è mio, sui nomi e su quello che so delle
  società, non su documenti di collocamento [da ricontrollare].
* Un primo campione, sull'universo prima del completamento (`controllo_50_primo.csv`), dava 42 su 50 (84%).

## Errori di prezzo
`risultati/errori_dati.csv`: 25 giorni nelle finestre con movimento oltre il 30% o rettificato diverso dal grezzo di oltre il 2%. 15 confermati da
Yahoo, 10 senza serie su Yahoo, 0 corretti. Le società uscite restano in gran parte senza un secondo controllo.

## Conti
`verifiche_prova138.py`, 11 verifiche su dati finti e sui file: guadagno del corto e costi, prestito per giorni di calendario, copertura con IWM,
chiusura forzata e conto mai sotto zero, tetto di 20 posti e di 2 volte, debito solo oltre il conto, segnale senza sguardo avanti, data E, filtri,
blocco del 2025. Tutte passano. Limite: nei rari casi di riduzione per il tetto di 2 volte il netto per singolo evento è approssimato (V3: 2 volte).
