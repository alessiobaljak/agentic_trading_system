# Prova 286: chi non cambia il testo del bilancio (scritta il 31 dicembre 2026, prima di ogni calcolo)

## Perché dovrebbe funzionare
Le società di solito ricopiano il bilancio dell'anno prima. Quando riscrivono molto, di solito c'è un guaio (cause, rischi, dirigenti) che il
mercato legge con mesi di ritardo, perché quasi nessuno confronta i due testi. Paga chi compra o tiene le società che hanno cambiato molto.
**Fonte:** Cohen, Malloy, Nguyen, «Lazy Prices», Journal of Finance 2020 (bozza letta: ivey.uwo.ca/media/3776677/cohen.pdf, pagine 1-10).
Campione 1995-2014: comprate le invariate e vendute le cambiate, 30-60 centesimi di punto al mese, fino al 7,6% l'anno; dura 12-18 mesi.
**Contro:** prove pubbliche non riviste (progetti su GitHub sulle 100 e 500 società grandi) trovano l'effetto debole o assente fra le grandi.
**Dato mai usato nella ricerca:** il testo dei bilanci. Parente per nome: la 187 (gemelli di testo: somiglianza fra società diverse). Qui la
domanda è quanto una società cambia rispetto a se stessa.

## Guadagno atteso e probabilità (stima, non misura)
Se riesce: 1-4 punti l'anno sopra lo SPY. Probabilità di passare tutto l'esame: bassa, circa 5 su 100 (con azioni comprate si perde negli anni
in cui la borsa scende). È la più forte delle tre per la fonte.

## Dati
* SEC EDGAR, gratuito (provato il 31/12: `data.sec.gov/submissions/` e l'indice completo rispondono 200): 10-K e 10-Q depositati dal
  1° gennaio 2015 al 31 dicembre 2024, anche le pagine vecchie elencate in `filings.files` di ogni società. Gli emendati (/A) non si usano.
* Scarico stimato: 30.000-40.000 documenti, 20-22 ore a 1 richiesta ogni 2 secondi; a pezzi, con ripresa. Del documento principale si tiene solo
  l'insieme e il conteggio delle parole in `stock/ricerca/dati/p286/` (al massimo 2 GB); il testo si butta.
* Prezzi `dati/barre_complete.parquet` e società `attacca_serie()` (`serie_complete.py`), `o_a` e `c_a` passati a `correggi()`; barre a volume
  zero tolte; dividendi compresi; SPY totale da `dati/SPY.csv`.
* Controllo prima dei rendimenti: per almeno l'85% delle società dell'universo, mese per mese dal 2016, c'è un bilancio con il suo gemello di un
  anno prima. Se no, ci si ferma.

## Universo
A fine mese: le 1.000 azioni ordinarie americane con il più alto scambio mediano in dollari dei 63 giorni, chiusura sopra 5 $. Fuori fondi
quotati, società veicolo, certificati di società estere (non depositano 10-K).

## Segnale (noto dal giorno del deposito)
* Testo: documento principale senza etichette, senza le tabelle con più del 15% di caratteri numerici, senza allegati e dati XBRL; parole in
  minuscolo di sole lettere.
* Confronto: 10-K con il 10-K dell'anno prima; 10-Q con il 10-Q dello stesso trimestre dell'anno prima.
* Misura **fissata**: somiglianza del coseno fra i conteggi delle parole. Nessun peso, nessun modello stimato.
* A fine mese M ogni bilancio depositato in M (deposito entro l'ultimo giorno alle 17:30 di New York) riceve il quinto in base ai limiti
  calcolati sui bilanci, della stessa forma (10-K o 10-Q), dei 12 mesi fino a M compreso.

## Entrata, uscita, quote
Acquisto all'asta di chiusura del primo giorno di borsa di M+1 (segnale già noto). Tenuta 3 mesi: tre gruppi sovrapposti, un terzo del capitale
ciascuno, pesi uguali dentro il gruppo, al massimo 2% per società. Invariate = quinto più somigliante; cambiate = quinto meno somigliante.

## Versioni (tre, tutte contate)
* **V1 fissata:** 100% sulle invariate, niente vendite allo scoperto, niente debito.
* V2: 100% invariate, 100% cambiate vendute allo scoperto (al massimo 2% per nome).
* V3: 100% SPY + 50% invariate - 50% cambiate.

## Spese (`stock/README.md`)
Commissione 0; scarto 0 in asta più 0,0043 $ per azione per lato; tassa SEC 20,60 $ per milione venduto; FINRA 0,000166 $ per azione; prestito
3% l'anno (accanto, solo informazione, a zero); debito 6,75% su 360 giorni sui lunghi oltre il 100%, il ricavato dei corti non lo riduce;
margine minimo controllato ogni giorno; dividendi pagati sui corti; interessi sui contanti con `contanti=`. Titoli non prestabili oggi: si
segnano. Conto 10.000 $: con circa 150-200 nomi per lato le quote intere allo scoperto da circa 50-70 $ lasciano fuori molte posizioni di V2 e
V3: il ricercatore conta quante e rifà il conto a quote intere.

## Lettura, scritta prima
1. **Criterio del proprietario:** V1 rende più dello SPY degli stessi giorni (2016-2024, dal primo mese con tre gruppi) con discesa peggiore non
   superiore.
2. **Due probabilità di battere lo SPY, tutte e due almeno 0,80** (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=` delle tre,
   `n_versioni=3`).
3. **Segnale rimescolato:** 500 giri, somiglianze scambiate a caso fra i bilanci dello stesso mese e forma; il criterio 1 passa al massimo in 25
   (5 su 100).
4. **Esame intero** (`giudizio.py`): nessun anno 2016-2024 in perdita oltre gli interessi sui contanti, t robusto almeno 3, probabilità almeno 0,80.
Passa solo con tutte e quattro. 

## 2025-2026 (solo se passa e dopo il PASS del revisore)
Stesso codice: V1 più dello SPY con discesa non peggiore.

## Cosa la fa fallire
Uno solo dei quattro punti; effetto concentrato nelle piccole fuori dai prezzi disponibili; copertura dei testi sotto l'85%.
