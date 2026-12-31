# Prova 263: risultati (2017 - 31 dicembre 2024)

## Riepilogo
**La lettura non passa. Esame intero: no** (t robusto 2,03 sotto 3; due anni in perdita, 2018 e 2022). Non promettente.
Con i giorni efficaci mai sopra i veri il t scende a 1,76. Letture 4 e 5 applicate solo in parte (vedi «Anomalie»).

| Lettura (V1) | Soglia | Numero | Esito |
|---|---|---|---|
| 1. Più dello SPY con discesa non peggiore | tutte e due | annuo 15,64% contro 14,62%; discesa -35,28% contro -33,72% | no |
| 2a. Sharpe oltre i contanti sopra lo SPY, probabilità | 0,80 | 0,62 contro 0,72; probabilità 0,38 | no |
| 2b. Strategia meno SPY, con lo sconto | 0,80 | 0,63 | no |
| 3. Segnale rimescolato che passa il punto 1 | al massimo 5 su 100 | 0 su 200 | sì |
| 4. Esame intero | passa | t 2,03; probabilità con lo sconto 0,95; anni in perdita 2 | no |

## La prova come è scritta e scala di tempo
«Finestra: dalla fine del mese t-12 alla fine del mese t-1 [...]. ID = segno(PRET) × (quota di giorni negativi - quota di giorni
positivi). Si prende il quinto alto per PRET (100 titoli), poi i 50 con ID più basso» (`REGOLE.md`). Barre giornaliere, ribilancio
mensile, conto di 10.000 $.

## Implementazione
`scarico.py` (dati mancanti, sola lettura), `dati.py` (pannello e universo), `prova.py` (conto, lettura, esame). Dati scaricati e
universo in `stock/ricerca/dati/p263/` (5 MB; il pannello di passaggio è cancellato, `dati.py` lo rifà). Niente salvato in git.
Seme 263.

Per rifare: `python3 -m stock.ricerca.prova_263.dati`, poi `python3 -m stock.ricerca.prova_263.prova controlli` e `... conto`
(`conto` aggiunge righe a `varianti.csv`).

## Controlli dei dati
2.264 sedute; 96 portafogli; 500 titoli nell'universo, 100 vincenti, 50 nel paniere e 50 perdenti in tutti i mesi. Giorni senza barra
fra i titoli scelti 0,125%. Salti oltre il 60% nelle finestre del segnale guardati a occhio: eventi veri, nessun frazionamento non
corretto evidente. V1 rifatta a parte senza spese: +229% contro +219% del conto con le spese.

## Varianti provate
Tre versioni scritte (V1, V2, V3); in più, solo come informazione, V3 con prestito zero, V3 con debito compensato e i due
rimescolati da 200 giri. Registro: `varianti.csv`.

## Risultati
| | annuo | discesa | Sharpe oltre i contanti | spese l'anno | 2a | 2b | t (limitato) | esame |
|---|---|---|---|---|---|---|---|---|
| SPY | 14,62% | -33,72% | 0,72 | 0 | | | | |
| V1 | 15,64% | -35,28% | 0,62 | 0,38% | 0,38 | 0,63 | 2,03 (1,76) | no |
| V2 | 15,30% | -34,02% | 0,69 | 0,19% | 0,47 | 0,61 | 2,23 (1,95) | no |
| V3 | 14,76% | -32,85% | 0,66 | 0,20% + prestito 0,58% + interessi 2,06% | 0,42 | 0,55 | 2,29 (1,87) | no |
| V3 prestito zero (informazione) | 15,37% | -32,84% | 0,69 | | | | | |
| V3 debito compensato (informazione) | 16,22% | -32,97% | 0,72 | | | | | |

2.012 giorni veri; giorni efficaci dell'esame 2.668 (V1), 2.614 (V2), 3.023 (V3). Con il limite ai giorni veri, senza sconto: V1
probabilità 0,96, 2a 0,40, 2b 0,67. Anni in perdita oltre gli interessi: 2018 e 2022 per tutte e tre, uguali contati col composto.

| Anno | V1 | SPY |
|---|---|---|
| 2017 | 22,4% | 20,9% |
| 2018 | -1,9% | -4,6% |
| 2019 | 30,1% | 31,2% |
| 2020 | 48,4% | 18,3% |
| 2021 | 7,5% | 28,7% |
| 2022 | -15,3% | -18,2% |
| 2023 | 14,5% | 26,2% |
| 2024 | 32,0% | 24,9% |

Margine mai violato (nessuna chiusura forzata). V3: 1.134 posizioni corte su 4.800 non apribili a quote intere con 10.000 $;
esposizione corta media 18,9% invece di 30%.

### Segnale rimescolato
| | passano il punto 1 | annuo mediano | Sharpe mediano | scambi l'anno |
|---|---|---|---|---|
| V1 vera | no | 15,6% | 0,62 | 8,4 volte |
| coppie (PRET, ID) rimescolate | 0 su 200 | 11,0% | 0,50 | 21,7 volte |
| solo ID fra le 100 vincenti | 5 su 200 | 16,9% | 0,64 | 15,3 volte |

La continuità non aggiunge nulla: V1 rende meno del 61,5% delle scelte a caso di 50 vincenti, pur spendendo meno (0,38% contro 0,7%
l'anno).

## Variante migliore e sensibilità
Nessuna passa. V1 ha il rendimento più alto, V2 lo Sharpe più alto (0,69, sotto lo SPY). Le tre stanno fra 14,8% e 15,6% l'anno.

## Anomalie e possibili errori
* **Alto (per la fedeltà alle regole).** Il controllo delle aree ha bloccato il comando che scriveva l'elenco a mano di esclusioni e
  univa altre classi di azioni (percorso scritto corto, errore mio). Non rifatto. Restano: certificati esteri senza la dicitura nel
  nome, AMJ ed ETP (1.111 titoli-mese su 48.000 nell'universo, 117 su 4.800 nel paniere, 153 nelle perdenti, su un elenco di 38 sigle
  fatto a giudizio) e due classi della stessa società (83 coppie-mese nell'universo, 2 nel paniere). Il punto 1 manca per 1,6 punti di
  discesa e potrebbe cambiare; 2a (0,38) e t (2,03) sono lontani dalle soglie.
* Medio. L'esame conta più giorni efficaci di quelli veri.
* Medio. `p176d_barre.parquet` da solo non ha SIVB e FRC: aggiunti dai file giornalieri e dallo scarico. `correggi()` in quel pannello
  risultava già applicata; UA e TNL no (trattati come giorni mancanti).
* Basso. 23 titoli scelti smettono di scambiare nel mese e restano all'ultimo prezzo; SIVB e SBNY erano fra le perdenti (V3 ne esce
  penalizzata), nessun fallimento nel paniere.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
L'elenco dei fondi e dei certificati esteri; che i 500 non perdano società sparite senza barre in casa (controllate con le barre
mensili solo quelle non coperte); scorpori sbagliati diversi dai tre noti e da quelli di `rettifiche.py`; il prezzo d'apertura della
barra contro l'asta vera; il margine di Alpaca sulle singole azioni difficili; il salvataggio in git delle regole.

## Letture delle regole
Elenco completo, con l'ora e con dove sta ogni costo, in `AMBIGUITA.md`.
