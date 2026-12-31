# Prova 287: la calma prima dei conti (scritta il 31 dicembre 2026, prima di ogni calcolo)

## Perché dovrebbe funzionare
Chi sa di una brutta notizia spesso non può venderla allo scoperto (costa, o non gli è permesso): resta fermo. Così, prima di conti brutti, un
titolo è scambiato **meno** del suo solito. Il silenzio è un'informazione che il prezzo non ha ancora. Paga chi tiene il titolo fermo attraverso
i conti.
**Fonte:** Akbas, «The Calm before the Storm», Journal of Finance 71, 2016; riassunto del CFA Institute
(rpc.cfainstitute.org/research/cfa-digest/2016/06/the-calm-before-the-storm-digest-summary): 1980-2011, circa 2.000 società a trimestre, volume
insolitamente basso nella settimana prima dei conti, poi sorprese e rendimenti peggiori; più forte dove vendere allo scoperto è difficile. La
grandezza del rendimento non l'ho potuta leggere. Il 2016-2024 è tutto dopo il campione. La misura del volume qui sotto è mia, semplice.
Parenti per nome: 195 e 215 (stare dentro prima dei conti per il calendario), 20 (notizie dai volumi), 272 (altro studio con Akbas fra gli
autori). Qui la domanda è se il volume **basso** prima dei conti dice il segno.

## Guadagno atteso e probabilità (stima)
Se riesce: 1-3 punti l'anno sopra lo SPY. Probabilità di passare tutto: circa 4 su 100 (molti scambi, spese alte).

## Dati
Alpaca: volumi e prezzi già in casa (`dati/barre_complete.parquet`, `attacca_serie()`, `correggi()`, volume zero tolto, volume corretto per i
frazionamenti). SEC, gratuito: date e ore dei moduli 8-K con voce 2.02 da `submissions/` (provato il 31/12). Nessun dato a pagamento.
**Casi contati** (15 società grandi, 2016-2024): 253 conti con un precedente utile; data di un anno prima più 364 giorni entro 3 giorni di
calendario nel 70%, entro 5 nel 77%, entro 10 nel 95%. Sull'universo intero: ordine di 40.000-50.000 eventi.

## Universo
A fine mese: azioni ordinarie dal posto 1 al 1.500 per scambio mediano in dollari dei 63 giorni, chiusura sopra 5 $; fuori fondi, società
veicolo e certificati esteri.

## Segnale
* Data attesa T: il primo giorno di borsa non prima di (8-K 2.02 dello stesso trimestre dell'anno prima + 364 giorni). Se manca, niente evento.
* Volume = azioni scambiate diviso la mediana delle stesse in 63 giorni finiti a T-9. «Volume della settimana» = media di T-8..T-4.
* Si sottrae la media dello stesso numero calcolata negli ultimi 4 eventi della società (almeno 3) e si divide per la loro deviazione standard
  (mai sotto 0,1).
* Quinto basso e quinto alto: limiti presi dagli eventi dei 90 giorni precedenti. Tutto noto alla chiusura di T-4.
* Se l'8-K 2.02 del trimestre è già uscito prima dell'entrata, l'evento si salta.

## Entrata, uscita, quote
Entrata all'asta di chiusura di T-3: **vendita** del quinto basso, **acquisto** del quinto alto. Uscita all'asta di chiusura del primo giorno in
cui la reazione all'8-K è già avvenuta (8-K prima delle 16:00: quel giorno; dopo: il giorno dopo), e comunque non oltre T+10.
Ogni lato: al massimo 4% del capitale per nome; se i nomi sono pochi il lato resta più piccolo e la differenza fra i lati si copre con SPY; se
sono tanti, pesi uguali che sommano al lato. Niente modello stimato.

## Versioni (tre)
* **V1 fissata:** 100% SPY + fino a 50% comprate - fino a 50% vendute.
* V2: senza SPY di base, fino a 100% per lato.
* V3: 100% SPY + solo le vendite del quinto basso (fino a 50%), coperte con altrettanto SPY.

## Spese (`stock/README.md`)
In asta: scarto 0, 0,0043 $ per azione per lato, tassa SEC 20,60 $ per milione, FINRA 0,000166 $ per azione; prestito 3% (accanto a zero);
debito 6,75% su 360 sui lunghi oltre il 100%, il ricavato dei corti non lo riduce; margine minimo ogni giorno; dividendi; `contanti=`. Accanto,
solo informazione, scarto 0,05% per lato. Corti a quote intere con 10.000 $: con 4% = 400 $ per nome si dice quante non si aprono.

## Lettura, scritta prima
1. **Criterio del proprietario:** V1 rende più dello SPY degli stessi giorni (2017-2024: il 2016 serve a scaldare; se i dati SEC e i volumi lo
   permettono si parte appena ci sono 3 eventi passati, e il 2016 entra com'è) con discesa non peggiore.
2. Due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: 500 giri, i volumi normalizzati scambiati a caso fra gli eventi dello stesso mese; il criterio 1 passa al massimo in 25.
4. Esame intero (`giudizio.py`): nessun anno in perdita oltre gli interessi, t robusto almeno 3, probabilità almeno 0,80.

## 2025-2026 (solo se passa e dopo il PASS)
Stesso codice: V1 più dello SPY con discesa non peggiore.

## Cosa la fa fallire
Uno dei quattro punti; data attesa sbagliata oltre 10 giorni in più di 15 eventi su 100 (ci si ferma prima dei rendimenti).
