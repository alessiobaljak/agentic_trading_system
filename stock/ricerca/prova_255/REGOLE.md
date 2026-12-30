# Prova 255: quando il credito si chiude, vendere chi deve rinnovare molto debito entro un anno (dato più largo)

Scritte il 30 dicembre 2026, prima di ogni calcolo di rendimento. È la domanda della prova 249, fermata al primo passo perché il dato copriva troppe poche società; nessun rendimento calcolato né visto.
Cambia **solo** la definizione del debito in scadenza. Parenti per nome: azioni 249, 42 (segnale del credito), 63 (società zombie).

## Perché dovrebbe funzionare
Chi ha obbligazioni o prestiti in scadenza deve rinnovarli al prezzo del giorno: se i prestatori si ritirano, paga di più, emette azioni o taglia. Gli altri possono aspettare.
* Almeida, Campello, Laranjeira, Weisbenner, «Corporate debt maturity and the real effects of the 2007 credit crisis», Critical Finance Review 2012.
* Friewald, Nagler, Wagner, «Debt refinancing and equity returns», Journal of Finance 77(4), 2022: il debito vicino alla scadenza porta più rischio di mercato ed in media è **pagato**: si vende solo a credito in peggioramento.

## Dato: debito in scadenza entro 12 mesi (USD, EDGAR «company facts»)
Per ogni società, all'ultima seduta del mese, si prende la **prima** voce valida in quest'ordine:

| Ordine | Voce `us-gaap` | Dove sta | Vale |
|---|---|---|---|
| 1 | `LongTermDebtCurrent` | stato patrimoniale, trimestrale e annuale | 200 giorni dal deposito |
| 2 | `LongTermDebtAndCapitalLeaseObligationsCurrent` (comprende i leasing finanziari) | stato patrimoniale | 200 giorni dal deposito |
| 3 | `LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths` | tabella delle scadenze, di solito nel bilancio annuale | 400 giorni dal deposito |

* Usato solo dal giorno dopo la **data di deposito**. Dentro la stessa voce vale il periodo di bilancio più recente (e, per lo stesso periodo, il primo deposito noto, poi le correzioni dalla loro data).
  Il valore riportato nei confronti con anni passati non rende nuovo un periodo vecchio: la fine del periodo non deve essere più vecchia di 270 giorni (voci 1 e 2) o di 470 (voce 3).
* Uno zero scritto in bilancio è zero; la voce assente **non** è zero: la società resta fuori.
* Escluse, perché non sono la stessa cosa: `DebtCurrent` (comprende il debito a breve scelto e rinnovato di continuo) e le voci per singolo strumento (obbligazioni, prestiti, convertibili: ne contano solo un pezzo).
* Punteggio = valore / `Assets` (stesso periodo di bilancio; per la voce 3 l'attivo di fine di quell'anno).

## Copertura, scritta prima
Controllo del 30 dicembre (`copertura.py`; approssimazione: le 1.200 società con più attivo, banche comprese, 2016, 2019 e 2023): la voce 1 da sola 430-450, le tre insieme circa il doppio (la voce 3 da sola 640-670).
Sulle 1.000 della prova la voce 1 entro 200 giorni ne copriva in media 326; con le tre ne sono attese sopra 500 [stima, non misurata].
**Minimo, invariato: almeno 500 delle 1.000 società con il punteggio, in media sui mesi del 2016-2024.** Sotto, la prova si ferma prima di ogni rendimento e non si aggiungono altre voci.
Si riporta per ogni anno la quota coperta da ciascuna voce e l'età mediana del dato.

## Universo e segnale (come la 249)
* Ultima seduta di ogni mese: le 1.000 società più scambiate (media di 63 sedute, da `simboli_noti()`), prezzo di almeno 5 $, escluse finanziarie, assicurazioni e immobiliari (SIC 6000-6999) e servizi pubblici (4900-4999).
* **Alti** = le 20 col punteggio più alto; **bassi** = 20 prese fra il decimo più basso con punteggio maggiore di zero, le più scambiate.
* **Credito in peggioramento** = rapporto HYG/IEF (prezzi totali) sotto la sua media delle ultime 126 sedute, alla chiusura dell'ultima seduta del mese (sotto = acceso, uguale o sopra = spento).
* Prezzi Alpaca dal 2016 con `correggi()`, `attacca()`, barre a volume zero buttate. Solo dati fino al 31/12/2024.

## Entrata, uscita, quote, spese (come la 249)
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
3. Segnale rimescolato: 100 giri col punteggio mescolato fra le società coperte dello stesso mese (la luce del credito resta): il criterio 1 passa al massimo in 5 giri.
4. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

**Nel 2025-2026** (solo dopo esame e revisione): più dello SPY con discesa non peggiore; se la luce non si accende mai, la prova non passa (non misurabile).
**La fa fallire**: copertura sotto il minimo; guadagno solo nel 2020 (si riporta senza il 2020, per informazione); concentrazione in un solo settore (riportarla).

## Si consegna
Elenco mensile dei 40 titoli con la voce usata, mesi accesi, copertura per voce, `varianti.csv`, tabella contro lo SPY per anno, rimescolamento, esame.
