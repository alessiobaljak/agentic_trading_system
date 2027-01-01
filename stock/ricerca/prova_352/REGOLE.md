# Prova 352: il socio se ne va (idea nostra, 1° gennaio 2027)

**In fondo alla fila**: i casi sono pochi, nessuno studio dà il guadagno dopo l'annuncio, e anche se andasse come sperato il conto a mente resta sotto lo SPY di un anno medio.

Si vende allo scoperto la società a cui un partner, un licenziatario o un cliente comunica che chiude l'accordo importante (collaborazione, licenza, sviluppo, vendita, fornitura, distribuzione), coperta con l'IWM.

## Perché dovrebbe funzionare
- Chi se ne va sa più del mercato: la grande azienda farmaceutica ha visto i dati del farmaco da dentro. La società usa parole morbide («cambio di priorità»).
- La società perde soldi che aspettava (pagamenti a tappe, quota dei costi, ricavi) e spesso dovrà vendere azioni nuove nei mesi dopo.
- Dall'altra parte c'è chi tiene il titolo aspettando che si trovi un altro socio.
- Fonti: ragionamento nostro. In più: Eslami 2023, «Premature R&D alliance termination and shareholder returns», Journal of Product Innovation Management, trova reazione negativa, peggiore se chiude il socio. Lo studio NON dimostra che la discesa continui dopo (letto solo il riassunto trovato con la ricerca web). Lerman e Livnat 2010 («The New Form 8-K Disclosures») dicono che alcune voci dei comunicati hanno una coda dopo il deposito: per questa voce il numero non è stato letto.
- Parenti nel registro (solo i nomi): 27 (allarmi nei comunicati), 257 (cassa per meno di dodici mesi), 91 e 270 (colleghi, clienti e fornitori). La domanda diversa: la chiusura di un accordo voluta dall'altra parte.

## Dati
- Comunicati: `stock/ricerca/dati/p184/depositi.parquet` (modulo, voci, ora di accettazione). Testo: `https://www.sec.gov/Archives/edgar/data/{cik}/{acc}.txt`, gratis, provato su 61 casi il 1° gennaio 2027 (al massimo 1 richiesta ogni 2 secondi). Le società mancanti in quel file si dichiarano.
- Prezzi e società: `barre_tutte.parquet` e `legame_tutte.parquet` con `attacca_serie()`, `rettifiche.correggi()`; barre a volume zero tolte; fondi e titoli di prova tolti.
- IWM e SPY: prezzi giornalieri con dividendi.

## Universo
Società americane del legame, prezzo grezzo di chiusura della seduta prima almeno 5 $, mediana degli scambi in dollari delle 20 sedute prima almeno 2 milioni di dollari.

## Segnale (noto all'ora di accettazione della SEC)
1. Modulo 8-K (non le correzioni) con la voce 1.02 e senza le voci 1.01, 2.01, 2.03, 3.03, 5.01.
2. Si legge il primo documento dalla scritta «Item 1.02», al massimo 1.500 caratteri, fermandosi a «SIGNATURE».
3. La lettura è quella scritta in `stock/ricerca/prova_352/regola.py` (salvata con queste regole prima del calcolo; non si cambia):
   - l'accordo è di collaborazione, licenza, co-promozione, vendita, fornitura, distribuzione o acquisto di merci;
   - non è fusione, prestito, obbligazioni, vendita di azioni, affitto, buonuscita;
   - chiude l'altra parte (ricevuta la lettera, «has elected to terminate», «termination for convenience», il socio che abbandona il programma);
   - fuori i mancati rinnovi di procedura e le chiusure decise dalla società stessa.
4. Una società conta una volta ogni 60 sedute.

## Entrata, uscita, quote
- S0 = prima seduta che chiude dopo l'ora di accettazione. Si vende all'asta d'apertura di S0+2.
- Divieto dopo un calo forte (regola 201): se in S0+1 il titolo è sceso almeno del 10% sulla chiusura prima, si rimanda di una seduta (al massimo 5 volte, poi si salta).
- Uscita all'asta di chiusura della sessantesima seduta dall'entrata (versione fissata). Titolo sparito: ultima chiusura. Nessuno stop.
- Ogni caso: 10% del conto venduto, quote intere, e stessa somma comprata di IWM. Al massimo 10 casi aperti; se sono pieni, il nuovo si salta. Ogni fine mese le due gambe tornano al peso scritto.
- Si scarta il titolo che oggi Alpaca non segna facile da prestare solo nel conto informativo; il conto che decide paga il 3% all'anno di prestito.
- Conto 10.000 $. Costi di `stock/README.md` (scarto 0,05% per lato sul titolo nelle stime prudenti anche in asta, IWM 0,02%; prestito; dividendi; tasse sulle vendite; margine dei corti, al 100% sotto 5 $).

## Versioni (3, la A fissata)
- A: tenuta 60 sedute, coperta con IWM.
- B: tenuta 20 sedute, coperta con IWM.
- C: tenuta 120 sedute, coperta con IWM.
Accanto, solo come informazione: prestito zero, prestito cinque volte più caro, senza i titoli oggi non facili da prestare, e la sola gamba venduta senza IWM.

## I casi contati (2022, tutti i filtri)
- 8-K con 1.02 e senza le altre voci: 323 (280 società).
- Dopo prezzo e scambi: 61. Letti tutti all'inizio, 16 più a lungo.
- Dopo la lettura del punto 3: **11 casi** (gli stessi trovati a mano). Esempi letti: Sangamo (chiude Sanofi), Revolution Medicines (Sanofi), Dice (Sanofi), Atara (Bayer), Morphic (AbbVie), Fulcrum (Acceleron), Lyell (GSK), uniQure (Bristol-Myers), Aadi (EOC), Ionis due volte (Pfizer, Bayer: la regola della volta ogni 60 sedute qui non toglie niente, perché distano più di 60 sedute).
- La regola di lettura è stata costruita guardando i testi di questi 61 casi (nessun prezzo successivo): sugli altri anni può sbagliare di più. Il ricercatore legge a mano 20 casi presi a caso e riporta quanti sono sbagliati.
- Circa 11 l'anno: intorno a 100 casi nel 2016-2024, in media 2-3 posizioni aperte. Il conto non si riempie. Quasi tutti sono società di farmaci.
- **Minimo**: almeno 60 casi eseguiti nel 2016-2024, altrimenti «non giudicabile».

## Il conto a mente
11 casi l'anno × 8% di discesa oltre l'IWM in 60 sedute (ipotesi nostra, non di uno studio) × 10% del conto = circa 9% l'anno, meno circa 1% di spese e prestito: **circa 8% l'anno**, sopra gli interessi no di molto, e sotto lo SPY di un anno medio. Probabilità che regga l'esame: bassa (direi meno di 1 su 15): pochi casi, titoli piccoli che possono raddoppiare su un'offerta di acquisto.

## Anno di borsa in calo
La versione fissata non ha borsa sotto (venduto e IWM in pari): un anno in calo può chiudere in guadagno se i titoli venduti scendono più dell'IWM.

## Lettura, scritta prima
1. Criterio del proprietario: la A rende più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato (date dei casi spostate a caso fra le società dell'universo con lo stesso codice di settore farmaceutico quando c'è, 100 giri): il criterio passa al massimo 5 volte.
4. Esame intero (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.

## 2025-2026 (solo se passa tutto e il revisore dà PASS)
Stesso codice: rende più dello SPY degli stessi giorni con discesa non superiore.

## La fa cadere
Un anno in perdita; i guadagni che spariscono senza i titoli oggi non facili da prestare; meno di 60 casi; il guadagno che viene da 3 casi soli.
