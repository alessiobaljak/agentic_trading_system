# Prova 48: risultati (14 dicembre 2026)

## Riepilogo
**Prova NON eseguita: i 13F non si sono potuti scaricare.** Il sito `www.sec.gov` risponde 403 («Request Rate Threshold Exceeded», Akamai) a ogni richiesta
dalle 07:01 alle 08:16 UTC del 14 dicembre 2026 (circa 20 tentativi a distanza di 4 minuti, intestazione `ricerca-azioni/1.0`; anche `robots.txt` e la
cartella EDGAR). `data.sec.gov` invece risponde 200 e OpenFIGI risponde 200. Nessun rendimento calcolato, nessuna variante registrata (nessuna riga in
`varianti.csv`: il file non esiste). Il codice è pronto e provato su dati inventati; le letture delle regole sono chiuse in `VERIFICA.md`.

## La prova come è scritta e scala di tempo
Citata da `REGOLE.md` (commit 5727c66 dal brief; `git log` sulla storia è bloccato dall'area: non verificato da me). Scala di tempo: mesi (rendimento mensile di
fine mese), 4 ribilanci l'anno, ordine alla chiusura dopo il 46° giorno dalla fine del trimestre, 2016-2024.

## Implementazione (file, commit)
Tutto in `stock/ricerca/prova_048/`, **non committato** (come chiesto): `scarica.py` (SEC e OpenFIGI, riprende da dove era), `prova.py` (segnale, gestori
bravi, 6 varianti, costi, controlli, esame), `p48_esame.py` (copia mensile dell'esame di `prova_046/p46_esame.py`), `test_prova048_conto.py` (6 test, passano),
`VERIFICA.md`. Dati in `stock/ricerca/dati/p48_13f/` (solo `log_scarica.txt`).

## Varianti provate
0 di 6. Registro: `varianti.csv` (non creato).

## Risultati
Nessuno. Quota di valore mappato per trimestre: non misurata (serve il 13F).

## Variante migliore e sua sensibilità
Non applicabile.

## Anomalie e possibili errori di motore o dati
1. Blocco 403 della SEC su tutto `www.sec.gov` per oltre un'ora e un quarto, mentre la mattina il brief dice che 3 file erano stati provati con risposta 206/200. Può essere il traffico
   delle altre istanze (prove 49 e 50) dallo stesso indirizzo di uscita, o un blocco più lungo del solito. Non l'ho aggirato (nessuna intestazione diversa).
2. Il pannello e i file Alpaca cominciano il 4 gennaio 2016: niente prezzi 2015. Conseguenze nelle letture 14, 17 e 22 di `VERIFICA.md`: le varianti 4-6 (gestori bravi) possono
   cominciare solo con l'ordine del 16 maggio 2017, quindi al massimo circa 92 mesi: sotto la soglia dei 105 mesi, cioè «non si giudica» per costruzione.
3. OpenFIGI senza chiave accetta 10 lavori per chiamata (le regole dicono 25): serve circa il 2,5 volte il tempo previsto (stima: 15-25 mila CUSIP, 1,5-2 ore).

## Varianti non previste che proporrei (non eseguite)
* Per le varianti 4-6: scaricare i prezzi del 2015 con il caricatore ufficiale (solo per la storia dei gestori, non per il rendimento giudicato) e portare l'inizio a maggio 2016.

## Domande aperte
1. Si aspetta che la SEC sblocchi `www.sec.gov` (riprovare più tardi: `python3 -I stock/ricerca/prova_048/scarica.py 13f`, poi `python3 -I stock/ricerca/prova_048/prova.py`...
   vedi sotto) o c'è un altro percorso ufficiale per i file 13F?
2. Le varianti 4-6 partono per costruzione nel maggio 2017 (91-92 mesi): si applica comunque la regola dei 105 mesi («non giudicata») o si estende la storia dei prezzi al 2015?
3. Il file della SEC con i depositi di ottobre-novembre 2024 (serve per l'ordine del 18 novembre 2024) non è nell'elenco «2013q2-2024q3» delle regole: lo prendo comunque (VERIFICA punto 1)?

## Per riprendere
`python3 -I stock/ricerca/prova_048/scarica.py 13f` (scarica e riduce, 46 file); `python3 -m stock.ricerca.prova_048.prova cusip`; `python3 -I stock/ricerca/prova_048/scarica.py figi`;
`python3 -m stock.ricerca.prova_048.prova esegui`. Il codice di `prova.py` non è stato provato su dati veri (solo i test sui conti piccoli): al primo giro vanno
controllati i nomi delle colonne dei file SEC (SUBMISSION.TSV, COVERPAGE.TSV, INFOTABLE.TSV) e dei file del 2024.

## Letture delle regole che ho dovuto scegliere
Le 25 di `VERIFICA.md` (in particolare: filtro delle azioni comuni per titolo della classe; correzione del valore per deposito; peso di borsa sul totale dei valori disponibili;
due quote mappate, soglia 85% sulla quota con simbolo OpenFIGI; 10 lavori per chiamata di OpenFIGI; universo delle 1.000 con finestra più corta nei primi mesi del 2016).

## Decisioni della sessione principale sulle domande aperte (14 dicembre 2026)

1. Si aspetta lo sblocco di `www.sec.gov` e si rilancia con gli stessi quattro comandi. Nessun aggiramento del blocco.
2. Le varianti 4-6 restano «non si giudica» se hanno meno di 105 mesi: le regole non cambiano dopo averle scritte.
3. Sì al file SEC dei depositi di ottobre-novembre 2024: contiene solo dati depositati nel 2024 (dentro il periodo di sviluppo) e serve all'ordine del 18 novembre 2024 già previsto dalle regole. È una lettura che chiude un'ambiguità prima del calcolo, non una variante nuova. Resta escluso ogni file con depositi del 2025.
