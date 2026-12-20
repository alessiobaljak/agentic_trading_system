# Prova 117: verifica delle regole (prima del calcolo, 20 dicembre 2026)
Non ho potuto leggere `git log` (bloccato dall'area «stock» ripartita da zero): il commit 3b6a7dd è quello indicato dal brief, non verificato da me.
Nessuna ambiguità che cambi i risultati; fermata: nessuna. Chiusure scelte (dettaglio in fondo a RISULTATI.md):
1. «Peso corto limitato fra 0,25 e 1,0»: letto come peso totale dei corti (non come rapporto βL/βC).
2. Titolo con meno di 227 notti valide (90% di 252, come il segnale) escluso dal beta e dal segnale.
3. Gruppi e n: titoli eleggibili con segnale e codice il giorno del segnale; nessuna soglia di 100 diversa dalla 13 (giorno saltato se meno di 100 eleggibili con segnale o K = 0).
4. Debito del 6,75%: caso base zero (lunghe 0,5 L ≤ 100%), caso prudente sull'intero valore delle lunghe per i giorni di calendario della notte.
5. SMH e IGV non erano in casa (c'era solo SMHI): scaricati da Alpaca (aggiustati, 2016-2024) in `dati/` di questa prova.
6. Il file `test_*.py` non si può scrivere (l'hook lo assegna alle crypto): i controlli stanno in `verifiche_prova117.py`.
