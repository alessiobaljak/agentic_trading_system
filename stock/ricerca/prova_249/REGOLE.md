# Prova 249: quando il credito si chiude, vendere chi deve rinnovare molto debito entro un anno

Scritte il 30 dicembre 2026, prima di ogni calcolo. Guardato solo che i dati esistono (EDGAR, `LongTermDebtCurrent`: 1.604 società nell'ultimo trimestre del 2018).
Parenti per nome: azioni 42 (segnale del credito), 63 (società zombie). Domanda diversa: la **scadenza** del debito a lungo termine, non quanto la società guadagna, e solo quando il credito peggiora.

## Perché dovrebbe funzionare
Chi ha obbligazioni o prestiti in scadenza deve rinnovarli al prezzo del giorno: se i prestatori si ritirano, paga di più, emette azioni o taglia. Gli altri possono aspettare.
* Almeida, Campello, Laranjeira, Weisbenner, «Corporate debt maturity and the real effects of the 2007 credit crisis», Critical Finance Review 2012: chi aveva il debito in scadenza subito dopo agosto 2007 ha tagliato molto gli investimenti.
* Friewald, Nagler, Wagner, «Debt refinancing and equity returns», Journal of Finance 77(4), 2022: il debito vicino alla scadenza porta più rischio di mercato. In media è **pagato** (rende di più): venderlo sempre perde, per questo si vende solo a credito in peggioramento.
Guadagna quando la borsa scende per un motivo suo (richiesta del proprietario del 30 dicembre).

## Dati
Gratuiti. Bilanci: `dati/conti/` o l'interfaccia «company facts» di EDGAR: `LongTermDebtCurrent` (quota del debito a lungo in scadenza entro 12 mesi) e `Assets`, usati **dalla data di deposito**, mai prima; dato più vecchio di 200 giorni scartato.
Prezzi Alpaca dal 2016 con `correggi()`, `attacca()`, barre a volume zero buttate. HYG e IEF giornalieri con i dividendi (Yahoo o Alpaca).

## Universo e segnale
* Ultima seduta di ogni mese: le 1.000 società più scambiate (media di 63 sedute, da `simboli_noti()`), prezzo di almeno 5 $, escluse banche, assicurazioni, finanziarie, immobiliari (SIC 6000-6999) e servizi pubblici (4900-4999).
* Punteggio = `LongTermDebtCurrent` / `Assets`. **Alti** = le 20 col punteggio più alto; **bassi** = 20 prese fra il decimo più basso con punteggio maggiore di zero, le più scambiate. Chi non ha il dato resta fuori (mai zero).
* **Credito in peggioramento** = rapporto HYG/IEF (prezzi totali) sotto la sua media delle ultime 126 sedute, alla chiusura dell'ultima seduta del mese. A un soffio dalla soglia vale la regola secca (sotto = acceso, uguale o sopra = spento).

## Entrata, uscita, quote, spese
* Conto di partenza 10.000 $. Base: 100% SPY sempre. Entrata e uscita all'asta d'apertura della prima seduta del mese dopo il segnale (ordini «opg»).
* Acceso: corto 50% (20 titoli da 2,5%), lungo 50% (20 da 2,5%), sopra lo SPY. Spento: solo SPY. Quote intere sui corti: quello che non si apre con 10.000 $ si conta e resta non aperto.
* Spese: 0,05% per lato, prestito 3% l'anno, 6,75% sui lunghi oltre il 100% del conto (il ricavato dei corti non riduce il debito), dividendi, tasse, 0,0043 $ per azione sulle aste, margine dei corti di `stock/README.md`.
* Corti solo sui titoli prestabili: il segno di Alpaca è quello di oggi (si scrive la distorsione); le società uscite dalla borsa restano con 3% e si riporta, per informazione, il risultato senza di loro.

## Versioni (tre, tutte riportate)
| Versione | Cosa |
|---|---|
| **V1 (fissata)** | lungo i bassi, corto gli alti, solo a credito in peggioramento |
| V2 | corto gli alti, lungo IWM al posto dei bassi, solo a credito in peggioramento |
| V3 | la V1 sempre accesa (controllo del valore della luce del credito) |

## Lettura scritta prima (2016-2024, sulla V1)
1. Rende più dello SPY degli stessi giorni con una discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: 100 giri in cui il punteggio di scadenza è mescolato fra le società dello stesso mese (la luce del credito resta): il criterio 1 passa al massimo in 5 giri.
4. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

**Nel 2025-2026** (solo dopo esame e revisione): più dello SPY con discesa non peggiore; se la luce non si accende mai, la prova non passa (non misurabile).
**La fa fallire**: punteggio disponibile per meno di 500 delle 1.000 società in media (si ferma); guadagno solo nel 2020 (si riporta senza il 2020, per informazione); concentrazione in un solo settore (riportarla).

## Si consegna
Elenco mensile dei 40 titoli, mesi accesi, copertura del dato, `varianti.csv`, tabella contro lo SPY per anno, rimescolamento, esame.
