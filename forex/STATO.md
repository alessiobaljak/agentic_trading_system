# Lo stato dell'area forex

## Progetto in corso (dal 1° gennaio 2027): la prima strategia fino al paper
1. Cartella, regole, periodo chiuso, esame, spese e controlli nel codice: **fatti il 1° gennaio** (`python3 -m pytest forex -q`).
2. Prezzi 2016-2024 di 48 coppie e differenze vere fra acquisto e vendita: scarico del 1° gennaio (`ricerca/scarica.py`; la sessione è su una macchina che si cancella: prima `python3 -m pip install pyarrow`; se `ricerca/dati/` è vuota si rilanciano i due comandi scritti in cima al file, riprendono da soli).
3. La ricerca: lo scout cerca, **diciotto prove calcolate il 1° gennaio, nessuna passa**; 19, 20 e 21 pronte, partono dopo il revisore sugli strumenti comuni (`REGISTRO.md`); la più vicina è la 4 (interessi fra valute), con un solo anno in perdita. Coda in `leve_di_profitto.md`.
   **Richiesta del proprietario, 1° gennaio 2027**: «Hai provato a fare trading di singole pair esempio GPB/ USD ? Ma anche di tutti i pair possibile tra le varie valute a fare proprio trading candele, proprio pure day trading?». Fino a lì no: prove 9-11. Poi, lo stesso giorno: «Sterlina dollaro era un esempio ti ho detto di usare tutti i tipi di pair e monete»: le tre prove si calcolano su tutte le 48 coppie, in gruppo e una per una. Poi ancora: «Prova candele da 1 ora a 4 .. prova tutto quello che serve non continuare a chiedere»: prove 15-18 con candele da 1, 2 e 4 ore; finita una prova parte la successiva, senza chiedere.
4. **Il revisore sugli strumenti comuni** (approvato dal proprietario il 1° gennaio, «Fai tutte e 5»): primo passaggio il 1° gennaio: i calcoli sul 2016-2024 reggono e nessuna prova è da rifare; errori sul 2025-2026 e sulle spese del 2020 e della lira corretti lo stesso giorno, secondo passaggio da fare. Fino al suo PASS il 2025-2026 resta chiuso per tutte.
5. Dopo la prima prova che passa esame e revisore: il 2025-2026, poi il servizio del paper (regole in `REGOLE_COMUNI.md`, sezione 6), poi la scheda in dashboard.

## Cosa abbiamo capito
* **1° gennaio 2027**: HistData dichiara un'ora sbagliata. Con l'ora dichiarata l'apertura della domenica d'estate veniva alle 18 invece che alle 17: ogni strategia legata a un'ora sarebbe stata spostata per otto mesi l'anno. Corretto in `scarica.ora_vera`.
* **1° gennaio 2027**: la differenza fra acquisto e vendita del passato non va stimata: gli archivi tick di HistData hanno i due prezzi.
* **1° gennaio 2027**: le spese decidono quasi tutto. Nella prova 3 il movimento c'è (+14,0% l'anno senza spese) ma vale meno di quanto costa prenderlo (1,17 punti base a operazione contro 1,81 sull'euro). Questo resta qui: non entra negli incarichi di chi cerca.
* **1° gennaio 2027**: tre modi diversi di scambiare le candele in giornata (prove 9, 10 e 11) su tutte le 48 coppie: **0 coppie in guadagno su 48 in ognuno dei tre**. Prima delle spese il guadagno è circa zero: i segnali non indovinano la direzione, e le spese fanno il resto. Resta qui: non entra negli incarichi di chi cerca.
