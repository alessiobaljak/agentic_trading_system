# Prova 316 (azioni): le società che finanziano più candidati alle elezioni rendono di più negli anni dopo

Regole scritte il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato. Nessun risultato di altre prove letto.

## Perché dovrebbe funzionare
* Studio: Michael Cooper, Huseyin Gulen, Alexei Ovtchinnikov, «Corporate Political Contributions and Stock Returns», Journal of Finance, 2010 (dati 1979-2004): più candidati sostiene il comitato politico di una società (PAC), più alti i rendimenti dopo, a parità di grandezza, valore e momento.
* Chi paga: chi non conta il valore delle relazioni politiche (leggi, permessi, appalti, protezione), che si vede lentamente nei conti.
* Dato mai usato nella ricerca: gli archivi della Commissione elettorale federale (FEC). Lo studio è vecchio: il periodo 2016-2024 è tutto dopo la pubblicazione.
* Parenti nella ricerca, solo per nome: la 288 (spesa per farsi ascoltare a Washington, un altro dato e un altro canale: lì il lobbismo, qui i soldi ai candidati), la 32 (operazioni dei membri della Camera), la 304 (appalti).

## Dati e disponibilità (controllati il 31 dicembre 2026)
* FEC, file in blocco senza chiave: `https://www.fec.gov/files/bulk-downloads/AAAA/cmAA.zip` (comitati, con la società collegata nel campo `CONNECTED_ORG_NM`) e `pas2AA.zip` (contributi dei comitati ai candidati), per i cicli dal 2010 al 2024. Risposti quelli del 2016.
* Prezzi: `barre_tutte.parquet` e `legame_tutte.parquet` (`serie_complete.py`), `rettifiche.py`, barre a volume zero tolte. Beni totali: `dati/conti/`, dopo la data di deposito. SPY: `dati/SPY.csv`.

## Universo
Le 1.000 società americane più scambiate (media in dollari dei 63 giorni fino alla scelta), prezzo almeno 5 $, senza fondi, una classe per società.

## Segnale
* Si prendono i comitati di società (tipo di organizzazione «corporation») e si abbinano alle società per nome ripulito; controllo a mano su 100 casi e conteggio delle abbinate per anno **prima** di ogni rendimento (sotto 200 abbinate la prova si ferma).
* Numero di candidati **diversi** che hanno ricevuto almeno un contributo (importo positivo) con data nei 5 anni di calendario precedenti l'anno della scelta.
* Quando è noto: dall'ultima seduta di marzo (i rendiconti di dicembre sono pubblici entro fine gennaio). Si usa il file come è oggi, con le correzioni arrivate dopo: si scrive come limite.
* Il segnale è legato alla grandezza: le società si dividono in cinque fasce per beni totali e si ordina **dentro la fascia**.

## Entrata, uscita, quote
* Una volta l'anno: scelta alla chiusura dell'ultima seduta di marzo, ordini nell'asta di chiusura del giorno dopo, tenuta un anno (la prima del periodo usa la scelta di marzo 2015).
* In ogni fascia le 10 con più candidati (50 in tutto), pesi uguali. Società sparita: chiusa all'ultimo prezzo, quota in contanti.
* Conto di partenza 10.000 $.

## Versioni (tre, registrate in `varianti.csv`)
* **A (fissata)**: comprate le 50 per il 100% del conto, venduto SPY per lo stesso valore, riportato uguale a fine mese (lordo 200%).
* B: solo le 50 comprate, senza copertura.
* C: comprate le 50 e, al posto dello SPY, vendute allo scoperto 20 società della stessa platea senza alcun comitato (4 per fascia, le più scambiate), 100% per gamba.
Posizioni non apribili con 10.000 $: nessuna fra le comprate (frazioni, 200 $ l'una); il venduto è in quote intere: in C 500 $ per titolo, i titoli che costano di più si saltano, e si riporta quanto è venduta davvero la gamba.

## Come chiude in guadagno un anno in cui la borsa scende forte
La versione A non tiene la borsa: guadagna se le 50 scendono meno dello SPY (sono società grandi e mature).

## Spese
`stock/README.md`: commissione zero; tassa SEC 20,60 $ per milione venduto; FINRA 0,000166 $ per azione venduta (massimo 8,30 $ a ordine); 0,0043 $ per azione per lato nelle aste, senza scarto; 0,02% per lato su SPY fuori asta; prestito del venduto 3% l'anno sul valore vero (accanto, solo informazione, prestito zero e, per C, i titoli difficili scartati); dividendi; 6,75% sui comprati oltre il 100%, non ridotto dal ricavato del venduto.

## La lettura, scritta prima (versione A)
1. **Criterio del proprietario**: più dello SPY degli stessi giorni con una discesa non peggiore.
2. **Due probabilità di battere lo SPY almeno 0,80** (Sharpe sopra lo SPY e serie differenza), `prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. **Segnale rimescolato**: 1.000 giri mescolando ogni anno il numero di candidati fra società della stessa fascia; il criterio al punto 1 passa al massimo in 5 giri su 100.
4. **Esame intero** (`giudizio.py`): nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti; t robusto da 3; probabilità da 0,80. Accanto: t e probabilità con giorni efficaci mai sopra i veri, anni in perdita col guadagno composto.
Nessun modello stimato.

## Periodo chiuso (solo se tutto sopra passa e il revisore dà PASS)
Stesso codice, dal 1° gennaio 2025: la versione A rende più dello SPY degli stessi giorni con una discesa non peggiore.

## Cosa la farebbe fallire
Le società con comitato sono industriali, banche, energia e difesa e sono rimaste indietro rispetto alle grandi di tecnologia (che hanno pochi contributi per bene posseduto); l'effetto pubblicato non regge dopo il 2010; l'abbinamento dei nomi perde le controllate.

## Attesa, detta prima
Se riesce, pochi punti l'anno. Probabilità di passare tutto: bassa (a giudizio, circa 2 su 100). Vale provarla per il dato nuovo e la rivista.
