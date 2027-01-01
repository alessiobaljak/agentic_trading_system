# Lo stato dell'area forex

## Progetto in corso (dal 1° gennaio 2027): la prima strategia fino al paper
1. Cartella, regole, periodo chiuso, esame, spese e controlli nel codice: **fatti il 1° gennaio** (`python3 -m pytest forex -q`).
2. Prezzi 2016-2024 di 48 coppie e differenze vere fra acquisto e vendita: scarico del 1° gennaio (`ricerca/scarica.py`; la sessione è su una macchina che si cancella: se `ricerca/dati/` è vuota si rilanciano i due comandi scritti in cima al file, riprendono da soli).
3. La ricerca: lo scout cerca, le due idee migliori si provano lo stesso giorno (`REGISTRO.md`).
4. Dopo la prima prova che passa esame e revisore: il 2025-2026, poi il servizio del paper (regole in `REGOLE_COMUNI.md`, sezione 6), poi la scheda in dashboard.

## Cosa abbiamo capito
* **1° gennaio 2027**: HistData dichiara un'ora sbagliata. Con l'ora dichiarata l'apertura della domenica d'estate veniva alle 18 invece che alle 17: ogni strategia legata a un'ora sarebbe stata spostata per otto mesi l'anno. Corretto in `scarica.ora_vera`.
* **1° gennaio 2027**: la differenza fra acquisto e vendita del passato non va stimata: gli archivi tick di HistData hanno i due prezzi.
