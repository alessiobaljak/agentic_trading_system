# Prova 008: letture chiuse prima di ogni rendimento

Chiuse il 2027-01-01 11:08 UTC, dopo il solo controllo dei dati macroeconomici (nessun prezzo letto, nessun rendimento calcolato).

## Controllo dei dati
* Prezzi al consumo: Banca dei regolamenti internazionali, serie lunga, indice 2010 = 100, dieci valute (l'area dell'euro è XM), 2013-01 / 2024-12, 144 mesi ciascuna, nessun buco. Scaricato il file unico ufficiale (l'interfaccia a richieste rispondeva 503), tagliato al 2024 prima di salvarlo e l'originale cancellato.
* Disoccupazione: OCSE, dataflow DSD_LFS@DF_IALFS_UNE_M, richiesta con fine 2024-12. Nove valute per 2013-2024 senza buchi; area dell'euro chiesta a parte (codice EA).
* Nessuna delle dieci valute manca per nessuno dei due indicatori fra il 2014 e il 2024.

## Letture scelte
1. **Australia e Nuova Zelanda, prezzi al consumo**: la serie "mensile" della Banca dei regolamenti ripete il valore trimestrale per tre mesi (48 trimestri su 48). Si trattano come **trimestrali**: usarle col ritardo mensile userebbe il dato prima della pubblicazione.
2. **Disoccupazione svizzera**: l'OCSE la ha solo trimestrale (le regole citavano solo la Nuova Zelanda). Si tratta come la Nuova Zelanda.
3. **Dato trimestrale**: si usa dal primo giorno del quarto mese dopo la fine del trimestre (primo trimestre: dal 1° luglio).
4. **Finestre 1, 3, 6, 12 mesi**: si misurano sulla tabella costruita con le date d'uso (valore noto al mese del segnale meno valore noto k mesi prima). Per i mensili coincide con la differenza fra i periodi; per i trimestrali la variazione a 1 mese è zero in due mesi su tre.
5. **Disoccupazione destagionalizzata** (ADJUSTMENT Y): le regole dicono "non destagionalizzato" solo per i prezzi.
6. **Regno Unito, disoccupazione**: il mese m dell'OCSE coincide al 100% con la serie MGSX dell'ufficio statistico britannico, cioè la media dei tre mesi m-1, m, m+1, pubblicata verso la metà del mese m+3. Col ritardo scritto (m+3) sarebbe usata prima di uscire, cosa che le regole indicano come motivo di fallimento. **Decide: m+4 solo per questa serie.** Accanto, senza decidere e fuori dal conto delle versioni: la versione A con m+3 scritto alla lettera (riga "A_alla_lettera" nel registro).
7. **Ordine**: tendenza positiva dell'inflazione e disoccupazione in calo = posto alto. Variazioni arrotondate a 10 decimali prima di ordinare, per riconoscere le parità vere. Parità: posto medio.
8. **Quote**: si fa la media dei vettori di pesi (dieci valute), si toglie il dollaro e le nove si riportano a somma dei valori assoluti 4 volte il conto **al momento del ribilanciamento** (conto composto, partenza 10.000 $). Il valore di una posizione è in unità della valuta per il suo prezzo in dollari; si scambia solo la differenza fra unità volute e unità tenute.
9. **Prezzo alle 10:00**: apertura del primo minuto fra le 10:00 e le 10:14 di New York. Se manca, quella coppia resta com'è fino al mese dopo; per il conto si usa l'ultimo prezzo noto.
10. **Valutazione**: chiusura di `dati.giorni()` (17:00 di New York); se un giorno manca, si tiene l'ultima. Il 25 dicembre e il 1° gennaio si sommano al giorno dopo, interessi compresi.
11. **Ultimo giorno (31/12/2024)**: si addebita anche la chiusura di tutte le posizioni (lettura prudente).
12. **Differenza doppia**: raddoppia solo la differenza (ricarico compreso), non lo scarto.

## Dove sta ogni spesa del metodo (`calcola.py`)
| Spesa o regola del metodo | Dove |
|---|---|
| Differenza fra acquisto e vendita | `spese.differenza`, metà per ordine sul valore scambiato; funzione `costo_ordine` |
| Ricarico 0,01% a giro | già dentro `spese.differenza` |
| Scarto di ogni ordine a mercato | `spese.scarto`, per ordine; `costo_ordine` |
| Per 3 sui dati forti | tutti gli ordini dei ribilanciamenti (primo giorno del mese alle 10:00), differenza e scarto |
| Interessi della notte col margine | `spese.notte` per ogni giorno lavorativo, sul valore alle 17:00; tripla al mercoledì (giovedì USDCAD) dentro la funzione |
| Prezzo di vendita delle fonti | coperto dalla differenza addebitata |
| Valuta del guadagno in dollari | posizioni tenute in unità di valuta e valutate in dollari (1/prezzo per le coppie USDxxx) |
| Lira turca, ordini in attesa | non pertinenti (nessuna lira, nessun ordine in attesa) |
