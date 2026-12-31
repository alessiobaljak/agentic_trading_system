# Prova 289: i giorni che servono per ricoprirsi (posizioni allo scoperto FINRA, titolo contro titolo)

Scritta il 31 dicembre 2026 (strategy-scout-azioni), prima di ogni rendimento.

## Perché dovrebbe funzionare
* Chi vende allo scoperto paga per farlo e di solito studia la società. Se tante azioni sono vendute allo scoperto **rispetto a quante se ne scambiano in un giorno**, chiudere quelle posizioni è lento e caro: le apre solo
  chi è molto convinto che il prezzo sia alto. Chi perde dall'altra parte: chi compra senza guardare questo dato.
* Fonte: Hong, Li, Ni, Scheinkman e Yan, «Days to Cover and Stock Returns», NBER working paper 21166, 2015 (https://www.nber.org/papers/w21166): comprati i titoli con pochi giorni e venduti quelli con molti, circa 1,2% al mese sul loro campione.
* Contro: studio su dati vecchi, pubblicato; i titoli più venduti sono spesso cari o impossibili da prestare.

## Parenti (solo nome) e domanda diversa
Dal registro: 22 (fabbrica di 108 varianti che cita «FINRA: vendite allo scoperto dal 2018»), 196 (modello ad alberi), 51 (volume di ogni giorno), 280 e 281 (mancate consegne), 283 (posizioni di tutto il mercato per decidere lo SPY).
Domanda qui: **le posizioni aperte** (non il volume del giorno), titolo contro titolo, con la misura dello studio e da sola.
**Controllo prima del calcolo (sessione principale o ricercatore):** dal solo nome non si capisce se la 22 ha già provato i giorni per ricoprirsi sulle posizioni quindicinali. Se sì, con la stessa misura, la prova si ferma: è un doppione.

## Dati
* FINRA «consolidatedShortInterest»: `POST https://api.finra.org/data/group/otcMarket/name/consolidatedShortInterest`, senza registrazione. Controllato il 31/12/2026: AAPL e IBM hanno 169 date di riferimento dal 29/12/2017 al 31/12/2024 (Nasdaq e NYSE).
  Si scarica per data di riferimento, a pagine, al massimo 2 richieste al secondo, solo fino al 31/12/2024; in `stock/ricerca/dati/p289/`.
* **Prima del 29/12/2017 il dato non c'è**: la prova va dal gennaio 2018 al dicembre 2024 (7 anni). 2016 e 2017 si scrivono «senza dato», né in guadagno né in perdita, in cima al rapporto.
* Il numero di titoli per data **non è stato contato** dallo scout (la richiesta di conteggio è stata fermata da un blocco): il ricercatore lo conta prima di tutto. Sotto 1.000 titoli dell'universo con dato per data, la prova si ferma.
* Prezzi: `ricerca/serie_complete.py` (`barre_complete.parquet`), con `correggi()` di `rettifiche.py`; barre a volume zero scartate.

## Universo
A ogni formazione: azioni ordinarie americane (fondi quotati esclusi con un elenco proprio), le 1.500 più scambiate (mediana dei dollari al giorno nelle 63 sedute prima), prezzo grezzo di chiusura almeno 5 $.

## Segnale e ora in cui è noto
* Misura: `currentShortPositionQuantity / averageDailyVolumeQuantity`, **ricalcolata** (il campo «daysToCover» di FINRA è fermo a 1 per i valori più bassi e avrebbe parità). Volume zero o mancante: titolo escluso.
* Si usa la data di riferimento di metà mese. FINRA la pubblica il 7° giorno lavorativo dopo (pagina «Short Interest Reporting» di FINRA). Per prudenza: **noto alla chiusura della 8ª seduta dopo la data di riferimento; si scambia all'asta di chiusura della 9ª**.
* Se il file porta una correzione successiva (`revisionFlag`), si conta quante righe sono e si dice: la versione originale non si recupera.

## Entrata, uscita, quote
Una formazione al mese, alla chiusura detta sopra; si tiene fino alla formazione dopo. Pesi uguali, ribilanciati solo alla formazione. Parità: prima il più scambiato.

| Versione | Cosa compra | Cosa vende allo scoperto |
|---|---|---|
| **A (fissata)** | i 50 con meno giorni, 100% del conto | i 50 con più giorni, 100% |
| B | SPY 100% più i 50 con meno giorni al 50% | i 50 con più giorni, 50% |
| C | i 50 con meno giorni, 100% (solo lunga) | niente |

## Spese (`stock/README.md`)
Commissione 0; tassa SEC 20,60 $ per milione venduto; FINRA 0,000166 $ per azione venduta (massimo 8,30 $); aste 0,0043 $ per azione per lato; scarto 0 nelle aste (accanto, per informazione, 0,05% per lato);
prestito 3% l'anno su ogni corto (accanto, per informazione, 0); dividendi incassati e pagati; debito 6,75% su 360 sui lunghi oltre il 100% (il ricavato dei corti non lo riduce); margine e chiusure forzate come in `stock/README.md`;
interessi sui contanti solo sui contanti liberi, come in `ricerca/contanti.py`, mai sul ricavato dei corti. Un titolo che sparisce si chiude all'ultimo prezzo scambiato (corti e lunghi), e si conta quanti sono.

## Conto da 10.000 $
In A ogni posizione è circa 200 $: i corti si aprono solo a quote intere. Il rapporto dice quante posizioni corte, per data, non si potrebbero aprire (quota sopra 200 $ in A, 100 $ in B) e dà accanto il risultato con le quote intere.

## Lettura scritta prima (sulla versione A)
1. **Criterio del proprietario**: rende più dello SPY degli stessi giorni (rendimento totale, `dati/SPY.csv`) con una discesa più grande non superiore.
2. Le **due** probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`: solo queste versioni).
3. **Segnale rimescolato**: 100 giri in cui a ogni formazione la misura è assegnata a caso fra i titoli dell'universo; il criterio (punto 1) passa al massimo in 5 giri.
4. **Esame intero** (`ricerca/giudizio.py`): nessun anno in perdita oltre gli interessi sui contanti (2018-2024), t robusto almeno 3, probabilità almeno 0,80.
B e C si riportano, non salvano A.

## 2025-2026
Solo se passa i punti 1-4 e il revisore scrive PASS. Stesso codice, una volta sola: la A deve rendere più dello SPY degli stessi giorni con una discesa non superiore, con rendimento netto positivo.

## Cosa la farebbe fallire
Uno qualunque dei punti 1-4; guadagno che sta quasi tutto in corti che con il prestito vero non si potevano aprire (si riporta il risultato senza il 10% di corti con i giorni più alti, per informazione); rimbalzi violenti dei titoli molto venduti (2021).

## Stima dello scout, non misurata
Se riesce: 3-10 punti l'anno senza mercato. Probabilità di passare tutto: circa 5% (battere lo SPY senza stare nel mercato chiede molto).
