# Prova 045: letture chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 09:17 UTC (ora del file; in una prima stesura c'era scritto per errore 09:25), dopo il solo scarico e controllo degli indici, prima di ogni calcolo di rendimento.

## Aggiunte dopo
* **09:18 UTC, prima dei rendimenti**: la prima sera del 2016 non ha un cambio precedente: per le coppie con il dollaro davanti si usa il prezzo dello scambio, per gli incroci (solo lettura per coppia) quello della prima sera.
* **09:24 UTC, DOPO aver visto i risultati**: la lettura 5 (cambio della sera prima, scritta nella scheda) non è esatta per le coppie con il dollaro davanti. Ho calcolato e registrato anche la seconda lettura (cambio della sera dello stesso giorno, `altra_conversione.py`). La prima resta quella che decide.

## Letture delle regole
1. **Indice**: prezzo di chiusura di Yahoo (non la chiusura rettificata), giorni senza chiusura saltati, data nel fuso che Yahoo dà per il simbolo (per la Danimarca dice New York: il giorno di calendario è lo stesso). Alcuni indici comprendono i dividendi (Nuova Zelanda, Norvegia) e altri no: si usano i simboli scritti nelle regole, senza correzioni.
2. **Segnale**: a fine mese di calendario, chiusure con data entro quel giorno. Primo segnale fine dicembre 2015, ultimo usato fine novembre 2024 (vale per dicembre 2024).
3. **Ora dello scambio**: apertura del primo minuto presente fra le 11:00 e le 11:29 di New York del primo giorno del mese di `calendario()`. Se manca, si riprova il giorno di `calendario()` dopo, alla stessa ora; intanto resta la posizione vecchia.
4. **Conto del giorno**: il valore del conto alle 17:00 di New York del giorno prima. Il numero di unità di valuta si calcola con il prezzo dello scambio (coppie con il dollaro davanti) o con il cambio del giorno prima (seconda valuta degli incroci, solo nella lettura per coppia).
5. **Guadagno in dollari**: variazione del prezzo per le unità, convertita con il cambio della sera prima (scelta fissa della scheda).
6. **Valutazione**: ultimo prezzo prima delle 17:00 di New York (`dati.giorni`); se un giorno manca resta l'ultimo. Il 25 dicembre e il 1° gennaio non sono nel calendario: il loro movimento va nel giorno dopo, la notte non si conta (scheda).
7. **Ultima chiusura**: 31 dicembre 2024 alle 11:00 di New York, con la stessa ricerca del prezzo entro 30 minuti; se manca, ultimo prezzo disponibile quel giorno (conto scritto nei risultati).
8. **Pari merito**: ordine alfabetico del codice della valuta, il primo in ordine alfabetico sta più in alto.
9. **Conto con differenza doppia**: si raddoppia tutto il valore di `spese.differenza` (commissione compresa), lo scarto resta.
10. **Lettura per coppia**: ogni coppia ha un conto suo da 10.000 $, torna a 1 volta il conto ogni mese; rendimenti uguali = nessuna posizione; le coppie con la corona danese restano ferme finché l'indice danese non ha 12 mesi (fino a fine 2017). La probabilità di una coppia sola conta tutte le 42.
11. **Lira**: il conto con 20 punti in più sull'interesse pagato quando la lira è venduta (coppia comprata) vale per USDTRY ed EURTRY nella lettura per coppia; le tre versioni di gruppo non hanno la lira.
12. **Operazione** (nei file): una coppia, un lato, da uno scambio mensile al successivo. Le spese dello scambio che chiude del tutto una posizione vanno sull'operazione chiusa; le altre sull'operazione che parte.
13. **Quota da una sola valuta**: guadagno netto della coppia col dollaro di quella valuta diviso il guadagno netto del gruppo. Il dollaro non ha ordini.
14. **Perdita peggiore dentro il giorno**: minuto per minuto sul prezzo di chiusura del minuto, rispetto al conto della sera prima, con tutte le coppie insieme.

## Dove sta ogni spesa della scheda (`forex/README.md`) nel calcolo (`calcolo.py`)
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, per coppia, mese, giorno e ora | `spese.differenza` all'istante dello scambio, solo sulle unità comprate |
| Commissione 0,007% a giro | già dentro `spese.differenza` |
| Scarto di ogni ordine a mercato | `spese.scarto` su ogni unità comprata o venduta |
| Notizie forti, spesa del mercato per 3 | argomento `forti` di `spese.differenza`: riunioni di `banche_centrali.csv` e ore fisse della scheda entro 5 minuti dallo scambio (il numero dei casi va nei risultati); lo scarto per 3 negli stessi casi |
| Interessi della notte con margine per verso, notte tripla | `spese.notte` per ogni giorno di `calendario()` in cui c'è posizione alle 17:00 |
| Lira, 20 punti in più | conto a parte per USDTRY ed EURTRY |
| Fra le 16:55 e le 17:00 | dentro `spese.differenza` (non si scambia a quell'ora) |
| Interessi sui contanti fermi | non si contano (scheda) |
