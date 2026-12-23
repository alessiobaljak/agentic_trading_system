# Prova 157: verifica dei dati (23 dicembre 2026, scritta PRIMA di ogni rendimento delle varianti)

Regole lette: `REGOLE.md` (salvataggio 74de0c5 dal brief; il file risulta senza modifiche in `git status`; la storia di git è bloccata per l'area, l'ora del salvataggio non l'ho potuta controllare). Trappole lette: tutte, soprattutto 17-22 e 44-59.

## Fonti
* Tabelle Wikipedia già salvate dalle prove 67 (500) e 78 (400, 600), scarico del 16 dicembre; nessuno scarico nuovo di pagine.
* Alpaca, barre giornaliere 2016-2024, per ogni entrata con `asof` = `E` (grezze e rettificate) e, per confronto, senza `asof`: `dati/barre/` (`scarica.py`). Niente dopo il 31/12/2024.
* IJH, IJR: barre di Alpaca già in `stock/ricerca/dati/`; SPY di Yahoo (`SPY.csv`); contanti DTB3. Alpaca contro Yahoo (rendimento totale annuo, 2016-2024): differenza massima 0,16 punti; 2 giorni (IJH) e 4 (IJR) con scarto oltre 0,5% che si compensano.

## Eventi (`risultati/eventi.csv`, `risultati/controllo_dati.txt`, `risultati/piano.txt`)
* 684 entrate con data d'annuncio, `E` 2017-2024; **596 tenute**, 88 scartate: `A` uguale o dopo `E` 31 (di cui 27 del 400 fra ottobre 2019 e dicembre 2020, quasi tutti con la data presa dall'indirizzo uguale a `E`); senza barre fino ad `A` 25 (quasi tutte società nate da scorporo: le barre cominciano a ridosso di `E`); senza barre 2; meno di 20 sedute 5; scorporo con le barre della società madre 3 (AAN, CR, XPER); volume basso 13; sotto 5 $ 10; barre ferme 1.
* **Titoli spariti**: 38 simboli tenuti hanno barre che finiscono prima di dicembre 2024 (acquisiti, falliti, ritirati): ci sono.
* **Simboli riusati o cambiati**: 9 eventi con barre diverse fra `asof` = `E` e richiesta di oggi (COHR, INCR, COR, WTW, CZR, GRUB, SPWR due volte, STEL): vale `asof`. 15 con nome di oggi diverso (cambi di nome o simbolo poi preso da altri), controllati col volume.
* **Controllo del volume** (conferma simbolo e data): il giorno `E − 1` il volume è mediamente 23 volte il normale (10° percentile 9,6). Sotto 2 volte solo LGND 2018 (il picco è il 5/11, la `E` di Wikipedia, 13/11, sembra sbagliata), PACW 2023 (volumi già enormi per la crisi delle banche), BOH 2023 (il picco è il giorno `E`, non `E − 1`). Lasciati come da pagina.
* **Data d'annuncio**: il giorno dopo `A` il volume è mediamente 3,9 volte il normale. Corrette due date troppo presto (MRCY, AHCO) con la regola 3 di AMBIGUITA.md. Restano 67 eventi con volume sotto 1,5 volte ad `A+1`: non provano che `A` sia sbagliata, ma non la confermano.
* **Salti di prezzo** oltre il 35% in un giorno nelle finestre di tenuta e del controllo: solo PACW, maggio 2023, nel controllo (vero). Raggruppamenti: nessun salto del rapporto grezzo/rettificato nelle finestre dei tenuti.
* **Entrate «pure» con uscita da un altro indice 2-15 giorni prima**: 7 (600 nel 2019-2020): per la regola meccanica (±1) restano pure.

## Limiti che restano
* La pagina è quella di oggi: righe mancanti o date corrette dopo non si vedono. La disponibilità allo scoperto di IJH e IJR non è un problema, quella dei titoli non serve (si comprano).
* Il 600 parte da dicembre 2019; il 400 del 2019-2020 perde circa 30 eventi per le date.
