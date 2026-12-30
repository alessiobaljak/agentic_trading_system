# Prova 253: chi entra nel Russell 2000 a giugno, comprato prima dei fondi indice (regole scritte prima, 30 dicembre 2026)

## Perché
Una volta l'anno i fondi che copiano il Russell 2000 devono comprare tutte le società nuove, al prezzo di chiusura di un giorno noto, qualunque sia. La classifica si fa con la capitalizzazione di un giorno pubblicato
prima, quindi chi entra si può prevedere. Chi paga: il fondo indice, obbligato. Fonti: Madhavan, «The Russell reconstitution effect», Financial Analysts Journal 2003; Petajisto, «The index premium and its hidden cost
for index funds», Journal of Empirical Finance 2011; Dimensional, «Even migrating stocks face index reconstitution costs» (2014-2023, dimensional.com/ie-en/insights). Il gioco è molto noto e affollato.

Doppioni (solo nomi): parenti 9, 67, 78, 157, 227 (cambi e ribilanci degli indici S&P). «Russell», «ricostituzion», «Madhavan»: nessuna prova. Domanda diversa: un altro indice, con entrate previste da una regola e non
annunciate società per società.

## Dati (gratuiti)
* Azioni in circolazione dai bilanci SEC (`ricerca/dati/conti/`; controllo del 30 dicembre 2026: l'elenco SEC per trimestre risponde, 5.123 società nel 1° trimestre 2019), ultimo valore depositato entro il giorno di classifica,
  corretto per frazionamenti e raggruppamenti intervenuti dopo quel valore.
* Prezzi Alpaca non rettificati per la classifica, rettificati (con `correggi()`, senza volume zero) per i rendimenti; società da `legame.attacca()`; universo da `simboli_noti()`; IWM e SPY come in `stock/README.md`.
* Giorni di classifica e di ricostituzione 2016-2024: dai comunicati di FTSE Russell, scritti in `date.csv` **prima** di ogni rendimento (classifica: maggio fino al 2022, fine aprile 2023 e 2024 — da verificare).

## Segnale (noto alla chiusura del giorno di classifica)
Azioni ordinarie americane (fuori fondi, ADR, privilegiati, quote di società di persone, società veicolo) con chiusura almeno 1 $, ordinate per capitalizzazione. **Entrante** = posizione 1001-3000 quest'anno e, con lo
stesso calcolo, oltre la 3000 (o non quotata) alla classifica dell'anno prima. Per il 2016 serve la classifica 2015, che ha i prezzi Alpaca mancanti: per il 2016 l'anno prima si calcola con Yahoo dove c'è; se non si
può, gli eventi partono dal 2017 (scritto in `AMBIGUITA.md`). Si tengono le entranti con scambio medio di 20 giorni almeno 1 milione di $. La classifica è una ricostruzione: si scrive quante entranti coincidono con
l'elenco ufficiale degli anni in cui è pubblico.

## Entrata, uscita, quote
* Entrata all'asta di apertura della seconda seduta dopo il giorno di classifica.
* Uscita all'asta di chiusura del giorno di ricostituzione.
* Conto 10.000 $, SPY sempre per intero. Sopra, nella finestra: le entranti a pesi uguali e, di pari valore, IWM venduto allo scoperto. V1 (**fissata**): 30% lunghi e 30% corti. V2: lunghi 30% al posto di SPY, senza
  corto. Si dice quante entranti non si comprerebbero con quote intere (le frazioni di Alpaca valgono solo per i lunghi).
* V3: come V1 ma entrata 10 sedute prima della ricostituzione.
* Spese e interessi di `stock/README.md`: 6,75% sul lungo oltre il 100%, prestito di IWM 3% (accanto: zero), dividendi pagati sul corto, margine; scarto 0,05% sulle entranti, 0,02% su IWM e SPY, 0 nelle aste più
  0,0043 $ per azione per lato; tasse SEC e FINRA.

## Versioni
Tre: V1 (fissata), V2, V3. `n_versioni=3`.

## Lettura scritta prima (tutte, sul 2016-2024, per V1)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato, 100 giri: al posto delle entranti, lo stesso numero di azioni a caso dalle posizioni 1001-3000 dello stesso anno che c'erano già, scambio minimo uguale; il criterio 1 passa al massimo in 5 giri.
4. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

Note oneste scritte prima: sono solo 8-9 occasioni, con centinaia di titoli che si muovono insieme: il numero che conta è quello degli anni; con lo SPY sempre tenuto, gli anni in cui lo SPY perde rendono molto
improbabile passare l'esame intero. Si calcola lo stesso.

## 2025-2026 (solo se 1-4 passano e il revisore scrive PASS)
Stesso codice su giugno 2025 e giugno 2026 (dicembre 2026, seconda ricostituzione dell'anno, **non** si usa: regola nuova mai provata): V1 batte lo SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
Effetto positivo solo nei primi anni; guadagno di un solo anno; ricostruzione delle entranti che coincide con l'elenco ufficiale per meno della metà.

## Si consegna
`date.csv`, `entranti.csv`, `varianti.csv`, `AMBIGUITA.md`, `RISULTATI.md` (con il rendimento lungo-corto anno per anno).
